# Gamepad

STM32G431, SX1280 radio, charger and screen. First board to build.

Status: 100 x 84 mm, four layers. Fully routed, design rule check without errors. Circuit reviewed against the datasheets, not ready to order.

Layers: signals and ground on top, ground, 3.3 V, ground and signals at the bottom. Meant for JLCPCB stackup JLC04161H-7628.

Open `gamepad.kicad_pro` in KiCad. Our own symbols and footprints are in `../library`.

## Plugs

- Vibration motor J7: JST ZH, 1.5 mm. Arm switch J5: JST PH, 2 mm. They differ on purpose: swapped, the switch could short the 3.3 V supply
- Left and right stick, J3 and J4, use the same plug. Both are labelled on the board, and the firmware must check them
- The battery holder is polarized, and + and - are printed on the back

## For the firmware

- Setup asks the user to move each stick once. Swapped stick plugs must be noticed there
- Store the stick limits per gamepad. Never build them into the code
- Average many stick readings, for example 16 per sample at 8,000 samples per second
- Ignore the menu while the drone is armed
- Lower the radio power while disarmed, and dim the screen while armed

## Still open

- Antenna track: 0.32 mm wide for 50 ohm. Check the width in JLCPCB's impedance calculator before ordering
- Gimbal connector, voltage and pin order: J3 and J4 are placeholders until a RadioMaster Zorro gimbal is measured
- Battery: the holder (Keystone 1042P) is drawn for a cell of 68.9 mm. Check the length of a protected cell before buying
- Firmware: set `UCPD1_DBDIS` first thing after a restart, before `PWR_HOLD`. Otherwise 5.1k pull-downs can appear on PB4 (radio busy) and PB6 (buzzer)
- Status LEDs: check which side is the anode in the LTST-C195KGJRKT drawing
- Screen: buy the Newhaven NHD-2.8-240320AF-CSXP-F in revision 1B (December 2024 or later). Older ones have no SPI. Check the fold of the cable on a real panel
- Part numbers: C38, C42 and J1 still need an LCSC number. Check stock of everything on the day of ordering
- Battery: check that the plus contact of a protected cell reaches the polarized holder. A flat-top cell may not
