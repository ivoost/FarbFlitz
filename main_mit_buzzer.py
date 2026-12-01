# Needed Imports for the Code
from time import sleep, ticks_ms, ticks_diff
from random import choice, randint, random
from machine import Pin, I2C, PWM, UART
import neopixel
import sh1106
from dfplayer import DFPlayer
from servo import Servo
from modulino import ModulinoKnob

# ==========================================
# 1. Settings
# Each LED ring contains 16 LEDs.
# Two LED rings are used, resulting in a total of 32 LEDs.
# The SH1106 OLED display has a resolution of 128 x 64 pixels.
# ==========================================
LEDS_PRO_RING = 16
LEDS_TOTAL = 2 * LEDS_PRO_RING
SCREEN_WIDTH = 128
SCREEN_HEIGHT = 128

COLORS = {
    "RED": (255, 0, 0),
    "YELLOW": (255, 200, 0),
    "BLUE": (0, 0, 255),
    "GREEN": (0, 255, 0),
    "ORANGE": (255, 80, 0),
    "PINK": (255, 20, 147),
    "PURPLE": (128, 0, 128),
}

# ==========================================
# 2. Game State
# Centralized storage for the game-related states,
# settings, timing, and hardware interactions.
# ==========================================
game_state = {
    # System State
    "system_active": False,
    "mode": "STANDBY",
    "round_ended": False,

    # Parental Settings
    # FYI: Anpassung der korrekten Anzahl
    "time_per_color": 30,
    "target_score": 3,

    # Round Progress and Timing
    "current_score": 0,
    "remaining_time": 30.0,
    "last_timestamp": 0,

    # LED Color State
    "current_color_name": "OFF",
    "current_color_rgb": (0, 0, 0),
    "is_rainbow": False,
    "last_color": "",

    # Buzzer Input and Click Detection
    "buzzer_pressed": False,
    "click_count": 0,
    "press_start_time": 0,
    "last_click_time": 0,

    # Reward Drawer State
    "drawer_locked": True,
    "drawer_ejected": False,
}

# ==========================================
# 3. Hardware Initialization
# Initialize all hardware components,
# communication interfaces, and input devices.
# ==========================================

# I2C Interface for SH1106 OLED Display
i2c = I2C(0)
time_display = sh1106.SH1106_I2C(SCREEN_WIDTH, SCREEN_HEIGHT, i2c)

# Initialize both NeoPixel LED rings as a single LED strip
p = Pin("D5", Pin.OUT)
led_rings = neopixel.NeoPixel(p, LEDS_TOTAL)

# Inner Reward Drawer Servo (D8)
pwm_inside = PWM(Pin("D8"), freq=50)
servo_inside = Servo(pwm_inside, 1600, 8250)

# Outer Reward Drawer Servo (A2)
# Falls hier etwas nicht stimmt, überprüfen wegen A2 oder A3
pwm_outside = PWM(Pin("A2"), freq=50)
servo_outside = Servo(pwm_outside, 1600, 8250)

# Modulino Buttons and Digital Inputs with Internal Pull-up Resistors
# buttons = ModulinoButtons()
# dual_btn_on = Pin("D2", Pin.IN, Pin.PULL_UP)
# dual_btn_off = Pin("D3", Pin.IN, Pin.PULL_UP)

# Rotary Encoders for Time and Target Score Settings
time_knob = ModulinoKnob(address=0x11)
point_knob = ModulinoKnob()

# DFPlayer Audio Module with UART Communication
uart = UART(0, tx=Pin("TX"), rx=Pin("RX"))
music_player = DFPlayer(uart)
music_player.volume = 50

# Buzzer
big_button = Pin(("A2"), Pin.IN, Pin.PULL_UP)
last_button_state = 1

# Start Button
start_button = Pin("A1", Pin.IN, Pin.PULL_UP)
last_start_button_state = 1

# ==========================================
# 4. Game Logic Functions
# Contains functions for managing game behavior,
# state transitions, and hardware interactions.
# ==========================================

# Move the specified servo to the target position
# and release it after one second to prevent jitter.
def move_servo(servo, position):
    servo.goto(position)
    sleep(1)
    servo.free()

# Selects a new random color or rainbow joker,
# reset the timer, and update both LED rings.
def set_next_color():
    game_state["remaining_time"] = float(game_state["time_per_color"])
    game_state["last_timestamp"] = ticks_ms()

    # Trigger the rainbow joker with a 1-in-7 chance (~14.3%),
    # preventing consecutive rainbow selections.
    if randint(1, 7) == 1 and game_state["last_color"] != "RAINBOW":
        game_state["is_rainbow"] = True
        game_state["current_color_name"] = "RAINBOW"
        game_state["last_color"] = "RAINBOW"
        # Apply the same rainbow pattern to both LED rings
        rainbow_colors = list(COLORS.values())
        for i in range(LEDS_PRO_RING):
            c = rainbow_colors[i % len(rainbow_colors)]
            led_rings[i] = c
            led_rings[i + LEDS_PRO_RING] = c
    else:
        # Select a random color, excluding the previous color
        game_state["is_rainbow"] = False
        available = [c for c in COLORS.keys() if c != game_state["last_color"]]
        chosen_name = choice(available)
        chosen_rgb = COLORS[chosen_name]
        # Update the current color state
        game_state["current_color_name"] = chosen_name
        game_state["current_color_rgb"] = chosen_rgb
        game_state["last_color"] = chosen_name
        # Apply the selected color to both LED rings
        led_rings.fill(chosen_rgb)
    # Write the updated color data to the LED rings
    led_rings.write()

# Toggle the system between active gameplay and standby mode.
def toggle_system():
    game_state["system_active"] = not game_state["system_active"]

    if game_state["system_active"]:
        # Initialize the game state for a new session
        game_state["mode"] = "PLAYING"
        game_state["current_score"] = 0
        game_state["click_count"] = 0

        # Retract the reward drawer
        move_servo(servo_inside, 0)
        game_state["drawer_ejected"] = False

        # Lock the reward drawer
        move_servo(servo_outside, 512)
        game_state["drawer_locked"] = True

        # Start background music (folder 01, track 001)
        # and select the first color.
        music_player.play_track(1, 1)
        set_next_color()
    else:
        # Enter standby mode, turn off both LED rings,
        # and pause background music.
        game_state["mode"] = "STANDBY"
        led_rings.fill((0, 0, 0))
        led_rings.write()
        music_player.pause()

# Increase the time per color in 5-second increments,
# up to 120 seconds, while the system is inactive.
def increase_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] < 120:
        game_state["time_per_color"] += 5

# Decrease the time per color in 5-second increments,
# down to 5 seconds, while the system is inactive.
def decrease_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] > 5:
        game_state["time_per_color"] -= 5

# Increase the target score by one point,
# up to 50 points, while the system is inactive.
def increase_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] < 50:
        game_state["target_score"] += 1

# Decrease the target score by one point,
# down to 1 point, while the system is inactive.
def decrease_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] > 1:
        game_state["target_score"] -= 1

# Record the buzzer press timestamp during active gameplay.
def handle_buzzer_press():
    if game_state["mode"] == "PLAYING":
        game_state["press_start_time"] = ticks_ms()
        game_state["buzzer_pressed"] = True


# Handle buzzer release and distinguish between
# short clicks and long presses based on the hold duration.
def handle_buzzer_release():
    if game_state["mode"] == "PLAYING" and game_state["buzzer_pressed"]:
        game_state["buzzer_pressed"] = False
        hold_duration = ticks_diff(ticks_ms(), game_state["press_start_time"])

        # Long press (at least 1.5 seconds): enter evaluation mode
        if hold_duration >= 1500:
            game_state["mode"] = "EVALUATION"
            game_state["click_count"] = 0
        else:
            # Short press: increment the click counter
            # and record the timestamp of the last click.
            game_state["click_count"] += 1
            game_state["last_click_time"] = ticks_ms()


# Update the OLED display based on the current game mode.
# During gameplay, use a visual countdown bar instead of
# numerical values to provide a child-friendly interface.
def update_display():
    # Clear the display buffer before rendering new content
    time_display.fill(0)

    if not game_state["system_active"]:
        # Display configurable time and target score for parents
        time_display.text("ELTERN-SETUP", 15, 5, 1)
        time_display.text(f"Zeit: {game_state['time_per_color']}s", 10, 25, 1)
        time_display.text(f"Ziel: {game_state['target_score']} Pkt", 10, 42, 1)

    elif game_state["mode"] == "PLAYING":
        # Calculate the remaining time as a non-negative ratio
        ratio = max(0.0, game_state["remaining_time"] / game_state["time_per_color"])

        # Define the position and dimensions of the countdown bar
        bar_x, bar_y, bar_width, bar_height = 10, 22, 108, 20

        # Draw the countdown bar outline
        time_display.rect(bar_x, bar_y, bar_width, bar_height, 1)

        # Calculate and render the remaining fill width
        # with a 2-pixel margin inside the outline.
        fill_width = int((bar_width - 4) * ratio)
        if fill_width > 0:
            time_display.fill_rect(bar_x + 2, bar_y + 2, fill_width, bar_height - 4, 1)

    elif game_state["mode"] == "EVALUATION":
        # Display a visual waiting indicator during evaluation
        time_display.text("...", 55, 28, 1)

    # Transfer the updated display buffer to the OLED display
    time_display.show()


# Evaluate the final score against the configured target score
# and unlock the reward drawer if the goal has been achieved.
def evaluate_game():
    # Turn off both LED rings before evaluation
    led_rings.fill((0, 0, 0))
    led_rings.write()

    # Update the display and introduce a short evaluation delay
    update_display()
    sleep(1.5)

    if game_state["current_score"] >= game_state["target_score"]:
        # Goal achieved: play the owl sound (track 2)
        # and illuminate both eyes in green.
        music_player.play_track(1, 2)
        led_rings.fill((0, 150, 0))
        led_rings.write()

        # Unlock the reward drawer
        move_servo(servo_outside, 0)
        game_state["drawer_locked"] = False

        # Eject the reward drawer to reveal the surprise
        move_servo(servo_inside, 512)
        game_state["drawer_ejected"] = True
    else:
        # Goal not achieved: play a neutral sound (track 3)
        # and keep the reward drawer locked.
        music_player.play_track(1, 3)

    # Maintain the result for 3 seconds before returning to standby
    sleep(3.0)
    led_rings.fill((0, 0, 0))
    led_rings.write()

    # Deactivate the system and return to standby mode
    game_state["system_active"] = False
    game_state["mode"] = "STANDBY"

# ==========================================
# 5. Event Handlers and Main Loop
# Register hardware input callbacks and continuously
# manage game timing, user interactions, and display updates.
# ==========================================

# Register button callbacks for system control and buzzer input
# buttons.on_button_a_release = toggle_system
# buttons.on_button_b_press = handle_buzzer_press
# buttons.on_button_b_release = handle_buzzer_release

def check_start_button():
    global last_start_button_state

    current_state = start_button.value()

    # Button wurde losgelassen
    if current_state == 1 and last_start_button_state == 0:
        toggle_system()

    last_start_button_state = current_state
def check_big_button():
    global last_button_state

    current_state = big_button.value()

    # Buzzer has been pressed
    if current_state == 0 and last_button_state == 1:
        handle_buzzer_press()

    # Buzzer has been released
    elif current_state == 1 and last_button_state == 0:
        handle_buzzer_release()

    last_button_state = current_state

# Register rotary encoder callbacks for time settings
time_knob.on_rotate_clockwise = increase_time
time_knob.on_rotate_counter_clockwise = decrease_time

# Register rotary encoder callbacks for target score settings
point_knob.on_rotate_clockwise = increase_point
point_knob.on_rotate_counter_clockwise = decrease_point

# Render the initial display content
update_display()

# Main loop for continuous input processing and game state management
while True:
    # Poll hardware input devices and trigger registered callbacks
    time_knob.update()
    point_knob.update()

    # Retrieve the current timestamp in milliseconds
    now = ticks_ms()
    check_start_button()
    check_big_button()
    if game_state["system_active"]:
        if game_state["mode"] == "PLAYING":
            # 1. Update the countdown based on the elapsed time
            elapsed = ticks_diff(now, game_state["last_timestamp"]) / 1000.0
            game_state["remaining_time"] -= elapsed
            game_state["last_timestamp"] = now

            # Automatically select the next color when the timer
            # expires, without awarding any points.
            if game_state["remaining_time"] <= 0:
                set_next_color()

            # 2. Evaluate buzzer clicks after a 300 ms waiting period
            # to distinguish between single and multiple clicks.
            if (game_state["click_count"] > 0 and ticks_diff(now, game_state["last_click_time"]) > 300):
                if game_state["click_count"] == 1:
                    # Single click: award one point and select the next color
                    game_state["current_score"] += 1
                    set_next_color()
                elif game_state["click_count"] >= 2:
                    # Multiple clicks: skip the current color without awarding points
                    set_next_color()

                # Reset the click counter after processing the input
                game_state["click_count"] = 0

        elif game_state["mode"] == "EVALUATION":
            # Evaluate the final score and handle the reward mechanism
            evaluate_game()

    # Refresh the OLED display based on the current game state
    update_display()
