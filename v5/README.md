# v5: motor drivers on the board, arm on the cover

A separate design from the main one in this repo. **Designed and simulated, not built.** Have someone qualified check it before use.

![Bot with the arm on its cover](images/bot.jpg)

## PCB v5.2
![Board, front and back](images/pcb.jpg)

78 x 52.5 mm, two layers. **Order 2 oz copper**: the heat and current figures depend on it.

- Four BTS7960B chips soldered to the board, two per side, taken from the two IBT-2 modules
- One 74HC244 buffer, run at 3.3 V
- ESP32 DevKit V1 in the centre on female headers, USB at the board edge
- MP1584 lies flat under the ESP32. Set it to 5.0 V and solder it before the headers
- The left pair of BTS chips is turned round. Match pin 1 to the triangle

**No heatsinks.** Rough estimate in still air: about +42 C at 5 A per side, +85 C at 7.5 A, +146 C at 10 A. At a 15 to 19 A stall per side the chips last under a minute before they shut off, so let go of the throttle if the wheels stop. To reset them: disarm, let them cool, arm again.

Files: [Gerbers](pcb/racebot_v5_2_gerbers.zip) · [schematic](pcb/racebot_v5_2_schematic.pdf) · [parts list](pcb/parts_list.csv) · [KiCad](pcb)

## Cover that is also the arm base
![Cover off](images/cover_off.jpg)

One PETG print closes the bot, carries the centred arm and screws straight to the steel plate. The plate needs 10 new holes: [plate_holes.dxf](3d/cad/plate_holes.dxf). Printing, fitting, simulation results and driving rules are in the [3D notes](3d/README.md).

## Firmware
[`racebot_v5_2.ino`](code/racebot_v5_2/racebot_v5_2.ino) runs the board. **It does not have this arm's joint limits yet, so do not run this arm on it.** It has been checked with stand-in libraries only, not on an ESP32.
