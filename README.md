# Bucket Challenge

Bucket Challenge is a physical ball-throwing game. A distance sensor detects when a ball enters the bucket and sends a `POINT` message via ESP-NOW to the game controller. The controller updates the score and gives feedback through an LCD, LEDs, a buzzer and a servo.

![Finished project](docs/assets/images/hero.jpg)

▶️ **[Watch the demo video](docs/assets/video/demo.mp4)**

**Team:** [Name 1](https://github.com/username1), [Name 2](https://github.com/username2)  
**Course:** Physical Computing, OST – [Semester, Year]

---

## Table of Contents

1. [Concept](#concept)
2. [How to Play / How to Use](#how-to-play--how-to-use)
3. [Key Interactions](#key-interactions)
4. [Requirements](#requirements)
5. [How to Build](#how-to-build)
6. [Code Overview](#code-overview)
7. [Credits & License](#credits--license)
8. [Feedback and Questions](#feedback-and-questions)

---

## Concept

**Brief:** Create a physical game in which players interact with a real object and receive immediate feedback.

**Idea:** Bucket Challenge is a ball-throwing game. A distance sensor detects a ball entering the bucket. The detection is sent wirelessly to the game controller using ESP-NOW. The controller assigns the point to the active player and updates the game feedback.

**Inspiration:** [Add the inspiration or references behind the game.]

**Target audience & context:** The game is designed for [add target audience] and can be played in [add intended context/location].

**Motivation:** The project explores how physical interaction, wireless communication and immediate feedback can be combined in a game.

**Goal of the player:** Score nine points. The game progresses through three-point milestones and ends when the active player reaches nine points.

![Concept sketch](docs/assets/images/concept-sketch.jpg)

---

## How to Play / How to Use

1. **Start:** Switch on both devices. The game controller displays the game-mode selection.
2. **Choose a mode:** Press button A for single-player mode or button B for two-player mode.
3. **Play:** Throw a ball into the bucket. When the distance sensor detects the ball within the configured distance, it sends a `POINT` message to the controller.
4. **Feedback:** The controller adds one point to the active player, plays a sound and updates the LCD. The LEDs indicate the current player or the idle state. The servo movement changes with the level.
5. **Level progression:** At 3 and 6 points, the display announces the next level. At 9 points, the game ends and asks for a reset.
6. **Reset:** Press button C once to request a reset. Press it again to confirm and return to the main menu.

---

## Key Interactions

| # | User action (input) | Sensor / component | System response (output) |
|---|---------------------|--------------------|--------------------------|
| 1 | Press button A | Modulino Buttons | Starts single-player mode; LEDs turn red. |
| 2 | Press button B | Modulino Buttons | Starts two-player mode; LEDs show red and blue. |
| 3 | Press the red or blue player button | Digital input A0 or A1 | Selects the active player in two-player mode and updates the LED colour and score display. |
| 4 | Throw a ball into the bucket | Modulino Distance sensor | Detects the ball below the configured distance threshold and sends `POINT` via ESP-NOW. |
| 5 | A point is received | ESP-NOW receiver | Increases the active player's score, plays a buzzer tone and updates the LCD and servo level. |
| 6 | Press button C | Modulino Buttons | First press asks for reset confirmation; second press resets the game. |

### Program state flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> SinglePlayer: Button A
    Idle --> TwoPlayer: Button B
    SinglePlayer --> SinglePlayer: POINT received / score +1
    TwoPlayer --> TwoPlayer: POINT received / active player's score +1
    TwoPlayer --> TwoPlayer: Red or blue player button
    SinglePlayer --> GameOver: 9 points
    TwoPlayer --> GameOver: 9 points
    GameOver --> Idle: Reset confirmed
    SinglePlayer --> Idle: Reset confirmed
    TwoPlayer --> Idle: Reset confirmed
```

**Design decisions:** The distance sensor makes scoring contactless. ESP-NOW allows the sensor device to communicate wirelessly with the game controller. The LCD, LEDs and buzzer provide visual and audible feedback. The servo adds a physical response that becomes more active as the level increases.

---

## Requirements

### Hardware

The following components are identifiable from the source code. Confirm exact board models, quantities and wiring before building.

| Qty | Component | Notes |
|-----|-----------|-------|
| 1 | Microcontroller for the distance-sensor sender | Runs `main_arduino2.py`; exact model to be added. |
| 1 | Microcontroller for the game controller | Runs `main_arduino1.py`; exact model to be added. |
| 1 | Modulino Distance sensor | Connected via I²C. |
| 1 | LCD, 16×2 | I²C address `0x27`. |
| 1 | Modulino Pixels | Controls 8 LEDs. |
| 1 | Modulino Buzzer | Plays the point sound. |
| 1 | Modulino Buttons | Used for game mode selection and reset. |
| 1 | Servo motor | PWM signal on pin `A2`, 50 Hz. |
| 2 | External player buttons | Red on `A0`, blue on `A1`; internal pull-ups enabled. |
| – | Ball and bucket | Used for the physical game interaction. |
| – | Cables and power supply | Exact types and requirements to be added. |

### Software

- MicroPython firmware compatible with both microcontroller boards.
- [Arduino MicroPython Installer](https://labs.arduino.cc/en/labs/micropython-installer), if using a supported Arduino board.
- [Visual Studio Code](https://code.visualstudio.com/) with a suitable MicroPython extension, or another way to upload and run MicroPython files.

### Libraries

| Library / module | Purpose | Source |
|------------------|---------|--------|
| `modulino` | Distance sensor, pixels, buzzer and buttons | [arduino/arduino-modulino-mpy](https://github.com/arduino/arduino-modulino-mpy) |
| `lcd_i2c` | Controls the 16×2 I²C LCD | Project dependency; add the source/repository used. |
| `espnow_manager` / `micropython_utilities` | ESP-NOW communication | Add the exact library/repository version used. |
| `machine`, `time`, `random`, `math` | Hardware access, timing and calculations | Built-in MicroPython modules. |

---

## How to Build

### 1. Wiring

The code specifies the following connections. Add a wiring diagram that matches the physical setup.

![Wiring diagram](hardware/wiring/wiring-diagram.png)

| Component | Component pin / interface | Board pin / setting |
|-----------|----------------------------|---------------------|
| Distance sensor | I²C | `I2C(1)` |
| LCD | I²C | `I2C(1)`, address `0x27` |
| Servo | PWM signal | `A2`, 50 Hz |
| Red player button | Signal | `A0`, internal pull-up |
| Blue player button | Signal | `A1`, internal pull-up |
| Modulino Pixels | Modulino interface | According to Modulino library |
| Modulino Buzzer | Modulino interface | According to Modulino library |
| Modulino Buttons | Modulino interface | According to Modulino library |

> ⚠️ Verify the exact board models, power connections and connector details against the physical setup. Use a suitable power supply for the servo and a common ground with the controller.

### 2. 3D-Printed Parts

[Add details if the bucket, enclosure or other parts are 3D-printed. If no parts are 3D-printed, describe how the components are mounted and remove this section.]

### 3. Assembly

1. Connect the distance sensor to the sender board using I²C.
2. Connect the LCD, Modulino Pixels, Modulino Buzzer and Modulino Buttons to the game-controller board.
3. Connect the red and blue player buttons to `A0` and `A1`.
4. Connect the servo signal wire to `A2` and provide suitable power.
5. Position the distance sensor so that it detects a ball entering the bucket.
6. Check the wiring and power both boards.

[Add photos of the assembly and the completed setup.]

### 4. Uploading the Code

The project uses two MicroPython programs:

- `main_arduino2.py` is the distance-sensor sender. It detects the ball and sends `POINT` via ESP-NOW.
- `main_arduino1.py` is the game controller. It receives the message, manages the game and controls the display, LEDs, buzzer and servo.

1. Install compatible MicroPython firmware on both boards.
2. Open the project files in your editor and connect the corresponding board.
3. Install or copy the required libraries (`modulino`, the LCD driver and the ESP-NOW manager) to the appropriate board.
4. Upload `main_arduino2.py` to the sender board and `main_arduino1.py` to the game-controller board.
5. Make sure the ESP-NOW implementations used by both programs are compatible and that both devices can communicate.
6. Restart both boards and check the serial output for startup messages and MAC addresses.

### 5. Configuration

| Setting | File | Default | Description |
|---------|------|---------|-------------|
| `DISTANZ_GRENZE` | `main_arduino2.py` | `10` | Distance threshold in centimetres for detecting a ball. |
| `COOLDOWN` | `main_arduino2.py` | `10000` | Minimum time between detected points, in milliseconds. |
| `SERVO_MIN` | `main_arduino1.py` | `500` | Lower servo position value. |
| `SERVO_MAX` | `main_arduino1.py` | `800` | Upper servo position value. |
| `SERVO_STRECKE_MS` | `main_arduino1.py` | `1200` | Duration used for servo movement across its range, in milliseconds. |
| `SERVO_UPDATE_MS` | `main_arduino1.py` | `20` | Minimum interval between servo updates, in milliseconds. |

---

## Code Overview

```text
.
├── main_arduino1.py    # Game controller: game logic and outputs
├── main_arduino2.py    # Distance sensor: ball detection and ESP-NOW sender
└── README.md           # Project documentation
```

**Program flow:** The sender continuously reads the distance sensor. If the measured distance falls below `DISTANZ_GRENZE`, the ball is treated as detected. A new point is only sent when the sensor changes from not-detected to detected and the cooldown has elapsed. The sender broadcasts `POINT` via ESP-NOW.

The game controller listens for ESP-NOW messages. When it receives `POINT`, it calls the scoring function and awards a point to the active player. It then updates the LCD, plays a buzzer tone, checks level progression and adjusts the servo behaviour. The main loop also checks the buttons and updates timed LCD messages.

### How it works

- **Distance sensor:** Measures distance in centimetres. A value below `DISTANZ_GRENZE` is interpreted as a ball in the bucket.
- **ESP-NOW sender:** Sends `POINT` when a new ball detection is registered. A cooldown prevents repeated scoring too quickly.
- **Game controller:** Receives the point message and assigns it to the active player. It supports single-player and two-player modes.
- **LCD:** Shows the selected game mode, active player's score, level messages and reset prompts.
- **LEDs:** Show white in the main menu/reset state, red for player 1, blue for player 2 and red/blue together in two-player mode.
- **Buzzer:** Plays a tone when a point is scored.
- **Servo:** Stays in the middle for levels 1–3, moves smoothly between its limits for levels 4–6 and moves to random targets for levels 7–9.

**Interesting parts:** The sender uses edge detection (`ball_aktuell and not ball_vorher`) together with a cooldown. This helps ensure that one ball detection creates one point instead of repeatedly scoring while the ball remains in front of the sensor. The receiver uses non-blocking timing for servo movement and LCD messages so that the main loop can continue checking inputs and receiving messages.

---

## Credits & License

- [Add the authors and sources of the libraries used.]
- [Add tutorials, hardware designs or other resources you reused.]
- Thanks to [add contributors and support].

This project is licensed under the [MIT License](LICENSE). [Confirm the license and add the corresponding `LICENSE` file.]

---

## Feedback and Questions

Interested in this project or want to build your own? Open an [issue](../../issues) or get in touch: [add contact details].
