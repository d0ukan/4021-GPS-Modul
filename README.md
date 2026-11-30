<p align="center"><img src="Hardware-Library/logos/DOU-02-Logo.svg" alt="DOU" width="160"></p>

# GPS Modul · AselGate APRS iGate

**Code:** `ASELGATE_4021` · **Revision:** R01 · **Designer:** TA2DOU - Dogu

An add-on board for the **ASELSAN 4021** VHF mobile radio. It plugs into the radio's DB15 option port and does two jobs:

- **GPS → radio:** a u-blox NEO-6M GPS module sends its position (NMEA, 9600 baud) to the radio's RS232 data input.
- **Radio → internet (iGate):** an ESP32-C3 receives the radio's RS232 data output and forwards it over Wi-Fi to APRS-IS.

A second RS232 port (J5: TX, RX, GND) on the ESP32 is free for other uses.

> **Status: work in progress — not ready for manufacturing.** The schematic is reviewed (two independent reviews, PASS). The PCB layout is being re-done to make the board smaller and to route the new buck regulator. Manufacturing files (Gerber, BOM, pick-and-place) will be added after the final PCB review and release approval.

## Block diagram

```mermaid
flowchart LR
    J1["J1 DB15 male<br/>radio option port"] -->|"VIN 11–15 V"| PROT["F1 fuse · D1 reverse diode · D2 TVS"] --> REG["U1 TI LMR51420 buck"] -->|"+3V3"| RAIL(("3V3"))
    J1 -->|"pin 7 radio TX (RS232)"| U2["U2 SP3232E<br/>RS232 transceiver"]
    U2 -->|"pin 15 radio RX (RS232)"| J1
    U2 -->|"GPIO5 UART RX"| ESP["ESP32-C3 SuperMini<br/>Wi-Fi → APRS-IS"]
    GPS["GY-NEO6MV2<br/>NEO-6M GPS"] -->|"NMEA TX"| U2
    ESP <-->|"GPIO6 / GPIO7"| U2
    U2 <-->|"port 2 RS232"| J5["J5 1x3<br/>TX · RX · GND"]
```

## Variants

The same PCB is built in three ways; only the plugged-in modules differ.

| Variant | Files | Fitted modules | Function |
| :--- | :--- | :--- | :--- |
| Full | `ASELGATE_4021-R01` | ESP32-C3 SuperMini + GY-NEO6MV2 | GPS → radio and radio → iGate |
| A | `ASELGATE_4021-AV-R01` | GY-NEO6MV2 only | GPS → radio |
| B | `ASELGATE_4021-BV-R01` | ESP32-C3 SuperMini only | radio → iGate |

## Radio connection (DB15 option port)

From the ASELSAN 4021/4025 maintenance manual (option connector table). The board has a **male** DA-15 (2-row) connector; the radio socket is female. Use a straight-through (1:1) DA-15 M/F extension cable — not a 3-row VGA (HD15) cable.

| DB15 pin | Radio signal | Used for |
| :---: | :--- | :--- |
| 1 | Ground | GND |
| 2 | Switched 13.2 V DC (1 A max) | Board supply |
| 7 | RS232 TX data out | Radio → ESP32 (GPIO5) |
| 15 | RS232 RX data in | GPS → radio |

All other pins are not connected.

## Board summary

| Item | Value |
| :--- | :--- |
| Supply | 11–15 V from DB15 pin 2, 500 mA glass fuse, reverse-polarity diode, SMAJ18A TVS |
| 3.3 V rail | TI LMR51420 synchronous buck (1.1 MHz, 3.3 µH, ceramic caps), ≤ 0.5 A load |
| RS232 | SP3232E, 2 channels (radio port + J5 port 2) |
| Modules | ESP32-C3 SuperMini on 2×8 sockets, GY-NEO6MV2 on a 1×4 socket (bought separately) |
| Indicators | LEDs PWR, GPS (NMEA activity), RADIO (radio data activity) |
| Test points | Grouped: power (VIN, 3V3, GND), radio RS232 (RTX, RRX, GND), UART (GTX, ERX, GND) |
| PCB | 2 layers, 1.6 mm FR-4, 1 oz, all parts on top, CHASSIS_GND edge ring, 4× M3 holes, JLCPCB assembly |
| Size | Being reduced in the current layout pass (first layout was 88 × 62.5 mm) |

## Build notes

- The ESP32-C3 SuperMini and the GY-NEO6MV2 GPS module are **not** assembled by JLCPCB. Buy them separately and plug them into the sockets. Check that your SuperMini has the same pin order as the board silkscreen (5V row on the right with USB-C up).
- The GPS patch antenna is on a cable; place it where it can see the sky (for example on top of the enclosure).
- **Do not plug in USB while the radio is powering the board** — the ESP32 would be fed from two sources. Program the ESP32 with the radio off, or update over Wi-Fi.
- First power-up: check the 3.3 V rail with a multimeter (and the ripple with a scope if you have one) before plugging in the modules.
- Before ordering, confirm on the real DB15 connector that pins 1, 2, 7 and 15 match the board (continuity check).

## Repository layout

| Folder | Content |
| :--- | :--- |
| `Hardware/` | KiCad 10 project (`ASELGATE_4021.kicad_pro`, revision-neutral since R02; R01 release outputs in `Manufacturing/R01`), schematic sheets, PCB, project footprints and 3D models |
| `Hardware/tools/` | Python scripts that generate the schematic, footprints, PCB, BOM and exports |
| `Hardware-Library/` | Logos, sheet template, DRC rules, part catalog |
| `Manufacturing/` | Release outputs (added after release approval) |
| `Project-README.md` | Requirements, decisions, PCB notes and open items |
| `REVIEW_LOG.md` | Independent schematic and PCB review records |

## Design process

Designed with the [hardware-for-anything](https://github.com/d0ukan/hardware-for-anything) workflow: requirements and approval gates (G0, G0.5, G1), a Designer role, and two independent Reviewer roles for every schematic and PCB change.

## License

Copyright TA2DOU - Dogu 2026.

This hardware design is licensed under the **CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S v2)**, see [LICENSE](LICENSE).

You may use, study, modify, make and distribute this design and products based on it, provided you keep the copyright and licence notices and publish your modified design files under the same licence. A closed (proprietary) derivative is not allowed. The design is distributed without any warranty (see sections 6–7 of the licence).

SPDX-License-Identifier: CERN-OHL-S-2.0
