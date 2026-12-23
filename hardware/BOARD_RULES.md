# Board rules

These rules apply to every Mayfly board. KiCad checks the ones marked (K) by itself, through the `.kicad_dru` file next to each board. The rest are checked by a person or by Claude.

The numbers and sources are in `LAYOUT_GUIDE.md`. Two checks run while we route: KiCad's own rules, and the Mayfly check in `tools/`. Both must be clean, or the exception explained, before a board is ready.

**The datasheet always wins.** Read the layout section of every chip before placing it.

## Layers and sides

1. Use at most four layers. Go to six only when four has been tried and cannot work, and write down why.
2. Put all parts on one side when they fit. Use both sides only when the board would otherwise be too large, or when a short current loop needs it. Then keep heavy and tall parts on one side.

## Routing

1. Start from JLCPCB's four-layer stackup JLC04161H-7628: top signals, ground, 3.3 V, bottom signals.
2. The ground and 3.3 V layers may carry short signal tracks when the outer layers run out of room, but never split them or degrade them badly:
   - Keep inner tracks short (hops, not long runs). Never let a track or a row of vias cut a plane in two or leave an island.
   - No inner tracks for power, radio, stick, USB or crystal nets. (K)
   - No inner tracks under analog areas: the radio and its antenna filter, the stick inputs, the processor's analog supply (VDDA) and the switching converter.
   - Prefer the 3.3 V layer for signals. Keep ground whole under the radio, the USB pair and other fast signals, since it is their return path.
   - High-current paths stay on the outer layers.
   - After routing, check that each plane is still one piece with no narrow necks, and list which signals use an inner layer.
3. Route in this order: power, radio, USB, crystals, sensors and sticks, then everything else.
4. Normal tracks are 0.2 mm. Gaps are at least 0.2 mm, and vias at least 0.5 mm with a 0.3 mm hole. (K for gaps and vias)
5. Size power copper for its current, and check the narrowest spot, not only the average. KiCad does not report a narrow neck in a copper area.
6. Place every decoupling capacitor as close as possible to the supply pin it serves (VDD, VDDA, VIN, VCC). Give every supply pin its own.
   - Order by size: the smallest value closest to the pin, then larger ones further out (100 nF, then 1 uF, then 10 uF).
   - Same side as the chip if there is room, otherwise straight under the pin.
   - The track goes from the supply through the capacitor to the pin. The ground side gets its own via right at the pad.
   - Target: the smallest one within 2 mm, measured pad to pin.
7. Keep converter loops small, and keep sticks and sensors at least 1 mm from the switching copper. (K for the sticks)
8. The antenna track stays on top, 0.32 mm wide, without vias, with other signals at least 1 mm away. (K) Confirm the width in JLCPCB's calculator before ordering.
9. Run the USB pair together, short, over unbroken ground.
10. Add a ground via where a fast signal changes layer.
11. Keep tracks and parts clear of the screw posts.
12. Moving a connector, button or hole means checking the case again.

## Gyro and barometer

1. No vias or tracks under the sensor on its own side.
2. More than 2 mm from screw holes, at least 10 mm from buttons and the antenna socket, and at least 8 mm from cable plugs (gyro).
3. Near the middle of the board, between the mounting points.
4. Away from warm parts, also those on the other side of the board.
5. No test points within 3 mm.

## Plugs, polarity and markings

1. Every cable plug fits one way only. Two plugs on the same board never share the same size and pin count if they carry different signals or voltages.
2. Every battery input survives a reversed battery: a keyed plug or polarized holder, and a circuit that blocks it on the motor board.
3. Print large + and - beside every battery and capacitor pad.
4. Print the name of every plug and mark pin 1. Print the signals too where there is room.
5. Print voltage limits, motor numbers, board name and revision. The flight controller also gets an arrow pointing forward.
6. Text is at least 1 mm high with 0.15 mm lines, and no part may cover it.

## Review

Do these in order. A board is ready to order only when every line is done.

1. **Circuit:** compare every chip with its datasheet: each pin, supply range, capacitor values, pull-ups, start-up and reset state.
2. **Power:** add up the current on each supply, and check voltage, heat and what happens with a flat or reversed battery.
3. **Processor pins:** confirm every pin can do its job, and that programming and boot pins are reachable.
4. **Footprints:** compare every part that is not a standard size with the manufacturer's drawing, including pin 1 and the pad under the chip.
5. **Connectors:** check pin order against the real mating part, not against a guess.
6. **KiCad checks:** no errors, no missing connections, board matches schematic. Every remaining warning is explained.
7. **Layout by eye:** look at each layer alone, then go through the routing rules above.
8. **Test points:** every supply, the programming port and the radio lines can be reached with a probe.
9. **Case:** load the board into the case model and check heights, holes and cables.
10. **Parts:** every part has an order number, is in stock, and has the right package.
11. **Factory files:** open them in a separate viewer and check part rotation in the assembly preview.

## How findings are written

- **Must fix:** the board will not work, or could be damaged or unsafe.
- **Should fix:** works, but with a real risk.
- **Nice to have:** tidy-up.

Each finding names the part or net, says what is wrong, gives the source (datasheet page or measurement) and suggests a fix. Anything that could not be checked is listed as "not checked", never as passed.
