# Gamepad case

Status: **complete printable gamepad, grips version 4** (21 December 2026). The centre box is printed. The grips are new and not printed yet. The gimbal is still a placeholder: see "Grips" below.

Open `gamepad_assembled.glb` or `gamepad_exploded.glb` in 3D Viewer to turn it around. Units: mm in every STL and STEP file, metres in the GLB files (as that format requires).

- `grip_feel_test_left.stl` and `grip_feel_test_right.stl`: old solid grips, replaced by `grips/`. Their surface had stepped bands and ragged ribs from the way they were made, and they had no way to fix them to the box. Keep only for comparison
- `gamepad_front_layout_concept.step`: older flat front from before the grips, 148 mm between the sticks. Shell v3 uses 150 mm
- `RadioMaster_Zorro_gimbal_PLACEHOLDER.step`: simple block, 49 x 42 x 48 mm, based on the AG01 Mini and a hobbyist's measurements. Replace it after measuring a real gimbal
- `NHD-2.8-240320AF-CSXP-F.step`: our simplified model of the screen, 69.2 x 50 x 2.39 mm from its datasheet, with the cable folded under. With the clear sheet in front it sits 3.9 mm above the board, the tallest part below it is 3.3 mm

Whole gamepad: 213 x 136 x 43 mm, 2.4 mm walls. Printed parts: centre front and back, battery door, six button caps, kill cap and ring, two grip fronts, two grip backs and four gimbal clamps. The longest is 135.5 mm.

## Centre box

In `centre_box/`. `centre_box.step` is the whole box for editing in a CAD program, the STL files are turned the right way up for printing.

- Print: PETG, 0.2 mm layers, 3 walls, 20% infill, normal supports from 40 degrees. Brim on the battery door. Print `button_cap_x6` six times
- Screws: four M3 x 25 from the back through the board
- Heat-set inserts: M3, 4.0 mm holes, about 5.7 mm long. Four in the front part for the board, four in the lugs for the grips
- Screen: a clear sheet 69 x 50 x 1 mm goes in first, then the screen panel behind it
- Status lights: 2 mm clear rod, about 8 mm long, pushed through the tubes
- The kill ring is glued into its groove
- Antenna: RP-SMA bulkhead socket in the 6.5 mm hole

## Case in the KiCad 3D view

`kicad_3d/` holds the models that the board shows in KiCad: CASE1 is the front part with buttons and screen, CASE2 the back part with the battery door, CASE3 the grips and sticks. They are 3D-only: no copper, not in the parts list or the placement file.

## Grips

In `grips/`, turned the right way for printing. Same shape as the shell v3 grips you held, but made again from scratch: smooth surface, no ribs, and every hole, post and joint cut exactly. Each grip is a front and a back, split at the same height as the centre box (17 mm below the top) with the same lip and groove.

How it holds together:
- The grip back hangs on the two lugs of the centre back: two M3 x 10 countersunk screws from below into the lug inserts
- The grip front is screwed to the grip back with three M3 socket-head screws from below into inserts in the front: M3 x 16 at the top corner, M3 x 20 at the tip and next to the box. All screw tips end 6 mm into the insert
- The gimbal flange is pressed against the inside of the front by two printed clamps per grip, each held by one M3 x 6 thread-forming screw. If the real gimbal is different, reprint only the clamps (and maybe the grip front)
- The arm switch sits in the right grip: 6.5 mm hole with a 14.4 mm recess for its nut. The left grip has no hole
- The vibration motor (10 x 2.7 mm coin) sits in a ring in the right grip back, with a slot for its wires
- Cables run from the grips into the box through its side windows. The grips are open toward the box

| Part | Print | Notes |
|---|---|---|
| grip_front_left / right | joint face down, supports from the build plate only (they stand inside the open grip) | 53 x 136 x 17 mm |
| grip_back_left / right | outer side down, lip up, supports from the build plate under the curved edges, brim | 53 x 135 x 27 mm |
| gimbal_clamp_x4 | flat, no supports | 4 pieces in one file |

PETG, 0.2 mm layers, 3 walls, 20% infill, as the centre box. About 110 g of plastic for the four grip parts.

Buy for the grips: 4 x M3 x 10 countersunk, 2 x M3 x 16 and 4 x M3 x 20 socket head, 4 x M3 x 6 thread-forming for plastic, 6 x M3 heat-set inserts (4.0 mm hole, about 5.7 mm long).

Assembly: inserts into the grip fronts, gimbal into the front, clamps on, arm switch in, cables through the box window, grip back on, three screws, then the two screws into the lugs.

Checked in the model (`source/chk.py`): no part overlaps another; grips 0.3 mm from the centre box; switch 0.3 mm from the grip; gimbal placeholder 0.8 mm from the grip back; the check finds the overlap when a grip is moved 0.5 mm on purpose. Not printed, not fitted, strength not tested.

Still open:
- **Gimbal: the grips are drawn for a placeholder** (RadioMaster AG01 Mini, 49 x 42 x 48 mm from the listing, flange assumed 42 x 49 x 3 mm). Measure the real gimbal: flange size and thickness, body size, how far the stick moves. A flange up to 3 mm wider or 1 mm longer still fits; anything bigger needs a new grip front
- Arm switch: drawn for a mini toggle with an M6 bushing and a 12.8 x 7 mm body. The wall under its nut is 1.4 mm
- Which grip gets the arm switch: drawn on the right
- Only 1.3 mm of plastic is left above the clamp screw holes. Do not use screws longer than M3 x 6

## Files

- `gamepad_v4.png`, `gamepad_v4_exploded.png`: pictures. `gamepad_assembled.glb`, `gamepad_exploded.glb`: whole gamepad with placeholder gimbals, switch and vibration motor
- STEP files: in `mayfly_gamepad_v4.zip` (not in the repository: the grip STEP files are 30 MB each). The centre box parts are real CAD solids. The grips are made of flat facets from the mesh: fine for checking fits and for adding holes, not for changing the curved shape. Change the shape in `source/grip.py` instead
- `source/`: the scripts that make the grips (`build_grips.py`), check them (`chk.py`) and write these files (`export.py`)
