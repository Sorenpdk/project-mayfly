# Debug adapter

Small passive board between the J-Link and our 8-pin flat cable. No parts with firmware.

One adapter and one cable fit every board: gamepad, flight controller and both motor chips. All use a Hirose FH12-8S-0.5SH with the same pin order:

| Pin | Signal |
|---|---|
| 1 | Ground |
| 2 | 3.3 V sense, tells the debugger the voltage. Does not supply the board |
| 3 | SWDIO |
| 4 | SWCLK |
| 5 | Ground |
| 6 | SWO |
| 7 | Reset |
| 8 | Ground |

Check pin 1 with a meter before the first use.

Status: not drawn yet.
