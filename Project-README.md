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
| Ready-made module use / existing STEP-CAD | Mixed (INT-35): buck (TI LMR51420 IC, REQ-3) + RS232 (SP3232E IC) on board; ESP32-C3 SuperMini and NEO-6M (GY-NEO6MV2) as ready modules on headers / STEP TBD |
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
| User-supplied parts: exact product, local source, mounting (DFM-16, INT-57) | M1 ESP32-C3 SuperMini: local shop in Türkiye (shop name not recorded), product code A0755, 202.28 TL incl. VAT (2026-11-30), plugged into J2/J3 sockets. M2 GY-NEO6MV2: Robotistan (Türkiye) product 12028, 249.46 TL incl. VAT, plugged into J4. FC1 fuse cartridge: LCSC C3123, hand-inserted into F1 |
| Diff pairs: pair table in the review evidence (DIF-11) | R02 USB 2.0 FS pair (**HW-061, measured**): D+ = USB_D+ 10.38 + USB_ESD_D+ 5.32 + ESP_D+ 1.82 = **17.5 mm, 4 vias** (2 + 2); D- = USB_D- 9.12 + USB_ESD_D- 10.86 + ESP_D- 2.08 = **22.1 mm, 4 vias** (2 + 2; equal via count); skew J6-U4 1.26 mm, U4-R15/R16 5.54 mm, R-U3 0.26 mm, total 4.5 mm (~30 ps; HW-064 values after the J6 overshoot trim); J6 dual-row loops (D+ right loop, D- left loop) and one inherent USBLC6 flow-through crossing (U4 pin order vs R15/R16 order) per segment, so the pair is only partly coupled. Accepted for 12 Mbit/s FS (DIF-08: < 50 mm, no impedance control; FS edge 4-20 ns). |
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
| REQ-02 | 3.3 V rail from a synchronous buck **TI LMR51420YDDCR** (36 V in, 2 A, 1.1 MHz, SOT-23-6, LCSC C5383002) replacing LM2596S-3.3 (user 2026-11-30, REQ-3: smaller, more efficient, ceramic caps, no catch diode); feeds ESP32-C3, NEO-6M, SP3232E | Mandatory | PDF p.1; user 2026-11-30 | 3.3 V ±5 %, load ≤ 500 mA, Vin max ≥ TVS clamp 29.2 V |
| REQ-03 | Radio RS232 TX (DB15-7) → MAX3232 R1IN → R1OUT → ESP32-C3 GPIO5 (UART RX) | Mandatory | PDF p.3 | ESP32 receives radio data |
| REQ-04 | NEO-6M TX (NMEA, 9600) → MAX3232 T1IN → T1OUT → DB15-15 (radio RX); NEO-6M RX unused | Mandatory | PDF p.3 | Radio receives NMEA |
| REQ-05 | DB15 male D-Sub on board; radio via 1:1 DA-15 M/F extension cable | Mandatory | User 2026-11-30; manual p.1-6 | Continuity check of cable pins 1, 2, 7, 15 |
| REQ-06 | ESP32-C3 SuperMini and GY-NEO6MV2 as header-mounted user-supplied modules (DNP in PCBA BOM) | Mandatory | User 2026-11-30 | Footprint matches the bought product |
| REQ-07 | LEDs: power, GPS data, radio data | Preferred | User 2026-11-30 | Visual check |
| REQ-08 | Probe pads: VIN, 3V3, GND, radio TX/RX, GPS TX, ESP RX | Preferred | User 2026-11-30 | Pads present |
| REQ-09 | 2 layers, parts top side only, as small as possible, JLCPCB PCBA | Mandatory | User 2026-11-30 | DRC + JLC rules |
| REQ-10 | Antenna keep-out: no copper under/near the ESP32-C3 SuperMini chip antenna, antenna end at board edge. GPS: the Robotistan GY-NEO6MV2 (12028) has its 25×25 mm patch antenna on a cable, so the patch sits off-board (enclosure top, sky view); keep the module's u.FL/cable path clear (updated 2026-11-30 after module choice, HW011-F02) | Mandatory | RF-B module rule; Robotistan listing | Layout review |
| REQ-11 | Second RS232 port from MAX3232 channel 2, bidirectional: ESP32 GPIO6 (TX) → T2IN → T2OUT → J5; J5 → R2IN → R2OUT → ESP32 GPIO7 (RX). J5 = 1x3 2.54 mm header (TX, RX, GND). T2IN pull-up for variant A | Mandatory | User 2026-11-30 (added after G0, REQ-2) | Loopback test on J5 |
| REQ-12 | R02: ESP32-C3-MINI-1-**H4X** (C41349510, HW-060: -N4 C2838502 is NRND per Espressif DS v2.2 Table 1-1 since v1.5 2024-06-05; H4X = Recommended, chip rev. v1.1, -40..105 C, 4 MB, same land pattern; JLC stock 3624 on 2026-12-01; alt -N4X C50390200 Recommended, JLC stock 0) assembled option, alternative to SuperMini sockets J2/J3 (exactly one fitted); same GPIO mapping (GPIO5 UART RX, GPIO6/7 port 2); PCB antenna at a board edge with keep-out | Mandatory (R02) | User 2026-11-30 | ERC/netlist, variant BOM |
| REQ-13 | R02: USB-C (ESD-protected) for the assembled ESP32 (native USB), BOOT and RESET buttons; USB 5 V may power the board safely together with the radio supply (no back-feed either way) | Mandatory (R02) | User 2026-11-30 | Bring-up: USB-only and radio-only power |
| REQ-14 | R02: ATGM336H-5N (C5117921) assembled GNSS option, alternative to the GY-NEO6MV2 socket J4 (exactly one fitted); NMEA 9600 TX into SP3232E T1IN as today; u.FL antenna connector, 50 ohm line, active-antenna bias with current limit / short protection; no backup supply. User-supplied antenna items (user 2026-12-01, BOM-only, fitted in GPS_ASM / ALL_ASM / GPSONLY_ASM, DNP otherwise): M3 = Taoglas AA.162.301111 (Ulysses active GPS/GLONASS, magnetic mount, 3 m RG174, SMA(M), 1.8-5.5 V, 5-23 mA, IP67; DigiKey / Mouser; 1.8 V minimum covers the HW076-06 bias margin, check the current at bring-up); W1 = Taoglas CAB.011 (U.FL / I-PEX MHF1 to SMA(F) bulkhead, 1.13 mm cable, 95 mm, 50 ohm; DigiKey 931-1098-ND) (HW-079) | Mandatory (R02) | User 2026-11-30 | RF review (section 05, RF-B), bring-up C/N0 |
| REQ-15 | R02: assembled options placed inside the module outlines (between header rows) where clearances allow, else beside; board as small as possible | Preferred (R02) | User 2026-11-30 | Layout review |
| REQ-16 | R02: GPS data goes through the ESP32 (user 2026-11-30): GPS TX → ESP32 GPIO4 (UART RX); ESP32 GPIO3 (TX of the same UART) → SP3232E T1IN (radio RX). ESP32 GPIO10 → GPS RX (to configure the GPS). GPIO20/21 not used (boot log). Same GPIOs on the SuperMini sockets and on the assembled ESP32-C3-MINI-1. DNP 0 Ω bridge GPS_TX → T1IN for variants without ESP32 (never fitted together with an ESP32). R2 keeps T1IN idle while the ESP32 boots. D5 GPS LED stays on the GPS TX line. Firmware note: radio RX, GPS and J5 port 2 need three UARTs; ESP32-C3 has two hardware UARTs, so one link is a software UART (9600 baud) | Mandatory (R02) | User 2026-11-30 | ERC/netlist per variant, bring-up |
| REQ-17 | R02: 0.96" SSD1306 I2C OLED module (LCDwiki MC096VB reference, 27.30 × 27.80 mm, 1×4 2.54 mm header, front view left→right **VCC, GND, SCL, SDA**; user package `OLED-096-MC096VB-Olcu-ve-CAD.zip`, 2026-12-01). I2C bus: **ESP32 GPIO0 = SDA, GPIO1 = SCL** (non-strapping), same GPIOs on SuperMini J2 and on U3 MINI-1; on-board pull-ups to +3V3 on SDA/SCL; module VCC from +3V3. Mounting: 1×4 female socket (JLC assembled) + 4× M2 holes/standoffs at the module holes (23.30 × 23.80 mm nominal, Ø2.0 mm); only low parts under the module. Socket fitted in every variant with an ESP32, DNP in GPSONLY_*; display itself user-supplied (BOM line). Silk shows the pin order (some vendors swap VCC/GND — check before plugging). Board may grow (user) | Mandatory (R02) | User 2026-12-01 | ERC/netlist, I2C scan at bring-up |
| REQ-18 | R03: **OLED removed** (supersedes REQ-17): J8 socket, 4× M2 holes, R23/R24, C28/C29, M4 and the I2C_SDA/I2C_SCL nets leave the design; ESP32 GPIO0/GPIO1 become unused (no-connect or test pad, Designer proposal) | Mandatory (R03) | User 2026-12-13 | ERC/netlist, BOM |
| REQ-19 | R03: **default / release variant = everything assembled** (today's ALL_ASM): U3 ESP32-C3-MINI-1-H4X + J6 USB-C/U4/LDO/SW1/SW2 and U6 ATGM336H-5N + J7 u.FL fitted by JLC | Mandatory (R03) | User 2026-12-13 | Variant BOM / PnP |
| REQ-20 | R03: plug-in module sockets J2/J3 (SuperMini) and J4 (GY-NEO6MV2) are **fitted (JLC assembled) in the default Full-assembled variant** together with U3/U6, so the user only removes the REQ-21 isolation parts and plugs a module in, no soldering of sockets (user 2026-12-13: "onlar da dizili olsun"; replaces the earlier unfitted reading of option A). Modules M1/M2 stay user-supplied (DNP) | Mandatory (R03) | User 2026-12-13 | J2/J3/J4 fitted in the default BOM/PnP |
| REQ-21 | R03: **removable isolation per assembled block** so a plugged module works without conflict after removing parts by hand: (a) series element in the supply of U3 (0 Ω) and of U6 (ferrite bead, also filters the GNSS supply; V_BCKP/VCC_RF paths included as needed); (b) series 0 Ω in every signal line between the assembled part and the shared nets (U3: GPIO3, GPIO4, GPIO5, GPIO6, GPIO7, GPIO10 and any other shared line; U6: TXD, RXD incl. existing R22), placed next to U3/U6 so the unpowered part is fully disconnected (no back-powering through I/O protection diodes). 0603 or larger for hand removal; silkscreen group label "REMOVE FOR MODULE" with the reference list per block | Mandatory (R03) | User 2026-12-13 (user idea: 0 Ω / ferrite in module supply; Manager: signals too) | Netlist check: removing the listed parts leaves U3/U6 with no connection to shared nets or +3V3; bring-up with a plugged module |
| REQ-22 | R03: top silkscreen text **"yATÖLYE"** (exact spelling and case as given by the user, Turkish Ö; KiCad stroke font), readable size (≥ 1.0 mm height, ≥ 0.15 mm line), placed near the DOU logo / board code unless the user picks a spot at placement | Mandatory (R03) | User 2026-12-13 | Silk check in placement / 3D images |

## Project-specific extra rules

| Rule ID | Applies to board / area | User rule or approved exception | Source / approval |
| :--- | :--- | :--- | :--- |
| X-01 | ESP32-C3 orientation / CHASSIS_GND ring | SUPERSEDED 2026-11-30: user chose **USB-C at the board edge** (programming with the enclosure closed) over antenna at the edge; the module's chip antenna now faces into the board with a copper keep-out on both layers under/around it (Wi-Fi range may be reduced — accepted). Ring gap only if still needed at the USB edge | User 2026-11-30 |
| X-04 | (CLOSED after HW-033: J4 courtyard now 3.64 mm from the edge with SnapEDA geometry) J4 GY-NEO6MV2 placeholder | Placeholder courtyard (25×35, unmeasured) 1.0 mm from the top edge instead of 3 mm accepted until the module is measured (OPEN-02); module sits on the header above the board | User 2026-11-30 |
| X-05 | Status LEDs | D4 PWR, D5 GPS, D6 RADIO grouped side by side at one board edge, **outermost** (no test points between LEDs and edge; LED pads ~3 mm from edge, user 2026-11-30) so they can be seen through enclosure holes | User 2026-11-30 |
| X-11 | Test points (LAY-06 v1.66) | Grouped by function in rows with equal pitch, net-name labels; each group gets its own GND test point (new GND TP symbols added, user 2026-11-30) | User 2026-11-30 |
| X-12 | J1 DB15 position | J1 moved **5.25 mm** further out (user accepted 5.25 instead of ~6 to keep H3 ≥ 4 mm from the edge and no hole under the GPS module): flange 5.25 mm beyond the board edge, CHASSIS ring as 0.9 mm neck along J1 (front pin row ≥ 2 mm inside the edge incl. annular ring + edge clearance), D-shell tip 11.25 mm from the edge; board now **62.3 × 57.9 mm** (HW-033, +1.15 mm for the real 26.08 mm GPS module). Mating force carried by board locks/solder: use the 4-40 jack screws when plugged (user 2026-11-30, PCB-3) | User 2026-11-30 |
| X-10 | Silk warning | "USB takiliyken telsizi kapat" placed horizontally (0°) directly below the ESP32 module (no 0° spot at the USB end) | User 2026-11-30 |
| X-06 | All tracks (LAY-15 v1.58) | **One width per net class, pad to pad, also through vias**; documented necks: GND/3V3 0.3 at U2, VIN 0.5 at U1 EN, CHASSIS 0.5 at R6.1, ring necks 0.9 at J1 and 0.6 along the USB end (HW-033); **HW-061: CC1 0.15 mm neck at J6.A5 (~1.4 mm, between the D- loop and SBU2, 0.5 mm receptacle pitch; rule area CC1_NECK, rule "Neck J6.A5 CC1 0.15"; CC low current - accepted by the user/manager HW-061)**; FB sense trace C3→R7 at the 3V3 class width 0.6; enforced in DRC with custom rules min = max per net class (`Hardware/ASELGATE_4021.kicad_dru`, from `Hardware-Library/drc-rules/hfa-netclass-width.kicad_dru`); neck-down only inside the part courtyard at the pad (≤ ~0.5 mm), each exception its own narrow rule.: no width change at vias or mid-route without a reason. Allowed only as a short neck-down right at a pad that cannot take the full width (fine pitch); document each. Reviewer lists every width change per net | User 2026-11-30 | R02 (HW-060): classes USB 0.3, RF 1.2, VBUS 0.5 (/Power/VBUS_D only); VBUS itself stays Default 0.3 (J6 0.5 mm pad pitch and USBLC6 pin pitch; 0.3 mm 1 oz outer ≈ 1 A at 10 K rise, 0.4 A USB-only load, ~25 mV drop over 36 mm)
| X-07 | Silkscreen (PCB-20, LAY-30 v1.58) | Designators visible, all shown (hide only with user OK), 1.0 mm / 0.15 mm, **above** the part; fallback order **below → left** (user choice). Rotation 0° for all; 90° only where 0° does not fit, then read from the right edge; never upside down. **All other silk text (board code, date, signature, logo text, LED/connector labels, warning) reads the same way** where space allows. No silk on pads/mask/ring, no overlaps | User 2026-11-30 |
| X-08 | Diagnostic LEDs (PCB-19 v1.58) | LED labels = real function from the schematic. Each status LED gets its own **inverse-contrast** silk label (KiCad knockout text) (filled silk box, text cut out, like the DOU logo): PWR, GPS, RADIO; plus "DEBUG" marking of the LED group (inverse contrast) | User 2026-11-30 |
| X-09 | Copper pours (PCB-27, GND-08 v1.58) | Dead copper: **remove** (user choice).: remove all unconnected islands; meaningful pour areas are stitched to GND with vias; no needless voids/slivers. Reviewer checks both layers for islands, slivers (< 0.5 mm necks) and gaps | User 2026-11-30 |
| X-02 | 3V3 / UART bottom routing | After HW-033: **30.6 mm B.Cu total** (+3V3 12.95, RADIO_RX_232 5.32, VIN 4.42, CB 3.68, GPS_TX 2.88, ESP_TX2 1.35, ESP_RX 0); LED/TP branch stubs on GPS_TX/ESP_RX 56–77 mm accepted (115 kbps UART, LEDs must stay at the edge) (user 2026-11-30). After HW-030: 30.5 mm B.Cu total (+3V3 12.65, RADIO_RX_232 5.32, ESP_RX 4.74, VIN 4.42, GPS_TX 2.05, ESP_TX2 1.35) accepted (user 2026-11-30). After HW-026 shrink: 21.8 mm B.Cu total (+3V3 12.65, VIN 4.42, GPS_TX 2.05, ESP_TX2 1.35, RADIO_TX_232 1.35) accepted (user 2026-11-30). After HW-024: 19.1 mm B.Cu total; ESP_RX total copper ~74 mm incl. LED/TP branches (main path ~60 mm) accepted (user 2026-11-30). After HW-020 quality pass: 20.5 mm B.Cu total (+3V3 9.96, ESP_RX 6.69, GPS_TX 3.88; six short unavoidable hops due to U2/J3 pin order) accepted (user 2026-11-30). History: after HW-018 40.5 mm of B.Cu (3V3 spine 27.6 mm + GPS_TX escape 12.9 mm) crossed by UART traces accepted; longer ESP/GPS UART routes (≤ 70 mm) accepted (user 2026-11-30). Earlier: two bottom-layer 3V3 jumps crossed by UART traces accepted (LAY-16/17 deviation; UART ≤ 115 kbps, GND pour + stitching both sides) | User 2026-11-30 (HW-013 issue 2) | **R02 (HW-060, for user acceptance):** B.Cu signal copper **655 mm** (unchanged from HW-057; HW-060 per-net reroutes with B.Cu forbidden failed, see HW058-01 below): ESP_BOOT 130.6, ESP_EN 106.0, GPS_TX 83.2, +3V3 74.9, I2C_SCL 41.3, ESP_RX 33.8, I2C_SDA 33.0; total net lengths incl. both variant branches: ESP_RX 182 mm, GPS_TX 168 mm, ESP_BOOT 136 mm, ESP_EN 114 mm (UART 9600-115200 baud, EN / BOOT static: acceptable). B.Cu GND pour: every piece now tied by >= 2 vias or removed (X-09, HW-060). **HW-061 as built - ACCEPTED by the user 2026-12-02 ("Kabul"), condition: B.Cu under U6, the RF line / J7 strip and the U3 antenna side / centre stays signal-free:** B.Cu signal copper **804 mm** total at HW-061, **802 mm after the HW-064 cleanup** (GPS_TX 115.7, TXD0 99.0, +3V3 88.9, ESP_RX 75.5, ESP_BOOT 67.5, GPS_RX 57.3, RXD0 46.9, 1PPS 41.5, ...) - more B.Cu than R01 because the hybrid autorouter (LAY-14) uses both layers freely outside the keep-outs (user HW-061); **B.Cu signal under U6 (outline + 0.25 mm) 0 mm, under the RF line / J7 strip incl. fence 0 mm, under the U3 antenna-side GND row and the U3 centre / EPAD field 0 mm**; 22.3 mm inside the permitted ~3 mm band under the U3 left / bottom pad rows (+3V3, ESP_TX2, GPS_TX, SCL, ESP_BOOT ...).
| X-03 | Decoupling distance | C11/C12 (ESP) ~9–10 mm, C13/C14 (GPS) ~11 mm, SP3232E charge-pump traces up to 5.5 mm accepted with LOW density (module courtyards; low-speed) | User 2026-11-30 (HW-013 issue 3) |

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
| Board outline / dimensions / radius / chamfer | Rectangle, as small as possible **as small as possible** (user 2026-11-30: no size limit, smaller is better) with **Medium** component density (≥ 0.5 mm courtyard gaps, PCB-23, changed from Low by user 2026-11-30, PCB-2); 4 corners R2 mm |
| Mounting holes / slots / keepout / height | 4× M3 (Ø3.2 mm PTH) at corners, tied to CHASSIS_GND ring; parts ≥ 3 mm from edge except J1 DB15, J5 and module antenna ends (PCB-24); antenna keep-outs per REQ-10; no enclosure yet (box designed later around the board) |
| Manufacturer / stack-up / copper weight / finish | JLCPCB standard: 1.6 mm FR-4, 1 oz outer copper, green mask, white silk, HASL lead-free; parts top side only (PCB-22); all vias tented (PCB-25) |
| CHASSIS_GND perimeter ring (Yes / No) | **Yes** (user 2026-11-30): 1.50 mm ring, stitching vias 3.00 mm pitch, 0.80 mm drill, open mask (PCB-12 defaults); separate net CHASSIS_GND joined to GND at **one point next to J1 DB15** through a 0 Ω 0603 resistor (removable, user 2026-11-30); J1 shell and M3 holes on CHASSIS_GND |
| GND connection / isolation | Reference the approved decision in section 00 |
| Logo / icon (side) — PCB-17 | DOU stamp logo `Hardware-Library/logos/DOU-02-PCB.svg` (6.00 × 2.20 mm, letters cut out of a filled plate; min stroke ≈ 0.33 mm) on top silkscreen, away from antennas |
| Board code text: silk/copper, side, date — PCB-18 | Top silkscreen `ASELGATE-4021-R0x` (R01, R02 board) + date; plus `TA2DOU - by Dogu` |
| Connector label: pin no / net name / both, side — PCB-19 | Top silk net names: J5 TX/RX/GND, J1 "DB15 RADIO", test pad names; warning text "USB takiliyken telsizi kapat" (dual supply) |
| Designator: visible/hidden, size, inside/edge — PCB-20 | Visible, JLC min (~1.0 mm, 0.15 mm stroke), next to part |
| **R02 (PCB-4, user 2026-11-30)** — U3/U6 placement (REQ-15) | U3 ESP32-C3-MINI-1 and U6 ATGM336H first between the J2/J3 resp. J4 header rows (inside the module outlines); if they do not fit, directly next to them; board grows only as needed (R02 G0). MINI-1 antenna at a board edge with keep-out per its datasheet |
| R02 — J6 USB-C | Edge opposite J1 DB15 (cable does not clash with the radio cable) |
| R02 — J7 u.FL / RF line | J7 at the board edge nearest U6; GNSS RF line J7 → U6 pin 11 as **calculated 50 Ω GCPW** on 1.6 mm FR-4 2-layer (≈1.2 mm track, 0.2 mm gap, solid GND below, via fence), no JLC impedance control; away from the buck SW node and the MINI-1 antenna (RF-B) |
| R02 — J8 OLED placement (REQ-17, user 2026-12-01) | Board extended at the **bottom edge** for the OLED (≈ +30 mm, ≈ 80.75 × 88 mm); OLED along the new bottom edge, header toward the existing board, covers no other part; nylon M2 standoffs ≈ 11 mm; H1/H2 and the CHASSIS ring move to the new outline |
| R02 — board width (HW-061, user option c, 2026-12-01) | **84.75 × 75.50 mm**: +4 mm in x between the SuperMini antenna keep-out (J2) and U3/U6 to open the north-south routing channel; U6 + RF chain 3 mm south (user HW-061); B.Cu signal-free under U6, the RF line / J7 and the U3 antenna side / centre (see PCB notes HW-061) |
| R02 — density (user 2026-12-01) | R02 need not be dense: "no need to make it very tight" — spread parts for easy routing, test access and rework; board may grow further as needed (Low/Medium density acceptable) |
| R02 — board code text | Top silk `ASELGATE-4021-R02` + date; other PCB-1..3 inputs unchanged |
| **R03 (PCB-5, user 2026-12-13)** — board size | OLED removed: **shrink the board as much as possible** (user option A); hole positions may move (H1-H4 stay at the corners); Medium density, routing room as in R02 |
| R03 — unchanged inputs | Everything else as R02 (user 2026-12-13 "gerisi aynı"): 2-layer 1.6 mm FR-4 JLC standard, 4× M3 corners, CHASSIS ring + R6, J6 opposite J1, J7/50 Ω GCPW, U3 antenna at an edge with keep-out, logo/board code/LED labels, B.Cu signal-free under U6 / RF line / U3 antenna side |
| R03 — silkscreen | Board code `ASELGATE-4021-R03` + date; **"yATÖLYE"** (REQ-22) near the DOU logo / board code, shown at placement; "REMOVE FOR MODULE" group labels with reference lists next to the U3 block (R25-R31) and the U6 block (FB1, R32, R33) (REQ-21) |
| Signature / easter egg — PCB-21 | "DOU" (user name/handle, 2026-11-30) = the DOU-02 logo above on the board; designer field "TA2DOU - Dogu" in title blocks (amateur radio callsign + name, user 2026-11-30); document logo `Hardware-Library/logos/DOU-02-Logo.svg` (REL-05) |

If available, add references to the relevant mechanical files and verified manufacturer parameters. Do not rewrite unchanged inputs.

In a multi-PCB project, record each board's properties by board ID. For full assembly scope and matching connector/mechanical references, reference the `Mechanical/` sources.

## PCB notes (SCH-16)

R01 schematic (HW-001, rework HW-004 for REQ-2, HW-007 pre-layout, `Hardware/ASELGATE_4021-R01.kicad_sch`):

- **Buck hot loop (critical, HW-027 LMR51420, SLUSEF6C 9.4):** input loop U1.3 VIN – C2 100 nF – C15/C16 2×10 µF/50 V (1206) – U1.1 GND. C2 closest to pins 3/1, then C16/C15, all on top with a local top-side GND copper connecting their GND pads straight to U1.1 (no via in the loop); several GND vias to the bottom pour right at C15/C16/U1.1. C1 100 µF bulk may be a few mm further away. U1 pins 3 (VIN) and 1 (GND) sit on the same side with SW (pin 2) between them: route VIN/GND around SW, never under it.
- **SW node:** U1.2 – L1.1 – C17.2 as one short wide copper shape (1.0–1.5 mm, length ≤ 3 mm), smallest possible area; no signal traces or vias of other nets under L1 or the SW copper; CBOOT C17 (100 nF) directly at U1.6 (CB) / U1.2 (SW).
- **Output / FB:** C3–C5 3×22 µF/25 V (0805) at the L1.2 end, their GND pads to the same top GND copper as U1.1/C15/C16 (short return). R7/R8 (120k/27k) right next to U1.4 FB; FB trace (U1.4 – R7/R8 node) ≤ 3 mm, away from SW/L1 (other side of the IC or shielded by GND). R7 top end connected to +3V3 at C3–C5 (sense trace may be thin, routed away from SW). EN (U1.5) tied to VIN by a short trace to the C2/U1.3 VIN copper.
- **Thermal:** U1 SOT-23-6, heat via GND/VIN/SW copper (9.4.1): give U1.1 GND a generous top pour with 4+ vias to the bottom; worst loss ~0.4 W at 0.5 A peak (~0.1 W average). L1 MWSA0503S 38 mΩ ≈ 10 mW. D1 SS34 small pad copper is enough.
- **As built (HW-033/HW-036, board 62.3 × 57.9 mm, Medium density):** buck fully routed; U1.1/C3–C5/D2 share one top GND polygon (125.5 mm², 9 vias, 4 within 2.1 mm of U1.1); SW copper 8.8 mm²; CBOOT C17 west of L1 via a 3.68 mm B.Cu hop (accepted, X-02); FB U1.4 → R8.1 centre → R7.2; dedicated 0.6 mm sense trace C3.1 → R7.1.
- **Input:** J1 → F1 (+FC1 cartridge, hand-inserted, keep finger access to the cover) → D1 → D2/C1 at board edge near J1; VIN_RAW/VIN 0.5 mm+ traces, 3V3 0.5 mm+. F1 = EATS 5X20 BLX-A (C55232906), footprint `ASELGATE_4021-R01:Fuseholder_5x20mm_EATS_BLX-A_P22.30mm` per EATS drawing (pitch 22.30, body 28.14 × 9.80, height 13.30; drill 1.5 mm because the pin section is not dimensioned).
- **J1 DA-15 right-angle male** (XUNPU D-SUB-DR-15PCG-AB), footprint `ASELGATE_4021-R01:DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB` per XUNPU drawing: per XUNPU drawing; **X-12: flange 5.25 mm beyond the left board edge** (front pin row pads 2.03 mm inside the edge), board locks on CHASSIS_GND, ring as 0.9 mm neck along J1; use the 4-40 jack screws when mated.
- **J5 RS232 port 2 (1×3 male, TX/RX/GND):** at a board edge, near U2 pins 7/8; label pins on silkscreen (1 TX, 2 RX, 3 GND). RS232 nets RADIO_TX_232/RADIO_RX_232 and RS232_TX2/RS232_RX2 short; keep RS232 (±5.5 V) away from the ESP32 antenna. (HW-057: J5 at (29.5, 72.0) on the bottom edge in the bottom-left strip; port-2 lanes from U2.7/U2.8 pass between the TP pads)
- **U2 SP3232E:** C6–C10 within 3 mm of their pins (C10 at VCC pin 16). R2 (T1IN pull-up) sits at the right edge and R5 (T2IN) near J3 — DC pull-ups, location uncritical.
- **ESP32-C3 SuperMini (J2+J3):** SnapEDA geometry (OPEN-02): module 18.0 × 22.7, pin block 1.45 mm from the USB end / 3.47 mm from the antenna end, USB-C face flush with the top edge; J3 exactly 15.24 mm left of J2, same Y, grouped/locked; antenna keep-out module ±2 mm, +5 mm beyond the antenna end, both layers; CHASSIS ring 0.6 mm neck along the USB end.
- **GY-NEO6MV2 (J4):** SnapEDA ZC323200 geometry 26.08 × 35.6 mm, max height 12.3 mm, header 1.66 mm from the short edge; only low parts (buck, U2 cluster) under the module; C13/C14 at J4 VCC/GND; 25 × 25 patch antenna off-board on its cable.
- **LEDs D4–D6** and **TP1–TP9** (1.5×1.5 mm SMD, top) reachable with a probe; LAY-06 groups (X-11): power TP1 VIN / TP2 3V3 / TP3 GND; radio RS232 TP6 RTX / TP5 RRX / TP9 GND; UART TP4 GTX / TP7 ERX / TP8 GND; equal pitch in each group, net-name labels. No TPs on J5 lines (J5 pins are probe points).
- **No diff pairs, no controlled-impedance nets.** RF = module antennas only (RF-B keep-out).
- **CHASSIS_GND (G0.5 PCB-1):** perimeter ring 1.50 mm, stitching vias 3.00 mm pitch / 0.80 mm drill, open mask; J1 shell/mount pins and H1–H4 (`MountingHole_3.2mm_M3_Pad_Via`, corners) on CHASSIS_GND. **R6 0 Ω 0603** next to J1 is the only GND–CHASSIS_GND bond (removable); no other GND copper may touch the ring.
- **Logo:** footprint `ASELGATE_4021-R01:DOU-02_Logo_6.0x2.2mm` (F.SilkS fp_poly, min web 0.20 mm, board-only, not in BOM/PnP) on top silk away from antennas; board text `ASELGATE-4021-R01` + date and `TA2DOU - by Dogu` per PCB-18/21.

R02 additions (HW-045, schematic sheets 7 "ESP32 (assembled)", 8 "GNSS (assembled)", USB LDO on sheet 4; all R01 placement/routing unchanged, new parts parked off-board until the R02 layout):

- **Variant overlap (REQ-15):** U3 may sit inside the SuperMini outline (between J2/J3 rows) and U6 inside the GY-NEO6MV2 outline, since only one option is fitted per variant; pads of the unfitted option must not short anything (J2/J3/J4 THT pads vs U3/U6 SMD pads: keep normal clearance, no shared pads). Courtyard overlap J2-U3 / J4-U6 is by design → DRC exclusion per pair (like J2/J3).
- **U3 ESP32-C3-MINI-1:** footprint `ASELGATE_4021:ESP32-C3-MINI-1` (HW-048: project/library renamed to revision-neutral `ASELGATE_4021`) (stock C6-MINI-1 pads, courtyard = module + 0.1 (±6.70 × ±11.10 mm around the module centre, HW-064 doc fix; tight next to the J2 socket channel), copper keep-out zone under the antenna ±8.6 mm, 5 mm beyond the antenna end, both layers). **Antenna end at a board edge**, nothing (parts, traces, pours, ring) under the keep-out; buck (L1/SW), RS232 and the u.FL/GNSS line away from it. C19 100 nF + C18 10 µF at pin 3; EPAD (pin 49) to GND with vias (thermal), GND vias around the module.
- **USB-C J6 / U4 / R15-R16:** J6 at a board edge (enclosure access; X-01: USB-C edge = programming with the box closed). U4 USBLC6 right at J6 (ESD before anything else), then R15/R16 (0R) near U3. **USB D+/D- pair** (USB_D±, ESP_D±): coupled pair, net class USB, 90 Ω diff nominal; USB 2.0 FS → DIF-08: no controlled impedance needed on 2-layer, keep < 50 mm, symmetric, over solid GND, no vias if possible, no stubs/TPs; pair table (DIF-11) at layout. J6 shell on **GND** (HRO footprint shell tabs 0.27 mm from GND pads); keep the CHASSIS ring ≥ 0.5 mm from the shell tabs. CC1/CC2 R13/R14 near J6.
- **Buttons SW1 RESET / SW2 BOOT (TS-1187A 5.1 × 5.1):** reachable from the top / enclosure edge, next to each other, silk labels "RST" / "BOOT"; C20/R9 (EN RC) close to U3 pin 8; R10-R12 strap pull-ups near U3 pins 23/22/5. **HW-057 as built:** SW1 (79.2, 38.9) / SW2 (79.2, 46.6) at the right edge below J7, beside the OLED, silk "RST" left of SW1 and "BOOT" below SW2; ~25-35 mm from U3 (no room next to U3 at this board width). EN RC R9 / C20 and IO9 pull-up R10 stay near U3 (between the J2/J3 rows, next to J2).
- **USB power path (sheet 4 notes 11-17):** VBUS (J6) → D8 SMF5.0A TVS right at J6 → D7 SS34 → C21 → U5 AP2112K → C22 → +3V3, short and ≥ 0.5 mm tracks (0.4 A); U5 SOT-23-5 (184 °C/W) with generous GND copper for heat (0.55 W at 0.41 A continuous → ~0.3 A continuous USB-only limit). U5 output joins the +3V3 rail anywhere (source-only OR with U1).
- **U6 ATGM336H (u-blox MAX footprint) + RF:** **50 Ω GCPW** J7 → C25 / R18 / C26 (pi, 0402) → U6 pin 11, est. 1.2 mm track / 0.2 mm gap on 1.6 mm FR-4 (confirm with the JLC impedance calculator, RF-03), as short as possible (< 10 mm), F.Cu only, solid GND on B.Cu under it, GND via fence both sides (RF-04), mitred bends, no other signal near. L2 27 nH (HW-048) at the J7 side of the line with C27 at its cold end and R19 next to U6 pin 14. U.FL J7 manufacturer footprint (stock Hirose U.FL-R-SMT-1; its F.Mask graphic gives a DRC solder-mask-bridge warning at pad 1 → check/exclude at layout). C23/C24 at U6 pin 8; solid GND under U6; keep U6 and the RF line away from the buck SW node / L1 and from the ESP32 antenna; antenna cable exit toward the enclosure top.
- **Test pads:** TP10 U0TX / TP11 U0RX (ESP32 boot log) and TP12 1PPS: own group with a GND pad (X-11) or next to an existing GND pad (TP13 removed in HW-048: GPS_RX is now driven by the ESP32 and reachable at J4 pin 2). HW-055/057: labels TX0 / RX0 / PPS; HW-057: power + UART0 row TP1-3 / TP10-12 at y 59.0 in the bottom-left strip (one GND pad TP3 per group), radio group TP9/6/5 unchanged.
- **REQ-16 rewiring (HW-048):** T1IN (U2.11) moves from GPS_TX to the new net ESP_TX (ESP32 GPIO3 = SuperMini J2 pin 5 / U3 pin 6) with R2; GPS_TX now goes to ESP32 GPIO4 (J2 pin 4 / U3 pin 18) and keeps D5 + TP4; GPS_RX = ESP32 GPIO10 (J3 pin 6 / U3 pin 16) → J4 pin 2 / U6 RXD with R22. **The R01 routes are now wrong for these nets** (pcb_build.py still routes GPS_TX to U2.11/R2.2 → 2 DRC shorts): reroute GPS_TX / ESP_TX / GPS_RX in the R02 layout. R20 (0603 0R, DNP except GPSONLY_*) bridges GPS_TX → T1IN: place it right next to U2 pin 11 on the GPS_TX / ESP_TX routes (short stubs).
- **Net classes (HW-048):** `USB` (0.3 mm, diff pair 0.3 / 0.2 mm; USB_D±, USB_ESD_D±, ESP_D±) and `RF` (1.2 mm; GNSS_ANT, GNSS_RF_IN) are defined by pcb_build.py in the .kicad_pro; the GCPW gap / USB pair geometry are confirmed at layout with the JLC stack-up (DIF-03, RF-03).
- **As built R02 (HW-056 placement approved by the user, HW-057 routed, HW-060 rework):** (coordinates in these notes are generator coordinates = board origin + 5.25 mm in x; subtract 5.25 for board-origin x) board **84.75 × 75.50 mm** (HW-061: +4 mm in x between the J2 antenna keep-out and U3/U6, user option c; was 80.75 × 75.50), Medium density, blocks: power (J1 left edge with X-12 overhang, F1, D1/D2/C1, LMR51420 buck under J4), RS232 (U2 + C6-C10 under J4 next to J1, J5 bottom edge), ESP32 (J2/J3 SuperMini top middle; **U3 ESP32-C3-MINI-1 fully on the board, antenna end flush with the top edge**, footprint antenna keep-out copper-free on both layers, CHASSIS ring and pour gapped there on both layers; USB-C J6 right edge, U4/R15/R16, CC R13/R14, D8; LDO U5/D7 left of U6), GPS (J4 top-left, U6 right of the LDO, J7 u.FL right edge, 50 Ω GCPW + fence vias), OLED J8 bottom right with C28/C29/R23/R24, user strip (SW1/SW2 + LED column D5/D6/D4 + UART TP group at the right edge, power/UART0 + radio TP rows, board code / logo, J5 in the bottom-left). H1-H4 at the corners. **CHASSIS ring under J6 (user):** continues as a 0.6 mm tented neck 0.2 mm outboard of the ring centre line (≥ 0.65 mm to the J6 front shell tabs, DRC rule area RING_NECK_J6); the J7 u.FL gap stays (ring ends on stitching vias). Wi-Fi/GNSS coexistence: 32 GND vias between U3 and the U6/J7 RF part (grid + dense local stitching + RF fence). DRC (kicad-cli, schematic parity): 0 errors, 0 unconnected; 8 excluded pth_inside_courtyard (J3 in the J2 module courtyard, HW-010), 6 parity items for the BOM-only FC1, M1-M4, W1. Documented DRU rules: J6/J7 stock silk at the board edge (Edge.Cuts only), low parts under the J4 / J2 / J8 module outlines, ring necks. Board-only edits after the generator run (HW-057 report): VIN TP1 branch hop (also in pcb_build.py), GND ties C20→C19/C18 and C23→J8 GND, re-route of USB_ESD_D+/D- and VBUS around U4, extra stitching vias.
- **HW-060 rework (review HW-058 / HW-059, board-level edits; the .kicad_pcb is the source of truth for the routing, pcb_build.py holds the placement / rules / fixed copper):** U3 = ESP32-C3-MINI-1-H4X (fields in schematic and board); CHASSIS ring under J6 now **B.Cu only** (0.6 mm neck, >= 0.65 mm to the J6 shell tabs; no CHASSIS copper under the J6 shell on F.Cu, R6 still the only GND-CHASSIS bond); D8 moved to board-origin (75.45, 26.40), courtyard 3.06 mm from the edge (PCB-24); GND pour clearance 0.2 mm = GCPW gap: **Z0 = 49.9..51.9 Ω** (w 1.2, s 0.2, h 1.51, er 4.6..4.2, CPWG conformal-mapping calc, RF-09: not measured; was 52.6..54.6 Ω at 0.25); /Power/VBUS_D 0.5 mm (class VBUS), VBUS 0.3 mm with the X-06 justification; silk: GTX / ERX / GND labels 90 deg left of TP4 / TP7 / TP8 (outside the OLED outline), RST left of SW1 with the SW1 designator under it, SW2 ref between the buttons, BOOT clear of TP4, TP11 ref staggered (TP10-12), C29 / R23 refs above the OLED edge (C28 / R24 refs stay under the module: parts under the module), H3 / J1 / J3 / C7 / C8 / L1 / C25 / C27 / R19 designators above / below / left (C7 below, C8 below, L1 left, C25 below); GND fragments: every pour piece >= 2 vias or removed (X-09). **Open (HW058-01 / HW058-02, needs a placement decision):** B.Cu signal copper under U6 66.9 mm (ESP_BOOT 12.9, I2C_SDA 12.2, U6 ON/OFF 10.9, +3V3 9.9, VBUS 7.4, ESP_RX 6.7, U0RX 5.2, GPS_TX 1.8) and under U3 32.3 mm (ESP_RX2 10.6, GPS_TX 7.6, ESP_TX2 6.4, IO2 3.1, +3V3 2.4, U0TX 2.3); under the RF line 0.1 mm. Reason: the only north-south channel between the SuperMini antenna keep-out (J2, y 17..29) and U6 is ~2.8 mm wide and the U3 pad field is boxed in by the J2 socket channel - every per-net reroute with B.Cu forbidden there found no path. Options: (a) move U6 + its RF chain ~3 mm right / down and R21 / R22 out of the channel, (b) shorten the SuperMini antenna keep-out to the real antenna end, (c) grow the board 3-4 mm in x between J2 and U6, or (d) user-accepted deviation with these lengths. pcb_build.py keeps the B.Cu signal-free areas defined but disabled (NO_B_SIGNAL_ENFORCE = False). Board-only edits (not reproduced by pcb_build.py): HW-057 GND ties / USB / VBUS re-route / stitching, HW-060 VBUS / VBUS_D / RXD0 re-route after the D8 move, GND ties J6.A12 and D8.2, fragment vias, silk positions.
- **HW-061 (as built; supersedes the HW-060 "Open" item above):** board **84.75 × 75.50 mm**; right-hand group +4 mm in x (DXR); **U6 + RF chain (J7, L2, C25-C27, R18, R19, C23/C24/R17) 3 mm south** (DU6, RFY + 3; J7 ring gap follows), SW1 RESET between the U6 block and SW2, SW2 BOOT 0.75 mm lower, C21 turned (rot 90), R12 (IO2 pull-up) beside U3 pins 3/5, C20 0.5 mm up; LED column, TP rows and OLED unchanged. **B.Cu keep-outs as built (KiCad rule areas NO_B_SIGNAL_0..3: no tracks, vias and GND fill allowed; generator coordinates):** (0) U6 module outline + 0.25 mm (x 68.9-79.2, y 26.95-37.65); (1) RF line / J7 strip incl. the GCPW fence, x 79.2 - W-2.3, y RFY ±1.85; (2) U3 top GND row next to the antenna, x 64.65-78.15, y 5.4-8.2; (3) U3 centre / EPAD field / right pad column, x 66.65-78.15, y 8.2-13.7 (EPAD edge); B.Cu is allowed in the ~3 mm band under the U3 bottom pad row (y 13.7-16.75) and the 2 mm band under the left pad row (user/manager HW-061 options A / 1); the U3 antenna keep-out itself stays copper-free on both layers. Measured: 0 mm B.Cu signal in all four areas. **Routing method (LAY-14 hybrid):** pcb_build.py (`PRE_FR=1`) places parts, fixed copper (RF line, ring, GND ties, J6 fan-out stubs, CC1 neck) and grid-routes only the GND escapes + USB pair / VBUS; Freerouting 2.6.0 (Java 25, `projectctl.py autoroute`) routed the rest from the Specctra DSN; SES merged at net-class width (LAY-15), then stitching / fill / GND islands / fragments. **Via-in-pad:** `Hardware/tools/check_via_in_pad.py <board>` lists every via inside a same-net SMD pad (KiCad DRC rules cannot express it); only U3.49 (EPAD thermal via) allowed - run before every review / release (PASS on HW-061). DRC (kicad-cli, schematic parity, errors): **0 / 0 unconnected**; ERC 0. **Board-only edits after the generator + Freerouting run (not reproduced by pcb_build.py):** SES merge itself; U2.16 +3V3 neck width 0.3 on the autorouted entry; +3V3 B.Cu re-run x 23.16 → around the U2 courtyard (neck rule); U2.15 GND tie width 0.3; zero-length VIN stub removed at U1.5; CC1 autorouted escape set to 0.15 (neck) / B.Cu part 0.3; vias moved off pads R21.1, SW1.1, U3.20, U3.23 (C20 moved instead for C20.1); C20 reference below the part; stitching / island / fragment vias (finish pass).
- **HW-064 cleanup (reviews HW-062 / HW-063 of 3212b58; board-level, placement and routing otherwise unchanged):** ESP_TX F.Cu dead stub after the via trimmed (0 `track_dangling`); ESP_TX2 acute hook at U3.20 replaced by a 45 deg exit from the via; duplicate F/B segments at R21.1, U3.23, SW1.1 (left from the via-in-pad move) replaced by single B.Cu exits; 6 exact duplicate GND segments removed; 19 micro segments (< 0.2 mm) merged into their neighbours with a 0.205 mm clearance check and 7 zero-length segments removed - the 20 left are pad-entry pieces (pad centre anchors) or would violate clearance when merged; J6 fan-out overshoots trimmed (CC1 now one 0.15 mm neck run pad -> via, CC2 / USB_D- stub ends); silk: TP3 "GND" label under TP3 (the orphan text inside the F1 outline was this label at the old y), refs D8 / J6, U5 / C21, C23 / R17 separated (>= 0.2 mm); R20 value "0R" (was "0R DNP"; DNP only through the variants, schematic + board + build.py). Detours: a Freerouting re-run of CC2 / GPS_RX / RXD0 / ESP_BOOT / ESP_TX2 gave longer nets and two new vias in pads, so it was rejected; detours stay as reviewed (RXD0 12 vias, ESP_BOOT 9 vias - UART / static strap, accepted with X-02). Generator synced: TP3 label, ref spots D8 / C21 / U5 / C23 / R17 / C20, R20 value (build.py); the track cleanup is board-only. Repo scripts read via widths only with `GetWidth(pcbnew.F_Cu)` (KiCad 10 assert); `Hardware/tools/check_via_in_pad.py` PASS (U3.49 only).
- **HW-068 (documentation only, after the R02 release, not yet re-released):** cover sheet revision table narrowed to x 15..174 mm (3 mm left of the KiCad default title block, 13 mm left of `hfa-title-block.kicad_wks`) and 3 mm below the 3D box; cover render = R02 Full-module angled render `Review/R02/ASELGATE_4021-R02_PCB-3D-cover.png` (HW067-02); R21 value `0R DNP` -> `0R` in schematic, generator and board (HW067-03; DNP via flags in every variant). `.kicad_pro` schematic section restored (drawing sheet `hfa-title-block.kicad_wks` + sheet list, lost in 3212b58, so KiCad and the released SCH.pdf showed the default title block); `pcb_build.py` keeps it. Board drawing sheet still KiCad default (unchanged). ERC 0, DRC 0 / 0 unconnected / 6 known BOM-only parity items. `Manufacturing/R02` not regenerated.
- **OLED J8 / M4 (HW-052, REQ-17, sheet 9 "Display (OLED)"):** footprint `ASELGATE_4021:OLED-096_MC096VB_Socket_1x04_M2` = 1×4 2.54 mm female socket (C2718488, same as J4) + 4× M2 **NPTH Ø2.2 mm** at the module holes (23.30 × 23.80 mm) + module outline 27.30 × 27.80 with the flex notch on F.Fab, courtyard = module + 0.25; source = user package `Hardware-Library/datasheets/local-cache/oled-096/` (LCDwiki MC096VB drawing, `MC096VB_Reference_27.3x27.8`, PartReel CC BY 4.0 derived; pin 1 VCC 9.84 mm from the module left edge / 1.50 mm from the top edge). Holes **isolated (no copper, Ø4.8 mm copper keep-out both layers, nylon standoffs ~11 mm), not CHASSIS_GND**: the module holes may be tied to the module GND, so a metal screw to the ring would add a second GND–CHASSIS bond besides R6. Height: socket 8.5 mm, module PCB underside ~11.0 mm, glass top ~13.7 mm; under the module only parts ≤ ~10 mm and nothing within the standoff keep-outs. Silk VCC / GND / SCL / SDA below the pins + `CHECK VCC/GND ORDER` (some vendors swap VCC/GND). 3D: stock 1×4 socket + user STEP `ASELGATE_4021.3dshapes/OLED-096_MC096VB.step` (z +2.44 mm = header plastic on the socket top). I2C_SDA = ESP32 GPIO0 (J2.8 / U3 pin 12), I2C_SCL = GPIO1 (J2.7 / U3 pin 13), R23/R24 4.7k pull-ups and C28 10 µF / C29 100 nF at J8. **HW-057 as built:** J8 pin 1 at (55.34, 45.4), module 45.50..72.80 × 43.90..71.70 mm (right of F1, below C1 / LDO), header toward the board; C29 at J8.1, C28 below it, R23/R24 right of J8.4 (under the module, < 1 mm high). I2C_SDA / I2C_SCL routed to J2.8 / J2.7 and U3 pins 12 / 13. The SuperMini antenna keep-out (J2 footprint) has a notch at the right row so IO1 / IO0 can leave J2.7 / J2.8 (documented deviation, REQ-17).

R03 schematic changes (HW-073, REQ-18..21; schematic stage only, the PCB still holds the R02 layout and is updated from the schematic in the R03 layout stage after G0.5 / placement approval):

- **OLED removed (REQ-18):** sheet 9 "Display (OLED)" (`oled.kicad_sch`) deleted; J8, M4, R23/R24, C28/C29 and the I2C_SDA / I2C_SCL nets / ports are gone (supersedes the HW-052 OLED note above). ESP32 GPIO0 / GPIO1 (U3 pins 12 / 13, SuperMini J2.8 / J2.7) are **no-connect** (free for firmware, no test pads). Layout stage: delete J8 (+ 4x M2 NPTH, keep-outs) / R23 / R24 / C28 / C29 and their tracks from the board; the board may shrink at the bottom edge (user decision at placement).
- **Default variant Full-assembled (REQ-19 / REQ-20):** U3 block and U6 block are fitted in the KiCad default; J2 / J3 / J4 are **fitted** in the default (REQ-20, HW-074; DNP only in ESP_ASM/GPSONLY_* for J2/J3 and GPS_ASM/GPSONLY_ASM for J4). C11-C14 (module socket decoupling on +3V3) stay fitted in every variant (harmless, also serve as +3V3 decoupling).
- **Removable isolation (REQ-21), all 0603 hand-removable:**
  - U3 block: **R25** 0R `+3V3` -> `+3V3_ESP` (U3 pin 3, C18 / C19 and the strap / EN pull-ups R9-R12 all on `+3V3_ESP`); **R26-R31** 0R series in GPIO3 ESP_TX, GPIO4 GPS_TX, GPIO5 ESP_RX, GPIO6 ESP_TX2, GPIO7 ESP_RX2, GPIO10 GPS_RX (U3 side = local nets `U3_IO3..U3_IO10`). Silkscreen group "REMOVE FOR MODULE: R25 R26 R27 R28 R29 R30 R31".
  - U6 block: **FB1** GZ1608D601TF 600 ohm @ 100 MHz (C1002 Basic, 200 mA, 0.45 ohm) `+3V3` -> `+3V3_GNSS` (U6 VCC / VBAT, C23 / C24, R17 ON/OFF pull-up, R22 RXD pull-up, R21 DNP); **R32** 0R series TXD -> GPS_TX, **R33** 0R series GPS_RX -> RXD (R22 is a pull-up, not a series part, so it moved to the U6 side). VCC_RF / antenna bias (R19, L2, C27, J7) is generated inside U6 from its VCC: no separate path to cut. Silkscreen group "REMOVE FOR MODULE: FB1 R32 R33".
  - **Placement (layout stage):** every isolation part within a few mm of its U3 / U6 pin (U3 / U6 side short, shared side may be longer), so the removed state leaves no stub on U3 / U6; R25 / FB1 between the +3V3 feed and C18 / C19 resp. C23 / C24 (the decoupling stays on the U3 / U6 side). FB1 carries up to ~76 mA worst case (26 mA module + 50 mA antenna limit): 0.3 mm+ track.
  - **Netlist check (HW-073):** with the listed parts deleted, a flood from every U3 / U6 pin net through R / FB / L / SW parts (GND excluded) reaches no `+3V3` and no shared net (ESP_TX / ESP_RX / ESP_TX2 / ESP_RX2 / GPS_TX / GPS_RX, J2 / J3 / J4 / U2 nets): PASS for U3 and U6; with the parts fitted it reaches them (control).
  - **USB path (J6, U4, D7, D8, U5, R13-R16) needs no isolation:** the SuperMini 5V pin (J2.1) is not connected, so a plugged SuperMini shares only +3V3 and the signal nets, never VBUS. USB_D± / ESP_D± and CC reach only U3 / U4 / J6 (U3-only nets); U4 ESD diodes steer to VBUS (reverse-biased toward an unpowered U3). U5 VOUT stays on +3V3 as a source-only regulator (Power note 12): with R25-R31 removed and a SuperMini plugged, J6 still powers the board (SuperMini LDO + U5 + buck in parallel on +3V3, all source-only - same situation as note 10 of the Power sheet). Optional: remove D7 to disable J6 power completely.
- **GPS -> ESP32 -> radio path (REQ-16) unchanged:** GPS_TX = J4.3 / U6 TXD (via R32) -> ESP32 GPIO4 (J2.4 / U3 via R27), D5, TP4, R20; ESP_TX = GPIO3 (J2.5 / U3 via R26) -> U2 T1IN with R2 pull-up; R20 (GPS_TX -> T1IN bypass) DNP in the default and every variant with an ESP32, fitted only in GPSONLY_*.
- **Generator (HW-073):** `Hardware/tools/build.py` now keeps the existing schematic UUIDs (`keepuuid.py`: file / sheet / symbol UUIDs by reference; new parts get a deterministic uuid5) and merges the `.kicad_pro` (board section kept), so a regeneration keeps the schematic <-> board link: all 95 unchanged symbols keep UUID, position and fields (scripted compare).
- **As built R03 (HW-077/078 placement approved by the user, HW-079 routed; committed for PCB review):** board **84.75 × 64.00 mm**. Hybrid routing (LAY-14): fixed copper from `pcb_build.py` (RF GCPW + fence, USB pair, buck, VIN/+3V3 trunks incl. the new SuperMini-side +3V3 via J2.3 -> B.Cu -> FB1.1, +3V3_ESP R25 feed, CC1/CC2, TP/J5 drops), Freerouting 2.6.0 for the rest (via keep-outs over every SMD pad, merged at net-class width), then board-level cleanup. DRC (schematic parity, all severities): 0 errors, 0 unconnected; only the documented items (8 pth_inside_courtyard J3 in J2, 5 parity FC1/M1/M2/M3/W1). Via-in-pad PASS (U3 EPAD only), GND = 1 component, every pour piece >= 2 vias (X-09). B.Cu signal 697 mm in total, **0 mm in the NO_B areas** (under U6 + 0.25, RF line / J7 strip + fence, U3 top row / centre); U3 antenna keep-out copper-free on both layers. **Deviations ACCEPTED by the user 2026-12-13 ("Kabul, başlat"), incl. 697 mm B.Cu signal outside the NO_B areas (bench-check Wi-Fi / GNSS):** +3V3_ESP crosses the J2 row in the J2.3/J2.4 pin gap as a 0.3 mm neck, ~2.4 mm (DRU rule `J2_GAP_NECK`; 0.6 mm cannot pass the 0.84 mm pin gap); C18/C19 (U3 decoupling) stay in the approved spot between the J2/J3 rows, ~11 mm of 0.6 mm track from U3.3; **C20 (EN RC cap) moved** from between the J2/J3 rows to x 60.5 / y 15.82 east of the J2 pins (old spot had no GND path on either layer); USB D+/D- each have **4 vias** (2 J6-U4 + 2 U4-R15/R16; pin order J6 vs USBLC6, D+ hops east of the D- via, D- under the U4 pin row), total length D+ **17.12 mm** / D- **19.69 mm** (J6-U4 segments 9.98 / 8.77 mm), equal via count, FS 12 Mbit/s (corrected in HW-083, review HW081-03). REQ-21 stubs U3/U6 side 2.2-5.2 mm, no vias; +3V3_ESP only via R25, +3V3_GNSS only via FB1.
- **R03 bring-up notes (HW-083, reviews HW-081 / HW-082):** (1) Module use: remove R27-R31 (U3 IO3/4/5/6/7/10 isolation, 0603 at **2.05 mm pitch**, 1.1 mm pad gap) with a fine soldering-iron tip or tweezers (hot air needs shielding of the neighbours), R25 and R26 sit left of U3 beside R12; GPS block: FB1, R32, R33 in one column left of U6. The silk labels "REMOVE FOR MODULE" (ESP under R27-R31, GPS left of the FB1 / R32 / R33 column) list the parts. (2) **Scope +3V3_ESP at U3.3 during Wi-Fi TX** (C18 / C19 sit behind the 0.3 mm J2-gap neck, about 11 mm from U3.3; if brown-outs show, add a local cap next to U3.3 in a later revision; accepted deviation 1 / 2). (3) **Check the module height / clearance under J4** (GY-NEO6MV2, max 12.3 mm module, tall socket) and under J2 (SuperMini) with the real modules: only low SMD parts sit under the plugged modules (tallest L1 about 3 mm, D2 SMA, C1206) against the 8.5 mm socket height.

## Architecture and design decisions

Block diagram (MGR-18):

```mermaid
flowchart LR
    J1["J1 DB15 male<br/>radio option port"] -->|"VIN 11–15 V"| PROT["F1 fuse · D1 SS34 · D2 TVS"] --> REG["U1 LMR51420 buck"] -->|"+3V3"| RAIL(("3V3"))
    J1 -->|"pin 7 radio TX (RS232)"| U2["U2 SP3232E"]
    U2 -->|"pin 15 radio RX (RS232)"| J1
    U2 -->|"R1OUT → GPIO5"| ESP["ESP32-C3 SuperMini<br/>Wi-Fi → APRS-IS"]
    GPS["GY-NEO6MV2<br/>NMEA 9600"] -->|"TX → T1IN"| U2
    ESP <-->|"GPIO6/7 ↔ ch2"| U2
    U2 <-->|"port 2 RS232"| J5["J5 1x3 TX/RX/GND"]
    J1 -.->|"shell"| CH["CHASSIS_GND ring · M3 holes"] -.->|"R6 0 Ω"| GND(("GND"))
```

Key parts: U1 TI LMR51420YDDCR (C5383002; alt LMR51430YDDCR C5210749), L1 Sunlord MWSA0503S-3R3MT (C408409) · U2 SP3232EEY-L (C13482, Basic; alt MAX3232ECPWR C11317) · J1 DA-15 male R/A (C19077347) · modules user-supplied. Full list: `Review/R01/ASELGATE_4021-R01_BOM-draft.csv`.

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
| A | `ASELGATE_4021-AV-R01` | R01 only: NEO-6M fitted (GPS → radio); ESP32 header empty. From R02 (REQ-16) GPS → radio needs R20 = GPSONLY_MOD; never plug a SuperMini with R20 fitted | Same PCBA BOM (headers fitted) |
| B | `ASELGATE_4021-BV-R01` | Only ESP32-C3 fitted (radio → iGate); NEO-6M header empty | Same PCBA BOM (headers fitted) |

R02 PCBA variants (HW-045, KiCad 10 design variants in the schematic; default = Full-module = release target, user decision). The R01 rows above remain module-fitting choices on the Full-module board.

| R02 variant (KiCad) | Fitted | DNP | Outputs |
| :--- | :--- | :--- | :--- |
| Full-module (default) | J2/J3/J4 sockets (+ M1/M2 user-supplied); OLED block J8, R23/R24, C28/C29 (+ M4 user-supplied) | U3-U6, J6, J7, D7, D8, SW1/SW2, C18-C27, R9-R22 | Release (R02) |
| ESP_ASM | U3 ESP32-C3-MINI-1, J6 USB-C, U4, U5/D7 LDO path, SW1/SW2, C18-C22, R9-R16, D8; J4 socket; OLED block (J8, R23/R24, C28/C29, M4) | J2/J3, U6 block (C23-C27, R17-R19, R22, L2, J7), R20, R21 | On request |
| GPS_ASM | U6 ATGM336H, J7 u.FL, L2, R17-R19, R22, C23/C24/C27; J2/J3 sockets; OLED block (J8, R23/R24, C28/C29, M4) | J4, U3/U4/U5 block (J6, D7, D8, SW1/SW2, C18-C22, R9-R16), R20, R21 | On request |
| ALL_ASM | U3 block (incl. D8) + U6 block (incl. R22) + OLED block (J8, R23/R24, C28/C29, M4) | J2/J3/J4, R20, R21 | On request |
| GPSONLY_MOD (HW-048) | J4 socket (GY-NEO6MV2), **R20** GPS → radio bypass | J2/J3, U3 block (incl. D8), U6 block (incl. R22), R21, OLED block (J8, R23/R24, C28/C29, M4) | On request |
| GPSONLY_ASM (HW-048) | U6 block (incl. R22), **R20** | J2/J3, J4, U3 block (incl. D8), R21, OLED block (J8, R23/R24, C28/C29, M4) | On request |

C25/C26 (RF pi shunts) and R21 (MAX-M10S VCC_IO) are DNP in every variant; R20 is DNP in every variant with an ESP32 (fitted only in GPSONLY_*). Full-module without a plugged SuperMini sends no GPS data to the radio unless R20 is fitted by hand (REQ-16). Never fit both options of one function (one driver per net). The U3 block includes D8; the U6 block includes R22. OLED block (HW-052, REQ-17): J8 socket, R23/R24 4.7k I2C pull-ups, C28/C29 and the user-supplied M4 display are fitted in every variant with an ESP32 (Full-module, ESP_ASM, GPS_ASM, ALL_ASM) and DNP in GPSONLY_MOD / GPSONLY_ASM.

R03 PCBA variants (HW-073, REQ-19; KiCad 10 design variants; **default = Full-assembled = release target**). ALL_ASM is the new default (no separate variant); the R02 default Full-module is now the variant FULL_MOD. The isolation parts follow their block (R25-R31 with U3, FB1 / R32 / R33 with U6).

| R03 variant (KiCad) | Fitted | DNP | Outputs |
| :--- | :--- | :--- | :--- |
| Full-assembled (default) | **J2/J3/J4 sockets (HW-074, REQ-20)**, U3 block (U3, J6, U4, U5, D7, D8, SW1/SW2, C18-C22, R9-R16, **R25-R31**), U6 block (U6, J7, L2, C23/C24/C27, R17-R19, R22, **FB1, R32, R33**; M3 / W1 user-supplied BOM lines) | M1/M2, R20, R21, C25/C26 | Release (R03) |
| FULL_MOD | J2/J3/J4 sockets (+ M1/M2 user-supplied) | U3 block, U6 block, R20, R21, C25/C26, M3/W1 | On request |
| ESP_ASM | U3 block; J4 socket | J2/J3, U6 block, R20, R21, C25/C26 | On request |
| GPS_ASM | U6 block; J2/J3 sockets | J4, U3 block, R20, R21, C25/C26 | On request |
| GPSONLY_MOD | J4 socket, **R20** | J2/J3, U3 block, U6 block, R21, C25/C26 | On request |
| GPSONLY_ASM | U6 block, **R20** | J2/J3, J4, U3 block, R21, C25/C26 | On request |

Hand conversion of a Full-assembled board (REQ-20 / REQ-21): remove R25-R31 before fitting J2/J3 sockets + a SuperMini; remove FB1 / R32 / R33 before fitting J4 + a GY-NEO6MV2. Never plug a module while its block's isolation parts are fitted (two drivers on the shared nets).

Decision 2026-11-30 (user + friend): single PCB with variants instead of two boards, because the radio has one DB15 option port and one MAX3232 has two channels. Each circuit path must work with the other module absent (no floating inputs: MAX3232 T1IN needs a pull-up when NEO-6M is not fitted).

## Planned for R02 (not in R01)

Decided 2026-11-30 (user + Manager): R01 stays module-only (sockets) to test the concept cheaply; the options below are designed in R02 using R01 bring-up results (Wi-Fi range with the antenna over the board, GPS C/N0 near the buck, 3V3 ripple, enclosure size).

| ID | R02 item | Notes |
| :--- | :--- | :--- |
| R02-01 | ESP32 assembled option: ESP32-C3-MINI-1 (JLC) + USB-C + BOOT/RESET, alongside the SuperMini sockets (fit one or the other, new variants) | Antenna at board edge; dual-supply (USB vs radio) protection |
| R02-02 | GPS assembled option: SMD GNSS module (e.g. ATGM336H / NEO-M8N class) + antenna connector (u.FL/SMA) + 50 ohm line + backup supply, alongside the GY-NEO6MV2 socket | RF rules (section 05, RF-B), keep away from the buck |
| R02-03 | Optional DB15 tab / direct mount to the radio rear | Needs radio rear-panel measurements |

## Open issues

| ID | Open issue | Next step |
| :--- | :--- | :--- |
| OPEN-02 / F-206 / HW002-F06 | Module geometry from user-supplied SnapEDA footprints (2026-11-30, `Hardware-Library/datasheets/local-cache/snapeda/`, CC BY-SA, not committed). **ESP32-C3 SuperMini TH:** rows 15.24 mm apart, 8 pins at 2.54; top view USB-C up: LEFT row pin1..8 = IO5, IO6, IO7, IO8, IO9, IO10, IO20, IO21; RIGHT row top→bottom = 5V, GND, 3V3, IO4, IO3, IO2, IO1, IO0 (matches our J3/J2); board 18.0 × 22.7 mm, USB-C block 9 mm wide protruding 1.3 mm; **pin block NOT centred**: first pin 1.45 mm from the USB end, last pin 3.47 mm from the antenna end. **GY-NEO6MV2 (ZC323200):** board 26.08 × 35.6 mm, max height 12.3 mm, 1×4 header VCC, RX, TX, GND (pin1 VCC) 1.66 mm from one short edge, pins x −4.17…+3.45 vs board x −13.14…+12.94, 4× Ø3.2 holes near the corners. Cross-check 2026-11-30 with the user's research package (`Hardware-Library/datasheets/local-cache/module-research/`, local only): SuperMini official datasheet drawing 18.00 × 22.52 mm, rows 15.24 mm, same pin order (matches); USB-C protrudes ~1.5–1.8 mm (SnapEDA 1.3). GY-NEO6MV2 sources disagree (SnapEDA 26.08 × 35.6 with header 1.66 mm from the short edge; Open Impulse 25 × 35; ADEM 2.20 mm) — clone-dependent, measure the bought part. Remaining: confirm on the bought parts; STEP 3D models still missing (user sent a SolidWorks .SLDPRT for the SuperMini — needs STEP export) | Update J2/J3/J4 footprints/outlines/keep-out and re-place after the current PCB review |
| F-303 / HW002-F05 | F1 (XFCN BLX-A) and J1 (XUNPU DA-15) footprints not checked against manufacturer drawings (drawings unreadable) | User shares LCSC datasheets (C41371862, C19077347) or measures parts — **blocks layout** (G0.5 approved with this open) |
| F-502 | J1 pin-1 orientation: XUNPU drawing has no pin numbers; footprint follows KiCad stock male DA-15 numbering (Manager check: male face view pin 1 is left on the wide row, consistent) | Before PCB order: on the bought connector check pin-1 mark and continuity of pins 1, 2, 7, 15 to pads; PCB review compares with KiCad stock |
| F-503 / HW011-F03 | F1 EATS holder pin section not dimensioned (drill 1.5 mm assumed); catalog status to "pitch/body verified, pin section pending" | Check on received holder before G1 |
| F-501 / HW011-F01 / F-504 | SuperMini outline 22.52 mm unverified; J2/J3 are two footprints — J3 must be exactly 15.24 mm left of J2 pin 1, same Y, locked | Layout: place/lock pair; PCB review checks; measure modules (OPEN-02) |
| HW005-F02 | L1 and F1 alternates not verified drop-in (DFM-14) | Verify or mark "no alternate" — before G1 |
| SCH-14 (v1.57) | Title block "Checked by" = "TA2DOU - Dogu" (never "AI", user 2026-11-30); adopt compact v1.57 title block (100 × 25 mm) keeping the DOU logo | Next schematic touch (with layout prep), then delta re-review |

Accepted review findings (Manager, 2026-11-30, Hobby profile): [F-202/HW002-F09 and F-203 obsolete since HW-027: LM2596/100 uH replaced by LMR51420/3.3 uH Isat 6 A] (historical: user chose GR, indoor use); F-205/HW002-F08 USB + DB15 dual supply handled by note and silkscreen warning; F-209 NEO-6M RX left open. Bring-up checks: 3V3 ripple (scope), start-up waveform.
