# Build guide

Nothing here has been built or driven yet. Have someone qualified check it before you run it. This page covers the electronics, which both versions share. Printing, drilling and fitting are in the [racing](../racing/README.md) and [gripper](../gripper/README.md) notes.

## Check before you spend money
1. **Plate:** measure its thickness. The design assumes 2 mm.
2. **Board:** print it 1:1 and place your ESP32 (rows 25.4 mm apart), MP1584 (17 x 22 mm), XT60 and one BTS chip on it.
3. **Chips:** the marking must read BTS7960B. The pins of other chips may differ.
4. **Switch:** at least 15 A **DC** at 12 V. Measure its body against the hole in the cover.

## Battery and fuse
- Fuse: 15 A, in the battery + lead, close to the battery.
- A 2500 mAh 3C pack gives only 7.5 A continuous for the whole bot. Use it for gentle bench tests. For driving, use a 3S pack rated 25C or more.
- Unplug the battery when the bot is not in use. The switch alone leaves the XT60 side live.

## Board order
Upload `pcb/racebot_v5_2_gerbers.zip`: 2 layers, 1.6 mm, **2 oz copper**, 78 x 52.5 mm.

## Soldering order
1. BTS7960B chips, with hot air. The left pair is turned round: match pin 1 to the small triangle.
2. Resistors on the back (R11 to R18), then the small parts and the 74HC244 on the front.
3. MP1584: set it to **5.0 V** first. Put Kapton tape under it, lay it flat and solder it to the long pads.
4. ESP32 female headers, then XT60, capacitors, plugs and pin headers.

## Wiring
| Board | Goes to |
|---|---|
| XT60 | Battery, through the fuse |
| SWITCH, 2 big holes | Power switch, one wire to each side, 14 AWG |
| R+, R- | Right motors: each motor gets one R+ and one R- pad |
| L+, L- | Left motors: each motor gets one L+ and one L- pad |
| ELRS JST-XH: 5V, G, TX, RX | Receiver 5V, GND, TX, RX. Check the order on your cable |
| RGB: R, -, G, B | 5 mm common-cathode LED, longest leg in the - hole |
| BAT+ (square) and a round pad | Servo buck IN+ and IN- |
| SERVO+ (square) and a round pad | Servo buck OUT+ and OUT- |
| S1 to S4 | Base, shoulder, elbow, gripper. Signal on S, brown on - |

**Set the servo buck to 5 to 6 V before connecting SERVO+.** Never swap BAT+ and SERVO+: that puts battery voltage on the servos.

## Heat
There are no heatsinks. Rough estimates in still air:

| Current per side | Chips get hotter by |
|---|---|
| 5 A | about 42 °C |
| 7.5 A | about 85 °C |
| 10 A | about 146 °C, too hot to hold |

If the wheels stop turning, let go of the throttle within a second or two. A chip that shuts off hot starts again after you disarm, let it cool and arm.

## First power-up
1. Without the ESP32: plug in the battery through a 1 A fuse and switch on. Check XT60 polarity, then 5.0 V between 5V and G on the ELRS plug.
2. Power off, plug in the ESP32 and load `code/racebot_v5_2`.
3. For racing, set `ARM_FITTED` to `false` before loading. Wheels off the ground, arm servos unplugged. Test the arm switch and both directions, and check that the motors stop when the radio is turned off.
