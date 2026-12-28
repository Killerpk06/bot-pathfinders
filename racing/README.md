# Racing version (PCB v5.3)

![Racing version, cover and clips lifted off](images/lift.jpg)

The gripper version's chassis with a light clip-on race cover. It carries PCB v5.3, the ESP32, the battery and the buck converter. The old board and the BTS modules are gone. It is a design on screen: nothing here has been built or tested in real life.

## How the cover locks

Three PETG posts are screwed to the steel plate from below. The cover drops over them, and a spring clip (R-clip, as on RC car bodies) goes through each pin above the roof. A stiff plate under each clip spreads the pull over the soft TPU.

To take the cover off, pull the three clips and lift. No tools. The switch is in the cover, so unplug its lead before you lift it away.

This replaces the first design's four TPU hooks, which held only by their bend and by friction.

## Files

| Folder | What is in it |
|---|---|
| [`3d/print`](3d/print) | Print plates laid out as 3MF, and one STL per part, turned the way it prints |
| [`3d/cad`](3d/cad) | Whole robot, cover and posts as STEP, and `plate_holes.dxf`, the same plate as the gripper version |
| [`3d/source`](3d/source) | Editable part files |

Code: set `ARM_FITTED` to `false` in [`racebot_v5_3.ino`](../code/racebot_v5_3/racebot_v5_3.ino).

## Plate holes (mm from the plate's centre, front is -Y)

| For | Size | Where |
|---|---|---|
| PCB standoffs | 3.2 | (-15, -42) (55, -42) (-15, 2.5) (55, 2.5) |
| Front post | 4.3 | (-5.2, -65.2) (5.2, -65.2) |
| Side posts | 4.3 | (-43, 44.2) (43, 44.2) |

The other holes, apart from the motor clamps' own, are only needed for the gripper version. One plate takes either top.

## Print

About 118 g of TPU and 27 g of PETG in all, plus any supports.

| Part | Number | Plastic | How |
|---|---|---|---|
| Cover | 1 | TPU 95A | Roof down, no supports |
| Tray | 1 | TPU 95A | Supports under the antenna bar |
| Side post | 2 | PETG | Lying flat, 4 walls, 60% infill |
| Front post | 1 | PETG | Lying flat, 4 walls, 60% infill |
| Clip plate | 2 | PETG | Flat, solid |
| Front clip plate | 1 | PETG | Flat, solid |

Print the posts lying down. Standing up, the layers would run across the pull and could split.

## Buy

- 3 body clips (R-clips), about 1.5 mm wire and 25 mm long, plus spares
- 4 low-head M4 x 12 screws and 4 M4 nuts
- 4 M3 x 30 standoffs with screws for the PCB
- 1 rocker switch rated for at least 15 A DC. **Measure it before you print the cover.** The 28 x 22 mm hole is a guess.
- Thin cord to tie each clip to the cover, so it can't get lost

## Fit

1. Push an M4 nut into each post's side pocket. Screw the posts on from under the plate, with thread lock that is safe for PETG.
2. Fit the tray, battery, buck and PCB as in the gripper version. The buck may be left out for racing, since it only feeds the servos.
3. Glue the three clip plates round the pin holes on the roof.
4. Drop the cover on, then push a clip through each pin until it snaps round it.

The nose flap opens for the battery plug and USB, with the cover on.

## What the simulations gave

| Check | Result |
|---|---|
| 68 N pull on one side post (3 times the robot's weight) | Factor 6.8, target 2: pass |
| Same pull on one clip plate | Factor 4.4: pass |
| 23 N sideways on a side post | Factor 2.06: just passes. A poor print could break. |
| 23 N sideways on the front post | Factor 3.0: pass |
| Soft roof round one pin, 23 N | Factor 2.06, a rough estimate |
| Soft roof round one pin, 68 N | Factor 0.7: **fails** |
| Lifting the robot by the cover's sides, 68 N | **Fails**: the soft cover folds |
| Cover pulled with 68 N, then shaken, as rigid parts | Stays on, moves about 1 to 1.5 mm |
| Race run, ramp 107 mm high, landing on its back | Drives through all three. Only the tyres touch the ground. |

**Don't lift or carry the robot by its cover.** Hold the plate or the motors.

## Not checked

- Crashes, real vibration, heat, and screws working loose. The clip can't be pulled out by the cover, but only its own spring keeps it in the pin. Check the clips and screws before each run.
- Upside down, the posts clear flat ground by about 10 mm. A stone or kerb can hit them.
- Capacitors taller than 16 mm on the PCB may touch the roof. Wires are not modelled.
- TPU figures are typical values, not from your filament.

Have someone qualified check the design before you build or race it.
