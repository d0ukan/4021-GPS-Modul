# Project README — Project-specific information, requirements and rules

> In a new project this file is an empty starting template. Manager keeps the real user answers, project-specific requirements, extra rules, decisions made and the current state here. This file is the single source of truth for the project; do not copy the full chat or long technical documents, record the relevant file/page reference. The machine approval record is in `project/workflow-state.json`, the independent review evidence in `REVIEW_LOG.md`.

| Field | Project information |
| :--- | :--- |
| Project name / purpose | GPS Modül — AselGate APRS iGate board for ASELSAN 4021 radio (DB15 option port): 13.2 V → 3.3 V buck, RS232↔TTL, ESP32-C3 (Wi-Fi → APRS-IS), NEO-6M GPS. Source: `Proje Taslak-AselGate-v4.pdf` (Rev C, 20.11.2026) |
| Project code / revision / variants (INT-49) | `ASELGATE_4021` (changed from `4021`, user 2026-11-30; silkscreen shows `ASELGATE-4021-R01`) / `R01` / full (no letter) + A (GPS only) + B (iGate only) |
| Output prefix (`projectctl.py name`) | `ASELGATE_4021-R01`, variants `ASELGATE_4021-AV-R01`, `ASELGATE_4021-BV-R01` |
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
| REQ-10 | Antenna keep-out: no copper under/near the ESP32-C3 SuperMini chip antenna, antenna end at board edge. GPS: the Robotistan GY-NEO6MV2 (12028) has its 25×25 mm patch antenna on a cable, so the patch sits off-board (enclosure top, sky view); keep the module's u.FL/cable path clear (updated 2026-11-30 after module choice, HW011-F02) | Mandatory | RF-B module rule; Robotistan listing | Layout review |
| REQ-11 | Second RS232 port from MAX3232 channel 2, bidirectional: ESP32 GPIO6 (TX) → T2IN → T2OUT → J5; J5 → R2IN → R2OUT → ESP32 GPIO7 (RX). J5 = 1x3 2.54 mm header (TX, RX, GND). T2IN pull-up for variant A | Mandatory | User 2026-11-30 (added after G0, REQ-2) | Loopback test on J5 |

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
| Physical PCB structure / laminate / technology | Rigid, standard FR-4, standard through vias, 2 layers (PCB-01..03, user 2026-11-30) |
| Quality class / special standards | Hobby, standard commercial, IPC Class 2 (JLC standard) |
| Board outline / dimensions / radius / chamfer | Rectangle, as small as possible within **Low** component density (≥ 1.0 mm courtyard gaps, PCB-23 user choice; density wins over size); 4 corners R2 mm |
| Mounting holes / slots / keepout / height | 4× M3 (Ø3.2 mm PTH) at corners, tied to CHASSIS_GND ring; parts ≥ 3 mm from edge except J1 DB15, J5 and module antenna ends (PCB-24); antenna keep-outs per REQ-10; no enclosure yet (box designed later around the board) |
| Manufacturer / stack-up / copper weight / finish | JLCPCB standard: 1.6 mm FR-4, 1 oz outer copper, green mask, white silk, HASL lead-free; parts top side only (PCB-22); all vias tented (PCB-25) |
| CHASSIS_GND perimeter ring (Yes / No) | **Yes** (user 2026-11-30): 1.50 mm ring, stitching vias 3.00 mm pitch, 0.80 mm drill, open mask (PCB-12 defaults); separate net CHASSIS_GND joined to GND at **one point next to J1 DB15** through a 0 Ω 0603 resistor (removable, user 2026-11-30); J1 shell and M3 holes on CHASSIS_GND |
| GND connection / isolation | Reference the approved decision in section 00 |
| Logo / icon (side) — PCB-17 | DOU stamp logo `Hardware-Library/logos/DOU-02-PCB.svg` (6.00 × 2.20 mm, letters cut out of a filled plate; min stroke ≈ 0.33 mm) on top silkscreen, away from antennas |
| Board code text: silk/copper, side, date — PCB-18 | Top silkscreen `ASELGATE-4021-R01` + date; plus `TA2DOU - by Dogu` |
| Connector label: pin no / net name / both, side — PCB-19 | Top silk net names: J5 TX/RX/GND, J1 "DB15 RADIO", test pad names; warning text "USB takiliyken telsizi kapat" (dual supply) |
| Designator: visible/hidden, size, inside/edge — PCB-20 | Visible, JLC min (~1.0 mm, 0.15 mm stroke), next to part |
| Signature / easter egg — PCB-21 | "DOU" (user name/handle, 2026-11-30) = the DOU-02 logo above on the board; designer field "TA2DOU - Dogu" in title blocks (amateur radio callsign + name, user 2026-11-30); document logo `Hardware-Library/logos/DOU-02-Logo.svg` (REL-05) |

If available, add references to the relevant mechanical files and verified manufacturer parameters. Do not rewrite unchanged inputs.

In a multi-PCB project, record each board's properties by board ID. For full assembly scope and matching connector/mechanical references, reference the `Mechanical/` sources.

## PCB notes (SCH-16)

R01 schematic (HW-001, rework HW-004 for REQ-2, HW-007 pre-layout, `Hardware/ASELGATE_4021-R01.kicad_sch`):

- **Buck hot loop (critical):** U1 VIN pin – C2 100 nF – C15 10 µF/50 V – C1 100 µF – GND – D3 anode, and U1 OUT (SW) – D3 cathode – L1. C2 and C15 closest to U1 pin 1/tab; D3 and U1 GND within a few mm on top copper; short wide SW node (U1.2–D3.K–L1.1), small area; no signal traces under L1/SW. Solid GND pour on bottom under the buck, stitched vias around U1 tab.
- **Output caps / FB:** C3, C4 (2×220 µF/10 V, 0.18 Ω combined) and C5 at L1 output; U1.4 FB taken from the C3/C4 node (Kelvin), routed away from SW/L1. Ripple target 34 mVpp calculated – check with scope at bring-up (REQ-02 ±5 %).
- **Thermal:** U1 TO-263 tab = GND, give ≥ 2 cm² copper on top + vias to bottom (load ≤ 0.5 A, dissipation < 0.5 W). L1 100 µH DCR 0.43 Ω ≈ 70 mW. D1 SS34 small pad copper is enough.
- **Input:** J1 → F1 (+FC1 cartridge, hand-inserted, keep finger access to the cover) → D1 → D2/C1 at board edge near J1; VIN_RAW/VIN 0.5 mm+ traces, 3V3 0.5 mm+. F1 = EATS 5X20 BLX-A (C55232906), footprint `ASELGATE_4021-R01:Fuseholder_5x20mm_EATS_BLX-A_P22.30mm` per EATS drawing (pitch 22.30, body 28.14 × 9.80, height 13.30; drill 1.5 mm because the pin section is not dimensioned).
- **J1 DA-15 right-angle male** (XUNPU D-SUB-DR-15PCG-AB), footprint `ASELGATE_4021-R01:DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB` per XUNPU drawing: the **board edge must sit on the Dwgs.User flange line** (8.08 mm from the 7-pin row 9–15), board-locks 2 × Ø3.20 at 33.32 mm = SH on CHASSIS_GND, pin holes 1.1 mm (drawing Ø1.09). D-shell overhangs the edge by 6.0 mm.
- **J5 RS232 port 2 (1×3 male, TX/RX/GND):** at a board edge, near U2 pins 7/8; label pins on silkscreen (1 TX, 2 RX, 3 GND). RS232 nets RADIO_TX_232/RADIO_RX_232 and RS232_TX2/RS232_RX2 short; keep RS232 (±5.5 V) away from the ESP32 antenna.
- **U2 SP3232E:** C6–C10 within 3 mm of their pins (C10 at VCC pin 16). R2/R5 pull-ups near U2 T1IN/T2IN.
- **ESP32-C3 SuperMini (J2+J3):** J2 footprint `ESP32-C3_SuperMini_Socket_5V-Row_Outline` carries the module outline (22.52 × 18.00), courtyard and an all-copper antenna keep-out; **place J3 (`ESP32-C3_SuperMini_Socket_IO-Row`) exactly 15.24 mm to the LEFT of J2 pin 1, same Y** (USB-C up, component side up: 5V row right, IO5 row left). Antenna end (opposite USB-C) at the board edge, USB-C end accessible. C11/C12 next to J2 3V3/GND. Silkscreen warning near USB end "USB takiliyken telsizi kapat" (F-205). Row spacing and lengthwise pin position per sources — confirm on the received part (OPEN-02).
- **GY-NEO6MV2 (J4):** Robotistan 12028; footprint `GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED` with a 25 × 35 mm fab/courtyard placeholder (measure received part). C13/C14 next to J4 VCC/GND. The 25 × 25 patch antenna is off-board on its cable (enclosure top, sky view), away from the buck/L1 and the ESP32 antenna.
- **LEDs D4–D6** and **TP1–TP7** (1.5×1.5 mm SMD, top) reachable with a probe; label TPs on silkscreen. No TPs on J5 lines (J5 pins are probe points).
- **No diff pairs, no controlled-impedance nets.** RF = module antennas only (RF-B keep-out).
- **CHASSIS_GND (G0.5 PCB-1):** perimeter ring 1.50 mm, stitching vias 3.00 mm pitch / 0.80 mm drill, open mask; J1 shell/mount pins and H1–H4 (`MountingHole_3.2mm_M3_Pad_Via`, corners) on CHASSIS_GND. **R6 0 Ω 0603** next to J1 is the only GND–CHASSIS_GND bond (removable); no other GND copper may touch the ring.
- **Logo:** footprint `ASELGATE_4021-R01:DOU-02_Logo_6.0x2.2mm` (F.SilkS fp_poly, min web 0.20 mm, board-only, not in BOM/PnP) on top silk away from antennas; board text `ASELGATE-4021-R01` + date and `TA2DOU - by Dogu` per PCB-18/21.

## Architecture and design decisions

Block diagram (MGR-18):

```mermaid
flowchart LR
    J1["J1 DB15 male<br/>radio option port"] -->|"VIN 11–15 V"| PROT["F1 fuse · D1 SS34 · D2 TVS"] --> REG["U1 LM2596S-3.3"] -->|"+3V3"| RAIL(("3V3"))
    J1 -->|"pin 7 radio TX (RS232)"| U2["U2 SP3232E"]
    U2 -->|"pin 15 radio RX (RS232)"| J1
    U2 -->|"R1OUT → GPIO5"| ESP["ESP32-C3 SuperMini<br/>Wi-Fi → APRS-IS"]
    GPS["GY-NEO6MV2<br/>NMEA 9600"] -->|"TX → T1IN"| U2
    ESP <-->|"GPIO6/7 ↔ ch2"| U2
    U2 <-->|"port 2 RS232"| J5["J5 1x3 TX/RX/GND"]
    J1 -.->|"shell"| CH["CHASSIS_GND ring · M3 holes"] -.->|"R6 0 Ω"| GND(("GND"))
```

Key parts: U1 LM2596S-3.3 (GR, C19631822; alt TI C7929) · U2 SP3232EEY-L (C13482, Basic; alt MAX3232ECPWR C11317) · J1 DA-15 male R/A (C19077347) · modules user-supplied. Full list: `Review/R01/ASELGATE_4021-R01_BOM-draft.csv`.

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
| Full | `ASELGATE_4021-R01` | ESP32-C3 SuperMini + NEO-6M fitted: GPS → radio and radio → iGate | Same PCBA BOM; modules user-supplied |
| A | `ASELGATE_4021-AV-R01` | Only NEO-6M fitted (GPS → radio); ESP32 header empty | Same PCBA BOM (headers fitted) |
| B | `ASELGATE_4021-BV-R01` | Only ESP32-C3 fitted (radio → iGate); NEO-6M header empty | Same PCBA BOM (headers fitted) |

Decision 2026-11-30 (user + friend): single PCB with variants instead of two boards, because the radio has one DB15 option port and one MAX3232 has two channels. Each circuit path must work with the other module absent (no floating inputs: MAX3232 T1IN needs a pull-up when NEO-6M is not fitted).

## Open issues

| ID | Open issue | Next step |
| :--- | :--- | :--- |
| OPEN-02 / F-206 / HW002-F06 | Modules stay header-mounted, bought in Türkiye (no AliExpress, user 2026-11-30). ESP32-C3 SuperMini: local shop product code A0755, 202.28 TL, stock 179 (shop/link TBD). From the listing photo (top view, USB-C up): right row 5V, G, 3.3, 4, 3, 2, 1, 0 top→bottom; left row 5…21 (5,6,7,8,9,10,20,21); BOOT/RST buttons and chip antenna at the end opposite USB-C. NOTE for layout: schematic labels J2 (5V…IO0) "left row" and J3 (IO5…IO21) "right row"; on the real module seen from the component side with USB-C up, the 5V…0 row is on the RIGHT. Pin order inside each row matches; the footprint must place the rows per the photo (module mounted component side up), and the J2/J3 "left/right" text must be corrected. Still needed: row spacing (measure), board outline. GY-NEO6MV2: Robotistan or Motorobit, choice + measurement TBD | User measures bought modules or gives product link — **blocks layout** (G0.5 approved 2026-11-30 with this open; J2/J3/J4 footprints final only after it closes) |
| F-303 / HW002-F05 | F1 (XFCN BLX-A) and J1 (XUNPU DA-15) footprints not checked against manufacturer drawings (drawings unreadable) | User shares LCSC datasheets (C41371862, C19077347) or measures parts — **blocks layout** (G0.5 approved with this open) |
| F-502 | J1 pin-1 orientation: XUNPU drawing has no pin numbers; footprint follows KiCad stock male DA-15 numbering (Manager check: male face view pin 1 is left on the wide row, consistent) | Before PCB order: on the bought connector check pin-1 mark and continuity of pins 1, 2, 7, 15 to pads; PCB review compares with KiCad stock |
| F-503 / HW011-F03 | F1 EATS holder pin section not dimensioned (drill 1.5 mm assumed); catalog status to "pitch/body verified, pin section pending" | Check on received holder before G1 |
| F-501 / HW011-F01 / F-504 | SuperMini outline 22.52 mm unverified; J2/J3 are two footprints — J3 must be exactly 15.24 mm left of J2 pin 1, same Y, locked | Layout: place/lock pair; PCB review checks; measure modules (OPEN-02) |
| HW005-F02 | L1 and F1 alternates not verified drop-in (DFM-14) | Verify or mark "no alternate" — before G1 |
| SCH-14 (v1.57) | Title block "Checked by" = "TA2DOU - Dogu" (never "AI", user 2026-11-30); adopt compact v1.57 title block (100 × 25 mm) keeping the DOU logo | Next schematic touch (with layout prep), then delta re-review |

Accepted review findings (Manager, 2026-11-30, Hobby profile): F-202/HW002-F09 L1 may saturate only during start-up/short-circuit current limit; F-203 U1 GR LM2596S-3.3 rated −20…+70 °C accepted (user chose GR, indoor use); F-205/HW002-F08 USB + DB15 dual supply handled by note and silkscreen warning; F-209 NEO-6M RX left open. Bring-up checks: 3V3 ripple (scope), start-up waveform.
