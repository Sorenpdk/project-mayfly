# Reading list: motor board (ESC) and flight controller

Application notes and reference designs from the chip makers, collected 21 December
2026. Linked, not copied. Sorted by how much they matter for Mayfly. Sensorless FOC
theory is in `motor-control.md`.

## Motor board (ESC)

### Read first: the parts we actually use

| Document | Why |
|---|---|
| [ST AN5306: OPAMP usage in STM32G4](https://www.st.com/resource/en/application_note/dm00605707-operational-amplifier-opamp-usage-in-stm32g4-series-stmicroelectronics.pdf) | Our current amplifiers are inside the STM32G474. Covers gain setting, offset, low-side shunt sensing and **dual-motor control with one chip**, which is exactly our setup |
| [ST AN4076: two- or three-shunt current sensing in 3-phase inverters](https://www.st.com/resource/en/application_note/an4076-two-or-three-shunt-resistor-based-current-sensing-circuit-design-in-3phase-inverters-stmicroelectronics.pdf) | Shunt sizing and the sense circuit. Use it for the "current amplifier" and "shunt power" checks still open in the motor board README |
| [TI DRV8300 data sheet](https://www.ti.com/lit/gpn/drv8300), sections 9.2 and 11 | Our gate driver. Bootstrap and GVDD capacitor sizing, layout example |
| [TI SLVA959: Best practices for board layout of motor drivers](https://ti.com/lit/SLVA959) | Power loops, switch node, vias, bypass capacitors, grounds. **Read before routing the motor board** |
| [TI SLVAF66: System design for high-power motor drivers](https://ti.com/lit/SLVAF66) | Ringing, negative voltage spikes, gate pull-downs, brake vs coast. Matches our open "ringing at the MOSFETs" point |

### Drone ESC reference designs: compare with ours

| Design | What it is | Worth looking at |
|---|---|---|
| [ST STEVAL-ESC001V1](https://st.com/en/evaluation-tools/steval-esc001v1.html) ([data brief](https://www.mouser.com/datasheet/2/389/steval_esc001v1-1848295.pdf)) | Drone ESC, STM32F303, 3-shunt sensorless FOC, 6S | Closest to ours: same chip family, same 3-shunt method. Schematic and firmware available |
| [TI TIDA-00916 / TIDUCF1: high-speed sensorless FOC for drone ESCs](https://edgeworker.ti.com/lit/pdf/tiducf1) | C2000 + DRV8305, 3S | Tested to 1.2 kHz electrical (12,000 rpm, 6 pole pairs). Our motors need about 2.2 kHz, so this is a useful lower bound |
| [TI TIDA-00643 / TIDUAK1: 15 A drone propeller controller](https://ti.com/lit/pdf/tiduak1) | 4.4-30 V, 15 A | Power stage and thermal layout at our current per motor |
| [Infineon REF_ESC_48V_80A_FOC user manual](https://www.infineon.com/assets/row/public/documents/24/44/infineon-user-manual-ref-esc-48v-80a-foc-usermanual-en.pdf) | 24-60 V, 80 A, logic and power boards stacked | Bigger drone, but a modern (2025) design with CAN, like ours |
| [Microchip drone 3S ESC reference design](https://www.microchip.com/en-us/tools-resources/reference-designs/drone-propeller-reference-design) | 3S ESC | Third opinion on a small ESC |
| [Qorvo: Drone power systems design guide](https://www.qorvo.com/products/d/da010092) | Battery to propulsion, 2026 | System view: battery, BMS, ESC |
| [ST MCSDK overview](https://st.com/st-mc-suite) | ST's motor control software | Its motor profiler measures R, L and Ke: compare with our own measurement |

## Flight controller

| Document | Why |
|---|---|
| [ST AN4938: STM32H74x/H75x hardware development](https://www.st.com/resource/en/application_note/an4938-getting-started-with-stm32h74xig-and-stm32h75xig-mcu-hardware-development-stmicroelectronics.pdf) | Our processor (STM32H743). Supplies, decoupling, clocks, reset, boot, debug. **Use it for the flight controller review** |
| [ST LSM6DSK320X product page](https://www.st.com/en/mems-and-sensors/lsm6dsk320x.html) and [data sheet](https://www.st.com.cn/resource/en/datasheet/lsm6dsk320x.pdf) | Our gyro, with improved vibration immunity. No application note of its own yet |
| [ST AN6119: LSM6DSV320X application note](https://www.st.com/resource/en/application_note/an6119-lsm6dsv320x-6axis-imu-with-ai-highg-accelerometer-and-embedded-sensor-fusion-for-highend-applications-car-crash-detection-stmicroelectronics.pdf) | Sister chip with the same dual accelerometer. Closest guide for registers, filters and FIFO until ST publishes one for ours |
| [ST TN0018: handling, mounting and soldering MEMS](https://www.st.com/resource/en/technical_note/CD00134799.pdf) | Linked from the gyro data sheet. Copper and parts under and around the sensor, stress from the board |
| [TDK AN-000393: IMU PCB design and MEMS assembly](https://invensense.tdk.com/wp-content/uploads/2023/01/AN-000393-TDK-InvenSense-IMU-PCB-Design-and-MEMS-Assembly-Guidelines-v1.4.pdf) | Written for TDK's sensors, but the layout advice is general: no tracks under the sensor, keep it away from board flex and mounting holes |
| [Analog Devices: vibration effects in drone IMUs](https://www.analog.com/en/resources/technical-articles/vibration-effects-drone-imus.html) (Oct 2026) | Why propeller vibration becomes drift, and why filtering cannot fully remove it. Supports soft-mounting the flight controller |
| [Analog Devices: practical ways to assemble MEMS inertial sensors](https://www.analog.com/en/resources/technical-articles/overcoming-disorientation-practical-ways-to-assemble-mems-inertial-sensors.html) | Mounting, resonances, heat sources near the sensor |
| [PX4: vibration isolation](https://docs.px4.io/main/en/assembly/vibration_isolation.html) | How an open autopilot handles mounting, and how to check vibration from logs |

## What to do with them

- [ ] Before routing the motor board: SLVA959 and the DRV8300 layout section
- [ ] Current amplifier check (motor board README): AN4076 and AN5306
- [ ] Ringing and spikes: SLVAF66, then measure
- [ ] Flight controller review: AN4938 line by line, TN0018 and AN-000393 for the gyro area
- [ ] Compare our motor board with the STEVAL-ESC001V1 schematic
