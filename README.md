<p align="center"><img src="Hardware-Library/logos/DOU-02-Logo.svg" alt="DOU" width="160"></p>

# GPS Modul · AselGate APRS iGate

**Code:** `ASELGATE_4021` · **Revision:** R03 · **Designer:** TA2DOU - Dogu

An add-on board for the **ASELSAN 4021** VHF mobile radio. It plugs into the radio's DB15 option port and does two jobs:

- **GPS → radio:** the GPS position (NMEA, 9600 baud) goes through the ESP32-C3 to the radio's RS232 data input.
- **Radio → internet (iGate):** the ESP32-C3 receives the radio's RS232 data output and forwards it over Wi-Fi to APRS-IS.

A second RS232 port (J5: TX, RX, GND) on the ESP32 is free for other uses. (The R02 OLED was removed in R03.)

> **Status: R03 released.** Schematic and PCB passed two independent reviews each, the manufacturing files passed two independent reviews, and the release is approved (G1). Manufacturing files for the Full-assembled variant are in [`Manufacturing/R03`](Manufacturing/R03). R01/R02 files remain in [`Manufacturing/R01`](Manufacturing/R01) and [`Manufacturing/R02`](Manufacturing/R02). The board has not been built and tested yet.

## Block diagram

```mermaid
flowchart LR
    J1["J1 DB15 male<br/>radio option port"] -->|"VIN 11–15 V"| PROT["F1 PTC fuse · D1 reverse diode · D2 TVS"] --> REG["U1 TI LMR51420 buck"] -->|"+3V3"| RAIL(("3V3"))
    J1 -->|"pin 7 radio TX (RS232)"| U2["U2 SP3232E<br/>RS232 transceiver"]
    U2 -->|"GPIO5 UART RX"| ESP["ESP32-C3<br/>SuperMini or MINI-1<br/>Wi-Fi → APRS-IS"]
    GPS["GPS<br/>GY-NEO6MV2 or ATGM336H"] -->|"NMEA → GPIO4"| ESP
    ESP -->|"GPIO3 NMEA"| U2
    U2 -->|"pin 15 radio RX (RS232)"| J1
    ESP <-->|"GPIO6 / GPIO7"| U2
    U2 <-->|"port 2 RS232"| J5["J5 1x3<br/>TX · RX · GND"]
```

## Variants

One PCB, built in several ways (KiCad design variants). In R03 the default variant **Full-assembled** has everything fitted by JLCPCB: the ESP32-C3-MINI-1 and the ATGM336H GPS are assembled, and the plug-in module sockets (J2/J3 SuperMini, J4 GY-NEO6MV2) are fitted as well. To use a plug-in module instead, remove the 0 Ω / ferrite isolation parts of that block by hand ("REMOVE FOR MODULE" on the silkscreen) and plug the module in.

| Variant | ESP32 | GPS | Outputs |
| :--- | :--- | :--- | :--- |
| **Full-assembled** (release) | ESP32-C3-MINI-1 assembled + SuperMini sockets fitted | ATGM336H assembled (u.FL active antenna) + GY-NEO6MV2 socket fitted | `Manufacturing/R03` |
| FULL_MOD / ESP_ASM / GPS_ASM / GPSONLY_* | Module or assembled options | Module or assembled options | On request |

Module swap: remove R25–R31 for a SuperMini, or FB1, R32, R33 for a GY-NEO6MV2. Never plug a module while its block's isolation parts are fitted. Details are in [`Project-README.md`](Project-README.md) ("R03 PCBA variants"). The GPS antenna (Taoglas AA.162.301111) and its u.FL pigtail (Taoglas CAB.011) are user-supplied BOM lines.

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
| Supply | 11–15 V from DB15 pin 2, 1206 resettable PTC (0.5 A hold / 1 A trip, 30 V), reverse-polarity diode, SMAJ18A TVS |
| 3.3 V rail | TI LMR51420 synchronous buck (1.1 MHz, 3.3 µH, ceramic caps), ≤ 0.5 A load; USB-C 5 V → AP2112K LDO path for the assembled ESP32 |
| RS232 | SP3232E, 2 channels (radio port + J5 port 2) |
| ESP32 GPIOs | GPIO5 radio RX, GPIO4 GPS RX, GPIO3 NMEA to radio, GPIO10 GPS config TX, GPIO6/7 port 2 (GPIO0/1 unused) |
| Indicators | LEDs PWR, GPS (NMEA activity), RADIO (radio data activity); test pads VIN, 3V3, GND, TX0, RX0 |
| PCB | 84.75 × 57.10 mm, 2 layers, 1.6 mm FR-4, 1 oz, HASL lead-free, all parts on top, CHASSIS_GND edge ring (USB-C shell on chassis, R6 single bond to GND), M3 holes, JLCPCB assembly |

## Build notes

- Full-assembled: JLCPCB fits everything except the plug-in modules (SuperMini, GY-NEO6MV2), the GPS antenna and the pigtail; buy those separately. Check that your SuperMini has the same pin order as the board silkscreen.
- JLC order: through-hole connectors J1–J5 are placed at the pad-pattern centre. Rotations are KiCad values: in the JLC preview check pin 1 / polarity of C1, D1/D2/D7, D4–D8, U1–U6, J6 and J7 against `ASELGATE_4021-R03_ASSY.pdf` before paying.
- The F1 PTC trips fast only on a real short; near 1 A it takes seconds to minutes. The radio's own 1 A limit protects its output.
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
| `Manufacturing/` | Release outputs: `R01`, `R02`, `R03` (Gerber, BOM, PnP, FAB, ASSY, SCH, STEP, manifest) |
| `Project-README.md` | Requirements, decisions, PCB notes and open items |
| `REVIEW_LOG.md` | Independent schematic and PCB review records |

## Design process

Designed with the [hardware-for-anything](https://github.com/d0ukan/hardware-for-anything) workflow: requirements and approval gates (G0, G0.5, G1), a Designer role, and two independent Reviewer roles for every schematic and PCB change.

## License

Copyright TA2DOU - Dogu 2026.

This hardware design is licensed under the **CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S v2)**, see [LICENSE](LICENSE).

You may use, study, modify, make and distribute this design and products based on it, provided you keep the copyright and licence notices and publish your modified design files under the same licence. A closed (proprietary) derivative is not allowed. The design is distributed without any warranty (see sections 6–7 of the licence).

SPDX-License-Identifier: CERN-OHL-S-2.0
