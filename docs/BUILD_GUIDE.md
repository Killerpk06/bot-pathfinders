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
- For racing: 3S 2200 mAh 35C or higher with XT60, then a 30 A fuse.
- Fuse goes in the battery + lead, close to the battery.
- Unplug the battery whenever the bot is not in use. Do not use a swollen pack.

## PCB order (v4.1)
Upload `pcb/racebot_carrier_gerbers.zip`. 2 layers, 1.6 mm, **2 oz copper**, 60 x 90 mm.

## Wiring (PCB v4.1)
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

## Printing (TPU 95A, no supports)
Cover x1, tray x1, BTS stop x1, cover clamp x4. Cover needs about 133 x 190 mm of bed.

## Balance
- 2200 mAh pack: centred in its bay.
- 2500 mAh pack: against the outer (left) wall, with a filler on the inner side.
- Put tape on the bare heatsink fins next to the PCB where the strap passes.

## Driving upside down
Flip the CH6 switch: forward stays forward. Steering needs no change.
If it still pulls to one side on flat ground, lower LEFT_TRIM or RIGHT_TRIM in the code for the faster side.
