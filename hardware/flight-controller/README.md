# Flight controller

STM32H743, gyro, barometer, log memory, SX1280 radio, CAN FD and two 5 V converters.

Status: schematic drawn and reviewed once against the datasheets. Electrical rule check without errors. Fifth placement of all 178 parts on a 45 x 45 mm board, both sides used. Not routed.

Open `flight-controller.kicad_pro` in KiCad. Our own symbols and footprints are in `../library`.

## Decisions in the schematic

- USB and battery power meet through two diodes, so neither can feed the other. The flight 5 V is therefore about 4.6 V
- 5 V to the GPS board (0.4 A) and to the lights and distance sensor (0.6 A) goes through current limiters. A shorted cable cannot pull down the flight controller
- Video power is on by default. `VIDEO_OFF` high switches it off, so a processor restart does not interrupt the picture
- Motor plug: battery, battery, ground, DShot 1 to 4, ground. The motor board must use the same order
- CAN plug: ground, CANH, CANL, ground. This board holds one of the two 120 ohm terminations
- The gyro and barometer have their own quiet 3.3 V supply
- Barometer: Bosch BMP580 at I2C address 0x46. It replaces the LPS22DF, which is sold out but has the same pins and pad positions. Cover it with open-cell foam
- Mounting holes are 4 mm. They take M3 rubber grommets or rigid sleeves, so both can be tested in flight
- Battery input: worst case 1.5 A at 12 V and 1.7 A at 10.6 V (video 9 W, everything else about 7 W). The plug carries 2 A. The fuse is 3 A, here and on the motor board, because a warm 2 A fuse may only carry 1.3 A for long
- U19 raises the light data to the supply voltage of the lights. Many lights do not accept 3.3 V
- Optional fan (J10): the plug is **not mounted**, only its pads are there. The rest of the circuit is mounted: transistor Q2 switches the fan to ground, D7 takes the switch-off current, R64 keeps it off at start. Processor pin PA2, timer 2 channel 3. 5 V from the same 0.6 A supply as the lights and distance sensor: use a fan of 0.2 A or less. Pin 1 is 5 V, pin 2 is the switched side
- No fuel gauge chip. Charge is worked out in firmware from the battery current (motor board, over CAN) and the total voltage. Single cells are not measured

## Placement

- Gyro on the bottom side, 7.7 mm from the centre. More than 4 mm clear of the processor on the other side and at least 12 mm from every converter and inductor, so it warms up less
- Barometer on the top side, more than 4 mm from the processor. Keep it under the foam and out of the propeller air
- The centre of the board turns least when the board bends, so the gyro should not move further out than 8 mm
- The radio chip, crystal and antenna parts copy the gamepad layout exactly. Nothing sits within 1 mm of the antenna line. The GPS plug on the bottom side reaches 1.6 mm under the edge of the antenna socket, with the ground layer in between
- Every 100 nF capacitor is within 1.7 mm of its pin, the larger ones further out. 1 uF and smaller are 0402
- Bottom side, back edge: pads for the fan plug (JST SH, 2 pins), between the legs of the USB socket
- Top side: motor board plug in front, video and lights on the left, USB and debugger at the back
- Bottom side: CAN plug in front, GPS and distance sensor plugs on the right. Motor and CAN plugs sit the same way as on the motor board, so those two cables are short

## For the other boards

- Motor board: a fuse at the battery pins of the 8-pin plug, to protect the cable
- Video board: a diode in its own USB 5 V, so its USB port cannot feed the battery side through our converter

## For the firmware

- Switch the video off below 10 V, to keep the battery plug within its rating
- Battery: add up the current, correct it with the resting voltage at power-up, and allow for the voltage drop at high throttle

- I2C4 (distance sensor) only works with BDMA and the memory in domain D3
- BMP580: leave the interrupt output switched off, because its pin is grounded
- DMA cannot reach the DTCM memory
- Read `VID5V_SENSE` before driving `VID_TX`

## Still open

- Second pair of eyes on the schematic
- Current on the 5 V rails: measure once the GPS, lights and video board exist
- LCSC numbers for about 24 parts

Before routing or reviewing: work through `docs/references/CROSS-CHECK.md`.
