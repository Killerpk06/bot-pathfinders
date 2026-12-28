# Gripper version (PCB v5.2)

![Cover and arm lifted off the chassis](images/lift.jpg)


One PETG print closes the bot and carries the centred arm. It is screwed straight to the steel plate. PCB v5.2 sits inside.

Nothing here has been built. All results are from simulation. Have someone qualified check it before you run it.

## New holes in the steel plate

Measured from the plate's centre, seen from above with the front edge at the bottom. x runs to the right, y minus is towards the front. [`plate_holes.dxf`](3d/cad/plate_holes.dxf) has the same holes, drawn the same way round.

| For | Drill | x, y in mm |
|---|---|---|
| PCB standoffs (70 x 44.5) | 3.2 mm, 4 off | (-15, -42) (55, -42) (-15, 2.5) (55, 2.5) |
| Cover, M4 | 4.3 mm, 5 off | (-5.2, -65.2) (5.2, -65.2) (-43, -44.2) (-43, 44.2) (43, 44.2) |
| Cover, small corner screw | 2.7 mm, 1 off | (54.6, -50.2) |

In the DXF, new holes are on the NEW_HOLES layer. Check the drawing against your real plate and motors before drilling.

## Print

| Part | Material | Notes |
|---|---|---|
| cover | PETG, 5 walls, 40 % | Roof face down. Needs supports in small areas: the slope above the front window and under three feet. Bed must take 174 x 202 mm |
| arm parts, servo gear, bearing ring | PETG | Print `jaw_follow_a` twice |
| tray, windscreen, 2 pads | TPU | Tray holds the battery, buck and receiver |

Do not print the cover or arm in TPU. It would flex under the arm.
Filament: about 516 g PETG and 42 g TPU, plus supports. The three `print_all` files hold everything laid out on 256 mm beds.

## Buy

- 5 x M4 x 12 low-head screws and M4 nuts, 1 x 2.5 x 10 self-tapping screw
- 4 x M3 x 30 mm standoffs with screws and washers
- 4 x MG995 servos (turn, shoulder, elbow, gripper). Arm hardware: 6 x 625ZZ bearings, 1 x F6-14M thrust bearing, M5 bolts (shoulder, elbow, wrist), M4 bolts (links), M6 x 20 (middle)

## Fit

1. Drill the plate. Fit the standoffs, tray, battery, buck, receiver and board.
2. Press the five M4 nuts into the cover's feet. Fit the turning servo and power switch in the cover.
3. Unplug the battery lead. Lower the cover straight down over the motors, then fit all six screws from below.
4. Bolt the arm on the middle bolt. Bring its servo wires through the slot in the roof.
5. Press in the TPU windscreen. Behind it are the battery plug and the ESP32's USB socket. Bring the battery's balance lead there too if you want to charge without lifting the cover.

Wires are not in the 3D model, so check their room yourself.

## What the simulation showed

| Check | Result |
|---|---|
| Pick up a 150 g, 45 mm cube, drive, brake, place it | Works. Bot tilts under 1 degree |
| Lift 300 g at 225 mm reach, swing 45 degrees each way, set it down | Works |
| Sprint about 1.4 m in a second and stop dead, arm folded, 150 g | Tilts about 3 degrees |
| Same sprint and stop, arm folded, 300 g | Tilts about 18 degrees, then settles |
| Same sprint and stop, arm held high, 150 g | Nearly goes over, 76 degrees |
| Cover under 3 x arm and cube load | About 4.6 x margin |
| Turret, upper arm, forearm, same jolt | About 4.8 x, 9.5 x and 10.8 x margin |
| Shoulder servo, worst case | 4.6 kgf cm with 300 g, against roughly 9 to 11 stall for an MG995 |

Not simulated: screws pulling out, crashes, repeated knocks, heat, and play in the servos.

## Rules for driving it

- Fold the arm before driving. Never brake hard with it held high.
- Cube centre must be at least 180 mm from the arm's turning axis. Closer than that, the gripper hits the nose.
- Low down, turn the arm at most 10 degrees each way. At 200 mm reach or more, 20 degrees.
- Raise the arm fully before turning it to 45 degrees.
- `racebot_v5_2.ino` does not know these limits or this arm's linkage. Do not run this arm on it until the limits are added.

## Swapping to the racing version

The plate, tray and board stay. Take the four servo plugs and the switch lead off, undo the six cover screws from below, lift the cover and arm off, then fit the [racing version's](../racing/README.md) three posts and cover. The posts use four of the same holes.
