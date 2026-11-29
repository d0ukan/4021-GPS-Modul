# Project README — Project-specific information, requirements and rules

> In a new project this file is an empty starting template. Manager keeps the real user answers, project-specific requirements, extra rules, decisions made and the current state here. This file is the single source of truth for the project; do not copy the full chat or long technical documents, record the relevant file/page reference. The machine approval record is in `project/workflow-state.json`, the independent review evidence in `REVIEW_LOG.md`.

| Field | Project information |
| :--- | :--- |
| Project name / purpose | GPS Modül — AselGate APRS iGate board for ASELSAN 4021 radio (DB15 option port): 13.2 V → 3.3 V buck, RS232↔TTL, ESP32-C3 (Wi-Fi → APRS-IS), NEO-6M GPS. Source: `Proje Taslak-AselGate-v4.pdf` (Rev C, 20.11.2026) |
| Project code / revision / variants (INT-49) | `4021` / `R01` / full (no letter) + A (GPS only) + B (iGate only) |
| Output prefix (`projectctl.py name`) | `4021-R01` |
| Quality profile (Hobby / Industrial / Aerospace, INT-47) | Hobby |
| Design goal (Cost / Balanced / Performance, INT-48) | Cost first |
| Review depth (Light / Medium / High, INT-53) | High (2 independent Reviewers) |
| Human engineer sign-off (AI-09) | No — 11–15 V DC, SELV |
| RF present? / band / tier (RF-A, RF-B, RF-C) | Yes, module-only: GNSS L1 1575 MHz (NEO-6M ceramic patch) + 2.4 GHz Wi-Fi (ESP32-C3 SuperMini PCB antenna) / RF-B. No RF trace on this board; only antenna keep-out/placement rules |
| Battery / chemistry / cells (INT-52, section 10) | N/A |
| Board type / written requirements | Mixed: power + RS232 interface + MCU/GNSS module carrier / `Proje Taslak-AselGate-v4.pdf` |
| Single PCB / multi-PCB and board IDs | Single PCB |
| Board-to-board connection method | N/A |
| Ready-made module use / existing STEP-CAD | Mixed (INT-35): buck (LM2596 IC) + RS232 (MAX3232 IC) on board; ESP32-C3 SuperMini and NEO-6M (GY-NEO6MV2) as ready modules on headers / STEP TBD |
| External physical connectors / mating parts | DB15 (DA-15, 2-row) **male** D-Sub on board; connected to radio option port (female) with a 1:1 straight-through DA-15 M/F extension cable (not VGA HD15). Radio pinout verified: maintenance manual `4021-4025-Depo-Bakım-onarım-pinout.pdf` p.1-6 (PDF p.30): 1 GND, 2 SW 13.2 V (1 A max), 7 RS232 TX out, 15 RS232 RX in |
| Diagnostic / status / communication LEDs | Power LED (3V3), GPS data LED (NMEA TX), radio data LED (radio TX → ESP32) |
| Programming/flash/debug (on-board / off-board / N/A) | Via ESP32-C3 SuperMini's own USB-C; no extra header |
| Full STEP/CAD assembly delivery | TBD (default: board STEP only) |
| Supply type / min–nom–max | DC from radio DB15-2 (switched): 11 / 13.2 / 15 V, ≤ 1 A available; glass fuse in holder on board |
| Size limit L × W × H mm (INT-19) / layer count (INT-20) | As small as possible (draft enclosure ≈ 100 × 60 × 30 mm) / 2 layers (user) / parts on one side (top) |
| EDA software | KiCad |
| EDA version / connection method | KiCad 10.0.8 / KiCAD-MCP-Server v2.9.0 + kicad-cli |
| Requirements revision | TBD |
| PCB input revision | TBD |
| Manufacturer / assembly method (INT-17, INT-18) | JLCPCB / PCBA (modules not stocked → USER-SUPPLIED, INT-57) |
| Country / region (INT-56) | Türkiye (modules may come from China) |
| Target quantity / cost | 5 pcs prototype (JLC minimum) / cost first, no fixed target |
| Sourcing strategy | Asia / PCBA ecosystem (LCSC, JLCPCB Parts); modules from anywhere incl. China/AliExpress |
| User-supplied parts: exact product, local source, mounting (DFM-16, INT-57) | TBD / N/A |
| Diff pairs: pair table in the review evidence (DIF-11) | TBD / N/A |
| Reference layout source (LAY-08) | TBD / N/A |
| Operating environment | Indoor home/station, 0…+70 °C commercial parts OK |
| AI budget / model preferences | Record if the user defines them |
| User communication preference | Caveman (Turkish) |
| Active role / execution environment | Manager / TBD |

## Approved requirements

Summarize the project-relevant answers from `Hardware-Rules.md` section 00 here. Cover supply, I/O, mechanical, chassis/isolation, standards, test and delivery requirements.

Classify requirements as Mandatory / Preferred / Flexible / Unclear / N/A. Record the electrical values and written sources needed for the board type; do not ask the same questions again.

| Requirement ID | Requirement / target | Priority | Source / approval | Verification / acceptance criterion |
| :--- | :--- | :--- | :--- | :--- |
| REQ-01 | Power from DB15-2 (11–15 V), GND DB15-1; glass fuse in series; reverse-polarity protection | Mandatory | PDF p.1/3, user 2026-11-30 | Bring-up: 3.3 V at 11 V and 15 V input |
| REQ-02 | 3.3 V rail from LM2596-3.3 (fixed) buck on board; feeds ESP32-C3, NEO-6M, MAX3232 | Mandatory | PDF p.1 | 3.3 V ±5 %, load ≤ 500 mA |
| REQ-03 | Radio RS232 TX (DB15-7) → MAX3232 R1IN → R1OUT → ESP32-C3 GPIO5 (UART RX) | Mandatory | PDF p.3 | ESP32 receives radio data |
| REQ-04 | NEO-6M TX (NMEA, 9600) → MAX3232 T1IN → T1OUT → DB15-15 (radio RX); NEO-6M RX unused | Mandatory | PDF p.3 | Radio receives NMEA |
| REQ-05 | DB15 male D-Sub on board; radio via 1:1 DA-15 M/F extension cable | Mandatory | User 2026-11-30; manual p.1-6 | Continuity check of cable pins 1, 2, 7, 15 |
| REQ-06 | ESP32-C3 SuperMini and GY-NEO6MV2 as header-mounted user-supplied modules (DNP in PCBA BOM) | Mandatory | User 2026-11-30 | Footprint matches the bought product |
| REQ-07 | LEDs: power, GPS data, radio data | Preferred | User 2026-11-30 | Visual check |
| REQ-08 | Probe pads: VIN, 3V3, GND, radio TX/RX, GPS TX, ESP RX | Preferred | User 2026-11-30 | Pads present |
| REQ-09 | 2 layers, parts top side only, as small as possible, JLCPCB PCBA | Mandatory | User 2026-11-30 | DRC + JLC rules |
| REQ-10 | Antenna keep-out: no copper under/near ESP32 PCB antenna and NEO-6M patch; antennas at board edge | Mandatory | RF-B module rule | Layout review |

## Project-specific extra rules

| Rule ID | Applies to board / area | User rule or approved exception | Source / approval |
| :--- | :--- | :--- | :--- |

Do not copy the general `Hardware-Rules.md` and `Hardware-Roles.md` files. Record project-specific extra rules here. If a preference conflicts with a general rule, record the reason and the user decision; never treat an exception that violates mandatory standards or safety requirements as accepted.

## EDA & Tool Integration

| Information | Verified value |
| :--- | :--- |
| EDA / version | KiCad 10.0 — `C:\Program Files\KiCad.0` |
| Connection | MCP (KiCAD-MCP-Server) + native CLI (kicad-cli 10.0.8) |
| Adapter name, version and trusted source | KiCAD-MCP-Server v2.9.0, `stable` branch, github.com/mixelpixx/KiCAD-MCP-Server, local build `C:\Users\DOU\MCP\KiCAD-MCP-Server` |
| MCP scope (this project / all projects) and Reviewer read-only entry | This project only (Claude Code local scope): `kicad` (write, Designer), `kicad-readonly` (Reviewer), toolbox `core` |
| File access and read/write permission | TBD |
| Schematic, PCB, library editing capabilities | TBD |
| ERC/DRC, export, STEP/CAD capabilities | TBD |
| Connection test and known limits | 2026-11-30: `get_backend_state` read call OK on `kicad` and `kicad-readonly` (backend swig, no IPC/realtime; KiCad UI not connected) |

Record only capabilities that were actually tested as usable. Do not write API keys or secrets to this file.

## Boards and physical interfaces

Fill in only if applicable. For a single PCB and simple interfaces a short summary is enough.

| Board ID | Function | Native EDA path / mechanical reference |
| :--- | :--- | :--- |

| Interface ID | Source → target | Connection type / pinout reference | Connector / mating connector / STEP reference |
| :--- | :--- | :--- | :--- |

Reference `Hardware-Library/catalog/components.csv` records for approved ready-made modules and required 3D models. Record diagnostic indicators and their meanings as a short requirement note.

## Programming and Debug — only if a programmable component exists

| Target component / board ID | On-board / off-board / factory programmed | Interface / programmer-debugger | Connector / pinout / supply / test reference |
| :--- | :--- | :--- | :--- |

Evaluate flash, debug and field update requirements separately. Record standard or custom connector, pads/fixture, Pin 1, supply method and mechanical access preferences with an approval reference. N/A for projects that need no programming.

## Approved PCB inputs — G0.5

| Field | Decision / approval reference |
| :--- | :--- |
| Physical PCB structure / laminate / technology | TBD |
| Quality class / special standards | TBD |
| Board outline / dimensions / radius / chamfer | TBD |
| Mounting holes / slots / keepout / height | TBD |
| Manufacturer / stack-up / copper weight / finish | TBD |
| CHASSIS_GND perimeter ring (Yes / No) | TBD — not created without explicit approval |
| GND connection / isolation | Reference the approved decision in section 00 |
| Logo / icon (side) — PCB-17 | TBD / Decide later / None |
| Board code text: silk/copper, side, date — PCB-18 | TBD / Decide later |
| Connector label: pin no / net name / both, side — PCB-19 | TBD / Decide later |
| Designator: visible/hidden, size, inside/edge — PCB-20 | TBD / Decide later |
| Signature / easter egg — PCB-21 | TBD / Decide later / None |

If available, add references to the relevant mechanical files and verified manufacturer parameters. Do not rewrite unchanged inputs.

In a multi-PCB project, record each board's properties by board ID. For full assembly scope and matching connector/mechanical references, reference the `Mechanical/` sources.

## PCB notes (SCH-16)

R01 schematic (HW-001, `Hardware/4021-R01.kicad_sch`):

- **Buck hot loop (critical):** U1 VIN pin – C2 100 nF – C1 100 µF – GND – D3 anode, and U1 OUT (SW) – D3 cathode – L1. Keep C2/C1, D3 and U1 GND within a few mm on top copper; short wide SW node (U1.2–D3.K–L1.1), small area; no signal traces under L1/SW. Solid GND pour on bottom under the buck, stitched vias around U1 tab.
- **FB sense:** U1.4 FB is the 3V3 sense line; take it from the C3/C4 output node (Kelvin), route away from SW/L1.
- **Thermal:** U1 TO-263 tab = GND, give ≥ 2 cm² copper on top + vias to bottom (load ≤ 0.5 A, dissipation < 0.5 W). D1 SS34 small pad copper is enough.
- **Input:** J1 → F1 → D1 → C1 at board edge near J1; VIN 0.5 mm+ trace, 3V3 0.5 mm+ trace. F1 holder BLX-A footprint (P = 22.3 mm) must be redrawn from the XFCN drawing before layout (KiCad PTF78 P22.6 is only a placeholder).
- **J1 DA-15 right-angle male** at a board edge, shell/mount pins to GND. Verify XUNPU D-SUB-DR-15PCG-AB footprint (edge offset, mounting holes) against its drawing; alternate Amphenol D15P33E4GV00LF may differ.
- **U2 SP3232E:** C6–C10 within 3 mm of their pins (C10 at VCC pin 16). RS232 nets RADIO_TX_232/RADIO_RX_232 short to J1 pins 7/15; keep RS232 (±5.5 V) away from the ESP32 antenna.
- **ESP32-C3 SuperMini (J2+J3):** module overhangs or sits so its **antenna end is at the board edge**, no copper (both layers) under/around the antenna area (≥ 5 mm keep-out), USB-C end accessible. C11/C12 next to J2 3V3/GND. Row spacing and pin order UNVERIFIED (OPEN-02) – fix footprint placement only after the bought module is measured.
- **GY-NEO6MV2 (J4):** patch antenna must face the sky (top), away from the buck/L1 and the ESP32 antenna; no ground pour of this board under the patch; plan mechanical support (module holes Ø3 mm) – dimensions UNVERIFIED.
- **LEDs D4–D6** and **TP1–TP7** (1.5×1.5 mm SMD, top) reachable with a probe; label TPs on silkscreen.
- **No diff pairs, no controlled-impedance nets.** RF = module antennas only (RF-B keep-out).

## Architecture and design decisions

| ID | Decision / requirement | Source or user approval |
| :--- | :--- | :--- |

## RF / High-Speed / SI-PI — only if applicable

| Line / interface ID | Source requirement / standard | Approved impedance, timing and other limits | Stack-up / analysis / acceptance criterion reference |
| :--- | :--- | :--- | :--- |

State the source of the relevant manufacturer stack-up, material, line classes, models and measurement requirements. Leave this section N/A in unrelated projects.

## Aviation / Avionics — only in the Aerospace profile

| Field | Decision / source |
| :--- | :--- |
| Applicable standards and levels (DO-254 DAL, DO-160 categories, MIL-STD etc.) | TBD |
| PCB / assembly quality class (IPC-6012, IPC-A-610) and manufacturer certification | TBD |
| Derating policy | TBD |
| Temperature range / environmental conditions | TBD |
| Power input standard / transients | TBD / N/A |
| Coating / staking / solder and finish policy | TBD |
| Required analyses (FMEA, reliability, worst-case, thermal) | TBD |

Leave this section N/A in Hobby and Industrial projects.

## Current state and checkpoint

| Revision | Change / check | Short evidence or commit |
| :--- | :--- | :--- |

**Last completed stage:** TBD · **Next task / pending approval:** TBD.

When switching to another AI or client, continue from the current revision, only the relevant files, open findings and the next task. Do not re-analyze the old chat.

## Verified technical sources

Reference shared component/library records. Summarize new sources with MPN, revision, relevant page and validity condition.

## Open decisions ("Decide later", INT-51)

| ID | Deferred decision | Latest gate to ask | Safe default if no answer |
| :--- | :--- | :--- | :--- |
| ~~OPEN-01~~ | CLOSED 2026-11-30: radio side female → board DB15 male | — | — |
| OPEN-02 | Source answered (anywhere, China OK). Still open: exact module product (link/photo) for footprint (INT-57, DFM-16) | G0 | AI proposes a common AliExpress listing for approval |

## Variants — only if any

| Variant | Prefix | Difference (fitted/unfitted parts, values) | BOM / PnP |
| :--- | :--- | :--- | :--- |
| Full | `4021-R01` | ESP32-C3 SuperMini + NEO-6M fitted: GPS → radio and radio → iGate | Same PCBA BOM; modules user-supplied |
| A | `4021-AV-R01` | Only NEO-6M fitted (GPS → radio); ESP32 header empty | Same PCBA BOM (headers fitted) |
| B | `4021-BV-R01` | Only ESP32-C3 fitted (radio → iGate); NEO-6M header empty | Same PCBA BOM (headers fitted) |

Decision 2026-11-30 (user + friend): single PCB with variants instead of two boards, because the radio has one DB15 option port and one MAX3232 has two channels. Each circuit path must work with the other module absent (no floating inputs: MAX3232 T1IN needs a pull-up when NEO-6M is not fitted).

## Open issues

| ID | Open issue | Next step |
| :--- | :--- | :--- |
