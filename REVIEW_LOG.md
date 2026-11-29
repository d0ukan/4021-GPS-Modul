# Review Log

Independent review records created by the Reviewer. The Designer resolves each finding. Close only with real evidence.

In multi-PCB projects, give the board ID or the inter-board/external interface ID in the location field. Add the relevant evidence for shared assembly and connector fit checks.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |

Severity: CRITICAL / MAJOR / MINOR / INFO · Status: OPEN / FIXED / VERIFIED / ACCEPTED (only for a valid, approved exception).

## Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |

Result: PASS / REWORK / BLOCKED. The Reviewer verifies findings and results; the Manager records them in the workflow state. Open critical or major findings block the transition.

## HW-002 Schematic review #1 (R01, b695385)

Reviewer #1 of 2 (depth High). Scope: schematic only, `Hardware/*.kicad_sch` at commit b695385 (working tree of `Hardware/` unchanged vs b695385). Requirements baseline found during the review: working-copy `Project-README.md` / `workflow-state.json` now record G0 = REQ-2 incl. REQ-11 (added after the schematic was drawn); REQ-01..10 checked against REQ-1 content, REQ-11 checked for coverage only.

Checks run: `kicad-cli sch erc --severity-all` (0 errors / 0 warnings; project ignores "footprint vs filter" and "single global label"); `kicad-cli sch export netlist` parsed net by net (all nets below match drawing p1..p4); radio manual PDF p.30 (1-6) text extracted; draft `Proje Taslak-AselGate-v4.pdf` p.1-3 compared; LCSC pages for C354636, C2927909, C2836437, C13482, C11317, C19631822, C19077347, C42431840; TI LM2596 SNVS124G (output-cap ESR window, 82-820 uF guidance). Not checked: stock quantities (LCSC pages did not show stock), alternate J4 socket C54876726 gender, SuperMini/GY-NEO6MV2 mechanical dimensions (OPEN-02), LM2596 3.3 V inductor nomograph value (TI PDF not reachable).

Verified OK: DB15 J1.1 GND, J1.2 VIN_RAW -> F1 -> D1 -> VIN, J1.7 radio "RS232 Tx (+5/-12 V)" -> U2.13 R1IN, U2.14 T1OUT -> J1.15 radio "RS232 Rx"; shell to GND. U1 TO-263-5 pins 1 VIN / 2 OUT / 3 GND (tab) / 4 FB->+3V3 / 5 ON/OFF->GND. SP3232E TSSOP-16 pin numbers 1..16 correct, C6-C9 = 100 nF (3.0-3.6 V table), C10 at pin 16, T2IN->GND. Variants: B (no GPS) R2 10k holds T1IN high -> radio idle mark; A (no ESP) R1OUT drives only D6. LED sinks (0.6 mA) within NEO-6M / R1OUT VOL drive. ESP32-C3 GPIO5 not a strap; GPIO2/8/9 left to module. TVS SMAJ18A 18 V standoff > 15 V, 29.2 V clamp < 35 V C1 / 40 V LM2596. L1 CKCS6045 47 uH Isat 1.6 A / DCR 0.2 ohm vs 0.7 A peak. Thermal at 15 V < 0.3 W. Module pin order J2/J3/J4 matches draft p.2 drawing. BOM: all fitted parts have Lifecycle/Stock/Checked + alternate; MAX3232ECPWR alt TSSOP-16 drop-in.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW002-F01 | MAJOR | SCH R01 b695385 / sheet 3 U2 ch.2, J2/J3 | Current approved baseline REQ-2 contains REQ-11 (2nd RS232 port: GPIO6 -> T2IN -> T2OUT -> J5, J5 -> R2IN -> R2OUT -> GPIO7, J5 1x3 header, T2IN pull-up). Netlist: U2.10 T2IN = GND, U2.7/8/9 no-connect, J3.2 IO6 / J3.3 IO7 no-connect, no J5. Revision history still "G0 REQ-1". | Implement REQ-11; T2IN pull-up (10k to 3V3) needed in all variants since GPIO6 is high-Z at reset/boot, not only variant A; add J5 TP or note; update BOM, notes, revision history, PCB notes; re-run ERC. | OPEN |
| HW002-F02 | MINOR | SCH R01 / sheet 2 C3, C4 | KNSCHA RVE 220 uF/16 V ESR 600 mOhm each (LCSC C2927909) = general-purpose, not low-ESR as noted. Ripple ~0.41 App x 0.3 ohm = 0.12 Vpp at 15 V; with LM2596-3.3 +-4 % tolerance worst-case low 3.17-0.06 = 3.11 V < REQ-02 -5 % (3.135 V). Loads (ESP32 3.0 V, NEO-6M 2.7 V, SP3232E 3.0 V) still OK. | Use a low-ESR electrolytic inside TI's ESR window (~0.1-0.2 ohm, e.g. 330 uF low-ESR) or state REQ-02 tolerance excludes ripple; correct the sheet note. | OPEN |
| HW002-F03 | MINOR | SCH R01 / sheet 2 C1 | C1 RVE 100 uF/35 V ripple rating 230 mA (LCSC C2836437); input RMS ~I_out*sqrt(D(1-D)) = 0.20-0.24 A at 0.41-0.5 A load. Thin margin, lifetime at 70 C. | Add 4.7-10 uF/50 V X7R ceramic at U1 VIN (in parallel to C2) or larger/low-ESR C1. | OPEN |
| HW002-F04 | MINOR | SCH R01 / sheet 3 J4 | No local decoupling at GPS socket VCC (J4.1); SCH-04 wants a cap at every supply pin; NEO-6M acquisition current pulses on a ripple-carrying rail. | Add 10 uF + 100 nF at J4.1, drawn next to J4. | OPEN |
| HW002-F05 | MINOR | SCH R01 / F1, J1 footprints | F1 footprint is PTF78 P22.6 placeholder, BOM part BLX-A is P22.3 (designer note); J1 XUNPU offsets unverified. Wrong footprint is assigned in the schematic. | Assign verified BLX-A and XUNPU D-SUB-DR-15PCG-AB footprints from drawings before G0.5. | OPEN |
| HW002-F06 | MINOR | SCH R01 / J2, J3, J4 (REV-16) | Pin order matches draft p.2 and common listings, but exact product, row spacing and mounting not measured (OPEN-02 open). | Close OPEN-02 with the bought module; then fix footprint placement. Blocks G0.5, not the schematic logic. | OPEN |
| HW002-F07 | MINOR | SCH R01 / all sheets title block, sheet 2 | "Checked: Pending (High: 2 independent Reviewers)" text runs past the title-block border (SCH-11/14); D2 TVS drawn with D_Zener symbol; ground symbols without GND text (sheet note only); supply VIN_RAW carried by global label not power symbol (SCH-10). | Shorten comment 4; use TVS symbol; minor cosmetic fixes. | OPEN |
| HW002-F08 | INFO | SCH R01 / J2.3 3V3 back-feed | USB-only operation (sheet note forces radio off) back-feeds board 3V3 via module LDO into LM2596 OUT/FB with VIN = 0 (not specified in datasheet) and loads module LDO with GPS+SP3232+LEDs+ESP (~0.41 A peak vs typ. 0.5 A SuperMini LDO). Both regulators are non-sinking, so parallel operation is low risk. | Verify at bring-up (USB only, both on); keep the note. | OPEN |
| HW002-F09 | INFO | SCH R01 / L1, D1, D2 | L1 Isat 1.6 A < LM2596 switch limit (~3.6 A min): saturation possible at start-up into 440 uF or output short. TVS after D1: negative transients rely on SS34 40 V VRRM. DA15 lib pin 11 named "P111" (cosmetic). | Accept for Hobby profile; check start-up waveform at bring-up. | OPEN |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic review #1 (HW-002) | R01 / b695385 | ERC 0/0, netlist net-by-net, radio manual p.1-6, draft p.1-3, LCSC/TI datasheet data; findings HW002-F01..F09 | REWORK (F01 MAJOR: REQ-11 not implemented). Without REQ-11 the REQ-01..10 logic would be PASS with minors. |

## HW-003 Schematic review #2 (R01, b695385)

Reviewer 2 of 2 (High depth), independent, clean context. Scope: schematic only. Verdict: **PASS** (no CRITICAL/MAJOR; 8 MINOR + 4 INFO to be fixed or accepted by Designer/Manager).

Checks run: kicad-cli 10.0.8 ERC (0 errors, 0 warnings, reproduced); kicad-cli netlist export parsed net by net (all nets compared to the schematic images and Project-README); KiCad stock footprint pad/polarity check (TO-263-5, TSSOP-16, D_SMA, LED_0603, CP_Elec_6.3x7.7, DSUB-15, PTF78); radio manual PDF p.30 pinout; LCSC live data (C19631822, C13482, C2836437, C2927909, C354636, C41371862, C19077347, C173513, C8678, C2718488, C42431840, C3123). Not verified: TI LM2596 / u-blox NEO-6 / SuperMini documents (network failure or no authoritative page); those items rely on reviewer knowledge and are marked.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F-201 | MINOR | SCH R01 / power.kicad_sch C3,C4 + notes | LCSC C2927909: ESR 600 mohm @100 kHz each (0.3 ohm for two), ripple rating 230 mA. Designer's own note computes dI ~0.40 App -> ~0.12 Vpp, but the power tree says "ripple target < 100 mVpp". 0.12 Vpp plus LM2596-3.3 DC tolerance (about +-4 %) can reach ~+5.8 % peak, above the REQ-02 acceptance "3.3 V +-5 %". Electrolytic ESR is deliberate (stability), so the target itself is inconsistent. | Reconcile the numbers (state target 150 mVpp and REQ-02 ripple definition) or add a ripple-reduction option (e.g. DNP LC post-filter / extra ceramic at J2 3V3). Verify on bring-up with scope. | OPEN |
| F-202 | MINOR | SCH R01 / L1 CKCS6045-47uH | LCSC C354636: Isat 1.6 A, Irms 1.2 A. Normal peak ~0.6 A is fine, but the LM2596 switch current limit is several amps (typ ~4.5 A, from knowledge, TI datasheet not fetched) and start-up into 2x220 uF + load hits it, so L1 will saturate at start/short. Not a normal-operation fault. | Either accept and note (hobby), or choose an inductor with Isat >= current limit / larger 47 uH part with same footprint rule. Record decision. | OPEN |
| F-203 | MINOR | SCH R01 / U1 (BOM) | U1 LCSC C19631822 brand "GR" is rated -20..+70 C (LCSC). Requirement is 0..+70 C ambient inside an enclosure next to a radio; IC dissipates ~0.3-0.5 W so case/junction exceeds 70 C at the upper end, no margin. LCSC shows GR LM2596-3.3FW05ARHQ C49443604 (-40..+125 C, stock 2105, TO-263-5) as a wider-range option; TI C7929 is the alternate already listed. | Prefer a -40..+125 C part as primary (verify pinout identical) or record the temperature limitation as user-accepted. | OPEN |
| F-204 | MINOR | SCH R01 / F1 BOM | F1 line is only the holder (C41371862). The fuse cartridge (Xucheng 5F.0500210000R1, C3123: 500 mA, 250 V, I2t 0.676, stock 4360 - verified) appears only in the Notes text, not as its own BOM line / USER-SUPPLIED or PCBA line. LCSC listing does not state fast-blow; schematic says "F". | Add the cartridge as a BOM line (hand-inserted or LCSC order) with MPN/LCSC; confirm fast-blow type. | OPEN |
| F-205 | MINOR | SCH R01 / J2 3V3 + power.kicad_sch note 5 | Dual-supply risk (buck 3V3 tied to SuperMini 3V3 pin) is documented only as a schematic note. Assessment: with USB only, whole board is powered harmlessly (L1/U1 block back-flow); with both, LDO OUT is above/near buck output and its input is at VBUS so no destructive path, but current sharing and USB-host back-power are uncontrolled. Low severity, but a user flashing with radio on is likely. | Add silkscreen warning near J2/USB end (PCB note) and a line in user docs; optionally a DNP series Schottky/0 ohm option on the 3V3 feed to the module (SCH-07). | OPEN |
| F-206 | MINOR | SCH R01 / J2,J3 pin order, OPEN-02 | SuperMini pin order and row spacing unverified (no authoritative source reached). Symbol order (J2: 5V,GND,3V3,IO4..IO0; J3: IO5..IO10,IO20,IO21, both from USB end) matches the common layout by reviewer knowledge only. A wrong 5V/3V3 order would be destructive. REV-16 cannot be closed. | Close OPEN-02 with the bought module photo/measurements before G0.5; fix footprint row spacing then. | OPEN |
| F-207 | MINOR | SCH R01 / BOM alternates (DFM-14) | J1 alternate Amphenol D15P33E4GV00LF is not a verified drop-in (notes admit footprint may differ); F1 alternate JFH-BLX-A footprint not verified. | Verify drop-in or mark "no drop-in alternate" in BOM. | OPEN |
| F-208 | MINOR | SCH R01 / SCH-02 | Datasheet field filled only for U1 and U2; 38 other parts empty; no verified-source records in Hardware-Library/catalog for LM2596, SP3232E, SS34, SMAJ18A, LED, sockets. | Fill Datasheet fields and add catalog records (MPN, page, revision). | OPEN |
| F-209 | INFO | J4 pin 2 (NEO-6M RX) | Module RX left unconnected (REQ-04). NEO-6 RXD is normally internally biased and harmless; not guaranteed here. | Optional DNP 10k pull-up to 3V3 (SCH-07). | OPEN |
| F-210 | INFO | LEDs D4-D6 | 0.6 mA per LED through 2.2k: red 0603 is visible but dim. Load on GPS_TX/ESP_RX is far below the 10 mA I/O limit (NEO-6 absolute max from third-party copy; Vol/Voh table not retrieved). | None, or 1k if brighter wanted. | OPEN |
| F-211 | INFO | Project ERC settings | ERC ignores "global label only appears once" and "four connection points". Net-by-net netlist review found no mislabel; RADIO_TX_232/RX_232/VIN_RAW each appear twice. | None. | OPEN |
| F-212 | INFO | BOM Basic/Extended | JLC Basic/Extended and stock claims could only be partially confirmed (LCSC stock verified for 12 parts; Basic/Extended flag not exposed). Stock all >> 5 pcs. | Re-check at release. | OPEN |

Requirement coverage: REQ-01..REQ-09 implemented in schematic (REQ-10 layout stage). DB15 mapping matches manual p.30 (1 GND, 2 SW 13.2 V, 7 radio TX -> R1IN, 15 radio RX <- T1OUT); other pins NC. SP3232E pinout, 0.1 uF charge-pump caps (3.0-3.6 V), T2IN to GND / R2IN, R2OUT, T2OUT open verified. Variants: A (ESP absent): R1OUT drives only D6/TP7, no floating input; B (NEO absent): R2 10k holds T1IN high (radio idle mark), D5 sees no current; Full OK. No strapping pin (GPIO2/8/9) is used. LM2596S-3.3 pins 1 VIN, 2 OUT, 3 GND/tab, 4 FB->3V3, 5 ON/OFF->GND consistent with footprint; D1/D2/D3/LED/electrolytic polarities match KiCad pad 1 = K / +. Thermal estimate at 14.6 V, 0.41 A peak: ~0.5 W total loss, IC portion ~0.3 W, acceptable with >=2 cm2 copper. Fuse I2t 0.676 A2s vs inrush ~0.02 A2s OK. TVS 18 V standoff / 29.2 V clamp vs LM2596 40 V OK.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic review #2 (HW-003) | R01 / b695385 | ERC 0/0, netlist net-by-net, radio manual p.30, LCSC data, footprint pad check; findings F-201..F-212 | PASS (no CRITICAL/MAJOR) |

## HW-005 Delta re-review #1 (R01, HW-004)

Reviewer #1, delta scope only (Designer rework HW-004, working tree uncommitted, base b695385). Compared by netlist, not UUID.

Checks run: `kicad-cli sch erc --severity-all` -> 0 errors / 0 warnings (same 4 project-ignored checks); `kicad-cli sch export netlist` parsed and diffed net by net against the b695385 netlist; PNG p2..p4 and `Review/R01/4021-R01_BOM-draft.csv` read; LCSC data: C354637 (CKCS6045-100uH/M: Isat 0.95 A, Irated 0.8 A, DCR 433 mOhm), C5155344 (FZ220UF10V90RV0151: 220 uF/10 V, ESR 360 mOhm @100 kHz, 280 mA), C264055 (EEEFKA331XSP 330 uF/10 V, 340 mOhm, D6.3), C41371862 (BLX-A-B: only P = 22.3 mm stated, pin/hole size not stated); project footprint `Hardware/4021-R01.pretty/Fuseholder_5x20mm_BLX-A_P22.30mm.kicad_mod` pads 1 (0,0) / 2 (22.3,0), 3.0 mm pad, 1.5 mm drill.

Delta verified:
- REQ-11 nets: ESP_TX2 = J3.2 IO6 + R5.2 + U2.10 T2IN (R5 10k to +3V3); RS232_TX2 = U2.7 T2OUT + J5.1; RS232_RX2 = J5.2 + U2.8 R2IN; ESP_RX2 = U2.9 R2OUT + J3.3 IO7; J5.3 = GND. GPIO6/7 are not strapping pins. Variant A: R5 holds T2IN -> port 2 idles at mark; R2OUT unloaded. Variant B: unchanged.
- L1 100 uH: D = 0.25-0.26 at 15 V, dI = (15-1.1-3.3) x 0.26 / (100 uH x 150 kHz) = 0.19 App (0.24 App at L -20 %). Peak = 0.41 + 0.12 = 0.53 A at design peak load, 0.62 A at REQ-02 max 0.5 A with L -20 %; Isat 0.95 A -> margin >= 1.5x; Irated 0.8 A > 0.5 A; copper loss 0.11 W. Saturation only in start-up/short (current-limit) transients, accepted (note 6).
- C3//C4: 0.36/2 = 0.18 ohm (~0.27 ohm at 0 C); ripple 0.19 x 0.18 = 34 mVpp; worst case 3.168 - 0.017 = 3.151 V >= 3.135 V (REQ-02). ESR stays in the low-ESR-electrolytic range TI recommends (82-820 uF, upper and lower ESR limit, no polymer/ceramic-only) -> stability OK. The exact "0.05-0.2 ohm" figure in the sheet note was not found by me in SNVS124G text; treat as approximate.
- C15 10 uF/50 V X5R (CL31A106KBHNNNE) at VIN carries input RMS ripple (~0.2 A) instead of C1; ~4-6 uF effective at 15 V. Hot-plug ringing is damped by C1 ESR and clamped by D2 (29.2 V < 35/40/50 V).
- C13 10 uF + C14 100 nF on J4.1 VCC drawn next to J4.
- D2 now TVS symbol (pins A1/A2); D2.1 on VIN = SMA pad 1 = cathode -> polarity correct.
- VIN_RAW is now a power symbol with PWR_FLAG on sheet 4; title block comment 4 shortened ("See REVIEW_LOG.md"), no overflow.
- FC1 fuse cartridge added as separate DNP/hand-inserted BOM line; BOM quantities match netlist (100 nF x9, 10 uF x2, 10k x2, J5 C49257).

Status of HW-002 findings:

| Finding ID | New status | Evidence |
| :--- | :--- | :--- |
| HW002-F01 | VERIFIED | REQ-11 nets above; R5 pull-up all variants. |
| HW002-F02 | VERIFIED | 0.18 ohm, 34 mVpp, worst 3.151 V. |
| HW002-F03 | VERIFIED | C15 10 uF/50 V ceramic at U1 VIN. |
| HW002-F04 | VERIFIED | C13/C14 at J4.1. |
| HW002-F05 | OPEN (pre-G0.5) | F1 pitch 22.3 mm matches LCSC; pad/drill and outline still from PTF78, not XFCN drawing (footprint descr says UNVERIFIED). J1 still KiCad generic, XUNPU offsets unverified. |
| HW002-F06 | OPEN (pre-G0.5) | OPEN-02 still open. |
| HW002-F07 | VERIFIED (residual INFO) | VIN_RAW power symbol, TVS symbol, title block fixed; unlabelled GND symbols kept with sheet note. |
| HW002-F08 | ACCEPTED per sheet note (F-205) | Manager to confirm user acceptance is recorded. |
| HW002-F09 | ACCEPTED per sheet note 6 | Same; DA15 "P111" pin name cosmetic. |

New findings:

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW005-F01 | INFO | SCH R01 HW-004 / sheet 3 J3.2-3 to U2.9-10 | ESP_TX2 / ESP_RX2 join J3 and U2 by local labels only, while ESP_RX is wired (SCH-09 prefers wires inside a sheet). Connectivity correct per netlist. | Optional: draw wires like ESP_RX. | OPEN |
| HW005-F02 | MINOR | BOM / L1, F1 alternates (DFM-14) | L1 alt SWPA6045S101MT marked "drop-in likely ... verify"; F1 alt JFH-BLX-A "not drop-in verified". Alternates not yet confirmed footprint-compatible. | Verify against drawings before G1 or mark "no alternate". | OPEN |
| HW005-F03 | INFO | Sheet 2 D2 | Bidirectional-style TVS symbol (A1/A2) for unidirectional SMAJ18A; cathode not visible in drawing. Polarity correct via SMA pad 1. | Optional: unidirectional TVS symbol or "K = VIN" note. | OPEN |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta re-review #1 (HW-005) | R01 / HW-004 working tree (uncommitted) | ERC 0/0, netlist diff vs b695385, PNG p2-p4, BOM draft, LCSC C354637/C5155344/C264055/C41371862, fuse footprint pads | PASS (no CRITICAL/MAJOR; open MINOR HW002-F05/F06 gate G0.5, HW005-F02 gates G1). Design must be committed before the PASS is recorded. |

## HW-006 Delta re-review #2 (R01, HW-004)

Reviewer 2 of 2 (High), working tree after Designer rework HW-004 (REQ-11, requirements REQ-2), uncommitted. Compared by netlist, not UUID. Verdict: **PASS** (no CRITICAL/MAJOR). Earlier #2 findings F-201..F-212 re-checked below.

Checks run: kicad-cli 10.0.8 ERC on the working tree (0 errors, 0 warnings; ignored-check list unchanged); fresh kicad-cli netlist parsed net by net; regenerated PNG sheets p2/p3/p4 read; BOM draft read line by line (reference counts: C2,C5-C10,C12,C14 = 9; C11,C13 = 2; R1,R3,R4 = 3; R2,R5 = 2 all match netlist); LCSC live data for C354637, C5155344, C13585, C49257, C264055, C7929; calculations for L1 and ripple; TI LM2596 datasheet text by web search summary only (document not fully readable, so numeric window not confirmed).

Delta evidence:
- Power: L1 100 uH C354637 (LCSC: Isat 0.95 A, Irms 0.8 A, DCR 0.433 ohm). dI = (14.6-3.3)x0.252/(150k x 100u) = 0.19 App; peak = 0.41 + 0.095 = ~0.50 A (<0.95 A, 1.9x; < Irms 0.8 A); at 11 V dI is smaller. C3/C4 C5155344: 360 mohm @100 kHz each, 220 uF 10 V (3.3 V rail, 3x derating), 0.18 ohm combined, ripple 0.19 A x 0.18 = ~34 mVpp (excludes ESL spike). With +-4 % DC tolerance worst case 3.151..3.449 V, inside REQ-02 +-5 % (3.135..3.465 V). C15 10 uF 50 V 1206 X5R (C13585, stock 115k) added at VIN with C2, correct net (VIN). D2 symbol is stock Diode:SMAJ18A, pin 1 (bar) = cathode = VIN, matches footprint pad 1 = K; polarity OK.
- Sheet 3: ESP_TX2 (J3.2 IO6) - R5 10k to 3V3 - U2.10 T2IN; U2.7 T2OUT -> RS232_TX2 -> J5.1; J5.2 -> RS232_RX2 -> U2.8 R2IN; U2.9 R2OUT -> ESP_RX2 -> J3.3 IO7; J5.3 GND. T2IN GND tie removed. IO6/IO7 are not strapping pins. C13 10 uF + C14 100 nF at J4 VCC/GND. Sheet 4: J5 1x3 header, VIN_RAW now a power symbol with PWR_FLAG, J1 mapping unchanged (1 GND, 2 VIN_RAW, 7 RADIO_TX_232, 15 RADIO_RX_232).
- REQ-11 variants: Full OK. A (ESP absent): R5 holds T2IN high, T2OUT idles at RS232 mark, R2OUT drives only the empty J3.3 (no load), R2IN internal ~5k pull-down keeps R2OUT high with J5 open: no floating input. B (NEO absent): channel 1 unchanged (R2 holds T1IN), channel 2 works with ESP. At ESP reset/boot GPIO6 is high-Z, R5 keeps idle mark.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F-201 | MINOR | power C3/C4 | Ripple now calculated 34 mVpp, total worst case inside +-5 %; ESR 0.18 ohm. Caveat: ESL/hot-loop spike not in the calc. | Scope check at bring-up (REQ-02). | VERIFIED (calc); bring-up pending |
| F-202 | MINOR | L1 C354637 | Isat 0.95 A (lower than before). Normal peak 0.50 A (1.9x). Start-up/short saturation (LM2596 current limit is several amps) now occurs at a lower current; Designer accepted for Hobby (note 6, BOM). Requires Manager/user record of the acceptance. | Record acceptance in Project-README decisions; re-check start-up on first board (input current, no fuse blow). | ACCEPTED (pending record) |
| F-203 | MINOR | U1 | GR part -20..+70 C kept as primary (BOM), TI C7929 (-40..+125 C, stock 652) alternate; note says user accepted. I cannot see the user decision itself. | Manager to record the user decision. | ACCEPTED (pending record) |
| F-204 | MINOR | F1/FC1 | FC1 (C3123) now a schematic part and BOM line, hand-inserted, DNP for PCBA. LCSC still does not state fast-blow type (I2t 0.676, 500 mA, 250 V). | None required; optionally confirm type. | FIXED |
| F-205 | MINOR | dual supply | Power note 7 + silkscreen warning in PCB notes. | Silkscreen must be done at layout (check in PCB review). | FIXED (schematic); PCB check pending |
| F-206 | MINOR | J2/J3 order, OPEN-02 | Still unverified; README lists OPEN-02 open. Now also covers IO6/IO7 on J3 pins 2/3. | Close with measured module before G0.5. | OPEN (gate to layout) |
| F-207 | MINOR | BOM alternates | Alt_DropIn column added; J1/F1 honestly marked "not drop-in verified"; C3/C4 alt Panasonic C264055 (330 uF, 6.3x8 mm) is acceptable; L1 alt Sunlord C60633 not verifiable (LCSC returned no data) and marked "verify". | Verify J1, F1, L1 alternate footprints at layout. | ACCEPTED (documented) |
| F-208 | MINOR | SCH-02 | Datasheet fields now filled on all real parts (only TPs/holes empty). Hardware-Library/catalog/components.csv still has only its header. | Add catalog records or state that catalog is not used. | PARTLY FIXED |
| F-209..F-212 | INFO | various | F-209 accepted in note 2; F-210 unchanged; F-211 unchanged (ERC settings same, labels re-verified in new netlist: RS232_TX2/RX2, VIN_RAW pairs OK); F-212 stock re-verified for changed parts (C354637 1550, C5155344 9490, C13585 115k, C49257 381k). | None. | VERIFIED / ACCEPTED |
| F-301 | INFO | power note 5 | "ESR window ~0.05-0.2 ohm (TI SNVS124G)": the datasheet text I could reach gives only a qualitative two-sided limit (too low = oscillation, high = ripple; TI test circuit used 50 mohm with 220 uF; ESR rises about 3x at -25 C). 0.18 ohm is in the normal range for this part class; the quoted numeric window is unconfirmed. | Rephrase the note or cite the exact table. | OPEN |
| F-302 | INFO | J5 | Pin labels TX/RX are from the board side (1 TX out, 2 RX in, 3 GND); a PC adapter needs TX-to-RX crossover. J5 BOM MPN text (2.54-1*3PPin) differs slightly from LCSC title (2.54-1*3P, C49257); stock OK. | Add a silkscreen/user note; align MPN text. | OPEN |
| F-303 | MINOR | F1 footprint | Project footprint 4021-R01:Fuseholder_5x20mm_BLX-A_P22.30mm: pitch 22.3 mm matches LCSC attribute; pad/drill (3.0/1.5) and outline are borrowed from PTF78, XFCN drawing unreadable. Same BLOCKED status for J1 drawing. | Verify against drawing or physical part before layout/G0.5; add to PCB review gate. | OPEN (gate to layout) |

Result summary: no new design errors in the changed areas; REQ-11 behaves safely in all three variants.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta re-review #2 (HW-006) | R01 / HW-004 working tree | ERC 0/0, netlist net-by-net, L1/C3/C4/C15 calcs and LCSC data, REQ-11 variant analysis, BOM draft check; F-201..F-212 status and F-301..F-303 | PASS (no CRITICAL/MAJOR) |

## HW-009 Delta re-review #2 (R01, HW-007)

Reviewer 2 of 2 (High), working tree after Designer update HW-007 (project renamed ASELGATE_4021-R01, G0.5 inputs, CHASSIS_GND, title block, logo), uncommitted, compared with a28a313 by netlist. Verdict: **PASS** (no CRITICAL/MAJOR).

Checks run: kicad-cli 10.0.8 ERC on ASELGATE_4021-R01.kicad_sch (0 errors, 0 warnings, ignore list unchanged); netlists exported from a28a313 (git archive, old project) and from the working tree, then diffed programmatically (components, values, footprints, all fields, all nets by pin set); regenerated sheets p1 and p4 viewed (title block, logo, CHASSIS_GND); logo footprint polygons rasterised at 200 px/mm and measured; BOM draft read (25 lines, 26 rows with header); LCSC data for C21189; `projectctl.py check-layout` run read-only.

Netlist delta (complete): only change in connectivity is the split of old GND: new net CHASSIS_GND = {J1.SH, H1.1, H2.1, H3.1, H4.1, R6.1}; GND lost J1.SH and gained R6.2. New part R6 (0R 0603, C21189). No other net, value or LCSC/MPN field changed. Footprint changes: H1-H4 now MountingHole_3.2mm_M3_Pad_Via (pad 1 PTH, matches netlist pin "1"); F1 footprint library prefix renamed to ASELGATE_4021-R01 (same footprint); J5 MPN text aligned to LCSC "2.54-1*3P". CHASSIS_GND has a power symbol and PWR_FLAG; ERC clean. Single bond GND-CHASSIS_GND via R6 matches the G0.5 record; J1 pin 1 (radio GND) stays on GND, shell/mount holes isolated except through R6.

Other checks:
- R6: LCSC C21189 UNI-ROYAL 0603WAF0000T5E, 0 ohm 100 mW, stock 4.4M, alternate C95177 listed; BOM line complete (Basic).
- Title block: code ASELGATE_4021, designer "TA2DOU - Dogu", logo sits at the top right of the title block, no overlap with title or fields on p1 and p4. Sheet 1 text, variants (ASELGATE_4021-AV-R01 / -BV-R01), revision history updated; fp/sym lib tables point to the new names; no stale "4021-R01" library references remain.
- Logo footprint DOU-02_Logo_6.0x2.2mm: 3 filled F.SilkS polygons, attr board_only + exclude_from_bom + exclude_from_pos_files, no pads. Rendered result is a filled plate with cut-out letters. Measured: smallest silk web ~0.21 mm (corner/tip region), unprinted letter gaps 0.31 mm, letter height ~1.3 mm - all above JLC silkscreen limits (about 0.15 mm line, 1 mm text height). The plate polygon reaches the letter cut-outs through zero-width slits.
- F-301 fixed (power note now states TI gives only a qualitative ESR limit); F-302 fixed (null-modem note on sheet 4, MPN aligned). HW005-F03: its text is not available to me (other reviewer's section not read), so I did not assess it.
- Earlier F-201..F-212 status unchanged from HW-006 (netlist unchanged there).

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F-401 | MINOR | sheet 4 (connector), CHASSIS_GND symbol near J1 | The text "CHASSIS_GND" of the power symbol at J1.SH touches/overlaps the symbol circle in the exported p4 PNG (SCH-11 readable text). | Move the symbol value field. | OPEN |
| F-402 | MINOR | process / README open items | Project-README still lists OPEN-02/F-206 (module pin order, row spacing, outline) and F-303 (F1 and J1 footprints vs drawings) as "before G0.5", while G0.5 is recorded approved. Footprints for J2/J3/J4, F1, J1 cannot be finalised for layout until closed. | Manager to record an explicit decision (measure modules / drawings now, or user-approved risk) before layout starts. | OPEN |
| F-403 | INFO | logo footprint | Zero-width slits in the solid polygon are fine in KiCad but could leave hairline gaps in Gerber processing. | Check the silk Gerber in a viewer / JLC preview at the CAM step. | OPEN |
| F-404 | INFO | gate state | `check-layout` is BLOCKED because the design files changed after a28a313 (expected); reviews must be recorded against the new revision. | Manager records both schematic reviews after commit. | OPEN |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta re-review #2 (HW-009) | R01 / HW-007 working tree | ERC 0/0, netlist diff vs a28a313 (only CHASSIS_GND split + R6), logo measurement, title block, BOM; F-401..F-404 | PASS (no CRITICAL/MAJOR) |

## HW-008 Delta re-review #1 (R01, HW-007)

Reviewer #1, delta scope only (Designer update HW-007, working tree uncommitted, base a28a313; project renamed to `Hardware/ASELGATE_4021-R01.*`).

Checks run: `kicad-cli sch erc --severity-all` on `ASELGATE_4021-R01.kicad_sch` -> 0 errors / 0 warnings (same 4 project-ignored checks); netlist of a28a313 (from `git archive`) and of the working tree exported with kicad-cli and compared component by component and net by net (node sets); PNG p1 and p4 (`Review/R01/ASELGATE_4021-R01_SCH-*`), BOM draft `Review/R01/ASELGATE_4021-R01_BOM-draft.csv`; logo footprint polygon coordinates measured; LCSC C21189 (UNI-ROYAL 0603WAF0000T5E, 0 ohm 0603) and C49257 (BOOMELE 2.54-1*3P, 1x3 male header).

Netlist delta vs a28a313 (complete list; nothing else changed):
- New net CHASSIS_GND = J1.SH + H1.1..H4.1 + R6.1; J1.SH removed from GND; GND gains R6.2. PWR_FLAG on CHASSIS_GND.
- New R6 0R 0603 (C21189, Basic, alt C95177): single bond GND-CHASSIS_GND drawn at J1, note "removable". Matches G0.5 (ring, M3 holes and J1 shell on CHASSIS_GND, one 0 ohm bond next to J1).
- H1-H4 footprint MountingHole_3.2mm_M3 -> MountingHole_3.2mm_M3_Pad_Via (plated, symbol MountingHole_Pad) per G0.5.
- Library nickname 4021-R01 -> ASELGATE_4021-R01 (F1 footprint, FC1/J2/J3/J4/M1/M2 symbols); J5 MPN text "2.54-1*3PPin" -> "2.54-1*3P" (now equals LCSC C49257).
- All other components, values, footprints, fields and nets identical.

Other checks:
- Title block: code ASELGATE_4021, designer "TA2DOU - Dogu", checked "See REVIEW_LOG.md", sheet x/4 on all sheets; DOU bitmap (wks) sits in the top-right of the title row, no overlap with title text or borders (p1, p4).
- Logo footprint `DOU-02_Logo_6.0x2.2mm`: F.SilkS filled plate 6.00 x 2.20 mm with cut-out letters, attr board_only/exclude_from_bom/pos. Measured: thinnest silk web 0.20 mm (D-O gap x -1.133..-0.933) and 0.233 mm (O-U); letter strokes (silk-free) 0.333 mm; letter height 1.33 mm; outer webs >= 0.43 mm. JLC silkscreen min line width ~0.15 mm and min character height ~1.0 mm -> OK. Cosmetic: top-left plate corner is a straight chamfer (closing segment), other 3 corners rounded. Logo is a board-only footprint, not in the schematic netlist: must be placed directly in the PCB (PCB review item).
- Notes: power note 3 now states "pin 1 = K on VIN" (closes HW005-F03); power note 5 replaces the unverified "0.05-0.2 ohm" citation with the qualitative TI statement; connector note 5 / J5 text adds the null-modem hint (F-302). Note content is consistent with the netlist.
- BOM: R6 line added, quantities match netlist (49 schematic refs incl. TP/H, BOM groups consistent), all fitted lines Active with stock and 2026-11-30 check date.

Status of earlier findings: HW002-F05 OPEN (F1 pad/drill still not from XFCN drawing, J1 generic footprint - pre-PCB placement), HW002-F06 OPEN (OPEN-02), HW005-F01 OPEN INFO (labels ESP_TX2/RX2), HW005-F02 OPEN MINOR (L1/F1 alternates, before G1), HW005-F03 VERIFIED (note added).

New findings:

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW008-F01 | INFO | SCH R01 HW-007 / sheet 4 R6 | Radio option-port pin 1 (GND) and the DB15 shell are normally bonded inside the radio, so removing R6 does not isolate CHASSIS_GND from GND; the 0R only defines the on-board bond point. 0603 jumper rating not stated on LCSC (100 mW); fine for ESD/bond use, it carries no supply current. | None required; keep "removable" expectation realistic in PCB notes. | OPEN |
| HW008-F02 | INFO | Logo footprint | Top-left corner of the plate is chamfered while other corners are rounded (asymmetric outline). Logo must be added manually on the PCB (board-only, not in netlist). | Optional cosmetic fix; PCB review checks placement away from antennas (PCB-17). | OPEN |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta re-review #1 (HW-008) | R01 / HW-007 working tree (uncommitted, base a28a313) | ERC 0/0, full netlist diff vs a28a313, PNG p1/p4, BOM draft, logo geometry, LCSC C21189/C49257 | PASS (no CRITICAL/MAJOR; open MINOR HW002-F05/F06 before PCB placement, HW005-F02 before G1). Design must be committed before the PASS is recorded. |

## HW-011 Delta re-review #1 (R01, HW-010)

Reviewer #1, delta scope only (Designer update HW-010, working tree uncommitted, base 5167dd0; netlist compared against 967f3d5).

Checks run (private scratch folder): `kicad-cli sch erc --severity-all` on `Hardware/ASELGATE_4021-R01.kicad_sch` -> 0 errors / 0 warnings (same 4 project-ignored checks); netlist of 967f3d5 (`git archive`) vs working tree, compared part by part and net by net; all pads of the 5 new project footprints listed from the `.kicad_mod` files and compared with the XUNPU drawing `Hardware-Library/datasheets/local-cache/C19077347.pdf` (rendered and zoomed, side view + recommended PCB layout), the EATS drawing `C55232906.pdf`, and the KiCad stock `DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm...` footprint (numbering convention); PNG p1, p3, p4; BOM draft rows F1/J1-J4; catalog `Hardware-Library/catalog/components.csv`.

Netlist vs 967f3d5: all nets identical (node sets). Only part fields changed: F1 (new primary EATS 5X20 BLX-A C55232906, alternates XFCN C41371862 / JDT C55141822, new footprint), J1 (new project footprint, notes), J2/J3 (values "SuperMini RIGHT row (5V..IO0)" / "LEFT row (IO5..IO21)", symbols renamed ESP32C3_SuperMini_5VRow / _IORow, new footprints), J4 (new footprint, Robotistan 12028 note). No other change.

Footprint checks:
- J1 `DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB`: pads 1-8 at y=0, x=0..19.39 step 2.77; pads 9-15 at y=2.84, x=1.385..18.005; drill 1.10 (drawing 1.09), pad 1.6; SH 2x drill 3.20 / pad 4.0 at x=-6.965 and 26.355 (33.32 apart, centred), y=1.42 (between rows, as drawn); flange/board edge line at y=10.92 = row 9-15 + 8.08 (drawing side view: 8.08+-0.30 flange to nearer pin row; layout view: 8.08 from flange line to the 7-pin row) -> OK. Body Fab 39.14 wide centred. Numbering identical to KiCad stock DSUB-15_Pins (pin 1 at left seen into the male mating face, rows 1-8 back / 9-15 front). SH pads net CHASSIS_GND in netlist -> OK.
- F1 `Fuseholder_5x20mm_EATS_BLX-A_P22.30mm`: pads at 0 and 22.30 (drawing 22.30), body Fab 28.14 x 9.80 centred on the pins (drawing 28.14 / 9.80, pins centred, 4.90 to the side), height note 13.3; drill 1.5 / pad 2.6 is an assumption because the drawing does not size the pin section -> acceptable; check the hole on the received part or the EATS 3D/sample before ordering.
- J2 `ESP32-C3_SuperMini_Socket_5V-Row_Outline` + J3 `ESP32-C3_SuperMini_Socket_IO-Row`: 1x8, 2.54 mm, drill 1.0; J2 pad 1 = 5V at the USB end (y=0) down to pad 8 = IO0, J3 pad 1 = IO5 down to IO21 -> matches the symbols and the README OPEN-02 photo description (USB-C up, component side: 5V row RIGHT, IO row LEFT). Module outline 22.52 x 18.00 with both rows 1.38 mm from the long edges (rows 15.24 apart) and 2.37 mm end margins (lengthwise position assumed symmetric). Antenna keep-out zone F.Cu+B.Cu, no tracks/vias/pour, from y=15.0 to 25.15 (5 mm beyond the module end); it covers pads 7-8 of both rows, which are all unconnected -> no conflict.
- J4 `GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED`: pads 1-4 = VCC/RX/TX/GND = symbol order; 25 x 35 placeholder outline, marked UNVERIFIED.
- Sheet 3: titles/values now "USB-C up: J3 left, J2 right" and note 7 matches the footprints. Title block v1.57 compact, Designed and Checked "TA2DOU - Dogu", DOU logo, no overlap on p1/p3/p4. F-401: no "F-401" text found in the design or Project-README; I did not read other reviewers' sections, so I cannot tie it to a specific change; on p4 the CHASSIS_GND label now sits left of the symbol without overlap.
- BOM/catalog: F1 primary JLC stock 450 (>= several x 5 pcs), J1-J4 rows match the netlist fields; catalog rows for J1/F1 say "drawing-verified footprint (HW-010)" with review evidence pending -> consistent with this review.

Status of earlier findings: HW002-F05 VERIFIED for J1 and F1 (footprints now from manufacturer drawings; F1 hole size assumed, INFO). HW002-F06 OPEN (row spacing 15.24 and lengthwise position from sources only; GY-NEO6MV2 outline placeholder; confirm on received modules - blocks final placement as recorded). HW005-F02 OPEN (L1/F1 alternates; F1 XFCN/JDT still unverified). HW005-F01, HW008-F01/F02 unchanged INFO.

New findings:

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW011-F01 | MINOR | PCB prep / J2+J3 footprints | The SuperMini is split into two footprints; the 15.24 mm row spacing and same-Y alignment depend on manual placement (J3 at J2 pad1 x-15.24, same rotation). A 0.1-0.3 mm error will stress or prevent the module fit. Fab circles in J2 mark the J3 positions, which helps. | In layout, place J3 by exact coordinates (or group/lock J2+J3); PCB review checks pad-to-pad 15.24 mm. | OPEN |
| HW011-F02 | INFO | Project-README REQ-10, sheet 1 general note 4 | GPS patch antenna is now off-board on its cable (J4 note, PCB notes), but REQ-10 still asks for an on-board NEO-6M patch keep-out at the board edge and sheet 1 note 4 still lists "GNSS patch". | Manager/Designer: align REQ-10 wording and the sheet note with the off-board antenna decision (record the user decision). | OPEN |
| HW011-F03 | INFO | F1 footprint | Drill 1.5 mm chosen without a dimensioned pin section (flat kinked leads). | Confirm lead size on the EATS part or sample before G1. | OPEN |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic/footprint delta re-review #1 (HW-011) | R01 / HW-010 working tree (uncommitted, base 5167dd0) | ERC 0/0; netlist vs 967f3d5 nets identical; footprint pads vs XUNPU DR15M and EATS BLX-A drawings, KiCad stock DSUB numbering; PNG p1/p3/p4; BOM/catalog | PASS (no CRITICAL/MAJOR). HW002-F06 (module measurements) still blocks final J2/J3/J4 placement; HW011-F01 checked in PCB review; HW005-F02 before G1. Design must be committed before the PASS is recorded. |

## HW-012 Delta re-review #2 (R01, HW-010)

Reviewer 2 of 2 (High), working tree after Designer update HW-010 (base 5167dd0, uncommitted, content compared with 967f3d5). Verdict: **PASS** (no CRITICAL/MAJOR). Layout still gated by OPEN-02 for J2/J3/J4 dimensions (see F-501).

Checks run: kicad-cli 10.0.8 ERC (0 errors, 0 warnings); netlists exported from 967f3d5 (git archive) and the working tree and diffed (components, all fields, all nets by pin set); the two manufacturer drawings rendered and measured (C19077347 XUNPU DR15M, C55232906 EATS BLX-A) and compared with the .kicad_mod pads and outlines; the four module/connector footprints read; sheet PNGs p3 and p4 viewed; BOM draft and catalog rows read; LCSC data for C55232906; row spacing 0.6 in confirmed by a web search (protosupplies listing).

Netlist: **no net changed**, no component added or removed. Only footprint, library-name, description, MPN/LCSC/Stock/Alt and Notes fields changed (F1 primary now EATS C55232906 with XFCN/JDT as alternates; J1/J2/J3/J4 project footprints). Symbol library: J2 symbol renamed "5VRow" (RIGHT row), J3 "IO row" (LEFT row), pin names/numbers unchanged.

Footprint check:
- J1 XUNPU DSUB-15 vs drawing DR15M: pitch 2.77, row spacing 2.84, 8-pin row pads 0..19.39, 7-pin row offset 1.385, board-locks 2x 3.2 mm at 33.32 mm span (centred on the pin rows, y mid-row 1.42), flange-to-nearer-row 8.08 mm (the 7-pin row 9-15 is nearer the edge, matches drawing), contact holes 1.09 -> drill 1.1 / pad 1.6. All match. SH pads (both) go to CHASSIS_GND. Courtyard, fab body and board-edge line present.
- F1 EATS BLX-A: pitch 22.30, body 28.14 x 9.80, pins centred, height 13.3 on fab layer: match the drawing. Pin cross-section is not dimensioned (drill 1.5 / pad 2.6 are assumptions, stated in the footprint and BOM). The drawing's bottom view shows four dashed rectangles near the body ends that the footprint does not model.
- J2/J3 SuperMini: 1x8 2.54 mm each, J3 at x = -15.24 (0.6 in) from J2, outline 22.52 x 18.00, USB-C end at pin 1, antenna end opposite. 5V row = RIGHT (J2: 5V, GND, 3V3, IO4..IO0), IO row = LEFT (J3: IO5..IO10, IO20, IO21), consistent with the symbols and the OPEN-02 listing photo. Antenna keep-out rule area (tracks, vias and pours blocked on F.Cu and B.Cu, pads allowed) covers y = 15..25.15 over both rows plus margin, about 5 mm beyond the 15 mm module line; the only pads inside it are unused IO pins. Schematic sheet 3 text now says J3 LEFT / J2 RIGHT, USB-C up.
- J4 GY-NEO6MV2: 1x4 VCC, RX, TX, GND matches symbol; outline 25 x 35 is an explicit UNVERIFIED placeholder, patch antenna off-board.
- Title block (v1.57): Designed and Checked "TA2DOU - Dogu", code ASELGATE_4021, logo inside the block top right, nothing overlapping on p3/p4. F-401 fixed (CHASSIS_GND text moved left of the symbol).
- BOM draft and catalog: J1/F1/J2/J3/J4 rows consistent with footprints and LCSC (C55232906 stock 450, pitch 22.3); catalog has 4 rows.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| F-501 | MINOR | J2/J3/J4 footprints, OPEN-02 | SuperMini outline 22.52 x 18.00 and row spacing come from listings only (spacing 0.6 in confirmed; 22.52 mm length appears on a SuperMini Plus page, other sources differ); antenna zone, socket height and GY-NEO6MV2 25x35 outline are unmeasured. README correctly keeps OPEN-02 as "blocks layout". | Measure the received modules before placing connectors/outline; update footprints. | OPEN (gate to layout) |
| F-502 | MINOR | J1 footprint pin-1 side | The XUNPU drawing carries no pin numbers. Footprint numbering (pin 1 at x=0 left, 8-pin row far from the board edge) is identical to KiCad's stock male DA-15 footprint, but by my recollection of male D-sub face views pin 1 is on the right when seen from the mating face, which is the mirror of the plan layout. A mirror would swap 2/7 and 9/15 (13.2 V vs RS232). Not proven wrong. | Confirm on the bought connector (pin-1 marking / continuity of pins 1, 2, 7, 15 vs pads) before ordering the PCB; record in catalog. | OPEN |
| F-503 | MINOR | F1 footprint / catalog status | Catalog says "drawing-verified", but pin cross-section is not on the drawing (drill 1.5 assumed) and the four dashed rectangles in the bottom view are unexplained. | Mark status "pitch/body verified; pin section pending"; check pin size on the received holder (alternates XFCN/JDT unverified). | OPEN |
| F-504 | MINOR | J2/J3 placement | The two socket rows are separate footprints; the 15.24 mm offset relies on manual placement. | PCB review must check J3 is exactly 15.24 mm left of J2 pin 1 (same Y); consider locking in layout. | OPEN (PCB review) |
| F-505 | INFO | title block | "Checked" shows the user's name per SCH-14; the reviews themselves are independent AI reviews recorded here. | None. | ACCEPTED |
| F-401 | MINOR | sheet 4 CHASSIS_GND text | Text moved left of the symbol, no overlap in p4. | - | VERIFIED |

Earlier #2 findings: no change in electrical content; F-201..F-212, F-301..F-303, F-402..F-404 statuses as in earlier sections, except F-303 (F1/J1 drawings) now closed for pitch/body/locks by this review, with F-502/F-503 remaining.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta re-review #2 (HW-012) | R01 / HW-010 working tree | ERC 0/0, netlist unchanged vs 967f3d5, J1/F1 footprints vs drawings, SuperMini/GY-NEO footprints vs sources, title block v1.57, BOM/catalog; F-501..F-505 | PASS (no CRITICAL/MAJOR) |
