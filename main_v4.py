# Imports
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
# The SH1106 OLED display has a resolution of 128 x 128 pixels.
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
# 2. Game state
# Game settings, timing, hardware and round state.

# ==========================================
game_state = {
    # System state
    "system_active": False,
    "mode": "STANDBY",
    "round_ended": False,
    # Parental settings
    "time_per_color": 30,
    "target_score": 3,
    # Round progress and timing
    "current_score": 0,
    "remaining_time": 30.0,
    "last_timestamp": 0,
    # LED color state
    "current_color_name": "OFF",
    "current_color_rgb": (0, 0, 0),
    "is_rainbow": False,
    "last_color": "",
    # Buzzer and click detection
    "buzzer_pressed": False,
    "click_count": 0,
    "press_start_time": 0,
    "last_click_time": 0,
    # Reward drawer state
    "drawer_locked": True,
    "drawer_ejected": False,
}

# ==========================================
# 3. Hardware setup
# Initialize hardware and input devices.
# ==========================================

# OLED display
i2c = I2C(0)
time_display = sh1106.SH1106_I2C(SCREEN_WIDTH, SCREEN_HEIGHT, i2c)

# NeoPixel rings
p = Pin("D5", Pin.OUT)
led_rings = neopixel.NeoPixel(p, LEDS_TOTAL)
# NICHT VERGESSEN EIN SERVO MUSS NOCH ENTFERNT WERDEN
# Inner drawer servo (D8)
pwm_inside = PWM(Pin("D8"), freq=50)
servo_inside = Servo(pwm_inside, 1600, 8250)

# Outer drawer servo (A2)

pwm_outside = PWM(Pin("A2"), freq=50)
servo_outside = Servo(pwm_outside, 1600, 8250)


# Rotary encoders for time and target score
time_knob = ModulinoKnob(address=0x11)
point_knob = ModulinoKnob()

# DFPlayer audio module
uart = UART(0, tx=Pin("TX"), rx=Pin("RX"))
music_player = DFPlayer(uart)
music_player.volume = 50

# Large Head Button
big_button = Pin(("A2"), Pin.IN, Pin.PULL_UP)
last_button_state = 1

# Start button
start_button = Pin("A1", Pin.IN, Pin.PULL_UP)
last_start_button_state = 1

# ==========================================
# 4. Game logic
# Manage gameplay, state changes and hardware.
# ==========================================

# Move a servo, then release it to prevent jitter.


def move_servo(servo, position):
    servo.goto(position)
    sleep(1)
    servo.free()


# Choose the next color or rainbow, reset the timer and update the LEDs.


def set_next_color():
    game_state["remaining_time"] = float(game_state["time_per_color"])
    game_state["last_timestamp"] = ticks_ms()

    # Rainbow appears about once in seven selections, never twice in a row.

    if randint(1, 7) == 1 and game_state["last_color"] != "RAINBOW":
        game_state["is_rainbow"] = True
        game_state["current_color_name"] = "RAINBOW"
        game_state["last_color"] = "RAINBOW"

        rainbow_colors = list(COLORS.values())
        for i in range(LEDS_PRO_RING):
            c = rainbow_colors[i % len(rainbow_colors)]
            led_rings[i] = c
            led_rings[i + LEDS_PRO_RING] = c
    else:

        game_state["is_rainbow"] = False
        available = [c for c in COLORS.keys() if c != game_state["last_color"]]
        chosen_name = choice(available)
        chosen_rgb = COLORS[chosen_name]

        game_state["current_color_name"] = chosen_name
        game_state["current_color_rgb"] = chosen_rgb
        game_state["last_color"] = chosen_name

        led_rings.fill(chosen_rgb)

    led_rings.write()


# Switch between gameplay and standby.
# AUCH HIER ÜBERPRÜFEN WEGEN DEM ANDEREN SERVO
def toggle_system():
    game_state["system_active"] = not game_state["system_active"]

    if game_state["system_active"]:

        game_state["mode"] = "PLAYING"
        game_state["current_score"] = 0
        game_state["click_count"] = 0

        move_servo(servo_inside, 0)
        game_state["drawer_ejected"] = False

        move_servo(servo_outside, 512)
        game_state["drawer_locked"] = True

        # Start music and choose the first color.

        music_player.play_track(1, 1)
        set_next_color()
    else:
        # Return to standby, turn off the LEDs and pause the music.

        game_state["mode"] = "STANDBY"
        led_rings.fill((0, 0, 0))
        led_rings.write()
        music_player.pause()


# Add 5 seconds, up to 120, while inactive.


def increase_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] < 120:
        game_state["time_per_color"] += 5


# Subtract 5 seconds, down to 5, while inactive.


def decrease_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] > 5:
        game_state["time_per_color"] -= 5


# Increase the target score, up to 50, while inactive.


def increase_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] < 50:
        game_state["target_score"] += 1


# Decrease the target score, down to 1, while inactive.


def decrease_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] > 1:
        game_state["target_score"] -= 1


def handle_buzzer_press():
    if game_state["mode"] == "PLAYING":
        game_state["press_start_time"] = ticks_ms()
        game_state["buzzer_pressed"] = True


# Handle buzzer release; distinguish clicks from long presses.


def handle_buzzer_release():
    if game_state["mode"] == "PLAYING" and game_state["buzzer_pressed"]:
        game_state["buzzer_pressed"] = False
        hold_duration = ticks_diff(ticks_ms(), game_state["press_start_time"])

        # Long press (1.5 seconds or more): evaluate the game.
        if hold_duration >= 1500:
            game_state["mode"] = "EVALUATION"
            game_state["click_count"] = 0
        else:
            # Short press: count the click and record its time.

            game_state["click_count"] += 1
            game_state["last_click_time"] = ticks_ms()


# Update the OLED for the current game mode.
# Gameplay uses a visual countdown bar.


def update_display():

    time_display.fill(0)

    if not game_state["system_active"]:
        # Show time and target score in parent settings.
        time_display.text("ELTERN-SETUP", 15, 5, 1)
        time_display.text(f"Zeit: {game_state['time_per_color']}s", 10, 25, 1)
        time_display.text(f"Ziel: {game_state['target_score']} Pkt", 10, 42, 1)

    elif game_state["mode"] == "PLAYING":

        ratio = max(0.0, game_state["remaining_time"] / game_state["time_per_color"])

        bar_x, bar_y, bar_width, bar_height = 10, 22, 108, 20

        time_display.rect(bar_x, bar_y, bar_width, bar_height, 1)

        # Draw the remaining time inside the bar.

        fill_width = int((bar_width - 4) * ratio)
        if fill_width > 0:
            time_display.fill_rect(bar_x + 2, bar_y + 2, fill_width, bar_height - 4, 1)

    elif game_state["mode"] == "EVALUATION":

        time_display.text("...", 55, 28, 1)

    time_display.show()


# Compare the score with the target and unlock the drawer if reached.


def evaluate_game():

    led_rings.fill((0, 0, 0))
    led_rings.write()

    update_display()
    sleep(1.5)

    if game_state["current_score"] >= game_state["target_score"]:
        # Goal reached: play the owl sound and light the LEDs green.

        music_player.play_track(1, 2)
        led_rings.fill((0, 150, 0))
        led_rings.write()

        move_servo(servo_outside, 0)
        game_state["drawer_locked"] = False

        move_servo(servo_inside, 512)
        game_state["drawer_ejected"] = True
    else:
        # Goal not reached: play the neutral sound; keep the drawer locked.

        music_player.play_track(1, 3)

    # Show the result for 3 seconds, then return to standby.
    sleep(3.0)
    led_rings.fill((0, 0, 0))
    led_rings.write()

    game_state["system_active"] = False
    game_state["mode"] = "STANDBY"


# ==========================================
# 5. Event handlers and main loop
# Handle inputs, timing and display updates.

# ==========================================

# Button callbacks (currently disabled)
# buttons.on_button_a_release = toggle_system
# buttons.on_button_b_press = handle_buzzer_press
# buttons.on_button_b_release = handle_buzzer_release


def check_start_button():
    global last_start_button_state

    current_state = start_button.value()

    # Button released
    if current_state == 1 and last_start_button_state == 0:
        toggle_system()

    last_start_button_state = current_state


def check_big_button():
    global last_button_state

    current_state = big_button.value()

    # Buzzer pressed
    if current_state == 0 and last_button_state == 1:
        handle_buzzer_press()

    # Buzzer released
    elif current_state == 1 and last_button_state == 0:
        handle_buzzer_release()

    last_button_state = current_state


# Time encoder callbacks
time_knob.on_rotate_clockwise = increase_time
time_knob.on_rotate_counter_clockwise = decrease_time

# Target score encoder callbacks
point_knob.on_rotate_clockwise = increase_point
point_knob.on_rotate_counter_clockwise = decrease_point

# Show the initial display.
update_display()

# Main loop
while True:

    time_knob.update()
    point_knob.update()

    now = ticks_ms()
    check_start_button()
    check_big_button()
    if game_state["system_active"]:
        if game_state["mode"] == "PLAYING":
            # 1. Update the countdown.
            elapsed = ticks_diff(now, game_state["last_timestamp"]) / 1000.0
            game_state["remaining_time"] -= elapsed
            game_state["last_timestamp"] = now

            # Choose another color when time runs out, without adding a point.

            if game_state["remaining_time"] <= 0:
                set_next_color()

            # 2. Process buzzer clicks after 300 ms to detect multiple clicks.

            if (game_state["click_count"] > 0 and ticks_diff(now, game_state["last_click_time"]) > 300):
                if game_state["click_count"] == 1:
                    # Single click: add a point and choose another color.
                    game_state["current_score"] += 1
                    set_next_color()
                elif game_state["click_count"] >= 2:
                    # Multiple clicks: skip the color without adding a point.
                    set_next_color()

                game_state["click_count"] = 0

        elif game_state["mode"] == "EVALUATION":

            evaluate_game()

    update_display()
