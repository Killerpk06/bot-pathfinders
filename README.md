![Bot Pathfinders](docs/images/banner.jpg)

<p align="center">
<img src="https://img.shields.io/badge/ESP32-DevKit_V1-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/ELRS-2.4_GHz-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/DRIVE-4x_Johnson_600_rpm-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/PCB-v5.2_KiCad_7-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/BODY-3D_printed-0a0c10?style=for-the-badge&labelColor=c8f53c">
</p>

Team Pathfinders' 4WD bot, in two versions that share one steel plate, one board and the same electronics:

| [Racing version](racing) | [Gripper version](gripper) |
|---|---|
| ![Racing version](racing/images/hero.jpg) | ![Gripper version](gripper/images/side.jpg) |
| Light clip-on cover, drives on its back too | Arm in the middle, its base is the top cover |

> **Status: designed and simulated, not built yet.** The pictures of the new bot are 3D renders. Read the [build guide](docs/BUILD_GUIDE.md) before ordering, printing or drilling, and have someone qualified check it before you run it.

## Racing version
<p align="center"><img src="racing/images/turntable.gif" alt="The racing version turning as its cover lifts off" width="640"></p>

| Cover off | Upside down |
|---|---|
| ![Racing version with the cover lifted off](racing/images/lift.jpg) | ![Racing version driving upside down](racing/images/flip.jpg) |

- The 105 mm wheels stand taller than the body on both sides, so it is meant to keep driving after it topples. One switch on the radio swaps forward and reverse.
- The cover drops over three posts and is locked by three spring clips, as on RC car bodies. Pull the clips and lift: no tools.
- In simulation it drives a race run, clears a 107 mm ramp, and lands on its back and drives on.
- **Don't lift the bot by its cover.** The soft cover folds.

Files, printing and test results: [racing notes](racing/README.md)

## Gripper version
<p align="center"><img src="gripper/images/turntable.gif" alt="The gripper version turning as its cover and arm lift off" width="640"></p>

- One PETG print closes the bot, carries the arm and screws straight to the steel plate.
- In simulation it picks up a 150 g cube, drives, brakes and places it, and lifts 300 g at 225 mm reach.
- **Fold the arm before driving fast.** Braking hard with it held high nearly tips the bot over.

Files, printing, limits and test results: [gripper notes](gripper/README.md)

## Inside
![Racing version with the cover off](racing/images/open.jpg)

Board, battery, buck and receiver sit low between the motors. Wires are not in the model.

## Main board, v5.2
![Board, front and back](docs/images/pcb.jpg)

78 x 52.5 mm, two layers, **2 oz copper**. Both versions use it.

| | |
|---|---|
| Power in | XT60, 3S LiPo, switch on the cover |
| Brain | ESP32 DevKit V1, 30-pin, on headers, USB at the board edge |
| Drive | 4x BTS7960B soldered on, two per side, with one 74HC244 buffer |
| Radio | ELRS receiver on a 4-pin JST-XH |
| Arm | 4x 3-pin servo headers, pads for the servo buck |
| Logic supply | MP1584 set to 5 V, flat under the ESP32 |
| Status | RGB LED |

Files: [Gerbers](pcb/racebot_v5_2_gerbers.zip) · [schematic](pcb/racebot_v5_2_schematic.pdf) · [parts list](pcb/parts_list.csv) · [KiCad project](pcb)

## Radio
| Channel | Drive mode | Arm mode |
|---|---|---|
| CH1 | Steer | Base |
| CH2 | Throttle | Shoulder |
| CH3 | Steering sensitivity | Elbow |
| CH4 | Arm / disarm | Arm / disarm |
| CH5 | Low = drive | High = arm |
| CH6 | Upside-down (racing) | |
| CH7 | | Gripper |

LED: red = no radio, blue = disarmed, green = drive, purple = upside-down, yellow = arm.

Flash [`code/racebot_v5_2`](code/racebot_v5_2/racebot_v5_2.ino) from the Arduino IDE with the **AlfredoCRSF** and **ESP32Servo** libraries.

- **Racing:** set `ARM_FITTED` to `false`.
- **Gripper:** the code still has the joint limits of an older arm. Leave the arm servos unplugged until this arm's limits are added.

## What's here
| Folder | Contents |
|---|---|
| [`racing`](racing) | Racing version: notes, print files, CAD, editable parts |
| [`gripper`](gripper) | Gripper version: notes, print files, CAD, editable parts |
| [`pcb`](pcb) | KiCad files, Gerbers, schematic, parts list, STEP |
| [`code`](code) | ESP32 firmware for both versions |
| [`tools`](tools) | Scripts that generate and check the PCB |
| [`docs`](docs) | Build guide and pictures |

## Where it started
| | |
|---|---|
| ![First race bot on dirt](docs/images/v1-dust.jpg) | ![First race bot close up](docs/images/v1-close.jpg) |

## Team Pathfinders
**V Pranav Kumar** ([@Killerpk06](https://github.com/Killerpk06)) · **Muthiah Karthik S** ([@Karthik12357](https://github.com/Karthik12357)) · **Balaji T** ([@Balaji3476](https://github.com/Balaji3476))
