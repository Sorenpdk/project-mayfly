# Motor board

4-in-1 motor board: two STM32G474 that each run two motors, four DRV8300 gate drivers, 24 motor MOSFETs, protection against a reversed battery, and a battery current sensor.

Status: first schematic drawn, 302 parts. No errors in the KiCad rule check, and every chip pin is checked against ST's and TI's pin data. Not reviewed. First board layout: all parts placed and the power copper drawn, KiCad finds no errors. The signals are not routed.

Open `motor-board.kicad_pro` in KiCad. `motor.kicad_sch` (gate driver and power stage) is drawn once and used four times. `chip.kicad_sch` (motor chip) is drawn once and used twice. Part numbers: R101 belongs to motor 1, R501 to the rear chip, R601 to the front chip. `drive.kicad_sch` is from the old version with four motor chips and can be deleted.

## Board

45 x 53.3 mm, four layers, 2 oz outside. The mounting holes are 30.5 x 30.5 mm like the flight controller. The front edge lines up with the flight controller and the rear reaches 8.3 mm further out. The version with four motor chips was 61.5 mm long.

- Motors: 1 rear right, 2 front right, 3 rear left, 4 front left, seen from above
- The rear chip (U501) runs motors 1 and 3, the front chip (U601) runs motors 2 and 4. Both sit in the middle of the bottom side
- One straight line per motor phase: motor pad, MOSFETs (upper one on top, lower one right below it), then the battery capacitors on top and the shunt below. The current loop stays about as small as the parts allow
- Layers: power and parts, ground, battery (with the middle free for signals), power and parts
- Parts sit on both sides. Their outlines cover about 2,570 mm2 and one side of the board has 2,400 mm2, before any copper. One side would need a board of roughly 60 x 75 mm
- Flight controller plug in front on top, CAN plug in front on the bottom. Battery wires at the rear on top, capacitor pads at the rear on the bottom
- Two programming plugs at the rear, both on top, on either side of the battery pads: right is the rear chip (J501), left is the front chip (J601)
- MOSFETs: Infineon BSZ018N04LS6, 3.3 x 3.3 mm. BSZ021N04LS6 and BSZ024N04LS6 have the same pads
- The two 470 uF capacitors, C4 and C5, stand beside the board and are soldered to the pads CAP+ and CAP-. Never solder them to the battery wires: there they would have no protection against a reversed battery
- Vias sit in the power pads, so the board must be ordered with filled and capped vias. JLCPCB charges extra for that on four layers, and includes it from six layers

Distances in this version: gate wires up to 22 mm, every small supply capacitor within 1.7 mm of its chip pin, converters excepted.

Still to do on the layout:

- [ ] Route the signals: 417 connections. This is the real test of four layers: go back to six only if it cannot be done. Current sensing first, then gates, supplies, CAN and the rest
- [x] Converter input capacitors: C6, C7 and C12 are within their limits now. Check the ground side of C7 while routing
- [ ] Give the battery + path between J1 and R1 more copper. It is the most loaded spot on the board, about 19 A per mm
- [ ] Name every plug on the board
- [ ] Order with 2 oz inner copper. JLCPCB lists it for four layers; confirm it together with 2 oz outside when ordering
- [x] Sixth placement, 20 December 2026: the Mayfly check finds nothing to fix. Only small resistors and capacitors moved, and every power via is still there
- [x] C521 and C621 added: 100 nF for the VBAT pin of each STM32G474, as ST recommends when VBAT is fed from the normal supply
- [x] The arrow on the board points to the new front, the side with the battery pads
- The sheets `Chip front` and `Chip rear` are named after the board, not after the drone. `Chip rear` drives motors 1 and 3, now the two front motors
- The debugger plugs now sit next to the battery: take the battery out to reach them
- [ ] Keep the battery layer whole while routing. A cut near the shunt or between the capacitor rows raises its loss

## Current and heat check, 20 December 2026

Calculated from the real copper in the board file at 80 C copper, 20 um plating in the vias. Everything is an estimate until it is measured.

Copper, at 45 A from the battery:

| Path | Resistance | Loss |
|---|---|---|
| Battery + pad to the shunt | 0.30 mOhm | 0.60 W |
| Battery layer, shunt to the MOSFETs, 1 oz inner copper | 1.42 mOhm | 2.87 W |
| The same with 2 oz inner copper | 0.78 mOhm | 1.57 W |
| The same with 0.5 oz inner copper | 2.67 mOhm | 5.40 W |
| Ground back to the protection MOSFETs, 1 oz | 0.22 mOhm | 0.44 W |
| Protection MOSFETs to the battery - pad | 0.05 mOhm | 0.10 W |
| One motor phase, MOSFET to motor pad | 0.11 to 0.25 mOhm | up to 0.03 W at 11 A rms |

The busiest battery via (0.3 mm hole) carries 2.3 A. The busiest motor via carries about 1.2 A at full throttle.

Heat of the whole board at 24 kHz with 2 oz inner copper, and its hottest spot with 30 C air:

| | Heat | Still air | 2 m/s past both sides | 5 m/s past both sides |
|---|---|---|---|---|
| Hover, 12 A | 3.8 W | about 130 C | 62 C | 53 C |
| Cruise, 24 A | 6.5 W | about 165 C | 82 C | 67 C |
| Limit, 45 A, held | 13.1 W | about 235 C | 136 C | 105 C |

With 1 oz inner copper instead: 63, 85 and 154 C at 2 m/s.

- Limit for the board: 85 C, set by the 10 uF, 22 uF and 1 uF capacitors (X5R). The MOSFETs allow 175 C
- The copper is good enough. The cooling is not: without air the board overheats even in hover
- 32 kHz instead of 24 kHz adds about 0.5 W in hover and 1.0 W at 45 A
- Used: MOSFET 1.8 mOhm x 1.35 when hot, 2 x 215 ns dead time, 0.1 W per gate driver, 0.3 W per motor chip. The chip figures and the current in each phase are assumptions

What follows from it:

- [x] Cooling chosen: aluminium heatsink in the belly against the underside, plus propeller air between the boards. No fan. Numbers in `mechanical/airframe/README.md`
- [ ] Keep parts taller than 1.0 mm out of the heatsink's raised areas: 9.5 to 25 mm left and right of the middle, beside the MOSFETs
- [x] The board sits turned 180 degrees in the body, battery pads towards the battery. Motor 1 is then front left, 2 rear left, 3 front right, 4 rear right. The firmware must use this order
- [x] KiCad rule added: only ground copper within 3.6 mm of the mounting holes on the underside, because the metal posts of the heatsink press there
- [ ] Measure the air speed at the scoops and under the belly
- [ ] Replace the X5R capacitors with X7R, rated 125 C, where the size exists
- [ ] Firmware: reduce the current limit from 80 C, land at 95 C. Each motor has its own temperature sensor
- [ ] First bench runs only with a fan on the board
- [ ] Compare 24 and 32 kHz PWM once the motor is measured
- [ ] Measure with a thermal camera or the sensors at hover current, and compare with this table

## Agreed with the flight controller

- 8-pin plug J3: battery, battery, ground, DShot 1 to 4, ground. Fuse F1 (3 A) protects the cable against a short
- CAN plug J4: ground, CANH, CANL, ground. The end resistors R13, R14 and C17 go at the chip furthest from the plug
- Mounting holes 30.5 x 30.5 mm, 4 mm wide

## Reversed battery

Three layers: an XT60 plug that fits one way, MOSFETs that block a reversed battery, and clear markings.

- Q1 to Q4 sit in parallel in the battery minus line. Battery the right way round: R15 switches them fully on. Reversed: they stay off
- They conduct in both directions, so braking energy can go back to the battery. An ideal-diode chip would block it, and the voltage would rise
- Estimated loss: 0.1 W at hover (12 A), 1.4 W at 45 A, with a voltage drop of 30 mV
- D3 limits the gate to 12 V. D2 switches the MOSFETs off quickly when the battery voltage falls
- Limit: the protection works once the capacitors are empty. After unplugging, wait 10 s before connecting again. Calculated time is about 6 s
- BAT- and GND are not the same net. Connect a grounded USB cable or debugger only after the battery polarity has been checked, because it can bypass the protection

Markings for the layout, on both sides of the board:

- [x] Large + and - beside the battery pads, and CAP+ and CAP- beside the capacitor pads
- [x] Motor numbers 1 to 4 in the corners
- [ ] Every plug: its name, pin 1, and the signal at each pin where there is room
- [ ] "12-16.8 V 4S ONLY", board name and revision

## Decisions in the schematic

- Two motor chips instead of four (20 December 2026). Each chip has enough timers and amplifiers for two motors, and 3,540 clock cycles per calculation at 24 kHz, the same as four chips at 48 kHz. One chip for all four would leave half of that
- Pins: motors 1 and 2 use timer 8 and amplifiers 1, 2 and 4. Motors 3 and 4 use timer 1 and amplifiers 3, 5 and 6. All three currents of a motor are then measured at the same moment, by three different converters
- The current signals use the amplifiers inside the chip, 32 times, with 0 A at 1.64 V and a range of 52 A. Each signal has its own ground wire from the shunt (10 ohm), so voltage drops in the board do not count as current
- The gate driver keeps at least 215 ns between the two MOSFETs of a phase, whatever the firmware does. Its inputs have pull-downs, so all MOSFETs are off while the chip is in reset
- The DRV8300 does not watch each MOSFET for overload, which the old chip did. Overcurrent protection uses the comparators on the shunts. A short from a motor wire to ground does not pass through a shunt. Comparator 1 catches it by the sudden drop of the battery voltage (V_BUS on PB1, 100 pF, do not make it slower)
- The diodes inside the driver charge the high-side gate supply, so the duty cycle must stay below 100%
- Each motor chip has its own programming plug (J501, J601) and its own reset. 8-pin FH12, the same plug and pin order as on the gamepad and the flight controller: ground, 3.3 V sense, SWDIO, SWCLK, ground, SWO, reset, ground. One cable and one adapter fit every board
- One 3.3 V converter feeds both chips. The 5 V supply is gone
- R101, R201, R301 and R401 connect each gate driver to 10 V. Start with one motor and fit the others when it works

## For the firmware

- One program for both chips. PC13 tells which one it is: open reads 1 (rear, motors 1 and 3), ground reads 0 (front, motors 2 and 4), with the internal pull-up
- Switch off the USB-C pull-downs (UCPD1_DBDIS) early, because CAN transmit is on PB6
- Run the two motors of a chip half a PWM period apart, so their measurements and calculations do not collide. Run the front chip a quarter period after the rear one, to spare the capacitors. Set the offset from a CAN message both chips receive; they share one clock, so it does not drift
- Overcurrent: comparators 2, 4 and 6 for the first motor and 5, 7 and 3 for the second, at about 100 mV (50 A). Comparator offset is up to 9 mV, so the trip point can be 9 A off. The converters check the same limit every PWM period
- Short to ground: comparator 1 on PB1 against DAC3 channel 1, inverted, to the break input of timers 1 and 8. Set the limit 2 V below V_BUS averaged over 100 us, and update it every PWM period. Set it before any MOSFET may switch
- After such a trip, wait 1 ms and try once more. If it trips again within 10 ms, stay off until the drone is disarmed. A false alarm then costs a millisecond, not the drone
- First runs: only log the trips on the bench, with no propellers, and look at the margin before it may switch motors off in the air
- Battery current above 60 A: off within 1 ms, and tell the other chip over CAN
- Amplifier offset is up to 3 mV, which reads as about 3 A. Measure and subtract it at start-up with all MOSFETs off

## Calculations

Done on 20 December 2026, from battery to propeller, idle to full throttle: see `POWER.md`. The parts hold. What came out of it:

- [x] Fast protection against a motor wire shorted to ground: comparator 1 in each chip watches the battery voltage. Not tested
- [ ] Firmware: front chip a quarter PWM period after the rear chip, or C4 and C5 are overloaded
- [ ] Firmware: above 80% duty hold the lowest phase low, and stop at 94%
- [ ] Firmware: 300 ns dead time, 30 A motor limit, 45 A battery limit that falls below 11 V
- [ ] Firmware: at most 10 A back into the battery when braking, none from 18 V
- [x] Gate resistors stay at 10 ohm. 4.7 is too fast for the gate driver, 15 too slow for its dead time
- [x] Battery current filter stays at 100 ohm and 22 nF
- [x] Safe operating area: normal switching and a short between motor wires are inside the limits, also hot
- [x] L1 changed to FHD4020S-330MT. The old inductor saturated below the converter's current limit
- [ ] Compare the pads of L1 with the maker's drawing
- [ ] Measure the 10 V converter with a switched load. Its estimated phase margin is 30 to 40 degrees with all four motors fitted
- [ ] Ringing at the MOSFETs: only an oscilloscope can show it

## Layout notes from OpenESC-30x30

Compared on 20 December 2026 with a finished open 4-in-1 board: 41.6 x 42.5 mm, 6 layers, 2 oz outside and 1 oz inside. Its licence is CERN-OHL-S, so we take ideas and copy no files.

- [x] Every high-side MOSFET within about 2 mm of a battery capacitor. Theirs: 0.3 to 2.1 mm
- [x] Capacitors in one block in the middle, MOSFETs along the edges on both sides, control chips on the other side
- [ ] Motor copper on all six layers, joined by many vias: they use about 1,700 in total. Ours is on two layers, with 21 vias per phase
- [x] Battery pads clearly larger than 4 x 4 mm: now 8 x 5 mm
- [ ] At least 0.16 mm width and gap on the 2 oz outer layers

## Still open

- Review against the datasheets
- Pads of the clock chip against the maker's drawing
- JLCPCB numbers for most resistors and some other parts
- Stock at LCSC on 20 December: 5,153 gate drivers, and 42 MOSFETs on one page (one board needs 28). Pages for the STM32G474RET6 showed from 0 to 126, and Newark had 1,952. DigiKey had over 9,000 MOSFETs. Check again before ordering

Before routing or reviewing: work through `docs/references/CROSS-CHECK.md`.
