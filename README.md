
# FarbFlitz

**An interactive owl that turns tidying up into a playful colour hunt.**

<!-- Insert project banner here -->
<!-- ![Project Banner](docs/images/banner.jpg) -->

Physical Computing · Digital Design · OST · HS26

## Concept

Tidying up can feel like a chore, especially for children. Our interactive owl transforms this everyday task into a playful experience by combining colour recognition, time challenges and physical rewards.

The owl encourages children to find and put away toys matching a randomly selected colour. Each successful round earns a point. Once enough points have been collected, a reward drawer can be unlocked.

Parents can customise the game by adjusting the time available per colour and the number of points required to receive a reward.

The project combines physical interaction, light, sound and mechanical movement within a 3D-printed owl-shaped enclosure.

<!-- ![Product Overview](docs/images/prototype-front.jpg) -->

## How to Play

### 1. Prepare the Game

- Place a small reward inside the reward drawer.
- Adjust the countdown duration using the time knob.
- Set the required number of points using the points knob.

<!-- ![Configuration Knobs](docs/images/controls-back.jpg) -->

### 2. Start the Game

Turn on the owl using the power button.

The game then starts:

- A random colour appears on the LED ring.
- The countdown begins.
- The reward drawer is locked by the outer servo.

### 3. Find and Collect Toys

Find a toy matching the displayed colour and put it away before the countdown expires.

Press the large button once to confirm that a matching toy has been found. One point is awarded, a new colour is displayed and the countdown restarts.

If no matching toy is available, double-press the button to skip the current colour without receiving a point.

When the countdown expires, the game automatically continues with another colour.

<!-- ![Gameplay](docs/images/gameplay.jpg) -->

### 4. Finish the Game

Press and hold the large button to end the game.

The owl evaluates the collected points and turns off the colour indicator.

If the required number of points has been reached, the reward drawer is unlocked and pushed open by a servo mechanism.

Possible rewards include:

- Stickers
- Sweets
- Collectible cards
- Reward vouchers

<!-- ![Reward Drawer](docs/images/reward-drawer.jpg) -->

## Interactions

### Power Button on the backside

Turns the device on and off.

When switched on, the game starts immediately. Switching the device off stops the music and terminates operation.

### Colour Indicator

The LED ring displays a randomly selected colour from a predefined list:

- Red
- Yellow
- Blue
- Green
- Orange
- Pink
- Violet
- Rainbow

In rainbow mode, multiple colours are displayed simultaneously. Any toy can be collected, regardless of its colour.

### Main Button

The large button on top of the owl supports three different interactions:

| Interaction | Action | Points |
| --- | --- | --- |
| Single press | Confirm a matching toy and continue | +1 |
| Double press | Skip the current colour | +0 |
| Long press | End the game and evaluate the score | — |

Both single and double presses trigger a new colour and restart the countdown.

### Countdown Indicator

The countdown indicator provides visual feedback about the remaining time for the current colour.

Once the time expires, the owl automatically selects another colour.

### Time Knob

The time knob on the backside allows parents to adjust the countdown duration for each colour.

### Points Knob

The points knob on the backside defines how many points must be collected to unlock the reward drawer.

### Reward Mechanism

The reward drawer uses a servo motor:

The servo rotates approximately 90 degrees and pushes the drawer forward.

<!-- ![Servo Mechanism](docs/images/servo-mechanism.jpg) -->

## Requirements

### Hardware

| Component | Quantity | Purpose |
| --- | ---: | --- |
| Arduino Nano ESP32 | 1 | Controls game logic and electronic components |
| NeoPixel LEDs ring | 2 | Visual feedback and illuminated eyes |
| Arcade button | 1 | Main game interaction |
| On/off button | 1 | Power control |
| Modulino Knob | 2 | Time and points configuration |
| Servo motor | 2 | Drawer locking and opening |
| DFPlayer Mini | 1 | Music and sound feedback |
| SH1106 OLED Display | 1 | Displays remaining time a a loading display or the parental section|
| USB-C power cable and adapter | 1 | Powers the electronic components |
| Connecting wires | As required | Electrical connections |
| PLA filament | As required | 3D-printed enclosure |
| LED diffuser | 2 | Softens the light emitted by the LED rings |


### Software

- Development environment compatible with the selected microcontroller
- Required libraries for LED rings, servo motors and audio
- Project source code located in the `src/` directory
- I2C adress change python file for changing the I2C address of one knob
- CAD software for enclosure design
- Slicing software for 3D printing

<!-- TODO: Add programming language, development environment and exact library dependencies. -->

## How to Build

### 1. 3D Print the Enclosure

The enclosure consists of three main parts:

- Front shell
- Rear shell
- Reward drawer

The owl's wings, ears and beak can be printed separately to allow different material colours and simplify assembly.

The front and rear shells are designed to be printed flat on their split faces, reducing the need for support material.

The reward drawer is printed separately and requires sufficient clearance to move freely.

#### Recommended Print Settings
<!-- TODO: Find out with the final file if every settings are correct -->
| Setting | Recommendation |
| --- | --- |
| Material | PLA or PETG |
| Layer height | 0.2 mm |
| Infill | 15–20% |
| Infill pattern | Gyroid |
| Drawer clearance | 0.4–0.5 mm per side |
| LED diffuser thickness | Approx. 0.6 mm |

<!-- ![3D Printed Components](docs/images/enclosure-parts.jpg) -->

### 2. Install the Electronic Components
<!-- TODO: Find out if the installation is as described. -->
- Insert the LED rings into the circular eye recesses.
- Place translucent diffusers in front of the LED rings.
- Mount the arcade button on top of the enclosure.
- Install the power switch and both potentiometers on the back.
- Install the countdown indicator and audio component.
- Secure the microcontroller inside the enclosure.

### 3. Assemble the Reward Mechanism
<!-- TODO: Just the one servo needs to be updated  -->
Mount the outer servo near the drawer opening. Its servo horn acts as a mechanical barrier that prevents the drawer from opening.

Mount the inner servo at the back of the drawer compartment. Attach a lever that pushes the drawer forward when the servo rotates.

Before completing the assembly, make sure that:

- The drawer moves freely.
- The outer servo locks the drawer correctly.
- The outer servo completely clears the drawer before the inner servo moves.
- Both servos operate without mechanical interference.

<!-- ![Internal Assembly](docs/images/internal-assembly.jpg) -->

### 4. Connect the Electronics

Connect all electronic components to the microcontroller according to the wiring diagram.

Verify the pin assignments, component voltages and power supply requirements before powering on the device.

<!-- ![Wiring Diagram](docs/images/wiring-diagram.png) -->

<!-- TODO: Add wiring diagram and pin assignments based on the final source code. -->

### 5. Install the Software

1. Clone or download this repository.
2. Open the source code located in the `src/` directory.
3. Install the required libraries and development tools.
4. Connect the microcontroller to your computer.
5. Upload the source code to the microcontroller.
6. Test the individual components.

<!-- TODO: Add specific installation instructions for the selected microcontroller. -->

### 6. Test and Calibrate

Before closing the enclosure, verify the following functions:

- Automatic game start
- Random colour selection
- Rainbow mode
- Countdown functionality
- Single, double and long button presses
- Point tracking
- Time and points configuration
- Reward drawer logic
- Audio playback
- Power-off behaviour

This device is a student prototype and is not a certified children's toy. It should be used under adult supervision.

## Repository Structure
<!-- TODO: Adapt the structure. -->
```
.
├── README.md
├── LICENSE
├── src/
│   └── Source code
├── docs/
│   └── images/
└── hardware/
    └── 3D print files
```

- `src/` — Project source code
- `docs/` — Documentation and images
- `hardware/` — CAD models and 3D-print files
- `LICENSE` — MIT License

## License

This project is intended to be released under the MIT License.

See the [LICENSE](LICENSE) file for details.

## Credits

Developed as part of the Computer Science Seminar within the Bachelor of Science in Digital Design at OST – Eastern Switzerland University of Applied Sciences.

### Project Team

- Jana G.
- Lorena H.
- Ivo E.

<!-- TODO: Add team members and third-party resources. -->
