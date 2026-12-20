# Gamepad case

Status: shape chosen (centre box with bolt-on grips), shell v3 is a concept. The centre box and the grip test parts can be printed. The real grips wait for a measured gimbal.

- `grip_feel_test_left.stl` and `grip_feel_test_right.stl`: solid grips for checking how they feel in the hand. Print them flat on the joint face with about 10% infill
- `gamepad_front_layout_concept.step`: older flat front from before the grips, 148 mm between the sticks. Shell v3 uses 150 mm
- `RadioMaster_Zorro_gimbal_PLACEHOLDER.step`: simple block, 49 x 42 x 48 mm, based on the AG01 Mini and a hobbyist's measurements. Replace it after measuring a real gimbal
- `NHD-2.8-240320AF-CSXP-F.step`: our simplified model of the screen, 69.2 x 50 x 2.39 mm from its datasheet, with the cable folded under. With the clear sheet in front it sits 3.9 mm above the board, the tallest part below it is 3.3 mm

Shell v3: 213 x 135 mm, 38 mm thick in the middle, 2.4 mm walls. Seven printed parts: centre front and back, two grip fronts, two grip backs, battery door. The longest is 135 mm.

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
