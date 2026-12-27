# Pathfinders race bot: build notes

Nothing here has been built or driven yet. Print, fit and bench-test before racing.

## Check these before you spend money
1. **BTS heatsinks:** battery off, modules apart, multimeter on continuity. Heatsink to M+, M-, B+, B- must not beep. If it beeps, the two heatsinks must not touch.
2. **ESP32:** place it on the 1:1 board print-out (or the empty board). It has holes for both common row spacings.
3. **BTS block:** measure outer face to outer face. The cradle takes 58 to 73 mm; the design assumes 64 mm.
4. **Plate thickness:** the design assumes 2 mm. The cover clamps depend on it.
5. **Print one cover clamp first** and try it on the plate edge.

## Battery
The 2500 mAh 3C pack is rated 7.5 A continuous, 12.5 A peak. Four Johnson motors can want far more on a ramp.
- With the 3C pack: 10 A fuse, bench tests and gentle driving only.
- For racing: 3S 2200 mAh 35C or higher with XT60, then a 15 A fuse, to protect the 15 A switch and the PCB.
- Fuse goes in the battery + lead, close to the battery.
- Unplug the battery whenever the bot is not in use. Do not use a swollen pack.

## PCB order (v4.4)
Upload `pcb/racebot_carrier_gerbers.zip`. 2 layers, 1.6 mm, **2 oz copper**, 60 x 90 mm.

- Battery, switch, BTS and motor copper is sized for 15 A continuous on 2 oz copper: the narrowest spot works like a 5.1 mm trace. On 1 oz it would run much hotter.
- Mounting holes are plated with a copper ring and joined to nothing, so the steel chassis is not connected to the battery.
- ESP32 footprint: SnapEDA ESP32-DEVKIT-V1, 30 pins, rows 25.4 mm (1.0 inch) apart. Measure yours before ordering: 22.86 mm boards do not fit.
- Switch: at least 15 A **DC** at 12 V or more. An AC-only rating does not count.

## Wiring (PCB v4.4)
| Board | Goes to |
|---|---|
| XT60 | Battery, through the fuse |
| SWITCH, 2 big holes | Your power switch, one wire to each side, 14 AWG |
| Big - / + pads, first pair | Right BTS B- and B+ |
| Big - / + pads, second pair | Left BTS B- and B+ |
| RIGHT / LEFT: 5V, G, EN, RP, LP | BTS VCC, GND, R_EN and L_EN tied together, RPWM, LPWM |
| RIGHT / LEFT "BTS OUT" | That BTS module's M+ and M- |
| MOTOR 1 / MOTOR 2 | The two motors on that side |
| MP1584 corners | Module flat on the board: IN+ to BAT+, IN- to BAT-, OUT+ to 5V, OUT- to GND |
| ELRS JST-XH: 5V, G, TX, RX | Receiver 5V, GND, TX, RX. Check the order on your cable |
| RGB: R, -, G, B | 5 mm common-cathode LED, longest leg in the - hole |
| ARM BUCK: BAT+, GND | Buck IN+ and IN- on the arm |
| ARM BUCK: SERVO+, GND | Buck OUT+ and OUT- |
| SERVOS S1 to S4 | Base, shoulder, elbow, gripper. Signal (orange) on SIG, brown on GND |

**Set both bucks with a multimeter before connecting them:** MP1584 to 5.0 V, arm buck to 5.5 V.
LED: red = no radio, blue = disarmed, green = drive, purple = inverted, yellow = arm mode.
Unplug the battery for storage and charging; the switch alone leaves the XT60 side live.

## First power-up
1. Before fitting the ESP32 or BTS wires, plug in the battery through a 1 A fuse. Switch on. Check XT60 polarity, then 5.0 V between 5V and G.
2. Power off, solder the ESP32, load `code/racebot_v3`.
3. Wheels off the ground: test arm switch, both directions, and that motors stop when the radio is turned off.

## Drilling the plate
Four M3 holes for the 60 x 90 mm PCB, 52 x 82 mm apart. Measured from the plate centre: X -4.5 and 47.5, Y +41 and -41. They are already in `Robo_Race_chasis_with_PCB_holes.dxf`. Lay the empty PCB on the plate to check before drilling. The sample arm needs no new holes.

## Printing
- **TPU 95A, no supports:** cover x1, tray x1, BTS stop x1, cover clamp x4. The cover needs about 133 x 190 mm of bed. Files: `racebot_printed_parts-plate-1-tpu.3mf` and `-2-tpu.3mf` (these plates may also hold the sample arm's jaw pads).
- **PETG, sample arm only:** `-3-petg.3mf` and `-4-petg.3mf`. Skip these if you are not building the sample arm.

## Switch and battery flap
- The switch sits in a recess at the back of the roof. The hole is 28 x 22 mm, a guess: **measure your switch before printing the cover.**
- To unplug the battery, bow the flap on the nose with a finger in its hole and pull the XT60 out. Leave a little slack in the battery lead.

## Fitting your own arm
- Two printed mounts bolt under the plate on the existing front clamp holes with M3 x 16 screws.
- An arm bolts to them with four M4 thumb screws. From the plate centre: X +70.3 and -70.3, Y -101 and -114 mm (front is minus Y). The mounts' top is level with the plate's top.
- The sample arm weighs about 540 g and has only a small tipping margin at full reach with a 150 g cube. Aim lighter or shorter.
- PCB side: four servo headers, plus the ARM BUCK pads for the servo supply.
- Put the new arm's joint limits into `racebot_v3.ino` before powering the servos.

## Wiring inside
Pictures: [cover off](images/open.jpg), [top](images/wiring.jpg), [rear](images/wiring_rear.jpg). Go by the labels on your real BTS modules; their terminal order in the model is a guess.

| Use | Wire | Total with spare |
|---|---|---|
| Battery, switch, BTS power and output | 14 AWG silicone | about 1.5 m |
| Motors | 18 AWG silicone | about 1.2 m |
| BTS signals | 24 AWG | about 1.3 m |
| ELRS | 26 AWG | about 0.5 m |

- Solder the BTS signal wires and front motor wires from under the PCB, before screwing it down.
- Mount the left (rear) BTS module upside down, so its power terminals are at the top.
- There is only about 5.5 mm between the BTS terminals and the roof: use very flexible silicone wire.
- The BTS block sits between the tray's front pads and the rear stop. Measure your block first; the stop moves in 3 mm steps. A dab of glue on the stop's pegs keeps it down.
- Tie the two BTS modules together so the heatsinks cannot slide into each other, and check with a multimeter that the heatsinks are not connected to any terminal.

## Balance
Calculated from the 3D model with a 2 mm steel plate. Weigh the real bot to confirm: put the front and rear wheels on two scales.

| Setup | Weight | On the rear wheels | Could tip forward when braking above |
|---|---|---|---|
| Race, no arm | about 2.4 kg | 50% | 1.45 g |
| Sample arm, no cube | about 3.0 kg | 28% | 0.72 g |
| Sample arm, 150 g cube, worst pose | about 3.1 kg | 17% | 0.44 g |

- Nothing needs to move for races.
- Moving the battery does not help with the arm: 5 mm shifts the balance by only 0.3 mm, and there is no room behind it.
- With `ARM_FITTED` set to `true` the code caps wheel power at 40% and takes 0.5 s to stop, about 0.27 g.
- On a new arm, keep the motors and the servo buck as far back as possible. Moving the 51 g buck from the arm to the rear of the plate would shift the balance back about 4 mm.

- 2200 mAh pack: centred in its bay.
- 2500 mAh pack: against the outer (left) wall, with a filler on the inner side.
- Put tape on the bare heatsink fins next to the PCB where the strap passes.

## Driving upside down
Flip the CH6 switch: forward stays forward. Steering needs no change.
If it still pulls to one side on flat ground, lower LEFT_TRIM or RIGHT_TRIM in the code for the faster side.
