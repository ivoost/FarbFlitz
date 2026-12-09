# Imports
from time import sleep, ticks_ms, ticks_diff
from random import choice, randint
from machine import Pin, I2C, PWM, UART
import neopixel
import sh1106
from dfplayer import DFPlayer
from servo import Servo
from modulino import ModulinoKnob

# ==========================================
# 1. Settings
# Each ring has 16 LEDs.
# Both rings use 32 LEDs in total.
# The display is 128 x 128 pixels.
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
# Settings and progress for the current game.

# ==========================================
game_state = {
    # System state
    "system_active": False,
    "mode": "STANDBY",
    # Game settings
    "time_per_color": 30,
    "target_score": 3,
    # Round progress and timing
    "current_score": 0,
    "remaining_time": 30.0,
    "last_timestamp": 0,
    # Previous LED color
    "last_color": "",
    # Button press and click timing
    "buzzer_pressed": False,
    "click_count": 0,
    "press_start_time": 0,
    "last_click_time": 0
}

# ==========================================
# 3. Hardware setup
# Set up the hardware and inputs.
# ==========================================

# OLED display
i2c = I2C(0)
time_display = sh1106.SH1106_I2C(SCREEN_WIDTH, SCREEN_HEIGHT, i2c)

# LED rings
p = Pin("D5", Pin.OUT)
led_rings = neopixel.NeoPixel(p, LEDS_TOTAL)

# Drawer servo on D8
pwm_outside = PWM(Pin("D8"), freq=50)
servo = Servo(pwm_outside, 1600, 8250)


# Knobs for time and target score
time_knob = ModulinoKnob(address=0x11)
point_knob = ModulinoKnob()

# DFPlayer audio module
uart = UART(0, tx=Pin("TX"), rx=Pin("RX"))
music_player = DFPlayer(uart)
music_player.volume = 50

# Large button
big_button = Pin(("A2"), Pin.IN, Pin.PULL_UP)
last_button_state = 1

# Start button
start_button = Pin("A1", Pin.IN, Pin.PULL_UP)
last_start_button_state = 1

# ==========================================
# 4. Game logic
# Handle game actions and state changes.
# ==========================================

# Pick the next color and reset the timer.


def set_next_color():
    game_state["remaining_time"] = float(game_state["time_per_color"])
    game_state["last_timestamp"] = ticks_ms()

    # Pick a rainbow about once in seven turns, but not twice in a row.

    if randint(1, 7) == 1 and game_state["last_color"] != "RAINBOW":
        game_state["last_color"] = "RAINBOW"

        rainbow_colors = list(COLORS.values())
        for i in range(LEDS_PRO_RING):
            c = rainbow_colors[i % len(rainbow_colors)]
            led_rings[i] = c
            led_rings[i + LEDS_PRO_RING] = c
    else:

        available = [c for c in COLORS.keys() if c != game_state["last_color"]]
        chosen_name = choice(available)
        chosen_rgb = COLORS[chosen_name]

        game_state["last_color"] = chosen_name

        led_rings.fill(chosen_rgb)

    led_rings.write()


# Switch between play and standby.
def toggle_system():
    game_state["system_active"] = not game_state["system_active"]

    if game_state["system_active"]:

        game_state["mode"] = "PLAYING"
        game_state["current_score"] = 0
        game_state["click_count"] = 0


        servo.goto(512)
        sleep(1)
        servo.free()

        # Start the music and pick the first color.

        music_player.play_track(1, 1)
        set_next_color()
    else:
        # Turn off the LEDs and pause the music.

        game_state["mode"] = "STANDBY"
        led_rings.fill((0, 0, 0))
        led_rings.write()
        music_player.pause()


# Add 5 seconds, up to 120, while in standby.


def increase_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] < 120:
        game_state["time_per_color"] += 5


# Remove 5 seconds, down to 5, while in standby.


def decrease_time(value, steps):
    if not game_state["system_active"] and game_state["time_per_color"] > 5:
        game_state["time_per_color"] -= 5


# Raise the target score to 50 while in standby.


def increase_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] < 50:
        game_state["target_score"] += 1


# Lower the target score to 1 while in standby.


def decrease_point(value, steps):
    if not game_state["system_active"] and game_state["target_score"] > 1:
        game_state["target_score"] -= 1


def handle_buzzer_press():
    if game_state["mode"] == "PLAYING":
        game_state["press_start_time"] = ticks_ms()
        game_state["buzzer_pressed"] = True


# Check whether the button press was short or long.


def handle_buzzer_release():
    if game_state["mode"] == "PLAYING" and game_state["buzzer_pressed"]:
        game_state["buzzer_pressed"] = False
        hold_duration = ticks_diff(ticks_ms(), game_state["press_start_time"])

        # A long press (1.5 seconds) ends the round.
        if hold_duration >= 1500:
            game_state["mode"] = "EVALUATION"
            game_state["click_count"] = 0
        else:
            # A short press counts as a click.

            game_state["click_count"] += 1
            game_state["last_click_time"] = ticks_ms()


# Update the display for the current mode.
# The bar shows the remaining time.


def update_display():

    time_display.fill(0)

    if not game_state["system_active"]:
        # Show the game settings.
        time_display.text("ELTERN-SETUP", 15, 5, 1)
        time_display.text(f"Zeit: {game_state['time_per_color']}s", 10, 25, 1)
        time_display.text(f"Ziel: {game_state['target_score']} Pkt", 10, 42, 1)

    elif game_state["mode"] == "PLAYING":

        ratio = max(0.0, game_state["remaining_time"] / game_state["time_per_color"])

        bar_x, bar_y, bar_width, bar_height = 10, 22, 108, 20

        time_display.rect(bar_x, bar_y, bar_width, bar_height, 1)

        # Fill the bar to show the remaining time.

        fill_width = int((bar_width - 4) * ratio)
        if fill_width > 0:
            time_display.fill_rect(bar_x + 2, bar_y + 2, fill_width, bar_height - 4, 1)

    elif game_state["mode"] == "EVALUATION":

        time_display.text("...", 55, 28, 1)

    time_display.show()


# Check the score and unlock the drawer if the goal is reached.


def evaluate_game():

    led_rings.fill((0, 0, 0))
    led_rings.write()

    update_display()
    sleep(1.5)

    if game_state["current_score"] >= game_state["target_score"]:
        # Play the success sound and turn the LEDs green.

        music_player.play_track(1, 2)
        led_rings.fill((0, 150, 0))
        led_rings.write()


        servo.goto(0)
        sleep(1)
        servo.free()

    else:
        # Play the try-again sound.

        music_player.play_track(1, 3)

    # Show the result for 3 seconds, then return to standby.
    sleep(3.0)
    led_rings.fill((0, 0, 0))
    led_rings.write()

    game_state["system_active"] = False
    game_state["mode"] = "STANDBY"


# ==========================================
# 5. Event handlers and main loop
# Read inputs and update the game.

# ==========================================







def check_start_button():
    global last_start_button_state

    current_state = start_button.value()


    if current_state == 1 and last_start_button_state == 0:
        toggle_system()

    last_start_button_state = current_state


def check_big_button():
    global last_button_state

    current_state = big_button.value()


    if current_state == 0 and last_button_state == 1:
        handle_buzzer_press()


    elif current_state == 1 and last_button_state == 0:
        handle_buzzer_release()

    last_button_state = current_state


# Time knob callbacks
time_knob.on_rotate_clockwise = increase_time
time_knob.on_rotate_counter_clockwise = decrease_time

# Target score knob callbacks
point_knob.on_rotate_clockwise = increase_point
point_knob.on_rotate_counter_clockwise = decrease_point

# Show the display at startup.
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
            # Update the countdown.
            elapsed = ticks_diff(now, game_state["last_timestamp"]) / 1000.0
            game_state["remaining_time"] -= elapsed
            game_state["last_timestamp"] = now

            # Pick another color when time runs out.

            if game_state["remaining_time"] <= 0:
                set_next_color()

            # Wait 300 ms after a click to check for more clicks.

            if (game_state["click_count"] > 0 and ticks_diff(now, game_state["last_click_time"]) > 300):
                if game_state["click_count"] == 1:
                    # One click adds a point and changes the color.
                    game_state["current_score"] += 1
                    set_next_color()
                elif game_state["click_count"] >= 2:
                    # Multiple clicks skip the color.
                    set_next_color()

                game_state["click_count"] = 0

        elif game_state["mode"] == "EVALUATION":

            evaluate_game()

    update_display()
