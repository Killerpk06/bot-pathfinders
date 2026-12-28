![Bot Pathfinders](docs/images/banner.jpg)

<p align="center">
<img src="https://img.shields.io/badge/ESP32-DevKit_V1-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/ELRS-2.4_GHz-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/DRIVE-4x_Johnson_600_rpm-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/ARM-4x_MG995-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/PCB-v5.2_KiCad_7-0a0c10?style=for-the-badge&labelColor=c8f53c">
</p>

Team Pathfinders' 4WD bot with a gripper arm in the middle. The top cover is also the arm's base and screws straight to the steel chassis. The motor drivers sit directly on one small board.

> **Status: designed and simulated, not built yet.** The pictures of the bot are 3D renders. Read the [build guide](docs/BUILD_GUIDE.md) before ordering, printing or drilling, and have someone qualified check it before you run it.

<p align="center"><img src="docs/images/turntable.gif" alt="The bot turning as its cover and arm lift off" width="640"></p>

## Arm on the cover
| Fitted | Lifted off |
|---|---|
| ![Bot from the side](docs/images/side.jpg) | ![Cover and arm lifted off the chassis](docs/images/lift.jpg) |

One PETG print closes the bot and carries the arm. In simulation:

| Test | Result |
|---|---|
| Pick up a 150 g cube, drive, brake, place it | Works, tilts under 1° |
| Lift 300 g at 225 mm reach, swing 45° each way | Works |
| Sprint and stop dead, arm folded, 150 g | Tilts 3° |
| Same stop, arm folded, 300 g | Tilts 18°, then settles |
| Same stop, arm held high, 150 g | Tilts 76°, nearly falls over |

**Fold the arm before driving fast.** The other limits are in the [3D notes](3d/README.md).

## Inside
![Bot with the cover and arm removed](docs/images/open.jpg)

Board, battery, buck and receiver sit low between the motors. Wires are not in the model.

## Main board, v5.2
![Board, front and back](docs/images/pcb.jpg)

78 x 52.5 mm, two layers, **2 oz copper**.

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
| CH7 | | Gripper |

LED: red = no radio, blue = disarmed, green = drive, yellow = arm.

Flash [`code/racebot_v5_2`](code/racebot_v5_2/racebot_v5_2.ino) from the Arduino IDE with the **AlfredoCRSF** and **ESP32Servo** libraries.

> **The code still has the joint limits of an older arm.** Leave the arm servos unplugged until this arm's limits are added.

## What's here
| Folder | Contents |
|---|---|
| [`code`](code) | ESP32 firmware |
| [`pcb`](pcb) | KiCad files, Gerbers, schematic, parts list, STEP |
| [`3d/print`](3d/print) | Print plates and STL files |
| [`3d/cad`](3d/cad) | Assembly STEP, cover STEP, hole template for the plate |
| [`3d/source`](3d/source) | Editable part files |
| [`tools`](tools) | Scripts that generate and check the PCB |
| [`docs`](docs) | Build guide and pictures |

## Where it started
| | |
|---|---|
| ![First race bot on dirt](docs/images/v1-dust.jpg) | ![First race bot close up](docs/images/v1-close.jpg) |

## Team Pathfinders
**V Pranav Kumar** ([@Killerpk06](https://github.com/Killerpk06)) · **Muthiah Karthik S** ([@Karthik12357](https://github.com/Karthik12357)) · **Balaji T** ([@Balaji3476](https://github.com/Balaji3476))
