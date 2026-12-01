# FarbFlitz 🌈

![FarbFlitz Banner](docs/images/banner.jpg)

**Find the color. Get moving. Collect points. Unlock your surprise.**

FarbFlitz is an interactive, color-based activity game for children that combines physical movement, playful exploration, visual and acoustic feedback, and a customizable reward system.

## Table of Contents

- Concept
- How to Play & Interactions
- Hardware Requirements
- Software Requirements
- How to Build

## 1. Concept

FarbFlitz encourages children to move, explore their surroundings, and interact with colors in a playful way.

The game presents randomly selected colors through two illuminated RGB LED rings. Children are encouraged to find objects matching the displayed color within a predefined time limit and confirm their success by pressing a large arcade button.

A visual countdown bar indicates the remaining time without requiring children to read numbers. Background music and sound effects accompany the experience.

Parents can individually configure the available time per color and the number of points required to unlock a reward.

Once the child has collected enough points and finishes the game, a motorized reward drawer opens and reveals a small surprise.

### Design Goals

- Encourage physical activity and exploration.
- Create a playful and engaging experience.
- Provide intuitive, child-friendly interactions.
- Allow parents to adjust the difficulty.
- Combine digital technology with physical interactions.
- Motivate children through positive feedback and rewards.

![FarbFlitz Prototype](docs/images/prototype.jpg)

*The FarbFlitz prototype.*

## 2. How to Play & Interactions

### 2.1 Parent Setup

Before starting the game, parents can configure two parameters using the rotary knobs.

| Setting | Range | Default |
|---|---|---|
| Time per color | 5–120 seconds | 30 seconds |
| Target score | 1–50 points | 3 points |

The current settings are displayed on the OLED screen while the system is in standby mode.

Turning the knobs clockwise increases the corresponding value, while turning them counterclockwise decreases it.

![Parent Setup](docs/images/parent-setup.jpg)

*The parent interface with two rotary knobs and an OLED display.*

### 2.2 Starting the Game

Press Button A on the Modulino Buttons module to start a new game.

The system automatically:

1. Resets the current score.
2. Retracts and locks the reward drawer.
3. Starts the background music.
4. Selects a random color.
5. Starts the countdown.

### 2.3 Finding Colors

Both LED rings display the same randomly selected color.

The following seven colors are available:

- 🔴 Red
- 🟡 Yellow
- 🔵 Blue
- 🟢 Green
- 🟠 Orange
- 🩷 Pink
- 🟣 Purple

The child searches for an object matching the displayed color and confirms the discovery by pressing the large arcade button.

The OLED display shows a continuously decreasing countdown bar.

If the time runs out, a new color is automatically selected without awarding a point.

![Color Interaction](docs/images/color-interaction.jpg)

*The illuminated LED rings indicate the current color.*

### 2.4 Rainbow Joker

In addition to the seven standard colors, FarbFlitz features a special Rainbow Joker.

When the Rainbow Joker appears, both LED rings display multiple colors simultaneously. The joker is intended to give children the freedom to choose any color.

The Rainbow Joker has a 1-in-7 chance of appearing when selecting a new color, provided that the previous selection was not already a Rainbow Joker.

![Rainbow Joker](docs/images/rainbow-joker.jpg)

*The LED rings displaying the Rainbow Joker.*

### 2.5 Arcade Button Interactions

The large arcade button serves as the main interaction element during gameplay.

Different pressing patterns trigger different actions.

| Interaction | Action | Points |
|---|---|---|
| Single press | Confirm a discovery and select the next color | +1 |
| Double or multiple press | Skip the current color | 0 |
| Long press (at least 1.5 seconds) | Finish the game and evaluate the score | — |
| No interaction before timeout | Automatically select the next color | 0 |

Short presses are evaluated after a 300 ms waiting period to distinguish between single and multiple clicks.

![Arcade Button](docs/images/arcade-button.jpg)

*The large arcade button used to interact with the game.*

### 2.6 Reward System

When the child finishes the game by holding and releasing the arcade button, FarbFlitz compares the collected points with the configured target score.

**Target achieved**

- A positive owl sound is played.
- Both LED rings turn green.
- The reward drawer is unlocked.
- The drawer is pushed out automatically, revealing the reward.

**Target not achieved**

- A neutral sound is played.
- The reward drawer remains locked.
- The system returns to standby mode.

After the evaluation, the system is ready for another game.

![Reward Drawer](docs/images/reward-drawer.jpg)

*The motorized reward drawer containing a surprise.*

## 3. Hardware Requirements

### Electronic Components

| Component | Quantity | Purpose |
|---|---:|---|
| MicroPython-compatible Arduino board | 1 | Main controller |
| NeoPixel RGB LED ring (16 LEDs) | 2 | Color visualization |
| SH1106 OLED display | 1 | Countdown and parent settings |
| Arduino Modulino Buttons | 1 | System control |
| Arduino Modulino Knob | 2 | Time and target score configuration |
| Arcade push button with microswitch | 1 | Main game interaction |
| Servo motor | 2 | Reward drawer locking and ejection |
| DFPlayer audio module | 1 | Music and sound effects |
| Speaker | 1 | Audio output |
| MicroSD card | 1 | Audio file storage |
| Connecting cables | Various | Electronic connections |
| Suitable power supply | 1 | System power |

### Mechanical Components

- Main enclosure
- LED ring mounts
- OLED display mount
- Arcade button mount
- Reward drawer
- Servo mounting brackets
- Mechanical locking and ejection mechanism

![Hardware Overview](docs/images/hardware-overview.jpg)

*Overview of the electronic and mechanical components.*

## 4. Software Requirements

FarbFlitz is programmed in MicroPython.

### Development Environment

- MicroPython firmware compatible with the selected microcontroller
- A MicroPython-compatible IDE, such as Arduino Lab for MicroPython or Thonny
- USB connection for programming and debugging

### Python Libraries

| Library | Purpose |
|---|---|
| `machine` | GPIO, I2C, PWM and UART communication |
| `time` | Timing and countdown management |
| `random` | Random color selection |
| `neopixel` | RGB LED ring control |
| `sh1106` | OLED display control |
| `dfplayer` | Audio playback |
| `servo` | Servo motor control |
| `modulino` | Button and rotary encoder interactions |

The required external libraries must be installed or transferred to the microcontroller before running the main program.

### Software Architecture

The game is organized into three main states:

| State | Description |
|---|---|
| `STANDBY` | Parent configuration and waiting for a new game |
| `PLAYING` | Active gameplay, countdown and button interactions |
| `EVALUATION` | Score evaluation and reward mechanism |

A centralized game state stores the current score, remaining time, selected color, input events, configuration parameters and reward drawer status.

## 5. How to Build

### Step 1 — Clone the Repository

Clone this repository to your local computer.

```bash
git clone <repository-url>
cd FarbFlitz
```

### Step 2 — Prepare the Microcontroller

1. Install the appropriate MicroPython firmware.
2. Connect the microcontroller to your computer via USB.
3. Open your preferred MicroPython development environment.
4. Install or transfer all required libraries.

### Step 3 — Connect the Electronic Components

Connect the components according to the following pin configuration.

| Component | Connection | Arduino Pin |
|---|---|---|
| OLED display | I2C SDA | A0 |
| OLED display | I2C SCL | A1 |
| NeoPixel LED rings | Data input | D5 |
| Inner servo | PWM signal | D8 |
| Outer servo | PWM signal | A2* |
| Arcade button | Digital input | A2* |
| DFPlayer | UART transmit | TX |
| DFPlayer | UART receive | RX |
| Modulino Buttons | I2C | Modulino bus |
| Time knob | I2C | Address `0x11` |
| Target score knob | I2C | Default address |

**Important:** The current source code assigns pin A2 to both the outer servo and the arcade button. One of these components must be assigned a different available pin before operating both simultaneously.

Connect the arcade button using its COM and NO terminals. The internal pull-up resistor is enabled in the software.

Ensure that all components receive the correct supply voltage and share a common ground where required.

![Wiring Overview](docs/images/wiring.jpg)

*Wiring and electronic connections inside FarbFlitz.*

### Step 4 — Prepare the Audio Files

Prepare a MicroSD card for the DFPlayer audio module.

The software uses three audio tracks in folder `01`.

```text
microSD/
└── 01/
    ├── 001.mp3
    ├── 002.mp3
    └── 003.mp3
```

| Audio file | Purpose |
|---|---|
| `001.mp3` | Background music during gameplay |
| `002.mp3` | Positive owl sound when the target is achieved |
| `003.mp3` | Neutral sound when the target is not achieved |

Insert the prepared MicroSD card into the DFPlayer module.

### Step 5 — Assemble the Enclosure

1. Mount both LED rings inside the enclosure.
2. Install the OLED display.
3. Mount the large arcade button.
4. Install the rotary knobs and system control buttons.
5. Install the speaker and electronic components.
6. Assemble the reward drawer.
7. Install the two servo motors for locking and ejecting the drawer.
8. Secure all cables and mechanical components.

![Assembly](docs/images/assembly.jpg)

*Assembly of the FarbFlitz enclosure and reward mechanism.*

### Step 6 — Upload the Software

Transfer the main program and all required library files to the microcontroller.

Rename `main_mit_buzzer.py` to `main.py` if the program should start automatically when the microcontroller is powered on.

Restart the microcontroller to initialize the system.

### Step 7 — Test and Calibrate

Before playing the first game, verify that:

- Both LED rings display the correct colors.
- The OLED display shows the parent settings and countdown.
- Both rotary knobs adjust their corresponding values.
- The arcade button correctly detects single, double and long presses.
- Music and sound effects are played correctly.
- Both servo motors move to the correct positions.
- The reward drawer locks, unlocks and opens reliably.

Adjust the servo positions and hardware configuration if necessary.

---

**FarbFlitz — A playful combination of colors, movement, technology and discovery.**
