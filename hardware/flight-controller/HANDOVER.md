# Flight controller handover

23 December 2026. Pick up from here.

## Where it stands

| Step | Status |
|---|---|
| Schematic | Done, five sheets, 173 parts. No errors in the KiCad rule check |
| Review | Once against the datasheets, four problems fixed. Pass 1 of the new round is done and pass 2 has started, see below |
| Placement | On 45 x 45 mm, both sides. 62 small parts and test points moved while routing |
| Routing | Done on 23 December, waiting for review. See "Routing" below |
| Factory files | Not started |
| Firmware | Not started |

Do not order boards from this version.

Open `flight-controller.kicad_pro` in KiCad. It was made with KiCad 9.0 and saved with KiCad 10. Symbols and footprints of our own are in `../library`. Decisions behind the circuit are in `README.md`.

## How we work now

No routing until the passes below stop finding anything. Every pass goes in this order, and a change in one step restarts the steps after it:

1. **Components:** right part, rating, package, stock, and the same part on every board where possible.
2. **Schematic:** every pin against the datasheet, limits, start-up, faults.
3. **Placement:** the rules in `../BOARD_RULES.md`, plug positions, the fit with the motor board and the body.

After that: markings, KiCad rules copied from the gamepad, routing, review, factory files.

## Pass 1, 20 December 2026

- [x] Fuse F1 changed from 3 A to 2 A, to match the battery plug. Same on the motor board. Changed back in pass 2
- [x] Buffer U19 added: light data now leaves at 5 V level
- [x] Resistors and small capacitors are 0402, like on the motor board. The CAN end resistors (power) and the two processor core capacitors stay 0603
- [x] Motor and CAN plugs moved to the front, video plug to the left
- [x] New placement: 100 nF capacitors within 1.7 mm, gyro closer to the centre
- [x] Two outdated notes removed
- [x] Pins of the converters, current limiters, 3.3 V regulators and CAN chip compared again with TI's datasheets, and the processor with ST's pin data. No mistakes

Current in the worst case: 3.3 V 0.5 A of 2 A, flight 5 V 1.4 A of 3 A, video 5 V 1.8 A of 3 A.

## Pass 2, 20 December 2026

- [x] **Gyro** moved: more than 4 mm from the processor, 12 mm from every converter and inductor, 10 mm from the antenna socket, 3 mm from test points. It is now 7.7 mm from the centre, before 5.4 mm
- [x] **Barometer** moved out from under the processor to the top side, 4 mm from it and at least 10 mm from the converters
- [x] C64 (100 nF) added at the input of U7. C4 moved from 3.7 to 1.7 mm from its pin
- [x] Two limits for the gyro relaxed, because the space does not allow all of them at once: cable plugs from 10 to 8 mm (they bend the board only while a cable is plugged in, on the ground), the radio chip from 6 to 4.5 mm (it uses under 0.1 W)

- [x] Compared with the makers' datasheets, every pin: gyro, barometer, log memory, radio, USB and plug protection, light buffer. Pads of the gyro and barometer also match the makers' drawings
- [x] One known difference: the radio crystal FW520WFMT1 is made for 12 pF, the SX1280 expects 10 pF. Chosen on purpose, see the note

Crystal: the difference moves the frequency by about 15 to 25 ppm, on both boards alike, and LoRa tolerates 80 ppm between them. The type in Semtech's own design, NDK NX2016SA CS07103 (10 pF, same size), was sold out at DigiKey and LCSC on 20 December. Look again on the order day, and use the same type on both boards.

- [x] **Fuse F1** back to 3 A (0466003.NRHF, C14165), also on the motor board. Littelfuse allows 75% for continuous current, and about 85% of that at 60 C: 1.3 A for a 2 A fuse, 1.9 A for a 3 A fuse. Our worst case is 1.5 A at 12 V and 1.7 A at 10.6 V
- [x] **Diode D2** stays. It loses up to 0.63 W (1.4 A, 0.45 V assumed). With 70 C/W it gets 44 C warmer than the air: 104 C at 60 C air, limit 125 C. Give each pad at least 5 x 5 mm of copper, or this does not hold

The 3 A fuse protects against a short, not against a small overload. The plug contacts carry 1 A each (2 A together), so a fault of 3 to 6 A can warm the plug. With a cold or worn battery at 9.1 V the current can reach 2.0 A: switch the video off below 10 V.

Still to do in pass 2:

- [ ] Gyro stock: LCSC only. DigiKey is out of stock until October 2027. Consider buying it early
- [ ] Confirm the direction of the status LEDs and all plugs against the body

## Fixed and routed, 23 December 2026

- [x] VCAP pins 48 and 73 of the processor joined, as ST asks (AN4938 2.2). Crystal capacitors C41 and C42 changed from 12 to 8 pF
- [x] Two channels of the GPS plug protection swapped (R45, R46, U14), so the tracks do not cross
- [x] Direction chosen: the board sits 180 degrees turned in the body, like the motor board. The FRONT arrow points to the USB side
- [x] 62 parts moved (small parts, test points, D3, U17, L4 and Y1) to make room for tracks. No plug, mounting hole, chip with a sensor in it or converter moved
- [x] Everything routed, 0 connections left. Copper areas measured for narrow necks, four were found and repaired
- [x] Plug names, pin 1, polarity, voltage limit, board name and FRONT arrow printed
- [x] KiCad rules rewritten. The old sensor rule never matched any net name. Each rule is now tested on a good and a broken board
- [x] KiCad check: no errors, board matches schematic. One warning that matters a little: a USB shell post (J1) is tied to the bottom ground with one bridge instead of two. It also connects to the ground layer. The other warnings are two LED outlines that touch (D4, D5) and two footprints that differ slightly from the library (J1 pads made 0.1 mm shorter, J3)
- [x] After the first review: CAN pair routed side by side, D3 moved to the corner, gyro capacitors moved to 1 mm from the gyro, ground vias added, 5 V copper widened from 0.60 to 0.75 mm, pin 1 printed at the motor, debug and fan plugs. The first routed version is in `flight-controller-backups/first-routed-2026-12-23.zip`
- [ ] Review by the owner
- [ ] Turn the gyro axes in the firmware to match the direction of the board
- [ ] Try the direction in the body, with the real cables
- [ ] Compare the layout with AN4938 and the CAN chip data sheet (open lines in `CROSS-CHECK.md`)
- [ ] Factory files

## Fan circuit, 20 December 2026

- [x] Five parts added: J10 (pads only), Q2, D7, R63, R64. Nothing else moved
- [x] KiCad checks: no errors, board matches schematic, 478 connections to route
- [ ] Decide after the temperature test if a fan is fitted. Then solder J10 (SM02B-SRSS-TB), or solder the fan wires to its pads
- [ ] Add up the current of lights, distance sensor and fan: at most 0.6 A together

## Not checked yet

- Gyro drift while the board warms up
- The small radio inductor L4 is 12 mm from the gyro. Check the gyro noise with the radio sending
- Antenna track width, 0.32 mm, in JLCPCB's calculator
- Direction of the three status LEDs (D4, D5, D6)
- Real current on the 5 V supplies. Measure when the GPS, lights and video board exist
- Height of the plugs and inductors against the motor board and the body
- Stock on the order day
- Review by someone other than the designer

## Parts without a JLCPCB number

- All resistors except the 0 ohm links
- Capacitors: 0.5 pF, 4.7 nF, 470 nF and 2.2 uF
- 2.2 uH inductor, SMAJ18A, USB4105-GF-A, SN74LV1T34DBVR
- Plugs J6 to J9 and the three status LEDs

All of them have a manufacturer part number.

## Fixed by other boards

Change these only together with the motor board:

- 8-pin plug J4: battery, battery, ground, DShot 1 to 4, ground
- 4-pin CAN plug J5: ground, CANH, CANL, ground
- Mounting holes 30.5 x 30.5 mm, 4 mm wide
