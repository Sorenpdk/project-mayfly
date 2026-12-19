# Project Mayfly

A small FPV drone in the style of a DJI Mavic, designed and built from scratch as a personal academic project: our own circuit boards, firmware, radio link, motor control and 3D-printed frame.

**Status:** planning. Nothing is built yet.

## Plan

The full plan is in [Mayfly: DIY FPV drone project plan](https://claude.ai/artifact/EmeCdSetBx9bcxNS3s5dbG) (private until shared).

1. Gamepad and control radio
2. The stack: motor board, flight controller and thrust stand
3. Airframe and flight firmware
4. Video, GPS and light boards
5. Version 1: everything flies together
6. Version 2: smaller boards, folding arms

## Folders

| Folder | Contents |
|---|---|
| `docs/` | Requirements, interfaces, decisions and test reports |
| `hardware/` | Circuit boards (KiCad) |
| `firmware/` | Firmware in C (CMake) |
| `protocol/` | Message definitions that generate the C and C# code |
| `mechanical/` | CAD sources and print files |
| `simulation/` | Flight model and motor model |
| `tools/` | PC tool, ground display and test scripts |

## Safety

Keep the propellers off for all bench work. Do the first power-up of any board from a current-limited supply, never from the battery.

## License

MIT, see [LICENSE](LICENSE).
