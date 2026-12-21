# To do: check our design choices against the reading list

Note for Claude (and anyone else working on Mayfly): before a board is routed or
reviewed, check each choice below against the notes in this folder. For each line,
write down the note and section, what it says, and whether we agree. Where we
differ, say why, or change the design after asking Søren. A note that does not
cover the point counts as "not checked", not as passed.

Written 21 December 2026. Notes: `motor-control.md`, `esc-and-flight-controller.md`.

## Motor board

| Our choice | Check against | Result |
|---|---|---|
| 3 low-side shunts, 1 mOhm, per motor | AN4076 (shunt sizing, power, shortest measurable on-time), STEVAL-ESC001V1 | Not checked |
| Internal amplifiers, gain 32, 0 A at 1.64 V, ±52 A | AN5306 (gain, offset, input range, low-side sensing) | Not checked |
| One STM32G474 runs two motors (timers 1 and 8, 3 amplifiers each) | AN5306 dual-motor section | Not checked |
| Separate 10 ohm sense wire from each shunt's ground pad | AN4076, SLVA959 | Not checked |
| DRV8300, internal bootstrap diodes, 10 ohm gate resistors | DRV8300 data sheet 9.2 and 11, SLVAF66 | Not checked |
| Bootstrap and GVDD capacitor sizes | DRV8300 data sheet 9.2.2 | Not checked |
| 300 ns dead time (driver fixed minimum 215 ns) | DRV8300 data sheet 8.3.1.1.2, SLVAF66 | Not checked |
| Gate pull-downs / MOSFETs off during reset | SLVAF66 (passive gate-source pull-downs) | Not checked |
| No overload watch in the driver; comparators on shunts and V_BUS instead | SLVAF66, STEVAL-ESC001V1, AN1292 | Not checked |
| 24 kHz PWM, 11 periods per electrical turn at full speed | TIDUCF1 (1.2 kHz electrical), AN1292 timing, `motor-control.md` point 1 | Not checked |
| Battery capacitors: ceramics at the MOSFETs, 2 x 470 uF on the pads | SLVA959 bulk and bypass sections | Not checked |
| Power layout: one straight line per phase, vias in pads | SLVA959 (switch node, vias, current capacity) | Not checked |
| Sensorless start-up, no field weakening | AN1292, AN1078 | Not checked |
| Braking energy back to the battery, 10 A limit | SLVAF66 (brake vs coast), STEVAL-ESC001V1 active braking | Not checked |

## Flight controller

| Our choice | Check against | Result |
|---|---|---|
| STM32H743 supplies, decoupling, clock, reset, boot, debug | AN4938, line by line | Not checked |
| Gyro LSM6DSK320X: placement, copper under it, distance from holes and heat | TN0018, AN-000393, ADI assembly article | Not checked |
| Gyro register setup, filters, FIFO | AN6119 (sister chip) until ST publishes one for ours | Not checked |
| Board mounting and vibration | ADI drone IMU article, PX4 vibration isolation | Not checked |

## How to report

Same as the board review rules in `hardware/BOARD_RULES.md`: must fix, should fix,
nice to have. Each finding names the part, the note and section, and a suggested fix.
