# Mayfly check

Checks the board rules that KiCad cannot: capacitor distances, gyro and barometer surroundings, datasheet distances, gate tracks and sense pairs. It only reads the board and changes nothing.

1. Copy `mayfly_check.py` to `Documents\KiCad\9.0\scripting\plugins`.
2. Restart the board editor.
3. Open a board and choose Tools > External Plugins > Mayfly check.

Run it as often as you like while routing. It reads the board as it is on screen, so you do not need to save first. The limits for each board are in `<board>.checks.json` next to the board.

- FAIL: breaks a rule
- LOOK: worth a look, can be fine

KiCad's own rules are in the `.kicad_dru` files. KiCad follows them live while you draw.

# Power model

`power_model.py` calculates current, voltage, duty, heat and speed from battery to propeller. Change the motor, battery or propeller at the top of the file and run it with Python and numpy. The results for the chosen parts are in `motor-board/POWER.md`.
