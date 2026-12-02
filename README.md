<p align="center"><img src="Hardware-Library/logos/DOU-02-Logo.svg" alt="DOU" width="160"></p>

# GPS Modul · AselGate APRS iGate

**Code:** `ASELGATE_4021` · **Revision:** R02 · **Designer:** TA2DOU - Dogu

An add-on board for the **ASELSAN 4021** VHF mobile radio. It plugs into the radio's DB15 option port and does two jobs:

- **GPS → radio:** the GPS position (NMEA, 9600 baud) goes through the ESP32-C3 to the radio's RS232 data input.
- **Radio → internet (iGate):** the ESP32-C3 receives the radio's RS232 data output and forwards it over Wi-Fi to APRS-IS.

A 0.96" I2C OLED shows status, and a second RS232 port (J5: TX, RX, GND) on the ESP32 is free for other uses.

> **Status: R02 released.** Schematic and PCB passed two independent reviews each, the manufacturing files passed their own review, and the release is approved (G1). Manufacturing files for the Full-module variant are in [`Manufacturing/R02`](Manufacturing/R02). R01 files remain in [`Manufacturing/R01`](Manufacturing/R01). The board has not been built and tested yet.

## Block diagram

```mermaid
flowchart LR
    J1["J1 DB15 male<br/>radio option port"] -->|"VIN 11–15 V"| PROT["F1 fuse · D1 reverse diode · D2 TVS"] --> REG["U1 TI LMR51420 buck"] -->|"+3V3"| RAIL(("3V3"))
    J1 -->|"pin 7 radio TX (RS232)"| U2["U2 SP3232E<br/>RS232 transceiver"]
    U2 -->|"GPIO5 UART RX"| ESP["ESP32-C3<br/>SuperMini or MINI-1<br/>Wi-Fi → APRS-IS"]
    GPS["GPS<br/>GY-NEO6MV2 or ATGM336H"] -->|"NMEA → GPIO4"| ESP
    ESP -->|"GPIO3 NMEA"| U2
    U2 -->|"pin 15 radio RX (RS232)"| J1
    ESP <-->|"GPIO6 / GPIO7"| U2
    U2 <-->|"port 2 RS232"| J5["J5 1x3<br/>TX · RX · GND"]
    ESP -->|"I2C GPIO0 / GPIO1"| OLED["0.96 inch OLED"]
```

## Variants

One PCB, built in several ways (KiCad design variants). The ESP32 and the GPS each have two options: a plug-in module on sockets, or a part assembled by JLCPCB. Only one option per function is fitted.

| Variant | ESP32 | GPS | Outputs |
| :--- | :--- | :--- | :--- |
| **Full-module** (release) | ESP32-C3 SuperMini on sockets | GY-NEO6MV2 on socket | `Manufacturing/R02` |
| ESP_ASM | ESP32-C3-MINI-1 assembled, USB-C, BOOT/RESET | GY-NEO6MV2 on socket | On request |
| GPS_ASM | SuperMini on sockets | ATGM336H assembled, u.FL active antenna | On request |
| ALL_ASM | ESP32-C3-MINI-1 assembled | ATGM336H assembled | On request |
| GPSONLY_MOD / GPSONLY_ASM | none (R20 bridge fitted) | GY-NEO6MV2 / ATGM336H | On request |

The OLED socket is fitted in every variant with an ESP32. Details are in [`Project-README.md`](Project-README.md) ("R02 PCBA variants"). The Full-module stencil (paste layer) only fits Full-module; other variants need new outputs.

## Radio connection (DB15 option port)

From the ASELSAN 4021/4025 maintenance manual (option connector table). The board has a **male** DA-15 (2-row) connector; the radio socket is female. Use a straight-through (1:1) DA-15 M/F extension cable — not a 3-row VGA (HD15) cable.

| DB15 pin | Radio signal | Used for |
| :---: | :--- | :--- |
| 1 | Ground | GND |
| 2 | Switched 13.2 V DC (1 A max) | Board supply |
| 7 | RS232 TX data out | Radio → ESP32 (GPIO5) |
| 15 | RS232 RX data in | GPS (via ESP32 GPIO3) → radio |

All other pins are not connected.

## Board summary

| Item | Value |
| :--- | :--- |
| Supply | 11–15 V from DB15 pin 2, 500 mA glass fuse, reverse-polarity diode, SMAJ18A TVS |
| 3.3 V rail | TI LMR51420 synchronous buck (1.1 MHz, 3.3 µH, ceramic caps), ≤ 0.5 A load; assembled-ESP32 variants add a USB-C 5 V → AP2112K LDO path |
| RS232 | SP3232E, 2 channels (radio port + J5 port 2) |
| ESP32 GPIOs | GPIO5 radio RX, GPIO4 GPS RX, GPIO3 NMEA to radio, GPIO10 GPS config TX, GPIO6/7 port 2, GPIO0/1 OLED I2C |
| Indicators | LEDs PWR, GPS (NMEA activity), RADIO (radio data activity) |
| PCB | 84.75 × 75.50 mm, 2 layers, 1.6 mm FR-4, 1 oz, HASL lead-free, all parts on top, CHASSIS_GND edge ring, M3 holes, JLCPCB assembly |

## Build notes

- In Full-module, the ESP32-C3 SuperMini, the GY-NEO6MV2 GPS module and the OLED display are **not** assembled by JLCPCB. Buy them separately and plug them in. Check that your SuperMini has the same pin order as the board silkscreen, and that the OLED pin order is VCC, GND, SCL, SDA (some vendors swap VCC/GND).
- JLC order: the PnP position of through-hole parts (J1–J5, J8, F1) is pin 1, not the body centre, so they look shifted in the JLC preview; correct them there. Check the rotation of C1, D1/D2, D4–D6, U1 and U2 against `ASELGATE_4021-R02_ASSY.pdf`.
- GPS data now goes through the ESP32 (firmware forwards NMEA to the radio). Without an ESP32 fitted, no GPS data reaches the radio unless R20 is fitted.
- **Do not plug in USB while the radio is powering the SuperMini** — the SuperMini would be fed from two sources. Program it with the radio off, or update over Wi-Fi. (The assembled ESP32 variants have a protected USB power path.)
- Assembled ESP32 variants use the ESP32-C3-MINI-1-H4X (chip revision v1.1): use an ESP-IDF / Arduino-ESP32 version that supports it.
- First power-up: check the 3.3 V rail with a multimeter (and the ripple with a scope if you have one) before plugging in the modules.
- Before ordering, confirm on the real DB15 connector that pins 1, 2, 7 and 15 match the board (continuity check).

## Repository layout

| Folder | Content |
| :--- | :--- |
| `Hardware/` | KiCad 10 project (`ASELGATE_4021.kicad_pro`, revision-neutral since R02), schematic sheets, PCB, project footprints and 3D models |
| `Hardware/tools/` | Python scripts that generate the schematic, footprints, PCB, BOM and exports |
| `Hardware-Library/` | Logos, sheet template, DRC rules, part catalog |
| `Manufacturing/` | Release outputs: `R01`, `R02` (Gerber, BOM, PnP, FAB, ASSY, SCH, STEP, manifest) |
| `Project-README.md` | Requirements, decisions, PCB notes and open items |
| `REVIEW_LOG.md` | Independent schematic and PCB review records |

## Design process

Designed with the [hardware-for-anything](https://github.com/d0ukan/hardware-for-anything) workflow: requirements and approval gates (G0, G0.5, G1), a Designer role, and two independent Reviewer roles for every schematic and PCB change.

## License

Copyright TA2DOU - Dogu 2026.

This hardware design is licensed under the **CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S v2)**, see [LICENSE](LICENSE).

You may use, study, modify, make and distribute this design and products based on it, provided you keep the copyright and licence notices and publish your modified design files under the same licence. A closed (proprietary) derivative is not allowed. The design is distributed without any warranty (see sections 6–7 of the licence).

SPDX-License-Identifier: CERN-OHL-S-2.0
