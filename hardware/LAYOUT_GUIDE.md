# Layout guide

The numbers and reasons behind `BOARD_RULES.md`. Collected on 20 December 2026. **A datasheet always wins over this guide.** If a datasheet and a rule here disagree, follow the datasheet and write down why.

Where each check happens:

- **K**: KiCad checks it live while routing, from the `.kicad_dru` file
- **M**: the Mayfly check, `tools/mayfly_check.py`
- **H**: checked by a person or by Claude

## What JLCPCB can make, four layers

| | JLCPCB limit | Our rule | Check |
|---|---|---|---|
| Track and gap, 1 oz outside | 0.09 mm | 0.15 mm at least, 0.2 mm normal | K |
| Track and gap, 2 oz outside (motor board) | 0.15 mm | 0.15 mm at least | K |
| Via, hole / outside | 0.15 / 0.25 mm, 0.2 mm hole preferred | 0.3 / 0.5 mm. Motor board 0.25 / 0.5 mm | K |
| Via to track | 0.2 mm | 0.25 mm from the hole | K |
| Hole to hole | 0.2 mm between vias, 0.45 mm between pads | the same | K |
| Copper to board edge | 0.2 mm when routed, 0.4 mm with V-cut | 0.3 mm | K |
| Solder mask between pads | 0.10 mm, 0.20 mm with 2 oz copper | the same | H |
| Text | 1.0 mm high, 0.15 mm lines, 0.15 mm from pads | the same | K |
| Inner copper | 0.5 oz standard, 1 and 2 oz possible | 2 oz on the motor board | H |
| Vias inside pads | filled and capped, costs extra on four layers | motor board only | H |
| Controlled impedance | +/- 10% | antenna track | H |

Assembly: parts on both sides need JLCPCB's standard service. That service needs 5 mm edge rails and 1 mm fiducials, at least 3.35 mm from the edge. Smallest part is fine: we use 0402. The boards have rounded corners and plugs at the edge, so plan the rails before ordering.

## Capacitors at the supply pins

1. One 100 nF for every supply pin, as close as possible. (M: 2 mm)
2. Smallest value closest, larger ones further out. (M)
3. What counts is the whole loop: pin, capacitor, ground and back. A via beside the pad matters as much as the distance. (M: ground via within 1 mm)
4. The package matters more than the value. In the same package, 100 nF and 1 uF behave almost alike at high frequency. That is why we use 0402. Smaller values than 100 nF add little.
5. If two capacitors are the same size and cannot both be closest, the order between them hardly matters. Keep the 100 nF closest anyway: it is our rule and costs nothing.
6. Large capacitors (10 uF) can sit further out. They refill the small ones.

## Impedance matching

Matching for the most power is only needed for the radio. Power tracks want the opposite: as little resistance and loop area as possible.

| Signal | Needs matching? | What we do |
|---|---|---|
| Antenna, 2.4 GHz | Yes, 50 ohm | Matching parts between the radio chip and the antenna, as in Semtech's reference design. Track about 0.3 mm wide over unbroken ground. Have JLCPCB's calculator confirm the width: their stackup data gives 0.30 mm, ours is drawn 0.32 mm |
| USB, 12 Mbit/s | 90 ohm is the standard, but slow edges and short tracks forgive a lot | Route as a pair, similar length, over unbroken ground |
| CAN FD | The cable ends need 120 ohm | One end resistor on the flight controller, one at the rear motor chip |
| SPI, I2C, gate drive, current sensing | No | Short tracks over ground. Series resistors where they are drawn |

Measure the antenna matching on the finished board. The matching parts are separate, so their values can be changed. That needs a network analyser.

## Gyro and barometer

Sources: ST TN0018 and Bosch's handling instructions for the BMP5 series.

1. No vias or tracks under the sensor on its own side. Leave through the outside of the pads. (K for vias, M for both)
2. More than 2 mm from screw holes. (M)
3. At least 10 mm from plugs, buttons and anything that gets pushed. (M)
4. Away from warm parts: processor, converters, power diodes. The makers give no distance. Our own limits are 4 mm from the processor and 12 mm (barometer 10 mm) from the converters. (M)
5. Between the mounting points and near the middle, not on a part of the board that can swing. (M: gyro within 8 mm of the centre)
6. Same track width and the same direction on all pads, as symmetrical as possible. Connect ground through a normal track, not straight into a copper area. (H)
7. No test points near the sensor: the probe bends the board. Our own rule. (M: 3 mm)
8. Barometer: not at the board edge, no light into the hole, and away from the antenna. (H)

## Processors (ST AN4938)

1. 100 nF at every supply pin, plus at least 4.7 uF for the chip. (M)
2. The core capacitors sit right at their pins. (M)
3. Crystal close to the chip, short tracks, no other signals beside or under it. (M for the distance)
4. A whole ground layer next to the signals. (K)

## Converters (TI LMR51430 and LMR54406)

1. Input capacitor as close as possible to the supply and ground pins, the 100 nF closest. This is the most important loop. (M)
2. The track from the chip to the inductor is short and only as wide as it must be. It is the noisiest copper on the board. (H)
3. Both feedback resistors sit at the feedback pin. Its track keeps away from the inductor. (M for the distance)
4. Vias from the ground area at the chip down to the ground layer, for heat. (H)

## Motor gate drivers (TI DRV8300)

1. Small supply capacitor right at the chip, and each bootstrap capacitor at its own two pins. (M)
2. Gate tracks at least 0.25 mm wide, 0.38 mm is typical. Short, with few vias. (K for the width, M for length and vias)
3. The gate track and its return run together, so the loop stays small. (H)
4. Upper and lower MOSFET right next to each other. (H)
5. Vias under the chip's ground pad. (H)

## Current sensing

1. The two sense tracks start at the inside edges of the shunt and run side by side to the chip. (M for equal length)
2. At least 0.4 mm from the motor phases and gate tracks. (K)
3. No other current flows through the sense tracks. (H)

## General

1. Keep the ground layer whole. Every signal's return current runs right below it, so a slot makes a large loop.
2. A fast signal that changes layer gets a ground via beside it. (M, for the bus clocks)
3. Keep noisy parts (converters, motor phases) away from quiet ones (sensors, radio, sticks).
4. Size power copper for its current, with the narrowest spot deciding.
5. Heat needs copper area and vias. Keep warm parts apart from each other and from the sensors.

## Sources

- JLCPCB: https://jlcpcb.com/capabilities/pcb-capabilities, https://jlcpcb.com/features/4-layer-pcb, https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order
- ST sensors: https://www.st.com/web/en/resource/technical/document/technical_note/CD00134799.pdf
- ST processor: https://www.st.com/resource/en/application_note/an4938-getting-started-with-stm32h74xig-and-stm32h75xig-mcu-hardware-development-stmicroelectronics.pdf
- Bosch: https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf
- TI: https://www.ti.com/lit/gpn/lmr51430, https://www.ti.com/lit/gpn/drv8300, capacitors https://www.ti.com/lit/pdf/sprabv2
- Antenna track width: https://www.indierf.com/tools/stackups/jlc04161h-7628

Not read yet: the layout advice for the SX1280, the log memory, and the LMR54406 (assumed the same as LMR51430).
