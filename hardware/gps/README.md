# GPS and compass board

u-blox MAX-M10S GPS with a passive patch antenna, and an ST LIS2MDL compass.
No processor: the flight controller reads both. 30 x 30 mm, in the tail.

Status: **schematic, first draft.** Not placed, not routed. Do not order.

## Plug (same order as J6 on the flight controller)

1 +5V_GPS (0.4 A limit on the flight controller), 2 FC_TX (to GPS RXD),
3 FC_RX (from GPS TXD), 4 MAG_SCL, 5 MAG_SDA, 6 GND.
Straight cable, pin 1 to pin 1. The compass pull-ups are on the flight controller.

## Parts

- TPS7A2033 low-noise regulator: 5 V to 3.3 V.
- MAX-M10S: has its own amplifier and filter, so a passive patch antenna goes
  straight onto RF_IN. 3.3 V I/O (VIO_SEL open). V_BCKP tied to VCC: no backup
  battery, so every start is a cold start. 100 ohm in the UART lines.
  Its I2C pins can be joined to the compass bus with two 0 ohm links (not mounted).
- LIS2MDL compass, I2C address 0x1E: CS tied high, 220 nF on C1,
  10k on the unused DRDY pin.
- Test pads: 3.3 V, TIMEPULSE, RESET, SAFEBOOT, GND.

## Layout notes for later

- Patch antenna on top, facing up. Everything else underneath.
- RF_IN: 50 ohm track, short, no vias.
- Compass away from the regulator, the plug and any current loop.
  Brass, plastic or A4 screws only.

## Checks done

- KiCad ERC: 0 errors, 1 warning (the patch antenna footprint is not drawn yet).
- Pins compared with the MAX-M10S and LIS2MDL pin tables; nets match.

## Not done / open

- Patch antenna part (18 x 18 mm, L1) not chosen, so its footprint is not drawn.
  A 25 mm patch would hit the 25 x 25 mm screw pattern.
- Not placed, not routed (on purpose).
