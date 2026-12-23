# To do: check our design choices against the reading list

Note for Claude (and anyone else working on Mayfly): before a board is routed or
reviewed, check each choice below against the notes in this folder. For each line,
write down the note and section, what it says, and whether we agree. Where we
differ, say why, or change the design after asking Søren. A note that does not
cover the point counts as "not checked", not as passed.

Written 21 December 2026. Notes: `motor-control.md`, `esc-and-flight-controller.md`.

First pass 21 December 2026 by Claude: notes read online, compared with the
schematics and the placed boards (nothing routed yet). Summary of what to act on is
at the end.

## Motor board

| Our choice | Check against | Result |
|---|---|---|
| 3 low-side shunts, 1 mOhm, per motor | AN4076 (shunt sizing, power, shortest measurable on-time), STEVAL-ESC001V1 | **Agree.** AN4076 1.1: shunt loss = R x Irms² / 2 (low side on about half the time): 0.06 W at 11 A rms, 0.16 W in a 25 A burst, against 1 W. AN4076 gives no shortest on-time formula; it asks for the amplifier to settle within about 1 to 2 us after the low side turns on (1.3), which matches our 1.8 us and the 80 % / 94 % duty rules in POWER.md. STEVAL-ESC001V1 uses 3 x 10 mOhm, 3 W with external amplifiers for 20 A rms: ten times our signal, so our offset (3 mV = 3 A) matters more, as already noted |
| Internal amplifiers, gain 32, 0 A at 1.64 V, ±52 A | AN5306 (gain, offset, input range, low-side sensing) | **Agree, one correction.** AN5306 Table 1: +32 exists on G4, offset up to ±3 mV, gain error 2 %, GBW 13 MHz falling with gain (3.5), as in POWER.md. Bias by a divider on the input is the same idea as AN5306 4.5.1 and AN4076 1.3 (they use other values). Correction: AN5306 4.5.2 says the output only swings from 0.1 V to VDDA - 0.1 V. With the 1k / 63.4k divider (x 0.984) the usable range is about ±49 A, not ±52 A. Still far above the 30 A limit |
| One STM32G474 runs two motors (timers 1 and 8, 3 amplifiers each) | AN5306 dual-motor section | **Differs, ours uses more hardware: fine.** AN5306 5.2 runs two motors with three amplifiers in total, switched by the timer-controlled input multiplexer (TIM1 OC6 / TIM8 OC6, 5.1), two currents per motor, TIM1 as master. We use six amplifiers and no multiplexer, so all three currents are read at once. The note does not cover amplifiers 4 to 6, so our pin mapping is checked only against ST's pin data, not this note |
| Separate 10 ohm sense wire from each shunt's ground pad | AN4076, SLVA959 | **Agree.** AN4076 2: input resistors straight at the shunt pads, close together (our 1k R111 sits 4 to 5 mm from its shunt). SLVA959 7.6 to 7.9: sense lines as a differential pair with Kelvin connections, filters near the amplifier (our 100 pF sits about 2 mm from the chip pins). Filter time constant 1k x 100 pF = 100 ns, inside AN4076's 100 to 200 ns (1.2). Neither note mentions a 10 ohm resistor; the gain error it causes against the amplifier's own resistor ladder is not checked against the STM32G474 data sheet |
| DRV8300, internal bootstrap diodes, 10 ohm gate resistors | DRV8300 data sheet 9.2 and 11, SLVAF66 | **Agree, two points to watch.** We use DRV8300**D**: its SHx slew limit is 2 V/ns (7.3), and 10 ohm gives 1.8 V/ns, so the POWER.md table holds. Layout (11.1): 10 mil minimum, 15 mil typical gate tracks, short, few vias; our rule is 0.25 mm and 25 mm. Our gate tracks reach 22 mm, and the gate resistors sit at the driver (R108 3.7 mm from U101, 12 mm from Q101). SLVAF66 3.1.3 starts from 100 to 300 ns edges; ours are about 10 ns, which is normal for a small ESC but makes the ringing check with an oscilloscope more important. The data sheet has no statement about 100 % duty |
| Bootstrap and GVDD capacitor sizes | DRV8300 data sheet 9.2.2 | **Agree.** 9.2.2: CBOOT ≥ charge per cycle / allowed dip (TI's example 59 nF, TI recommends 100 nF), and CGVDD ≥ 10 x CBOOT. Ours: 1 uF boot (about 0.35 uF at 9 V) and 10 uF + 100 nF on GVDD (10 uF 25 V 0805, about 4 uF at 10 V). Ratio about 10 nominal and about 11 with DC bias: just met. If the boot capacitor is ever raised, raise GVDD too |
| 300 ns dead time (driver fixed minimum 215 ns) | DRV8300 data sheet 8.3.1.1.2, SLVAF66 | **Correction.** With DT open the driver gives 150 / 215 / 280 ns (min / typ / max, 7.5). The minimum is 150 ns, not 215 ns: README, the schematic note and this line say "at least 215 ns". POWER.md already uses 150 to 280 ns. 300 ns from the firmware is above the maximum. The data sheet does not say whether the driver adds its dead time to the firmware's or uses the longer one: not checked. POWER.md assumed 2 x 215 ns for the dead time loss. SLVAF66 has no guidance on choosing dead time |
| Gate pull-downs / MOSFETs off during reset | SLVAF66 (passive gate-source pull-downs) | **Differs.** SLVAF66 6.2 recommends a passive resistor from gate to source on every MOSFET (tens to hundreds of kOhm) so a gate cannot float. The DRV8300 has pull-downs only on its inputs (200 kOhm, 8.3.2), which covers the motor chip in reset. During GVDD undervoltage the gate outputs go Hi-Z (Table 8-1), and the data sheet lists no pull-down on GHx or GLx. So with the 10 V supply starting, R101 not fitted, or a faulty driver, the 24 gates float. Suggestion: 0402 resistors, for example 100 kOhm, gate to source at each MOSFET. Needs Søren's decision: 24 parts on a full board |
| No overload watch in the driver; comparators on shunts and V_BUS instead | SLVAF66, STEVAL-ESC001V1, AN1292 | **Differs on purpose.** SLVAF66 6.1 recommends VDS monitoring. We chose shunt comparators plus the V_BUS dip on comparator 1, because STDRIVE101 and DRV8328 react in 3 to 4.4 us (POWER.md). STEVAL-ESC001V1 also uses a shunt comparator (0.5 V reference). AN1292 does not describe overcurrent protection. None of the notes covers a short to ground that bypasses the shunts, so the V_BUS method stays "simulated, not tested" |
| 24 kHz PWM, 11 periods per electrical turn at full speed | TIDUCF1 (1.2 kHz electrical), AN1292 timing, `motor-control.md` point 1 | **Differs: we go beyond both references.** TIDUCF1 runs PWM at 45 kHz and the current loop at 22.5 kHz, about 19 updates per electrical turn at its 1.2 kHz top, and says nothing about delay compensation. AN1292 runs 20 kHz, one update per period, at about 460 Hz electrical (about 44 updates per turn); FOC took 15 to 24 us of 50 us at 40 MHz. We have 11 updates per turn at 2.16 kHz. Delay compensation is required, and 32 or 48 kHz should be tried on the bench early. The board supports it; the heat table in README covers 32 kHz |
| Battery capacitors: ceramics at the MOSFETs, 2 x 470 uF on the pads | SLVA959 bulk and bypass sections | **Agree.** SLVA959 5.1: bulk capacitors (over 10 uF) near the power entry; 5.3: ceramics under 10 uF as close as possible to the MOSFETs, no via between capacitor and device. SLVAF66 4.1 and 4.3: a few 100 to 330 uF plus 1 to 2.2 uF, and 0.01 to 1 uF from high-side drain to low-side source close to the MOSFETs, with DC bias in mind. Ours: 2 x 470 uF on the CAP pads plus 26 x 10 uF 50 V 1206 (about 5 uF each at 16 V). The known ripple overload of C4 and C5 (POWER.md) stays open |
| Power layout: one straight line per phase, vias in pads | SLVA959 (switch node, vias, current capacity) | **Agree on layout, one mismatch on vias.** SLVA959 6.3.1: switch node short and wide, as ours. 5.3.1 allows vias in capacitor pads. 2.6: 1.5 or 2 oz copper where possible, as ours outside. Mismatch: Table 3-1 (1 oz plating, 10 C rise) gives about 0.8 A for a 10 mil via and 1.1 A for 16 mil. Our 0.3 mm (12 mil) vias with 20 um plating carry up to 2.3 A (busiest battery via) and 1.2 A (busiest motor via) in README. Add vias there, or spread the current more evenly, during routing |
| Sensorless start-up, no field weakening | AN1292, AN1078 | **Agree with AN1292.** Open-loop ramp first, then switch to the estimator (AN1292). AN1292 warns that losing FOC during field weakening lets the back EMF exceed the battery voltage and damage the inverter, which supports our choice. AN1078: not checked, Microchip's server blocks automated reading; the example code page on GitHub does not describe start-up |
| Braking energy back to the battery, 10 A limit | SLVAF66 (brake vs coast), STEVAL-ESC001V1 active braking | **Agree with SLVAF66.** 7.1: coasting pushes current through the body diodes into the supply and raises its voltage, and the note recommends controlled (algorithmic) braking and enough bulk capacitance. Ours returns braking energy to the battery through Q1 to Q4 with a 10 A limit and D1 as a clamp. STEVAL-ESC001V1: the data brief only says "full active braking": not checked |

## Flight controller

| Our choice | Check against | Result |
|---|---|---|
| STM32H743 supplies, decoupling, clock, reset, boot, debug | AN4938, line by line | **Agree on most lines, two mismatches.** Agree: 100 nF on every VDD pin and at least 4.7 uF bulk (2.2, ours 2 x 10 uF); VDDA 100 nF + 1 uF, ferrite from VDD allowed (2.1.1, 2.2); VREF+ tied to VDDA (allowed, VREF+ must not exceed VDDA); VBAT to VDD with 100 nF (2.1.3); BOOT0 10k to ground (5.2, Table 9); SWD on PA13, PA14 and PB3 (6.3); LSE not needed; LQFP100 has no PDR_ON (2.3.1). **Mismatch 1:** 2.2 says "Connect VCAP1 pin to VCAP2 pin". Ours are two separate nets, VCAP_A (pin 48) and VCAP_B (pin 73), each with 2.2 uF. Join them. **Mismatch 2:** 4.1.2 says to count about 10 pF of pin and board capacitance when choosing the crystal capacitors. Our note assumes 3 pF, so 12 pF on each side may give well over the 9 pF the crystal wants. Recalculate with the crystal data sheet; probably 6 to 8 pF. Not covered by the note: the NRST capacitor (only a 0.1 uF label in a figure) and the 4.7 uF on VDDLDO, which our LQFP100 has no separate pins for **Both fixed 23 December 2026:** one net VCAP_A joins pins 48 and 73, and the crystal capacitors are 8 pF |
| Gyro LSM6DSK320X: placement, copper under it, distance from holes and heat | TN0018, AN-000393, ADI assembly article | **Mostly agree, three points.** Agree: over 2 mm from screw holes and 10 mm from force points (TN0018 3.2, 6.5), land pattern already checked, no test points under it (AN-000393 3.5). Copper: TN0018 3.10 allows planes on inner and bottom layers under a gyro, AN-000393 2.1 prefers none on any layer. Follow ST, but keep the sensor's own side free of tracks and vias when routing. **Point 1, centre:** AN-000393 3.3 says to avoid the crossing of the diagonals between anchor points, and the ADI article says to place the sensor at a node of the board's first resonance. With four corner holes, both point away from the centre, while our rule says "near the middle". At 7.7 mm from the centre it is a reasonable compromise; do not move it closer. **Point 2, heat:** the ADI article and TN0018 6.4 say to keep heat sources far away. The gyro is on the underside, facing the motor board about 10 mm below, which reaches 50 to 100 C. Our distance rules only look at parts on the flight controller. **Point 3, coating:** AN-000393 3.9 forbids coating on the sensor. `mechanical/airframe/README.md` says to keep coating off the barometer and plugs, but not off the gyro. Four mounting holes instead of TDK's three are fixed by the stack: accepted |
| Gyro register setup, filters, FIFO | AN6119 (sister chip) until ST publishes one for ours | **Hardware agrees, firmware not checked.** AN6119 Table 1: SDx and SCx to VDDIO or ground when not used (ours: ground), OCS_Aux and SDO_Aux unconnected is allowed, CS chooses SPI. INT2 unused is fine; data-ready and FIFO can share INT1. Boot takes up to 10 ms. Register setup, filters (gyro up to 7680 Hz, LPF1 and LPF2, 3.12) and FIFO (4.5 KB): not checked, there is no flight firmware yet |
| Board mounting and vibration | ADI drone IMU article, PX4 vibration isolation | **Agree.** PX4 recommends soft mounting (foam or the board's own isolation) and fixing the cause before filtering. The ADI article says damping must be tuned for each frame by test, and warns that it can sway in hard turns. Our plan to fly both grommets and rigid sleeves fits. Neither gives figures to check against |
| Whole board turned 180 degrees in the body, so motor and CAN plugs face the tail | `mechanical/airframe/README.md`, motor board | **Own choice, not checked in the body yet.** Same turn as the motor board, short cables. Gyro axes must be turned in the firmware |
| Short hops of signals on the 3.3 V layer, ground layer without tracks | AN4938 (layout section), `hardware/LAYOUT_GUIDE.md` | **Not checked** against AN4938. The ground layer is whole, so every top signal has an unbroken return path. Bottom signals run over the 3.3 V layer, which has gaps under the hops |
| CAN high and low routed side by side on the bottom layer, no vias | TCAN337 data sheet, layout section | **Not checked** against the data sheet |

## Gamepad

Added 22 December 2026 by Claude, after routing with parts on both sides.

| Our choice | Check against | Result |
|---|---|---|
| STM32G431: 100 nF at each of the four VDD pins and VBAT, on the back straight under the pin, 10 uF beside the chip | AN5093 7.4, 2.1.3 | **Agree.** 7.4: 100 nF per VDD/VSS pair plus about 10 uF, as close as possible to the pins or underneath the board; 2.1.3: VBAT to VDD with 100 nF. Ours: 1.6 mm through the board, 0.1 mm sideways |
| VDDA and VREF+: 100 nF at the pins plus 1 uF, ferrite from 3.3 V | AN5093 7.4, 2.1.1 | **Agree.** 100 nF and about 1 uF each, external filter from VDD allowed. The 100 nF sit within 2 mm |
| TPS63802 converter: 10 uF in, 22 uF out | TPS63802 data sheet 10.2.2.3, 10.2.2.4, 12.1 | **Values agree, placement is a compromise.** 12.1: input and output capacitors as close as possible. Ours are about 1.8 mm from the chip on the same layer, with an extra 100 nF 1.4 mm from the output pin. The feedback resistors sit away from the inductor, as 12.1 asks. Test ripple on the first board |
| BQ24074 charger, thermal pad with 4 vias to ground | BQ24074 data sheet, layout and thermal sections | **Agree on layout.** Capacitors close, IN and OUT paths sized for the current, pad tied to ground. The data sheet gives no via count. Chip temperature at 1 A: not checked |
| SX1280 layout and antenna matching | No Semtech note for the SX1280 found. AN1200.04 (general RF guide) was read | **Not checked.** Our layout follows AN1200.04 in general: own ground via per capacitor, several vias under the chip, short antenna path. The matching values must be measured on the finished board |
| USB pair without controlled impedance | `hardware/LAYOUT_GUIDE.md` (own rule, 12 Mbit/s) | **Not checked** against a USB note. Lengths match within 0.1 mm, top layer, no vias |

Power copper, calculated for 1 oz outside copper: USB to charger 7 mV, charger to fuse 14 mV and battery to fuse 5 mV at 1 A. Not measured.

## Summary of this pass

Must fix:

- Flight controller: join VCAP_A and VCAP_B (AN4938 2.2). **Done 23 December 2026**

Should fix:

- Motor board: gate-to-source resistors on the 24 MOSFETs (SLVAF66 6.2, DRV8300 Table 8-1). Needs a decision
- Motor board: battery and motor vias carry 1.2 to 2.3 A each, against about 0.8 to 1.1 A in SLVA959 Table 3-1. Add vias while routing
- Flight controller: crystal capacitors recalculated with about 10 pF of stray capacitance (AN4938 4.1.2). **Done 23 December 2026, now 8 pF**
- Flight controller: gyro heat from the motor board below, and no coating on the gyro (ADI, TN0018 6.4, AN-000393 3.9)
- Motor firmware: only 11 control updates per electrical turn, below both reference designs. Try 32 and 48 kHz early

Nice to have:

- Correct "at least 215 ns" to 150 ns minimum in README and the schematic note
- Correct the current range to about ±49 A
- Gate resistors closer to the MOSFETs, gate tracks shorter than 22 mm where possible

Not checked: AN1078; STEVAL-ESC001V1 braking; whether the DRV8300 adds its dead time to the firmware's; the 10 ohm sense resistor against the STM32G474 amplifier resistors; gyro firmware.

## How to report

Same as the board review rules in `hardware/BOARD_RULES.md`: must fix, should fix,
nice to have. Each finding names the part, the note and section, and a suggested fix.
