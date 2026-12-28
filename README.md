![Bot Pathfinders](docs/images/banner.jpg)

<p align="center">
<img src="https://img.shields.io/badge/ESP32-DevKit_V1-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/ELRS-2.4_GHz-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/DRIVE-4x_Johnson_600_rpm-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/PCB-KiCad_7-0a0c10?style=for-the-badge&labelColor=c8f53c">
<img src="https://img.shields.io/badge/BODY-3D_printed_TPU-0a0c10?style=for-the-badge&labelColor=c8f53c">
</p>

The second build of Team Pathfinders' race bot. The H-plate, motors and wheels stay. The perfboard, loose wiring and tape go: in their place are one carrier PCB, a clip-on TPU cover and a gripper arm that comes off for races.

> **Status: designed, not built yet.** The pictures of the new bot are 3D renders. Read the [build guide](docs/BUILD_GUIDE.md) before ordering, printing or drilling.

<p align="center"><img src="docs/images/turntable.gif" alt="The bot turning as its cover lifts off" width="640"></p>

## Right way up, or not
| Cover off | Upside down |
|---|---|
| ![Bot with the cover lifted off](docs/images/lift.jpg) | ![Bot driving upside down](docs/images/flip.jpg) |

The 105 mm wheels stand taller than the body on both sides, so it is meant to keep driving after it topples. One switch on the radio swaps forward and reverse.

## Inside
![Bot with the cover removed and all wiring in place](docs/images/open.jpg)

![Wiring from above, front at the bottom](docs/images/wiring.jpg)

- Battery low in the middle, with the PCB above it
- The two BTS7960 modules face each other as one block in a printed cradle
- Cover held by four outside clamps
- Power switch on the cover, and a flap for unplugging the battery

## Carrier PCB
![PCB, top and bottom copper](docs/images/pcb.png)

<p align="center"><img src="docs/images/pcb_back.png" alt="Back of the board with the Pathfinders crest" width="380"></p>

60 x 90 mm, two layers, 2 oz copper. Everything plugs in:

| | |
|---|---|
| Power in | XT60, 3S LiPo, switch on the cover |
| Brain | ESP32 DevKit V1, 30-pin |
| Radio | ELRS receiver on a 4-pin JST-XH |
| Drive | 2x BTS7960 modules, pads for all four motors |
| Arm | 4x 3-pin servo headers, plug for an 8 A servo buck |
| Logic supply | MP1584 set to 5 V |
| Status | RGB LED |

Files: [Gerbers](pcb/racebot_carrier_gerbers.zip) · [schematic](pcb/racebot_carrier_schematic.pdf) · [parts list](pcb/parts_list.csv) · [KiCad project](pcb)

## Gripper arm
![Sample gripper arm fitted to the bot](docs/images/arm.jpg)

A sample arm with four MG995 servos, for pick-and-place events. It bolts to two small mounts at the front and comes off with four thumb screws. The final arm is still to be designed.

## Next version: v5
![v5 with the arm on its cover](v5/images/bot.jpg)

A separate design, also not built yet: the BTS7960 chips sit on a smaller 78 x 52.5 mm board, and the top cover is also the base of a centred arm. See [`v5`](v5).

## Radio
| Channel | Drive mode | Arm mode |
|---|---|---|
| CH1 | Steer | Base |
| CH2 | Throttle | Shoulder |
| CH3 | Steering sensitivity | Elbow |
| CH4 | Arm / disarm | Arm / disarm |
| CH5 | Low = drive | High = arm |
| CH6 | Upside-down | |
| CH7 | | Gripper |

LED: red = no radio, blue = disarmed, green = drive, purple = upside-down, yellow = arm.

Flash [`code/racebot_v3`](code/racebot_v3/racebot_v3.ino) from the Arduino IDE with the **AlfredoCRSF** and **ESP32Servo** libraries. Set `ARM_FITTED` to `false` for races.

## What's here
| Folder | Contents |
|---|---|
| [`code`](code) | ESP32 firmware |
| [`pcb`](pcb) | KiCad files, Gerbers, schematic, parts list, STEP |
| [`3d/print`](3d/print) | Cover, tray, clamps: TPU 95A |
| [`3d/sample_arm`](3d/sample_arm) | Sample arm: PETG, TPU jaw pads |
| [`3d/cad`](3d/cad) | Assembly STEP and plate drawing with the PCB holes |
| [`3d/source`](3d/source) | Editable part files |
| [`tools`](tools) | Scripts that generate and check the PCB |
| [`v5`](v5) | Next version: PCB v5.2, cover-base arm, firmware |
| [`docs`](docs) | Build guide and pictures |

## Where it started
| | |
|---|---|
| ![First race bot on dirt](docs/images/v1-dust.jpg) | ![First race bot close up](docs/images/v1-close.jpg) |

## Team Pathfinders
**V Pranav Kumar** ([@Killerpk06](https://github.com/Killerpk06)) · **Muthiah Karthik S** ([@Karthik12357](https://github.com/Karthik12357)) · **Balaji T** ([@Balaji3476](https://github.com/Balaji3476))
