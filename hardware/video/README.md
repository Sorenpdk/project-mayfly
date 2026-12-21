# Video board

ESP32-P4 (video, camera, recording) and ESP32-C5 (Wi-Fi on 5 GHz) on one board,
44 x 34 mm, in the nose. Camera on a Raspberry Pi 22-pin cable, microSD card,
USB-C for firmware.

Status: **schematic, first draft.** Not placed, not routed. Do not order.

## Agreed with the flight controller

- 7-pin plug: 5 V, 5 V, ground, data in, data out, ground, ground
- A diode in the board's own USB 5 V, so USB cannot feed the battery side of the drone
  (D2 here; D1 also stops USB from feeding the flight controller's video supply)

## Sheets

1. Power: plug from the flight controller, USB-C, 3.3 V regulator, core regulator
2. Processor: ESP32-P4NRW16X, 16 MB flash, 40 MHz crystal, start-up parts
3. Wi-Fi: ESP32-C5HF4, 48 MHz crystal, antenna match, u.FL socket
4. Camera, memory card, status light, test pads, mounting holes

## Power

- 5 V comes from the flight controller (`+5V_VID`, up to 1.8 A) or from USB.
  Two SS34 diodes keep the two from feeding each other. 5 V on the board is
  about 4.7 V after the diode.
- TLV62569 makes 3.3 V (3.31 V, 2 A) for everything.
- A second TLV62569 makes the processor core supply (about 1.1 V). This is how
  Espressif wants it: the processor switches it on (EN_DCDC) and trims it
  (FB_DCDC). Two 499k resistors and 22 pF are required. Espressif lists this
  regulator as tested.
- Peak load on 3.3 V is about 1.5 A: processor core at least 0.5 A (datasheet),
  Wi-Fi about 0.41 A when sending on 5 GHz (datasheet), camera about 0.25 A,
  memory card about 0.1 A.
- The processor makes its own smaller supplies: VDDO_FLASH (3.3 V, flash),
  VDDO_PSRAM (memory inside the chip) and VDDO_3, which firmware must set to
  2.5 V for the camera port (VDD_MIPI_DPHY, 2.25-2.75 V) before the camera starts.

## Processor pins (ESP32-P4)

| GPIO | Net | Use |
|---|---|---|
| 7, 8 | CAM_SDA, CAM_SCL | Camera I2C, 2.2k pull-ups |
| 9 | CAM_EN | Camera on (100k pull-down) |
| 16, 17 | C5_HS, C5_DR | Wi-Fi handshake and data ready |
| 18, 19 | C5_EN, C5_BOOT | Wi-Fi reset and boot pin |
| 20-23 | C5_SCK, C5_MOSI, C5_MISO, C5_CS | SPI to the Wi-Fi chip (P4 is master) |
| 24, 25 | USB_DN, USB_DP | USB serial/debug: firmware without buttons |
| 35 | BOOT | Start-up pin, 10k pull-up (start from flash) |
| 37, 38 | U0_TX, U0_RX | Test pads only (start-up pins) |
| 39-44 | SD_D0-D3, SD_CLK, SD_CMD | Memory card, slot 0, 22 ohm series |
| 45 | SD_DET | Card detect |
| 49, 50 | P4_TX_C5, C5_TX | UART to the Wi-Fi chip (to update it) |
| 51, 52 | TEL_TX, TEL_RX | UART to the flight controller |
| 53 | LED | Status light |

The camera uses MIPI CSI lanes 0 and 1 and the clock lane. Display port and
high-speed USB are not used. Unused pins have no-connect marks.

## Wi-Fi chip pins (ESP32-C5)

SPI on its fixed pins: GPIO6 CLK, GPIO7 MOSI, GPIO2 MISO, GPIO10 CS.
GPIO8 handshake, GPIO9 data ready, GPIO28 boot (10k pull-up),
UART0 to the P4 (499 ohm on TX), USB on test pads.
Only the 5 GHz antenna pin is used; the 2.4 GHz path is not mounted.

## Checks done

- KiCad ERC: 0 errors. 2 warnings: VDD_ANA and VDD_BAT are marked
  "bidirectional" in Espressif's symbol, so KiCad notes them on the 3.3 V
  supply. 6 library notes (symbols copied into the sheets).
- Every one of the 105 P4 pins compared with the pin table in Espressif's
  datasheet: names and nets match. Same for the C5 pins.
- Every footprint exists and its pads match the symbol.

## Not done / open

- Crystals: 40 MHz (P4) and 48 MHz (C5) parts not chosen. Load capacitors are
  "TBD" until then. The C5 needs the 24 nH series inductor on XTAL_P.
- C5 VDDA1/VDDA2 filter inductor: value "TBD" (C5 reference design).
- C5HF4 pin 29 (VDD_SPI): marked not-connected in Espressif's symbol, but the
  datasheet note is unclear for the in-package flash version. A 0 ohm link and
  1 uF are reserved, not mounted. Check before ordering.
- Antenna match: all values need tuning with a network analyser.
- Camera cable: check which side the contacts are on (FH12 is bottom-contact)
  against the cable used.
- microSD card detect: assumed to close to ground with a card in; check the
  Hirose drawing.
- P4 footprint is Espressif's own (QFN-104, 0.35 mm). Its centre pad is 9
  squares; check against the package drawing.
- Flash footprint WSON-8 6x5 mm with a 3.4 x 4.0 mm pad: check against
  Winbond's drawing.
- Placement: 122 parts on 44 x 34 mm will be tight. Not tried yet.
- Not routed (on purpose).
