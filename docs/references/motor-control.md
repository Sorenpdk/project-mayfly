# Motor control: application notes

Reading list for the motor firmware (`firmware/motor`), with what each note
means for the Mayfly motor board. The notes are Microchip's. They are linked here
and not copied into the repository. Read 21 December 2026.

The notes use Microchip dsPIC chips; we use the STM32G474. The methods carry
over, but the code and registers do not.

Hardware notes for the motor board and the flight controller: `esc-and-flight-controller.md`.

## The notes

| Note | Subject | Use for Mayfly |
|---|---|---|
| [AN1292](https://www.microchip.com/en-us/application-notes/an1292) ([PDF](https://www.microchip.com/content/dam/mchp/documents/OTH/ApplicationNotes/ApplicationNotes/01292A.pdf)) | Sensorless FOC, PLL position estimator, field weakening | **Main reference.** Estimator, start-up and tuning steps |
| [AN1078](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/01078B.pdf) | Sensorless FOC, sliding-mode observer | Second estimator to compare with the PLL |
| [AN2520](https://www.microchip.com/en-us/application-notes/an2520) | PLL estimator with equation-based field weakening (2024) | Newer version of AN1292, for later |
| [AN4064](https://www.microchip.com/en-us/application-notes/an4064) | FOC with Hall sensors, for e-scooter hub motors | Background only. Our motors have no Hall sensors |
| [Algorithm overview](https://www.microchip.com/en-us/solutions/motor-control-and-drive/motor-control-algorithms) | Microchip's list: start-up position detection, windmilling, stall detection | Ideas for later firmware features |

Microchip's example code is on GitHub, for example
[AN1078 on the MCLV-48V-300W board](https://github.com/microchip-pic-avr-solutions/mclv-48v-300w-an1078).

## What the notes need, and what our board has

Our side: two STM32G474 (170 MHz, maths unit, each runs two motors), DRV8300
gate drivers, 24 kHz PWM. Motors: Emax ECO II 2306 1700KV, 14 poles (7 pole
pairs), up to about 18,500 rpm (see `hardware/motor-board/POWER.md`).

| Needed by the notes | AN1292 example | Mayfly motor board | OK? |
|---|---|---|---|
| Phase current | 2 shunts, third phase calculated | 3 shunts, all read at the same moment, own sense wires | Yes, better |
| Current read once per PWM period | Yes | Yes, three converters per motor | Yes |
| Battery (bus) voltage | Fixed value for scaling | Measured every period (V_BUS) | Yes, better |
| Phase voltage | Not used | Divider on every phase | Yes, extra: catching a spinning motor |
| Computing time | 40 MHz chip, 15-24 us of each 50 us | About 3,540 clock cycles per motor per calculation | Yes |
| Overcurrent cut-off | Comparator | Comparators on every shunt, plus short-to-ground on V_BUS | Yes |
| Motor temperature | Not covered; the note says the estimator drifts with temperature | Sensor beside the MOSFETs, not in the motor | Partly |
| Motor values R, L, voltage constant | Measured by hand | Not measured yet | **To do** |

**Conclusion:** the hardware is enough for sensorless FOC as these notes
describe it. What is left is firmware and measurement.

## Points to watch

1. **Few PWM periods per electrical turn.** At 18,500 rpm with 7 pole pairs the
   motor turns 2,160 times a second electrically: 11 PWM periods per turn at
   24 kHz, so the rotor moves about 32 degrees between two calculations (19
   degrees at hover). The firmware must correct the angle for the delay between
   measuring and switching, or the estimate lags and the motor loses torque.
   If that is not enough, 32 or 48 kHz is the fallback: more switching heat,
   and half the computing time at 48 kHz.
2. **Start-up.** No estimate is possible at standstill. AN1292 starts with a
   fixed-current open-loop ramp and switches to the estimator once the motor
   spins fast enough. Tune the switch point on the bench.
3. **Motor values.** Measure R and L between two motor wires and halve them.
   Get the voltage constant by spinning the motor and measuring the voltage it
   makes. The board can measure all three itself later.
4. **Temperature drift.** The estimator depends on R and the voltage constant,
   which both change as the motor warms. Check the estimate on a warm motor.
5. **Field weakening: not planned.** The 1700KV winding was chosen so full speed
   needs no field weakening. The notes warn that if control is lost during field
   weakening, the motor's voltage can rise above the battery and damage the
   board.
6. **Current noise.** AN1292 limits how fast the current is allowed to change,
   because of measurement noise. Expect the same.
