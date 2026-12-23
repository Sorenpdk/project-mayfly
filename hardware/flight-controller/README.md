# Flight controller

STM32H743, gyro, barometer, log memory, SX1280 radio, CAN FD and two 5 V converters.

Status: schematic drawn and reviewed once against the datasheets. Electrical rule check without errors. All 178 parts on a 45 x 45 mm board, both sides used, four layers. Routed on 23 December 2026, waiting for review. Do not order yet.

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
- Top side: motor board plug on one edge, USB and debugger on the opposite edge, video and lights on a side edge
- **Direction in the drone:** the board is turned 180 degrees, like the motor board. Motor and CAN plugs face the tail, like the plugs on the motor board, so those two cables stay short. USB and debugger face the front. The arrow marked FRONT on the board points that way. Seen from above, the video plug is then on the right and the GPS plug on the left
- Bottom side: CAN plug on the same edge as the motor plug, GPS and distance sensor plugs on the side edge

## Routing, 23 December 2026

- Layers: JLCPCB stackup JLC04161H-7628, 1.6 mm: signals, ground, 3.3 V, signals. The stackup is entered in the KiCad file
- The ground layer has no tracks at all. The 3.3 V layer carries hops of 36 signals, 339 mm together, because the outer layers are full. No power, radio, USB, crystal or gyro supply track is on it. Length in mm: GPS_RX 32, VBAT_SENSE 28, DIST_INT 21, GPS_TX 18, GYRO_INT 17, DSHOT1 16, R52-Pad2 15, R51-Pad2 13, GYRO_MISO 13, DSHOT3 12, NRST 11, LOG_CS 11, EXT5V_FAULT_N 10, DIST_SCL 10, USB_PRESENT 9, SWCLK 9, SWDIO 8, MAG_SCL 8, BARO_SDA 8, LOG_MISO 7, GYRO_CS 7, DIST_SDA 7, MAG_SDA 7, M2_OUT 5, SWO 5, CAN_FAULT_N 5, GYRO_MOSI 4, M3_OUT 4, LED_YELLOW 4, M4_OUT 3, M1_OUT 3, DSHOT4 2, DSHOT2 2, VIDEO_OFF 2, D4-A 2, BARO_SCL 1
- Tracks are at least 0.2 mm, gaps 0.2 mm, vias 0.5 mm with a 0.3 mm hole
- Narrowest power copper: battery input 2.30 mm, battery to the converters 0.95 mm, flight 5 V 0.75 mm (beside the mounting pads of J6 and J8), video 5 V 0.75 mm, USB 5 V 0.35 mm for 2 mm at the plug
- The 5 V tracks to the plug protection chips and the feedback resistors are 0.2 to 0.5 mm wide. They carry a few milliamps. The main current runs in the copper areas above
- One small patch of the 3.3 V layer (2.5 mm2, under the right side of the processor) is cut off by the hops. Tracks and vias on the outer layers feed it. The rest of the 3.3 V layer is one piece, and so is the ground layer
- The radio part copies the gamepad layout track by track, including the small inductor L4
- CAN high and CAN low run side by side on the bottom layer from the chip to the plug, without a via. The USB diode D3 sits in the corner beside the USB plug, 24 mm from the gyro and 20 mm from the barometer
- Points that differ from our rules, because the space is taken: capacitors C11, C32, C33, C38, C40, C43, C47, C54 and C64 have their ground via 1 to 1.6 mm away instead of right at the pad. 14 of 84 vias on fast signals have their nearest ground via 2 to 3.7 mm away (target 2): BARO_SCL, BARO_SDA, CANH, CAN_TX, DSHOT1, DSHOT3, DSHOT4, GYRO_INT, GYRO_MOSI, RF_DIO1, RF_MOSI, RF_SCK, USB_DP
- `flight-controller.kicad_dru` checks the rules that KiCad can check. Each rule was tested on the real board and on a copy broken on purpose

## For the other boards

- Motor board: a fuse at the battery pins of the 8-pin plug, to protect the cable
- Video board: a diode in its own USB 5 V, so its USB port cannot feed the battery side through our converter

## For the firmware

- Switch the video off below 10 V, to keep the battery plug within its rating
- Battery: add up the current, correct it with the resting voltage at power-up, and allow for the voltage drop at high throttle

- The board sits 180 degrees turned in the body. Turn the gyro axes to match before the first flight, and test it by hand: nose down must read as nose down
- On USB power alone, keep the lights, distance sensor and video off, and stay below 500 mA
- Measure the gyro temperature in flight and correct for it: the motor board below gets warm
- `GYRO_INT` and other interrupt pins with the same pin number share one line in the processor. Check this in the first pin plan
- I2C4 (distance sensor) only works with BDMA and the memory in domain D3
- BMP580: leave the interrupt output switched off, because its pin is grounded
- DMA cannot reach the DTCM memory
- Read `VID5V_SENSE` before driving `VID_TX`

## Still open

- Second pair of eyes on the schematic
- Current on the 5 V rails: measure once the GPS, lights and video board exist
- LCSC numbers for about 24 parts

Before routing or reviewing: work through `docs/references/CROSS-CHECK.md`.
