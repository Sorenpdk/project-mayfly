# Airframe

Printed body, arm clamps, motor mounts and legs, with carbon tube arms.

Status: **version 4** is ready for a first test print, see `mayfly_v4.png`. Open `mayfly_v4_assembled.glb` or `mayfly_v4_open.glb` in 3D Viewer to turn it around. Not flown, not printed, not load-tested. Use only `print_v4`. Version 1 was only for the look. Version 2 had ragged edges, and its front hatch screws went through the arm clamps instead of the hatch. Version 3 was the same design as now, but 45 g heavier. The first heatsink of version 4 had posts that were 1.8 mm too short: use the file from 20 December, 20:30 or later.

**Units: everything is in millimetres.** STL files carry no unit, and slicers read them as mm. Blender reads them as metres: set Scale to 0.001 when importing an STL. The `.glb` files are stored in metres, as that format requires, and open at the right size.

| | mm |
|---|---|
| With propellers | 329 x 267 |
| Body | 232 x 75 x 58, about 5 mm more than the concept in each direction |
| Motors, left to right / front to rear / diagonal | 202 / 140 / 246 |
| Room for the battery | 46 x 77 x 46 |
| Battery assumed (4x 21700, wrapped) | 44.5 x 74 x 44.5 |
| Between the two boards | 10 |

## How it holds together

- Each tube lies in a half-round seat. A clamp from below closes it at the middle line of the tube, with one M3 screw on each side
- A third M3 screw goes through the tube wall into a printed plug inside the tube. It stops the tube from turning or sliding out. The plug fills the lower half only, the motor wires use the upper half
- The arm sits on the other end of the tube with two screws of the same kind
- The rear clamps are part of the rear belly, which also carries the heatsink and the boards. The front clamps are separate
- The battery hatch is the front belly, with four screws. A quick latch can come later
- The motors use their own 16 x 16 mm pattern, with screws from below

## Screws

| Where | Screw | Pieces |
|---|---|---|
| Arm clamps, two per arm | M3x10 | 8 |
| Through the tube at the body | M3x8 | 4 |
| Through the tube in the arm, two per arm | M3x8 | 8 |
| Battery hatch | M3x10 | 4 |
| Rear belly, tail | M3x8 | 2 |
| Front to rear body, with lock nuts | M3x12 | 2 |
| Motors | M3x8 | 16 |
| Heatsink to the rear belly | M3x6 | 4 |
| Motor board to the heatsink, into 10 mm spacers | M3x10 | 4 |
| Flight controller on the spacers, with rubber grommets | M3x8 | 4 |
| Camera board | M2x6 with nuts | 4 |

- Brass heat-set inserts M3, 5.7 mm long, about 4.6 mm outside: 26 pieces. 8 in the upper body at the clamps, 6 at the covers, 12 in the tube plugs. The holes are 4.1 mm: check this against the maker's drawing before buying, they differ
- **The motor plate is 4.2 mm thick, so an M3x8 goes 3.8 mm into the motor. Measure the thread depth of the real motor first. A screw that is too long touches the windings and destroys the motor**
- Medium strength thread locker on every screw into metal. Not on plastic: it can crack it

## Carbon tubes

Tube 16 x 14 mm. Two of 64.5 mm (front) and two of 61.3 mm (rear). Push the tube into `drill_jig` against the closed end and drill:

- Lower side, 3.2 mm: at 13, 35 and 49 mm from the body end
- Upper side: mark through the small hole at 60.5 mm (front) or 57.3 mm (rear), then open it to 6.5 mm and smooth the edge for the motor wires

Carbon dust is harmful: drill wet, with a mask and a vacuum cleaner.

## Printing version 4

| File | Print | Supports |
|---|---|---|
| upper_front, upper_rear | 1 each, grey | yes |
| or upper_one_piece instead of those two | 1, grey. Stiffer, but 228 mm long: needs a 256 mm printer | yes |
| battery_hatch, belly_rear | 1 each, dark | yes |
| clamp_front_left, _right | 1 each, grey | yes |
| arm_front_left, _right, arm_rear_left, _right | 1 each, dark | yes, at the sleeve |
| visor | 1, black | yes, with a brim |
| plug_body_end_x4, plug_motor_end_x4 | 4 each | no |
| camera_plate, drill_jig | 1 each | no |
| Dummies for a test fit: heatsink, motor_board, flight_controller, lens | 1 each | no |
| motor_dummy_x4 | 4 | no |
| tube_dummy_front_x2, _rear_x2, propeller_dummy_A_x2, _B_x2 | 2 each | no, tubes with a brim |

- PETG for anything that will fly, 0.2 mm layers, 3 walls of 0.42 mm, 10% infill. The body skin is 1.3 mm, so it prints as three solid lines. PLA is fine for a test fit, but it goes soft near the warm parts
- Largest part 141 mm, without the one-piece upper body
- **Print first:** `clamp_front_right`, one tube dummy, one body plug and `arm_front_right`. They show if the fit is right before the big parts
- Propeller dummies are for show. Never put them on a motor

## Mounts for the video board and the GPS board

Both boards hang from the roof on four posts, with M2 inserts (3.2 mm hole) and M2x5 screws from below. The boards do not exist yet, so these are the limits for drawing them. The outlines are in `video_board_outline.dxf` and `gps_board_outline.dxf`, ready to import in KiCad on the Edge.Cuts layer.

| | Video board | GPS and compass board |
|---|---|---|
| Place | in the nose, behind the camera | in the tail, under the roof |
| Largest size | 44 x 34 mm | 30 x 30 mm |
| Corner radius | 2 mm | 2 mm |
| Holes, M2 | 38 x 28 mm apart, 2.2 mm | 25 x 25 mm apart, 2.2 mm |
| Parts on top, at most | 4.4 mm | 4.5 mm: antenna up, towards the sky |
| Parts below, at most | 6 mm | 4 mm |
| Keep free around each post | 3.5 mm from the hole centre | 3.5 mm |

- The compass sits about 60 mm from the battery pads, as far from the big currents as the body allows. Use brass, plastic or A4 stainless screws for the GPS board and for the two tail screws of the belly: normal steel disturbs the compass
- GPS and video board are 160 mm apart, centre to centre
- Eight M2 inserts and eight M2x5 screws are extra to the screw table
- `video_board_dummy` and `gps_board_dummy` are for the test fit

## Motor board turned

The motor board is turned 180 degrees in the body, so its battery pads face the battery. The circuit does not change, only which motor is which:

| Plug on the board | Was | Is now |
|---|---|---|
| Motor 1 (J101 to J103) | rear right | front left |
| Motor 2 (J201 to J203) | front right | rear left |
| Motor 3 (J301 to J303) | rear left | front right |
| Motor 4 (J401 to J403) | front left | rear right |

The firmware must use this table. The plugs to the flight controller now face the tail. The flight controller is turned 180 degrees as well, so its motor and CAN plugs also face the tail and both cables are short. Its USB plug then faces the battery bay. The arrow marked FRONT on the flight controller points to the front of the drone.

## Weight

| | Version 3, g | Version 4, g |
|---|---|---|
| Printed parts, PETG | 224 | 184 |
| Four tubes | 18 | 18 |
| Screws, inserts, spacers | 50 | 50 |
| Heatsink | 37 | 28 |
| **Frame together** | **329** | **280** |
| Take-off | 870 | 820 |

Thrust to weight is now about 2.6 with a full battery and 1.7 with an empty one. The plan assumed 170 g for the frame and 711 g for the drone.

More to gain, none of it decided:

| | Saves | Cost |
|---|---|---|
| ASA instead of PETG | about 29 g | needs a printer with a closed, warm chamber. Also takes more heat: about 100 C against 80 C |
| Titanium screws | about 15 g | price |
| One-piece upper body | about 5 g with its screws | 256 mm printer |

What changed: body skin 1.7 to 1.3 mm, slimmer arms, motor pods and legs, no double skin behind the visor, thinner heatsink base and fins. The heatsink cools the same within 1 C.

## Checked in the computer

- All parts are closed, and no two parts overlap
- Every screw has plastic all round under its head in the part it holds, and all round its insert in the other part
- All screws can be reached with a straight tool and end in their insert, except the joint between the body halves, which needs a short hex key through the battery opening
- The real motor board and flight controller from KiCad, with the height of their parts, fit between the heatsink, the tubes and the walls

## Not checked, or still open

- Strength: a simple hand calculation with twice the maximum thrust on one arm (10.5 N) gives at most 3.3 MPa in the carbon tube and 1.8 MPa in the plastic. PETG breaks at about 40 MPa, so flying is no problem on paper. Printed layers, screw threads, vibration and crashes are not in that number. No load test yet. The plan asks for twice the maximum thrust on each arm (about 1.1 kg). Do this before the first flight
- Nothing has been sliced or printed
- Tube sizes: 16 x 14 mm tubes vary by about 0.1 mm. The seats are 16.3 mm
- Tap test of one complete arm. The free tube is shorter now than in the calculation, because the arm reaches over it
- Camera: the board is assumed to be 25 x 24 mm. Check it against the camera we buy
- The video board and the GPS board are not designed yet. They must follow the table below. The distance sensor and the lights have no mounts yet
- Heat of the video board: the air slots in the nose are there, but nothing is calculated
- The two 5 mm wide air gaps beside the battery also carry the front motor wires
- The gyro sits on a board that is screwed to the heatsink through spacers. Only the rubber grommets keep vibration away
- Real airflow: measure it, see Cooling

## Cooling, 20 December 2026

No fan. Two paths carry the heat away:

1. **Belly heatsink**, `belly_heatsink.step`: aluminium, 62 x 58 mm with its four ears, 28 g, nine fins along the flight direction, outside the body. Four metal posts touch the motor board at its screw holes and set the gap. Soft thermal pads fill the gap
2. **Air channel**: a scoop on each side, about 13 x 24 mm, sticks out under the edge of the rear propeller. Air goes between the two boards and leaves through the side vents in front

Hottest spot on the motor board. The limit is 85 C:

| | 25 C day | 40 C day |
|---|---|---|
| Hover, 1 m/s under the belly, 2 m/s between the boards | 50 | 65 |
| Hover, half of that air | 60 | 75 |
| Cruise, 24 A | 50 | 65 |
| 45 A, fast flight | 69 | 84 |
| 45 A held in a slow climb | 81 | 96 |
| On the ground, still air, motors idling | 88 | 103 |
| On the ground, still air, motors off | 74 | 89 |

- The air speeds are assumptions, not measurements. They decide the result, so measure them with a printed body and real propellers
- On the ground there is no cooling air. Do not leave the motors idling, and switch the drone off between flights on hot days
- Firmware: start reducing motor current at 80 C on the board sensors
- Thermal pads: soft, electrically insulating, 3 W/mK or better

| Place | Size | Pad | Gap to fill |
|---|---|---|---|
| Under the MOSFETs, left and right | 2 pieces of 10 x 25 mm | 1.0 mm | 0.76 mm |
| Under the two processors, middle | 1 piece of 18 x 34 mm | 1.5 mm | 1.21 mm |

- Contact check on the first build: press the heatsink on, open it again and look for an even print in the pad on all 12 MOSFETs. Poor contact costs 5 C at 45 A if half is missing, and over 30 C if nine tenths are missing
- Only the 12 MOSFETs on the underside touch the pads. The 12 on the top pass their heat through the board, which is in the numbers below
- The pad must insulate: the MOSFETs sit at battery voltage. Anodise the heatsink as well
- The heatsink has clearance for the CAN plug, the diode D1 and the inductor L2 of the motor board. A part over 1.0 mm tall must not be moved under the raised areas
- The open channel lets in dust and wet grass: coat the boards, but keep the coating off the barometer and the plugs
- The gyro and barometer sit near this air, so they need a foam cap
