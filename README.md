# FarbFlitz

**An interactive owl that turns tidying up into a colour hunt.**

![FarbFlitz project banner](docs/images/FarbFlitz_banner.jpg)

*Physical Computing · BSc Digital Design · OST · Autumn semester 2026*

## Concept

FarbFlitz is an interactive tidying-up game for children that uses
colours, a countdown and small rewards to turn an everyday chore
into a playful experience.

The idea came from the challenge of motivating children to tidy up
their toys. Instead of presenting tidying up as a task, FarbFlitz
encourages children to complete it through play.

The owl gives children a colour and a time limit to find and put
away a matching toy. Each confirmed toy earns one point. If the
player reaches the target score, the owl unlocks a reward drawer
at the end of the game.

Adults can adjust the time per colour and the points target
before play.

## How to Play

### 1. Prepare and start

Place a small reward in the drawer and close it. With the owl powered and in standby, use the two rear knobs to set the **time per colour** and **points target**. The OLED shows both settings. Press the rear start/standby button to start the game. The drawer locks, the eyes light up and the timer starts.

<img src="docs/images/prototype-back.jpeg" alt="Back of the owl showing its labelled controls" width="260">

### 2. Find and put away a toy

Put away a toy that matches the colour of the LED eyes. The bar on the OLED shows how much time is left. When time runs out, a new colour appears. In rainbow mode, a toy of any colour counts.

<img src="docs/images/colour-indicator.jpeg" alt="Green LED eyes show the current colour and the bar on the display shows the remaining time" width="440">

### 3. Check the score and collect the reward

Hold the large top button to end the game. If the target score has been reached, the eyes turn green and the servo releases the drawer. Otherwise, the drawer stays locked. The owl returns to standby after the result.

<img src="docs/images/reward-drawer.jpeg" alt="Open reward drawer below the display, with the locking servo beside it" width="440">

## Key Interactions

| User action | Component | System response |
|---|---|---|
| Press start button | Rear button (A1) | Start the game and lock the drawer |
| Press top button once | Arcade button (A2) | Add one point and change colour |
| Press top button twice | Arcade button (A2) | Skip the current colour |
| Hold top button for at least 1.5 seconds | Arcade button (A2) | Evaluate the score and unlock the drawer if the target is reached |
| Press rear button during play | Rear button (A1) | Stop the game and return to standby |
| Rotate time knob in standby | Modulino Knob | Adjust time per colour (5–120 seconds) |
| Rotate points knob in standby | Modulino Knob | Adjust the target score (1–50 points) |

### Design Decisions

- The large arcade button provides a simple physical interaction
  for children.
- Coloured LED eyes communicate which toys to look for.
- A visual countdown bar shows the remaining time without
  requiring children to read numbers.
- The rear rotary knobs separate the parental settings from
  the main game interaction.
- The reward drawer provides a physical reward for completing
  the game successfully.
  
## Requirements

### Hardware

| Component | Quantity | Purpose |
| --- | ---: | --- |
| Arduino Nano ESP32 | 1 | Runs the game and controls the components |
| NeoPixel ring, 16 LEDs | 2 | Colour feedback through the eyes |
| Arcade button | 1 | Confirm, skip or finish |
| Start/standby button | 1 | Start or stop the game |
| Arduino Modulino Knob | 2 | Time and points settings |
| SH1106 OLED display | 1 | Settings and countdown bar |
| Servo motor | 1 | Drawer lock |
| DFPlayer Mini and compatible audio setup | 1 | Music and result sounds |
| LED diffuser | 2 | Softens the light from the eyes |
| USB-C supply, connecting wires and filament | As needed | Power, connections and enclosure |

The complete bill of materials is available in
[BOM.csv](hardware/BOM.csv).

### Software

- [MicroPython](https://micropython.org/) for Arduino Nano ESP32
- [Visual Studio Code](https://code.visualstudio.com/)
- [MicroPython for Arduino](https://github.com/ost-micropython-extension/micropython-for-arduino)
- Autodesk Fusion and OrcaSlicer were used for the enclosure. See the [3D model files](3d-models/) for the Fusion model and STL.
- OrcaSlicer for 3D printing

### Libraries

| Module | Purpose | Source |
|---|---|---|
| `machine`, `time`, `random` | Hardware control, timing and colour selection | Built into MicroPython |
| `neopixel` | LED rings | [MicroPython Documentation](https://docs.micropython.org/en/latest/library/neopixel.html) |
| `sh1106` | OLED display | [SH1106](https://github.com/robert-hh/SH1106) |
| `dfplayer` | Audio playback | [MicroPython DFPlayer](https://github.com/ubidefeo/micropython-dfplayer) |
| `servo` | Drawer locking mechanism | [picoservo](https://github.com/sandbo00/picoservo) |
| `modulino` | Rotary encoders | [Arduino Modulino](https://github.com/arduino/arduino-modulino-mpy) |

External libraries can be installed using the
[Arduino MicroPython Package Installer](https://labs.arduino.cc/en/labs/micropython-package-installer).

Further library sources can be found in the
[Arduino MicroPython Package Index](https://github.com/arduino/package-index-py).



## How to Build

1. **Print the enclosure.** Print the front and rear shells flat on their split faces. Print the drawer separately, leaving enough clearance to slide freely. The wings, ears and beak can be printed separately for colour changes. [Enclosure parts photo](docs/images/enclousure-parts.jpeg)
2. **Mount the components.** Fit the LED rings and diffusers into the eye recesses. Mount the arcade button on top, the rear controls on the back, and the display, audio components and microcontroller inside. [Inside the prototype](docs/images/internal-electronics.jpeg)
3. **Fit the drawer lock.** Position the servo so its horn blocks the drawer when locked and fully clears it when released. Check both positions before closing the enclosure.
4. **Wire the electronics.** Use the [FarbFlitz Wiring Overview](docs/images/wiring-overview.png), the pin assignments in [main.py](src/main.py) and the component documentation to connect the hardware. The [wiring photo](docs/images/wiring.jpeg) shows the actual prototype connections. Check supply and signal voltages before powering the board.

### Uploading the Code

1. Install MicroPython on the Arduino Nano ESP32 using the
   [Arduino MicroPython installation guide](https://docs.arduino.cc/micropython/first-steps/install-guide/).
2. Connect the board to your computer via USB-C.
3. Open the project in Visual Studio Code with the MicroPython
   for Arduino extension.
4. Install the required libraries listed above.
5. Upload [main.py](src/main.py) to the root directory of the board.
6. Prepare the MicroSD card for the DFPlayer Mini with the
   required audio files.
7. Restart the board to launch the program.
8. Test the buttons, rotary encoders, LED rings, OLED display,
   audio playback and drawer mechanism.

### Audio Setup

The DFPlayer Mini uses three audio tracks stored on the MicroSD card.

| Folder | Track | Purpose |
|---|---|---|
| 1 | 1 | Background music during gameplay |
| 1 | 2 | Successful game result |
| 1 | 3 | Unsuccessful game result |

The audio files must follow the naming convention required by
the DFPlayer Mini.

### Wiring Overview

The following AI-generated diagram provides an overview of how the hardware
components are connected to the Arduino Nano ESP32. It shows the
signal connections for the buttons, NeoPixel rings, servo, display,
Modulino Knobs and DFPlayer Mini.

![FarbFlitz Wiring Overview](docs/images/wiring-overview.png)

*The diagram focuses on signal connections and does not include
the complete power supply wiring.*

### Pin Assignments

| Component | Board pin / interface | Notes |
|---|---|---|
| Start/standby button | A1 | Active LOW, internal pull-up |
| Arcade button | A2 | Active LOW, internal pull-up |
| NeoPixel rings | D5 | 32 LEDs in total |
| Drawer servo | D8 | PWM, 50 Hz |
| SH1106 OLED | I2C(0) | 128 × 128 pixels |
| Modulino Knob (Time) | I2C | Address: 0x11 |
| Modulino Knob (Points) | I2C | Default library address |
| DFPlayer Mini | UART(0), TX/RX | Serial communication |

The table lists the signal assignments defined in the firmware.
Power and ground connections must be verified on the prototype.

### 3D-Printed Parts

The enclosure was designed in Autodesk Fusion and prepared for
3D printing using OrcaSlicer.

| File | Format | Purpose |
|---|---|---|
| [FarbFlitz AutoFusion.f3d](3d-models/source/FarbFlitz%20AutoFusion.f3d) | F3D | Editable Fusion model |
| [FarbFlitz OrcaSlicer.stl](3d-models/stl/FarbFlitz%20OrcaSlicer.stl) | STL | Model for 3D printing |

The enclosure consists of a front and rear shell, a reward drawer,
wings, ears, a beak and LED diffusers.



### Recommended Print Settings

| Setting | Recommendation |
| --- | --- |
| Material | PLA or PETG |
| Layer height | 0.2 mm |
| Infill | 15–20%, gyroid |
| Drawer clearance | 0.4–0.5 mm per side |
| LED diffuser thickness | About 0.6 mm |

> FarbFlitz is a student prototype, not a certified toy. Use it under adult supervision.

## Code Overview

The firmware is written in MicroPython and runs on the Arduino Nano
ESP32. The complete source code is available in [main.py](src/main.py).

The code is divided into five sections:

1. Settings – LED colours and display configuration.
2. Game state – game mode, score, countdown and user settings.
3. Hardware setup – initialisation of the connected components.
4. Game logic – colour selection, scoring, timing and evaluation.
5. Event handlers and main loop – input handling and display updates.

### How it Works

The main loop continuously checks the buttons and rotary encoders,
updates the countdown and refreshes the OLED display.

The game uses three states: STANDBY, PLAYING and EVALUATION.

Single and double button presses are distinguished using a 300 ms
click detection window. A long press of at least 1.5 seconds ends
the game and triggers the score evaluation.

If the target score has been reached, the servo unlocks the reward
drawer. After the evaluation, the system returns to standby.

### State Diagram

The following diagram shows the three game states and the
transitions between them.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> STANDBY
    STANDBY --> PLAYING: Start button
    PLAYING --> PLAYING: Single press / +1 point
    PLAYING --> PLAYING: Double press / Skip colour
    PLAYING --> PLAYING: Timer expires / New colour
    PLAYING --> STANDBY: Rear button
    PLAYING --> EVALUATION: Hold top button
    EVALUATION --> STANDBY: Score checked / Result shown
```
### Interesting Parts

- **Button interaction:** A single arcade button supports three
  different actions through single, double and long presses.

- **Rainbow mode:** The modulo operator (`%`) is used to repeat
  the seven available colours across the 16 LEDs of each ring.
  Both rings display the same repeating colour pattern.
  
## Repository Structure

- [src/main.py](src/main.py): Main firmware containing the hardware
  setup, game logic and interaction handling.
- [3d-models/](3d-models/): Editable Fusion model and printable STL file.
- [hardware/](hardware/): Bill of materials and hardware documentation.
- [`docs/images/`](docs/images/): prototype photos and detail shots. See also the [prototype overview](docs/images/banner.jpeg), [front](docs/images/prototype-front.jpeg), [side](docs/images/prototype-side.jpeg) and [rainbow mode](docs/images/rainbow-mode.jpeg) photos.

## Demonstration
[▶ Watch the demo video](docs/video/FarbFlitz.mov)

## License

[MIT License](LICENSE).

## Credits

Created for the Computer Science Seminar in the BSc Digital Design programme at OST, Eastern Switzerland University of Applied Sciences.

**Project team:** Jana G., Lorena H. and Ivo E.
