# Power calculation, battery to propeller

20 December 2026. Calculated, not measured. Model: `hardware/tools/power_model.py`.

## Result

- The MOSFETs, gate resistors and current sensing are right for this motor. One part changed: the 10 V inductor, see Supplies.
- The battery is the limit, not the board. It sags about 3 V at 45 A, so the motors reach 18,500 rpm, not 22,000.
- Thrust to weight is 3.0 to 1 on a full battery and 2.0 to 1 on an empty one, not 4 to 1.
- The PWM timing between the motors must change, or the two large capacitors are overloaded already in hover.
- A motor wire shorted to ground now switches the MOSFETs off within about 2 to 4 us. Simulated, not tested.

## Starting values

| Item | Value | Source |
|---|---|---|
| Motor | Emax ECO II 2306 1700KV, 74 mOhm, 14 poles | Emax. 25 % added for a warm winding |
| Motor inductance | 10 uH per phase | Assumed. 5 to 15 uH changes top speed by 1 to 3 % |
| Propeller | 5 x 4.3 x 3 | Fitted to the bench test of the 2300KV version |
| Battery | 4 x Molicel P45B, 15 mOhm per cell | Datasheet. Not cold, not worn |
| Plug and wires | 5.9 mOhm | XT60, 0.2 m of 14 AWG and an allowance for joints |
| Take-off weight | 711 g | Plan |
| Other electronics | 15 W | Flight controller and video, worst case |

Check: with the values of the tested 2300KV motor the model gives 37, 120, 287 and 522 W at its four test speeds. Measured: 37, 121, 282 and 504 W.

## Over the speed range

Full battery is 16.6 V at rest, half 14.8 V, empty 13.0 V.

| | Speed | Total thrust | Battery current | Voltage on the board | Motor current, peak | Duty used | Heat on the board |
|---|---|---|---|---|---|---|---|
| Idle, full | 4,000 rpm | 100 g | 2.1 A | 16.5 V | 1.7 A | 15 % | 2.3 W |
| Hover, full | 10,700 rpm | 711 g | 11.2 A | 15.8 V | 6.6 A | 44 % | 4.0 W |
| Hover, empty | 10,700 rpm | 711 g | 14.7 A | 12.0 V | 6.6 A | 58 % | 4.0 W |
| Cruise, full | 14,700 rpm | 1,350 g | 24 A | 15.0 V | 10.2 A | 65 % | 6.6 W |
| Most power, full | 18,500 rpm | 2,140 g | 45 A | 13.5 V | 14.0 A | 93 % | 12.0 W |
| Most power, half | 17,050 rpm | 1,810 g | 41 A | 12.0 V | 12.2 A | 95 % | 9.9 W |
| Most power, empty | 15,100 rpm | 1,420 g | 36 A | 10.6 V | 10.5 A | 95 % | 8.0 W |

Where the power goes at 45 A (about 750 W from the cells):

| | Loss |
|---|---|
| Battery, plug and wires | 133 W |
| Motors, copper and iron | 4 x 26 W |
| Motor board | 12 W |

- The battery runs out of voltage before 45 A, except when it is full. The 60 A estimate for four motors was for a supply that does not sag.
- With a battery at twice the resistance (cold or worn): 1,690 g full, 1,070 g empty, and 9.1 V on the board.
- Other windings: 1900KV gives the same thrust on a full battery, 5 % more at half and 11 % more when empty. 2400KV gives 14 % more when empty, 3 % less when full, and draws about 40 % more motor current. 1700KV stays the choice unless the thrust on an empty battery matters more.

## MOSFETs

Per motor (6 MOSFETs), 1.8 mOhm x 1.45 when hot:

| | Conduction | Switching | Dead time | Sum |
|---|---|---|---|---|
| Hover | 0.17 W | 0.23 W | 0.11 W | 0.5 W |
| Cruise | 0.41 W | 0.29 W | 0.17 W | 0.9 W |
| 45 A | 0.77 W | 0.34 W | 0.24 W | 1.3 W |
| 25 A peak, short burst | 2.45 W | 0.56 W | 0.42 W | 3.4 W |

- At most 0.6 W in one MOSFET. The junction is about 1 C hotter than the pad under it, so the board temperature decides. See the heat table in README.md.
- Avalanche: turn-off at 50 A with 5 nH of stray inductance adds about 12 V, so 29 V at a full battery. Limit 40 V. During a surge clamped at 29 V it can touch 40 V; the energy is then about 6 uJ, against 189 mJ allowed.
- Safe operating area, read by eye from diagram 3 of the datasheet (25 C case) and halved for a 100 C case:

| At 16.8 V | 25 C | 100 C |
|---|---|---|
| 1 us | 633 A | 316 A |
| 10 us | 170 A | 85 A |
| 100 us | 25 A | 13 A |

Normal switching is 50 A for about 50 ns, and two shorted motor wires about 110 A for about 0.1 us. Both are inside the 1 us limit, also when hot.

## Gate drive

| Gate resistor | Fastest edge at 16.8 V | Slowest turn-off | Verdict |
|---|---|---|---|
| 4.7 ohm | 2.6 V/ns | 104 ns | Above the 2 V/ns the DRV8300 allows |
| **10 ohm** | **1.8 V/ns** | **139 ns** | **Passes both** |
| 15 ohm | 1.4 V/ns | 171 ns | Longer than the shortest driver dead time, 150 ns |

- 10 ohm is the right value. It is the middle of a narrow window, so do not change it without this table.
- Set 300 ns dead time in the motor chip as well. It leaves margin above the driver's own 150 to 280 ns.
- Gate voltage: low side 9.4 V. High side about 8.8 V at the highest duty. The MOSFET is fully on from 4.5 V.
- When the board falls below about 10.3 V, the 10 V supply follows the battery down. At 9.1 V the gates still get about 8 V.
- False turn-on: the fastest edge lifts a closed gate by up to 0.8 V. The lowest threshold is 1.3 V at 25 C, and it falls with heat, so check this with an oscilloscope on the hot board.
- Boot capacitor: 1 uF keeps about 0.35 uF at 9 V. One switching cycle takes 31 nC, a dip of 0.09 V. It needs 59 nF. Charged in about 25 us at start-up.

## Current sensing

- Range +-52 A, largest current in use about 16 A, 30 A as the firmware limit. Good margin.
- Resolution 25 mA. Gain error of the chip at 32 times about 2 %, shunt 1 %.
- Offset up to 3 mV (3 A), mostly removed by measuring it at start. What drifts with heat is left, and it matters most at idle (1.7 A peak).
- Settling: the amplifier reaches about 0.4 MHz at 32 times gain, so it needs 1.8 us to settle within 1 %. With dead time and sampling the lower MOSFET must be on for about 2.4 us.

| Duty used | Lower MOSFET on, normal PWM | With one phase held low |
|---|---|---|
| 80 % | 4.2 us | 8.3 us |
| 87 % | 2.7 us | 5.4 us |
| 94 % | 1.3 us | 2.5 us |

So: above 80 % hold the phase with the lowest voltage low for the whole period, and stop at 94 %. Without this, the limit is about 88 % and top speed falls.

- Shunt heat: about 0.05 W each at 45 A. The battery shunt 0.6 W of its 3 W.
- Battery current sensor: 45 A reads 1.35 V, error about 1 % + 0.2 A. The input filter and the chip both stop at about 35 kHz, the output filter at 1.6 kHz. That is right for charge counting; no larger filter is needed.

## Protection

- Overcurrent trip: 50 A, between about 41 and 59 A. The firmware limit of 30 A stays clear of it.
- Motor wire to motor wire: about 0.5 us from trip to off. With 0.15 uH in the wires the current reaches about 110 A. A short on the board itself has far less inductance and can destroy the MOSFETs.
- Motor wire to ground: the current skips the phase shunts, and the battery sensor needs 30 us. Solved with comparator 1, see below.
- Reversed battery: 0.3 W in each of the four MOSFETs at 45 A. The gate gets the battery voltage up to 12 V, then D3 holds it.
- Connecting the battery: about 200 A for under 0.1 ms into the empty capacitors. Expect a spark at the plug.

## A motor wire shorted to ground

Such a short empties the ceramic capacitors, so the battery voltage on the board falls about 2 V within a few microseconds. Normal flying cannot do that so fast. Each motor chip has one unused comparator, number 1, and now watches this voltage.

- Changed: V_BUS moved from PC3 to PB1 (ADC1_IN12 and COMP1_INP), IBAT moved to PC3 (ADC1_IN9), and C510 and C610 went from 100 nF to 100 pF. No added parts.
- The firmware averages V_BUS over about 100 us and sets the limit 2 V below it, with DAC3 channel 1. The comparator output goes straight to the break input of timers 1 and 8. No code runs between the short and switch-off.
- Both chips see the same dip, so all four motors stop.

Simulated with a 16.6 V battery, 130 uF of ceramic capacitance left and 0.32 us from comparator to MOSFET off:

| Short | Comparator reacts | Highest current |
|---|---|---|
| At the motor, 0.15 uH in the wires, 5 mOhm | 2.8 us | 291 A |
| Same, 50 mOhm | 3.7 us | 208 A |
| Halfway, 0.075 uH, 5 mOhm | 1.9 us | 395 A |
| On the board itself, 0.03 uH, 5 mOhm | 1.2 us | 611 A |
| At the motor, 100 mOhm | 8 us | 136 A |

- The pulse limit of the MOSFET is 633 A at 25 C, and about 316 A at 100 C after halving. A short at the motor stays inside both. A short close to the board stays inside the cold limit only, so a MOSFET can still fail there.
- With an empty battery (13.0 V) the currents are lower, and a 100 mOhm short takes about 18 us. The MOSFET heats by only about 2 C in that time.
- False alarms: from 11 to 45 A in 0.3 ms plus 0.45 V of ripple gives a dip of 1.1 V. Limit 2 V, so 0.9 V margin. With an average over 400 us or longer the margin is gone.
- Weaker shorts, under about 100 A: the battery sensor must catch them. Firmware: above 60 A in total, switch off within 1 ms. Send it over CAN, because only the rear chip sees the battery current.
- STDRIVE101 and DRV8328 were considered. They watch each MOSFET, but take 4.4 us and about 3 to 4 us, and need a redesign.

## Capacitors and PWM timing

Motors that switch half a period apart still pull their current at the same moments, because each motor takes two pulses per period. They must be a quarter period apart.

Current in each of C4 and C5 (rated 1.79 A at 105 C):

| | As planned, half a period apart | A quarter period apart |
|---|---|---|
| Hover | 4.7 A | 0.7 A |
| Cruise | 6.2 A | 2.2 A |
| 45 A | 5.4 A | 3.1 A |

- The two motors on one chip stay half a period apart, so their measurements do not collide. The **front chip runs a quarter period after the rear chip**.
- Both chips share one clock, so the offset does not drift once set. Set it from the same CAN message, which both chips receive at the same time. No extra wire or chip.
- At 45 A the capacitors are still above their rating. They tolerate it in short bursts when cool (about 0.27 W each). For long full throttle, use a third capacitor or polymer types.
- Ceramic capacitors: 26 pieces, at most 0.5 A each.
- This assumes 5 uF left in each 10 uF ceramic at 16 V, and all motors at the same speed. Measure it.

## Throttle steps and braking

- Hover to nearly full: about 0.18 s. The battery limit decides, so more than 20 A motor current does not make it faster. Voltage on the board falls to 13.5 V.
- Braking from 18,500 to 6,000 rpm releases 45 J in the four rotors. The capacitors can take only 0.06 J before 20 V, so the battery must take the rest.

| Braking | Time | Into the battery | Highest voltage |
|---|---|---|---|
| None, the propeller slows itself | 0.27 s | 0 A | 16.7 V |
| Limited to 10 A into the battery | 0.10 s | 10 A | 17.5 V |
| Full, 30 A per motor | 0.05 s | 43 A | 19.7 V |

Rule for the firmware: at most 10 A back into the battery, less from 17.5 V and none at 18 V. Never brake after the battery is lost: D1 cannot absorb 45 J.

## Supplies

- They switch off between 6.2 and 8.0 V. The lowest voltage on the board is 10.6 V, and 9.1 V with a cold or worn battery. Margin at least 1.1 V.
- Firmware: start reducing the current limit at 11 V, so that a weak battery cannot cause a reset.
- 10 V converter: about 20 mA load. 3.3 V converter: an estimated 0.25 A of 0.6 A, with 15 uH where TI's table gives 10 uH.
- Inductors: TI wants a saturation current above the current limit, 1.1 A typical and 1.3 A at most. The 15 uH part has 1.5 A. The old 33 uH part had 0.93 A and failed, so L1 is now FHD4020S-330MT (C602034, 1.4 A), same 4 x 4 x 2 mm body.
- Ripple current: 27 % at 3.3 V, 19 % at 10 V. TI recommends 20 to 60 % of 0.6 A.
- Stability, estimated with TI's equations for the sister chip TPS560430 (SLVAE09): 3.3 V about 13 kHz and 49 to 58 degrees. 10 V about 13 kHz and 47 to 57 degrees with one motor fitted, 6 kHz and 30 to 40 degrees with all four. TI's goal is 45 degrees. The same method gives 39 to 49 degrees for TI's own 12 V example. At 20 mA the 10 V converter works in single pulses, so the estimate says little there. Measure it with a switched load.
- Voltage dividers (10k and 1.8k): read up to 21.6 V, 16.8 V gives 2.56 V. During a 29 V surge the resistor keeps the current into the pin below 1 mA.

## Not settled

- [ ] Test the short-circuit protection on the first board, through a resistor and with a current-limited supply first
- [ ] Measure the real motor: resistance, inductance and KV
- [ ] 10 V converter with a switched load: look for ringing
- [ ] Pads of the new L1 against the maker's drawing
- [ ] Ringing at the MOSFETs: only an oscilloscope can show it
- [ ] Long full throttle: third capacitor or polymer types
