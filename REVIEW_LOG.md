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

## HW-015 PCB review #1 (R01 layout)

Reviewer #1 of 2 (depth High), PCB scope incl. REV-22 routing list. Reviewed: working tree (uncommitted) `Hardware/ASELGATE_4021-R01.kicad_pcb` (sha256 48831c7d5328ed3e...), `.kicad_pro` (36aa09a3796a6714...), project `.pretty` and `.3dshapes`; schematic unchanged vs caacb5c. Other reviewers' sections not read.

Checks run (private scratch folder): `kicad-cli pcb drc --severity-all --schematic-parity` on the board and again with `--refill-zones` on a scratch copy -> identical: 8 violations, all `pth_inside_courtyard` J3 pads 1-8 in J2 courtyard (excluded, reason recorded, justified: J3 is the second row of the same module), 0 unconnected, parity: only `missing_footprint` warnings FC1 / M1 / M2; ignored checks: missing courtyard (J3, LOGO1 only), track not centred on via, footprint filters, component type, tuning profile. Silk rules (silk_over_copper, silk_overlap, silk_edge) are set to error. pcbnew Python: outline, footprint positions/rotations, courtyard polygon gaps, pad/courtyard-to-edge distances, per-net track list (layer, width, length, path/direct ratio), via sizes, zone settings and pad zone connections, CHASSIS via pitch, antenna keep-out and fill sampling, M3 head keep-out, via-to-track / PTH-hole-to-track / pad-to-track clearances, 3D model files and offsets, lock/group state. `kicad-cli pcb export pdf` F.Cu+F.SilkS, F.SilkS+F.Mask, B.Cu, B.SilkS rendered to PNG and zoomed (buck, U2/UART area). XUNPU DR15M drawing (C19077347) rendered and compared; KiCad 10 stock `DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm` pad table compared. Not checked: fit of the real modules (OPEN-02, no models), EATS pin section (F-503), Gerber/drill (not generated, G1 pending).

Verified OK:
- G0.5: 2 copper layers; all parts top; outline 88.0 x 62.5 mm, 4 x R2.0 arcs; LOW density: min courtyard gap 1.10 mm (C7-C9, D4-R1 ...); SMD pad-to-edge min 3.95 mm (TP1); H1-H4 M3 3.2/6.4 mm at 4.0 mm from both edges, rule areas 7 x 7 mm F+B no via/no pour, no GND pour within r 3.25 mm, no other-net copper; board tenting front/back = yes, no via overrides; CHASSIS ring 1.50 mm F+B at 0.30 mm from edge, 0.8/1.3 mm vias, pitch 2.90-3.00 mm (1.44/1.56 at the J1 left board-lock), F.Mask/B.Mask 1.5 mm openings over the ring, gap 146.62-168.62 at the antenna (X-01), GND pour 0.5 mm from ring; R6 (177.0,147.3) is the only GND-CHASSIS bond, 4.3 mm from the J1 right board-lock; H1-H4, J1 SH on CHASSIS_GND.
- J1: rot 0 at (149.4,151.58); Dwgs flange line y = 162.50 = board edge; row 9-15 at 154.42 (+8.08); drawing side view 8.08+-0.30 flange to nearer row and layout view confirm; board-locks 33.32 apart. Pin numbering identical to KiCad stock male DA-15 (pin 1 square, 8-pin row away from the edge, row 9-15 toward the edge). Nets: 1 GND, 2 VIN_RAW, 7 RADIO_TX_232, 15 RADIO_RX_232.
- J2/J3: both rot 180, Y = 121.000, dX = 15.240 exactly, locked and grouped; antenna end (module edge y 100.85) 0.85 mm inside the edge, USB-C toward board centre; 5V row (J2) on the board-left = right side of the module seen USB-up; J2.3 = +3V3, J2.2 = GND, J3.1-3 = ESP_RX / ESP_TX2 / ESP_RX2. Keep-out 147.62-167.62 x 95.85-106.0 F+B, no copper inside, GND via fence at y 106.9.
- Buck: SW copper U1.2 -> D3.K -> L1 = 9.9 mm of 1.0/1.5 mm track; hot loop C15 (VIN 4.7 mm to U1.1) - U1 - D3 - 0.8 mm GND trace D3.A -> C15.2, about 7 x 5 mm; U1 tab and GND pins Direct Connect, 26 GND vias around the tab, solid B.Cu GND under the buck, no B.Cu track there; FB tapped at the C3+ pad edge (138.3,135), 0.3 mm, >= 1.6 mm from the L1 body, 3.9 mm from SW copper.
- Widths: VIN_RAW 0.6, VIN_F/VIN 0.8, SW 1.0-1.5, 3V3 trunk 0.6-1.5 for <= 0.5 A (1 oz OK); signals 0.25; min clearance 0.2 (DRC), via-to-track >= 0.40, PTH hole-to-track >= 0.535, annular rings >= 0.25 (J1) / 0.15 (vias); section 01 / JLC standard limits met.
- SP3232E: C10 at VCC 2.6 mm with its own GND return to pin 15; C6/C7 short; C8/C9 4.7-5.4 mm (X-03). Pin map of U2 (rot 90) vs nets correct.
- Silk: DRC silk checks as errors, 0 violations; top-only text, 1.0/0.15 mm; board code, date, `TA2DOU - by Dogu`, DOU logo (far from antennas), J5 TX/RX/GND, TP names, DB15 RADIO, USB warning present; D1-D3, C1/C3/C4, U2 pin-1 marks on the correct side.
- 3D: every fitted footprint except TP/H/LOGO has an existing model file; F1 project VRML matches the 28.14 x 9.80 x 13.30 body.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW015-F01 | MINOR | PCB R01 / C5 (149.02,146.9) | PCB notes: "C3, C4 ... and C5 at L1 output". C5 (100 nF output HF cap) sits in the LED row, about 35 mm of track from C3+/L1; it does nothing for the buck output HF ripple (REV-19 / LAY-25). | Move C5 next to C4/C3 (+ pad on the 3V3 node, GND pad with its own via), or record why not. | OPEN |
| HW015-F02 | MINOR | PCB R01 / F1 | G0.5 "parts >= 3 mm from edge except J1, J5, antenna ends": F1 courtyard 1.56 mm, body 2.1 mm from the bottom edge. F1 can move up about 1 mm (gap to D1 courtyard is 2.02 mm today). | Move F1 up >= 0.95 mm (body >= 3 mm from edge, keep >= 1.0 mm to D1/D2), or record a user exception. | OPEN |
| HW015-F03 | MINOR | PCB R01 / C2 vs C15 at U1 VIN | LAY-25 / PCB notes: smallest value closest. C2 100 nF VIN pad is ~8 mm of track from U1.1, farther than C15 10 uF (4.7 mm); its GND goes to a separate via, not into the D3/C15 loop. | Put C2 between C15 and U1.1 (or right at U1.1 with GND next to D3.A/C15.2); keep LOW gaps. | OPEN |
| HW015-F04 | MINOR | PCB R01 / D3.A, C15.2, C3.2, C4.2, C1.2 | GND-06: high-current pads use Direct Connect; these use the zone default thermal relief (gap 0.4, spoke 0.45). Output-cap ripple return to the buck goes through spokes. | Set these pads (or footprints) to Solid zone connection; refill. | OPEN |
| HW015-F05 | MINOR | PCB R01 / all signal nets | LAY-05: almost every bend is 90 deg (GPS_TX, ESP_RX, ESP_TX2, ESP_RX2, RADIO_TX/RX_232, RS232_TX2, 3V3, U2 cap nets); only a few are 45 deg. Low speed, no electrical risk, but a rule deviation. | Chamfer the corners to 45 deg (no topology change). | OPEN |
| HW015-F06 | MINOR | PCB R01 / silk PWR, GPS, RADIO | LED function labels at y 131.1 are 7 mm above D4/D5/D6 (y 138.3) with C11/TP4/TP7 between; "GPS"/"RADIO" read as TP4/TP7 labels (LAY-07). | Place PWR/GPS/RADIO next to D4/D5/D6. | OPEN |
| HW015-F07 | MINOR | PCB R01 / LAY-34, REV-21 | No 3D model for the ESP32-C3 SuperMini and GY-NEO6MV2 (M1/M2 have no footprint) -> USB-C access, antenna end and J4 overhang cannot be checked in 3D. J1 uses the KiCad 7.70 mm model shifted 0.38 mm: flange on the edge but pins/board-lock pegs 0.38 mm off the pads in 3D. | Add simple box models (module PCB + USB-C/antenna) to J2/J4, or list them to the user per LAY-34 and record the choice; note the J1 model as approximate. | OPEN |
| HW015-F08 | INFO | PCB R01 / 3V3 B.Cu jumps (X-02) | Accepted as "two short jumps": actual 16.3 mm (151.6->167.9 at y 124.9) and 7.7 mm (x 167.9, y 117.19->124.9); top GPS_TX, ESP_RX, ESP_TX2, RADIO_TX/RX cross them. The long one could start at x ~156 to halve the slot. | Optional: shorten; else keep X-02 as recorded (lengths noted). | OPEN |
| HW015-F09 | INFO | PCB R01 / 3V3 branches | PCB notes "3V3 0.5 mm+": branches to U2 VCC/R5/FB 0.3, LED row/C13/TP2 0.4 (mA loads, electrically fine). | None needed; or update the note to "trunk 0.5 mm+". | OPEN |
| HW015-F10 | INFO | PCB R01 / R2, R5 | PCB notes "R2/R5 near U2 T1IN/T2IN": R2 is 25 mm away (LED row), R5 9 mm (on the ESP_TX2 line). DC pull-ups, no effect. | Accept / update note. | OPEN |
| HW015-F11 | INFO | PCB R01 / LAY-29 cleanup | Tiny segments: +3V3 (168.6,126.238-126.275) 0.04 mm, RS232_RX2 (175.775,131.963-131.9) 0.06 mm; off-centre ends: J4.3 GPS_TX end (141.9,112.45) vs pad (141.8,112.52), +3V3 into C10.1 at y 126.237 vs 126.275. | Run Cleanup Tracks & Vias and snap ends to pad centres. | OPEN |
| HW015-F12 | INFO | PCB R01 / DRC parity | `missing_footprint` FC1 (fuse cartridge), M1, M2 (modules) are intended BOM-only items. | Accept, or set "Exclude from board" on these symbols at the next schematic touch. | OPEN |
| HW015-F13 | INFO | PCB R01 / J4, J2 placeholders | J4 25 x 35 placeholder courtyard 1.05 mm from the top edge and 1.1 mm from U1/H3; SuperMini row spacing and lengthwise pin position unverified (OPEN-02 / F-501); USB-C faces the board centre (plug ~11 mm above the board, only low parts in its path), reachable only with the enclosure open. | Re-check after measuring the modules (OPEN-02); confirm USB access is acceptable. | OPEN |

REV-22 routing list (Reviewer #1): `net | layer | x,y | issue | rule | fix`

| Net | Layer | x,y (mm) | Issue | Rule | Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| VIN_RAW | F | J1.2 (152.17,151.58) -> F1.1 (134.4,155.5) | 0.6 mm, 23.1 mm, ratio 1.27; threads J1 pins 9/10 at 0.285 mm pad gap (hole gap 0.535). OK, tight | LAY-23 | none |
| VIN_F | F | F1.2 -> D1.A | 0.8 mm, 10.7 mm, one 45 deg. OK | - | - |
| VIN | F | D1.K -> D2/C2/C15/U1.1/C1, TP1 | 0.8 mm bus; enters D1.K/D2.K at pad edge (y 141.4 vs pad 142.5); C2 farther than C15 | LAY-25 | F03 |
| /Power/SW | F | U1.2 -> D3.K -> L1.1 | straight, 1.0/1.5 mm, 9.9 mm, minimal area. OK | LAY-10 | - |
| +3V3 (buck out/FB) | F | L1.2 -> C3+ -> C4+; FB 138.3,135 -> U1.4 | Kelvin at C3 pad edge, 0.3 mm, 90 deg bends; C5 not at output | LAY-10, LAY-25 | F01, F05 |
| +3V3 (loads) | F/B | C3+ -> C13/J4.1; -> C11/C12/J2.3; -> LED row; B.Cu jumps to U2/R5 | trunk ratio 1.45 to J2.3; jumps 16.3 + 7.7 mm under 5 signals (X-02) | LAY-16/17, LAY-23 | F08 |
| GND | F/B | pours + 248 vias | continuous B.Cu except the X-02 jumps and the CHASSIS board-lock spur (x 142.435, y 153-161.45, crossed only by VIN_RAW); thermals on high-current pads | GND-06/08 | F04 |
| GPS_TX | F | J4.3 (141.8,112.52) -> U2.11 (174.475,126.237) | ratio 1.27; passes between J2.3/J2.4 and J3.1/J3.2 at 0.295 mm pad gap (under the module); 21 mm branch to TP4/D5/R2 (stub, 9600 Bd OK); 90 deg bends | LAY-18, LAY-05 | F05 |
| ESP_RX | F | J3.1 -> U2.12 | ratio 1.37; 21 mm branch to TP7/D6; 90 deg | LAY-05 | F05 |
| ESP_TX2 | F | J3.2 -> U2.10, R5 tap | ratio 1.40; 90 deg | LAY-05 | F05 |
| ESP_RX2 | F | J3.3 -> U2.9 | ratio 1.41; one 90 deg | LAY-05 | F05 |
| RADIO_TX_232 | F | J1.7 -> U2.13 (+TP6) | ratio 1.46: goes 3 mm past the U2 top row and back (U2 rot 90 puts RS232 and TTL pins on the same side; acceptable trade-off); 24 mm parallel to RADIO_RX at 1.13 mm gap (low speed OK) | LAY-23 | none required; 45 deg corners (F05) |
| RADIO_RX_232 | F | J1.15 -> U2.14 (+TP5) | ratio 1.32; threads J1.7/J1.8 at 0.46 mm; same detour as above | LAY-23 | as above |
| RS232_TX2 / RS232_RX2 | F | U2.7/8 -> J5.1/2 | short (10.7 / 9.3 mm), exit under the U2 body; one 45 deg on RX2 | - | - |
| U2 C1+/C1-/C2+/C2-/V+/V- | F | C6..C9 | 2.6-5.5 mm (X-03), 0.3 mm; C1- runs under U2 body; V- passes 0.2-0.3 mm from U2.7 pad (DRC OK) | LAY-25 | accepted X-03 |
| Net-(D4/5/6-A) | F | LED -> R | 2.4 mm straight. OK | - | - |
| CHASSIS_GND | F/B | ring, board-locks, R6 | ring continuous F+B except X-01 gap, both ends stitched; R6 spur 0.5 mm to board-lock. OK | GND-01..04 | - |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review #1 (HW-015) | R01 layout, working tree (board sha256 48831c7d...), schematic caacb5c | DRC + parity (also after refill) 0 errors, 8 justified exclusions, 0 unconnected; G0.5 items measured; J1 vs XUNPU drawing and KiCad stock numbering; J2/J3 15.24 mm / same Y / rot; keep-out; buck loop, FB, widths, clearances; silk renders; 3D model files; REV-22 list above | REWORK (no CRITICAL/MAJOR; MINOR F01-F07 to fix or record as user decisions; F08-F13 INFO) |

## HW-016 PCB review #2 (R01 layout)

Reviewer 2 of 2 (High), clean context, PCB only: working tree `Hardware/ASELGATE_4021-R01.kicad_pcb` + `.kicad_pro` + project footprints/3D (uncommitted; base caacb5c). Read-only; scratch work in the session scratchpad. Verdict: **PASS with open MINOR findings** (no CRITICAL/MAJOR). PR2-01, PR2-02, PR2-03 and PR2-08 should be closed or user-accepted before G1.

Checks run: (1) `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors` on the file as saved: 8 excluded `pth_inside_courtyard` + 3 `missing_footprint` warnings (FC1, M1, M2), 0 errors, 0 unconnected, parity otherwise clean. (2) Same DRC on a scratch copy with every rule severity forced to "error" and all exclusions removed: only the 8 PTH-in-courtyard items, the 3 schematic-only parts, 2 `missing_courtyard` (J3, LOGO1) and 1 `footprint_filters_mismatch` (J1, custom footprint). (3) Scratch copy with min_hole_clearance 0.35 (section 01) and min clearance 0.25: one hit, track Net-(U2-VS-) to U2 pin 7 = 0.21 mm (passes the 0.20 rule). (4) Zones refilled in a scratch copy: areas identical (3784.1 / 4428.3 mm2), DRC unchanged, so the stored fills are current. (5) pcbnew scripts: all footprint positions/rotations, courtyard gaps, SMD/TH edge distances, ring via pitch, via/track census, per-net routing, GND pad connection, 3D model paths, silk text boxes, 45/90 degree census, B.Cu crossings. (6) Fab drawings C19077347 and C55232906 rendered and compared with the footprints; J1 pad table compared with the KiCad stock `DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm` footprint. (7) kicad-cli gerber/drill export to scratch (OK; drills 0.3/0.4/0.5/0.8/1.0/1.1/1.5/3.2); SVG crops of top/bottom viewed; Review/R01 PNGs viewed. Not done: STEP of real modules (none exist), physical part checks; the KiCad MCP was not used (CLI/pcbnew instead).

DRC exclusion judgement: the 8 `pth_inside_courtyard` items (J3 pads 1..8 inside the module-wide J2 courtyard) are by design (one module, two footprints) and accepted. The 3 `missing_footprint` items are schematic-only records (user-supplied modules, hand-inserted fuse) and accepted; marking them "exclude from board" would make parity clean (PR2-09). The project-level `ignore` severities (missing_courtyard, footprint_filters/type mismatch, track_not_centered_on_via, tuning profile) hide only J3, LOGO1 and J1 filter hits; track_not_centered_on_via has no hits when enabled.

G0.5 compliance (verified by measurement): 2 copper layers; all 47 footprints on F.Cu, nothing on the bottom; outline 88.0 x 62.5 mm, 4 corner arcs R2.0; H1..H4 at 4.00 mm from both edges (hole 3.2, pad 6.4, 8 x 0.8/0.5 vias each, CHASSIS_GND), head keep-out dia 7 (courtyard) clear of all parts (nearest gaps F1 1.15, J1 1.3, J4 1.0 mm); smallest courtyard gap 1.00 mm (C4-C5, C7-C9, D4-R1, D5-R3, D6-R4), none below; no SMD pad closer than 3.4 mm (TP1) to an edge; TH exceptions J2/J3 pad 8 (2.37 mm, antenna end) and J5 (2.65 mm) are allowed; all vias tented by board setting. CHASSIS_GND ring: 1.5 mm tracks on F.Cu and B.Cu on a centre line 1.05 mm from the edge (copper 0.30 mm from edge), 79 stitching vias 1.3/0.8 mm at pitch 2.89..3.00 mm (1.44/1.56 mm near the J1 stubs), F.Mask/B.Mask 1.5 mm gr lines open the ring, both gap ends (x=146.62 and 168.62) carry a via, H1..H4 and both J1 SH pads are on the net. Only GND-CHASSIS path: R6 (0603 0 ohm, 5.8 mm from the J1 SH pad); nets separate, DRC clean at 0.25 mm. J1: flange line (Dwgs.User y=10.92) lands exactly on the board edge (151.58 + 10.92 = 162.50); pad table identical to the XUNPU drawing (pitch 2.77, rows 2.84, 8-pin row far from the flange, 7-pin row 8.08 mm from it, locks 33.32 mm, drill 1.1) and numbering identical to KiCad stock. J2/J3: both rot 180, same Y 121.00, locked, J3.x - J2.x = 15.24 exactly; J2 (5V row) is the left row with USB-C pointing down (= right row with USB up); USB-C end (pin 1, 5V/IO5) at y=123.4, antenna end 0.85 mm inside the top edge; keep-out x 147.62..167.62, y 95.85..106.00 on F.Cu and B.Cu (tracks, vias, pour blocked), no copper inside except J2/J3 pads (allowed); ring open 22.0 mm over the same span; R5 is 1.9 mm outside the module outline.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| PR2-01 | MINOR | G0.5 "parts >= 3 mm from edge" / F1, J4 | F1 courtyard is 1.56 mm from the bottom edge (body overlaps the open-mask CHASSIS ring by 0.24 mm in plan); J4 placeholder courtyard is 1.00 mm from the top edge. Only J1, J5 and antenna ends are listed as exceptions. All SMD parts comply. | Record F1 (TH holder, finger access) and the J4 module overhang as accepted exceptions in Project-README, or move F1 up by up to 1.1 mm. | OPEN |
| PR2-02 | MINOR | LAY-30 / F1 silk outline | F1 bottom silk line (y about 160.6) is 0.10 mm from the open-mask opening of the bottom ring (starts at y=160.70); LAY-30 / section 01 want >= 0.15 mm. KiCad DRC does not flag it. | Move the F1 outline or shorten that line by 0.1 mm; recheck. | OPEN |
| PR2-03 | MINOR | X-02 / 3V3 B.Cu jumps | Accepted text says two "short" jumps. Actual B.Cu 3V3: 17.0 mm (151.6,124.9)->(168.6,124.9) and 7.7 mm (167.9,124.9)->(167.9,117.19), together crossing 9 F.Cu traces (GPS_TX, ESP_RX, ESP_TX2, RADIO_TX_232, RADIO_RX_232 and 3V3 branches). The 7.7 mm spur exists only because R5 sits 9 mm from U2.10 (T2IN) although SCH-16 says R2/R5 near T1IN/T2IN. | Move R5 beside U2.10 (removes the 7.7 mm jump and 5 crossings) and restate X-02 with the real lengths; the 17 mm jump to U2.16/C10 is unavoidable behind the RADIO_TX/RX wall (user acceptance with the correct numbers). | OPEN |
| PR2-04 | MINOR | LAY-25 / buck hot loop | All GND pads use the zone-default thermal relief (4 spokes 0.45 mm; only U1 and H pads are solid). C15.2, C1.2, D3.2, C3.2 are 1.7..2.4 mm from the nearest GND via; D3.2 is 6.6 mm from the U1 GND pin copper. C15 sits 4.7 mm from U1.1 (courtyard-limited, about 1.2 mm free). Fine for 150 kHz, not the compact loop the PCB note asks for. | Set the zone connection to solid for D3.2, C15.2, C2.2, C1.2, C3.2, C4.2; add one GND via beside D3.2 and C15.2. | OPEN |
| PR2-05 | INFO | FB route | FB (0.3 mm) runs 14 mm along y=130.4, 1.15 mm above the L1 body and 1.6 mm beside it, tapped at (138.3,135) 1.5 mm before C3.1 (same copper). 4.6 mm from the SW trace, GND pour both sides and solid B.Cu under it. Acceptable for 150 kHz and 34 mVpp ripple. | Optional: tap at the C3 pad and route 1 mm further from L1. Check ripple at bring-up. | OPEN |
| PR2-06 | MINOR | LAY-34 / 3D | TP1..TP7, H1..H4 and LOGO1 have no model; the SuperMini and GY-NEO6MV2 modules (22.52 x 18.00, 25 x 35 placeholder) are not modelled, only their sockets. USB plug swing over C11/C12/LEDs and module-vs-L1/C3/C4 height (7.7 mm caps vs 8.5 mm socket) cannot be checked in 3D. F1 model is a 28.14 x 9.8 x 13.3 box; the J1 3D offset -0.38 mm matches the 8.08 vs 7.70 mm flange difference and the render shows the flange on the edge. | Ask the user per LAY-34 (STEP of both modules, or box models). | OPEN |
| PR2-07 | INFO | REQ-10 antenna | Keep-out is 6.0 mm deep inside the board and only 1.0 mm wider than the module per side; pour starts 1.0 mm from the module sides and the ring ends 2.0 mm from them. Per X-01 the user accepted the 22 mm gap. Module sits 8.5 mm above the board. | Check Wi-Fi range at bring-up; widen the lateral keep-out if poor. | OPEN |
| PR2-08 | MINOR | F-502 / J1 pin 1 | Footprint = KiCad stock male DA-15 (checked pad by pad). By my own convention check, a male D-sub seen from its mating face (wide row up) numbers from the right, the mirror of this plan-view numbering (a mirror would swap pins 1/8, 2/7, 9/15, putting 13.2 V on the TX pin). Not proven wrong and the stock footprint is widely used, but the XUNPU drawing carries no pin numbers. | Keep F-502 as a G1 gate: continuity of pins 1, 2, 7, 15 on the bought connector before ordering PCBs. | OPEN |
| PR2-09 | INFO | DRC hygiene | FC1, M1, M2 appear as parity warnings; J3 and LOGO1 have no courtyard (ignored by project severity); J1 fails the symbol filter (custom footprint). | Set "exclude from board" on FC1/M1/M2; optional courtyard for LOGO1. | OPEN |
| PR2-10 | INFO | Routing quality | 24 right-angle corners on 0.25 mm low-speed signals (ESP_RX 4, GPS_TX 3, RADIO_TX/RX 2 each, 3V3 4, others 1) against LAY-05; Net-(U2-C1+) trace is 1.5 degrees off axis (dy -0.04 mm); the U2 pin 6 escape passes 0.21 mm from pad 7; GPS_TX passes between J2 pads 3/4 and J3 pads 1/2 at 0.295 mm gap each side. All pass DRC and JLC limits. | Optional clean-up: chamfer corners, align the C6 trace. | OPEN |
| PR2-11 | INFO | Silk readability | "PWR" sits under C11 and reads as part of the C11 label; "GTX/ERX/GPS/RADIO" are cryptic. "USB takiliyken telsizi kapat", J5 TX/RX/GND, DB15 RADIO, TP names, board code, date, TA2DOU and the DOU logo are present as specified; logo is 15+ mm from the antenna and 0.55 mm from the ring opening. Silk text 1.0/0.15 mm; silk-over-copper, silk overlap and silk-edge checks are set to error and clean. | Move "PWR" next to D4 or add an arrow; optional. | OPEN |
| PR2-12 | INFO | PCB-25 vs PCB-12 | All signal/GND vias are tented (board tenting on); the 79 ring vias are open through the ring mask lines, as PCB-12 says. | Mention in the fab note that ring vias are intentionally open. | ACCEPTED |
| PR2-13 | INFO | OPEN-02 / F-501 | J2/J3/J4 and module outlines remain unmeasured (22.52 mm, 25 x 35 mm, antenna depth); placement is consistent with the footprints but final only after measurement. | Measure the modules before G1; adjust the J4 placeholder and keep-out if needed. | OPEN (gate) |

REV-22 routing list (net by net, my independent pass, for comparison with Reviewer 1):
- VIN_RAW (J1.2 -> F1.1, 0.60 mm, 23 mm): direct, passes 1.2 mm from the J1 SH pad; width fine for the 0.5 A fuse. No issue.
- VIN_F (F1.2 -> D1.2, 0.80 mm): 45 degree route, no stub.
- VIN (D1 -> D2 -> C2 -> C15 -> U1.1, C1, TP1; 0.8 mm): straight along y=141.4, C2 then C15 in series feed, C15 -> U1.1 vertical 4.7 mm, C1 branch 7 mm, TP1 stub 0.4 mm diagonal. No loop beyond PR2-04.
- SW (U1.2 - D3.K - L1.1; 1.0/1.5 mm, 9.9 mm = HPWL): ideal; nothing under it on F.Cu, B.Cu solid GND.
- +3V3 (150 mm tree, ratio 1.85 from tree topology): L1 -> C3 -> C4 trunk 1.5/1.0 mm; 0.6 mm branch north to C13/C14/J4 (11 mm, accepted X-03), east along y=130.4 to C11/C12/J2.3, south to LED resistors, TP2, C5; FB branch (PR2-05); B.Cu jumps (PR2-03). Widths 0.3..0.6 mm for <= 0.5 A: fine. The J2.3 spur passes J2 pins 1/2 at 0.45 mm gap, acceptable.
- GND: F.Cu and B.Cu pours, 231 stitching vias 0.6/0.3 on a 3.5 mm grid + 17 power vias 0.8/0.4 (11 around the U1 tab, none under it); B.Cu solid except the 3V3 jumps, the J1 left-SH stub and the keep-out; no islands (DRC). Return path of the RADIO verticals (x=166.02/167.41, y=123..154) is intact except at the y=124.9 3V3 jump.
- GPS_TX (J4.3 -> T at (157.2,119.73) -> U2.11 / TP4 -> D5.1, R2.2; 66.5 mm vs HPWL 57.7): T-junction without stubs; passes between header pins (PR2-10); the TP4/D5/R2 branch is the only 18 mm spur; fine at 9600 baud.
- ESP_RX (U2.12 -> J3.1, TP7, D6.1; 34.8 mm): U2 -> J3 straight, then a 6.5 mm down/left/down jog to TP7; four 90 degree corners, no loop.
- ESP_TX2 / ESP_RX2 (U2.10/9 -> J3.2/3, R5): nested straight runs 18.9 / 20.9 mm = HPWL; R5 sits on the TX2 run (PR2-03).
- RADIO_TX_232 / RADIO_RX_232 (U2.13/14 -> J1.7/15, TP6/TP5): about 40 mm each, ratio 1.2 because they rise to y=123.2/124.0 to leave U2's top row; parallel at 1.39 mm pitch for 23 mm with a 0.65 mm stitched GND sliver between them (no island); TP stubs 2.0 mm. Away from the antenna (y >= 123). OK.
- RS232_TX2 / RS232_RX2 (U2.7/8 -> J5): 10.7 / 9.3 mm, one 45 degree jog, direct.
- SP3232E charge pump: C1+ 2.6 mm, C1- 5.5 mm (L-shape), C2+/C2- 2.7 mm, V+ 5.4 mm, V- 4.7 mm (accepted X-03), C10 2.6 mm from pin 16; 0.3 mm tracks, no vias, nothing crosses them.
- LED branches D4/D5/D6 - R1/R3/R4: 2.4 mm straight, no issue.
- CHASSIS_GND: ring continuous except the intended 22.0 mm gap; J1 left SH -> ring by a 1.0 mm B.Cu stub (8.45 mm), right SH -> ring by a 1.0 mm F.Cu stub, R6 -> right SH by 0.5 mm 3.9 mm. No GND copper touches the ring.
Needless bends/detours: none beyond the above; no dangling stubs (DRC track_dangling 0); no signal track under L1.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review #2 (HW-016) | R01 layout working tree (base caacb5c) | DRC as saved, all-severity DRC, strict hole/clearance DRC, refilled zones, G0.5 measurements, J1/F1 drawings, J2/J3 pair, buck loop, silk, 3D, gerber/drill export, REV-22 net list; PR2-01..PR2-13 | PASS (no CRITICAL/MAJOR; PR2-01/02/03/08 to close or accept before G1) |

## HW-023 PCB + SCH-structure review #2 (R01)

Reviewer #2 of 2 (depth High), clean context, 2026-11-30. Working tree on top of `caacb5c` (uncommitted). Design files not modified. Scratch work was done outside the repo.

### Checks actually run

| Check | Tool / method | Result |
| :--- | :--- | :--- |
| Netlist delta v1.64 vs caacb5c | `kicad-cli sch export netlist` on both trees, compared by pin set and by net name/content (script) | 50/50 components identical (value, footprint, fields); 47/47 nets identical (names and pin sets); sheet membership of every part identical. No electrical change |
| ERC | `kicad-cli sch erc --severity-all`, working tree | 0 errors, 0 warnings (ignored checks are the KiCad defaults) |
| DRC | `kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity` | 8x `pth_inside_courtyard` (J3 pins inside the J2 module courtyard, user-excluded with reason) + 3x `missing_footprint` (FC1, M1, M2 = BOM-only symbols without footprint). 0 unconnected, clearance, silk, isolated copper, sliver, starved thermal, track_width. `silk_over_copper`, `silk_overlap`, `silk_edge_clearance` are severity error in the .kicad_pro |
| X-06 enforcement proof | Scratch copy of the board, one track per net class narrowed by 20 %, DRC re-run | Rules `Default/GND/3V3/VIN/SW/Chassis width fixed` each fired a `track_width` error. The .kicad_dru is loaded and works |
| Track widths per net | pcbnew script over every track | one width per net (table below); 0 width changes inside any net, none at vias, none mid-route; no exception needed |
| Segment geometry | script: angles, free ends, T junctions, joints, tracks between 0603 pads | all segments 0/45/90 deg; no acute joint; no stub (every free end ends inside a pad or via); no foreign track or via between the two pads of any 0603; ring segments all 0/90 |
| Route length vs pad MST | script | worst ESP_RX 1.51 (two accepted B.Cu hops, X-02), +3V3 1.47, RS232_TX2 1.41 |
| Polygons | pcbnew filled polygons: outlines per layer, vias/pads per outline, opening test r = 0.25/0.35/0.5 mm, probe rows | see polygon table |
| Antenna keep-out | J2 rule area (x 147.62..167.62, y 118.2..128.35, F.Cu+B.Cu): tracks, vias, pads, 800 fill samples per layer | no fill, no via, no track inside; one track 0.23 mm outside the edge (A-01) |
| Courtyard gaps | pairwise `Collide` bisection | min 1.10 mm (C1-F1); every pair >= 1.0 mm |
| Edge distances | courtyard bbox to board bbox | parts >= 3 mm except J1 (overhang, by design), J5 header (courtyard 1.79, pads 2.7), J2 USB end 0.38 (X-01), J4 placeholder 1.09 (X-04), D4/D5/D6 courtyard 2.88 (pad edge 3.00). H1..H4 centres 4.0 mm from the edges |
| Silk | pcbnew text bboxes, `kicad-cli pcb export pdf` 500 dpi crops, 3D render | see designator table |
| 3D models | model path exists, offsets read | every footprint has a model except H1..H4, TP1..TP7, LOGO1 (no body); top and iso renders: aligned except J1 (A-08) |
| J1 vs drawing / stock | C19077347 drawing (rendered), KiCad stock `DSUB-15_Pins_Horizontal_..._EdgePinOffset7.70mm_...` | pad numbering and positions identical to stock (pitch 2.77/2.84, offset 1.385, 7-pin row nearest the flange); pin hole 1.1 (drawing 1.09); locks 33.32 (stock 33.30); flange 8.08 from the 7-pin row per drawing (stock 7.70). Board edge y = 151.58 + 10.92 = 162.50 = Edge.Cuts line. The drawing has no pin numbers: pin-1 side stays F-502 (check on the bought part) |
| J2/J3 | pad coordinates | J3 x = 150.000, J2 x = 165.240 -> 15.240 mm, same Y 103.200, both locked; 5V row right (J2), IO row left (J3), USB-C up at the top edge; nets match the schematic (J3.1 ESP_RX, .2 ESP_TX2, .3 ESP_RX2; J2.2 GND, J2.3 +3V3) |
| CHASSIS ring | graph of ring tracks, vias, pads | one closed loop per layer, 1.50 mm, centre 1.05 mm from the edge (copper 0.30 mm from the edge = DRC limit), 85 vias 0.8/1.3, pitch 3.00 (48) and 2.92/2.93 (34, corners), mask opened with 1.5 mm F.Mask/B.Mask lines. CHASSIS pads: J1 SH x2, H1..H4, R6.1; R6.2 = GND (single bond). No GND copper touches the ring (DRC clearance 0.5) |
| Via tenting / sizes | .kicad_pcb setup + via list | global tenting front + back yes (PCB-25). 0.6/0.3 signal/3V3 vias (7 on +3V3, 4 ESP_RX, 2 GPS_TX); GND 201 x 0.6/0.3 + 21 x 0.8/0.4 near U1 and the buck loop; ring 0.8/1.3 |
| Zone connection | pad overrides, via ring coverage | GND vias 222/222 direct connect (GND-07). Direct-connect pads (GND-06 exception): U1 tab and pin 5, C1..C5, C15, D2, D3; all other GND pads thermal relief |
| Schematic structure (B) | PDF export, page numbers, title blocks, drawing sheet | see (B) |

### (A) Findings

| ID | Severity | Location | Evidence | Fix |
| :--- | :--- | :--- | :--- | :--- |
| A-01 | MAJOR | RADIO_TX_232 F.Cu x 167.85, y 121.6..130.3; RADIO_RX_232 x 168.5, y 122.25..131.0; both also run y 121.1 / 121.75 from x 168.35 to 174 | Both RS232 traces (+-5.5 V swing) run directly along the right side of the SuperMini chip-antenna end: 0.23 mm outside the J2 keep-out edge (x 167.62), about 1.2 mm from the module edge. REQ-10 (mandatory: no copper near the chip antenna) and the PCB note "keep RS232 away from the ESP32 antenna" are not met; the keep-out has only 1.0 mm lateral margin and GND pour / C10 / C6 follow at about 2 mm | Re-route RS232 RX/TX out of the antenna zone (for example west of x 164.5), or widen the keep-out sideways and move the traces outside it; Manager decides if the lateral margin needs the user |
| A-02 | MINOR | F.Cu GND finger x 164.9..165.7, y 131.6..145.6 | 0.60 mm wide x 14 mm long dead-end copper strip between +3V3 (x 164.5) and RADIO_TX_232 (x 166.02), joined only at the top, no via. Above the 0.5 mm limit but needless (X-09, GND-08) | Re-space +3V3 / TX so the strip disappears or is >= 1.5 mm and stitched |
| A-03 | MINOR | F.Cu GND finger x 167.85..168.65, y 131.7..136.7 | 0.80 x 5 mm dead-end strip between RADIO_RX_232 and the +3V3 riser at x 169.2 | same as A-02 |
| A-04 | MINOR | F.Cu and B.Cu x 184.63..185.70, y 135.85..137.55 (0.98 mm2 each) | Small GND tooth joined to the pour only through one thermal spoke of J5 pad 3 (F.Cu outline 2, B.Cu outline 1, 0 vias): needless copper and a weak stub (X-09) | Remove it (local keep-out) or give J5.3 spokes only on the main-pour side |
| A-05 | MINOR | C4.2 GND via at (147.3, 143.6), 0.8/0.4 | Via annulus overlaps the pad C4.2 edge by 0.05 mm (pad to x 146.95, via edge 146.9): tented via partly inside the pad mask opening, solder can wick | Move the via >= 0.5 mm right (x >= 147.5) |
| A-06 | MINOR | Silk C7 / C8 | C7 label (175.25,133.09) is below C7; C8 label (172.40,132.91) is above C8 and 1.6 mm left of the part centre: both labels sit side by side between the two caps, association is ambiguous | Put C8 below or left so both labels are next to their part |
| A-07 | MINOR | Silk TP4 `GTX`, TP7 `ERX` | Both net labels sit in the space between TP4 and TP7; association ambiguous (other TP labels are right/below) | Put both on the same side, 0 deg |
| A-08 | MINOR | J1 3D model | Stock STEP has the flange 7.70 mm from the row, the footprint and board edge use the drawing value 8.08 mm; model offset (0,0,0) leaves the body 0.38 mm short of the edge line (LAY-34) | Set model offset y +0.38 mm |
| A-09 | INFO | PCB file | No explicit `(stackup)` block, only `(thickness 1.6)`; G0.5 stack-up (JLC 1.6 mm, 1 oz, HASL) not recorded in the board | Add at fab-file time |
| A-10 | INFO | J4 | Placeholder footprint and WRL (OPEN-02), courtyard 38.0 x 25.5 mm, 1.09 mm from the top edge (X-04); not releasable until the module is measured | Known, stays open |
| A-11 | INFO | H1..H4, TP1..TP7, LOGO1 | No 3D model (hole, bare pad, silk logo): nothing to model | none |
| A-12 | INFO | R2 (169.9,113.36), R5 (174.0,110.82) | Pull-ups are about 11..13 mm of trace from U2 T1IN/T2IN (note said near U2); static 10 k, low speed | none |
| A-13 | INFO | Right-angle bends | 90 deg corners: +3V3 (139.8,135.0), (149.0,145.0), (164.5,145.0), (169.2,136.4); GND (121.075,140.8), (122.475,143.8), (131.8,144.0), (145.2,143.6); RS232_RX2 (181.45,128.862). 45 deg is the default (LAY-24); none acute, none an acid trap | optional clean-up |

### Per-net track-width table (X-06)

| Net | Class | Width (mm) | Tracks | Width changes | Length mm | Vias |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| +3V3 | 3V3 | 0.60 | 54 | none | F 180.06 / B 9.96 | 7 x 0.6/0.3 |
| /Power/SW | SW | 1.50 | 4 | none | F 11.05 | 0 |
| /Power/VIN_F | VIN | 0.80 | 3 | none | F 9.74 | 0 |
| VIN | VIN | 0.80 | 11 | none | F 34.07 | 0 |
| VIN_RAW | VIN_RAW | 0.60 | 4 | none | F 23.42 | 0 |
| GND | GND | 0.50 | 28 | none | F 53.58 | 222 (201 x 0.6/0.3, 21 x 0.8/0.4) |
| CHASSIS_GND | Chassis | 1.50 | 190 | none | F 303.32 / B 299.42 | 85 x 0.8/1.3 |
| ESP_RX | Default | 0.30 | 17 | none | F 56.27 / B 6.69 | 4 |
| ESP_RX2 | Default | 0.30 | 5 | none | F 40.95 | 0 |
| ESP_TX2 | Default | 0.30 | 9 | none | F 47.46 | 0 |
| GPS_TX | Default | 0.30 | 15 | none | F 53.45 / B 3.88 | 2 |
| RADIO_RX_232 / RADIO_TX_232 | Default | 0.30 | 9 / 9 | none | F 42.70 / 41.38 | 0 |
| RS232_RX2 / RS232_TX2 | Default | 0.30 | 3 / 6 | none | F 11.87 / 12.50 | 0 |
| Net-(D4-A), (D5-A), (D6-A) | Default | 0.30 | 1 each | none | F 2.49 each | 0 |
| Net-(U2-C1+/C1-/C2+/C2-/VS+/VS-) | Default | 0.30 | 1/3/3/3/1/5 | none | F 2.33/4.88/3.02/3.02/5.44/4.55 | 0 |

B.Cu total = 9.96 + 6.69 + 3.88 = 20.53 mm = X-02 (20.5 mm accepted). VIN 0.8 and VIN_RAW 0.6 are different nets (fuse between them).

### REV-22 net-by-net list (`net | layer | x,y | issue | rule | fix`)

| # | net | layer | x,y | issue | rule | fix |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | RADIO_TX_232 / RADIO_RX_232 | F.Cu | 167.85,121.6..130.3 / 168.5,122.25..131.0 | RS232 traces along the chip-antenna end, 0.23 mm outside the keep-out (A-01) | REQ-10, SCH-16 | re-route / widen keep-out |
| 2 | GND | F.Cu | 164.9..165.7, 131.6..145.6 | 14 mm dead-end finger 0.6 mm wide (A-02) | X-09, GND-08 | widen or remove |
| 3 | GND | F.Cu | 167.85..168.65, 131.7..136.7 | 5 mm dead-end finger 0.8 mm wide (A-03) | X-09 | same |
| 4 | GND | F.Cu + B.Cu | 184.63..185.70, 135.85..137.55 | tooth fed by one spoke of J5.3 (A-04) | X-09, GND-06/08 | fix spokes |
| 5 | GND | F.Cu | 147.3,143.6 | via edge overlaps the C4.2 pad (A-05) | LAY-22, DFM | move via |
| 6 | +3V3 | F.Cu / B.Cu | 166.9,129.2 -> 169.2,129.2; 180.7,126.8 -> 180.7,130.0; 171.95,108.9 -> 171.95,113.36 | 3 B.Cu hops (9.96 mm) under UART/RS232 crossings (U2/J3 pin order) | LAY-16/17, accepted X-02 | none |
| 7 | ESP_RX | F.Cu / B.Cu | 147.7,113.36 -> 115.9; 175.18,121.6 -> 178.75,123.0 | 2 hops (cross GPS_TX at y 114.63 and +3V3) | LAY-16, accepted X-02 | none |
| 8 | GPS_TX | F.Cu / B.Cu | 175.82,120.3 -> 178.75,118.0 | 1 hop (3.88 mm) | LAY-16, accepted X-02 | none |
| 9 | ESP_RX2 | F.Cu | 150.33,108.28 -> 176.6,109.55 | 25 mm run between the J2/J3 pin columns, 0.27 mm track-to-pad at J2 pins 4/5 (DRC ok), ratio 1.32 | LAY-23 | none |
| 10 | ESP_TX2 | F.Cu | 148.9,105.74 -> 148.4,111.59 -> 174.82,112.09 | leaves left of the J3 column, crosses it between pins 4/5 (pin order forces a crossing), ratio 1.26 | LAY-23 | none |
| 11 | +3V3 (FB tap) | F.Cu | 138.3,130.9 -> 124.2,130.4 -> 123.0,131.6 | FB tap from the C3/C4 node runs 17 mm above L1/D3, >= 1.7 mm from the SW pads | LAY-10 | none |
| 12 | VIN_RAW | F.Cu | 152.17,151.58 -> 151.67,156.5 -> 136.86,156.5 -> 134.4,154.04 | 14.8 mm straight run under the F1 holder body, 6 mm from the edge | LAY-23 | none |
| 13 | VIN | F.Cu | 119.53,136.7 -> 143.8 -> 146.3 -> 126.4,144.0 | U1.1 -> C2 -> C15 -> C1, 0.8 mm, no stub | LAY-10/25 | none |
| 14 | /Power/SW | F.Cu | 121.15,135.0 -> 131.05,135.0 | 1.5 mm, wider than the U1.2 pad (1.1) but 0.4 mm to pins 1/3, DRC ok | LAY-10 | none |
| 15 | all other nets | F.Cu | - | no stub, loop, acute angle, track between small pads or extra via | LAY-22/23 | none |

Buck hot loop (measured pad to pad): U1.1 -> C2.1 4.4 mm, U1.1 -> C15.1 7.1 mm (SCH-16 says C2 and C15 closest: C2 is closest, C15 second), U1.2 SW -> D3.1 5.7 mm, D3.2 GND has a direct 2 mm track + 0.8 via, U1 tab and loop GND pads direct connect, no signal under L1/SW. Acceptable for Hobby at 0.5 A.

### Polygon check per layer

| Layer | Fill outlines (mm2) | Floating islands | Slivers < 0.5 mm | Narrow necks 0.5..0.8 mm | Starved thermal | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| F.Cu GND | 7 (2638, 456, 172, 92, 47, 23, 0.98) | 0; every outline has GND vias/pads except the 0.98 tooth (A-04) | 0 (zone min width 0.5; DRC copper_sliver 0) | A-02, A-03 | 0 (DRC, min 2 spokes) | no pour in the keep-out; no copper touches the ring |
| B.Cu GND | 3 (4075, 216, 0.98) | 0; outline 2 (module interior, 216) has 4 vias + J2.2; outline 1 = the tooth | 0 | none | 0 | keep-out void y 118.2..128.35 as designed |

### Designator and silk check list (every part)

Rule: 1.0 mm / 0.15 mm, rotation 0 deg, order above -> below -> left. 47 designators visible (LOGO1 hidden: board-only logo), all rotation 0 (no 90 deg, none upside down).

| Position used | Parts |
| :--- | :--- |
| above | C1, C2, C3, C5, C6, C8*, C9, C10, C11, C12, C13, C14, D1..D6, F1, H1, H2, J1, J4, J5, L1, R1..R6, TP1..TP7, U1, U2 |
| below (fallback) | C4, C7, C15, H3 (above is the edge), J2, J3 (below the pin row; above is the USB edge) |
| left (2nd fallback) | H4 (below is taken by the D4 label) |

(* C8 is 1.6 mm left of the part centre, A-06.) Other silk text, all 0 deg, 1.0/0.15 mm: board code `ASELGATE-4021-R01`, date, `TA2DOU - by Dogu`, warning (X-10, directly below the module, outside the keep-out), TP labels `VIN 3V3 GND R-TX R-RX GTX ERX`, J5 `TX RX GND`, `DB15 RADIO`, J2/J3/J4 pin legends. J4 pin legends are stored at 180 deg in the rotated J4 footprint but plot upright (PDF and 3D checked). X-08: `PWR`, `GPS`, `RADIO` knock-out (inverse) below their LED and `DEBUG` under the group: PASS. Silk-to-pad, mask, edge and silk-to-silk DRC = 0.

### G0.5 and other re-checks

- Outline 88.0 x 62.5 mm, 4 corners R2.0, 2 layers, 1.6 mm. 4 x M3 (3.2) at 4.0 mm from the edges, 9 pads each (hole + 8 stitching vias) on CHASSIS_GND. Logo 6.0 x 2.2 mm at (156.0, 140.6), more than 15 mm from the antenna.
- J2/J3 exactly 15.240 mm and same Y: PASS. USB-C at the top edge (J2 courtyard 0.38 mm from the edge, X-01): PASS.
- Courtyard gaps >= 1.10 mm (PCB-23 Low): PASS. REQ-08 probe pads TP1..TP7: PASS. X-05 three LEDs on one edge: PASS.
- Buck notes: U1 tab 9.4 x 10.8 mm GND on top pour, 21 GND power vias around it (none under the tab, no via in pad): PASS.

### (B) Schematic delta (v1.64 restructure)

- Electrical: PASS, by netlist comparison (50/50 components, 47/47 nets identical; same sheet membership; ERC 0/0).
- SCH-09: TOP LEVEL uses sheet symbols with hierarchical ports for the 4 interface nets (RADIO_RX_232, RADIO_TX_232, RS232_TX2, RS232_RX2); power rails go through power symbols (no ports); Cover and Contents have no ports. PASS.
- SCH-13: no differential pair; contents note 6 says so. PASS (N/A).
- SCH-14: all six sheets use `hfa-title-block.kicad_wks` (set in the .kicad_pro), A4, title, code `ASELGATE_4021`, rev R01, variant, sheet x/6, date, designer and checked by `TA2DOU - Dogu` (user rule, never "AI"), DOU logo in each title block. Company empty (optional per sheet-templates README). PASS.
- SCH-15: page order Cover 1, Contents 2, TOP LEVEL 3, Power 4, RS232 & Modules 5, Connector & Test 6; Cover has logo top left, project name, code/rev/variant, designer/date, 3D render box and revision history; Contents table matches the sheets and the real part placement. PASS. INFO: the cover render is a draft top view and must be refreshed after the PCB review PASS (and after the A-01 rework); no company line (company not given).

### Verdicts

- (A) PCB layout: REWORK. 1 MAJOR (A-01), 7 MINOR (A-02..A-08), INFO A-09..A-13. The rest (one width per net, routing geometry, keep-out contents, CHASSIS ring and single R6 bond, J1/J2/J3, courtyards, 3D, DRC) passes with the evidence above.
- (B) Schematic structure delta: PASS (no electrical change).
- Not covered (needs the user or the physical part): J1 pin-1 side (F-502), F1 pin section (F-503), SuperMini and GY-NEO6MV2 dimensions (OPEN-02). This entry records no approval and no PASS in `workflow-state.json`.

## HW-022 PCB + SCH-structure review #1 (R01)

Reviewer #1 (depth High), independent of Reviewer #2 (HW-023 section not read). Scope: (A) full PCB layout incl. REV-21 and REV-22; (B) schematic delta of the v1.64 restructure. Revision: R01, uncommitted working tree on top of `caacb5c`. No design file was changed.

Checks run (real tools): `kicad-cli 10.0.8 pcb drc --severity-all --schematic-parity` on the working board (8 excluded `pth_inside_courtyard` J3-in-J2, 3 `missing_footprint` warnings FC1/M1/M2, 0 unconnected, 0 other); DRC with `--refill-zones` on a scratch copy and a pcbnew `ZONE_FILLER` refill (fill unchanged: F.Cu 3428.06 mm² / 7 polygons, B.Cu 4292.87 mm² / 3 polygons, so zones are up to date); pcbnew scripts for per-net widths, lengths, vias, corners/acute angles, dangling ends, loops and overlapping segments, pad-to-track clearances, via-in-pad, pairwise courtyard gaps, part-to-edge, zone polygons per layer, footprint keep-outs, 3D model list/offsets; candidate "above" designator positions checked by DRC on scratch copies; SVG/PNG plots of F.Cu, B.Cu, F.Silkscreen+F.Mask and `kicad-cli pcb render` top/iso; XUNPU C19077347 and EATS C55232906 drawings vs footprints; KiCad stock `DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm` footprint and STEP (flange plane y = 10.54); `kicad-cli sch export netlist` of `caacb5c` (git archive) and of the working tree, diffed per component/field/net; `sch erc` on both (0/0) plus a scratch ERC with `four_way_junction` enabled; sheet files, title blocks, page numbers and the Review/R01 SCH PNG pages.

### Findings

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW022-R1-F01 | MAJOR | PCB R01 / R6 pad 1 (176.175, 147.30) | CHASSIS_GND track 1.50 mm wide (176.175,147.3 to 151.2) ends on an 0603 pad 0.80 × 0.95 mm; the track copper is wider than the pad, extends 0.35 mm past it on both sides and comes within 0.50 mm of pad 2. Pad 1 is tied by this wide track to J1.SH (Ø4 pad) and the ring (heavy thermal mass); pad 2 has a 0.5 mm track + thermal pour. LAY-22 (trace narrower than the pad, symmetric entry) and X-06 (neck-down at the pad) not applied; tombstone/solder risk on PCBA | Neck down CHASSIS_GND to ≤ 0.5 mm for the last ≤ 0.5 mm at R6.1 with its own narrow DRC rule (X-06), or route 0.5 mm from R6.1 to J1.SH | OPEN |
| HW022-R1-F02 | MINOR | PCB R01 / U2 pins 15, 16 (173.225 / 172.575, 123.138) | U2 TSSOP pads are 0.40 mm wide (0.65 pitch). GND track 0.50 mm on U2.15 and +3V3 track 0.60 mm on U2.16 are wider than the pads; measured GND-track clearance to U2.14 (RADIO_RX_232, ±5.5 V) and U2.16 = 0.2008 mm (= minimum). Bridging risk at the fine-pitch pins | X-06 neck-down: 0.3 mm inside the U2 courtyard (own narrow rule), or enter the pads with 0.3 mm | OPEN |
| HW022-R1-F03 | MINOR | PCB R01 / D4, D5, D6 courtyard right edge 185.22 | Courtyard 2.78 mm from the right board edge (188.0); G0.5/PCB-24 is ≥ 3 mm for SMD with exceptions only for J1, J5 and antenna ends. X-05 asks for the LEDs at an edge but no distance exception is recorded | Move the LED group ≥ 0.22 mm left (R1/R3/R4 must move too to keep ≥ 1.0 mm gaps) or record a user exception under X-05 | OPEN |
| HW022-R1-F04 | MINOR | PCB R01 / C7, C4, C8 designators | X-07 order above → below → left: "C7" is below C7 and "C4" below C4, but DRC on scratch copies with C7 ref at (174.85,130.40) and C4 ref at (142.50,139.30) gives no silk error, so "above" fits. C7 (below C7) and C8 (above C8, shifted 1.6 mm left) share the strip between the two caps; "C7" sits 1.2 mm from C8 and 1.4 mm from C7, so it is ambiguous. Other fallbacks verified as justified: C15 above clashes with C2 silk (0.114 mm), H4 below clashes with the D4 ref (0.106 mm), J2/J3 above falls in the ring mask opening | Put C7 and C4 designators above their parts; re-check C8 after that | OPEN |
| HW022-R1-F05 | MINOR | PCB R01 / J1 3D model | The working tree changed the J1 model offset from (0, −0.38, 0) at `caacb5c` to (0, 0, 0). Stock STEP flange back face is at y = 10.54 from pin 1 (EdgePinOffset 7.70); the XUNPU footprint/drawing edge is 2.84 + 8.08 = 10.92. The model now sits 0.38 mm inside the board edge (LAY-34 model aligned to footprint) | Restore offset y = −0.38 mm (or use a XUNPU STEP) and re-render | OPEN |
| HW022-R1-F06 | MINOR | PCB R01 / GND via (147.30, 143.60) at C4 pad 2 | Via Ø0.8 overlaps the C4.2 pad (pad ends at x 146.95, via copper starts at 146.90): via partly inside the pad / mask opening (LAY-22, DFM-03 no via-in-pad) | Move the via ≥ 0.25 mm right (e.g. x 147.55) | OPEN |
| HW022-R1-F07 | MINOR | PCB R01 / GND pour F.Cu + B.Cu, bbox (184.63, 135.85)–(185.70, 137.55) | Both layers keep a 0.98 mm² GND fragment between J5.2/J5.3 and the zone outline, connected only through a J5.3 thermal spoke, no via: a dead-end sliver, not a meaningful pour (X-09, GND-08) | Remove it (small keep-out or move the zone outline) or stitch it | OPEN |
| HW022-R1-F08 | MINOR | PCB R01 / RADIO_TX_232, RADIO_RX_232 x 167.85 / 168.50, y 121.1–130.3 | The two RS232 lines (±5.5 V) run along the ESP32 antenna keep-out: track edge 0.08 mm from the keep-out edge (x 167.62) for about 7 mm beside the antenna end, plus the 121.1/121.75 horizontals. PCB notes (SCH-16): "keep RS232 away from the ESP32 antenna" | Route the pair down the right side of U2/C6–C10 or leave ≥ 2–3 mm from the keep-out; otherwise record acceptance | OPEN |
| HW022-R1-F09 | MINOR | PCB R01 / routing corners | 90° corners in free routing (LAY-05): +3V3 at (169.2,136.4), (164.5,145.0), (149.0,145.0); RS232_RX2 at (181.45,128.862). Other 90° points are inside pads (C2.2, C15.2, C1.2, C4.2, C3.1) and are fine | Chamfer to 45° | OPEN |
| HW022-R1-F10 | MINOR | PCB R01 / +3V3 (140.3,146.6) → (149.0,146.1) → (149.0,145.0) | Jog down to y 146.6 and back to 145.0 is forced by the second C4 GND via at (145.2,145.6); C4.2 already has a via at (147.3,143.6) (LAY-23 needless bend) | Remove/move the (145.2,145.6) via and run +3V3 straight at y 145.0 | OPEN |
| HW022-R1-F11 | INFO | PCB R01 / +3V3 U2-to-LED spine | Path from (169.2,129.2) via y 136.4 → x 180.7 → B.Cu → (177.85,126) is about 31 mm for about 9 mm direct (> 1.5×, LAY-23). Caused by U2/C7–C9 and the UART crossings; consistent with the X-02 B.Cu trade-off; DC drop negligible | No action unless the Designer finds a shorter path without more B.Cu | OPEN |
| HW022-R1-F12 | INFO | PCB R01 / parity | `missing_footprint` warnings FC1, M1, M2 (BOM-only symbols) | Set "Exclude from board" on these symbols or exclude the warnings with a comment | OPEN |
| HW022-R1-F13 | INFO | PCB R01 / 3D | No 3D model: H1–H4 (holes), TP1–TP7 (copper pads), LOGO1, FC1 cartridge (hand-inserted). GY-NEO6MV2 is a placeholder WRL (OPEN-02). These are not real parts; LAY-34 list for the user | List in the PCB summary | OPEN |
| HW022-R1-F14 | INFO | PCB R01 / net classes | VIN_RAW (unfused, J1.2 → F1.1, 23.4 mm) class is 0.6 mm while downstream VIN_F/VIN are 0.8 mm; adequate for ≤ 1 A / 500 mA fuse | Optional: VIN_RAW to 0.8 mm | OPEN |
| HW022-R1-F15 | INFO | PCB R01 / cleanup | Needless collinear split on /Power/SW at (123.6,135.0); track ends off pad centre: TP1 end 0.05 mm inside the pad edge (104.7,138.7), J4.1 0.65 mm, C3.1 1.35 mm, U2.16 0.125 mm (all connected) | Run Cleanup Tracks & Vias; centre the TP1/J4.1 entries | OPEN |
| HW022-R1-F16 | INFO | Review/R01 renders, cover | PCB PNG/3D renders and `_PCB-DRC.rpt` are from 13:30, the board was saved 13:53; the cover sheet already carries the top 3D render although SCH-15 places it after the PCB review PASS | Re-export renders and the cover image after the fixes and PASS | OPEN |
| HW022-R1-F17 | INFO | SCH (pre-existing, also at `caacb5c`) | With `four_way_junction` enabled, ERC reports 2: R6 pin 2 / #PWR38 at (86.36,121.92) on Connector & Test and C12 pin 1 with a zero-length wire at (76.20,152.40) on RS232 & Modules (SCH-10). KiCad ignores this check by default | Clean at the next schematic touch | OPEN |
| HW022-R1-F18 | INFO | SCH TOP LEVEL | Global labels with junction dots added on the four sheet-pin links (keeps the baseline net names); redundant with the wires (SCH-09). Company field blank on cover/title block (optional per template) | None required | OPEN |

### REV-22 routing list (Reviewer #1)

`net | layer | x,y | issue | rule | fix`

- CHASSIS_GND | F.Cu | 176.175,147.3 | 1.5 mm track onto 0603 R6 pad, wider than the pad | LAY-22, X-06 | neck-down rule at R6.1 (F01)
- GND | F.Cu | 173.225,123.138 | 0.5 mm onto 0.40 mm TSSOP pad, 0.2008 mm to U2.14/U2.16 | LAY-15/X-06, LAY-22 | 0.3 mm neck-down inside U2 courtyard (F02)
- +3V3 | F.Cu | 172.45,123.138 | 0.6 mm side entry onto 0.40 mm U2.16 pad | LAY-15/X-06 | neck-down (F02)
- GND | F.Cu | 147.3,143.6 | via overlaps C4.2 pad edge | LAY-22, DFM-03 | move via (F06)
- RADIO_TX_232 / RADIO_RX_232 | F.Cu | 167.85–168.5, 121.1–130.3 | runs 0.08 mm from antenna keep-out | PCB notes, RF-B | reroute (F08)
- +3V3 | F.Cu | 169.2,136.4 / 164.5,145.0 / 149.0,145.0 | 90° corners | LAY-05 | 45° (F09)
- RS232_RX2 | F.Cu | 181.45,128.862 | 90° corner | LAY-05 | 45° (F09)
- +3V3 | F.Cu | 140.3–149.0, 146.6 → 145.0 | jog forced by extra GND via (145.2,145.6) | LAY-23 | remove via, straight run (F10)
- +3V3 | F.Cu/B.Cu | 169.2,129.2 → 180.7,126.8 | about 31 mm detour, > 1.5× | LAY-23 | accepted trade-off X-02 (F11, INFO)
- /RS232 & Modules/ESP_RX | F.Cu/B.Cu | 175.175,123.1 → 150.0,103.2 | 63 mm for 32 mm straight (1.96×), 4 vias | LAY-23 | already accepted under X-02 (≤ 70 mm, 20.5 mm B.Cu); no action
- /Power/SW | F.Cu | 123.6,135.0 | collinear split, no node | LAY-29 cleanup | merge (F15)
- No acute angles, no dangling ends, no loops, no overlapping segments, no 0402 parts, no diff/HS/RF traces (module antennas only). SW node 1.5 mm, about 9.9 mm straight U1.2 → L1.1 with a 1.15 mm D3 tap; hot loop C2 → U1.1 → U1.2 → D3.K, D3.A → C2.2 all on top, about 26 mm² enclosed; FB tapped at the C3.1 pad edge, about 1.9 mm from the SW pad; no signal under L1/SW.

### Per-net track width (measured; DRC min = max rules in `.kicad_dru` pass)

| Net | Class | Width(s) mm | F.Cu / B.Cu length mm | Vias | Width change |
| :--- | :--- | :--- | :--- | :--- | :--- |
| +3V3 | 3V3 | 0.60 | 180.06 / 9.96 | 7 × 0.6/0.3 | none (wider than U2.16 pad, F02) |
| GND | GND | 0.50 | 53.57 / 0 | 222 (0.6/0.3 stitching, 0.8/0.4 at buck) | none (wider than U2.15 pad, F02) |
| VIN | VIN | 0.80 | 34.07 / 0 | 0 | none |
| /Power/VIN_F | VIN | 0.80 | 9.74 / 0 | 0 | none |
| VIN_RAW | VIN_RAW | 0.60 | 23.42 / 0 | 0 | none |
| /Power/SW | SW | 1.50 | 11.05 / 0 | 0 | none |
| CHASSIS_GND | Chassis | 1.50 | ring on both layers + J1.SH/R6 links | 84 × 1.3/0.8 | none (wider than R6 pad, F01) |
| ESP_RX | Default | 0.30 | 56.27 / 6.69 | 4 | none |
| ESP_TX2 | Default | 0.30 | 47.46 / 0 | 0 | none |
| ESP_RX2 | Default | 0.30 | 40.95 / 0 | 0 | none |
| GPS_TX | Default | 0.30 | 53.45 / 3.88 | 2 | none |
| RADIO_TX_232 / RADIO_RX_232 | Default | 0.30 | 41.39 / 42.70 | 0 | none |
| RS232_TX2 / RS232_RX2 | Default | 0.30 | 12.50 / 11.87 | 0 | none |
| Net-(U2-C1+/C1−/C2+/C2−/VS+/VS−) | Default | 0.30 | 2.33 / 4.88 / 3.02 / 3.02 / 5.44 / 4.55 | 0 | none |
| Net-(D4-A/D5-A/D6-A) | Default | 0.30 | 2.49 each | 0 | none |

B.Cu total 20.53 mm = X-02 record (20.5 mm). No width change at any via or mid-route.

### Designator / silk check (all F.Silkscreen, 1.00 mm / 0.15 mm, 0°, visible except LOGO1 which is board-only)

Above: C1, C2, C3, C5, C6, C9, C10, C11, C12, C13, C14, D1, D2, D3, D4, D5, D6, F1, H1, H2, J1, J4, J5, L1, R1, R2, R3, R4, R5, R6, TP1–TP7, U1, U2; C8 above but shifted 1.6 mm left. Below (fallback): C15 (justified), H3 (board edge), J2, J3 (ring mask opening above), C4 and C7 (not justified, F04). Left: H4 (justified). All other silk text is 0° (board code, date, signature, warning, TP/J5/J1 labels, inverse PWR/GPS/RADIO/DEBUG per X-08). J4 pin labels are stored at 180° but plot upright (keep-upright). DRC silk_overlap / silk_over_copper / silk_edge_clearance (errors): 0. Warning text below the ESP32 module per X-10.

### Polygon check

| Layer | Polygons (mm²) | Result |
| :--- | :--- | :--- |
| F.Cu GND | 2638.07 main · 455.52 (inside 3V3 loop, 19 vias) · 172.02 (right top, 9 vias) · 91.85 (between J2/J3, 4 vias) · 46.76 (C8/C9, 2 vias) · 22.86 (under U2, 2 vias) · 0.98 (J5 sliver, no via, F07) | Islands removed (mode always), min width 0.5 mm so no neck < 0.5 mm; DRC starved_thermal (error, ≥ 2 spokes) 0, isolated_copper 0 |
| B.Cu GND | 4075.47 main · 216.42 (between J2/J3 under the module, 4 vias) · 0.98 (J5 sliver, F07) | As above |

Antenna keep-out (J2 footprint rule area, F.Cu + B.Cu, (147.62,118.20)–(167.62,128.35), no tracks/vias/pour): no copper except the module header pads J2.7/J2.8/J3.7/J3.8 (unconnected). Buck high-current pads use direct connect, other pads thermal, vias solid (GND-06/07).

### Other re-checks

- G0.5: 2-layer FR-4 1.6 mm, outline 88.0 × 62.5 mm, 4 × R2 arcs; 4 × M3 Ø3.2 PTH 4.0 mm from the edges on CHASSIS_GND with Ø7 keep-out; ring 1.50 mm on both layers, copper 0.30 mm from the edge, open mask (F/B.Mask 1.5 mm strips), stitching vias 0.8 mm drill at 3.00 / 2.925 mm; R6 is the only GND–CHASSIS_GND part (DRC shows no short); all vias tented except the ring strip; logo, board code + date, signature and labels present. Courtyard gaps all ≥ 1.10 mm (Low ≥ 1.0 OK). Edge: J1/J5/J2 (USB-C)/J4 (X-04 1.0 mm) per exceptions; D4–D6 2.78 mm (F03).
- J1: pads, the 2.77/2.84/1.385 grid, SH Ø3.2 at 33.32 mm and the edge at 8.08 mm from row 9–15 match the XUNPU drawing; pad positions are identical to the KiCad stock male footprint; board edge (162.50) = flange line (154.42 + 8.08). Male face pin 1 left on the wide row is consistent (the drawing has no numbers, so the F-502 bench check stays).
- J2/J3: J3 pin 1 exactly 15.24 mm left of J2 pin 1, same Y 103.20, both locked; 5V row on the right; module top 0.78 mm inside the top edge, USB-C at the edge; IO5/IO6/IO7 on J3.1–3 as REQ-03/11.
- F1: pitch 22.30, body 28.14 × 9.80 centred on the pins, 3.0 mm from the edge (F-503 drill still open).
- (B) Netlist `caacb5c` vs working tree: 50 = 50 components, all values, footprints and fields identical, sheet paths identical, 47 = 47 nets with identical names and node sets, so there is no electrical change. ERC 0/0 on both. SCH-15 order: Cover 1/6, Contents 2/6, TOP LEVEL (root) 3/6, Power 4/6, RS232 & Modules 5/6, Connector & Test 6/6; the cover layout matches the sheet-template positions; the Contents table matches the sheets. SCH-14: all six sheets A4, same title block, DOU logo, code/rev/variant/designer/checked by "TA2DOU - Dogu" (company blank, optional). SCH-09: hierarchical ports with consistent directions on both sheet symbols, power via power symbols, no global labels on sub-sheets. SCH-13 N/A (no diff pairs, noted on Contents).

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB layout (A) incl. REV-21, REV-22 | R01 working tree on `caacb5c` | DRC clean, zones current; F01 MAJOR + F02–F10 MINOR open | REWORK |
| Schematic structure delta (B) | R01 working tree on `caacb5c` | Netlist identical to `caacb5c`; SCH-09/13/14/15 met; INFO only | PASS |

## HW-028 Schematic review #1 (R01, LMR51420 + TP8/9)

Reviewer #1 (depth High), independent of Reviewer #2 (other HW-028 section not read). Scope: schematic delta of the uncommitted working tree against `caacb5c` (HEAD): HW-027 buck LMR51420YDDCR on sheet 4 Power, HW-025 GND test points TP8/TP9 on sheet 6, regression check of the v1.64 structure. PCB not in scope. No design file was changed.

Checks run (real tools): `git archive HEAD Hardware` into a scratch folder; `kicad-cli 10.0.8 sch export netlist` (kicadxml) of HEAD and of a scratch copy of the working tree, diffed per component/field/pin/net with a script; `kicad-cli sch erc --severity-all` on the working tree (0 errors, 0 warnings); TI SLUSEF6C (LMR51420, Nov 2022) and SLUSEF4A (LMR51430) text-extracted and read (pin table 6-1, 7.1, 7.3, 7.5, 7.6, 8.3.2/8.3.3, Tables 9-1/9-2, 9.2.2.4–9.2.2.7); KiCad 10 stock `TSOT-23-6` and `L_Sunlord_MWSA0503S` pad numbering; `Hardware/tools/jq.py` JLC lookup of C5383002, C5210749, C408409, C475518, C45783, C602037, C13585, C116702, C25808, C114607, C22967, C114614, C14663; symbol fields on power.kicad_sch; Review/R01 SCH-p4/p6 PNG and SCH.pdf page 4 text; cover/contents texts; README REQ-02 and PCB notes; Review/R01 BOM-draft and other BOM files.

### Netlist delta (`caacb5c` → working tree)

Only intended changes: U1 LM2596S-3.3/TO-263 → LMR51420YDDCR/TSOT-23-6 (1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 CB); D3 removed; L1 100 µH → 3.3 µH MWSA0503S (same nets SW / +3V3); C3/C4 220 µF electrolytic and C5 100 nF → 3 × 22 µF/25 V 0805 on +3V3; new C16 10 µF/50 V (VIN–GND), C17 100 nF (CB–SW), R7 120k (+3V3–FB), R8 27k (FB–GND), TP8/TP9 on GND; new nets /Power/FB and Net-(U1-CB). No other component, field, pin or net changed. Sheet order Cover 1/6, Contents 2/6, root 3/6, Power 4/6, RS232 & Modules 5/6, Connector & Test 6/6 unchanged; title blocks unchanged; v1.64 structure not regressed.

### Design check against SLUSEF6C

| Item | Evidence | Result |
| :--- | :--- | :--- |
| Pinout / footprint | Table 6-1: 1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 CB = symbol pins and netlist; stock TSOT-23-6 pads 1–3 left, 4–6 right (standard SOT-23-6 order) | OK |
| EN tied to VIN | 6-1/8.3.3 "can be tied to VIN"; 7.1 VEN ≤ VIN+0.3 always met; UVLO 3.89–4.5 V << 10.65 V | OK |
| CB | C17 100 nF X7R 50 V CB–SW (9.2.2.7 ≥ 16 V X7R/X5R) | OK |
| Vout | 0.6 × (1+120/27) = 3.267 V; VREF 0.591–0.609 V; 7.6 PFM regulation −1.5/+2.5 %; 1 % divider ±1.63 % → 3.166–3.403 V vs 3.135–3.465 V (margins 31/62 mV). Recomputed 100k/22.1k: 3.453 V max (12 mV margin), so 120k/27k is the better centre; RFBT 120k slightly above the 10–100k recommendation, documented | OK |
| Inductor | 3.3 µH = Table 9-2 (1.1 MHz, 3.3 V); ΔiL 0.71 App at 15 V (KIND 0.36); JLC C408409: 3.3 µH 38 mΩ 5.5 A / 6 A; Isat 6 A > HS limit max 5.1 A (9.2.2.4) | OK |
| CIN | C15/C16 10 µF 50 V X5R 1206 (~4 µF each at 15 V) + C2 100 nF X7R 50 V + C1 100 µF 35 V bulk; ≥ 4.7 µF met; ratings > 29.2 V TVS clamp; VIN abs max 38 V > 29.2 V | OK |
| COUT / ripple / stability | 3 × 22 µF 25 V X5R 0805 (~39 µF effective, ~3× Table 9-2 2 × 10 µF); ripple ≈ 0.71/(8·1.1 M·39 µ) ≈ 2 mV; Eq. 14 step 0.3 A ≈ 28 mV; SLUSEF6C states no Cout maximum ("wide variety of LC filters"), internal compensation | OK (bring-up check, F04) |
| Min on-time | ton = 3.3/(29.2·1.25 MHz) ≈ 90 ns > 70 ns typ at the TVS clamp; 3.3/(15·1.1 MHz) = 200 ns at max steady VIN | OK |
| Thermal | 7.4 2-layer ~80 °C/W; loss ≤ 0.41 W (conservative estimate in note 8) → ΔT ≈ 33 °C; RDSON 0.12/0.07 Ω | OK |
| Back-feed (USB on, radio off) | 3V3 → L1 → HS body diode → VIN ≈ 2.7 V < UVLO; documented in note 10 (F-205 accepted) | OK |
| BOM | All buck parts Active, stocked (U1 14344, L1 19608, C3–C5 4.2 M, C15/C16 3.47 M, R7 813k, R8 533k); alternates checked in JLC (FXL0530-3R3-M same 3.3 µH 38 mΩ 5.5/6 A, CL21A226MAYNNNE, 1206X106K500NT, YAGEO R) | OK except F01 |
| Readability SCH-09..16 | Power sheet: input → buck → LED left-to-right, U1 pins named, FB/SW nets labelled, notes 1–10 cite SLUSEF6C sections; sheet 6 TP8/TP9 with group note | OK |

### Findings

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW028-R1-F01 | MINOR | SCH R01 / U1 Alt_DropIn field + BOM-draft | Alt_DropIn says LMR51430YDDCR is "drop-in ... same L/C/FB/CB parts", but SLUSEF4A 7.5 IHS_PK(OC) max 6.68 A > L1 Isat 6 A, which breaks the 9.2.2.4 rule "inductor saturation current must be higher than peak current limit" that note 6 uses for U1. Notes field admits it ("fault only"); the drop-in label is misleading (DFM-17) | Relabel as "pin/footprint drop-in; with LMR51430 use L with Isat ≥ 7 A (or accept fault-only saturation)" | OPEN |
| HW028-R1-F02 | MINOR | Project-README PCB notes (SCH-16) | Line "LEDs D4–D6 and TP1–TP7 ..." not updated for TP8/TP9; their placement (TP8 in the UART group TP4/TP7, TP9 in the radio group TP5/TP6, X-11) is only on the schematic note | Update the PCB notes before the re-layout (HW-026) | OPEN |
| HW028-R1-F03 | MINOR | Review/R01 `ASELGATE_4021-R01_BOM.csv/_Supplier`, `-AV-`, `-BV-` (14:31) | Older BOM exports still list LM2596/100 µH/D3; only `_BOM-draft.csv` (15:13) is current. Risk of using the wrong BOM | Regenerate or delete the stale BOM files at the next export | OPEN |
| HW028-R1-F04 | INFO | SCH R01 / C3–C5 | Effective Cout ~39 µF (+ C11/C13 and module caps downstream) is ~3× the TI table value; no maximum in SLUSEF6C and stability expected with peak-current-mode internal compensation, but not verified by simulation | Bring-up: 0→0.3 A load-step and ripple on scope (already in README bring-up checks) | OPEN |
| HW028-R1-F05 | INFO | SCH R01 cover | Cover 3D render is from the previous layout (TO-263 buck) | Update after the PCB re-layout and PCB review PASS (SCH-15) | OPEN |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta (HW-027 buck, HW-025 TP8/TP9, v1.64 regression) | R01 working tree on `caacb5c` | ERC 0/0; netlist delta = intended parts only; datasheet checks OK; MINOR F01–F03 (documentation/BOM labels), INFO F04–F05 | PASS |

## HW-029 Schematic review #2 (R01, LMR51420 + TP8/9)

Reviewer #2 of 2 (depth High), independent, clean context. Scope: schematic delta from `caacb5c` to the uncommitted working tree (U1 LMR51420YDDCR buck HW-027, TP8/TP9 HW-025, v1.64 structure regression only). PCB not in scope (buck intentionally unrouted). No design file modified.

### Checks run
- `kicad-cli` 10.0.8 netlist export (kicadxml) of `git archive HEAD` vs working tree; diffed component by component (value, footprint, fields) and net by net (own script, scratch folder).
- ERC on the working tree (all sheets, severity all): Cover 0, Contents 0, Top 0, Power 0, RS232 & Modules 0, Connector & Test 0.
- TI SLUSEF6C (LMR51420) and SLUSEF4A (LMR51430) PDFs downloaded and read: pin table, 7.1 abs max, 7.5/7.6 electrical, 8.3.2-8.3.4, 8.4, Table 9-2, 9.2.2.x, DDC0006A land pattern. KiCad stock `TSOT-23-6` pad geometry compared to DDC0006A.
- JLC lookup (`jq.py`) for C5383002, C5210749, C408409, C475518, C45783, C602037, C13585, C116702, C14663, C25808, C22967, C2836437 (library type, stock, description); also E96 alternates for the FB divider.
- Hand recalculation of Vout window, inductor ripple/peak, ton_min, ripple, load-step droop, Iin, thermal.
- Viewed `SCH-p4.png` (Power) and `SCH-p6.png` (Connector & Test); read all text blocks of Power, Top, Contents, Cover, Connector sheets; BOM-draft quantity check (55 netlist parts - 9 TP - 4 H = 42 = BOM qty 42).

### Netlist delta (`caacb5c` -> working tree)
- Components: removed D3 (SS34); added C16, C17, R7, R8, TP8, TP9 (55 vs 50 parts; TP8/TP9 `in_bom no`, on_board yes, same footprint as TP3). Changed: U1 (LM2596S-3.3 -> LMR51420YDDCR, TSOT-23-6), L1 100uH -> 3.3uH MWSA0503S, C3/C4 220uF electrolytic -> 22uF/25V 0805, C5 100nF -> 22uF/25V 0805; field/note-only changes on C1, C2, C15 (C15 stock). No other component changed.
- Nets: U1 pin map = 1 GND, 2 SW (L1.1, C17.2), 3 VIN, 4 FB (R7.2, R8.1), 5 EN (on VIN net), 6 CB (C17.1); R7.1 on +3V3, R8.2 on GND; C15/C16 VIN-GND; TP8, TP9 on GND. Old U1.4 (+3V3 sense) and D3 nodes gone. No net other than +3V3, GND, VIN, SW, plus new FB and Net-(U1-CB), changed; no interface net, J1/J2/J3/J4/J5/U2/LED/R1-R6 node changed. All differences intended.

### Design check against SLUSEF6C (independent recalculation)
| Item | Result |
| :--- | :--- |
| Pinout / symbol -> footprint | Symbol pins 1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 CB equal Table 6-1; TSOT-23-6 pad 1-3 left, 4-6 right (CCW) equal DDC top view. KiCad pads 1.325 x 0.6, c-c 2.275 vs TI example 1.1 x 0.6, c-c 2.7: both valid, IPC nominal, OK |
| EN to VIN | Allowed (8.3.3, Table 6-1: "can be tied to VIN"); EN max VIN+0.3 V always met; UVLO 3.89..4.5 V rising << 10.65 V min |
| VIN / TVS | D2 SMAJ18A clamp 29.2 V < 36 V recommended / 38 V abs max; C15/C16 50 V, C17 50 V, C1 35 V all > 29.2 V |
| CB | C17 100 nF X7R 50 V CB-SW (9.2.2.7: 0.1 uF >= 16 V) OK |
| FB divider | 0.6 x (1 + 120/27) = 3.267 V. VREF 0.591..0.609; system regulation -1.5 / +2.5 % (PFM) incl. VREF; 1 % divider +-1.64 %. Window 3.166 .. 3.404 V (my numbers equal the sheet note) vs 3.135 .. 3.465 V: PASS, margin 31 mV low / 61 mV high. RFBT 120k > 100k recommendation (8.3.2) but << 1 MOhm: acceptable |
| Inductor | 3.3 uH = Table 9-2 for 1.1 MHz / 3.3 V. dIL = 0.71 App at 15 V (K = 0.35, in 0.2..0.6); 1.03 App at L -20 %, 0.95 MHz; peak at 0.5 A about 1.0 A. Isat 6 A > HS limit max 5.1 A (9.2.2.4) OK. DCR 38 mOhm negligible |
| ton_min | D = 3.3/15 = 0.22 -> 200 ns >> 70 ns; at the 29.2 V clamp 103 ns still > 70 ns; Eq. 6 VIN_MAX 37.7 V OK |
| CIN | C15 + C16 2 x 10 uF/50 V X5R (~4 uF each at bias) + C2 100 nF + C1 100 uF: meets >= 4.7 uF (9.2.2.6) and 2x Vin rule (50 V on 15 V) |
| COUT | 3 x 22 uF/25 V X5R 0805, ~39 uF at bias (-40 % assumed, conservative) vs Table 9-2 2 x 10 uF; internally compensated, no upper limit stated; ripple 2 mV + ESR part, < 10 mVpp; load-step 0.3 A: 28 mV (Eq. 14); soft-start current (66 uF x 3.3 V / 4 ms) about 55 mA, no hiccup risk |
| Thermal | Loss at 0.5 A, 80 % eta = 0.41 W, 80 C/W 2-layer -> Tj about 103 C < 125 C; Iin 0.19 A vs fuse 500 mA OK |
| Back-feed (note 10) | VIN stays about 2.7 V < UVLO falling min 3.35 V when only the ESP32 USB LDO is present; EN = VIN so EN <= VIN+0.3 holds; plausible |
| LMR51430 drop-in claim | Same DDC package, pinout, VREF 0.591..0.609, 1.1 MHz, PFM (SLUSEF4A). Differences: HS limit max 6.68 A > L1 Isat 6 A (fault only, noted); TI Table 9-2 uses 2.2 uH at 3.3 V, 3.3 uH only lowers ripple. Claim holds. Same manufacturer, so not a true second source (DFM-14 "preferably") |

### BOM
All new/changed lines exist on JLC: U1 C5383002 Extended stock 14344 (TI datasheet orderable status Active/Production); L1 C408409 Extended 19608 (alt C475518 cjiang, 17032, same KiCad pads); C3-C5 C45783 Basic 4.2 M; C15/C16 C13585 Basic 3.5 M; C2/C17 C14663 Basic; R7 C25808, R8 C22967 Basic; alts present for every line. Stock numbers in the BOM are older snapshots but same order of magnitude; re-check before G1 (DFM-17). BOM-draft quantities match the netlist (42).

### Findings
| ID | Severity | Location | Evidence | Fix |
| :--- | :--- | :--- | :--- | :--- |
| S2-01 | MINOR | Power sheet note 7, `/Power/` text | "~21 mV with C11/C14 at the modules": C14 is 100 nF; the 10 uF parts are C11 and C13 (BOM and netlist) | Change to C11/C13 (numeric result unchanged) |
| S2-02 | MINOR | R7/R8, Power note 5, Top power tree | Worst-case window margin is 31 mV low (0.9 %); with the 0.3 A step and ripple the sheet itself gives 3.141 V vs 3.135 V (6 mV). All worst cases stacked, so unlikely, but thin. 100k/22k would break +5 % (3.465 V); 121k or 124k/27.4k E96 parts are Extended (+ fee) | Accept for Hobby profile (spec met on paper) and measure 3V3 on the first board; optional later R7 121k (C25809, Extended) to centre the window (3.24 .. 3.39 V). No action needed for PASS |
| S2-03 | INFO | `ASELGATE_4021-R01.kicad_sym` LMR51420 | Library default footprint `SOT-23-6` and filter `SOT?23*`; instance uses `TSOT-23-6` (correct) and ERC "footprint filter" check is ignored in the project, so nothing flags it | Set default footprint `Package_TO_SOT_SMD:TSOT-23-6` and add `TSOT?23*` filter at next library touch |
| S2-04 | INFO | `Review/R01/ASELGATE_4021-R01_BOM.csv`, `_BOM_Supplier.*`, AV/BV variants | Old LM2596-era outputs (14:31) still sit in Review/R01 next to the current `_BOM-draft.csv` | Regenerate or remove before release; not a schematic defect |
| S2-05 | INFO | Cover sheet | PCB 3D render is the pre-HW-027 layout (sheet already says to update after PCB review PASS); revision-history row "U1 alternate TI LM2596SX-3.3" is historical and superseded by the HW-027 row | None now; refresh render after re-layout |

No CRITICAL or MAJOR finding. v1.64 structure (Cover 1/6, Contents 2/6, TOP LEVEL 3/6, Power 4/6, RS232 5/6, Connector 6/6, hierarchical ports, no regression in net names) unchanged; SCH-09..16 met on Power and Connector sheets (no overlapping text, PWR_FLAGs clear, notes with datasheet section references, PCB notes in README current: hot loop, SW node, FB, EN, CBOOT).

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta (LMR51420 + TP8/TP9), Reviewer #2 | R01 working tree on `caacb5c` | Netlist diff intended only; ERC 0 on all sheets; datasheet recalculation agrees; S2-01/02 MINOR, S2-03..05 INFO | PASS |

## HW-031 PCB review #1 (R01 shrunk board)

Reviewer #1 (depth High), 2026-11-30. Scope: full PCB of the HW-026 shrink + LMR51420 buck routing + HW-030 LEDs outermost + X-12 J1 overhang; REV-21, REV-22; HW-026 schematic text-only check. Revision: R01 working tree on `68c9275` (uncommitted). Design files not modified.

### Checks run
- `kicad-cli pcb drc --severity-all --schematic-parity`: 0 errors, 0 unconnected, parity 0; 8 excluded `pth_inside_courtyard` (J3 pads in J2 module courtyard, HW-010) + 3 `missing_footprint` warnings (FC1, M1, M2 = board-less BOM items). Silk overlap / silk-over-copper / starved thermal are set to error in `.kicad_pro`.
- Netlist (kicadsexpr) of the working tree vs `git archive HEAD`: 55/55 parts, 49/49 nets, all node sets identical; only U1 `Alt_DropIn` / `Notes` field text changed. Power note 7 now says C11/C13 (closes S2-01); symbol default footprint `TSOT-23-6`, filter `TSOT?23*` (closes S2-03). Netlist unchanged.
- pcbnew (KiCad 10.0.8 Python): outline 61.15 x 57.90 mm, R2 corners; every footprint position / courtyard / pad-to-edge; all courtyard pair gaps; every track segment per net (width, layer, length, junction angles, dangling ends); vias; zone fill polygons per layer with via/pad count; in-memory refill (areas unchanged, fill is current); CHASSIS ring graph per layer, stitch pitch, mask openings; silk text bboxes and designator ownership.
- Renders: own SVG->PNG crops (F.Cu + silk + courtyard, B.Cu) of the whole board, buck, left/bottom-left, right LED/TP area, top strip; Review/R01 3D top / J1-overhang / USB-edge PNGs. XUNPU drawing C19077347 and TI SLUSEF6C 9.4.1, 9.4.1.1, 9.4.1.2, Fig. 9-10 read.

### Mechanical / placement (all PASS)
| Check | Measured |
| :--- | :--- |
| M3 holes >= 4 mm | H1..H4 centres exactly 4.00 mm from both edges; keep-outs 7 x 7 mm both layers |
| SMD >= 3 mm from edge | min pad-to-edge: D4/D5/D6 3.425, C13 3.45, R6 3.78, C14 3.85, R2 4.10; TP 4.25 |
| Medium courtyard >= 0.5 mm | min 0.51 (F1-J1, J1-J4, J2-J4); all others >= 0.60; overlaps only the documented low parts under J4 and C11/C12 under J2 |
| Tall parts | C1 (7.7 mm) 1.11 mm outside the J2 courtyard; F1 (13.3 mm) 0.61 mm outside J4; no hole / TP / LED under a module outline |
| J2/J3 | J3 x 135.98 = J2 x 151.22 - 15.24, same Y 103.20, both locked; 5V row (J2) on the right; module USB end at y 100.83 (0.83 mm inside the edge), USB-C model reaches the edge |
| Antenna keep-out | J2 rule area F+B.Cu, tracks/vias/pour not allowed: x 132.6..154.6 (module +-2.0), y 117.5..128.35 (module end +5.0); DRC clean = no copper inside. Nearest RS232 (RS232_RX2 x 123.4) 9.05 mm away. VIN x 132.05 runs 0.15 mm outside the keep-out (2.15 mm from the module) - OK |
| J1 overhang (X-12) | row 9-15 pads 2.03 mm inside the edge; SH 4.0/3.2 at x 104.25, y 112.29/145.61 (33.32 = drawing), 2.25 mm pad-to-edge; flange line 5.25 mm out (8.08 from row 9-15 per footprint), D-shell courtyard to x 88.205; ring neck 0.9 mm at x 100.35..101.25 (0.35 to edge, 0.78 to J1 pads); stock 3D model offset -0.38 aligns pin rows and holes (7.70+0.38 / 9.12+0.38) |
| CHASSIS ring | B.Cu closed loop; F.Cu closed loop + spurs to J1 SH x2 and R6.1 (0.5 neck); 1.5 mm, open mask F/B incl. the 0.9 neck; 52 vias 0.8/1.3 at 3.00-3.01 mm pitch (top, bottom, right); left side has no vias over the 32.8 mm J1 neck (neck too narrow; F/B joined by the J1 SH THT pads) - INFO. R6 is the only footprint with both GND and CHASSIS_GND pads |
| Test points (X-11) | power TP1/2/3 pitch 3.30; radio TP9/6/5 pitch 3.50; UART TP4/7/8 pitch 5.50; each group has a GND TP |
| LEDs (X-05/X-08) | D5 GPS / D6 RADIO / D4 PWR at x 157.25, nothing between them and the ring; inverse labels GPS, RADIO, PWR, DEBUG |
| 3D models | all BOM parts have a model and the files exist (stock STEP + 3 project WRL); H1-H4, TP, LOGO are board features without models (OK) |

### Per-net width table (X-06 / LAY-15)
| Net | Class | Widths found | Result |
| :--- | :--- | :--- | :--- |
| +3V3 | 3V3 0.6 | 0.6 F/B (177 mm); 0.3 x 0.88 mm at U2.16 | neck documented ("Neck U2.16"), extends 0.36 mm past the U2 courtyard (P1-11) |
| GND | GND 0.5 | 0.5 (34 mm); 0.3 x 1.24 mm U2.15 -> via | documented ("Neck U2.15"); whole pad-to-via stub (P1-11) |
| VIN | VIN 0.8 | 0.8 F/B; 0.5 x 1.31 mm U1.5 EN -> via | documented (EN_NECK) |
| /Power/VIN_F | VIN 0.8 | 0.8 | OK |
| VIN_RAW | VIN_RAW 0.6 | 0.6 | OK |
| CHASSIS_GND | Chassis 1.5 | 1.5; 0.9 x 26.7 mm F+B (J1 neck); 0.5 x 1.57 mm R6 | documented (RING_NECK, R6 neck) |
| /Power/SW | SW 1.5 | zone only, no tracks | OK |
| FB, CB, ESP_RX, ESP_RX2, ESP_TX2, GPS_TX, RADIO_RX/TX_232, RS232_RX2/TX2, Net-(U2-C1+/C1-/C2+/C2-/VS+/VS-), Net-(D4/5/6-A) | Default 0.3 | 0.3 only | OK |

No unexplained width change. B.Cu total 30.5 mm = X-02 accepted list (+3V3 12.65, RADIO_RX_232 5.32, ESP_RX 4.74, VIN 4.42, GPS_TX 2.05, ESP_TX2 1.35); each hop crosses an F.Cu trace (checked).

### Polygon check (GND-08, X-09)
- F.Cu GND: 15 fragments, island removal = always, min width 0.5 (no sliver < 0.5 possible), thermal 0.4/0.5, DRC starved-thermal clean. B.Cu GND: main 2245.6 mm2 + module-body area 207 mm2 (7 vias). SW zone 12.3 mm2. Fill is current.
- Single-via fragments: (108.6-111.2, 133.5-139.2) 12.8 mm2; (148.9-155.8, 132.6-137.2) 20.7 mm2; (102.3-106.8, 113.5-122.9) 26.4 mm2 (+ J1.1); (151.5-158.8, 102.3-110.0) 16.7 mm2 -> P1-08.
- B.Cu is cut under U1 by the VIN/EN hop (122.75,113.85)-(124.75,117.44), accepted in X-02; the top under-IC GND trace keeps the CIN loop closed.

### Buck vs TI SLUSEF6C 9.4.1 / SCH-16 PCB notes
| Item | Result |
| :--- | :--- |
| CIN placement | C2 2.1 mm from U1.3, then C16, C15 on the VIN chain; C2.2/C16.2/C15.2 tied to U1.1 by a top 0.5 mm trace under the IC (as TI Fig. 9-10); loop area about 4.6 mm2. PASS |
| CBOOT | C17 at U1.6/U1.2 (CB trace 2.25 mm). PASS |
| FB | R7/R8 next to U1.4, FB 1.7 mm to R8.1, 3.9 mm to R7.2, on the far side from SW. PASS except P1-05 |
| VOUT sense | R7.1 on the +3V3 spine at (127.35,110.1), about 30 mm of shared rail from COUT; spine at x 118.15 runs 0.7 mm beside the SW copper -> P1-04 |
| COUT ground | C3-C5 GND (and D2.2) on top fragment (118.7-131.4, 118.1-128.4), NOT joined on top to U1.1 / CIN GND; return via 2 vias -> B.Cu -> 1 via at U1.1 -> P1-01 |
| U1 heat sinking | U1.1 top copper 4.1 mm2 with 1 via (0.3 drill) vs note "generous pour, 4+ vias" and TI "array of heat-sinking vias" -> P1-02 |
| SW node | U1.2 -> L1.1 link 0.8 x 1.0 mm (short), but zone 12.3 mm2: 2.7 mm wide block around the 1.9 mm L1 pad + 2.25 x 2.6 mm arm to C17.2 -> P1-03 |

### Findings
| ID | Severity | Location | Evidence | Fix |
| :--- | :--- | :--- | :--- | :--- |
| P1-01 | MAJOR | Buck GND, F.Cu (118.7-131.4, 118.1-128.4) vs U1.1 (121.8,117.44) | COUT GND fragment (C3.2, C4.2, C5.2, D2.2, 5 vias) and the U1.1 fragment (4.1 mm2) are separate top polygons, split by the SW zone. TI 9.4.1: input and output capacitor grounding must be localized top-side planes that connect to the GND pin; 9.4.1.1: COUT closely grounded to the GND pin; SCH-16 note says the same | Join COUT GND to U1.1 GND on F.Cu (e.g. trim the SW zone per P1-03 and run GND copper left of L1/C17 after moving the +3V3 spine, or re-orient C3-C5) |
| P1-02 | MINOR | U1.1 GND | 1 GND via within 3 mm (120.95,116.3); SCH-16 note asks for 4+ vias and a generous pour | Add GND vias next to U1.1 once P1-01/P1-03 free the area |
| P1-03 | MINOR | /Power/SW zone (119.15-124.1, 116.6-121.2) | 12.3 mm2 vs L1.1 pad 4.75 mm2; note: "1.0-1.5 mm, smallest possible area"; TI 9.4.1.1 "just wide enough" | Shrink the zone to the L1.1 pad outline + 0.8 mm links to U1.2 and C17.2 |
| P1-04 | MINOR | R7.1 / +3V3 at (127.35,110.1); spine x 118.15, y 110.6-128.45 | Sense point is the GPS branch, not C3-C5 (SCH-16 note); TI 9.4.1.2 allows load sensing only if routed away from SW: spine edge 118.45 vs SW zone 119.15 = 0.7 mm over about 4.6 mm | Dedicated sense from the C4/C5 node, or keep load sensing but move the spine >= 1.5 mm from SW / GND between, and record the deviation |
| P1-05 | MINOR | /Power/FB at R8.1 (123.7,112.975) | Track (123.7,115.162)-(123.7,113.475) ends 0.5 mm off the pad centre and overlaps the R8.1 pad edge by 0.05 mm; diagonal to (124.2,112.975) clips the pad corner (LAY-22) | End the FB trace at the R8.1 pad centre, then R8.1 -> R7.2 |
| P1-06 | MINOR | Silk, designators running together (user check) | H3 (102.88-105.12) / J1 (104.87-106.84) bboxes overlap on the same baseline -> "H3J1"; R6 / TP9 gap 0.02 mm -> "R6TP9"; TP1-TP2-TP3 row + TP8 label "GND" (TP2/TP3 and TP3/GND bboxes overlap) -> "TP1TP2TP3GND"; C16 / C15 overlap -> "C16C15"; J5 ref left of J5 sits next to the TP5 pad and overlaps the "RRX" bbox | Move the J1 ref (e.g. right of the pin rows or at the SH end), R6 ref below/left of R6, TP8 "GND" label right of TP8 or TP refs spaced, C16 ref left of C16, J5 ref right of J5 |
| P1-07 | MINOR | Silk, ambiguous ownership | C7 ref (119.45,130.1) is 0.08 mm from the C3.1 pad vs 0.3 mm from C7; D4/D5/D6 refs sit directly above the R1/R3/R4 pads (0.16 mm); C14 ref spans C13; R6 ref printed over the GND via (108.8,151.0) | C7 ref beside C7; D4-D6 refs above the LED (fits, about 1 mm clear of the ring mask); shift the C14 ref right |
| P1-08 | INFO | GND F.Cu fragments listed above | 1 stitching via each (X-09 "stitched with vias") | Add a 2nd via each |
| P1-09 | INFO | GPS_TX F.Cu (132.85..138.15, 104.47..107.9) | U-detour of about 7 mm to cross J3 between pins 1/2 (bundle order ESP_RX, GPS_TX, ESP_TX2, ESP_RX2) | Accept (forced) or reorder the bundle |
| P1-10 | INFO | ESP_RX2 F.Cu (134.75,108.841)-(134.75,108.739) | 0.10 mm kink between two 45 deg segments | Merge into one 45 deg segment |
| P1-11 | INFO | +3V3 / GND necks at U2.16 / U2.15 | +3V3 0.3 continues 0.36 mm outside the U2 courtyard; GND 0.3 for the full 1.24 mm pad -> via; documented in `.kicad_dru` but longer than X-06 "<= ~0.5 mm" | Widen to the class width after the pad end |
| P1-12 | INFO | J4 over U1/L1 | GNSS module sits about 8.5 mm above SW/L1 (L1 MWSA molded/shielded; patch off-board) | Bring-up: check GPS C/N0 with the buck loaded |
| P1-13 | INFO | RS232_TX2/RX2 x 122.75/123.4; TP6/TP5 stubs | 0.35 mm gap over 22 mm; TP stubs 24/28 mm on RADIO_TX/RX_232 | Acceptable at RS232 rates |

### REV-22 routing list (`net | layer | x,y | issue | rule | fix`)
- GND | F.Cu | 118.7-131.4,118.1-128.4 | COUT GND not tied to U1.1 on top | TI 9.4.1, SCH-16, LAY-25 | P1-01
- GND | F.Cu | 121.8,117.44 | 1 via at the buck GND pin | SCH-16, TI 9.4.1 | P1-02
- /Power/SW | F.Cu | 119.15-124.1,116.6-121.2 | copper area 2.6x the pad | SCH-16, TI 9.4.1.1 | P1-03
- +3V3 (sense) | F.Cu | 127.35,110.1 / 118.15,116.6-121.2 | far sense point, 0.7 mm beside SW | SCH-16, TI 9.4.1.2 | P1-04
- /Power/FB | F.Cu | 123.7,113.475 | trace skims the R8.1 pad edge | LAY-22 | P1-05
- GPS_TX | F.Cu | 133.35-138.15,104.47-107.9 | U-detour about 7 mm | LAY-23 | INFO P1-09
- ESP_RX2 | F.Cu | 134.75,108.84 | 0.1 mm kink | LAY-23/29 | INFO P1-10
- +3V3 / GND | F.Cu | 111.49,134.4-135.3 / 111.49-112.73,133.78 | neck longer than the pad | LAY-15, X-06 | INFO P1-11
- RS232_TX2/RX2 | F.Cu | 122.75/123.4,131-152.6 | 0.35 mm parallel gap | LAY-18 | INFO

No 90 deg corners (all 90 deg junctions are T-joints or pad entries), no acute angles, no dangling ends, no traces between 0402 pads, no needless vias found. The ESP_RX crossover (158,129.1)-(156.225,133.1) on B.Cu is forced by the GPS_TX D5 -> TP4 branch.

### Review results
| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review #1 (shrunk board, LMR51420 routing, LEDs outermost, J1 overhang) | R01 working tree on `68c9275` | DRC 0 / parity 0; netlist unchanged vs HEAD; mechanical, ring, keep-out, widths, polygons, silk, 3D checked by measurement; P1-01 MAJOR, P1-02..07 MINOR, P1-08..13 INFO | REWORK |

## HW-032 PCB review #2 (R01 shrunk board)
Reviewer 2 (depth High), working tree on top of 68c9275. Design files not modified. Scratch: scratchpad/rev32b.

**Verdict: REWORK (silk-only, small).** Routing, polygons, edge/hole/courtyard, ring, antenna and buck layout PASS.

### Checks run
- kicad-cli 10.0.8 DRC `--severity-all --all-track-errors --schematic-parity`: 0 errors, 0 unconnected; only 8 excluded J3-in-J2 courtyard overrides and 3 missing_footprint warnings (FC1, M1, M2 virtual parts). Silk/starved-thermal/sliver/isolated checks are enabled and clean. Note `.kicad_pro` min_text_height is 0.8 (rule table says 1.0).
- Netlist HW-026 text-only check: kicad-cli XML netlist of HEAD working tree vs `git archive d9e55dd`: 55 components, 49 nets, all pin sets, values and footprints identical; only U1 Notes and Alt_DropIn text differ. Symbol default footprint now TSOT-23-6 (sym file text/uuid only). PASS.
- pcbnew scripts: outline (4 lines + 4 arcs R2, 61.15 x 57.9), courtyard/edge/gap measurement, every track by net/layer/width, corner angles, vias, zones refilled in memory (not saved), pad zone-connection modes, silk glyph-stroke gaps, 3D models, ring connectivity.
- Visual: own raster renders of F.Cu/B.Cu with fill; Designer renders PCB-top, PCB-3D-top, PCB-3D-J1-overhang (timestamps after the .kicad_pcb save); XUNPU C19077347 drawing; TI LMR51420 SLUSEF6C section 9.4 (layout guidelines are 9.4, not 11).

### Findings
| ID | Sev | Location | Evidence | Fix |
| :-- | :-- | :-- | :-- | :-- |
| PCB2-01 | MINOR | J5 labels TX/RX/GND (122.75/125.29/127.83,152.45) | text height 0.8 mm; every other silk text 1.0 mm; rule table and X-07 say >= 1.0; `.kicad_pro` min_text_height relaxed to 0.8 so DRC cannot catch it | set 1.0 mm / 0.15, restore min_text_height 1.0 |
| PCB2-02 | MINOR | designators run together (glyph edge gap, same row) | C15 / C16 0.27 mm; TP2 / TP3 0.36; J1 / H3 0.43 ("H3J1"); TP3 designator / TP8 net label "GND" 0.43 ("TP3GND"); R6 / TP9 0.50 ("R6TP9"); J5 / label RRX 0.35 (diagonal); J4 RX / VCC 0.22 and GND / TX 0.40 (staggered rows). Normal inter-character gap ~0.2-0.3 mm | give >= 1 mm gap or separate rows (LAY-30, X-07); e.g. move C16 designator below or left, TP2/TP3 refs alternate above/below, H3/J1 stagger |
| PCB2-03 | MINOR | ESP_RX, GPS_TX LED/TP branches | ESP_RX main path U2 to J3.1 60.4 mm, but a further 61 mm tree branch continues from J3.1 pad (138.3,103.2) via x=158 to TP7/R4/D6; GPS_TX main ~40 mm plus ~72 mm branch to TP4/D5/R3/R2. Totals 121.5 / 112.6 mm. X-02 accepts only B.Cu lengths and main path <= 70 mm, not these stubs (LAY-18, LAY-23). Low-speed UART, no functional risk expected | Manager/user to record acceptance in X-02, or tap the LED branch before the long run |
| PCB2-04 | INFO | README "PCB notes" stale | J1 note says edge on flange line, overhang 6.0 mm (X-12: 5.25 beyond, tip 11.25); R2/R5 "near U2" (R2 at 155.8,115.0, ~47 mm away; electrically harmless); U1.1 "4+ vias" (1 local via at 120.95,116.3 plus 3 at C15/C16 via 0.5 mm top track, adequate at ~0.1 W); R7 sense via 28 mm 3V3 trunk (~2 mV at 0.1 A) | update notes |
| PCB2-05 | INFO | antenna keep-out | zone x 132.6-154.6, y 117.5-128.35 (module +2 mm sides, +5 mm beyond end), both layers, no copper inside (DRC). 3V3 riser x=155 edge 154.7 (0.1 mm outside, 1.55 from module edge), 3V3 spine y=128.95 0.3 mm below, VIN x=132.05 edge 0.15 from zone. RS232 radio lanes >= 14 mm, J5 lanes >= 9 mm from zone | accept, or move riser 1 mm right if range matters |
| PCB2-06 | INFO | widths | one width per class everywhere; documented necks present in .kicad_dru: +3V3 0.3 at U2.16 (0.875 mm), GND 0.3 at U2.15 (1.24 mm), VIN 0.5 EN stub (1.31 mm, longer than the ~0.5 mm guide), CHASSIS 0.5 R6.1, 0.9 ring neck. GND vias mixed: 71 x 0.6/0.3 and 7 x 0.8/0.4 (buck, C1) undocumented | add one line to X-06 |
| PCB2-07 | INFO | J4 / F1 | 21 low parts under J4 outline all covered by the ignore rule (no others); F1 courtyard 0.51 from J4 and J1; module underside/standoff unmeasured (OPEN-02, X-04) | verify on received module |
| PCB2-08 | INFO | 3D (LAY-34) | all real parts have models; none on H1-H4, TP1-9, LOGO1 (non-physical, accepted); J1 stock model with -0.38 mm offset matches 8.08 mm; modules are placeholders | none |
| PCB2-09 | INFO | CHASSIS ring | F.Cu and B.Cu each one connected loop; single bond R6; 0.9 neck x=101.05 y115.5-142.2 (edge 0.6, 0.53 to front pin-row pad vs class clearance 0.5); stitching pitch 3.00 +-0.01, no vias in neck (32.8 mm gap) | accepted by X-12 |

### Measured items (no finding)
- Edge: M3 centres 4.00 mm from edges (H1-H4); SMD courtyards >= 3.12 (LED), 3.20 (C13) except J1, J2 (USB end 0.33), J4 1.06 (X-04), J5 1.64. Courtyard gaps >= 0.51 mm (J2-J4, F1-J1/J4, H4-J2 0.61); no hole, TP or LED under a module; C1, F1 not under modules. J3 exactly 15.24 mm left of J2 pin 1, same Y; 5V row on the right; USB end at top edge (module fab 0.83 mm inside).
- J1 vs XUNPU drawing: row pitch 2.77, row spacing 2.84, board locks 33.32 mm at 1.42 mm from rows, pin hole 1.1; front row 2.83 mm from edge (pad edge 2.03), flange 5.25 mm beyond edge (drawing 8.08 pin row to front face), locks 4.25 mm inside edge. Deviation from drawing is the user-accepted X-12 (body overhang; use jack screws).
- Corner angles: all bends 45 deg, 90 deg only at tees; no acute angles; no track between 0603 pads.
- Buck vs SLUSEF6C 9.4: C2 2.1 mm from U1.3, loop closed on top copper without via, SW U1.2 to L1.1 2.7 mm, SW zone 12.3 mm2 with no other nets under L1 (B.Cu solid GND), FB 3.9 mm away from SW, output caps grounded to the same top GND piece. OK.
- Polygons: zone min width 0.5 so no slivers below 0.5; F.Cu GND 15 pieces, each stitched by >= 1 via (pieces 2, 5, 7, 8, 11, 13 by only one, weak but meets X-09); B.Cu 2 pieces (module-area piece has 7 vias); no isolated copper; direct-connect pads limited to power pads (C1, C2, C3-5, C8, C15, C16, D2, U1.1).

### REV-22 net-by-net (reviewer 2)
net | layer | x,y | issue | rule | fix
- ESP_RX | F | 138.3,103.2 to 158,129 | 61 mm stub branch beyond J3.1 | LAY-18/23 | PCB2-03
- GPS_TX | F | 133.85,104.47 to 157.25,130.7 | ~72 mm branch | LAY-18/23 | PCB2-03
- ESP_RX2 / ESP_TX2 | F | x 108.5-109.7, y 108-131 | detour ratio 1.52 / 1.61 vs MST, covered by X-02 (<= 70 mm) | LAY-23 | accept
- +3V3 | F | (128.9,128.95)-(154.5,128.95), x=155 riser | runs at keep-out edge | REQ-10 | PCB2-05
- +3V3 | B | four hops 12.65 mm | each crosses UART/VIN lane (verified) | LAY-16 | accepted X-02
- TP2 3V3 | F | (148.35,144.9)-(142.45,144.9) | 9.5 mm U-detour for 5.9 mm | LAY-23 | minor, accept
- all other nets (VIN, VIN_RAW, VIN_F, FB, CB, U2 caps, RADIO_*, RS232_*, LED anodes): direct, one width, no stubs, no extra vias.

## HW-035 PCB delta re-review #2 (R01, HW-033)
Reviewer 2, working tree after HW-033, design files not modified.

**Verdict: PASS (4 MINOR, 4 INFO; none blocking).**

Checks run: kicad-cli DRC all severities + parity (same 8 excluded J3-in-J2 overrides, 3 virtual-part warnings, 0 unconnected); full re-measurement with pcbnew (outline 62.3 x 57.9 R2, courtyards, widths per net, corners, vias, refilled zones, silk glyph gaps, ring connectivity, keep-out distances); module geometry compared with SnapEDA `ESP32-C3_SUPERMINI_TH.dsl` and `ZC323200.dsl`; TI SLUSEF6C 9.4.

Status of HW-032 findings: PCB2-01 closed (all silk 1.0/0.15, min_text_height 1.0 in .kicad_pro). PCB2-02 mostly closed (C15/C16 0.81, TP2/TP3, J1/H3, R6/TP9 now clear; remaining pairs below). PCB2-03 accepted by user (X-02). PCB2-04 partly open (README PCB notes still say C17 at U1.6/U1.2, R2/R5 near U2). PCB2-05 3V3 riser now x=156.75 (0.7 mm edge to keep-out). PCB2-06 closed (X-06 lists necks; GND vias 0.6 plus 8 x 0.8 still undocumented, INFO). PCB2-07..09 unchanged/accepted.

Module geometry vs .dsl (match): SuperMini board 18.0 x 22.7, pin pitch 2.54, rows 15.24 (J3 exactly 15.24 left of J2, same Y 102.75), pin 1 1.45 from USB end, last pin 3.47 from the far end, USB block 9.0 x 1.3 protruding, USB face at y=100.0 = board edge; keep-out x 133.75-155.75 (module +2), y 117.05-129.0 (module end 124.0 + 5). GY-NEO6MV2 board 26.08 x 35.6, header 1.66 from edge, 4 holes at the dsl positions (0.84/31.34 along, -6.405/13.935 across), pin order VCC, RX, TX, GND. Models exist for both modules.

| ID | Sev | Location | Evidence | Fix |
| :-- | :-- | :-- | :-- | :-- |
| PCB3-01 | MINOR | silk TP3 / TP8 | TP3 designator (147.3,144.76) is 0.32 mm (glyph gap) diagonal to the TP8 net label "GND" (147.9-151.2, y 143.3); also C11 / "USB" 0.49, H2 / "DEBUG" 0.42 stacked, D4 / "RADIO" 0.48 and D6 / "GPS" 0.52 (designator of one LED directly under the knockout label of the LED above) | move TP3 designator left/below (>= 1 mm), swap LED designators to the left of the LED or label above |
| PCB3-02 | MINOR | R6 (108.8,153.3), C13 | courtyard to edge 2.83 / 2.91 mm (< 3 mm, PCB-24); pad copper 3.07 / 3.15 mm passes | accept (pads >= 3) or shift 0.2 mm |
| PCB3-03 | MINOR | CBOOT C17 | CB path U1.6 to C17.1 = F.Cu 2.05 + B.Cu 3.68 mm with 2 vias, C17 now 5 mm from U1.2 on L1's west side (was at the pins); loop longer than the README rule; accepted by user in X-02 | update PCB notes; no change needed |
| PCB3-04 | MINOR | GND F.Cu piece (118-120, 106-107) | 1.0 mm2 piece between J4 pads 3/4, 0 vias, spoke-fed only (X-09 no needless copper) | optional: add a keep-out or accept |
| PCB3-05 | INFO | +3V3 | new vertical x=133.15 y 112.7-128.95 and spine y=129.55 are 0.3 / 0.25 mm outside the keep-out (not inside, DRC clean); RS232 lanes >= 10.3 mm from it | accept |
| PCB3-06 | INFO | FB | U1.4 track ends 0.1 mm below the R8.1 pad edge and joins by the 45 deg overlap, not at pad centre; FB 3.87 mm, 0.6 mm 3V3 sense trace to R7.1 present | accept |
| PCB3-07 | INFO | ring | F.Cu and B.Cu each one loop; necks 0.9 (J1) and 0.6 (USB end, y=101.05, 0.75 from edge, 0.55 to pad 1 vs 0.5 class clearance); stitching 3.00 at top corners, none in the necks | accept |
| PCB3-08 | INFO | silk style | J4 pin labels, J5 designator and "RADIO DB15" at 90 deg (read from right edge), all else 0 deg, all 1.0/0.15 | accept |

Other measured: widths unchanged and documented (+3V3 0.6 with 0.3 at U2.16; VIN 0.8 with 0.5 EN neck; ring 1.5/0.9/0.6/0.5; all others 0.3), all bends 45 deg; B.Cu total 30.58 mm matches X-02 (30.6); TP/LED groups equal pitch (6.25 LEDs and UART TPs, 3.7 power and radio TPs) with a GND TP each; buck: 4 vias at U1.1 plus 9 on its 125 mm2 piece, SW zone 8.8 mm2, U1.2 to L1.1 2.7 mm, C2 2.1 mm from U1.3, input loop on top copper without via; courtyard gaps >= 0.51 (F1-J1), J2-J4 0.57, only the 21 low parts under J4; M3 centres 4.00 mm from edges; F.Cu GND 16 pieces, B.Cu 2, every piece except PCB3-04 has >= 2 vias or pads.

## HW-034 PCB delta re-review #1 (R01, HW-033)

Reviewer #1 (depth High), 2026-11-30. Scope: HW-033 rework of my HW-031 findings, the SnapEDA module geometry (J2/J3/J4), the buck vs TI SLUSEF6C 9.4, silk, polygons, widths, DRC/parity, and side effects of the moves. Revision: R01 working tree on `68c9275` (uncommitted). Design files not modified; other reviewers' sections not read.

### Checks run
- `kicad-cli pcb drc --severity-all --schematic-parity`: 0 errors, 0 unconnected, parity 0; 8 excluded J3 `pth_inside_courtyard` (HW-010) + 3 `missing_footprint` warnings (FC1, M1, M2), the same as HW-031.
- Netlist (kicadsexpr) vs my HW-031 export: 55/55 parts, 49/49 nets, all nodes and fields identical.
- pcbnew re-measurement with the same HW-031 scripts (footprints, courtyards, edge distances, all track segments and junctions, vias, zone fragments, in-memory refill = unchanged, ring graph, stitch pitch, mask, silk bboxes); fresh F.Cu/silk and B.Cu renders (whole board, buck, top/USB edge, LED/TP area).
- SnapEDA `ESP32-C3_SUPERMINI_TH.dsl` / `ZC323200.dsl` parsed (pads, outlines, pad-pin map) and compared with the footprints and the 3D WRL extents.

### Module geometry vs SnapEDA (PASS)
| Item | .dsl | Footprint / board |
| :--- | :--- | :--- |
| SuperMini rows / pitch | x +-7.62 (15.24), 2.54 | J3 x 137.13, J2 x 152.37 (15.24), same Y 102.75, locked |
| SuperMini outline | 18.00 x 22.70; pin 1 is 1.45 mm from the USB end, last pin 3.47 mm from the antenna end | fab -16.62..1.38 x -1.45..21.25 (same); board 135.75..153.75 x 101.30..124.00 |
| USB-C block | 9.0 wide, protrudes 1.3 mm | fab -12.12..-3.12 x -2.75..-1.45; USB face at y 100.00 = board edge (flush); WRL block -2.75..4.60, z 12.0..15.2 |
| Pin map | pad 1 GPIO5 (USB end, left), 14 3V3, 15 GND, 16 5V | J3.1 IO5 / ESP_RX; J2.1 5V, J2.2 GND, J2.3 +3V3 - match |
| Antenna keep-out | - | F+B.Cu, no tracks/vias/pour: x 133.75..155.75 (module +-2.0), y 117.05..129.00 (antenna end +5.0); WRL antenna block y 121.0..123.5 lies inside it; DRC clean. Nearest RS232 (RS232_RX2 / RADIO_TX_232 x <= 126.79) is 6.96 mm away; +3V3 x 133.15 runs 0.3 mm outside it |
| GY-NEO6MV2 | 26.08 x 35.6; pin 1 VCC, 2 RX, 3 TX, 4 GND; header 1.66 mm from the short edge; pin 1 8.966 / 17.114 mm from the long edges | fab -1.66..33.94 x -8.966..17.114 (same, proper rotation, not mirrored); J4.1 +3V3, J4.3 GPS_TX, J4.4 GND; courtyard 3.60 mm from the top edge (X-04 closed) |
| Max height | GPS 12.3 mm | WRL module 11.0..14.6 mm + envelope frame to 20.9 mm; tall parts not under it (F1 0.57 mm outside the J4 courtyard, C1 0.96 mm outside J2) |

### Status of HW-031 findings
| ID | Status | Evidence |
| :--- | :--- | :--- |
| P1-01 | CLOSED | U1.1, C3.2, C4.2, C5.2 and D2.2 are on one top GND polygon (125.5 mm2, 9 vias); C2.2/C16.2/C15.2 tied to U1.1 by the top 0.5 mm trace under the IC (as TI Fig. 9-10) |
| P1-02 | CLOSED | 4 GND vias within 2.4 mm of U1.1: (120.8,116.35), (120.8,118.44), (119.75,117.55), (119.75,118.65) |
| P1-03 | CLOSED | SW zone 8.84 mm2 (L1.1 pad 4.75); 0.9 mm stub to U1.2, 0.9 mm arm to C17.2 |
| P1-04 | CLOSED | dedicated 0.6 mm sense C3.1 -> x 116.25 -> R7.1; 1.58 mm from the C17/CB pads, 2.05 mm from SW copper; documented in X-06 |
| P1-05 | OPEN (MINOR) | /Power/FB endpoints are (123.7,115.162), (123.7,113.475), (123.2,112.975), (121.725,112.975); none is the R8.1 centre (123.7,112.975). R8.1 (pad 123.225..124.175 x 112.575..113.375) is still connected only by overlap of the vertical end and the diagonal across its corner (LAY-22). The HW-033 note "FB at R8.1 centre" is not reflected in the file |
| P1-06 | CLOSED | H3 ref moved right of H3, R6/TP9 0.77 mm apart, TP refs on 3.7 mm pitch, C16/C15 staggered, J5 ref at 90 deg beside J5 |
| P1-07 | CLOSED | C7/C8 refs right of the parts, D4/D5/D6 refs above the LEDs; residual INFO D34-05 |
| P1-08 | CLOSED | every GND fragment has >= 2 vias except the 1 mm2 pocket in D34-02 |
| P1-09 | INFO, unchanged | GPS_TX detour (134.5..139.3, 104.02..107.9) to cross J3 between pins 1/2 |
| P1-10 | CLOSED | ESP_RX2 is now 6 segments, no kink |
| P1-11 | CLOSED | U2 necks are listed in X-06 (user) |
| P1-12, P1-13 | INFO, unchanged | GNSS module over the buck; RS232_TX2/RX2 0.35 mm gap |

### Buck vs TI SLUSEF6C 9.4.1 (PASS except P1-05)
CIN at VIN/GND pins with top GND (PASS); COUT on the same top GND as the GND pin (PASS); FB divider at the FB pin, sense routed away from SW (PASS); SW copper small (PASS); heat-sinking via array at the GND pin (PASS); CBOOT see D34-01.

### Width table (X-06)
Unchanged from HW-031 plus: CHASSIS 0.6 x 19.40 mm F+B (USB-end neck, rule `RING_NECK_USB`, open mask 0.6, 0.55 mm to the J2/J3 pin 1 pads, 0.75 mm to the edge); Net-(U1-CB) 0.3 on F.Cu and B.Cu; +3V3 sense 0.6. B.Cu total 30.6 mm = X-02 (+3V3 12.95, RADIO_RX_232 5.32, VIN 4.42, CB 3.68, GPS_TX 2.88, ESP_TX2 1.35). No unexplained width change.

### Polygons
F.Cu GND has 16 fragments (island removal = always, min width 0.5, starved-thermal DRC clean); B.Cu main 2290 mm2 + module-body area 201 mm2 (9 vias); fill is current.

### New findings
| ID | Severity | Location | Evidence | Fix |
| :--- | :--- | :--- | :--- | :--- |
| D34-01 | INFO | Net-(U1-CB): U1.6 -> via (120.75,115.16) -> B.Cu 3.68 mm -> via (118.6,117.95) -> C17.1 | Boot loop is now about 7.5 mm long with 2 vias (was about 3 mm). TI Fig. 9-10 itself routes the boot path on the bottom layer, and the B.Cu segment does not split the U1.1 via group | Accept |
| D34-02 | INFO | F.Cu GND pocket (118.13..119.72, 105.83..106.80), 1.0 mm2 | No via; held only by the J4.4 thermal spoke | Remove with a small keep-out, or accept |
| D34-03 | INFO | CHASSIS ring | No stitching vias over the 0.6 mm USB-end neck (top vias stop at x 132.05) or over the 32.8 mm J1 neck; F/B are joined at the corner holes and J1 SH | Accept |
| D34-04 | INFO | ESP_RX F.Cu x 159.25, y 109.6..136.68 | Runs between the LED column and the ring, 0.225 mm from the D5 pads (min 0.2); X-05 forbids only TPs there | Accept, or move 0.1 mm outward |
| D34-05 | INFO | Silk | C15 ref (131.65,112.1) is 1.7 mm above C15, just below R5; the J1 ref sits under H3; GTX/ERX/GND labels are 0.14..0.16 mm (bbox) from the TP silk boxes | Optional cosmetic |
| D34-06 | INFO | 3D | ESP32 and GY-NEO6MV2 models are simplified WRL boxes matching the .dsl outlines; STEP still missing (README) | Replace with STEP when available |

### Review results
| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB delta re-review #1 (HW-033 + SnapEDA modules) | R01 working tree on `68c9275` | DRC 0 / parity 0; netlist unchanged; module geometry = .dsl; buck meets TI 9.4.1; P1-01..04, 06..08, 10, 11 closed; P1-05 MINOR still open; D34-01..06 INFO | REWORK (only P1-05; re-check of the FB trace alone is enough) |

## HW-038 PCB re-check #2 (R01, HW-036)
Reviewer 2. kicad-cli DRC all severities + parity: same 8 excluded J3-in-J2 overrides and 3 virtual-part warnings, 0 unconnected. Netlist identical to the HW-032 baseline. Widths unchanged (same width sets per net, necks as documented); FB now 2 segments ending on the R8.1 pad centre (4.16 mm total); B.Cu total 12.95+5.32+4.42+3.68+2.88+1.35 = 30.60 mm (X-02 30.6).
Verdict: PASS (1 residual MINOR silk item).
- PCB3-01: TP3 designator now >= 1.4 mm from TP8 "GND" (closed); USB / C11 and DEBUG / H2 clear (closed); LED designators now left of each LED, each label under its own LED (closed). New residual MINOR PCB4-01: D6 designator 0.43 mm from TP8 designator and D5 designator 0.43 mm (diagonal) from TP7 designator (glyph gaps), so a designator of an LED reads next to a test-point designator; optional nudge.
- PCB3-02 closed: R6 courtyard 3.06 mm, C13 3.11 mm from edge.
- PCB3-04 closed: NOFILL_J4 rule area (x 118.1-119.8, y 105.75-106.95) present; F.Cu GND now has no via-less piece.
- ESP_RX lane to D5 pads: 0.325 mm edge gap (DRC clean, above 0.2 mm).
- Courtyard gaps still >= 0.51 mm; no other change found.

## HW-037 PCB re-check #1 (R01, HW-036)

Reviewer #1, 2026-11-30. Scope: P1-05 and the small HW-036 moves only. Revision: R01 working tree on `68c9275` (uncommitted). Design files not modified.

| Check | Result |
| :--- | :--- |
| DRC + schematic parity | 0 errors, 0 unconnected, parity 0; same 8 excluded J3 courtyard items + 3 board-less missing_footprint warnings |
| Netlist vs HW-034 export | 55/55 parts, 49/49 nets, nodes and fields identical |
| P1-05 FB | /Power/FB = U1.4 (123.7,115.162) -> R8.1 centre (123.7,112.975) -> R7.2 (121.725,112.975), 2 segments, 0.3 mm. CLOSED |
| Widths / B.Cu | Only F.Cu lengths changed (+3V3 +0.40, FB +0.29, ESP_RX +0.17, VIN +0.75, GND +0.03, CHASSIS R6 neck 1.48 -> 1.71 mm inside the R6 rule); no width change; B.Cu rows identical = 30.59 mm |
| Moves | C13/C14 +0.20 y, R6 -0.23 y (pad 3.3 mm from edge), TP1-TP3 +0.75 y (pitch 3.70 kept); no other footprint moved |
| ESP_RX vs D5 | 0.325 mm copper gap (was 0.225) |
| Polygons | NOFILL_J4 rule area (118.10-119.80, 105.75-106.95, pour only) removed the 1 mm2 J4.4 pocket (D34-02 CLOSED); one GND via removed in the large right fragment (still 22 vias); refill unchanged, starved-thermal DRC clean |
| Silk | C11/"USB" and PWR/DEBUG overlaps gone; LED designators D5/D6/D4 now below-left of their LED next to the GPS/RADIO/PWR labels (consistent group pattern, readable in render); DRC silk checks clean. INFO only |

Result: **PASS** (P1-05 closed; no new finding above INFO). Open INFO items from HW-031/HW-034 unchanged (P1-09, P1-12, P1-13, D34-01, D34-03..06).

## HW-040 Manufacturing review (R01)

Reviewer (manufacturing), 2026-11-30. Scope: (A) release outputs `Manufacturing/R01/` (36 files + `MANIFEST.sha256`), (B) post-review design delta vs HEAD `0b33037`. Design and output files not modified. Reviewed manifest: `MANIFEST.sha256` sha256 `1c8c73c012af8e7f365619658cf83e4167b3e56420bba2933439b2eaaad50a2f` (36 entries, all OK on recompute, no extra/missing files).

Checks run: `sha256sum -c MANIFEST.sha256`; `projectctl.py check-bom` (BOM OK), `check-export` (BLOCKED, see MFG40-01), `name` (prefixes match); `git archive HEAD` → scratch, `cmp` of every `Hardware/*.kicad_*`; `kicad-cli sch export netlist` HEAD vs working tree (identical after removing date/tool lines: 55 parts, 49 nets); `kicad-cli sch erc --severity-all` (0); `kicad-cli pcb drc --severity-all --schematic-parity` (8 excluded J3-in-J2 + 3 board-less FC1/M1/M2 warnings, 0 unconnected = same as `Review/R01/..._PCB-DRC.rpt`); Gerber/drill re-export from the board with kicad-cli and diff vs `_Gerber.zip`; own RS-274X raster renderer (20 px/mm) of all layers; KiCad pcbnew Python (via/pad hole census, TP/H/LOGO attributes); `kicad-cli pcb export pos` vs `_PnP.csv`; openpyxl read of all 9 XLSX vs templates; netlist fields vs BOM; JLC parts API (`jq.py`) for all 22 LCSC numbers; PyMuPDF render + text of all 9 PDFs, SCH PDF vs fresh `kicad-cli sch export pdf`; STEP header/assembly occurrences.

Verified OK:
- (B) Board, all functional sheets, `.kicad_pro/.kicad_dru/.kicad_sym/.kicad_wks`, `.pretty` byte-identical to HEAD. `cover.kicad_sch` diff = image data + scale + caption text only; `erc.rpt` = date line only; new files = 3 STEP shapes (same base names as the referenced .wrl) and tool scripts. Netlist identical. ERC 0/0, DRC unchanged.
- Gerber set for JLC: F/B Cu, F/B Mask, F/B Silk (B empty: LPC-only), F Paste, Edge_Cuts, PTH + NPTH (NPTH empty), X2 attributes, KiCad 10.0.8, mm. Copper, mask, paste, edge, drill identical to a fresh board export (date lines only); silk differs only by soldermask subtraction (LPC regions). Outline 62.30 x 57.90, R2 corners (origin X100 Y-100 … X162.3 Y-157.9). Drill census 0.30x104, 0.40x7, 0.50x32 (M3 pad-via), 0.80x45 (CHASSIS ring), 1.00x23, 1.10x15, 1.50x2, 3.20x6 = board vias/pads = FAB drill table.
- Render: silk on mask openings 0 px both sides, silk off board 0, copper outside outline 0, paste only on copper (1–2 px raster noise at round-rect corners), CHASSIS ring open mask both sides, no paste on TP1–TP9.
- BOM (3 variants): rows/qty match the netlist (42 BOM parts; H1–H4, TP1–TP9 excluded; FC1, M1, M2 DNP; variant files differ only in M1/M2 notes, as Project-README variants say); MPN/manufacturer/LCSC = schematic fields; CSV header = template; all 22 LCSC numbers valid, MPN/package match, stock matches (e.g. U1 C5383002 14 344, F1 C55232906 350 ≥ 5 boards); total 16.69 USD recomputed; XLSX template preserved (merges, widths, freeze A10, filter, print title, landscape fit-width, logo in A1:B7, data from row 10, totals row right under last part, Mfr#1/#2 tints, DNP grey, N/A where no alternate, hyperlinks); Supplier BOM fitted parts only (21 rows), no price. JLC BOM `Comment, Designator, Footprint, LCSC Part #`, 21 lines, FC1/M1/M2 excluded.
- PnP: 39 rows = every fitted footprint once (SMD + THT J1–J5, F1), DNP/board-only excluded; X/Y/rotation equal to `kicad-cli pcb export pos` (−90 → 270), absolute origin = Gerber origin; CSV = TXT (tab) = XLSX; same for all variants.
- SCH PDF 6 pages Cover, Contents, TOP LEVEL, Power, RS232 & Modules, Connector & Test, title block 1/6..6/6; content = current working tree (pages 4–6 pixel-identical to fresh export, 1–3 identical text after reorder).
- ASSY: 2:1, pin-1/cathode/+ marks match pad 1 in the Gerbers (J1–J5, U1, U2, D1, D2, D4–D6, C1), M1/M2 dashed + USER-SUPPLIED/DNP, FC1 hand-inserted, J1 5.25/11.25 overhang dims, 62.30/57.90/4.00 dims, bottom view statement, EN + TR, title block + DOU logo. FAB note values = G0.5 (JLCPCB, FR-4 2L 1.6 mm, 1 oz, green/white, HASL LF, tented vias, ring open mask, J1 overhang, IPC-2).
- STEP: valid AP214 header/trailer, 9.6 MB, 39 placed parts incl. J2 ESP32 module, J4 GY-NEO6MV2 module, F1 holder.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MFG40-01 | MAJOR | Release process / R01 / `Hardware/` working tree | `check-export`: EXPORT BLOCKED, schematic + PCB reviews (both reviewers) and G1 "design files changed after commit" — uncommitted `cover.kicad_sch`, 3 new `.3dshapes/*.step`, tool scripts. Outputs were generated in this state. Delta is documentation-only (part B) | With the user's yes commit `Hardware/`; record schematic/PCB delta reviews (doc-only, this entry) and G1 on the new commit; `check-export` must pass before `review manufacturing PASS` | OPEN |
| MFG40-02 | MINOR | ASSY PDF / top view | REL-05 text over outlines: C10 and C14 labels over the M2 module hole circles; C13/C14 label boxes cross the M2 module outline line; U1 label touches its body box | Move the labels clear of the M2 outline/holes (or leader lines) | OPEN |
| MFG40-03 | MINOR | `*_PnP.pdf` (Full, A, B) page 2/2 | Page 2 carries only the repeated table header + file name/page footer; no REL-05 title block / identity on that page | Repeat the identity header on every page (print titles rows 1–9 or header/footer with project, code, rev, variant, date, designer) | OPEN |
| MFG40-04 | MINOR | FAB PDF drill table / `_FAB.md` | Drill table says "0.80 mm x 45 via (tented)"; these are the 45 CHASSIS_GND ring stitching vias whose mask is open (note 5/6, F/B_Mask Gerbers). Via option for the JLC order form not stated | Label "0.80 mm x 45 via, CHASSIS ring, mask open"; state the order-form via option and the expected ring-via result | OPEN |
| MFG40-05 | MINOR | BOM CSV vs XLSX, M1/M2 | CSV `Supplier` = "USER-SUPPLIED", XLSX `Supplier / link` = "Local shop (TR)"; M1 source only "Shop code A0755" (no shop name); DFM-16 wants shop + country; Project-README user-supplied row still TBD | Same supplier text in CSV/XLSX/PDF with shop name + country; Manager fills the README row | OPEN |
| MFG40-06 | INFO | BOM details | C49257 LCSC MPN is "2.54-1*3PPin" (BOM "2.54-1*3P"); U1 description "…3V3…" but LMR51420 is adjustable (3.27 V set by R7/R8); LED description without ratings; BOM cost excludes FC1 and modules but the footnote does not say so | Optional text corrections | OPEN |
| MFG40-07 | INFO | BOM/PnP PDFs | US Letter paper while SCH/ASSY/FAB are A4; decimal comma in the XLSX-exported PDFs | Optional: A4 page setup | OPEN |
| MFG40-08 | INFO | PnP | Rotations are KiCad-native (noted on PnP/FAB); JLC preview check of U1, U2, D1, D2, D4–D6, C1, J1–J5, F1 needed at order | Check at order | OPEN |
| MFG40-09 | INFO | SCH p1 cover / p2 contents | Cover render shows a yellow wireframe box over the GPS module (3D overlay artefact); Contents still says "PCB top 3D render" | Optional: re-render without the overlay, update the text | OPEN |

### Review results
| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Manufacturing outputs (A) | R01, manifest `1c8c73c0…aad50a2f` | Fab data (Gerber, drill, BOM data, PnP, STEP) correct; document issues MFG40-02..05 | REWORK (minor, documents only) |
| Post-review delta (B) | R01 working tree vs `0b33037` | Board/netlist identical, ERC 0, DRC unchanged; cover image/caption + erc date + STEP/tools only | PASS (doc-only); MFG40-01 process blocker open |

## HW-042 Manufacturing re-check (R01)

Reviewer (manufacturing), 2026-11-30. Scope: HW-041 fixes for MFG40-02..07, -09 in `Manufacturing/R01/` and the `Hardware/` working-tree delta vs HEAD `36388b0`. No files modified except this log. Reviewed manifest: `MANIFEST.sha256` sha256 `916a7d0ddf4804d4644a0c31748732d31c16741d44cf5828f6dd94bf6a209fa2` (36 entries, `sha256sum -c` all OK, folder list = manifest list).

Checks run: `git archive 36388b0` → scratch + `cmp` of all `Hardware/*.kicad_*`, `.pretty`, `.3dshapes`; `kicad-cli` netlist HEAD vs working tree; ERC all severities; DRC all severities + parity; `projectctl.py check-bom` / `check-export`; PyMuPDF render + text of all 9 PDFs; SCH PDF vs fresh `kicad-cli sch export pdf`; openpyxl page setup + M1/M2 cells; CSV vs XLSX vs PDF compare.

| Item | Result |
| :--- | :--- |
| Hardware delta vs `36388b0` | Board, functional sheets, `.kicad_pro/.dru/.sym`, `.pretty`, `.3dshapes` byte-identical; `contents.kicad_sch` = one text line ("PCB 3D render (angled)"); `cover.kicad_sch` = image data only; `erc.rpt` = date line; tools = output scripts. Netlist identical, ERC 0, DRC = 8 excluded + 3 board-less warnings, 0 unconnected (unchanged). **Documentation-only** |
| MFG40-01 | **OPEN (process)**: `check-export` still BLOCKED (schematic/PCB reviews, second reviews, G1 "changed after commit 36388b0"); needs the user-approved commit and re-recorded records |
| MFG40-02 ASSY | C13/C14 labels moved above the M2 outline with leader lines, C10 label outside the M2 hole circle with leader, U1 label left of the body; no text over outlines/holes found in the render. VERIFIED |
| MFG40-03 BOM/PnP PDFs | All 6 PDFs now A4 landscape, 1 page each, identity header with logo on that page; XLSX paper A4, fit 1×1, print titles rows 1–9. VERIFIED |
| MFG40-04 FAB | Drill table and note 5 (PDF) and `_FAB.md` rows: 0.80 × 45 = CHASSIS_GND ring stitching vias, mask OPEN; JLC order-form via covering "Tented" stated; EN + TR. VERIFIED (see INFO below) |
| MFG40-05 M1/M2 supplier | CSV `Supplier` = XLSX `Supplier / link` (string-equal, all 3 variants), same text in PDF render; shop + country + product code given (M1 "local shop, Türkiye, product code A0755"). VERIFIED |
| MFG40-06 BOM text | J5 MPN "2.54-1*3PPin" in BOM/Supplier/JLC CSV; U1 `IC_BUCK_SYNC_ADJ_2A_36V_SOT-23-6` + note "Vout set to 3.27 V by R7/R8"; LEDs `LED_RED_20mA_0603`; cost footnote names FC1 and M1/M2 as excluded; total 16.69 USD unchanged. VERIFIED |
| MFG40-07 paper | A4 everywhere (decimal comma kept, cosmetic). VERIFIED |
| MFG40-09 SCH | Cover render without the wireframe overlay; Contents text "PCB 3D render (angled)"; SCH PDF text = fresh export (all 6 pages, correct order). VERIFIED |
| Unchanged outputs | `_Gerber.zip`, `.step` same files as HW-040 (board unchanged); `check-bom` BOM OK |

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| MFG42-01 | INFO | FAB note 5 / `_FAB.md` | The statement that JLC "Tented" keeps the ring vias open through Gerber mask openings was not verified against JLC's current order-form behaviour; worst case the 45 ring vias get covered (ring copper itself stays open, no functional impact) | Confirm on the JLC order screen / Gerber viewer at order time | OPEN |

### Review results
| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Manufacturing outputs re-check | R01, manifest `916a7d0d…6a209fa2` | MFG40-02..07, -09 verified; MFG42-01 INFO | PASS (outputs) |
| Hardware delta vs `36388b0` | R01 working tree | Netlist identical, board byte-identical, ERC 0 | PASS (doc-only); MFG40-01 process blocker OPEN until commit + re-recorded reviews/G1 |

## HW-044 Manufacturing re-check (R01, STEP rename)

Reviewer (manufacturing), 2026-11-30. Scope: rename `ASELGATE_4021-R01.step` → `ASELGATE_4021-R01_STEP.step` and the rewritten manifest, against release commit `9151d23`. No files modified except this log. Reviewed manifest: `MANIFEST.sha256` sha256 `2db76adb97b1f400daea64e7cba2e2d50163f496d69ef249e0226c947182bf31`.

| Check | Result |
| :--- | :--- |
| `git status` | Only `R  ASELGATE_4021-R01.step -> ASELGATE_4021-R01_STEP.step`, `M MANIFEST.sha256` (+ `workflow-state.json`) |
| Content vs `9151d23` (`git archive` + `cmp`) | `_STEP.step` byte-identical to the committed `.step`; the other 35 output files byte-identical |
| Manifest | 36 entries, `sha256sum -c` all OK, list = folder; differs from the `9151d23` manifest only by the file name (hash line unchanged) |
| Old-name references | Only the STEP header `FILE_NAME('ASELGATE_4021-R01.step')` (exporter metadata, harmless); no reference in `.md/.csv/.txt` or PDF text |
| `check-bom` / `check-export` | BOM OK / EXPORT READY |

Result: **PASS**. No new findings. MFG42-01 (INFO, JLC via-covering behaviour) still to confirm at order time.

## HW-046 R02 schematic review #1

Reviewer #1 of 2 (depth High). Scope: R02 schematic additions of HW-045 (sheet 7 ESP32 assembled, sheet 4 USB LDO path, sheet 8 GNSS assembled), variant DNP sets, BOM drafts, and "R01 content unchanged". Uncommitted working tree on top of HEAD `2170a41` (R01 release). PCB layout not in scope.

Checks run:
- `kicad-cli 10.0.8 sch erc --severity-all`: 0 errors / 0 warnings (project ignores unchanged: single global label, 4-way junction, SPICE, footprint filter).
- `kicad-cli sch export netlist --format kicadxml` for default (Full-module), `--variant ESP_ASM / GPS_ASM / ALL_ASM`, and for `git archive HEAD` (R01 baseline); parsed with Python.
- R01 baseline diff: same R01 refs, no value / footprint / DNP / field change; net partition over R01 pins identical (49 = 49 nets); new parts only add nodes to `+3V3`, `GND`, `ESP_RX`, `ESP_TX2`, `ESP_RX2`, `GPS_TX`. Symbol library: only `ESP32-C3-MINI-1` and `ATGM336H-5N` added; no R01 footprint changed (only the new `ESP32-C3-MINI-1.kicad_mod`).
- Variant DNP sets from the netlist vs `Project-README.md` R02 variant table and the 4 BOM drafts (`Review/R02/*.csv`): all 4 match (DNP column, Qty vs designator count, no ref missing).
- `kicad-cli pcb drc --schematic-parity` (only to prove that the parked new footprints carry the schematic pad numbers): only FC1 / M1 / M2 missing (BOM-only, as R01); no pad/net parity error for U3-U6, J6, J7.
- Datasheets read: Espressif ESP32-C3-MINI-1 DS v2.2 (Table 3-1 pins, Table 4-1/4-3 strapping, ch. 9 peripheral schematic, Fig. 11-1 land pattern); ZKW ATGM336H-5N user manual (2.4 pins, 2.5 Iant short 50 mA / open 3 mA, 2.7.1 ref. circuit 47 nH VCC_RF -> RF_IN, 2.8 notes); u-blox MAX-M10S integration manual UBX-20053088 R01 (pins, RF_IN DC-blocked internally, R8 10 ohm "supervisor current limiter/shunt", L3 27 nH LQG15H); KiCad stock footprints HRO TYPE-C-31-M-12, ublox_MAX, U.FL-R-SMT-1, XKB TS-1187A (pad names). JLC data via `Hardware/tools/jq.py` (stock, Basic/Extended, SRF of L2). TI LMR51420 datasheet could not be fetched (ti.com DNS failure): LMR51420 back-feed items not re-verified against it.

Verified OK:
- U3 pin map vs DS Table 3-1 (3V3 = 3, EN = 8, IO2 = 5, IO5/6/7 = 19/20/21, IO8/9 = 22/23, IO18/19 = 26/27, RXD0/TXD0 = 30/31, GND 1/2/11/14/36-53, NC list). Footprint vs Fig. 11-1: 48 x 0.4 mm pads at 0.8 pitch, rows at +-5.9 / +-4.9 (11.8 / 9.8 c-c), corner pads 0.7 at +-5.95/+-4.95 (11.9 / 9.9), EPAD 49 = 3x3 x 1.45 mm at 1.975 pitch (5.4 overall), pin 1 next to the antenna end, keep-out zone F+B 17.2 mm wide to 5 mm beyond the module end.
- Strapping: GPIO9 R10 10k up + SW2 to GND, GPIO8 R11 10k up, GPIO2 R12 10k up -> SPI boot by default, download with BOOT held (DS Table 4-3). EN R9 10k + C20 1 uF + SW1 (DS ch. 9). C18 10 uF + C19 100 nF on 3V3 (DS ch. 9). GPIO18 = D-, GPIO19 = D+; R15/R16 0R series (DS 0R positions).
- USB-C: VBUS A4/A9/B4/B9, GND A1/A12/B1/B12, D+ A6/B6, D- A7/B7, CC1/CC2 each own 5.1k Rd to GND, SBU NC, shell SH to GND (documented). USBLC6-2SC6: I/O1 1/6 = D-, I/O2 3/4 = D+, VBUS 5 to connector VBUS, GND 2.
- USB power: AP2112K pinout VIN1/GND2/EN3/NC4/VOUT5, EN = VIN; headroom 4.4 V (device side) - 0.45 V (D7) = 3.95 V vs 3.3 V + <= 0.4 V dropout at 0.41 A: OK. OR-ing: both regulators source-only (LDO cannot sink; buck in PFM skips when FB high); radio-only: +3V3 -> U5 body diode/PMOS -> VBUS_D, D7 blocks to VBUS; USB-only: +3V3 -> L1 -> U1 HS body diode -> VIN ~2.7 V < UVLO, D1 blocks to DB15. No VBUS <-> radio path.
- ATGM336H pins vs manual 2.4 (1/10/12 GND, 2 TXD, 3 RXD, 4 1PPS, 5 ON/OFF active-low, 6 VBAT, 7 NC, 8 VCC, 9 nRESET, 11 RF_IN, 13 NC, 14 VCC_RF, 15/18 RSV, 16/17 SDA/SCL): match. R17 pull-up keeps it on; nRESET open is allowed; VBAT on VCC; VCC_RF short limit 50 mA internal (manual 2.5/2.8) -> REQ-14 met for the ATGM; R19/C27/L2 match ref. 2.7.1 (+ 10R); RF_IN DC-blocked internally (ref. circuit; MAX-M10S IM confirms for the alternate). Pi C26/R18/C25 placeholder, shunts DNP (RF-07).
- Shared nets: GPS_TX single driver per variant (U6 or J4), TXD 12 mA drive covers D5 ~0.7 mA + R2; ESP_RX/ESP_TX2/ESP_RX2 single ESP per variant; unfitted option loads nothing. D5/D6 LEDs unchanged.
- SCH-13: USB pair drawn side by side with text note (90 ohm, FS, DIF-08); SCH-14/15 title blocks R02 / variant field, sheet order 1-8, contents updated.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW046-R1-01 | MINOR | SCH R02 / sheet 8 L2 (LQG15HS47NJ02D, C97998) | JLC/Murata data: SRF min 1.0 GHz. At 1575 MHz L2 is above SRF (capacitive): with C_par ~0.54 pF the shunt is about -j300 ohm instead of +j465 ohm (~0.03 dB loss, reflection ~0.08). Works (it is the ZKW reference value) but is not a good choke at L1. u-blox recommends 27 nH LQG15H for the same bias-T. | Use LQG15HS27NJ02D (C12669, SRF 1.7 GHz, JLC 53k stock) or 33 nH LQG15HS33NJ02D (C86062, SRF 1.6 GHz); update L2 value/notes. Or record the decision to keep 47 nH. | OPEN |
| HW046-R1-02 | MINOR | SCH R02 / sheet 8 R19 field Notes + U6 Alt_DropIn | Claim "10R ... limits MAX-M10S alternate (no internal limit)" is wrong: 3.3 V / 10 ohm = 330 mA into a shorted antenna (1.1 W in a 0402 62.5 mW part). In the u-blox IM the 10 ohm R8 is a supervisor shunt used with an external detection/switch circuit, not a limiter. REQ-14 (current limit) is met only with the ATGM336H (internal 50 mA). | Correct the note: MAX-M10S alternate needs an external current limiter/supervisor (or R19 >= ~56 ohm, or passive antenna only with R19 DNP). | OPEN |
| HW046-R1-03 | MINOR | SCH R02 / sheet 7, nets Net-(R15-Pad1), Net-(R16-Pad1) | The USB pair segment U4 pin 6/4 -> R15/R16 has auto names without a +/- pair suffix, so KiCad will not recognise it as part of a diff pair (REV-17 "recognized by the EDA", DIF-11 pair table). USB_D+/- and ESP_D+/- are fine. | Name the middle segment as a pair (e.g. USB_ESD_D+ / USB_ESD_D-) and add it to the USB net class. | OPEN |
| HW046-R1-04 | MINOR | SCH R02 / sheet 4 U5, sheet 7 R13/R14, SW1 (SCH-11) | p4: "U5" reference sits on the symbol outline, value "AP2112K-3.3" overlaps the GND symbol under pin 2. p7: R13/R14 bodies drawn overlapping (CC1/CC2 0.1" apart, values collide); the U4 pin 5 -> VBUS wire crosses the SW1 "RESET" value text. Readable, but SCH-11 says no overlap. | Move fields / spread R13-R14; re-export PNG and check (SCH-12). | OPEN |
| HW046-R1-05 | INFO | SCH R02 / sheet 4 USB path, REQ-13 | USB plug-in charges the whole +3V3 rail (~110 uF) plus the VIN caps via the U1 HS body diode (C1 100 uF + C15/C16/C2 ~120 uF to ~2.7 V): ~0.6 mC vs the USB 2.0 inrush limit (10 uF at 5 V = 50 uC). The AP2112K current limit bounds it; most hosts tolerate it. Also: in radio-only mode D7 reverse leakage can float J6 VBUS to a few volts when no cable is connected (harmless, no load). | Accept for hobby use (bring-up USB-only test, REQ-13), or note it in the user docs. | OPEN |
| HW046-R1-06 | INFO | SCH R02 / sheet 4 note 12, U1 | USB-only back-feed through the LMR51420 HS body diode (SW ~ VIN + 0.6 V while the VIN caps charge) was accepted in R01 (note 10, F-205). Not re-checked against the TI abs-max SW-to-VIN limit in this review (ti.com unreachable). AP2112K is a stiffer source than the SuperMini LDO. | Reviewer #2 or Designer: confirm SLUSEF6C abs max for SW relative to VIN; else accept as in R01. | OPEN |
| HW046-R1-07 | INFO | SCH R02 / sheet 8 U6 pin 3 RXD (TP13 only) | GNSS RXD input left on a test pad only (no pull-up); the ZKW manual does not state an internal pull-up. A floating UART RX can read noise bytes. | Optional: 10k pull-up to +3V3 (DNP-able) or confirm an internal pull-up; else accept. | OPEN |
| HW046-R1-08 | INFO | SCH R02 / sheet 3 power tree, U6 Description | Top-level "+3V3 loads" still lists only SuperMini/NEO-6M; ATGM336H (~26 mA + active antenna <= 50 mA) and C3-MINI-1 are not in the budget text (buck/LDO margin still OK: 2 A / 0.6 A). U6 Description says VCC 1.8-3.6 V, ZKW manual 2.4 gives 3.3 V +-10 %. | Update the texts at the next schematic touch. | OPEN |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic (R02 additions + variants) | R02 working tree on `2170a41` | ERC 0/0; netlist diff vs HEAD (R01 unchanged); 4 variant netlists vs README table and BOM drafts; U3 / U6 / J6 / U4 / U5 pinout and U3 land pattern vs datasheets; power-path and shared-net analysis | **PASS** (no CRITICAL/MAJOR; 4 MINOR + 4 INFO open: fix or record user decision) |

## HW-047 R02 schematic review #2 (R02 working tree on top of released R01 HEAD 2170a41)
Reviewer 2 (depth High, clean context, independent). Scope: sheets 7 ESP32 (assembled), 8 GNSS (assembled), Power additions (VBUS - D7 - U5 AP2112K-3.3 OR-ed on +3V3), variant DNP sets, R01 unchanged. PCB layout not in scope.
Checks actually run: `kicad-cli sch erc` (0 errors, 0 warnings, 8 sheets); `kicad-cli sch export netlist` for HEAD (git archive), working tree default and `--variant` ESP_ASM / GPS_ASM / ALL_ASM / Full-module; script diff of components and nets HEAD vs R02; per-variant effective DNP set derived from the netlist variant tables and compared with Project-README and the four `Review/R02/*BOM-draft*.csv`; datasheet fetch and read: Espressif ESP32-C3-MINI-1 v2.2 (Table 3-1, 4-1/4-3, Fig. 11-1), ZKW ATGM336H-5NR32-G user manual v1.0 (pin table, 2.7.1 reference circuit, package), Diodes AP2112 DS39724; JLC data via `tools/jq.py` (stock/type of 20 LCSC numbers incl. alternates); PNG pages 3, 4, 7, 8 inspected and zoomed. Not obtained: TI LMR51420 datasheet (ti.com unreachable); PFM-only behaviour of the YDDCR suffix taken from the TI part-number table seen in search results (Y = 1.1 MHz PFM; YF = FPWM) and UVLO 3.89..4.5 V from the same source; u-blox MAX-M10S manual only partly seen (secondary listing).
R01 unchanged: all 55 R01 components identical (value, footprint, all BOM fields); no R01 net lost or re-wired; net differences vs HEAD are only added nodes of new parts (+3V3, GND, ESP_RX/ESP_TX2/ESP_RX2, GPS_TX) plus new nets; sheet 4-6 text unchanged except the added USB LDO block; R01 symbols in the .kicad_sym are additions only (0 deletions).
Pin/footprint/electrical checks that PASSED: U3 netlist pin map equals DS Table 3-1 (IO5=19, IO6=20, IO7=21, IO8=22, IO9=23, IO2=5, EN=8, IO18/USB_D- = 26, IO19/USB_D+ = 27, RXD0=30, TXD0=31, GND 1,2,11,14,36-53, 3V3=3); footprint pads equal Fig. 11-1 (48 pads 0.8x0.4 pitch 0.8, 4 corner 0.7x0.7, EPAD 3x3 of 1.45 at 1.975 pitch); strapping 2/8/9 pulled to 3V3 (SPI boot), BOOT to GND = joint download; EN 10k/1u + RESET; C18 10u + C19 100n at pin 3; USB D+/D- go J6 A6/B6, A7/B7 - U4 (1/6, 3/4 flow-through) - R15/R16 - GPIO18/19 (no swap); USBLC6 pinout and VBUS pin 5 on VBUS before D7; CC1/CC2 5.1k each, SBU open, shell on GND; D7 K on VBUS_D (A on VBUS); U5 VIN/EN on VBUS_D, VOUT on +3V3 (SOT-23-5 pinout 1 VIN, 2 GND, 3 EN, 5 VOUT, abs max 6.5 V, dropout 250/400 mV at 0.6 A: 3.95 V min input is enough); VBUS reaches only J6, U4, D7 (no path to DB15/VIN/radio); U6 pins 1/10/12 GND, 2 TXD0 - GPS_TX, 3 RXD0 - TP13, 4 1PPS - TP12, 5 ON/OFF pulled up, 6 VBAT=VCC (1.5-3.6 V OK), 8 VCC, 9 nRESET open, 11 RF_IN, 14 VCC_RF match the manual; manual 2.7.1 feeds VCC_RF through 47 nH directly onto RF_IN, so no external DC block is expected; L2 47 nH = about 465 ohm at 1575 MHz; R19 10R + C27 + L2 order is correct; module has 50 mA short limit; C25/C26 are capacitor shunts (no DC to GND); shared nets GPIO5/6/7 and GPS_TX: exactly one driver in every variant (J2/J3 vs U3, J4 vs U6 are mutually DNP in all four variants), D5/D6/R2/R5 unchanged, TP10-13 are not in the BOM.
Variants (effective DNP from netlist, matches README and all four BOM drafts): Full-module = R01 fitted set (J2/J3/J4 + R01 parts), all U3/U4/U5/U6/J6/J7/D7/SW/L2/C18-C27/R9-R19 DNP; ESP_ASM = J2/J3 DNP, U3+U4+U5+D7+J6+SW1/2+C18-C22+R9-R16 fitted, J4 fitted, U6 block DNP; GPS_ASM = J4 DNP, U6+J7+L2+R17-R19+C23/C24/C27 fitted, J2/J3 fitted, U3 block DNP; ALL_ASM = J2/J3/J4 DNP, both blocks fitted; C25/C26 DNP everywhere; FC1/M1/M2 DNP as R01. LCSC numbers, Basic/Extended and stock match the BOM fields (C2838502 21k, C5117921 3.4k, C7519 37k, C51118 36k, C165948 382k, C88374 433k, C97998 39k, alternates C2934569, C2940946, C82942, C27151, C83961, C2687116, C5299419, C2927038 all in stock). New Extended parts: U3, U4, U5, J6, J7, L2, U6 (7, option variants only).

### Review results
Verdict: REWORK (1 MAJOR, 6 MINOR, 3 INFO). The schematic is otherwise correct and R01 content is untouched.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW047-S2-01 | MAJOR | R02 sheet 8 / U6 pin 7, note 2 | ZKW ATGM336H-5NR32-G manual table 2.4: pins 7, 13, 15, 18 are "Reserved - leave floating" (also open in the 2.7.1 and 2.7.2 reference circuits). Netlist: U6 pin 7 is on +3V3 (symbol name `NC/VCC_IO`), tied only so the MAX-M10S alternate (V_IO) would work. A reserved pin of the primary part is driven by the supply, contradicting the vendor | Leave U6 pin 7 unconnected (no-connect flag) for the fitted ATGM336H. If the MAX-M10S alternate must stay possible, add a DNP 0R/solder-bridge from +3V3 to pin 7 (fit only for MAX-M10S) and update note 2 and `Alt_DropIn`; else drop the MAX-M10S claim | OPEN |
| HW047-S2-02 | MINOR | R02 sheets 7/8, `.kicad_pro`, SCH-06/SCH-13, DIF-09, RF-01 | Sheet 7 text and PCB notes say "net class USB", but the project has only classes Default, 3V3, Chassis, GND, SW, VIN, VIN_RAW and no pattern for USB_D+/- or ESP_D+/-; no RF class/pattern for GNSS_ANT / GNSS_RF_IN. Pair names (+/-) are fine for EDA recognition | Add `USB` (diff pair 90 ohm dims at layout) and `RF` net classes with patterns for `/ESP32 (assembled)/USB_D*`, `ESP_D*`, `/GNSS (assembled)/GNSS_ANT`, `GNSS_RF_IN` (or change the text) | OPEN |
| HW047-S2-03 | MINOR | R02 sheet 4 / C21, U5, D7 (USB hot-plug) | AP2112 absolute max VIN 6.5 V (DS39724). C21 is a 10 uF ceramic behind one SS34 on a hot-plugged cable; cable inductance plus ceramic can ring well above 5 V (up to about 2x); U4 is an ESD array on VBUS, not a surge clamp. No analysis in notes 11-14 | Show the hot-plug overshoot is < 6.5 V (scope at bring-up) or add margin by design: TVS 5 V class on VBUS after the connector, or a few ohm / ferrite in series, or reduce C21 | OPEN |
| HW047-S2-04 | MINOR | R02 sheet 4 / U5, notes 12-13 | (a) AP2112 foldback short limit 50 mA at VOUT = 0 and the vendor application note warns about loads present at start and multiple supplies; ESP_ASM fits J4 (NEO-6M module) plus C3-C5 66 uF on the rail, USB-only cold start is not shown to pass. (b) Thermal note uses 250 C/W and 0.15 A avg; DS gives 184 C/W (SOT25): 0.41 A continuous at 4.65 V in = 0.55 W = about 100 K rise (shutdown 160 C). (c) USB unconfigured limit is 100 mA, the notes only state 500 mA | Add bring-up checks: USB-only cold start with J4 module and 66 uF, sustained Wi-Fi TX + GNSS (U5 temperature), VBUS current at enumeration; state the continuous current limit of the USB path and the 100 mA / 500 mA assumption | OPEN |
| HW047-S2-05 | MINOR | R02 sheet 4 note 12 (radio-only, REQ-13) | Note says "U5 off (no input)". Real state: EN is tied to VBUS_D, which is lifted by the +3V3 rail through U5 (pass element in reverse, VIN about 3.2 V > EN VIH 1.5 V), so U5 stays enabled and VBUS_D sits at about 3.2 V. D7 is reverse-biased by that voltage; the only path toward the USB VBUS pin / a host is the SS34 reverse leakage (up to 0.5 mA at 40 V and 25 C, rising with temperature). REQ-13 "no back-feed" therefore holds to leakage level, not zero | Reword note 12 (U5 enabled in reverse dropout, leakage-limited); add a bring-up measurement of VBUS pin voltage/current with radio-only power and a cable to an unpowered host; optionally add a defined bleed resistor VBUS to GND | OPEN |
| HW047-S2-06 | MINOR | R02 sheet 8 / U6 symbol pins 13, 15-18 | Pins 16/17 are labelled SDA/SCL (u-blox MAX names); on the fitted ATGM336H they are RXD1/TXD1 (13/15/18 reserved). Open, so no electrical effect, but the drawing misdescribes the primary part | Label by the ATGM336H-5N names (RXD1/TXD1/RSV), mention MAX names in the note only | OPEN |
| HW047-S2-07 | MINOR | R02 sheet 8 / R19, U6 `Alt_DropIn` | The field says R19 10R "limits" the MAX-M10S alternate (no internal VCC_RF limit). A 10 ohm 0402 (62.5 mW) cannot limit a short (3.3 V / 10 R = 330 mA, 1.1 W): it would burn open. Alternates 5N71 / MAX-M10S / L76K are not verified drop-in (pin 7 V_IO, pin 15 VIO_SEL, pin 4 TIMEPULSE/SAFEBOOT remarks seen only in secondary sources) | Reword: R19 is not a current limiter for the alternate; mark all alternates "unverified, needs bring-up" | OPEN |
| HW047-S2-08 | MINOR | R02 sheets 2, 7, 8 (SCH-09, REV-15/18) | Sheet 8: net names GPS_RX / 1PPS overlap the TP13 / TP12 circle symbols; sheet 7: SW1 value "RESET" crosses the R9/C20 EN wire and the C20 label touches the SW1 wire. Contents row 4 does not list the D7/U5 USB LDO; Cover BOARD text still describes only NEO-6M + SuperMini, no R02 options | Move labels clear; update contents row 4 and the cover board description | OPEN |
| HW047-S2-09 | INFO | R02 footprints | U3 3D model is the stock ESP32-C6-MINI-1 STEP (same 13.2x16.6 land pattern, pad geometry verified); U6 uses the u-blox MAX footprint (pitch 1.1, 9.7x10.1, pad 1.8 mm long vs 0.9 mm ZKW land pattern, pin order verified) - acceptable, record the assumption | none | INFO |
| HW047-S2-10 | INFO | ERC / netlist tooling | ERC is clean but "Global label only appears once" is disabled in the project (as R01). `kicad-cli sch export netlist --variant X` outputs the base DNP flag plus the variant table and does not flatten DNP; effective DNP per variant was derived by script, BOM drafts are correct. TP10-TP13 are floating pads in variants without U3/U6 (harmless) | none | INFO |
| HW047-S2-11 | INFO | Schematic UUIDs | Every sheet/project UUID in `.kicad_pro` changed vs HEAD (generator rebuild); PCB footprint paths already carry the new UUIDs. Out of scope here, but the PCB review must confirm "update PCB from schematic" parity | PCB review item | INFO |

## HW-050 R02 schematic delta re-review #2 (after HW-048, working tree, uncommitted)
Reviewer 2. Checks run: `kicad-cli sch erc` on `Hardware/ASELGATE_4021.kicad_sch` (0 errors, 0 warnings); netlist export default (all 6 variants' effective DNP derived from the netlist variant tables); script diff of components and nets vs HEAD 2170a41 (nickname `ASELGATE_4021-R01` to `ASELGATE_4021` normalised) and vs the previous R02 netlist; BOM drafts of all 6 variants compared by script with the effective DNP sets; schematic PDF re-exported and pages 4, 5, 7, 8 inspected; `.kicad_pro` net classes read; JLC data (C12669, C18830, C193402) via `tools/jq.py`; AP2112 DS39724 and ZKW manual from the earlier review.
Netlist diff vs HEAD (only intended changes): the rename changes only the footprint nickname, no other field of any R01 component changed except the R2 Notes text. R01 nets: only GPS_TX changed (R2.2 and U2.11 moved to new net ESP_TX, J2.4 added), the former unconnected J2.4/J2.5/J3.6/J4.2 are now connected; no net lost. New vs previous R02: D8, R20, R21, R22, nets ESP_TX, GPS_RX, USB_ESD_D+/-, Net-(R21-Pad2); TP13 removed; L2 now 27 nH C12669; text/notes only elsewhere.
REQ-16 wiring: SuperMini J2.4 = IO4 and J2.5 = IO3, J3.6 = IO10; U3 pin 18 = IO4, pin 6 = IO3, pin 16 = IO10 (matches DS Table 3-1 and the SuperMini row order). GPS_TX = {J4.3, U6.2, U3.18 / J2.4, D5, TP4, R20.1}; ESP_TX = {U2.11 T1IN, R2.2 pull-up, U3.6 / J2.5, R20.2}; GPS_RX = {J4.2, U6.3, U3.16 / J3.6, R22.2}. Boot: GPIO3 and GPIO10 are not strapping pins (strapping = 2/8/9); GPIO3 high-Z at reset is held high by R2 so the radio sees idle; GPIO10 only selects the JTAG source if eFuse JTAG_SEL is burnt (default 0, no effect); GPIO4 = MTMS only used when pad-JTAG is enabled, USB-JTAG is the default.
Variants (effective fitted sets, all 6, equal to README text and BOM drafts): default Full-module: J2/J3/J4 fitted, U3/U6 blocks, D7/D8, R20/R21/R22 DNP. ESP_ASM: U3 block + D7/D8/U5 fitted, J4 fitted, J2/J3, U6 block, R20, R21, R22 DNP. GPS_ASM: U6 block incl. R22 fitted, J2/J3 fitted, J4, U3 block, R20, R21 DNP. ALL_ASM: both blocks fitted, J2/J3/J4, R20, R21 DNP. GPSONLY_MOD: J4 + R20 fitted, everything else optional DNP. GPSONLY_ASM: U6 block + R20 + R22 fitted, J2/J3/J4, U3 block DNP. R20 is fitted only in the two variants with no ESP32 (J2/J3 and U3 both DNP), never with an ESP32; R21 and C25/C26 DNP in all 6. Exactly one driver on GPS_TX (J4 or U6), ESP_TX (ESP32 or R20 bridge) and GPS_RX (ESP32 only): no contention in any variant. LEDs D5/D6 unchanged (D5 on GPS_TX idles high).
HW-047 items: S2-01 CLOSED (U6 pin 7 on Net-(R21-Pad2), floating, R21 DNP in all variants, notes updated). S2-02 CLOSED (classes USB and RF exist with patterns for USB_D+/-, USB_ESD_D+/-, ESP_D+/-, GNSS_ANT, GNSS_RF_IN). S2-03 CLOSED with a MINOR remainder (D8, see below). S2-04 CLOSED (power notes 13-16: 184 C/W thermal, ~0.3 A continuous limit, foldback, 100/500 mA, bring-up checks a-e). S2-05 CLOSED (note 12 rewritten, leakage-level back-feed, check 16e). S2-06 CLOSED (U6 pins 16/17 = RXD1/TXD1 in netlist). S2-07 CLOSED (R19 "not a current limiter", alternates marked UNVERIFIED, R21 for MAX VCC_IO). S2-08 mostly closed (Contents rows 4/5, cover BOARD text and REQ-16 notes updated; TP13 net-text overlap gone; residual cosmetic items below). L2 27 nH C12669 (LQG15HS27NJ02D, 53k stock, Extended, SRF 1.7 GHz, ~270 ohm at 1575 MHz, alt C18830 SRF 1.6 GHz) is a sound choice for the bias choke.

### Review results
Verdict: PASS (no MAJOR, 0 open blocking items; 3 MINOR documentation/cosmetic items, 2 INFO). ERC clean.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW050-S2-01 | MINOR | Sheet 4 / D8 SMF5.0A vs U5 abs max 6.5 V (judgement of the designer's flag) | SMF5.0A breakdown 6.4-7.0 V, Vc 9.2 V at 21.7 A (8/20 us); clamp at about 7.0 V for ~1 A, minus D7 drop 0.3-0.5 V gives about 6.1-6.7 V at U5 VIN, i.e. at or slightly above the 6.5 V stress rating for the upper tolerance. For hot-plug ringing (low energy, short, few 100 mA) this is adequate and a large improvement over no clamp; it is NOT a surge-class protection. D8 leakage at 5 V (<= 0.8 mA max, typ. far lower) is negligible. Margin is tight but acceptable for a hobby board | Keep bring-up check 16(b) as a gate (scope VBUS at U5 VIN on hot-plug, < 6.5 V); if it fails add a few ohm / ferrite in series with D7 or lower C21. No schematic change required now | OPEN (bring-up) |
| HW050-S2-02 | MINOR | Project-README variants table (R02) | Rows for Full-module, ESP_ASM, GPS_ASM list DNP/fitted sets without D8, R20, R21, R22 (e.g. Full-module "R9-R19"; actual DNP also D8, R20-R22). The paragraph below the table covers it, the table itself is stale; netlist and BOM drafts are correct | Add D8 (U3 block), R22 (U6 block), R20, R21 to the table rows | OPEN |
| HW050-S2-03 | MINOR | Sheets 4/7/8 (SCH-09) | Cosmetic: TP12 net text still touches its circle (sheet 8); C20 "1uF" crowded by the SW1 label (sheet 7); D8 label partly hidden by the DNP cross (sheet 4, default variant). Sheet 5 rotated GPS_TX/ESP_TX port labels are small but legible | Nudge the labels | OPEN |
| HW050-S2-04 | INFO | REQ-16 behaviour | Full-module now sends GPS data to the radio only through the ESP32 firmware (R20 DNP); with no ESP32 module plugged nothing reaches the radio unless R20 is fitted by hand (documented in README). Firmware needs 3 UART links on 2 HW UARTs (one software UART at 9600), documented in notes | none | INFO |
| HW050-S2-05 | INFO | PCB (out of scope) | 2 known DRC shorts from the rewiring expected until layout; schematic UUIDs of the rename are consistent | layout stage | INFO |

## HW-049 R02 schematic delta re-review #1

Reviewer #1 of 2 (depth High). Scope: Designer rework HW-048 on the R02 working tree (uncommitted, on HEAD `2170a41`): REQ-16 rewiring, fixes for HW-046/HW-047 findings, new D8 / R20-R22, variants GPSONLY_MOD / GPSONLY_ASM, project rename to `ASELGATE_4021`. PCB not in scope (2 known DRC shorts from the rewiring expected until the R02 layout).

Checks run:
- `kicad-cli 10.0.8 sch erc --severity-all` on `Hardware/ASELGATE_4021.kicad_sch`: 0 errors / 0 warnings.
- `kicad-cli sch export netlist --format kicadxml` (contains all 6 variant DNP sets), parsed and compared with (a) the HEAD R01 netlist (`git archive`) and (b) my HW-046 R02 netlist.
- R01 parts vs HEAD: no value/footprint change apart from the library nickname `ASELGATE_4021-R01:` -> `ASELGATE_4021:`; only field change is R2 Notes. Footprints in `ASELGATE_4021.pretty` byte-identical to HEAD `ASELGATE_4021-R01.pretty` except the 3D model path (3 files); 3D shapes byte-identical; fp/sym-lib-table nickname only. -> rename = nickname only.
- R01 pins with changed partners (all intended, REQ-16): U2.11 T1IN + R2.2 GPS_TX -> ESP_TX (+ J2.5 IO3, U3.6 IO3, R20.2); GPS_TX keeps J4.3, D5, TP4 and gains J2.4 IO4, U3.18 IO4, U6.2, R20.1; GPS_RX new = J3.6 IO10, U3.16 IO10, J4.2 RX, U6.3 RXD, R22. Pin names checked: SuperMini J2 4 = IO4 / 5 = IO3, J3 6 = IO10; MINI-1 DS Table 3-1 IO3 = 6, IO4 = 18, IO10 = 16. No other R01 net changed.
- Other deltas vs HW-046 netlist: D8 on VBUS (pin 1) / GND; U6.7 moved off +3V3 to R21 (DNP); USB_ESD_D+/- named; TP13 removed (GPS_RX now an ESP net); SW1 pin 1/2 swapped (no effect); L2 27 nH C12669.
- 6 BOM drafts vs netlist variant DNP: all match (DNP column, Qty, no missing ref).
- Variant fitted sets: R20 fitted only in GPSONLY_MOD / GPSONLY_ASM, where J2/J3 and U3 are DNP; R21, C25, C26 DNP everywhere; R22 with the U6 block; D8 with the U3 block.
- Drivers per net, all 6 variants: GPS_TX = J4.3 or U6.2 (one per variant); ESP_TX = ESP GPIO3 (J2.5 or U3.6) or R20 (only when no ESP); GPS_RX = ESP GPIO10 or nothing (GPSONLY: idle by R22 / NEO-6M module). No contention in any variant.
- Boot: GPIO3 / GPIO10 / GPIO4 are not strapping pins (DS Table 4-1/4-3; GPIO10 = FSPICS0, free on the in-package-flash C3FN4). GPIO3 high-Z at reset -> R2 10k keeps T1IN at mark; GPIO10 high-Z -> R22 (U6) or the module input. U0TXD (GPIO21) boot log stays off the radio path.
- Net classes in `ASELGATE_4021.kicad_pro`: USB (USB_D+/-, USB_ESD_D+/-, ESP_D+/-), RF (GNSS_ANT, GNSS_RF_IN): present.
- Sheet PNG/PDF (Review/R02, 23:26) p4, p5, p7, p8 inspected (zoomed crops from the PDF).

D8 vs AP2112K (6.5 V abs max): SMF5.0A Vbr 6.4-7.0 V, Vc 9.2 V at Ipp. A TVS cannot keep a sustained 6.5-9 V input below 6.5 V; it only cuts fast transients. Fast events (ESD, hot-plug ringing) reach U5 through D7 into C21 10 uF: 8 kV / 150 pF = 1.2 uC -> about 0.12 V on C21, so U5 sees no real overshoot. Remaining exposure = a faulty > 6.5 V DC source, which no TVS fixes. Judgement: margin is fine for USB 5 V use; accepted as INFO.

Status of my HW-046 findings:

| Finding ID | Status | Evidence |
| :--- | :--- | :--- |
| HW046-R1-01 | VERIFIED | L2 = LQG15HS27NJ02D (C12669, SRF 1.7 GHz), p8 note 4 updated |
| HW046-R1-02 | VERIFIED | R19 Notes "NOT a current limiter"; U6 Alt_DropIn: MAX-M10S needs R21 + external limiter |
| HW046-R1-03 | VERIFIED | Nets USB_ESD_D+/- (U4.4/6 - R16/R15), net class USB for all 3 pair segments |
| HW046-R1-04 | PARTLY | U5 fields, SW1 text and R13/R14 fixed; new overlaps see HW049-R1-02 |
| HW046-R1-05 | ACCEPTED (doc) | Power notes 14-16 describe inrush / foldback start and bring-up checks; Manager to record user acceptance |
| HW046-R1-06 | OPEN (INFO) | LMR51420 SW-vs-VIN abs max still not checked against SLUSEF6C by me |
| HW046-R1-07 | VERIFIED | R22 10k pull-up on GPS_RX (U6 block); RXD now driven by ESP GPIO10 |
| HW046-R1-08 | VERIFIED | p3 load budget lists U3 / U6; U6 Description VCC 3.3 V +-10 % |

New findings:

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW049-R1-01 | MINOR | Project-README "Variants" R01 table row A, line "R01 rows above remain module-fitting choices on the Full-module board" | After REQ-16, row A "Only NEO-6M fitted (GPS -> radio)" no longer works on the Full-module board: GPS_TX reaches T1IN only through the ESP32 or R20 (DNP). The text contradicts p2 / p5 notes ("no GPS data to the radio unless R20 is fitted by hand"). | Update row A: needs GPSONLY_MOD (R20 fitted) or R20 hand-fitted, and never plug a SuperMini afterwards. | OPEN |
| HW049-R1-02 | MINOR | SCH R02 p4 D8, p5 GPS_TX port at TP4, p8 R21/R17, TP12 (SCH-11) | p4: "D8" / "SMF5.0A" text sits on the D8 body. p5: the vertical GPS_TX hierarchical label crosses the GPS_TX wire next to TP4. p8: R21 value "0R DNP" lies on the R17 body, R17 "10k" touches R21; the TP12 circle covers its own reference. Readable, but SCH-11 says no overlap. | Move fields / labels, re-export PNG (SCH-12). | OPEN |
| HW049-R1-03 | INFO | SCH R02 p4 D8 (and R01 D2) symbol | D8 is a unidirectional TVS drawn with the A1/A2 bidirectional symbol; polarity is only in the Notes (pin 1 = K on VBUS). Netlist/footprint orientation is correct (SOD-123F pad 1 = K on VBUS). | Optional: unidirectional TVS symbol (K/A) so the drawing shows the cathode. | OPEN |
| HW049-R1-04 | INFO | SCH R02 p8 U6 pins 16/17 | Pins renamed RXD1/TXD1; the ZKW ATGM336H-5N manual v1.0 table 2.4 used for the review names them SDA/SCL (I2C). Both unconnected, so no electrical effect. | Name the source of the RXD1/TXD1 labels in the U6 Notes, or keep SDA/SCL. | OPEN |
| HW049-R1-05 | INFO | REQ-16 firmware / Full-module with R20 hand-fitted | If a user hand-fits R20 on a Full-module board and later plugs a SuperMini, GPIO3 and the GPS TX drive T1IN together through 0R. Documented on p2/p5/p8 and in R20 Notes. | Keep the warning; optional silk note at R20 in the R02 layout ("R20 only without ESP32"). | OPEN |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta (HW-048) | R02 working tree on `2170a41` | ERC 0/0; netlist diff vs HEAD and vs HW-046 (only intended changes, rename = nickname only); 6 variants vs README / BOM drafts; per-net driver check; GPIO3/4/10 boot behaviour vs DS; D8 vs AP2112K | **PASS** (no CRITICAL/MAJOR; 2 MINOR + 3 INFO new, HW046-R1-04 partly open, R1-06 INFO open) |

## HW-054 R02 schematic delta review (REQ-17 OLED, M3/W1 antenna, label moves)

Second independent Reviewer (clean context). Scope: uncommitted R02 working tree vs `d87b7c3` (HW-049/HW-050 PASS). PCB not in scope.

Checks run: `kicad-cli sch erc --severity-all` = 0 violations. Netlist (kicadxml) diff vs `git archive d87b7c3`: only added J8, M3, M4, R23, R24, C28, C29, W1; changed pins only J2.7 / U3.13 -> I2C_SCL and J2.8 / U3.12 -> I2C_SDA (previously unconnected); no other pin changed, no part value / footprint changed. J8: 1 +3V3, 2 GND, 3 I2C_SCL, 4 I2C_SDA; R23 SDA / R24 SCL to +3V3; C28 / C29 +3V3-GND. Footprint vs user CSV: pitch 2.54, pin order VCC/GND/SCL/SDA, 4 NPTH 2.2 mm at (-7.84, 0.5), (15.46, 0.5), (15.46, 24.3), (-7.84, 24.3) = CSV holes (2.00/25.30, 2.00/25.80) minus pin 1 (9.84, 1.50): exact; NPTH have no net. Effective DNP per variant (base + variant overrides): J8 / R23 / R24 / C28 / C29 / M4 fitted in default, ESP_ASM, GPS_ASM, ALL_ASM and DNP in GPSONLY_MOD / GPSONLY_ASM; M3 / W1 fitted only where U6 is fitted (ALL_ASM, GPS_ASM, GPSONLY_ASM), DNP in default, ESP_ASM, GPSONLY_MOD. BOM drafts match. LCSC C2718488 (J8), C23162 (R23/R24), C15850 (C28), C14663 (C29) present. Sheet 9 rendered and read.

Verdict: PASS (0 BLOCKER, 0 MAJOR; 2 MINOR, 3 INFO).

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW054-R2-01 | MINOR | BOM drafts, M3 / M4 / W1 in fitted variants | DNP column blank for these user-supplied lines (no LCSC, no footprint, no PnP); their Notes say "DNP in the PCBA BOM" | At release make the JLC BOM generator drop USER-SUPPLIED lines (or mark them DNP); check-bom must not list them as assembled | OPEN (release) |
| HW054-R2-02 | MINOR | Sheet 9, M4 | M4 value text crosses the dashed outline; title block date still 2026-11-30 | Nudge text, update date | OPEN |
| HW054-R2-03 | INFO | Sheet 1 power tree / power notes | OLED load (~20 mA typ, up to ~30 mA) not in the +3V3 load list; negligible vs 2 A buck, but small against the ~0.3 A USB U5 continuous figure | One phrase in the load list | OPEN |
| HW054-R2-04 | INFO | I2C | GPIO0 / GPIO1 are not strapping pins (2, 8, 9 are) and are free on SuperMini J2 7/8 and MINI-1 pins 12/13; 4.7k x2 pull-ups plus typical module 4.7-10k = 2.3-3.2k, ~1.4 mA < 3 mA sink; C28 10 uF + C29 100 nF adequate. Some SuperMini clones may add pull-ups: check at bring-up (I2C scan) | none | INFO |
| HW054-R2-05 | INFO | NPTH vs R6 | NPTH are netless with 4.8 mm copper keep-out; J8 / M4 / holes have no path to CHASSIS_GND in the netlist, so R6 remains the only GND-CHASSIS bond. Re-verify in layout (HW-052 parts are parked off-board, PCB not synced to R02 schematic yet) | layout stage | INFO |

## HW-053 R02 schematic delta review #1 (REQ-17 OLED, M3/W1 antenna, label moves)

Reviewer 1 (clean context). Scope: uncommitted R02 working tree vs `d87b7c3` (HW-049/HW-050 PASS); schematic + J8 footprint only, PCB not in scope.

Checks run: `kicad-cli sch erc --severity-all` = 0 errors / 0 warnings. Netlist diff (kicadxml, own parser) vs `git archive d87b7c3`: added only C28, C29, J8, M3, M4, R23, R24, W1; changed nets only +3V3 (+C28.1, C29.1, J8.1, R23.1, R24.1), GND (+C28.2, C29.2, J8.2), new I2C_SCL = J2.7 (IO1) / U3.13 (IO1) / J8.3 / R24.2, new I2C_SDA = J2.8 (IO0) / U3.12 (IO0) / J8.4 / R23.2; the four former `unconnected-(J2/U3-IO0/IO1)` nets removed; all other nets identical. Per-variant DNP regenerated with `kicad-cli sch export bom --variant` for 5 variants + default: OLED block fitted in default/ESP_ASM/GPS_ASM/ALL_ASM, DNP in GPSONLY_*; M3/W1 fitted only in GPS_ASM/ALL_ASM/GPSONLY_ASM (= variants with U6); matches the 6 BOM drafts and README variant table. Footprint vs user package CSV (pin 1 origin = module X 9.84 / Y 1.50): pins VCC/GND/SCL/SDA at 0/2.54/5.08/7.62, holes (-7.84, 0.5) (15.46, 0.5) (15.46, 24.3) (-7.84, 24.3) = 23.30 x 23.80, outline 27.30 x 27.80, notch 14.00 wide at 6.65 from left - all match. Text-overlap scan of the PDF (PyMuPDF span bboxes) vs HEAD export: 0 in HEAD, 2 new text/text hits + visual check.

Verdict: REWORK (0 BLOCKER, 0 MAJOR, 3 MINOR SCH-11 text fixes, 4 INFO). Electrical content is correct.

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW053-R1-01 | MINOR | SCH R02 p3 TOP LEVEL, "Display (OLED)" sheet symbol (SCH-11) | Sheet text line "R23/R24 pull-ups, C28/C29" runs into the I2C_SDA sheet-pin label ("C29" overlaps "I2C_SDA") | Shorten the text or widen the sheet symbol | OPEN |
| HW053-R1-02 | MINOR | SCH R02 p8 GNSS, R21 fields (SCH-11) - regression of the label move | HEAD: "R21" above, "0R DNP" below the body. Now "R21 0R DNP" on one line above the body; "DNP" sits on U6 pin number "7" and the pin-7 stub, "R21" touches the VCC/VBAT vertical wire | Move R21 fields clear of the pin 7 stub / number and the wire | OPEN |
| HW053-R1-03 | MINOR | SCH R02 p9 Display, M4 (SCH-11) | M4 value "OLED 0.96in SSD1306 I2C" crosses the left edge of the dashed M4 outline | Place value outside / fully inside the outline | OPEN |
| HW053-R1-04 | INFO | I2C GPIO choice | ESP32-C3 strapping pins are GPIO2/8/9; GPIO0/1 (XTAL_32K_P/N, ADC1_CH0/1) are free, not USB (18/19) or JTAG (4-7); MINI-1 pin 12 = IO0, 13 = IO1 (DS pin table) match symbol; SuperMini right row 5V, GND, 3V3, IO4, IO3, IO2, IO1, IO0 (OPEN-02) = J2.8 IO0 / J2.7 IO1 match | None | INFO |
| HW053-R1-05 | INFO | I2C pull-ups / supply | 4.7k on board in parallel with typical 4.7-10k on module = 2.4-3.2k, sink 1.0-1.4 mA < 3 mA; rise time fine for 400 kHz < 100 pF. Module LDO (662K type) fed 3.3 V gives ~3.0-3.1 V VDD while bus pulls to 3.3 V - common practice, within SSD1306 VDD+0.3 V. C28 10 uF + C29 100 nF at J8 adequate (~20 mA load) | Place C29 at J8.1 in layout | INFO |
| HW053-R1-06 | INFO | J8 NPTH vs R6 | 4x NPTH 2.2 mm, netless, copper keep-out (tracks/vias/pour) both layers; agree with not bonding to CHASSIS_GND (module hole pads may carry module GND -> second GND-CHASSIS bond besides R6). Ø4.8 keep-out is tight for a 4 mm hex nylon standoff (4.6 mm across corners) - OK | Re-check in layout that no GND/CHASSIS copper is under the standoff footprints | INFO |
| HW053-R1-07 | INFO | M3/W1, M4 BOM lines | User-supplied, no footprint/PnP; DNP column empty in fitted variants by design | Release BOM generator must drop USER-SUPPLIED lines from the JLC BOM (DFM-16) | INFO |

## HW-059 R02 PCB review #2 (independent, clean context) of commit d86ad67

Reviewer 2, review depth High (VER-13). Scope: `Hardware/ASELGATE_4021.kicad_pcb` (+ .kicad_dru, .kicad_pro) at `d86ad67`, working tree clean. Design files not modified.

Checks run: `kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors` = 14 items, all expected: 8 excluded `pth_inside_courtyard` (J3 pads in J2 courtyard, HW-010) + 6 `missing_footprint` for the BOM-only FC1, M1-M4, W1; 0 errors, 0 unconnected, 0 parity mismatches, 0 isolated copper, 0 slivers, 0 dangling. Severities in .kicad_pro not weakened (clearance, silk, unconnected, shorting, courtyard = error). Custom DRU: width rules min = max per class, 3 `ignore` rules and 3 "low parts under module" rules, all narrowly scoped (J7 mask, J6/J7 silk at edge, J4/J2/J8). Own pcbnew scripts: footprint inventory, per-net width / length / via table, zone and rule-area list, filled-island scan, copper inside the U3 keep-out, edge distances, designator rules, text bounding boxes, J8 pad / hole geometry; F.Cu / B.Cu / silk exports and a 3D render in a temp folder.

Results by topic:

- Board 80.75 x 75.50 (outline 100.00..180.75 x 100.00..175.50), 2 layers, H1-H4 4.0 mm from each edge, as README.
- Track widths (X-06): GND 0.5 (169) + 0.3 (1, U2 neck), +3V3 0.6 (188) + 0.3 (1), VIN 0.8 (31) + 0.5 (1, EN neck), VIN_RAW 0.6, RF 1.2 (2), USB 0.3 (43), Default 0.3 (548), Chassis 1.5 (141) + 0.9 (J1 neck) + 0.6 (J6 and USB-end necks) + 0.5 (R6 neck). Only the documented necks deviate.
- CHASSIS ring under J6 (user request): 0.6 mm neck on F.Cu and B.Cu at x = 179.90, y 112.50..125.35, inside rule area RING_NECK_J6; J6 shell pad edge x = 178.95 -> 0.65 mm to the neck (>= 0.5 required); neck to board edge 0.55 mm; connected at both ends (no dangling, no unconnected). J7 gap ends on stitching vias. Ring gap at the top over the U3 antenna from x = 152.85 to the H4 pad (~173), covers the keep-out. R6 stays the only GND-CHASSIS bond (DRC shorting 0).
- U3 antenna: module courtyard 155.41..168.90 x 99.86..116.75, antenna end 0.1 mm inside the top edge (flush), footprint keep-out F.Cu + B.Cu 153.55..170.75 x 95.0..105.4 (pads start at y 105.7). No track, via, pad or pour fill inside it (script plus both layer images). Nearest metal outside: unpopulated J2 pad 1 about 0.3 mm from the left edge of the keep-out (2.3 mm from the module body), H4 pad / ring 2.5 mm right, J6 about 10 mm, U6 about 7 mm below the pad row. Espressif's numeric keep-out figures could not be checked (no MINI-1 datasheet in `Hardware-Library/datasheets/local-cache`, offline): the keep-out is the footprint's own, and the footprint is the stock C6-MINI-1 one (same 13.2 x 16.6 outline). See HW059-07.
- RF line J7 -> U6.11: F.Cu 1.2 mm, 2.18 + 3.15 mm with R18 (0R) in line and the L2 bias tee, no vias; B.Cu under it is solid GND (image); gap 0.2 mm (GND zone clearance). My CBCPW conformal-mapping estimate (h 1.6, w 1.2, g 0.2): Z0 = 51.6 / 52.6 / 53.6 ohm for er 4.6 / 4.4 / 4.2, within 10 % of 50 ohm; at 1.575 GHz a 5.3 mm line is electrically short. Far from the SW node (L1 about 42 mm) and from the antenna.
- J8 OLED: pad 1 (150.09, 145.40) +3V3, 2 GND, 3 I2C_SCL, 4 I2C_SDA = silk VCC / GND / SCL / SDA; NPTH at (142.25, 145.90), (142.25, 169.70), (165.55, 145.90), (165.55, 169.70) = CSV pattern (23.30 x 23.80); module outline 140.2..167.6 x 143.85..171.75; four 4.8 mm keep-outs without copper; only C28 / C29 / R23 / R24 (low) under the module; C29 3.2 mm from J8.1.
- Pours: all filled islands (F.Cu 32 outlines, B.Cu 14) each contain at least one GND via or pad; smallest meaningful island 3.3 mm2.
- Edge distance (PCB-24, < 3 mm): J1 (documented), J5 (documented), J2 (-0.55) and J3 (1.43) (R01, USB flush), U3 antenna end, J6 / J7 edge connectors, D8 2.25 mm (see HW059-04).
- Designators (X-07): all 1.0 mm / 0.15 mm, 0 deg except J5 (90 deg), all visible except LOGO1; 31 of about 100 use the below / left fallback.
- LEDs (X-05/X-08): D4 / D5 / D6 at x = 176.85 (3.9 mm from edge), outermost, inverse-contrast labels GPS / RADIO / PWR + DEBUG present. Test points grouped with own GND TPs (X-11).

USB pair table (DIF-11): net class USB 0.3 mm, FS 12 Mbit/s.

| Pair | Segments (J6 -> U4 -> R15/R16 -> U3) | Length D+ / D- | Vias D+ / D- | Layer changes |
| :--- | :--- | :--- | :--- | :--- |
| USB_D | J6 -> U4 | 8.6 / 9.1 mm | 0 / 2 | D- hops to B.Cu |
| USB_ESD_D | U4 -> R15/R16 | 4.5 / 12.1 mm | 2 / 2 | B.Cu part on both |
| ESP_D | R15/R16 -> U3 | 1.8 / 2.1 mm | 0 / 0 | none |
| Total | | 14.9 / 23.3 mm (skew 8.4 mm) | 2 / 4 | |

Verdict: **PASS** for commit d86ad67 (0 BLOCKER, 0 MUST-FIX; 6 MINOR, 2 NOTE). The layout is electrically sound; the minors are silk / documentation items for the Designer before release.

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW059-01 | MINOR | Silk at the J8 module outline (x <= 167.6, y >= 143.85) | Labels GTX (166.7..169.6), ERX (166.5..169.6), TP8 GND (166.4..169.6) and RST (167.1..170.1) start 0.5-1.2 mm under the module edge; refs C29 (y 143.16..144.85) and R23 straddle the module top edge; C28 / R24 refs are fully under it. In the 3D render the first letters are hidden ("TX", "RX", "ND") | Shift the TP4/7/8 labels right of x = 167.6 or to the other side of the pads; keep or accept C29 / R23 refs (under the display) | OPEN |
| HW059-02 | MINOR | Silk TP10-TP12, TP4 / SW2 (X-07 no overlaps) | Ref boxes of TP10 / TP11 / TP12 (3.92 mm wide at 3.70 mm pitch) overlap 0.22 mm each; TP4 ref (169.22..172.18) touches "BOOT" (171.9..176.0); renders as "TP10TP11TP12" and "TP4BOOT". DRC silk_overlap does not catch it (glyph strokes) | Increase the TP pitch or move refs / BOOT label so a gap >= 0.5 mm remains | OPEN |
| HW059-03 | MINOR | USB pair, README line 35 "pair table TBD" | Table above: skew 8.4 mm, D- has 4 vias against 2 for D+ (README: "symmetric, no vias if possible"); USB_ESD_D+ / D- run 4.5 vs 12.1 mm. Functionally harmless at FS (about 55 ps skew, total < 25 mm) | Record the pair table in README (DIF-11) and accept the skew, or equalise the USB_ESD pair | OPEN |
| HW059-04 | MINOR | D8 (176.25, 126.4) | Courtyard 2.25 mm from the right edge; PCB-24 asks for >= 3 mm except J1 / J5 / antenna ends; no recorded exception (D8 "right at J6" is the reason) | Add a user-approved exception line to the README PCB notes, or move D8 | OPEN |
| HW059-05 | MINOR | README X-06, X-02, PCB notes | X-06 names `Hardware/ASELGATE_4021-R01.kicad_dru`, actual `ASELGATE_4021.kicad_dru`; X-02 branch lengths (ESP_RX 56-77 mm) not updated for R02 (ESP_RX 182 mm, GPS_TX 168 mm, ESP_BOOT 136 mm, ESP_EN 114 mm including both variant branches; 9600-115200 baud, acceptable); HW-057 board-only edits (GND ties, USB / VBUS re-route, stitching) are not in pcb_build.py, so regenerating would lose them | Fix the file name, add the R02 lengths to X-02, state that the .kicad_pcb is the source of truth (or sync the generator) | OPEN |
| HW059-06 | MINOR | F.Cu GND island (168.3..169.4, 154.6..155.4) | 0.75 mm2 pour fragment held by one via near TP4 / R3; X-09 "no needless voids / slivers" | Remove the fragment or merge it into the pour | OPEN |
| HW059-07 | NOTE | U3 antenna surroundings | Keep-out is clean, but copper (unpopulated J2 pad 1 at about 0.3 mm, GND pour, H4 ring at 2.5 mm) sits right outside it; Espressif's recommended clearance around an on-board PCB antenna could not be verified here (no datasheet cached) | Bench test Wi-Fi RSSI against R01 (SuperMini) at bring-up; Wi-Fi range reduction accepted by user in X-01 | NOTE |
| HW059-08 | NOTE | J6 / J7 overhang, SW2 | J6 courtyard 0.54 mm and J7 0.39 mm beyond the edge (stock footprints, by design); BOOT SW2 is 2.6 mm from the 13.7 mm OLED glass edge (finger access tight but free); R6 remains the single bond, H1-H4 on CHASSIS_GND | none | NOTE |

## HW-058 R02 PCB review #1 (independent, clean context) of commit d86ad67

Reviewer 1, review depth High (VER-13). Scope: `Hardware/ASELGATE_4021.kicad_pcb` / `.kicad_dru` / `.kicad_pro` at `d86ad67` (Hardware/ clean vs HEAD) + re-check of the HW-053 schematic items. Design files not modified; all exports in the reviewer scratch folder. Coordinates are board-relative (board origin = KiCad (100, 100)).

Checks run: `kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors` = 0 errors, 0 unconnected, 0 warnings (isolated_copper / dangling / sliver are warning-level in .kicad_pro and none was reported); 8 excluded `pth_inside_courtyard` (J3 in J2, HW-010) + 6 `missing_footprint` parity items for BOM-only FC1, M1-M4, W1. `kicad-cli sch erc --severity-all` = 0. KiCad 10.0.8 pcbnew Python (read-only): track widths per net, B.Cu lengths, zone fill fragments with via / pad count, RF gap sampling (2 um step), USB / VBUS geometry, footprint and designator positions, silk texts; layer PDFs rasterised (F.Cu, B.Cu, silk) and `pcb render` top / bottom. GCPW Z0 by conformal mapping (Wadell). Espressif ESP32-C3-MINI-1 datasheet v2.2 (Fig. 11-1, revision history) and ESP32-C3 Hardware Design Guidelines (module positioning) read.

Verified OK: board 80.75 x 75.50 mm, H1-H4 at the corners; X-06 widths enforced by DRU min = max, all exceptions are the documented necks (GND / +3V3 0.3 in U2, VIN 0.5 EN_NECK, CHASSIS 0.5 R6, 0.9 J1, 0.6 USB end and J6); CHASSIS ring continues under J6 as 0.6 mm neck on F.Cu + B.Cu at x 79.9, y 12.5..25.35, 0.65 mm to the J6 rear shell pads, 0.55 mm to the edge (user request met); J7 gap on F.Cu only, B.Cu ring continuous; U3 keep-out F.Cu + B.Cu x 53.55..70.75, y -5.0..5.4 = DS Fig. 11-1 antenna area (about 5.4 mm) + 2 mm each side, empty; antenna end flush (0.11 mm inside the top edge), ring / pour gapped; RF line F.Cu 1.2 mm, 2.19 + 3.15 mm, no vias, B.Cu GND under the whole line, fence vias both sides at <= 4.3 mm pitch (< lambda_g/20 = 5.2 mm at 1.575 GHz); J8 pin 1 (50.09, 45.40), NPTH keep-outs both layers, no CHASSIS path, R6 the only GND-CHASSIS bond; LEDs D5 / D6 / D4 outermost at x 76.85 with knockout GPS / RADIO / PWR / DEBUG; TP groups equal pitch with own GND; 0.5 mm courtyard rule passes.

HW-053 schematic items (own PDF export, sheets 3 / 8 / 9): HW053-R1-01 CLOSED (sheet symbol text "R23/R24, C28/C29" clear of the I2C_SDA pin); HW053-R1-02 CLOSED ("R21" above, "0R DNP" below the body, clear of pin 7 and the wire); HW053-R1-03 / HW054-R2-02 CLOSED (M4 value below the outline); title-block date 2026-12-01 on all 9 sheets.

Note: HW-059 (Reviewer 2) was already in the working tree; read only after these measurements were done. Disagreement: HW-059 states a 0.2 mm GCPW gap; measured 0.25 mm (HW058-03).

Verdict: **REWORK** for commit d86ad67 (0 BLOCKER, 1 MAJOR, 9 MINOR, 3 NOTE). HW058-01 closes by re-routing, or by a recorded user-accepted deviation (X-02 style) for the assembled-GNSS / assembled-ESP32 variants.

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW058-01 | MAJOR (must-fix) | B.Cu under U6 (courtyard 58.85..70.75 x 23.95..34.65) and U3 (55.41..68.90 x 0..16.75) | PCB notes: "solid GND under U6", "solid GND on B.Cu under it" (RF line); RF-03, LAY-16/17. B.Cu signal copper under U6 about 68 mm: ESP_BOOT 13.1, I2C_SDA 12.3, U6 ON/OFF 10.9, +3V3 9.9, VBUS 7.4, ESP_RX 6.7, U0RX 5.3, GPS_TX 1.8; under U3 about 33 mm (ESP_RX2 10.7, GPS_TX 7.6, ESP_TX2 6.2, IO2 3.1, U0TX 2.5, +3V3 2.5). The B.Cu GND under U6 is cut into fragments held by one via each: (66.5..71.3, 28.6..33.4) 12.4 mm2 under the U6 RF pin / start of the RF line, (59.3..64.4, 17.8..31.0) 29.8 mm2. I2C / UART edges under a GNSS receiver with a broken return plane = desense risk; no accepted deviation (X-02 is R01 only) | Move these runs out from under U6 / U3; keep B.Cu under U6 and the RF line one solid pour with several vias; or record a user-accepted deviation with the measured lengths | OPEN |
| HW058-02 | MINOR | Whole board, LAY-16 / X-02 | B.Cu signal copper about 580 mm (B.Cu total 973 mm incl. CHASSIS 284, GND 33): ESP_BOOT 130.6, ESP_EN 106.0, GPS_TX 83.2, +3V3 74.9, I2C_SCL 41.3, ESP_RX 33.8, I2C_SDA 33.0; R01 accepted 30.6 mm. B.Cu GND = 14 fragments (main 3371 mm2), 7 held by a single via, e.g. (43.4..48.1, 45.1..48.5) 8.2 mm2, (37.6..49.3, 36.1..47.8) 11.9 mm2, (30.8..36.9, 13.2..28.5) 41.0 mm2, (68.6..71.6, 19.2..20.2) 2.0 mm2. ESP_EN reset line 114 mm (C20 at U3 helps) | Shorten B.Cu hops, add a second stitching via per fragment, update X-02 with R02 numbers for user acceptance | OPEN |
| HW058-03 | MINOR | RF line J7 -> U6.11, RF-04 / RF-09 | GND F.Cu zone local clearance 0.25 mm; measured gap 0.252 mm both sides on both segments (G0.5 / PCB notes: 0.2 mm). Z0 (w 1.2, h 1.51, er 4.2..4.6) = 52.6..54.7 ohm at 0.25 vs 49.9..51.9 ohm at 0.2. Line about 6 mm, RL impact negligible; no impedance calculation record | Set the RF-to-GND gap to the calculated value (zone / rule override) or record 0.25 mm with its calculation as the design value (RF-09: not verified by measurement) | OPEN |
| HW058-04 | MINOR | VBUS, /Power/VBUS_D | PCB note "short and >= 0.5 mm tracks (0.4 A)"; built 0.3 mm (Default class, forced by DRU): VBUS 36.4 mm with 2 vias 0.3 drill, VBUS_D 18.1 mm. IPC-2221 external 0.3 mm 1 oz about 1 A at 10 C rise, about 60 mOhm / 30 mV at 0.5 A: functional | Add a VBUS / VBUS_D net class (0.5-0.6 mm) or update the PCB note with the calculation | OPEN |
| HW058-05 | MINOR | USB pair J6 -> U4 -> R15/R16 -> U3 (DIF-10 / DIF-11, REV-17) | Not routed coupled; vias D+ 2 / D- 4; length D+ 14.9 / D- 23.3 mm (skew 8.4 mm, about 55 ps, harmless at FS); D+ A6/B6 joined by a loop through x 74.3 under J6 (about 2.5 mm stub); D- 0.13 mm stub end at (71.57, 18.45). No pair table in design evidence (README "TBD") | Re-route as a coupled pair with symmetric vias, or accept for FS with a pair table record | OPEN |
| HW058-06 | MINOR | J6 shell over the CHASSIS neck | J6 (HRO TYPE-C-31-M-12) metal shell (F.Fab x 73.4..80.8, y 14.18..23.22; shell pads = GND) sits on the tented F.Cu CHASSIS neck (x 79.6..80.2, y 12.5..25.35). Only solder mask separates GND and CHASSIS: abraded mask = second GND-CHASSIS bond besides R6 | Keep the ring under J6 on B.Cu only (user request still met), F.Cu under the shell free of CHASSIS; or confirm from the HRO drawing that the shell bottom does not touch the PCB | OPEN |
| HW058-07 | MINOR | D8 (76.25, 26.40), PCB-24 | Courtyard x 74.00..78.50 = 2.25 mm from the right edge; no recorded exception | Move >= 3 mm in or record the exception | OPEN |
| HW058-08 | MINOR | Silkscreen X-07 / X-11 | Designators right of the part (not above / below / left): C7 (21.95, 32.30), C8 (21.95, 36.30), L1 (26.60, 22.20), H3 (8.70, 4.00), C25 (76.99, 35.56). Hidden / cut by fitted modules in the 3D render: J3 and H3 refs under the GY-NEO6MV2 outline; TP labels GTX / ERX / GND (right-aligned at x 69.65) and SW2 ref start under the OLED module edge (x <= 67.84) | Move to the allowed spots; keep TP labels fully outside the J8 module outline | OPEN |
| HW058-09 | MINOR | U3 BOM lifecycle (REV-20) | ESP32-C3-MINI-1 DS v2.2 revision history v1.5 (2024-06-05): MINI-1-N4, -H4, -H4-AZ marked NRND; BOM draft says "Active" for U3 and lists -H4 as alternate | Use an active variant (e.g. ESP32-C3-MINI-1-H4X, same land pattern) or record NRND | OPEN |
| HW058-10 | MINOR | F.Cu GND fragments, X-09 | (68.3..69.4, 54.6..55.4) 0.8 mm2, 1 via, no pad; (65.7..67.4, 11.3..15.3) 5.6 mm2, 1 via, no pad (U3 area) | Remove, merge or add a second via | OPEN |
| HW058-11 | NOTE | U3 antenna placement | Keep-out per DS; Espressif prefers the antenna outside the board or the feed point at the edge with cut-outs, >= 15 mm to the enclosure; J2 pads 1-3 (x 52.37, copper edge about 53.2) 0.33 mm outside the keep-out, H4 ring 2.5 mm away. Matches the approved G0.5 approach | Verify Wi-Fi range at bring-up | NOTE |
| HW058-12 | NOTE | README PCB notes, HW-057 coordinates | Quoted positions are +5.25 mm in x vs the board origin: J8 pin 1 README (55.34, 45.4) vs board (50.09, 45.40); SW1 (79.2, 38.9) vs (73.95, 38.90); J5 (29.5, 72.0) vs (24.25, 72.00) | State the origin or correct the numbers | NOTE |
| HW058-13 | NOTE | DRC settings | isolated_copper, track / via dangling, copper_sliver, connection_width, hole_to_hole are warning-level in .kicad_pro; with --severity-all none was reported | none | NOTE |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review #1 | R02 `d86ad67` | DRC with parity 0/0, ERC 0, per-net width / B.Cu / pour-fragment / RF-gap / USB scripts, layer images + 3D render, Espressif DS v2.2, HW-053 sheet re-check | **REWORK** (HW058-01 MAJOR; 9 MINOR, 3 NOTE) |

## HW-063 R02 schematic delta + PCB review #2 (independent, clean context) of commit 3212b58

Reviewer 2, review depth High (VER-13). Design files not modified; exports and scripts in `E:\Tools\work\ASELGATE_4021\rev2\`. Coordinates are board-relative (origin = KiCad (100, 100)). Measurements were done before reading any HW-062 text.

Checks run: `kicad-cli sch erc --severity-all` = 0; netlist (kicadxml) parsed for the REQ-17 / U3 nets; `kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors` = 0 errors outside the 8 excluded `pth_inside_courtyard` (J3 in J2), 0 unconnected, 6 `missing_footprint` parity warnings (BOM-only FC1, M1-M4, W1), 1 `track_dangling` warning (HW063-01); `check_via_in_pad.py` (KiCad 10.0.8 python) PASS (only U3.49 EPAD); pcbnew scripts: widths / lengths per net, B.Cu signal inside the U3 / U6 outlines and keep-out rule areas, B.Cu / F.Cu GND fill coverage and fragments (area, via and pad count), GCPW gap by fill sampling, J6 ring layers, board edge distances; top / bottom 3D renders + zoomed silk crops.

### A) Schematic delta d87b7c3 -> 3212b58: PASS

- OLED sheet: J8 pin 1 VCC / 2 GND / 3 SCL / 4 SDA matches REQ-17 (VCC GND SCL SDA); +3V3 on J8.1, C28 10 uF + C29 100 nF on +3V3 / GND, R23 4.7k (SDA) and R24 4.7k (SCL) to +3V3. Nets: I2C_SDA = J2.8 (IO0), U3.12 (IO0), J8.4, R23; I2C_SCL = J2.7 (IO1), U3.13 (IO1), J8.3, R24. SuperMini right-row order (5V..IO0) and MINI-1 pins 12 / 13 are consistent; GPIO0 / GPIO1 are not strapping pins. OLED parts carry GPSONLY_MOD / GPSONLY_ASM DNP variants (J8, C28, C29, R23, R24, M4); M4 is a user-supplied BOM-only item.
- U3 = ESP32-C3-MINI-1-H4X (C41349510): same footprint / pinout / land pattern as -N4 (DS v2.2 lifecycle note quoted in the fields); MPN / LCSC / Alt (N4X C50390200) / lifecycle fields updated; pins used by the design unchanged (U3.6 IO3, .16 IO10, .18 IO4, .19 IO5). Closes HW058-09. Chip rev. v1.1 compatibility note is recorded.
- M3 (active GPS antenna SMA) and W1 (u.FL - SMA pigtail) are BOM-only, USER-SUPPLIED, no footprint (the 6 parity warnings), with supply-range notes. ERC 0.
- No schematic finding.

### B) PCB review of 3212b58

Verified OK: board 84.75 x 75.50 mm (outline bbox 84.85 x 75.6 incl. line width); H1-H4 at the corners; widths per class are constant (DRU min = max; documented necks only: CC1 0.15 at J6.A5 (2.6 mm), VIN 0.5, GND / +3V3 0.3 at U2, ring 0.9 / 0.6 / 0.5); VBUS_D 0.5 (class VBUS), VBUS 0.3 with justification; vias 0.3 / 0.6 (283), 0.4 / 0.8 (9), ring 0.8 / 1.3 (61); USB lengths D+ 17.5 / D- 22.3 mm as in the README. B.Cu under the U6 outline: 0 mm signal copper, B.Cu GND fill coverage 100 % (grid 0.2 mm); under the RF line / J7 strip 100 %; U3 centre / EPAD field 100 %, antenna-side row 92.9 %; NO_B_SIGNAL_0..3 rule areas forbid tracks and DRC is clean. RF line F.Cu 1.2 mm, 3.1 + 2.2 mm, gap to the F.Cu GND measured 0.205 mm (design 0.2), B.Cu GND solid, no RF vias. CHASSIS ring under J6: B.Cu 0.6 mm neck at x 83.9, y 12.5..25.35; no F.Cu CHASSIS under the shell (shell pads at x 77.97 / 82.15); R6 stays the only bond. U3 antenna keep-out copper-free on both layers (renders). D8 courtyard 3.08 mm and SW2 3.03 mm from the edge. All GND pour fragments (F.Cu 23, B.Cu 6) have >= 2 vias, no island. Pull-ups / decoupling are at J8.

Previous findings: HW058-01 CLOSED (U6 area 0 mm, U3 centre / EPAD 0 mm; B.Cu remains only in the accepted band, see HW063-05); HW058-02 PARTLY (B.Cu signal 804 mm measured = README value, fragments fixed; user acceptance of the X-02 numbers still to be recorded, HW063-04); HW058-03 CLOSED (0.205 mm, Z0 in README); HW058-04 CLOSED; HW058-05 / HW059-03 CLOSED (pair table in README, count error HW063-06); HW058-06 CLOSED; HW058-07 / HW059-04 CLOSED; HW058-08 / HW059-01 / HW059-02 MOSTLY CLOSED (TP labels moved out of the OLED outline, TP11 staggered; new touching refs HW063-03); HW058-09 CLOSED; HW058-10 / HW059-06 CLOSED; HW058-12 CLOSED; HW059-05 CLOSED (X-06 file name fixed, R02 lengths added); HW058-11 / HW059-07 / HW059-08 / HW058-13 stay NOTE.

Verdict: schematic **PASS**; PCB **PASS** for commit 3212b58 (0 BLOCKER, 0 MAJOR; 6 MINOR, 3 NOTE). The minors are autorouter-quality / silk / documentation items for the Designer before the G1 release and need no new layout decision.

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW063-01 | MINOR | ESP_TX F.Cu stub from via (31.56, 7.88) to (34.5, 7.9) | kicad-cli DRC `track_dangling` warning (ESP_TX, 26.1 mm track at y 7.9): the long run x 8.4..34.5 continues 2.94 mm past the via that drops to B.Cu; the open end touches no pad / via; REV-22 autorouter leftover (also a 0.02 mm track / via offset; `track_not_centered_on_via` is set to ignore in .kicad_pro) | Cut the track at the via, remove the stub, re-run DRC to 0 warnings | OPEN |
| HW063-02 | MINOR | Autorouter micro segments (REV-22) | 112 track segments shorter than 0.2 mm (GND 65, +3V3 9, USB_D- 5, VBUS_D 5, ESP_EN 5, ...), down to 0.025 mm, from the SES merge; DRC clean but untidy copper; `missing_courtyard` / `track_not_centered_on_via` ignored in .kicad_pro | Merge the collinear / duplicate segments or record why not; do not use the ignore settings to hide it | OPEN |
| HW063-03 | MINOR | Silk refs J6 / D8, U5 / C21, C23 / R17 (X-07 no overlaps) | In the top render the refs touch or fuse: "D8J6", "U5C21", "C23R17" (ref text boxes also overlap in pcbnew for L1 / C17, C15 / C16, L2 / C27, R11 / U3; glyph gaps there not verified) | Move one ref of each pair (gap >= 0.5 mm) | OPEN |
| HW063-04 | MINOR | X-02, B.Cu signal copper 804 mm | README says "for user acceptance"; HW-058 saw 580 mm, R01 accepted 30.6 mm. Long detours (ESP_RX total 192 mm, GPS_TX 201 mm, ESP_TX 91 mm incl. branches; UART <= 115200 baud, EN / BOOT static). No recorded user acceptance | Manager records the user acceptance (or a decision to reroute) | OPEN |
| HW063-05 | NOTE | B.Cu under the U3 left pad column | Rule areas leave x < 59.4 free: ESP_RX (55.06..57.92, 6.4..9.2 and x 57.92, y 9.2..10.8) and ESP_TX2 diagonal (56.7, 10.3)-(62.2, 15.8) pass under the module's left pad column / bottom band; README says 22.3 mm in the band, my sum of B.Cu signal inside the U3 x-range is 107 mm (includes tracks outside the body); B.Cu GND coverage under the whole U3 body y 5.4..16.8 is 78 % | Accepted by user (HW-061 options A / 1, band under the pad rows); bench-check Wi-Fi RSSI | NOTE |
| HW063-06 | MINOR | README DIF-11 table | Says "2 vias" per line; measured USB_D+ 2 + USB_ESD_D+ 2 = 4 and USB_D- 2 + USB_ESD_D- 2 = 4 (equal count; lengths 17.5 / 22.3 mm agree) | Correct the via count | OPEN |
| HW063-07 | MINOR | TP3 (X-11 labels) | No net label under TP3 (GND of the power and UART0 rows; TP9 has "GND"); TP3 and TP10 are 0.9 mm apart so the two groups read as one row | Add a "GND" label (or document TP3 as shared GND) and widen the gap between the groups | OPEN |
| HW063-08 | NOTE | J2 / J4 modules over refs | R2 (under the J2 module) and F1 refs are partly hidden by the 3D module bodies (the silk itself is on the board) | none | NOTE |
| HW063-09 | NOTE | DRC | 8 excluded `pth_inside_courtyard` (J3 in J2, by design), 6 parity `missing_footprint` for BOM-only parts; isolated_copper / sliver / dangling are warning-level only | none | NOTE |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta review #2 | R02 `3212b58` | ERC 0, netlist nets / pins for I2C, U3, J8, variants, BOM fields | **PASS** |
| PCB review #2 | R02 `3212b58` | DRC with parity (0 errors / 0 unconnected / 1 dangling warning), via-in-pad PASS, per-net widths, B.Cu keep-outs and fill coverage, RF gap 0.205 mm, J6 ring, renders | **PASS** (0 BLOCKER, 0 MAJOR; 6 MINOR, 3 NOTE) |

## HW-062 R02 schematic delta + PCB review #1 (independent, clean context) of commit 3212b58

Reviewer 1, review depth High (VER-13). Scope: (A) schematic delta `d87b7c3..3212b58` (`Hardware/*.kicad_sch`, `.kicad_sym`, U3 / J2 / J8 footprints); (B) full PCB `Hardware/ASELGATE_4021.kicad_pcb` + `.kicad_dru` + `.kicad_pro` at `3212b58` (Hardware/ clean). Design files not modified; exports and scripts in `E:\Tools\work\ASELGATE_4021\rev1\`. Coordinates board-relative (origin = KiCad (100, 100)). HW-063 was appended to this file while this review ran; it was not read before these findings were final.

Checks run: `kicad-cli sch erc --severity-all` = 0. Netlist (kicadxml) diff vs `git archive d87b7c3`: added only C28, C29, J8, M3, M4, R23, R24, W1; changed pins only J2.7 / U3.13 -> I2C_SCL and J2.8 / U3.12 -> I2C_SDA; only value change U3 N4 -> H4X (same footprint). I2C_SDA = J2.8, J8.4, R23.2, U3.12; I2C_SCL = J2.7, J8.3, R24.2, U3.13; J8.1 / R23.1 / R24.1 / C28.1 / C29.1 = +3V3, J8.2 / C28.2 / C29.2 = GND. `kicad-cli sch export bom --variant` for default + 5 variants: OLED block fitted in default / ESP_ASM / GPS_ASM / ALL_ASM, DNP in GPSONLY_*; M3 / W1 fitted only with U6; U3 / U6 / J2 / R20 per README variant table. Espressif ESP32-C3-MINI-1 datasheet v2.2 Table 1-1 read: H4X = Recommended, chip rev. v1.1, 4 MB, -40..105 C, 13.2 x 16.6 x 2.4 mm (same as N4, now NRND). U3 footprint diff: silk top line removed, courtyard 6.85 -> 6.7 / 11.1; antenna keep-out polygon unchanged. Sheet 7 rendered, U3 value readable. No stale N4 / C2838502 in tools, board or BOM drafts. PCB: `kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors` = 0 errors, 0 unconnected, 8 excluded `pth_inside_courtyard` (J3 in J2, HW-010), 6 parity items for BOM-only FC1 / M1-M4 / W1, **1 warning `track_dangling` ESP_TX**. `Hardware/tools/check_via_in_pad.py` (KiCad python) = PASS (only U3.49). Own pcbnew scripts: widths per net / class, B.Cu length per net, via count, free track ends, joint angles, short / off-45 segments, detour ratio (length / Manhattan MST), rule areas, B.Cu GND coverage inside NO_B_SIGNAL_0..3 (0.1 mm grid), RF gap sampling, fill islands with via / pad count, edge distances, silk text list. F.Cu / B.Cu / silk+mask PDFs rasterised, `pcb render` top / bottom.

Verified OK: board 84.75 x 75.50 mm, H1-H4 corners. X-06 widths: GND 0.5 (+2 x 0.3 necks), +3V3 0.6 (+1 x 0.3 U2.16 neck), VIN 0.8 (+0.5 EN neck), VIN_RAW 0.6, RF 1.2, USB 0.3, VBUS_D 0.5, CHASSIS 1.5 / 0.9 / 0.6 / 0.5 necks, CC1 0.15 neck, Default 0.3 - only documented necks. NO_B_SIGNAL_0 (U6 + 0.25), _1 (RF / J7 strip), _2, _3 (U3 top row / centre): no B.Cu signal track, no non-GND via, B.Cu GND coverage 100 / 98.8 / 100 / 100 % (the 1.2 % is the J7 pad region); the U6 area is part of the main B.Cu GND island (3972 mm2, 186 vias). RF line: GNSS_RF_IN 2.18 mm + GNSS_ANT 3.15 mm, F.Cu 1.2 mm, no vias, gap to F.Cu GND 0.205 mm along the line (wider only at the DNP C25 / C26 shunt pads and L2), B.Cu GND 100 % under the line +/-1.5 mm, fence vias both sides. U3 antenna keep-out (57.55..74.75 x -5.0..5.4, both layers) empty; ring / pour gapped. CHASSIS under J6: F.Cu free, B.Cu 0.6 mm neck at x ~83.9 (RING_NECK_J6), ~0.7 mm to the J6 rear shell THT pads; R6 still the only GND-CHASSIS bond (DRC shorting 0). USB pair lengths D+ 17.5 / D- 22.3 mm = README. D8 courtyard 3.0 mm from the edge. OLED J8 standoff keep-outs empty on both layers. Fill islands: F.Cu 23 GND pieces, B.Cu 6, each >= 2 vias (smallest: 4.7 mm2 B.Cu sliver 0.85 x 5.9 mm at (56.1..57.0, 37.4..43.3)). LEDs D5 / D6 / D4 outermost with knockout GPS / RADIO / PWR + DEBUG.

Status of earlier findings: HW058-01 CLOSED (0 mm B.Cu signal under U6 / RF / U3 centre, coverage above); HW058-02 PARTLY (fragments fixed; B.Cu signal now 804 mm, X-02 still "for user acceptance", see HW062-05); HW058-03 CLOSED (0.205 mm); HW058-04 CLOSED (VBUS_D 0.5, VBUS 0.3 documented); HW058-05 CLOSED with doc error HW062-04; HW058-06 CLOSED; HW058-07 CLOSED; HW058-08 CLOSED (C7 / C8 / L1 / H3 / C25 refs at allowed spots, TP labels / SW2 ref outside the OLED outline); HW058-09 CLOSED (H4X, DS v2.2 checked); HW058-10 CLOSED; HW059-01..06 CLOSED (TP11 staggered, BOOT / TP4 separated, README pair table, D8, X-06 file name, F.Cu fragment).

Verdicts: **Schematic PASS** (delta d87b7c3..3212b58). **PCB REWORK** for commit 3212b58 (0 BLOCKER, 0 MAJOR, 4 MINOR, 4 NOTE) - small clean-up items against the user quality rules X-09 / X-11 and REV-22; a delta re-check is enough.

| Finding ID | Severity | Location | Evidence | Fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW062-01 | MINOR | ESP_TX F.Cu, y 7.90, x 31.54..34.50 (near J3.3 / R2) | DRC warning `track_dangling` (uuid 7d8412e7...): the 26.1 mm segment (8.40, 7.90)-(34.50, 7.90) continues 2.96 mm past the T-junction to the via at (31.556, 7.881); open end at (34.50, 7.90). Dead copper / antenna stub (X-09, REV-22) | Trim the segment to the via (31.556, 7.881); re-run DRC to 0 dangling | OPEN |
| HW062-02 | MINOR | TP3 (18.80, 59.00) GND, power / UART0 TP row (X-11, X-07) | Row labels VIN / 3V3 / (none) / TX0 / RX0 / PPS: no label under TP3 (render + silk export). An orphan `GND` gr_text sits at (18.80, 49.25), 9.75 mm above TP3, inside the F1 fuse-holder outline (hidden under the holder body when assembled); already present in d86ad67 | Move that `GND` text under TP3 (about (18.80, 60.9)) and fix the pcb_build.py offset | OPEN |
| HW062-03 | MINOR | Freerouting / board-edit artefacts (REV-22) | (a) duplicate F.Cu + B.Cu segments between a moved via and the former via-in-pad point: +3V3 (60.26, 30.155)-(60.84, 30.00) at R21.1, ESP_BOOT (69.917, 15.031)-(70.15, 15.90) at U3.23, ESP_EN (72.531, 40.001)-(72.35, 39.325) at SW1.1 -> B.Cu stubs ending under SMD pads; (b) ESP_TX2 B.Cu 45 deg acute hook (67.75, 15.00)-(67.75, 15.90)-(67.651, 15.801) at U3.20; (c) overshoot stubs of the J6 fan-out: CC2 (75.55..75.72, 16.95), CC1 0.15 neck (75.55..75.82, 19.95 / 20.00, overlapping segments), USB_D- (75.57..75.70, 18.45), VBUS J6 A4 / B4 stubs; (d) detours: Net-(J6-CC2) 24.1 mm vs 10.5 mm Manhattan (B.Cu loop under J6 to x 79.4 and back), GPS_RX 127 vs 72 mm, U3-RXD0 12 vias in 106 mm, ESP_BOOT 9 vias. Electrically harmless (DC / UART) | Delete the duplicate layer segments (keep pad -> via on F.Cu), straighten the ESP_TX2 hook, trim the fan-out overshoots, shorten CC2 if a F.Cu path exists, reduce via hops on RXD0 / ESP_BOOT where possible | OPEN |
| HW062-04 | MINOR | README DIF-11 pair table, PCB notes U3 | README: D+ / D- "2 vias" each; board: 4 vias per line (USB_D+ (78.2, 19.0), (74.3, 21.9) + USB_ESD_D+ (74.5, 14.1), (74.5, 15.8); USB_D- (75.8, 18.8), (72.1, 19.8) + USB_ESD_D- (75.4, 14.4), (70.4, 16.9)) - still equal count. README "U3 courtyard = module + 0.25": footprint now +0.1 (6.7 / 11.1) | Correct the pair table to 4 / 4 vias; update the courtyard note (or restore +0.25) | OPEN |
| HW062-05 | NOTE | X-02 / LAY-16 | B.Cu signal copper 804 mm (GPS_TX 115.7, TXD0 99.0, +3V3 89.4, ESP_RX 75.5, ESP_BOOT 67.5, GPS_RX 57.3, RXD0 46.9, 1PPS 41.5 ...) matches README but is recorded "for user acceptance" only | Manager records the user decision before G1 (closes HW058-02) | OPEN |
| HW062-06 | NOTE | U3 H4X chip rev. v1.1 | DS v2.2 Table 1-1 confirms H4X Recommended / v1.1 / same 13.2 x 16.6 x 2.4 outline and pinout; v1.1 needs an ESP-IDF / Arduino-ESP32 release that supports C3 v1.1 (Espressif compatibility advisory) | Firmware note at bring-up | NOTE |
| HW062-07 | NOTE | R20 value "0R DNP" | Value text says DNP while R20 is fitted in GPSONLY_MOD / GPSONLY_ASM (variant BOM shows "0R DNP" as a fitted part); pre-existing | Value "0R", DNP handled by the variants only | NOTE |
| HW062-08 | NOTE | USB B.Cu hops under J6 / U4 | USB_D+ 4.1 mm, USB_D- 2.8 mm, USB_ESD_D- 5.1 mm on B.Cu reference F.Cu GND pieces of 5.2 / 6.3 mm2 (2 vias each); fine for 12 Mbit/s FS (DIF-08) | none | NOTE |

### Review results

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta review #1 | R02 `3212b58` vs `d87b7c3` | ERC 0, netlist diff, variant BOMs (6), Espressif DS v2.2 Table 1-1, sheet 7 render | **PASS** |
| PCB review #1 | R02 `3212b58` | DRC with parity 0 / 0 (1 dangling warning), via-in-pad PASS, widths / B.Cu / keep-out coverage / RF gap / islands / angles / detour / silk scripts, layer images + 3D render | **REWORK** (0 BLOCKER, 0 MAJOR; 4 MINOR, 4 NOTE) |

## HW-066 R02 delta re-check #2 (Reviewer 2) of commit 0ab8743 (HW-064 fixes)

Scope: `git diff 3212b58 0ab8743` (board, interface.kicad_sch, README, generator scripts). Design files not modified; exports in `E:\Tools\work\ASELGATE_4021\rev2\`.

Checks run: `kicad-cli sch erc --severity-all` = 0; `kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors` = 0 errors outside the 8 excluded J3-in-J2 `pth_inside_courtyard`, 0 unconnected, 0 `track_dangling`, 6 BOM-only `missing_footprint` parity warnings; `check_via_in_pad.py` PASS; pcbnew re-measurement and top render crops.

Schematic: the only change is the R20 value text "0R DNP" -> "0R" (DNP stays in the variant flags); ERC 0. PASS.

Unchanged and re-measured: NO_B_SIGNAL_0..3 rule areas intact, B.Cu signal copper in U6 outline 0 mm, B.Cu GND coverage under U6 / RF strip 100 %, U3 centre 100 %; B.Cu signal 802.4 mm (was 804); widths per class constant, only the documented necks (CC1 0.15, VIN 0.5, GND / +3V3 0.3, ring 0.5 / 0.6 / 0.9); RF gap 0.205 mm; via sizes unchanged.

| Finding | Result |
| :--- | :--- |
| HW063-01 dangling ESP_TX stub | CLOSED (DRC 0 dangling) |
| HW063-02 micro segments | CLOSED as NOTE: 112 -> 74 segments < 0.2 mm (GND 55, +3V3 5, ESP_EN 3, ...), 0 zero-length; README records the rest as pad-entry pieces / clearance-limited |
| HW063-03 silk refs D8/J6, U5/C21, C23/R17 | CLOSED (visible gaps in the render) |
| HW063-04 X-02 user acceptance | CLOSED (README records the user "Kabul" 2026-12-02 with the condition: B.Cu under U6, RF line / J7 strip and U3 antenna side / centre stays signal-free, which measures 0 mm) |
| HW063-05 / 08 / 09 notes | unchanged NOTE |
| HW063-06 USB via count | CLOSED (README: 4 vias per line (2 + 2), D+ 17.5 / D- 22.1 mm) |
| HW063-07 TP3 label | CLOSED (GND label present under TP3) |

No new findings. Verdict for commit 0ab8743: schematic **PASS**; PCB **PASS** (0 BLOCKER, 0 MAJOR, 0 MINOR open; notes only).

## HW-065 R02 delta re-check #1 (Reviewer 1) of commit 0ab8743 (HW-064 fixes)

Scope: `git diff 3212b58 0ab8743` (board, `interface.kicad_sch` R20 value, `build.py` / `pcb_build.py`, README). Design files not modified; exports in `E:\Tools\work\ASELGATE_4021\rev1\`.

Checks run: ERC 0. Netlist diff 3212b58 -> 0ab8743: only R20 value "0R DNP" -> "0R" (no pin, footprint or component change). DRC (kicad-cli, schematic parity, all severities, all track errors): 0 errors, 0 unconnected, **0 warnings (track_dangling gone)**, only the 8 excluded J3-in-J2 courtyard items and 6 parity items for BOM-only FC1 / M1-M4 / W1. Via-in-pad check PASS (only U3.49). HW-062 scripts re-run: widths per net / class identical (only documented necks), B.Cu signal 802.4 mm, via count unchanged (353), NO_B_SIGNAL_0..3 no B.Cu signal tracks / no signal vias, B.Cu GND coverage 100 / 98.8 / 100 / 100 %, RF gap 0.205 mm and 100 % B.Cu GND under the line (unchanged), footprint positions / rotations / DNP and all zone / rule-area outlines identical to 3212b58. Silk + mask export of the changed area and the TP rows viewed.

| HW-062 item | Result |
| :--- | :--- |
| HW062-01 ESP_TX dead stub | CLOSED (stub removed, 0 track_dangling) |
| HW062-02 TP3 label | CLOSED (`GND` at (18.80, 60.9) under TP3; orphan text in the F1 outline gone; pcb_build.py fixed) |
| HW062-03 REV-22 artefacts | CLOSED: duplicate F/B segments at R21.1 / U3.23 / SW1.1 replaced by single B.Cu exits from the via; ESP_TX2 hook replaced by a 45 deg exit; CC1 is one 0.15 mm neck run pad -> via; tracks 979 -> 943. Remaining micro segments are pad-entry pieces; detours (CC2 25.4 mm, GPS_RX, RXD0 12 vias, ESP_BOOT 9 vias) kept with the recorded rationale (Freerouting re-run worse) and the X-02 user acceptance - accepted. Residual NOTE: CC2 still has a 0.17 mm overshoot past the junction at (75.724, 16.95) to (75.55, 16.95), plus an overlapping duplicate segment (77.06, 16.95)-(75.72, 16.95) under the first one; harmless, but the README says it was trimmed - clean it at the next board touch |
| HW062-04 README | CLOSED (pair table 4 / 4 vias, 17.5 / 22.1 mm; U3 courtyard note +0.1) |
| HW062-05 X-02 | CLOSED (user acceptance 2026-12-02 recorded in README X-02 with the keep-out condition, 802 mm) |
| HW062-07 R20 value | CLOSED ("0R") |

Verdict for commit 0ab8743: schematic **PASS**; PCB **PASS** (0 BLOCKER, 0 MAJOR, 0 MINOR open; 1 NOTE: CC2 0.17 mm overshoot / duplicate segment).

## HW-067 R02 manufacturing-output review (independent) of `Manufacturing/R02/`, variant Full-module, design commit 76585f7

Scope: the 16 files + `MANIFEST.sha256` in `Manufacturing/R02/` (untracked) against `Hardware/ASELGATE_4021.kicad_pcb` / `*.kicad_sch` at 76585f7 (`git diff 0ab8743 76585f7 -- Hardware` empty, `Hardware/` clean). Rules: REL-03..05, DFM-14/16/17. Output files not modified; scratch in `E:\Tools\work\ASELGATE_4021\mfgrev\`.

Checks run:
- **Manifest:** SHA-256 of all 16 files recomputed = 16 / 16 match, no extra or missing file. `projectctl.py check-bom` = "BOM OK"; `check-export` = "EXPORT READY".
- **Independent re-export:** `kicad-cli sch export bom --variant Full-module` and `kicad-cli pcb export pos --variant Full-module --exclude-dnp`: fitted set = 44 refs, identical to `_PnP.csv` (X, Y, rotation -90 = 270, all Top); pcbnew script: 0 position / rotation / side mismatches. `_BOM_JLC.csv` 22 lines / 44 parts, designators, values and LCSC numbers equal to the schematic fields; `_BOM_Supplier.csv` same 22 lines with MPN / alternate; `_BOM.csv` 22 fitted + 26 DNP lines (U3-U6 blocks, R20, R21, C25/C26, FC1, M1-M4, W1 all DNP). No DNP or user-supplied part in BOM_JLC / PnP. PnP `.txt` / `.xlsx` same 44 rows; XLSX headers carry project, code, R02, variant, date, designer / checker (REL-05).
- **Gerber zip (KiCad 10.0.8, X2 ProjectId R02):** F/B Cu, F/B Mask, F/B Silk, F.Paste, Edge.Cuts, PTH + NPTH drill. Edge.Cuts 100.00..184.75 x 100.00..175.50 = **84.75 x 75.50 mm**, 4 x R2 arcs. Drill hits per tool equal to the board: PTH 0.30 x 283, 0.40 x 9, 0.50 x 32, 0.60 x 4 (J6 slots), 0.80 x 61, 1.00 x 27, 1.10 x 15, 1.50 x 2, 3.20 x 6; NPTH 0.65 x 2, 2.20 x 4 = FAB drill table.
- **F.Paste:** 92 flashes, 0 regions. Design has 263 pads on F.Paste; the 92 pads of the 44 fitted parts each have an opening at their centre (0 missing), 0 of the 171 DNP pads (U3, U4, U5, U6, J6, J7, SW1/SW2, C18-C27, R9-R22, D7, D8, L2) has an opening, 0 orphan openings.
- **FAB.md / FAB.pdf:** 2 layers, 1.6 mm (board setting 1.6), 1 oz, HASL LF, green / white, Class 2, tented vias except the 61 open ring vias, ring 1.50 mm, outline and hole-to-edge 4.00 mm / 76.75 mm pitch = board; matches G0.5 (README "Approved PCB inputs"). Silk code on board `ASELGATE-4021-R02`.
- **ASSY.pdf:** rendered; pin 1 / polarity dots for C1, D1, D2, D4-D6, U1, U2, J1-J5, J8 compared with pcbnew pad-1 positions (D1 / D2 / C1 / D4-D6 pad 1 up, U1 pad 1 lower left, U2 pad 1 lower right, connectors at the origin pin): all consistent. DNP / user-supplied areas marked, title block R02 / Full-module.
- **SCH.pdf:** 9 pages, every title block R02 / Full-module. **STEP:** 3 MB, contains the 44 fitted parts + M1 / M2 / M4 module models + PCB; no DNP part (U3, U6, J6, J7 ...) in the assembly.

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW067-01 | MINOR | MFG R02 / `_PnP.*` THT parts | PnP Mid X/Y = KiCad footprint origin. For the THT parts the origin is pin 1, not the body centre: pad-centroid offset F1 11.15 mm, J1 (-1.42, -9.70), J2 / J3 8.89 mm, J4 3.81 mm, J5 2.54 mm, J8 3.81 mm (+ standoff holes). JLC treats Mid X/Y as part centre, so the preview will show these parts shifted; the FAB note only asks to check rotation. SMD parts are centred (offset < 0.05 mm). | Either export centroid coordinates for the THT parts or add "THT origin = pin 1; correct position on the JLC preview" to FAB.md / PnP note. Not a fabrication blocker. | OPEN |
| HW067-02 | MINOR | MFG R02 / `_SCH.pdf` p.1 cover | Confirmed: cover shows the R01 3D render with caption "R01 layout ... source Review/R01/ASELGATE_4021-R01_PCB-3D-cover.png ... update on every revision (SCH-15)". | Replace with the R02 render at the next schematic touch (SCH-15). Documentation only. | OPEN |
| HW067-03 | INFO | MFG R02 / `_SCH.pdf` p.8 R21 | Confirmed: R21 value text "0R DNP" (R20 was cleaned in HW-064). R21 is DNP in every variant and in the BOM; no output impact. | Value "0R" at next schematic touch. | OPEN |
| HW067-04 | INFO | MFG R02 / `_BOM.xlsx` | Confirmed: Unit price / Line total empty; the BOM note states "Prices not fetched for R02: see JLC order quote" (REL-03 allows empty + stated). | None / user decision. | ACCEPTED-candidate |
| HW067-05 | INFO | SCH variant flags M4 | `kicad-cli ... --variant Full-module` lists M4 (OLED, user-supplied) without DNP, while M1 / M2 / M3 / W1 / FC1 are DNP. Output `_BOM.csv` marks M4 DNP / USER-SUPPLIED correctly; M4 has no footprint, so no PnP / Gerber impact. | Set M4 DNP in the schematic at next touch (DFM-16 consistency). | OPEN |
| HW067-06 | INFO | `_BOM*.csv` J5, U1 | J5 MPN "2.54-1*3PPin" in BOM / BOM_JLC / Supplier vs schematic MPN field "2.54-1*3P" (same LCSC C49257). BOM_JLC footprint text U1 "SOT-23-6" vs KiCad TSOT-23-6 (TI DDC). LCSC number governs; cosmetic. | Align text at next export. | OPEN |
| HW067-07 | INFO | Gerber `-B_Silkscreen.gbo` | File has only clear-polarity (LPC) mask-clip regions, no dark content = empty bottom legend as FAB states. JLC accepts. | None. | INFO |
| HW067-08 | INFO | `Project-README.md` G0.5 row PCB-18 | Record still says silk `ASELGATE-4021-R01`; board and FAB say R02 (correct). | Manager: update README row. | OPEN |
| HW067-09 | INFO | PnP rotations vs JLC library | KiCad rotations (CCW, top) not verifiable against JLC part zero offline (C1 CP_Elec, D1 / D2 SMA, D4-D6 LED, U1, U2, THT). FAB note asks for the JLC preview check. | User checks the JLC placement preview before confirming (pin 1 / polarity per `_ASSY.pdf`). | INFO |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Manufacturing review | R02 76585f7, variant Full-module, manifest 16 / 16 | Hashes, kicad-cli variant BOM / pos re-export, pcbnew paste / drill / PnP scripts, Gerber / drill parse, PDF render + text, STEP product list, check-bom, check-export | **PASS** (0 CRITICAL, 0 MAJOR; 2 MINOR, 7 INFO open, none blocking fabrication) |

## HW-068 Designer: R02 documentation fixes (cover table, cover 3D render, R21 value) on top of a5cfd1b

Scope (user request, documentation only): HW067-02 / HW067-03 and the cover revision table running into the title block. Changed: `Hardware/tools/docsheets.py` (`cover()`: table columns x 15 / 23 / 40 / 53 / 174 mm, 3D box y 85..145, render path + caption R02, REV_HISTORY row HW-068), `Hardware/cover.kicad_sch` (regenerated cover spliced in; unchanged items keep their UUIDs, sheet UUID kept), `Hardware/gnss.kicad_sch` + `Hardware/tools/build.py` + `Hardware/ASELGATE_4021.kicad_pcb` (R21 Value `0R DNP` -> `0R`, F.Fab text only; no copper / placement change), new `Review/R02/ASELGATE_4021-R02_PCB-3D-cover.png` (`kicad-cli pcb render --side top --rotate "-35,0,25" --perspective --quality high --background opaque --zoom 0.72`, default variant Full-module, cropped). Full `build.py` regeneration was not used: it creates new random UUIDs for every sheet / symbol (schematic-board link would change).

Title block geometry: `hfa-title-block.kicad_wks` = 100 x 25 mm at the bottom-right margin (x 187..287, y 175..200). Found: `Hardware/ASELGATE_4021.kicad_pro` has `schematic.page_layout_descr_file` missing (pcb_build.py rewrites the .kicad_pro after build.py), so KiCad GUI and `kicad-cli` (also the released `Manufacturing/R02/ASELGATE_4021-R02_SCH.pdf`) use the KiCad default drawing sheet, title block 110 x 34 mm (x 177..285, y 166..198); this is why the table ran into the title block in the user view. The table now ends at x 174 (3 mm left of the default block, 13 mm left of the hfa block), last text x 152.5 mm; table top y 148 = 3 mm below the 3D box. Manager decision (HW-068 scope extended): `.kicad_pro` schematic section restored (`page_layout_descr_file` = `hfa-title-block.kicad_wks`, `drawing`, `top_level_sheets` root 9c8356e5, `sheets` list of the 9 sheets = d86ad67 content; all 8 sub-sheet UUIDs checked against the root schematic). `pcb_build.py` `fix_project()` now calls `keep_sch_setup()`: sets the drawing sheet if missing and rebuilds `top_level_sheets` / `sheets` from the root schematic if empty (tested: HEAD .kicad_pro -> identical schematic section, 9 sheets; no-op on the fixed file); `build.py` already writes the wks. PCB side checked: `pcbnew.page_layout_descr_file` has been `""` (KiCad default) in every commit since d87b7c3 and the board title block has only title / date / rev / company; switching the board to the hfa sheet needs comment 1-4 (code, variant, designer, checked) in the `.kicad_pcb` title block too, so it is left unchanged (follow-up for REL-05 if wanted). Re-check with project defaults: every SCH page prints the hfa block (`Sheet: n/9`, sheet name, code, variant, designer, checked; no `KiCad E.D.A.` default block); pages ordered Cover 1/9 ... Display 9/9; Power 4/9 and GNSS 8/9 title blocks spot-checked.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R02 working tree on a5cfd1b | `kicad-cli sch erc --severity-all` = 0 errors, 0 warnings; `kicad-cli pcb drc --severity-all --schematic-parity --all-track-errors` = 0 unconnected, 8 excluded `pth_inside_courtyard` (J3 in J2), 6 `missing_footprint` BOM-only FC1, M1-M4, W1; `sch export bom` default + 5 variants: R21 value 0R, DNP in all 6; cover rendered with the KiCad default sheet (before the .kicad_pro fix) and with the restored hfa sheet (project default) - table x 15..174, text to x 152.5, 13 mm left of the 100 x 25 title block (x 187), 3 mm below the 3D box; ERC / DRC re-run after the .kicad_pro fix: same result | PASS (Designer self-check, not a review) |

## HW-070 R02 delta review #2 (Reviewer 2, independent) of commit 605ffcd (HW-068 documentation fixes), base a5cfd1b

Verdict: **schematic PASS, PCB PASS** (commit 605ffcd; no electrical or physical change). Scratch: `E:\Tools\work\ASELGATE_4021\hw068rev2\`.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic | 605ffcd vs a5cfd1b | `git diff` read in full for gnss.kicad_sch (1 line: R21 value "0R DNP" -> "0R"), ASELGATE_4021.kicad_pcb (1 line: R21 Value text), .kicad_pro, cover.kicad_sch, tools. Netlists of both commits exported (`kicad-cli sch export netlist`, kicadsexpr and kicadxml) from `git archive` copies: diff = only source path / date and R21 `(value "0R DNP")` -> `"0R"`; all refs, nets, pins, UUIDs identical. gnss R21 `(dnp yes)` unchanged on both lines (symbol and instance), no variant line touched. cover.kicad_sch has 0 symbols; only graphic items regenerated (new UUIDs on lines / text / image, expected from the generator). | PASS |
| ERC | 605ffcd | `kicad-cli sch erc --severity-all` = 0 violations | PASS |
| PCB | 605ffcd vs a5cfd1b | PCB diff = 1 line (R21 Value text on F.Fab); no copper, pad, zone, placement change. DRC `--severity-all --schematic-parity --all-track-errors`: 0 unconnected pads; 8 `pth_inside_courtyard` (known, excluded) + 6 `missing_footprint` (FC1, M1-M4, W1, BOM-only). Nothing else. | PASS |
| Cover / title blocks (SCH-15) | 605ffcd `kicad-cli sch export pdf` | 9 pages; text extraction gives Sheet 1/9..9/9 once each, all R02, all with the hfa-title-block (100 x 25 mm bottom right, DOU logo; the base commit PDF had the KiCad default block, confirmed). Cover page rendered at 130 dpi: revision table (13 rows + header) ends left of the title block and above its top with clear gap, no overlap with the render box (box ends well above the table) or the title block; render is the R02 angled Full-module view (OLED, ESP32 module, GPS module visible), caption says R02. | PASS |
| Tools | pcb_build.py `keep_sch_setup` | Read: only edits the in-memory `.kicad_pro` dict inside `fix_project` (schematic section: drawing sheet, default text size, sheet list rebuilt from the root .kicad_sch only if missing). Does not touch .kicad_pcb / .kicad_sch. HW / PRJ globals exist; `py_compile` OK for pcb_build.py, docsheets.py, build.py. Regex rebuild reproduces the same 8 sheet UUID/name pairs as the committed .kicad_pro (order differs, cosmetic fallback only). Root UUID 9c8356e5... matches the root .kicad_sch. | PASS |

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW070-01 | INFO | SCH.pdf page order | KiCad exports the root (TOP LEVEL, Sheet 3/9) as PDF page 1, then Cover (Sheet 1/9) as page 2, Contents (2/9) page 3. Sheet n/9 values are correct and match the design (cover = 1, contents = 2); only the file order differs. | None; at release the SCH.pdf may be re-ordered (Designer's choice). | INFO |
| HW070-02 | INFO | Title block date | Cover and all title blocks show date 2026-12-01 although HW-068 is dated 2026-12-09 (revision table has the 12-09 row). | Optional: update title block date at the re-release. | INFO |
| HW070-03 | INFO | Release state | `Manufacturing/R02` was generated from 76585f7 and not regenerated; SCH.pdf there still has the default title block and R01 render (HW067-02), BOM value text for R21 possibly "0R DNP"/"0R" differs. Manifest / PASS record will need refresh before a re-release (REL-04). | Re-generate SCH.pdf + manifest and run check-release when the Manager re-releases. | OPEN (Manager) |

## HW-069 R02 delta review #1 (Reviewer 1, independent) of commit 605ffcd (HW-068 documentation fixes), base a5cfd1b

Scope: `git diff a5cfd1b 605ffcd` reviewed directly (9 files: `.kicad_pcb` 1 line, `.kicad_pro` schematic section + sheet list, `cover.kicad_sch`, `gnss.kicad_sch` 1 line, `tools/build.py`, `tools/docsheets.py`, `tools/pcb_build.py`, Project-README, REVIEW_LOG). Both commits extracted with `git archive` to `E:\Tools\work\ASELGATE_4021\hw068rev1\{a5cfd1b,605ffcd}`; KiCad 10.0.8 `kicad-cli`. Rules: SCH-14/SCH-15, REV-18, VER-13.

Checks and evidence:
- **Netlist:** `sch export netlist` (kicadsexpr) of both commits: only difference besides source path / date is `R21 (value "0R DNP")` -> `(value "0R")`. Same components, same nets, same pins.
- **Schematic files:** root, connector, contents, esp32, interface, oled, power `.kicad_sch` and `hfa-title-block.kicad_wks` byte-identical; `gnss.kicad_sch` identical after substituting the R21 value (`cmp`), so symbol UUIDs, instance paths, references, `(dnp yes)` and variant blocks unchanged; `cover.kicad_sch` sheet UUID `6ca7ecfe...` and title block unchanged, 0 symbols / wires / labels in both versions (text, polyline, image only).
- **Variants / DNP:** `sch export bom` default + ALL_ASM, ESP_ASM, GPSONLY_ASM, GPSONLY_MOD, GPS_ASM for both commits: the only diff in every file is the R21 value; R21 DNP in all 6; R20 unchanged (fitted only in GPSONLY_*).
- **PCB:** `.kicad_pcb` of 605ffcd is byte-identical to a5cfd1b after substituting `"0R DNP"` -> `"0R"` (single occurrence, R21 F.Fab Value text); copper, placement, pads, zones, title block unchanged. R21 footprint `(attr smd dnp)`.
- **ERC** (`--severity-all`): 0 violations. **DRC** (`--severity-all --schematic-parity --all-track-errors`) 605ffcd: 8 excluded `pth_inside_courtyard` (J3 in J2), 0 unconnected, parity only 6 `missing_footprint` (FC1, M1, M2, M3, M4, W1); identical to a5cfd1b; no value-mismatch parity item for R21.
- **Cover / title blocks:** `sch export pdf` of 605ffcd, 9 pages, page geometry measured with PyMuPDF: every page carries the hfa block (100 x 25 mm at x 187..287, y 175..200; title, sheet name, code, variant, revision R02, Sheet n/9, designer, checked, date; no `KiCad E.D.A.` default block); Sheet labels Cover 1/9, Contents 2/9, TOP LEVEL 3/9, Power 4/9, RS232 & Modules 5/9, Connector & Test 6/9, ESP32 7/9, GNSS 8/9, Display 9/9; no foreign text inside the title block area on any page. Cover: revision table x 15..174, y 148..197 (13 rows + header, last text x 152.5) = 13 mm left of the title block; 3D box x 68.5..228.5, y 85..145 = 3 mm above the table; render image x 111.8..185.2, y 87..143 inside the box; caption says R02 layout, Full-module, source `Review/R02/ASELGATE_4021-R02_PCB-3D-cover.png`; the embedded PNG is bit-identical (sha256 9f8327198528c1a4...) to that file re-encoded with `schgen.mimage` (1200 px, 300 PPI). Visual check of the cover render: R02 board with OLED, SuperMini and GPS module (Full-module). HW-068 row present in the revision table.
- **Generator `keep_sch_setup()`:** only writes `schematic.page_layout_descr_file` (if empty), `schematic.drawing` (setdefault), and `top_level_sheets` / `sheets` (only if empty); it reads the root schematic, never writes `.kicad_sch` / `.kicad_pcb`, so it cannot change design data. Run (function extracted with `ast`) on the a5cfd1b `.kicad_pro`: schematic section == committed 605ffcd, idempotent on 605ffcd; all other `.kicad_pro` keys unchanged vs a5cfd1b (also in the committed file). A missing regex match raises (loud failure, not silent).

Findings (no BLOCKER / MAJOR / MINOR):

| ID | Severity | Location | Finding / evidence | Expected action |
| :--- | :--- | :--- | :--- | :--- |
| HW069-01 | INFO | `pcb_build.py keep_sch_setup()` | Rebuilt `sheets` list is in root-file order (Root, Cover, Contents, Connector & Test, Power, RS232 & Modules, ...) while the committed list is in page order (Power, RS232, Connector). Same 9 UUID/name pairs. Tested in scratch: reordering / emptying `sheets` does not change PDF page order or Sheet n/9. The HW-068 "identical" claim holds for the schematic section, not for the `sheets` order. | Optional: sort by page number, or accept. |
| HW069-02 | INFO | SCH PDF export | Raw `kicad-cli sch export pdf` puts TOP LEVEL (Sheet 3/9) physically first, then Cover 1/9, Contents 2/9 ...; the same at a5cfd1b (not a regression). The released `ASELGATE_4021-R02_SCH.pdf` is in Cover / Contents / TOP LEVEL order (re-ordered by the release pipeline). | Any re-release must use the same page re-order step (`tools/pdf_pages.py`). |
| HW069-03 | INFO | `Review/` | `Review/` is git-ignored, so the cover render source PNG is not in the commit; the embedded copy in `cover.kicad_sch` is the record (verified identical after re-encode). | None / note. |
| HW069-04 | INFO | `Manufacturing/R02` | Released SCH.pdf still shows the KiCad default title block and the R01 render; BOM still shows R21 `0R DNP` (value only, DNP correct). Design files changed after the HW-067 manufacturing PASS, so `check-export` / `check-release` will ask for new records. | Manager: decide on R02 re-release (REL-04) or leave the release as is. |
| HW069-05 | INFO | cover / title block date | Title block date stays 2026-12-01; the HW-068 revision row is dated 2026-12-09. | Optional, no action needed for a documentation fix. |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic delta review #1 | R02 605ffcd (base a5cfd1b) | netlist diff, file cmp, 6-variant BOM diff, ERC, PDF title block / cover geometry, generator test | **PASS** (0 BLOCKER, 0 MAJOR, 0 MINOR; 5 INFO) |
| PCB delta review #1 | R02 605ffcd (base a5cfd1b) | board cmp (only R21 Value text), DRC with schematic parity same as base | **PASS** (0 open) |

## HW-072 R02 manufacturing-output delta review (independent) of `Manufacturing/R02/` for design commit 605ffcd, variant Full-module

Scope: re-release after HW-068 (Designer HW-071: only `_SCH.pdf` and `MANIFEST.sha256` regenerated). Base = HW-067 review of the same folder for 76585f7. Output / design files not modified; no projectctl review / approve; scratch `E:\Tools\work\ASELGATE_4021\mfgrev2\`.

Checks run:
- **Changed files:** `git diff -- Manufacturing/R02` (working tree vs f2ccf87) = only `ASELGATE_4021-R02_SCH.pdf` (643571 -> 769455 B) and `MANIFEST.sha256` (1 line, SCH.pdf hash 42a6f8a3... -> eb235d6d...). The other 15 files are byte-identical to the HW-067-reviewed versions (no git diff; hashes equal to the HW-067 values). All 16 hashes recomputed = 16 / 16 match the new manifest, no extra / missing file.
- **SCH.pdf vs 605ffcd:** own `kicad-cli sch export pdf` of 605ffcd. Word-for-word text equal page by page after mapping: released p1 = Cover (1/9), p2 = Contents (2/9), p3 = TOP LEVEL (3/9), p4..p9 = Power, RS232 & Modules, Connector & Test, ESP32, GNSS, Display (4/9..9/9); the raw export has TOP LEVEL first (known KiCad order, HW069-02 / HW070-01), the release is correctly in sheet-number order. hfa title block (GPS Modul - AselGate APRS iGate, DOU logo, R02, Full-module, Designed / Checked TA2DOU - Dogu) on all 9 pages. Cover rendered: R02 Full-module 3D render (OLED, SuperMini, GY-NEO6MV2, DB15), caption "R02 layout ... Review/R02/ASELGATE_4021-R02_PCB-3D-cover.png"; "R01" now appears only in the revision-history rows. "0R DNP" occurs on no page (p8 R21 = "0R", DNP cross).
- **Unchanged outputs still valid:** `git diff 76585f7 605ffcd -- Hardware/ASELGATE_4021.kicad_pcb` = 1 line, R21 `Value` "0R DNP" -> "0R" on **F.Fab** only; `.kicad_pro` change is the schematic section only (drawing sheet, sheet list). F.Fab is not in the Gerber set; R21 is DNP (no paste, not in BOM_JLC / PnP / STEP); ASSY / FAB / BOM / PnP PDFs contain no "0R DNP" (BOM.csv already had R21 = 0R). Re-run at 605ffcd: `kicad-cli pcb export pos --variant Full-module --exclude-dnp` = identical 44 rows to `_PnP.csv` (0 differences); pcbnew paste script: 0 fitted pad missing paste, 0 DNP pad with paste, 0 orphan openings; outline 84.75 x 75.50 unchanged; `sch export bom --variant Full-module`: R21 "0R" DNP, R20 "0R" DNP. (`projectctl check-bom` read-only run: BOM OK.)

HW-067 finding status:

| Finding | Status at 605ffcd |
| :--- | :--- |
| HW067-01 MINOR PnP THT origin = pin 1 (F1, J1-J5, J8) | OPEN (PnP unchanged) - not blocking; user corrects THT positions on the JLC preview |
| HW067-02 MINOR cover R01 render | **CLOSED** (R02 render + caption, verified in the released PDF) |
| HW067-03 INFO R21 "0R DNP" | **CLOSED** (schematic, PCB F.Fab and SCH.pdf show "0R"; DNP flag kept) |
| HW067-04 INFO BOM no prices | unchanged, ACCEPTED-candidate (stated in the BOM note) |
| HW067-05 INFO M4 not DNP in the Full-module variant flags | OPEN (Full-module BOM export still lists M4 without DNP; `_BOM.csv` correct) |
| HW067-06 INFO J5 MPN / U1 footprint text | OPEN (unchanged) |
| HW067-07 INFO empty B silk | INFO |
| HW067-08 INFO README PCB-18 silk code R01 | **CLOSED** (README now records `ASELGATE-4021-R02` for the R02 board) |
| HW067-09 INFO JLC rotation offsets | INFO (user preview check) |

| Finding ID | Severity | Stage / revision / location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW072-01 | INFO | `_SCH.pdf` title blocks | Title block date 2026-12-01 on all pages while the HW-068 row and the PDF are 2026-12-09 (same as HW069-05 / HW070-02). | Optional at the next touch. | INFO |
| HW072-02 | INFO | REVIEW_LOG HW069-04 | HW069-04 says the BOM still shows R21 "0R DNP"; the released `_BOM.csv` / `.pdf` already had R21 = "0R" (DNP Yes). No action. | None. | INFO |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Manufacturing delta review | R02 605ffcd, variant Full-module, manifest 16 / 16 (SCH.pdf eb235d6d...) | git diff, hash recompute, own SCH PDF export + per-page text compare + cover render, board diff (F.Fab only), PnP / paste / BOM re-export at 605ffcd | **PASS** (0 CRITICAL, 0 MAJOR; 1 MINOR (HW067-01) + INFO open, none blocking) |

## HW-073 Designer: R03 schematic (REQ-18 OLED removed, REQ-19 default Full-assembled, REQ-20 module footprints kept, REQ-21 removable isolation) on top of b84eaca

Scope: schematic stage only (G0 REQ-7). Changed: `Hardware/tools/build.py`, `docsheets.py`, `projlib.py`, `schgen.py`, `export.sh`, new `keepuuid.py`; regenerated `Hardware/*.kicad_sch`, `ASELGATE_4021.kicad_sym`, `.kicad_pro` (sheet list only); `Hardware/oled.kicad_sch` deleted. `ASELGATE_4021.kicad_pcb` and `Manufacturing/` not touched (the board still holds the R02 layout incl. J8 / R23 / R24 / C28 / C29; update from the schematic in the R03 layout stage).

Changes: OLED sheet / J8 / M4 / R23 / R24 / C28 / C29 / I2C nets removed, U3 GPIO0/1 and J2.7/J2.8 no-connect; default variant = Full-assembled (U3 + U6 blocks fitted, J2/J3/J4 DNP), variants FULL_MOD / ESP_ASM / GPS_ASM / GPSONLY_MOD / GPSONLY_ASM (ALL_ASM dropped = default); isolation R25 (+3V3 -> +3V3_ESP), R26-R31 (GPIO3/4/5/6/7/10 series), FB1 GZ1608D601TF C1002 (+3V3 -> +3V3_GNSS), R32 / R33 (U6 TXD / RXD series); U3 straps / EN pull-ups and U6 R17 / R22 / R21 moved to the local rails; "REMOVE FOR MODULE" notes on sheets 7 / 8; title block R03, cover row HW-073, Contents 8 sheets. Generator keeps schematic UUIDs (keepuuid.py) and merges the .kicad_pro.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree on b84eaca | `kicad-cli sch erc --severity-all` = 0 errors, 0 warnings; UUID / field compare old vs new: 95 unchanged symbols keep UUID, sheet path, position and all fields, removed C28 C29 J8 M4 R23 R24, added FB1 R25-R33 (sheet UUIDs kept); REQ-21 netlist script (`E:\Tools\work\ASELGATE_4021\hw073\check\iso_check.py`, default-variant netlist): delete R25-R31 -> U3 nets reach no +3V3 / shared net; delete FB1 R32 R33 -> U6 likewise (control with parts fitted reaches them) = PASS; BOM default + 5 variants exported (default: U3 / U6 blocks incl. isolation fitted, J2/J3/J4 / R20 / R21 / C25 / C26 DNP) | Designer check PASS; independent schematic review needed (High: 2 reviewers) |

Open for the user / Manager: FB1 datasheet PDF not downloaded (values from the JLC part API, C1002); keep or drop the 5 non-default variants; board size after the OLED removal (layout stage); cover 3D render is still R02 (update after the R03 layout).

## HW-074 Designer: REQ-20 sockets J2/J3/J4 fitted in default Full-assembled (R03, on top of HW-073)

Scope: schematic only. `Hardware/tools/build.py` (V_ESP_SOCK / V_GPS_SOCK: base fitted; J2/J3 DNP in ESP_ASM, GPSONLY_MOD, GPSONLY_ASM; J4 DNP in GPS_ASM, GPSONLY_ASM; FULL_MOD fitted all, so other variants keep their previous fit), `docsheets.py` (cover board text, variants table, revision row HW-074), schematic note 5; regenerated `Hardware/*.kicad_sch` via `export.sh` (keepuuid.py keeps UUIDs); `Project-README.md` R03 notes and variant table. PCB and Manufacturing untouched.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree | `kicad-cli sch erc --severity-all` 0 errors 0 warnings; BOM drafts: default J2/J3/J4 DNP empty (fitted); FULL_MOD all fitted; ESP_ASM J2/J3 DNP; GPS_ASM J4 DNP; GPSONLY_MOD J2/J3 DNP; GPSONLY_ASM J2/J3/J4 DNP; PDF in `E:\Tools\work\ASELGATE_4021\hw074\` | PASS (needs review) |

Note: with the sockets fitted in the default, a module must not be plugged while the REQ-21 isolation parts are fitted (note 8). The PCB footprints are unchanged, but DNP flags on the board (pcb_build.py) were not updated; sync at the next board step.

## HW-075 Reviewer 2 of 2 (independent, clean context): R03 schematic at a50ab8f (REQ-18..22 delta vs b84eaca + overall sanity)

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic review (High, reviewer 2/2) | R03 a50ab8f | `kicad-cli sch erc --severity-all` 0 / 0; own netlist (kicad-cli XML + script, `E:\Tools\work\ASELGATE_4021\rev_sch_r03_b\`): +3V3_ESP = {R25, C18, C19, R9-R12, U3.3} only, +3V3_GNSS = {FB1, C23, C24, R17, R21, R22, U6.6/8} only, U3 IO3/4/5/6/7/10 reach the shared nets only via R26-R31, U6 TXD/RXD only via R32/R33 (R22 pull-up on the U6 side); U3 EN/BOOT/IO2/IO8 straps, U6 ON/OFF, 1PPS (TP12), VCC_RF/antenna bias and USB D+/D- (J6/U4 only) have no shared-net path; J2/J3/J4 pinout vs SuperMini / GY-NEO6M OK; GPIO0/1 and J2.7/J2.8 no-connect; per-variant DNP flags parsed from the 6 variants (DEF / FULL_MOD / ESP_ASM / GPS_ASM / GPSONLY_MOD / GPSONLY_ASM) match the README / Contents tables; leftover OLED text only in the revision history rows | **PASS** (0 BLOCKER, 0 MAJOR, 3 MINOR/INFO) |

| Finding ID | Severity | Location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW075-01 | MINOR | `esp32` / `gnss` sheet titles | Titles still say "alternative - fit ONE" while R03 fits J2/J3/J4 together with U3/U6 by default (REQ-20). | Reword ("sockets fitted, plug only after removing the REMOVE FOR MODULE parts"). | OPEN |
| HW075-02 | INFO | U5 / J6 (Power) | After R25-R31 removal U5 (AP2112K, VBUS) still feeds +3V3 (source-only OR, documented in esp32 note and Power note 12). Acceptable, but USB-C J6 plus the SuperMini's own USB are then two USB sources on the module 3V3 pin. | Optional: one sentence in note 8 / interface note 5. | INFO |
| HW075-03 | INFO | FB1 | GZ1608D601TF = LCSC / JLC **C1002** confirmed (JLC page `Sunlord-GZ1608D601TF/C1002`, LCSC datasheet `2310301640_Sunlord-GZ1608D601TF_C1002.pdf`): 0603, 600R @100 MHz, 200 mA, DCR 0.45 ohm, JLC Basic. 76 mA worst (26 mA + 50 mA antenna limit) gives 34 mV drop, 2.6x current margin: suitable. The Datasheet field holds the JLC page, not the PDF. | Optional: point Datasheet to the LCSC PDF. | INFO |

## HW-076 Reviewer 1 of 2 (independent): R03 schematic at a50ab8f (REQ-18..22 delta vs b84eaca + overall sanity)

Scope: schematic only, design files not modified, no projectctl record. Work dir `E:\Tools\work\ASELGATE_4021\rev_sch_r03_a\` (KiCad 10 `kicad-cli`; b84eaca extracted with `git archive`). Rules: SCH-05/07/09..12, REV-15/16/18, VER-13. Findings written before reading HW-075.

Checks and evidence:
- **ERC** `sch erc --severity-all` at a50ab8f: 0 violations (ignored-check list unchanged vs R02).
- **Netlist delta** (own pin-connectivity diff b84eaca -> a50ab8f): only J8 / R23 / R24 / C28 / C29 / I2C_SDA / I2C_SCL removed (J2.7 / J2.8 / U3.12 / U3.13 now NC-flagged single-pin nets), new rails `+3V3_ESP` (U3.3, C18, C19, R9-R12 via R25) and `+3V3_GNSS` (U6.6/8, C23, C24, R17, R21, R22 via FB1), U3 IO3/4/5/6/7/10 via R26-R31, U6 TXD/RXD via R32/R33 (R22 moved to U6_RXD). No other net change.
- **Isolation (REQ-21)** own flood script: with R25-R31 removed nothing from U3 reaches `+3V3` or a shared net through passives; with FB1/R32/R33 removed U6 reaches nothing, even with U1/U2/U4/U5 treated as conducting. Only U3 path left = ESP_D+/- -> R15/R16 -> U4 -> VBUS -> D7 -> U5 -> +3V3: D7 blocks +3V3 -> VBUS, so a plugged SuperMini cannot back-power U3; EN/BOOT/IO2/IO8 straps, TXD0/RXD0 TPs, 1PPS TP12, ON/OFF, VBAT, VCC_RF are block-local. Control with parts fitted reaches all shared nets.
- **Straps:** IO9 R10 + SW2, IO8 R11, IO2 R12, EN R9/C20 all on +3V3_ESP; GPIO0/1 NC. OK.
- **BOM, 6 variants** (`sch export bom --variant`): default = U3 + U6 blocks incl. R25-R33/FB1 + J2/J3/J4 fitted, DNP M1/M2/R20/R21/C25/C26/FC1; FULL_MOD / ESP_ASM / GPS_ASM / GPSONLY_MOD / GPSONLY_ASM fit/DNP exactly as the README R03 table and Contents note; isolation parts follow their block.
- **FB1:** JLC part API (2026-12-13): **C1002** = Sunlord GZ1608D601TF, Basic, stock 939378, 0603, 600R +-25 % @100 MHz, 200 mA, DCR 450 mOhm (LCSC catalogue page for C1002 returns "not found", the JLC listing is valid; ignore duplicate C9900102346, stock 0). Load 26 mA + antenna <= 20 mA (limit 50 mA) -> 46..76 mA, 2.6x margin, drop 21..34 mV. OK.
- **0R:** C21189 0603WAF0000T5E Basic (stock 21 M), 0603 jumper (UNI-ROYAL spec 1 A) vs R25 ~0.35 A Wi-Fi peak. OK.
- **Generator:** `build.py` run on a copy of a50ab8f: all files equal except random wire/text UUIDs; 105 symbol UUIDs kept.
- **Leftover OLED:** only in revision history and the cover render caption (R02 render).

| Finding ID | Severity | Location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW076-01 | MINOR | esp32 R26-R31, gnss R32/R33 | Value "0R" hidden (`hide yes`) on all 8 new series parts (R25 and FB1 shown); gnss sheet has no "0R" note near R32/R33. SCH-11. | Show the values. | OPEN |
| HW076-02 | MINOR | esp32 sheet, R12 / U3 | New `+3V3_ESP` power-symbol text at R12 touches the R12 reference; U3 value text is crossed by the pin-3 wire. SCH-11. | Move the fields / symbol. | OPEN |
| HW076-03 | MINOR | esp32 / gnss sheet titles | "SuperMini sockets J2/J3 = alternative - fit ONE" / "GY-NEO6MV2 socket J4 = alternative - fit ONE" conflict with REQ-20 (sockets fitted with U3/U6). | Reword e.g. "plug a module only after REMOVE FOR MODULE". | OPEN |
| HW076-04 | MINOR | FB1 Datasheet field | Field = JLC part page, not a datasheet (designer: PDF not downloaded). | Set the Sunlord / LCSC datasheet URL. | OPEN |
| HW076-05 | INFO | Power note 16(a) | "USB-only cold start with the J4 GPS module and U6 fitted" (R02 text) now reads as both GPS on GPS_TX. | "J4 module or U6". | INFO |
| HW076-06 | INFO | Antenna bias | Buck low corner 3.141 V - FB1 ~0.02 V - R19 10R x 20 mA = ~2.92 V at the antenna, under the REQ-14 3.0 V antenna minimum at a 20 mA antenna (mostly from R19, already in R02). | Check at bring-up, or pick an antenna rated 2.8 V+. | INFO |
| HW076-07 | INFO | connector note 4, cover | "variants Full/A/B" R01 naming; cover render still R02 with OLED (documented, update after layout). | At the next doc change. | INFO |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic review #1 (High, reviewer 1 of 2) | R03 a50ab8f (base b84eaca) | ERC 0; netlist delta; isolation flood; 6-variant BOM; FB1 / 0R JLC API check; generator rerun; PDF readability | **PASS** (0 BLOCKER, 0 MAJOR, 4 MINOR, 3 INFO) |

## HW-077 Designer: R03 schematic review fixes + PCB placement only (no routing, LAY-35)

Scope: Part A schematic fixes from HW-075 / HW-076 (`build.py`, `docsheets.py`, regenerated via `export.sh`, keepuuid); Part B placement in `Hardware/tools/pcb_build.py` (run `--noroute`) -> `Hardware/ASELGATE_4021.kicad_pcb`, `.kicad_dru`, `.kicad_pro` (board section). Not committed. Work files / images `E:\Tools\work\ASELGATE_4021\hw077\`.

Part A: HW076-01 R26-R33 "0R" shown (esp32 isolation rows 6 mm pitch); HW076-02 +3V3_ESP text off the R12 ref, U3 value moved below-left of the GND pin; HW076-03 / HW075-01 esp32 / gnss sheet titles reworded to REQ-20; HW076-04 / HW075-03 FB1 Datasheet = LCSC PDF (C1002); HW076-05 note 16(a) "J4 GPS module or U6"; HW076-07 connector note 4 / 5 R03 variant names; HW075-02 Contents note 8 caution (plugged SuperMini on its own USB = second 3V3 source, U5 still feeds +3V3).

Part B: OLED J8 / M2 holes / R23 / R24 / C28 / C29 / I2C removed (board rebuilt from the R03 netlist); R25-R33 / FB1 placed; board 84.75 x 75.50 -> **84.75 x 64.00 mm** (R2 corners, H1-H4 at the corners); KiCad design variants (FULL_MOD, ESP_ASM, GPS_ASM, GPSONLY_MOD, GPSONLY_ASM) written to the footprints from the schematic, J2/J3/J4 fitted in the default; +3V3_ESP / +3V3_GNSS in net class 3V3. Blocks unchanged: J1 / F1 / power / RS232 / J4 / J2-J3 / U3 / J6 / U6 + RF chain / J7, HW-061 channel x 59.5..64.7 free. Moved: R11 (left of U3), R13 / R14 (below U4), LDO D7 / C22 / U5 / C21, SW1 / SW2 (former OLED area), LED column D5 / D6 / D4 + UART TPs up under J7, J5, text block.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (base a50ab8f) | `kicad-cli sch erc --severity-all` 0 errors 0 warnings; `pcb drc --schematic-parity --severity-all`: 0 courtyard / edge / silk / text errors, 138 unconnected (unrouted, expected), 8 pth_inside_courtyard (excluded, J3 in J2, HW-010), parity only the 5 BOM-only parts without footprint (FC1, M1, M2, M3, W1); variant DNP flags in the board = schematic; images `ASELGATE_4021-R03_placement_*.png` | Placement PASS for user check; routing after the user placement OK |

Open: user placement OK (LAY-35); fixed copper in `pcb_build.py` (R02_ROUTES GND stubs at R14 / U4, R01 ROUTES / VIAS for the moved TP / J5 / LED area) must be updated in the routing step; stock KiCad 10 3D models for U3 / U6 / J6 / SW1 / SW2 are missing in the installation (pads only in the render, as R02).

## HW-078 Designer: R03 placement stage, 3D models + silk (no routing)

Scope: user feedback on the HW-077 placement (fitted ICs / connectors missing in the 3D render, board must look fully assembled; R26 / R12 refs hard to read). `Hardware/tools/pcb_build.py --noroute` re-run (source of truth for placement / models), not committed. Work files / images `E:\Tools\work\ASELGATE_4021\hw078\`.

3D models (untrusted EasyEDA / LCSC downloads, read as model data only; STEP copied into `Hardware/ASELGATE_4021.3dshapes/`, `${KIPRJMOD}` paths, set in `pcb_build.py` `MODELS_3D` / `apply_models`; U3 also in `footprints.py` and `ASELGATE_4021.pretty/ESP32-C3-MINI-1.kicad_mod`). Offsets in KiCad file convention (offset +Y = footprint -Y), checked with top / iso / bottom close-up renders and a STEP-vs-WRL pixel diff:

| Ref | Model (LCSC) | Offset xyz mm | Rotate z | Check |
| :--- | :--- | :--- | :--- | :--- |
| U3 | `WIFIM-SMD_ESP32-C3-MINI-1.step` (C41349510) | 0, 2.715, 0 | 0 | shield centred on the pad field, antenna end at the board top edge (module PCB 13.2 wide = silk frame), identical to the WRL at offset 0 |
| U6 | `GPS-SMD_18P-L10.1-W9.7-P1.10-TL.step` (C5117921) | 0, 0, 0 | 0 | body 9.7 x 10.1 on the pad rows, pin-1 dot = pad 1 (top-left) |
| J6 | `USB-C_SMD-TYPE-C-31-M-12_1.step` (C165948) | 0, -0.85, 0 | 180 | model is mirrored in y vs the footprint: turned 180, pins on the A1..B12 pad row (inside the 1.45 mm pads), shell tabs in the SH slots (bottom view), opening at the +x board edge (front 0.2 mm short of the edge) |
| SW1 / SW2 | `SW_Push_1P1T_XKB_TS-1187A.step` (R02 simplified model) | 0, 0, 0 | 0 | leads on the 4 pads |

Module models: J2 SuperMini and J4 GY-NEO6MV2 are user-supplied and not fitted; their `*_Module.wrl` envelopes are dropped from the J2 / J3 / J4 board footprints (`SHOW_MODULE_MODELS = False`), so only the empty PinSocket models show with the fitted U3 / U6 (KiCad 10 variants have no per-variant model visibility). Library footprints still carry the envelopes.

Silk: R12 / R26 refs stay left, 90 deg, but each is shifted 0.4 mm toward the free gap (R12 ends at its own part, R26 starts at its own part), 1.07 mm clear of each other (were 0.27 mm, read as one string). Horizontal / above / below placements fail the 0.15 mm silk clearance (R0603 body silk, U3 silk frame, J2 outline, 1.0 mm minimum text). Only these two refs moved (compared against the HW-077 board: all footprint positions / DNP flags identical).

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (base a50ab8f) | `pcb drc --schematic-parity --severity-all`: 0 courtyard / silk / edge / text errors, 138 unconnected (unrouted, expected), 8 pth_inside_courtyard (J3 in J2, HW-010), parity only FC1 / M1 / M2 / M3 / W1 (no footprint); images `placement_top.png`, `3D_top.png`, `3D_iso.png`, `closeup_U3 / U6 / J6 / SW1_SW2.png` | Placement PASS for user check; routing after the user placement OK (LAY-35) |

## HW-079 Designer: R03 routing, cover render, antenna BOM fields

Scope: route the approved R03 placement (HW-077 / HW-078), keep `Hardware/tools/pcb_build.py` as the source of placement / rules / fixed copper, cover render R03, user-supplied antenna BOM fields (coordinator add-on). Not committed. Work files / images `E:\Tools\work\ASELGATE_4021\hw079\` (backup of the pre-HW-079 board / pro / dru / pcb_build.py in `before\`).

Method (LAY-14 hybrid): `PRE_FR=1 pcb_build.py` (placement, rules, fixed copper: RF GCPW + fence, USB pair, buck loop, VIN / +3V3 trunks at class width, CHASSIS ring + R6, REQ-21 feeds) -> Specctra DSN with all tracks locked, `via_at_smd off` and a via keep-out over every SMD pad (U3 EPAD excepted) -> Freerouting 2.6.0 (`-mp 40 -inc GND,Chassis`) -> SES merged at net-class width (FR copper on RF / USB / VBUS / VIN / CC dropped) -> stitching / coexistence vias / fills / islands / fragments (`finish.py` = pcb_build tail) -> board-level fixes below.

pcb_build.py fixed copper updated for R03: VIN TP1 branch (B.Cu hop), RS232_TX2 / RX2 lanes to J5, +3V3 TP2 drop, U4.2 / R14.2 old GND stubs removed, CC1 / CC2 to the moved R13 / R14, new SuperMini-side +3V3 (C11/C12 -> J2.3 -> B.Cu x 65.53 -> FB1.1), +3V3_ESP R25 feed (J2.3/J2.4 gap neck `J2_GAP_NECK`, DRU rule 0.3 mm), USB D+/D- fixed (D+ B.Cu hop east of the D- via; the grid router's D+ loop around U4 closed a GND island), U4.2 GND vias (between the pin rows + below the pad, CC1 0.2 mm lower), R13.2 GND via, GND escape skips, C20 placement, R11 / C20 silk spots.

Board-only edits (after FR, not reproduced by the generator; the .kicad_pcb is the routing source as in R02): FR router copper; ESP_EN re-tie to the moved C20 (via 60.25 / 14.6, B.Cu join to the x 61.38 run); IO8 via moved 0.85 mm down (63.70 / 16.30, clear of the R11 ref); +3V3 dangling end trimmed at (53.0, 29.55); USB_D- 0.13 mm FR stub removed; old U4.2 escape stub removed.

Placement change (minimal, route impossible otherwise): **C20** (EN RC 1 uF) from (53.9, 14.8) between the J2 / J3 rows to (60.5, 15.82) east of the J2 pins, 0.5 mm courtyard gap to R11 kept. Its old spot was enclosed on F.Cu by the +3V3_ESP feed, the J2 pins (0.84 mm gaps < 0.9 mm pour minimum) and GPS_RX, on B.Cu by GPS_TX / ESP_BOOT / ESP_RX2 and the J2 antenna keep-out: no GND path. New spot: C20.2 in the main F.Cu pour, ~5 mm of ESP_EN to U3 pin 8 (closer than before).

| Item | Result |
| :--- | :--- |
| DRC `kicad-cli pcb drc --schematic-parity --severity-all` | 0 errors, 0 unconnected; only documented items: 8 pth_inside_courtyard (J3 in J2, HW-010), 5 parity (FC1 / M1 / M2 / M3 / W1, BOM-only) |
| Via-in-pad check | PASS (U3.49 EPAD only) |
| GND | 1 connected component; 21 pour pieces, all >= 2 vias (X-09) |
| B.Cu signal | 697 mm total; top: GPS_TX 93, ESP_RX 82, RXD0 80, +3V3 78, TXD0 67, 1PPS 52, ESP_BOOT 50, GPS_RX 41, ESP_TX2 41, ESP_EN 33 mm; **0 mm in the NO_B areas** (U6 + 0.25, RF line / J7 strip + fence, U3 top row, U3 centre); U3 antenna keep-out copper-free F + B |
| REQ-21 | U3/U6-side stubs: R26 2.2, R27 3.4, R28 2.4, R29 2.3, R30 3.0, R31 3.8, R32 2.6, R33 5.2 mm (incl. R22 pull-up), no vias; +3V3_ESP reached only via R25, +3V3_GNSS only via FB1; C23/C24 next to U6 |
| USB pair | D+ 17.12 mm / 4 vias, D- 19.69 mm / 4 vias in total (J6-U4 9.98 / 8.77 mm with 2 vias each, U4-R15/R16 the rest; J6 pin order vs USBLC6 pins: one crossing), 0.3 mm, FS 12 Mbit/s (wording corrected in HW-083, HW081-03) |
| Widths | constant per class; documented necks only (CC1 0.15 at J6, +3V3_ESP 0.3 in the J2 gap, CHASSIS ring necks) plus the pre-existing R01 U2 / U1 fan-out pieces (+3V3 / GND 0.3 at U2, VIN 0.5 at U1.5) |
| Silk | no silk on pads, no silk overlap (DRC); R11 ref below-right, C20 ref below-right |
| Schematic | `export.sh`: ERC 0 errors / 0 warnings; cover render = `Review/R03/ASELGATE_4021-R03_PCB-3D-cover.png`, revision row HW-079 |
| Antenna BOM (coordinator) | M3 = Taoglas AA.162.301111 (Ulysses, 1.8-5.5 V, 5-23 mA, IP67, supplier DigiKey / Mouser, no distributor number guessed); W1 = Taoglas CAB.011 (U.FL -> SMA(F) bulkhead, 1.13 mm, 95 mm, DigiKey 931-1098-ND); both USER-SUPPLIED, DNP for PCBA, not in PnP; REQ-14 text updated; no netlist change |

Deviations for user acceptance: (1) +3V3_ESP 0.3 mm neck ~2.4 mm in the J2.3/J2.4 gap; (2) C18/C19 stay between the J2/J3 rows, ~11 mm of 0.6 mm track to U3.3 (approved placement); (3) C20 moved east of J2; (4) USB D+/D- 4 vias each (17.12 / 19.69 mm; corrected in HW-083); (5) B.Cu used for 697 mm of signal outside the protected areas (dense channel x 63-68 under the U3 / U6 column, Wi-Fi/GNSS bench check).

Images: `HW079_routed_top_FCu.png`, `HW079_routed_bottom_BCu.png`, `HW079_routed_both.png`, `HW079_3D_top.png`, `HW079_3D_iso.png`.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (base a50ab8f, not committed) | DRC / via-in-pad / X-09 / B.Cu scripts above, ERC 0/0 | Routed, ready for the independent PCB review |

## HW-080 - "yATÖLYE" on the schematics (Designer, R03 working tree, base 279a105, not committed)

Title block company field set to "yATÖLYE" on all 8 sheets (build.py TB company; hfa-title-block.kicad_wks prints ${COMPANY}), and the cover designer line now reads "TA2DOU - Dogu | yATÖLYE | date" (docsheets.py). Applied as a minimal in-place edit of the .kicad_sch files so wire/junction UUIDs stay unchanged. PCB, .kicad_pro, .kicad_dru untouched.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree | ERC 0 errors / 0 warnings; netlist identical except the company field; PDF p.3 crop shows "yATÖLYE" with Ö in the title block (E:\Tools\work\ASELGATE_4021\hw080\tb.png) | Done |

## HW-081 Reviewer 1 of 2 (independent): R03 PCB review + schematic delta at 73a0866 (base a50ab8f)

Scope: `Hardware/ASELGATE_4021.kicad_pcb` at 73a0866 (PCB, High depth, reviewer 1 of 2) and schematic delta a50ab8f..73a0866. Design files not modified; no projectctl record. Work dir `E:\Tools\work\ASELGATE_4021\rev_pcb_r03_a\` (`git archive` of 73a0866 / a50ab8f / b84eaca, scripts in `scripts\`, renders `top.png`, `iso.png`, crops `c_*.png`). KiCad 10 kicad-cli + pcbnew python. The 5 user-accepted R03 deviations were not re-raised.

Checks and evidence:
- **DRC** `pcb drc --schematic-parity --severity-all`: 0 violations, 0 unconnected; only 8 excluded pth_inside_courtyard (J3 in J2, HW-010) and 5 parity warnings FC1/M1/M2/M3/W1 (BOM-only). Ignored-check list and DRU unchanged except the new `J2_GAP_NECK` rule and the J8 rule removed. `tools/check_via_in_pad.py`: PASS (U3.49 only). **ERC** 0.
- **RF GCPW J7 -> R18 -> U6.11:** F.Cu 1.2 mm (3.15 + 2.18 mm), measured F.Cu GND gap 0.20-0.21 mm both sides along the line (wider only at the L2 / C25 / C26 shunt pads, inherent); B.Cu GND fill solid under the whole line (0 misses); fence vias both sides, max pitch 4.3 mm (< lambda/20). NO_B_SIGNAL_0..3: 0 signal tracks / signal vias (only GND fill). Antenna keep-outs U3 (F+B), J2 SuperMini, J7: 0 tracks / vias / fill.
- **Buck:** U1 / L1 / C2-C5 / C15-C17 / R7 / R8 / D1 / D2 / C1 positions relative to U1 and all 66 tracks / vias within 10 mm identical to the released R02 board (b84eaca): reviewed loop unchanged.
- **USB:** U4 right at J6; D+ 9.98 + 5.32 + 1.82 = 17.12 mm, D- 8.77 + 8.84 + 2.08 = 19.69 mm, 4 vias each (2 J6-U4, 2 U4-R15/R16), 0.3 mm class width; U3.27 = D+, U3.26 = D-. FS OK.
- **Widths:** one width per class; only documented necks (+3V3 / GND 0.3 at U2, VIN 0.5 EN, CHASSIS 0.5 R6, CC1 0.15, +3V3_ESP 0.3 J2 gap, ring necks 0.9 / 0.6).
- **CHASSIS:** ring 1.5 mm F+B, open mask lines on both layers, 54 x 0.8 mm stitching vias + 1 x 0.3 mm at the USB-end neck; gaps only at the U3 antenna (both layers) and J7 (F.Cu); R6 is the only footprint with CHASSIS_GND and GND pads (J1 GND pin 1 is a separate contact); copper-to-edge 0.30 mm.
- **GND pour:** F.Cu 17 pieces, B.Cu 4; every piece has >= 2 vias / PTH GND connections (X-09); GND one connected net (DRC).
- **REQ-21:** +3V3_ESP = {R25.2, U3.3, C18, C19, R9-R12} only, +3V3_GNSS = {FB1.2, U6.6/8, C23, C24, R17, R21, R22} only; U3_IO3/4/5/6/7/10 and U6_TXD/RXD each = {U3/U6 pin, isolation part (+ R22)} only, 0 vias, 2.2-5.2 mm; all 0603, 1.1 mm pad gap in the R27-R31 row (tweezers / iron OK).
- **Variants:** DNP flags of the board footprints (default + 5 variants) = schematic for every reference (own parser, 0 mismatches); default DNP = C25, C26, R20, R21 (+ BOM-only FC1, M1, M2).
- **Module clearance:** U3 / U6 are outside the J2 (SuperMini) and J4 (GY-NEO6MV2) module courtyards; under the plugged modules only low SMD parts (tallest L1 ~3 mm, D2 SMA) vs 8.5 mm socket height; J2 / J4 module outlines 1.2 mm apart.
- **3D:** U3 model centre 108.29 = module fab centre 108.30 (offset 2.715), antenna end at the board edge; U6 body on the pad rows, pin-1 dot at pad 1; J6 / SW1 / SW2 / J7 models seated (render `top.png`, `iso.png`); STEP files present in `ASELGATE_4021.3dshapes/`.
- **DFM (JLC std):** min track 0.15 (CC1 neck), clearance 0.2, via 0.3/0.6 (ring 0.15), all vias tented (CHASSIS vias exposed by the ring mask openings), silk 1.0/0.15; parts < 3 mm from the edge only J1, J2 (module USB end), J5, J6, J7, U3 (antenna end), H1-H4 (PCB-24 exceptions).
- **Silk:** "yATÖLYE" = bytes `79 41 54 C3 96 4C 59 45` (U+00D6), 1.0 / 0.15 mm, under the DOU logo; "REMOVE FOR MODULE" + "ESP: R25-R31" / "GPS: FB1 R32 R33" correct lists; no silk on pads (DRC).
- **Schematic delta:** kicad-cli XML netlists a50ab8f vs 73a0866: 105 nets, connectivity sets identical, no net renamed; field changes only FB1 Datasheet (LCSC PDF), M3 = Taoglas AA.162.301111, W1 = Taoglas CAB.011; company "yATÖLYE" on all 8 sheets; "fit ONE" titles gone; R26-R33 values shown; cover = R03 render.

| Finding ID | Severity | Location | Evidence and issue | Expected fix | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| HW081-01 | MINOR | R13 / R14 refs (x 175.7) | Both refs 90 deg, stacked end to end (text bbox y 121.47-124.63 and 124.57-127.73, overlap) and read as one string "R14R13" (crop `c_u3.png`); the same readability problem the user raised for R12 / R26 (HW-078). | Gap >= 1 mm between the two refs or put one ref on the other side. | OPEN |
| HW081-02 | MINOR | "REMOVE FOR MODULE" labels | GPS label (y 145.4-146.9) is 10-16 mm below FB1 / R32 / R33 (y 129.4-135.7), with U5 / C21-C24 between; the ESP label sits under R27-R31, but R25 / R26 are 13-19 mm away left of U3. REQ-21 / README: label next to the block. | Move the GPS label next to the FB1 / R32 / R33 column (or accept, user decision). | OPEN |
| HW081-03 | INFO | README "As built R03", HW-079 | "USB D+/D- each have 2 vias" counts only J6-U4; measured 4 vias per line (2 + 2), D+ 17.12 mm / D- 19.69 mm in total. Acceptable for FS. | Fix the wording. | INFO |
| HW081-04 | INFO | +3V3_ESP (accepted deviations 1 / 2) | Not re-raised; C18 / C19 sit behind the 0.3 mm J2-gap neck ~11 mm from U3.3. | Bring-up: scope U3.3 during Wi-Fi TX; add a local cap in a later revision if brown-outs show. | INFO |
| HW081-05 | INFO | cover revision table | Last row HW-079; no row for the HW-080 title-block change. | Optional at the next doc change. | INFO |

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review #1 (High, reviewer 1 of 2) | R03 73a0866 | DRC / parity, via-in-pad, RF / keep-out / pour / CHASSIS / REQ-21 / variant / 3D / DFM scripts, renders | **PASS** (0 BLOCKER, 0 MAJOR, 2 MINOR, 3 INFO) |
| Schematic delta review #1 | R03 a50ab8f -> 73a0866 | ERC 0, netlist connectivity identical, field diff, PDF cover / title block | **PASS** |

## HW-082 Reviewer 2 of 2 (independent): R03 PCB review + schematic delta at 73a0866 (base a50ab8f)

Scope: Hardware/ASELGATE_4021.kicad_pcb at HEAD 73a0866, depth High, clean context (Reviewer 1 entry not read before finishing). Work files `E:\Tools\work\ASELGATE_4021\rev_pcb_r03_b\`.

| Check | Evidence | Result |
| :--- | :--- | :--- |
| DRC `--schematic-parity --severity-all` | 0 errors, 0 unconnected; 8 excluded pth_inside_courtyard (J3 in J2, HW-010), 5 missing_footprint (FC1/M1/M2/M3/W1, BOM-only) | PASS |
| DRC strict (scratch copy: all severities error, exclusions removed, dru ignores removed, --all-track-errors --refill-zones) | 0 unconnected, 0 isolated_copper, 0 track_dangling, 0 clearance/annular/edge/hole; only stock/documented: J6/J7 stock silk at the board edge (5), J7 stock mask bridge (2), lib/courtyard items, courtyards_overlap J2/J4 vs low parts under the plugged module (31) | PASS |
| Netlist REQ-21 (new.xml) | U3 non-GND nets leave only via R25 (+3V3_ESP) and R26-R31 (IO3/4/5/6/7/10); U6 only via FB1 (+3V3_GNSS), R32 (TXD), R33 (RXD); remaining U3/U6 nets are local (TP10/11/12, R9-R16, R17-R22). Silk lists "ESP: R25-R31", "GPS: FB1 R32 R33" match | PASS |
| Silk | "yATÖLYE" bytes 79 41 54 D6 4C 59 45 (exact, U+00D6), 1.0 mm / 0.15 mm, F.Silkscreen; no silk-over-pad/overlap errors in strict DRC apart from stock J6/J7 | PASS |
| DNP flags | board DNP: C25, C26, R20, R21 only; matches Full-assembled in Project-README; J2/J3/J4, R25-R33, FB1 fitted; M/W/FC not on board | PASS |
| CHASSIS | net = H1-H4, J1.SH, R6.1; R6 only bond to GND; DRC no shorts/unconnected | PASS |
| GND | zones F+B, 0 isolated copper, 0 unconnected | PASS |
| Vias/DFM | 231 x 0.6/0.3, 9 x 0.8/0.4, 54 x 1.3/0.8; board tenting front+back yes; min clr 0.2, track 0.2, annular 0.15, copper-edge 0.3 clean | PASS |
| RF | F.Cu 1.2 mm straight J7.1 -> U6.11 (y 135.6, ~6.9 mm), B.Cu NO_B rule areas present; U3 antenna keep-out (rule area F+B) no violation | PASS |
| 3D | U3 / U6 / J6 / SW1 / SW2 / J7 models present in .3dshapes, offsets set (U3 y +2.715, J6 y -0.85 rot 180); top/bottom render show U6 package centred on pads, SW centred, J6 at edge, U3 antenna end at board edge | PASS (visual only, no STEP vs pad numeric check) |

Schematic delta a50ab8f..73a0866: netlist (kicadxml) of old and new identical (105 nets, same pins); component differences only FB1 Datasheet URL, M3 (Taoglas AA.162.301111 fields), W1 (Taoglas CAB.011 fields); ERC 0 violations. Result PASS.

Findings:

| ID | Severity | Location | Finding / expected action |
| :--- | :--- | :--- | :--- |
| F-1 | MINOR | R27-R31 | 2.05 mm pitch row of 0603 isolation resistors between U3 and U4: hand removal is possible but tight; a hot-air/blob-bridge removal note in the bring-up text would help. No change required. |
| F-2 | MINOR | silk REMOVE FOR MODULE | U6-block list omits R22 (10k pull-up on U6_RXD to +3V3_GNSS) - harmless (unpowered once FB1 is removed); no action. |
| F-3 | MINOR | J2/J4 courtyard rules | DRU ignore lists for parts under J2/J4 module outlines (C20, R20 etc.) are an explicit part list; modules' underside clearance (socket height vs C1206/L1/D2 under J4) relies on README note (max 12.3 mm module, tall socket); verify with the real modules at bring-up. |

No BLOCKER or MAJOR findings. Accepted deviations (5) not re-raised.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| PCB review (Reviewer 2) | 73a0866 | as above | PASS |
| Schematic delta review (Reviewer 2) | 73a0866 | netlist identical, ERC 0 | PASS |

## HW-083 Designer: R03 silkscreen / documentation fixes (HW081-01, HW081-02, HW081-03, HW081-05, HW082-F1/F2/F3)

Scope: silk and documentation only on base 73a0866 (reviews HW-081 / HW-082 PASS). No part moved, no copper changed. Not committed. Work files / images `E:\Tools\work\ASELGATE_4021\hw083\`. The board was edited as text (3 footprint property offsets + 4 `gr_text`), not regenerated; `pcb_build.py` holds the same silk spots.

| Finding | Change |
| :--- | :--- |
| HW081-01 R13 / R14 refs | R13 ref (175.65, 123.35) and R14 ref (175.72, 127.50), both 90 deg right of their own part; ref-to-ref gap 1.2 mm (was overlapping); R13 x centred between the R13.2 pad and the J6 A1 / B12 pads (0.15 mm silk clearance, DRC clean) |
| HW081-02 REMOVE labels | ESP label unchanged: directly under the R27-R31 row (5 of 7 parts; R25 / R26 sit left of U3 between the J2 row and U3 pads, no free silk spot there, listed in the text). GPS label moved from 10-16 mm below to the free strip directly left of the FB1 / R32 / R33 / R22 refs (right edge x 155.4, y 128.65-132.55, 4 lines "GPS: REMOVE / FOR MODULE / FB1 R32 / R33"); the single long text did not fit (C1 ref / "+" / chamfer at the left); D7 ref moved to the right of the D7 body (90 deg, x 154.35, y 136.3) to free the strip |
| HW082-F2 | GPS list text keeps no R22 (as instructed) |
| HW081-03 | README "As built R03" and the HW-079 entry corrected: USB D+/D- have 4 vias each, 17.12 / 19.69 mm in total |
| HW081-05 | cover revision table rows HW-080 and HW-083 added (`docsheets.py`; render box 7 mm shorter); only `cover.kicad_sch` regenerated in a scratch copy and taken over (the other sheets untouched, no UUID churn there) |
| HW082-F1 / HW081-04 / HW082-F3 | README "R03 bring-up notes": remove R27-R31 with a fine tip (2.05 mm pitch), scope U3.3 during Wi-Fi TX, check module height clearance under J4 / J2 with the real modules |

| Check | Result |
| :--- | :--- |
| Copper identical to 73a0866 | `git diff` of the board: only `(property "Reference")` offsets of R13, R14, D7 and the `gr_text` GPS label; 0 track / via / zone / footprint-position / pad lines changed |
| DRC `pcb drc --schematic-parity --severity-all` | 0 violations apart from the 8 documented pth_inside_courtyard (J3 in J2), 0 unconnected, 5 parity (FC1 / M1 / M2 / M3 / W1 BOM-only) |
| ERC | 0 errors, 0 warnings |
| Images | `top_silk_full.png`, `top_silk_right.png`, `c_r13r14.png`, `c_gps_label.png`, `c_esp_label.png` (3D top render + crops), cover `cover-p1.png` |

Open: SCH.pdf under `Review/R03/` not regenerated (cover table changed; Manager decision with the next review).

## HW-084 Reviewer 1 of 2 (independent): R03 DELTA review ce89807 vs 73a0866 (HW-083 silk / doc)

Work files `E:\Tools\work\ASELGATE_4021\rev_delta_r03_a\` (git archive of both commits, KiCad 10.0 kicad-cli / pcbnew). Not coordinated with Reviewer 2.

| Check | Evidence | Result |
| :--- | :--- | :--- |
| Board diff | `git diff 73a0866..ce89807 -- Hardware`: .kicad_pcb only R13 / R14 / D7 `Reference` offsets + GPS `gr_text` (2 texts -> 4, justify right, 2 new UUIDs); 0 track / via / zone / pad / footprint-position / net lines | PASS |
| Schematic | only `cover.kicad_sch` changed; kicadxml netlist 73a0866 vs ce89807 identical (header excluded) | PASS |
| DRC `--schematic-parity --severity-all` | `drc_new.rpt` = `drc_old.rpt` apart from the date: 8 pth_inside_courtyard (documented J3 in J2), 0 unconnected, 5 missing_footprint (FC1/M1/M2/M3/W1 BOM-only); silk_over_copper / silk_overlap / text_height = error severity, 0 hits | PASS |
| ERC | `erc_new.rpt` 0 violations | PASS |
| Silk (3D render top + crops `c_r13r14.png`, `c_gps.png`) | R13 ref (175.65, 123.35) beside R13, R14 ref (175.72, 127.50) starts at R14, separate and readable; D7 ref right of body (154.40, 136.30) readable; GPS label "GPS: REMOVE / FOR MODULE / FB1 R32 / R33", right edge 155.40, text correct, no silk on pads | PASS |
| Cover (`sch_new.pdf` sheet 1/8, `cover_p1.png`) | 18 rows incl. HW-080 / HW-083, table x 42.5-493.2 pt, title block starts about x 530 pt, bottom 558.4 pt inside the frame (566.9); no overlap with the title block or render image | PASS |
| `pcb_build.py` vs board | R13 / R14 ref spots + OX 94.75 = board exactly; D7 59.6 -> 154.35 vs board 154.40 (0.05 mm, negligible); GPS label see D-1 | see D-1 |

Findings:

| ID | Severity | Location | Finding / expected action |
| :--- | :--- | :--- | :--- |
| HW084-D1 | MINOR (doc) | `pcb_build.py` TEXTS, GPS label | x 61.15 -> V() = 155.90, board has 155.40 (HW-083 text also says 155.4). A rebuild moves the label 0.5 mm right (gap to R33 / R22 / FB1 refs 0.97 -> about 0.47 mm). Set x 60.65 at the next script touch. |
| HW084-D2 | MINOR | silk GPS label | Label lines "FB1 R32" / "R33" end about 1 mm left of the R33 / R22 / FB1 refs on the same rows; can be read as "R33 R22" (R22 not to be removed, HW082-F2). Readable; no change required. |
| HW084-D3 | INFO (pre-existing) | cover render box | Box bottom edge 369.92 pt coincides with the table top line (also at 73a0866, 389.8 pt); `docsheets.py` comment still says "3 mm clear" (HW-068). No overlap of content; cosmetic. |

No BLOCKER or MAJOR. SCH.pdf under `Review/R03/` not regenerated (as HW-083 states; Manager decision).

| Stage | Revision | Result |
| :--- | :--- | :--- |
| PCB delta (Reviewer 1) | ce89807 | PASS (D1 / D2 minor) |
| Schematic delta (Reviewer 1) | ce89807 | PASS |

## HW-085 Reviewer 2 of 2 (independent): R03 DELTA review ce89807 vs 73a0866 (HW-083 silk/doc), id HW-084 left free for Reviewer 1

Work files `E:\Tools\work\ASELGATE_4021\rev_delta_r03_b\`. KiCad 10.0.8 kicad-cli.

| Check | Evidence | Result |
| :--- | :--- | :--- |
| Board diff 73a0866..ce89807 | only R13/R14/D7 `Reference` property offsets + `gr_text` GPS label (1 text -> 4 texts, justify right); 0 track/via/zone/pad/footprint-position/net lines | PASS |
| Schematic netlist | kicadxml old vs new: 105 nets, identical pins; only cover.kicad_sch differs (table rows, render box, polylines) | PASS |
| DRC `--schematic-parity --severity-all` | 8 pth_inside_courtyard (documented J3 in J2), 0 unconnected, 5 missing_footprint parity (FC1/M1/M2/M3/W1 BOM-only), 0 silk_over_copper/silk_overlap | PASS |
| ERC | 0 violations | PASS |
| Silk render close-ups | R13/R14 refs rotated, separate, each beside own part, readable; D7 ref right of body readable; GPS label 4 lines readable, text correct ("GPS: REMOVE / FOR MODULE / FB1 R32 / R33"), no silk on pads | PASS |
| Cover export (cover.kicad_sch PDF) | table 17 rows + HW-080/HW-083 rows ends above frame; right edge (x<=753 px) does not reach title block (x>=765 px), no overlap; render box shortened, no overlap with table | PASS |

Findings:

| ID | Severity | Location | Finding |
| :--- | :--- | :--- | :--- |
| D-1 | MINOR (doc) | `pcb_build.py` GPS label | Script texts at x 61.15 (+OX 94.75 = 155.90) but board has right edge x 155.40 (should be 60.65). A rebuild would put the label 0.5 mm right (toward the refs, still not on pads but gap shrinks). R13/R14/D7 ref values match the board (80.9/23.35, 80.97/27.5, 59.6/36.3). Fix: set 60.65 in the four label entries. |
| D-2 | MINOR | silk GPS label | Lines "FB1 R32" / "R33" sit directly left of the real refs R32/R33/R22/FB1 (gap about 2.5 mm); can be misread as duplicated refs. Readable and acceptable, no change required. |

No BLOCKER or MAJOR. Cover table is close to the sheet frame and title block (about 3 mm); acceptable.

| Stage | Revision | Result |
| :--- | :--- | :--- |
| PCB delta (Reviewer 2) | ce89807 | PASS (D-1/D-2 minor) |
| Schematic delta (Reviewer 2) | ce89807 | PASS |

## HW-086 Designer: R03 REQ-23 PTC fuse, REQ-25 test pads, REQ-24 board shrink (placement only, no routing, LAY-35)

Scope: base ce89807 + uncommitted README REQ-23..25. Not committed. Work files / images `E:\Tools\work\ASELGATE_4021\hw086\` (pre-HW-086 board / pro / dru / pcb_build.py in `before\`, datasheets in `ds\` as untrusted downloads).

Part A schematic (`build.py`, `docsheets.py`, `footprints.py`; build into a scratch dir, only the changed sheets taken over: root, power, interface, connector, gnss, cover, contents; `esp32.kicad_sch` unchanged, symbol UUIDs kept 97/0):
- **F1** = Device:Polyfuse, Jinrui **JK-nSMD050-30** (LCSC C720075, JLC Extended, stock 558 415). Datasheet (LCSC PDF): Vmax 30 V, Imax 100 A, Ihold 0.50 A / Itrip 1.00 A @ 25 C, Pd 0.6 W, trip <= 0.10 s @ 8 A, Ri 0.15-0.30 ohm, R1max 1.00 ohm, -40..85 C, pads 1.0 x 1.9 / gap 2.0. No derating table in the Jinrui sheet -> alternate **BHFUSE BSMD1206-050-30V** (C883126, Extended, stock 135 696; R1max 0.85 ohm, Imax 40 A, pads 1.0 x 1.8 / gap 1.8): Ihold 0.42 A @ 40 C, 0.35 A @ 60 C, 0.31 A @ 70 C, 0.25 A @ 85 C vs load <= 0.2 A at 11 V (>= 1.5x at 70 C); drop <= 0.2 V. New footprint `ASELGATE_4021:Fuse_PTC_1206_3216Metric_JK-nSMD` (pads 1.1 x 1.9 at +-1.45: gap 1.8 / outer span 4.0, covers both land patterns; courtyard +-2.25 x +-1.2; 3D stock `Fuse_1206_3216Metric.step`). FC1 removed. Power notes 1 / 2 / 4, Contents / TOP LEVEL texts updated (VIN 10.45-14.65 V incl. F1 drop).
- **TP4-TP9, TP12 removed** (nets kept); U6 1PPS now an explicit no-connect; connector note 3 / test-group text updated. Cover revision row HW-086, cover render box 4.5 mm lower (1 mm clear of the 19-row table). `bom_build.py` F1 / FC1 entries updated.

Part B placement (`pcb_build.py --noroute`): board **84.75 x 64.00 -> 84.75 x 57.10 mm** (H1/H2 at y 53.1: J1 courtyard bottom 49.06 + 0.5 + H1 courtyard r 3.49; width set by the top row J1 / J4 / J2-J3 / HW-061 channel / U3 / J6, unchanged). Unchanged: J1, J2/J3/J4 + outlines/keep-outs, U3 + antenna keep-out, J6, U6/J7 RF chain + NO_B areas, buck, U2, REQ-21 parts + labels, CHASSIS ring (follows the new edge), 4 x M3 corners. Moved: F1 (16.0, 41.5) below the J4 outline next to J1; test group TP1/TP2/TP3/TP10/TP11 one row y 45.6 pitch 4.5 (labels VIN/3V3/GND/TX0/RX0); LEDs D5 GPS / D6 RADIO / D4 PWR + R3/R4/R1 one row along the bottom-left edge (y 51.6, x 21.0 / 29.5 / 36.8), inverse labels + DEBUG on the label line; R6 (14.05, 51.5) right of H1; J5 bottom edge x 47.0; logo / yATOLYE / board code / date / signature block 4.5 mm up (above J5); SW1/SW2 3 mm up (y 48.0). Silk: H1 ref right of the J1 silk end, J1 ref 90 deg under RADIO DB15, F1 ref right of F1, GPS remove label x 60.65 (HW084-D1 fixed; line 1 0.02 mm up, float rounding), date 2026-12-14. Fixed copper of the bottom strip (F1 / TP / LED column / old J5 lanes) deleted from `pcb_build.py` ROUTES / VIAS; to be redefined at routing.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (base ce89807) | ERC `--severity-all` 0 / 0; kicadxml netlist old vs new: removed only FC1, TP4-TP9, TP12; changed only F1 fields / footprint / value; only net change Net-(U6-1PPS) -> unconnected-(U6-1PPS-Pad4); 105 nets. `pcb drc --schematic-parity --severity-all`: 0 courtyard / silk / edge / text errors, 133 unconnected (unrouted, expected), 8 pth_inside_courtyard (excluded, J3 in J2), parity only M1/M2/M3/W1 (BOM-only). Images `placement_top.png`, `3D_top.png`, `3D_iso.png` | Placement ready for the user check; routing after the user OK (LAY-35) |

Open: user placement OK; routing (bottom-strip fixed copper, VIN_RAW J1.2 -> F1 -> D1, RS232 port-2 lanes to J5, LED / TP feeds); cover 3D render still shows the 84.75 x 64 board (update after routing); `drawings.py` assembly-drawing text still mentions FC1 (release stage); old holder footprint / models left unused in the project library.

## HW-087 Designer: R03 routing of the HW-086 placement (84.75 x 57.10 mm), cover render (not committed)

Scope: route the user-approved HW-086 placement (uncommitted, base ce89807) with the HW-079 method; no part moved. Work files / images `E:\Tools\work\ASELGATE_4021\hw087\` (pre-HW-087 board / pro / dru / prl / pcb_build.py / cover in `before\`).

Method (LAY-14 hybrid): `PRE_FR=1 pcb_build.py` (placement, rules, fixed copper, grid-router USB / VBUS / GND escapes, NO_B rule areas) -> Specctra DSN (all copper locked, net classes from the .kicad_pro, `via_at_smd off`, via keep-out over every SMD pad except U3 EPAD) -> Freerouting 2.6.0 (`-mp 40 -inc GND,Chassis`) -> SES merged at net-class width (FR copper on RF / USB / VBUS / VIN dropped) -> 2nd Freerouting pass for GPS_TX / GPS_RX only with an added B.Cu keep-out over the buck block (x 22.5..37.6 / y 11..30; the 1st pass ran GPS_TX diagonally on B.Cu under U1 / L1 / C3-C5) -> `finish.py` (= pcb_build tail: stitching + Wi-Fi/GNSS coexistence vias, islands, fragments, GND joins) -> board-only edits.

New fixed copper in `pcb_build.py` (ROUTES / VIAS): VIN_RAW J1.2 -> J1 pin-row channel x 9.5 -> F1.1 (VIN_RAW class 0.6); VIN_F F1.2 -> y 41.5 -> 45 deg into D1.2 (VIN class 0.8); TP1 VIN branch from the D1.1 -> C1 link down x 44.65 east of D1, west at y 43.2 into TP1 (0.8, F.Cu); +3V3 B.Cu drop x 21.15 from the y 38.9 line under VIN_F / TP1 line to TP2, from TP2 west / down x 15.8 and along y 53.75 below the LED row into R3.1 / R4.1 / R1.1 (0.6); RS232_TX2 / RX2 F.Cu down x 28.0 / 28.65 to vias north of VIN_F, then B.Cu 45 deg into J5.1 / J5.2 (one VIN_F crossing is unavoidable: U2 sits inside the VIN_RAW - F1 - VIN_F - D1 - VIN chain); R6.2 GND stub + via. LED cathodes (GPS_TX / ESP_RX) and TP10 / TP11 (U3 TXD0 / RXD0) by Freerouting.

Board-only edits (not reproduced by the generator; the .kicad_pcb is the routing source as in R02 / HW-079): FR copper (pass 1 all open nets, pass 2 GPS_TX / GPS_RX); +3V3 east-branch end trimmed from x 54.75 to the FR junction x 52.461 (y 29.55); ESP_TX lane end trimmed to the FR via (39.268, 7.9) and the via snapped 0.055 mm onto the lane (FR micro-jog removed); USB_D- 0.13 mm grid-router stub removed. All other pre-FR copper is in the final board unchanged (check: 677 items, missing only these 3 + 1 GND via removed by the fragment step).

| Item | Result |
| :--- | :--- |
| DRC `kicad-cli pcb drc --schematic-parity --severity-all` | 0 errors, **0 unconnected**; only documented items: 8 pth_inside_courtyard (J3 in J2, excluded, HW-010), 4 parity M1 / M2 / M3 / W1 (BOM-only) |
| Via-in-pad check | PASS (U3.49 EPAD only) |
| GND | 1 connected component; 18 pour pieces, all >= 2 vias (X-09); 264 vias (139 GND, 49 CHASSIS, 76 signal / power) |
| B.Cu signal | **664.5 mm** total (HW-079: 697); top: GPS_TX 110.1, TXD0 59.3, ESP_TX2 57.9, GPS_RX 56.6, ESP_BOOT 55.2, +3V3 53.6, ESP_RX 48.8, ESP_EN 33.2, RXD0 29.4, ESP_TX 26.4, RS232_RX2 26.3, ESP_RX2 26.2, RS232_TX2 24.7 mm; **0 mm in the NO_B areas** (U6 + 0.25, RF line / J7 strip + fence, U3 top row, U3 centre); buck block B.Cu signal-free (except the fixed CB / EN / +3V3 hops); U3 antenna keep-out copper-free F + B |
| REQ-21 | U3/U6-side stubs: R26 2.16, R27 3.35, R28 2.41, R29 2.26, R30 3.00, R31 3.80, R32 2.64, R33 5.15 mm (incl. R22), R12 IO2 4.39 mm, no vias; +3V3_ESP only via R25, +3V3_GNSS only via FB1 (fixed copper unchanged) |
| USB pair (unchanged fixed copper) | D+ 17.1 mm / 4 vias (USB_D+ 10.0 + USB_ESD_D+ 5.3 + ESP_D+ 1.8), D- 19.7 mm / 4 vias (8.8 + 8.8 + 2.1), 0.3 mm, FS 12 Mbit/s |
| Widths | constant per class; only the documented necks (CC1 0.15 at J6, +3V3_ESP 0.3 J2 gap, CHASSIS ring necks 0.5 / 0.6 / 0.9, R01 U2 fan-out +3V3 / GND 0.3, VIN 0.5 at U1.5). F1: VIN_RAW 0.6 (class), VIN_F 0.8 (VIN class) |
| Silk | no silk on pads / overlaps (DRC); +3V3 LED feed runs under the inverse GPS / RADIO / PWR labels (silk over copper only) |
| Schematic | cover render `Review/R03/ASELGATE_4021-R03_PCB-3D-cover.png` = this board; revision row HW-087, render box -3.5 mm (row 20, 1 mm clear of the table); cover spliced into `cover.kicad_sch` keeping the existing item UUIDs (114 of 119 items), other sheets untouched; ERC `--severity-all` 0 / 0; `drawings.py` FC1 / fuse-holder mentions removed |

Deviations HW-079 (accepted 2026-12-13), status: (1) +3V3_ESP 0.3 mm J2-gap neck - unchanged, valid; (2) C18 / C19 between the J2 / J3 rows, ~11 mm to U3.3 - unchanged, valid; (3) C20 east of J2 - unchanged, valid (ESP_EN now FR-routed directly, the HW-079 re-tie edit no longer needed); (4) USB D+ / D- 4 vias each, 17.1 / 19.7 mm - unchanged, valid; (5) B.Cu signal outside the NO_B areas - now 664.5 mm (less), valid.
New items for user acceptance: (6) RS232 port 2 to J5 on B.Cu (TX2 24.7 / RX2 26.3 mm, 1 via each) under VIN_F and the bottom strip; (7) +3V3 TP2 / LED feed: 5.3 mm B.Cu hop under VIN_F + TP1 line; (8) GPS_TX 168.8 mm / 6 vias (110 mm B.Cu, 9600 baud UART; HW-079 128 mm) and two long B.Cu runs across the middle (ESP_RX / GPS_TX at y ~32.3 / 36.5, x 21-60) - the B.Cu GND plane is cut into strips there, tied by stitching vias; (9) VIN_RAW stays at its own class width 0.6 (J1 pin-row channel: 0.32 mm to the pads), VIN_F 0.8.

Images: `routed_both.png`, `routed_top_FCu.png`, `routed_bottom_BCu.png`, `3D_top.png`, `3D_iso.png`, `cover_render.png`.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (base ce89807 + HW-086, not committed) | DRC / via-in-pad / X-09 / B.Cu / width / REQ-21 scripts above, ERC 0/0 | Routed, ready for the user check and the independent PCB review |

## HW-088 Reviewer 1 of 2 (independent, depth High): R03 schematic delta ce89807..9a73716 + full PCB review at 9a73716

Work files `E:\Tools\work\ASELGATE_4021\rev_r03c_a\` (KiCad 10.0 kicad-cli / pcbnew python, `git archive ce89807` in `old\`, scripts `scripts\a1..a5.py`, renders `top.png` / `bot.png`). Not coordinated with Reviewer 2. Datasheets read from `hw086\ds\` (Jinrui JK-nSMD050-30 p1/p2, BHFUSE BSMD1206 text).

| Check | Evidence | Result |
| :--- | :--- | :--- |
| ERC `--severity-all` | `erc.rpt`: 0 violations | PASS |
| Netlist ce89807 vs 9a73716 (kicadxml) | removed only FC1, TP4-TP9, TP12; changed only F1 (value / footprint / fields); only net change Net-(U6-1PPS) -> unconnected-(U6-1PPS-Pad4) (old net = U6.4 + TP only, no other consumer); all other 104 nets identical node sets | PASS |
| F1 PTC electrical | Jinrui: Vmax 30 V, Imax 100 A, Ihold 0.50 / Itrip 1.00 A @ 25 C, R1max 1.00 ohm, -40..85 C. Input <= 15 V, PTC upstream of D1 (series Schottky blocks reverse) and D2 SMAJ18A (VBR >= 20 V): post-trip PTC voltage <= supply, < 30 V for any input up to 30 V. Load 0.5 A x 3.3 V / 0.8 / 10.45 V = 0.20 A; drop <= 0.2 V at R1max. BHFUSE derating 0.35 A @ 60 C / 0.31 @ 70 C / 0.25 @ 85 C | PASS (see D-1, D-2) |
| F1 land pattern | footprint pads 1.1 x 1.9 at +-1.45 (gap 1.8, span 4.0); Jinrui body A 3.0-3.5 / B 1.5-1.8, pads 1.0 x 1.9 gap 2.0; BHFUSE 1.0 x 1.8 gap 1.8: covers both, terminals D >= 0.15 land on pads | PASS |
| Variant / DNP flags | schematic base (direct `dnp` props): R20, C25, C26, R21 DNP (+ M1 / M2 BOM-only) = PCB DNP flags exactly; H1-H4 / TP / LOGO excluded from BOM + POS on the board | PASS |
| DRC `--schematic-parity --severity-all` (`drc.json`) | 0 unconnected; 8 pth_inside_courtyard J3-in-J2 (excluded, HW-010); 4 parity missing_footprint M1 / M2 / M3 / W1 (BOM-only) | PASS |
| RF / USB fixed copper vs ce89807 | GNSS_RF_IN, VCC_RF, fence: identical; USB D+/D-: same geometry (segment split / 0.04 mm end snap only); +3V3_GNSS feed re-routed (new strip), +3V3_ESP end re-shaped | PASS |
| NO_B areas / antenna | 4 B.Cu track-keepout rule areas (U6 + 0.25, RF / J7 strip, U3 top row, U3 centre) enforced by DRC, 0 hits; U3 footprint keep-out F+B (tracks / vias / pour / pads) 0 hits, top + bottom render copper-free | PASS |
| Buck block B.Cu | only fixed +3V3 / VIN / CB hops (documented) + GPS_TX 4.6 mm at the block's north edge (y 7.2-10.6, x 26.8-31.9, outside U1 / L1 / SW) | PASS |
| Input chain | VIN_RAW J1.2 -> x 4.25 pin-row channel -> F1.1, 0.6 mm (accepted dev. 9); VIN_F F1.2 -> D1.2 0.8 mm; F1 pads on tracks only (no pour thermal mass -> datasheet-like trip behaviour) | PASS |
| CHASSIS | only footprints with CHASSIS_GND pads: J1 (shell), H1-H4, R6; R6 the only part with GND + CHASSIS_GND; ring continuous with documented necks / J7 gap / antenna gap | PASS |
| REQ-21 | U3_IO3/4/5/6/7/10 2.16 / 3.35 / 2.41 / 2.26 / 3.00 / 3.80 mm, U6_TXD 2.64, U6_RXD 5.15 mm, 0 vias; netlist: +3V3_ESP only via R25, +3V3_GNSS only via FB1, U3 / U6 signal nets reach shared nets only through R26-R31 / R32-R33 (ESP_D+/- go to J6 only) | PASS |
| GND pour (X-09) | F.Cu 13 / B.Cu 5 pieces, each >= 2 GND vias; GND one net, DRC 0 unconnected. Max distance from any pour point to a GND via / PTH: B.Cu strip (54.2, 29.5) 10.1 mm, (40.1, 16.0) 9.3 mm, (58.0, 12.8) 8.4 mm; F/B bottom edge (32.5, 54.3) 12.6 mm | PASS (D-3) |
| Edge distances (PCB-24) | min courtyard-to-edge: J1 / J2 / J6 / J7 / U3 / H1-H4 / J5 (exempt by design); next C13 / D8 3.06, R1 / R3 / R4 3.94, D4-D6 3.98 mm | PASS |
| Silk / 3D (render) | yATÖLYE present; REMOVE FOR MODULE ESP: R25-R31 / GPS: FB1 R32 R33; inverse GPS / RADIO / PWR / DEBUG; TP labels VIN 3V3 GND TX0 RX0; refs readable; silk DRC 0; every placed part has a 3D model (F1 stock Fuse_1206) | PASS |
| JLC DFM | min track 0.2 / clr 0.2 / via 0.6 / drill 0.3 / annular 0.15 / edge 0.3 / silk 1.0 x 0.15 (board setup + DRC) | PASS |

Findings:
- **D-1 MINOR (doc):** F1 `Notes` field and power note 1 quote "Ihold derated 0.35 A @ 60 C / 0.31 A @ 70 C" for the primary part, but those numbers are the BHFUSE alternate's table; the Jinrui JK-nSMD050-30 datasheet has no derating data. Expected fix: say "derating per BSMD1206 (alt); Jinrui typical, not specified" or bring-up check of F1 temperature / no trip at 70 C ambient if relevant.
- **D-2 MINOR (doc):** power note 1 "trips >= 1.0 A (radio DB15-2 limit 1 A)": Itrip 1.0 A is the 25 C value with a slow trip (only 8 A <= 0.1 s specified); at cold or near 1 A the PTC can take seconds-minutes and will not enforce the radio's 1 A limit like the old 500 mA fast glass fuse. Expected fix: reword the note (protection against hard faults, not a 1 A limiter) or confirm with the user.
- **D-3 MINOR (Wi-Fi coexistence, accepted dev. 8):** B.Cu GND strips cut by GPS_TX / ESP_RX are stitched, but strip tips stay 8-10 mm from the nearest GND via near U3 / the SuperMini area ((58.0, 12.8) under U3's left edge, (54.2, 29.5), (40.1, 16.0)); > lambda/10 at 2.4 GHz (~6 mm in FR-4). Suggest 1 GND via at each tip (and one on the bottom edge near (32.5, 54)). Not a blocker; bench Wi-Fi / GNSS check covers it.
- **D-4 MINOR (release tooling):** `Hardware/tools/drawings.py` line 147 `NOT_PLACED` still lists TP4-TP9 and not TP10 / TP11 (board: TP10 / TP11 excluded from POS). Fix before the release stage.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Schematic review (delta) | R03 9a73716 | ERC 0, netlist diff only as expected, PTC datasheets, fields; D-1 / D-2 MINOR | **PASS** |
| PCB review (full) | R03 9a73716 | DRC parity 0 / 0 unconnected (documented items only), RF / NO_B / antenna / buck / CHASSIS / REQ-21 / X-09 / edge / silk / DFM scripts + renders; D-3 / D-4 MINOR | **PASS** |

## HW-089 Reviewer 2 of 2 (independent, depth High): R03 schematic delta ce89807..9a73716 + full PCB review at 9a73716

Work files `E:\Tools\work\ASELGATE_4021\rev_r03c_b\` (drc.json, erc.json, old/new netlists, a1..a15.py scripts, top.png, bot.png). No design file changed.

Schematic delta: ERC `--severity-all` 0; kicadxml netlist ce89807 vs 9a73716: removed only FC1, TP4-TP9, TP12; changed only F1 (value / footprint / fields); only net change Net-(U6-1PPS) -> unconnected-(U6-1PPS-Pad4); 105 nets. PTC chain J1.2 -> F1 -> D1 (SS34 reverse diode) -> VIN with C1, D2 SMAJ18A: F1 sits upstream of the TVS; with reverse polarity D1 blocks, so F1 sees no reverse voltage; Vmax 30 V (Jinrui and BHFUSE sheets) > 15 V supply; at an over-voltage the TVS clamps near 20-29 V, still < 30 V. Load <= 0.2 A at 11 V; BHFUSE derating table verified in the PDF (0.35 A @ 60 C, 0.31 A @ 70 C, 0.25 A @ 85 C), drop <= 0.2 V (R1max 1.0 ohm). Footprint pads 1.1 x 1.9 at +-1.45 (gap 1.8, outer 2.0) vs Jinrui p.3 pad layout 1.0 x 1.9 gap 2.0 +-0.1 and BHFUSE 1.0 x 1.8 gap 1.8: inside the tolerance of both. DNP flags schematic = PCB (C25, C26, R20, R21; M1/M2 BOM-only).

PCB: DRC `--schematic-parity --severity-all`: 0 errors, 0 unconnected, 0 warnings (no isolated copper / dangling / sliver); only 8 pth_inside_courtyard (J3 in J2, excluded) and 4 parity M1/M2/M3/W1. Board 84.75 x 57.10 mm. RF line, fence vias, USB-C CC, buck fixed copper unchanged vs ce89807 (track-set compare). NO_B areas: 0 non-GND B.Cu tracks / vias. Buck block B.Cu: only the documented +3V3 / VIN / CB hops. GND: 13 F.Cu + 5 B.Cu pour pieces, every piece >= 2 GND vias (smallest strips: B.Cu 18 / 71 / 89 mm2 with 2 vias each). CHASSIS: ring 1.5 mm, 0.30 mm from the edge, only J1 and R6 carry both nets, single R6 bond. REQ-21: +3V3_ESP only via R25, +3V3_GNSS only via FB1, no vias on the isolation stubs (2.2-5.2 mm), U6 side no vias. Input chain widths 0.6 (VIN_RAW 24 mm) / 0.8 (VIN_F 27 mm), F1 pads connected only to its two tracks. Silk: all text >= 1.0 / 0.15, yATOLYE spelled correctly, REMOVE lists, inverse LED labels, refs readable in the 3D render; DRC no silk on pads.

Findings:

| ID | Severity | Location | Finding |
| :--- | :--- | :--- | :--- |
| HW089-01 | MINOR | F1 BOM Notes / README | The derating numbers (0.35 A @ 60 C) come from the alternate BHFUSE sheet; the primary Jinrui JK-nSMD050-30 sheet has no derating table (25 C only). Notes read as if valid for the primary part. Fix: add "(BHFUSE table; Jinrui: no data, typical PPTC about 0.65 x at 60 C)" or choose C883126 as primary. Margin still ok (load 0.2 A vs 0.5 A). |
| HW089-02 | Manager decision: redundant U4.2 GND via (173.35, 121.6) DELETED (moving it south would break the 0.2 mm clearance to the CC1 track). U4.2 stays tied by the escape via (173.35, 119.75) + stub; no track ended at the removed via (no dead stub); zones refilled, fill areas unchanged, DRC 0 / 0 | Done |
| HW089-03 | MINOR (info) | Net-(U3-IO8) | R11 - U3.22 pull-up net is routed 14.4 mm F.Cu + 14.5 mm B.Cu with 4 vias (autorouter detour, strap line, no function impact). Optional clean-up only. |

No BLOCKER or MAJOR.

| Stage | Revision | Result |
| :--- | :--- | :--- |
| Schematic delta (Reviewer 2) | 9a73716 | PASS |
| PCB full (Reviewer 2) | 9a73716 | PASS (3 MINOR) |

## HW-090 Designer: R03 minor fixes after HW-088 / HW-089 (working tree on 9a73716, not committed)

Work files `E:\Tools\work\ASELGATE_4021\hw090\` (scripts, DRC / ERC reports, via closeups in `img\`). Small fixes only, no part moved, no track changed.

| Item | Change | Result |
| :--- | :--- | :--- |
| D-1 / HW089-01 | F1 `Notes` (schematic power.kicad_sch, PCB footprint field, build.py) and power note 1: derating 0.35 A @ 60 C / 0.31 A @ 70 C / 0.25 A @ 85 C stated as coming from the alternate BHFUSE BSMD1206-050-30V (C883126) datasheet; Jinrui gives 25 C data only | Done |
| D-2 | Power note 1 (power.kicad_sch + build.py) reworded: Itrip 1.0 A @ 25 C is not a fast trip (seconds-minutes near 1 A, <= 0.1 s only at 8 A), protects board / cable against shorts, radio 1 A limit relies on the radio's own protection; same text appended to Project-README REQ-23 (requirement not rewritten) | Done |
| D-3 | 3 GND stitching vias 0.6 / 0.3 (both pours, tented), board coordinates: (32.5, 54.2) bottom edge, (46.2, 31.0) and (42.1, 9.6). Tip distance to nearest GND via: bottom edge 12.6 -> 0.1 mm; (54.2, 29.5) 10.1 -> 8.1 mm; (40.1, 16.0) 9.3 -> 6.7 mm. Tips (58.0, 12.8) not stitched: no legal site | PARTIAL, see below (Manager: keep all 3 vias, (58.0, 12.8) stays as is) |
| HW089-02 | U4.2 via (173.35, 121.6) NOT moved: the CC1 track (173.35..174.6, 122.25, 0.3 wide) is 0.2 mm south of the via, so any southward move violates the 0.2 mm clearance; the escape via (173.35, 119.75) + stub already ties U4.2 to GND. Option: delete the redundant via (needs a Manager decision) | NOT DONE |
| D-4 | `Hardware/tools/drawings.py` NOT_PLACED = TP1-TP3, TP10, TP11, H1-H4, LOGO1 (= board exclude-from-pos set). No other release script lists TP4-TP12 / FC1 (footprints.py holds only the unused library fuse-holder footprint text) | Done |

D-3 limits: a stitching via needs GND pour on both layers around it (tented, through pour). Near (54.2, 29.5), (40.1, 16.0) and (58.0, 12.8) F.Cu carries no GND pour (signal tracks / J2 and U3 keep-outs / VBUS), the J2 antenna keep-out forbids vias north of y 29.0; the only legal sites in the same B.Cu piece are 6.7-8.1 mm away (best effort vias above) or, for (58.0, 12.8), 10 mm away (not placed; a via at (61.4, 11.2) is in a different B.Cu piece and would not help). Closing these tips to <= 5 mm needs a track / part move (out of HW-090 scope). Bench Wi-Fi / GNSS check stays the acceptance.

Checks: `kicad-cli pcb drc --schematic-parity --severity-all` 0 errors, 0 unconnected, 0 warnings other than 8 pth_inside_courtyard J3-in-J2 (excluded) and 4 parity missing_footprint M1 / M2 / M3 / W1 (BOM-only); ERC `--severity-all` 0; kicadxml netlist 9a73716 vs working tree identical except the F1 Notes field; zone fill areas unchanged by the new vias (GND F.Cu 13 pieces, B.Cu 5 pieces); PCB diff = 3 vias added, U4.2 via (173.35, 121.6) removed, F1 Notes field. The new vias are board-only (the R03 routed copper is not generator-owned), pcb_build.py unchanged.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer check | R03 working tree (9a73716 + HW-090, not committed) | DRC / ERC / netlist above | Minor fixes applied, D-3 partial (accepted by Manager), HW089-02 done |

## HW-091 Reviewer 1 of 2 (independent, depth High): R03 delta review 9a73716..740fc66 (HW-090)

Work files `E:\Tools\work\ASELGATE_4021\rev_d090_a\` (DRC / ERC json, netlists, pcbnew scripts in `scr\`). No design file changed.

| Check | Evidence | Result |
| :--- | :--- | :--- |
| Scope | `git diff 9a73716..740fc66 -- Hardware`: PCB = 3 GND vias added, via (173.35, 121.6) removed, F1 Notes field; power.kicad_sch = power note 1 + F1 Notes; build.py = same texts; drawings.py = NOT_PLACED only. Nothing else | PASS |
| ERC / netlist | ERC `--severity-all` 0; kicadxml netlist 9a73716 vs 740fc66: only F1 Notes field differs (plus source / date) | PASS |
| DRC | `pcb drc --schematic-parity --severity-all`: 0 unconnected; only 8 pth_inside_courtyard (J3 in J2, excluded) + 4 parity M1/M2/M3/W1 (BOM-only); identical to the 9a73716 run; same result with `--refill-zones` | PASS |
| New vias | (132.5, 154.2), (146.2, 131.0), (142.1, 109.6) sheet = (32.5, 54.2), (46.2, 31.0), (42.1, 9.6) board: net GND, 0.6 / 0.3, tenting = board default (tented both sides); each inside the GND fill on F.Cu and B.Cu; fill re-computed = stored fill (GND F.Cu 13 pieces 2101.7 mm2, B.Cu 5 pieces 2979.9 mm2). Nearest other-net copper 0.80 mm (CHASSIS ring), 0.41 mm (+3V3 F.Cu), 0.50 mm (GPS_RX B.Cu) / 0.52 mm (C11.1). No pad overlap. Not in any rule area: J2 ESP32_ANT_KEEPOUT ends at y 29.0 (via at 31.0, edge 1.7 mm clear), U3 antenna keep-out, NO_B_SIGNAL_0..3 (x >= 59.4) and corner areas all clear. (142.1, 109.6) lies under the J2 SuperMini socket outline (11 GND vias already there, tented, socketed module) | PASS |
| U4.2 | via (173.35, 121.6) removed; U4.2 (GND) still tied by the 0.5 mm F.Cu stub to GND via (173.35, 119.75) + the F.Cu pour; DRC 0 unconnected | PASS |
| drawings.py | NOT_PLACED = {TP1, TP2, TP3, TP10, TP11, H1-H4, LOGO1} = board exclude-from-pos set exactly; board TPs are TP1-TP3, TP10, TP11 | PASS |
| Note wording | Power note 1 / README REQ-23: source of the derating (BHFUSE alternate) and slow trip near 1 A stated correctly; trip <= 0.1 s @ 8 A matches the datasheet value recorded in HW-087/088 | PASS, see HW091-01 |

Findings:
- **HW091-01 (Minor, documentation)** F1 `Notes` field (power.kicad_sch, PCB F1 footprint, build.py): "0.35 A @ 60 C / 0.31 A @ 70 C / 0.25 A @ 85 C (>= 1.5x load)". 0.25 A is only 1.25x the 0.2 A load, so ">= 1.5x" is not true for the 85 C point. Function unaffected (0.25 A > 0.2 A, no nuisance trip; temperature range still TBD in Project-README). Fix: "(>= 1.5x load up to 70 C, 1.25x at 85 C)" or move the 85 C figure out of the bracket; may be done at the next design change.

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Review 1 of 2 (delta) | R03 740fc66 | Schematic delta: ERC / netlist / text above | **PASS** (HW091-01 Minor, non-blocking) |
| Review 1 of 2 (delta) | R03 740fc66 | PCB delta: DRC / via / fill / U4.2 / NOT_PLACED above | **PASS** |

## HW-092 Reviewer 2 of 2 (independent, depth High): R03 delta review 9a73716..740fc66 (HW-090)

Work files `E:\Tools\work\ASELGATE_4021\rev_d090_b\` (drc.json, erc.json, old.xml / new.xml, chk.py). No design file changed.

Diff scope (git diff 9a73716..740fc66 -- Hardware): PCB = F1 Notes field, 3 vias added (sheet coords 132.5/154.2, 146.2/131.0, 142.1/109.6 = board 32.5/54.2, 46.2/31.0, 42.1/9.6), U4.2 via (173.35, 121.6) removed; power.kicad_sch = note 1 + F1 Notes; drawings.py NOT_PLACED; build.py note text. Nothing else.

Checks: ERC `--severity-all` 0. DRC `--schematic-parity --severity-all` 0 unconnected; only 8 pth_inside_courtyard (J3 in J2, excluded) and 4 parity missing_footprint (M1/M2/M3/W1). kicadxml netlist old vs new: only the F1 Notes field differs. New vias: net GND, 0.6 / 0.3, board tenting default front+back yes, each inside GND fill on F.Cu and B.Cu; not inside any rule area (keep-out / NO_B / antenna); nearest non-GND copper after via edge 0.41 mm (+3V3), 0.5 mm (C11.1), 0.8 mm (CHASSIS_GND), all >= 0.2 mm. U4.2 pad net GND, escape via (173.35, 119.75) still present, DRC 0 unconnected. exclude-from-pos set on board = H1-H4, LOGO1, TP1, TP2, TP3, TP10, TP11 = drawings.py NOT_PLACED.

Notes wording: derating figures attributed to the BHFUSE sheet, Jinrui 25 C only; trip behaviour statement and radio-protection caveat technically correct.

| ID | Severity | Location | Finding |
| :--- | :--- | :--- | :--- |
| HW092-01 | MINOR | F1 Notes (sch + PCB) | "(>= 1.5x load)" now follows the list incl. 0.25 A @ 85 C, which is only 1.25x the 0.2 A load (0.35 / 0.31 A give 1.75x / 1.55x). Wording only; 85 C is outside the 70 C design ambient. Suggest "(>= 1.5x load up to 70 C)". |

No BLOCKER or MAJOR.

| Stage | Revision | Result |
| :--- | :--- | :--- |
| Schematic delta (Reviewer 2) | 740fc66 | PASS |
| PCB delta (Reviewer 2) | 740fc66 | PASS |

## HW-093 Designer: J6 USB-C shell on CHASSIS_GND, ring under J6 on F.Cu; F1 note wording (HW091-01 / HW092-01); silk under fitted socket bodies

R03 working tree on base 740fc66, not committed. Work files `E:\Tools\work\ASELGATE_4021\hw093\` (scripts in `scr\`, drc.json, erc.json, old.xml / new.xml, images).

| Item | Change |
| :--- | :--- |
| Schematic (user 2026-12-14) | esp32.kicad_sch: J6 SH -> CHASSIS_GND power symbol (#PWR83, direct edit: SH->GND wire and 2 junctions removed, zero-length wire re-used, no other UUID touched); J6 Notes and ESP32 note 4 updated. A1/A12/B1/B12 USB GND, U4 USBLC6 and D8 TVS stay on GND (nothing in the USB path used the shell as GND). connector.kicad_sch note 1: J6 shell added, R6 = only bond. build.py mirrors it |
| F1 note (HW091-01 / HW092-01) | "(>= 1.5x load)" -> "(>= 1.5x load up to 70 C, 1.25x at 85 C)" in power.kicad_sch, PCB F1 field, build.py |
| Ring under J6 | F.Cu + B.Cu 1.5 mm ring (88.95, 12.5..25.35 generator coords), F.Mask / B.Mask open; 3 CHASSIS vias 1.3/0.8 at y 15.71 / 18.93 / 22.14 (3.2 mm pitch); HW-060 B.Cu 0.6 mm neck, rule area RING_NECK_J6 and its DRU rule removed |
| J6 shell tabs | SH pads = CHASSIS_GND. Front tabs on the ring (F + B stubs 1.5 mm); top rear tab -> front tab 1.5 mm F.Cu (y 14.38); bottom rear tab -> top rear tab 0.5 mm B.Cu (x 82.75, rule area J6_SHELL_NECK, neck rule; no 1.5 mm room between the CC2 lane and the NPTH pegs) |
| Old GND shell copper | GND ties A1 / A12 -> rear tabs removed; A12/B1 GND escape re-made from the pad outer end (81.75, 15.45) -> via (81.15, 15.4), via (81.65, 14.7) + stubs removed; 5 GND vias under the shell removed; F.Cu GND fill kept out of the shell outline (rule area J6_SHELL_NO_GND): GND F.Cu fill inside the shell rectangle 0.000 mm2 (B.Cu GND stays, not touching the shell) |
| Clearance to CHASSIS 0.5 mm | IO21 B.Cu re-routed (x 84.95, 45 deg bottom leg on x+y = 108.5): 0.53 mm to the rear tabs (was 0.24 / 0.26); VBUS F.Cu vertical x 84.75 -> 84.95: 0.53 mm to the bottom rear tab (was 0.31 / 0.33) |
| DRU (documented) | "J6 shell tab to own GND pads" clearance 0.25 mm only between J6 pads when one is CHASSIS_GND (HRO land pattern: tab 0.27 mm from A1/B12, A12/B1); "J6 stock silk over the CHASSIS ring opening" silk_clearance ignored for J6 silk graphics (the stock shell-outline lines x >= 88.35 cross the open ring; fab clips; footprint left stock = no lib mismatch) |
| Silk (sockets fitted) | J4 GND/TX/RX/VCC legends 0.75 mm lower: start 0.33 mm below the 1x04 socket body (were 0.42 mm under it); J3 IO5 +0.3 mm, J2 5V -0.25 mm (now >= 0.3 mm from the socket bodies, library .kicad_mod + footprints.py too); J5 TX/RX/GND 0.25 mm up (0.33 mm from the header body, 0.45 mm to "TA2DOU - by Dogu"). J1 / J6 / J7 / SW legends already outside their bodies |
| pcb_build.py | ring segments (gap closed, no J6 neck), J6 rule areas, NECKS entry, DRU rule writer, CHASSIS shell-tab fixed copper, A12 GND stub, GND_ESC_SKIP without J6 A1/B12, J4_LEGEND +1.6, J5 name offsets. Routing re-work (IO21 / VBUS / removed vias) is board-level (the .kicad_pcb is the routing source of truth, HW-060) |

| Check | Evidence | Result |
| :--- | :--- | :--- |
| ERC `--severity-all` | 0 (build.py regenerated into a scratch dir: netlist pin-for-pin equal to the edited files) | PASS |
| Netlist kicadxml 740fc66 vs working tree | only J6.SH GND -> CHASSIS_GND; fields: F1 Notes, J6 Notes | PASS |
| DRC `--schematic-parity --severity-all` (also `--refill-zones`) | 0 errors, 0 unconnected; only the known 8 pth_inside_courtyard (J3 in J2, excluded) + 4 parity missing_footprint (M1/M2/M3/W1 BOM-only) | PASS |
| Single bond | parts with pads on both nets: R6 (bond), J1 and J6 (connector GND pins and shell on separate pins, no copper between); CHASSIS pads = H1-H4, J1.SH, J6.SH, R6.1; DRC 0 shorts; no GND fill under the J6 shell on F.Cu | PASS - R6 is the only GND-CHASSIS_GND bond |
| Images | `J6_copper_top.png`, `J6_copper_top_before.png`, `J6_copper_bottom.png`, `J6_3D_top.png`, `J6_3D_bottom.png`, `J6_3D_iso.png`, `J4_3D_top.png`, `J4_3D_tilt.png`, `J2J3_3D_top.png`, `J2J3_3D_tilt.png`, `J5_3D_top.png`, `sch_j6_shield.png`, `sch_conn_notes.png` | done |

Notes: with a USB cable plugged the host / cable may tie shield and GND externally (normal USB practice, outside this board). Physically the receptacle shell still lies over masked VBUS / D+ tracks on F.Cu (unchanged from R02). Needs a new schematic + PCB delta review (depth High: 2 Reviewers) before commit / G1.

## HW-095 Reviewer 2 of 2 (independent, depth High): R03 delta review 740fc66..c1650ed (HW-093, J6 shell on CHASSIS_GND)

Work files `E:\Tools\work\ASELGATE_4021\rev_d093_b\` (git archive of both revisions, scripts a-e.py, drc/erc json, renders). Id chosen as HW-095 to leave HW-094 to Reviewer 1 (parallel).

| Check | Evidence | Result |
| :--- | :--- | :--- |
| ERC `--severity-all` c1650ed | 0 violations (740fc66: 0) | PASS |
| DRC `--schematic-parity --severity-all`, also `--refill-zones` | both: 0 clearance/short errors, 0 unconnected; only 8 pth_inside_courtyard (J3 in J2, known) + 4 parity missing_footprint (M1/M2/M3/W1 BOM-only); identical to 740fc66 | PASS |
| Netlist (kicadxml) diff | only J6.SH moved GND -> CHASSIS_GND; F1 and J6 Notes text | PASS |
| Single bond | pcbnew: no pour/via/track joins GND and CHASSIS_GND (DRC 0 shorts); R6 pads CHASSIS_GND / GND; J6 SH all 4 = CHASSIS_GND, A1/A12/B1/B12 = GND | PASS |
| USB GND return | A12/B1: track to via (175.9,115.4) + big F.Cu GND fill (194 mm2); A1/B12: F.Cu GND fill piece 16.6 mm2 with vias (173.75,123.65) and (175.3,125.6); U4.2 via (173.35,119.75) and D8.2 via (179.9,126.4) unchanged; D+/D-/CC/VBUS tracks unchanged apart from VBUS re-route | PASS |
| Track/via diff 740fc66..c1650ed | removed: old shell GND tracks, 6 GND vias, B.Cu 0.6 neck, old IO21 / VBUS segments; added: CHASSIS F/B ring segments, 3 CHASSIS vias, A12 GND stub, re-routed IO21 / VBUS. Footprints: no moves, only J6 SH nets | PASS |
| DRU exception 1 (shell tab to own GND pads, 0.25) | re-ran with 0.5 mm: exactly 4 errors (SH tab vs A1, B12, A12, B1, all 0.27 mm, HRO land pattern); no other pad pair affected | narrow, justified |
| DRU exception 2 (J6 stock silk, ignore) | with it set to warning: +4 silk_over_copper and +3 silk_overlap (stock shell-outline lines over open-mask ring / CHASSIS tracks); remaining silk warnings identical to 740fc66 | justified (fab clips) but applies to all J6 F.Silk graphics (see M-1) |
| Ring / mask | top render: ring continuous under J6 on F.Cu, open mask; B.Cu ring + 0.5 mm neck x 177.5 between rear tabs; 3 vias 1.3/0.8 | PASS |
| Silk legends | top render: J4 GND/TX/RX/VCC below socket body, J2/J3 IO5/USB/5V, J5 TX/RX/GND readable and clear of bodies | PASS |
| Other changes | git diff: only tools, README, workflow-state, REVIEW_LOG, .kicad_mod x2 (silk only) besides the above | PASS |

Findings
- HW093-R2-M1 (minor): "J6 stock silk over the CHASSIS ring opening" ignores silk_clearance for every J6 F.Silkscreen graphic, not only the ring crossing. Acceptable now (only stock shell lines); could be scoped by area. No action required.
- HW093-R2-I1 (info): J6 shell ESD / shield current now reaches GND only through R6 (0R, next to J1, board far end); no TVS shell-to-GND. Consequence of the user decision; note for bench ESD test, and that a plugged cable may tie shield and GND externally.
- HW093-R2-I2 (info): A1/B12 GND relies on a 16.6 mm2 F.Cu fill piece with 2 vias (3-4 mm away) after the shell-side vias were removed; adequate for USB 2.0 FS / 5 V 0.5 A.

Verdict at c1650ed: schematic delta PASS; PCB delta PASS. 0 blocker, 0 major, 1 minor, 2 info.

## HW-094 Reviewer 1 of 2 (independent, depth High): R03 delta review 740fc66..c1650ed (HW-093, J6 shell on CHASSIS_GND)

Work files `E:\Tools\work\ASELGATE_4021\rev_d093_a\` (git archive of both commits, ERC / DRC json, kicadxml netlists, pcbnew scripts in `scr\`). No design file changed.

| Check | Evidence | Result |
| :--- | :--- | :--- |
| Scope | `git diff 740fc66..c1650ed`: esp32.kicad_sch (CHASSIS_GND lib symbol + #PWR83 on J6 SH, SH->GND wire / 2 junctions removed, note 4, J6 Notes), connector / power sheet notes, .kicad_dru (2 new rules, RING_NECK_J6 rule replaced), 2 library .kicad_mod text moves, footprints.py / build.py / pcb_build.py mirrors, README, workflow-state. Board object diff (tracks / vias / zones / drawings / footprints, scripted): only J6 area copper, rule areas, ring mask, J4 / J2 / J3 / J5 legends. Nothing else | PASS |
| ERC / netlist | ERC `--severity-all` 0 (both commits). kicadxml 740fc66 vs c1650ed: only J6.SH node moved GND -> CHASSIS_GND; fields F1 Notes, J6 Notes. #PWR83 unique | PASS |
| DRC | `--schematic-parity --severity-all`: 0 unconnected, only 8 pth_inside_courtyard (excluded, J3 in J2) + 4 parity M1/M2/M3/W1 (BOM-only); identical with `--refill-zones` | PASS |
| Single bond | parts with pads on both nets: R6 (bond), J1 and J6 (separate pins only). CHASSIS pads = H1-H4, J1.SH, J6.SH, R6.1. DRC 0 shorts; min CHASSIS copper to GND fill 0.50 mm both layers; no GND fill on F.Cu in J6_SHELL_NO_GND | PASS |
| Clearances at J6 | SH tab to A1/B12/A12/B1 0.272 mm (footprint-fixed); SH to IO21 (B.Cu) 0.53, to VBUS (F.Cu) 0.53 / 0.595; B.Cu shell link x 177.5 to CC2 0.55; SH to VBUS / CC / D+- pads >= 0.6; NPTH peg holes to CHASSIS copper 0.40 / 0.43 | PASS |
| Ring / mask | F.Cu + B.Cu 1.5 mm at x 183.7, 3 new 1.3/0.8 vias (pitch 3.2), F.Mask + B.Mask openings 182.95..184.45 continuous with the existing ring openings; old 0.6 mm B.Cu neck removed | PASS |
| USB integrity | D+ / D- / CC1 / CC2 / U4 / D8 copper unchanged (scripted diff); VBUS only x 179.5 -> 179.7, IO21 only x 179.43 -> 179.7 (stacked F / B, no issue). U4.2 (2 vias) and D8.2 (3 vias) GND unchanged; A12/B1 -> 0.5 mm track to via (175.9, 115.4) + F.Cu piece with 7 vias | PASS (see HW094-01) |
| Dead copper | every GND fill piece has >= 1 via / pad; the F.Cu GND main piece is now split at J6 into 769 mm2 (58 vias) + 194.6 mm2 (7 vias), both stitched; no new islands | PASS |
| Silk | J4 legends 0.33 mm below the socket body (pin line + 1.27), J2 "5V" 0.35 mm, J3 "IO5" ~0.27 mm (bbox) from the socket body, J5 TX/RX/GND 0.33 mm above the header body and 0.45 mm below "TA2DOU - by Dogu"; DRC no silk overlap | PASS |

Findings:
- HW094-01 (minor, PCB): J6 A1/B12 GND (cable GND return for VBUS current and for the U4 / D8 ESD clamp current) now reaches GND only through the F.Cu fill piece 7 (16.6 mm2; R13.2, R14.2, A1, B12) entering the pad through a ~0.5-1.3 mm wide neck between the VBUS stub and the SH-tab clearance arc, with 2 vias 3.8 / 4.0 mm away ((175.30, 125.60), (173.75, 123.65)); before HW-093 it also had the 0.5 mm tie to the GND rear tab (stitched). Electrically adequate for USB 2.0 FS and 0.4 A; optional improvement in a later revision: one GND via closer to A1/B12 if the 0.5 mm Chassis clearance permits.
- HW094-02 (minor, DRU): rule "J6 shell tab to own GND pads" condition covers every J6 pad pair with CHASSIS_GND (also VBUS / CC / D+- pads), wider than its comment "only these pad pairs". Today only the GND pads are below 0.5 mm (others >= 0.6), so no hidden violation; expected fix: add `&& (A.NetName == 'GND' || B.NetName == 'GND')`. Same for "J6 stock silk over the CHASSIS ring opening": it ignores silk_clearance for all J6 silk graphics, not only over the ring (fab clips anyway; low risk).
- HW094-03 (info, ESD / EMC): ESD on the J6 shell now goes to the ring and the M3 holes (enclosure, if metal and earthed) and reaches board GND only through the ring + R6 at J1 (~80-110 mm of ring, tens of nH); the D+ / D- / VBUS clamp current of U4 / D8 still returns locally on GND to the cable GND pins. With a plastic enclosure a shell discharge can couple into GND at the 0.27 mm tab-to-GND-pad gap inside J6 (acts as a spark gap) or via R6. Consistent with the user decision (single bond at J1); if EMC / ESD testing shows issues, a DNP RC footprint (e.g. 1 M || 4.7 nF, 250 V) shell-to-GND next to J6 would be the usual tuning option (would be a second AC bond: user decision).

Verdict at c1650ed: schematic delta PASS; PCB delta PASS. 0 blocker, 0 major, 2 minor, 1 info.

## HW-096 Designer: R03 manufacturing outputs, variant Full-assembled (design commit c1650ed, records 1546273)

Scope: G1 (user 2026-12-14) for c1650ed, `check-export` = EXPORT READY, deliverables BOM PnP Gerber SCH ASSY FAB STEP. Exported from the committed design only (`git archive c1650ed Hardware` into `E:\Tools\work\ASELGATE_4021\hw096\Hardware`; `git diff c1650ed HEAD -- Hardware` empty); build.py / pcb_build.py not run, `Hardware/` not changed. Same tooling / format as R02 (R02rel scripts adapted in `hw096\scr\`: `bom_r03.py`, `drawings_r03.py`, `make_rows_r03.py`, `pads_r03.py`, `fpinfo.py`, `gerb_render.py`, `chk_gerber.py`). Not committed.

Outputs `Manufacturing/R03/` (16 files + `MANIFEST.sha256`): `_SCH.pdf` (8 pages, page order checked with `Hardware/tools/pdf_pages.py`: 1..8, title blocks R03 / Full-assembled), `_Gerber.zip` (F/B Cu, F/B Mask, F/B Silk (B empty), F.Paste, Edge.Cuts, PTH / NPTH Excellon mm; X2, 4.6, silk minus mask = R02 settings; F.Paste from a scratch board without the DNP footprints as in R02), `_BOM.csv/.xlsx/.pdf`, `_BOM_JLC.csv`, `_BOM_Supplier.csv/.xlsx`, `_PnP.csv/.txt/.xlsx/.pdf`, `_ASSY.pdf`, `_FAB.pdf`, `_FAB.md`, `_STEP.step`.

| Item | Evidence | Result |
| :--- | :--- | :--- |
| ERC | `kicad-cli sch erc --severity-all` on c1650ed: 0 errors, 0 warnings | PASS |
| BOM | `kicad-cli sch export bom` (default variant) -> 43 lines: 36 fitted / 80 parts (all with LCSC + MPN; F1 Jinrui JK-nSMD050-30 C720075, alt BHFUSE BSMD1206-050-30V C883126 in Alternate + Notes; FB1 Sunlord GZ1608D601TF C1002, alt C85833), 7 DNP lines: C25/C26, R20, R21, M1, M2 (optional, user-supplied) and M3 Taoglas AA.162.301111 / W1 Taoglas CAB.011 as USER-SUPPLIED BOM-only lines (DNP for PCBA, DFM-16). J1 / J6 / J7 / U6 carry "No alternate (none verified drop-in)" + candidate. `_BOM_JLC.csv` 36 lines / 80 parts | PASS |
| PnP vs BOM | `_PnP.csv` 80 rows = BOM fitted qty 80 = `kicad-cli pcb export pos` footprints without exclude-from-pos minus DNP (84 - 4); TP1-3/10/11, H1-H4, LOGO1 excluded (exclude-from-pos); C25/C26/R20/R21 absent; all Top; rotation = KiCad mod 360 | PASS |
| HW067-01 THT origin | J1-J5 Mid X/Y = pad-pattern centre instead of the pin-1 footprint origin (J1 (104.25, -128.95), J2 (152.37, -111.64), J3 (137.13, -111.64), J4 (121.66, -105.55), J5 (144.29, -153.60)); stated in `_PnP.xlsx` / `.pdf` footer and `_FAB.md`. SMD origins: pad-pattern centre = origin except J6 (pad centre -1.50 mm in x from the origin, shell tabs) and J7 (-0.76 mm, u.FL ground pads); KiCad origin kept for SMD, JLC preview check stated | FIXED (documented) |
| Gerber render | own RS-274X / Excellon rasterizer (`gerb_render.py`, 20 px/mm): F.Cu, B.Cu, top composite (Cu / mask / paste / silk / drills), bottom composite, mask + silk; board, ring, keep-outs, silk text R03 / yATÖLYE as in the design. kicad-cli has no Gerber viewer command | PASS (visual) |
| Gerber / drill checks | Edge.Cuts 100.00..184.75 x 100.00..157.10 = 84.75 x 57.10 mm, 8 arc segments (R2 corners). Drill hits = board holes per size: PTH 0.30 x 205, 0.40 x 7, 0.50 x 32, 0.60 x 4 (J6 G85 slots), 0.80 x 51, 1.00 x 23, 1.10 x 15, 3.20 x 6; NPTH 0.65 x 2. F.Paste: 269 openings, 0 fitted pad without opening, 0 opening on C25/C26/R20/R21, 0 orphan. F/B.Mask: 52 / 52 CHASSIS vias inside the ring opening | PASS |
| STEP | `kicad-cli pcb export step --no-dnp --subst-models`: top assembly = PCB + 80 parts = PnP set (no C25/C26/R20/R21, no module envelopes; J2/J3/J4 carry only the socket models) | PASS |
| ASSY / FAB | drawings from the R02 scripts, R03 frame (title block R03 / Full-assembled / yATÖLYE, drill marks off on the frame), scale 1.5:1; ASSY: pin 1 / polarity dots (U, J, D, C1), DNP parts red + X, optional M1 / M2 outlines, bilingual notes (80 parts / 36 lines, DNP list, M3 / W1 BOM-only, REQ-21 removal before plugging modules); FAB: 84.75 x 57.10, H1-H2 76.75 / H3-H1 49.10, ring OPEN MASK callout, stack-up, PTC note, drill table from the release drill files | PASS |
| check-bom / manifest | `projectctl.py check-bom` = "BOM OK."; `projectctl.py manifest` = 16 files hashed (last step); `check-export` = EXPORT READY | PASS |

Open / for the Reviewer and Manager:
- HW096-01 (info): exposed vias besides the ring stitching: 1 x 0.30 CHASSIS via inside the ring opening at the top edge (156.85, 101.05) and 1 x 0.30 GND via-in-pad in the U3 EPAD (166.15, 111.0; documented via-in-pad, U3 now fitted). Stated in FAB.md / FAB.pdf; no via filling ordered (solder wicking into the EPAD via is a small risk, JLC standard process). Manager / user decision if via-in-pad filling should be ordered.
- HW096-02 (info): rotations are KiCad (CCW, top) without a JLC offset table (as R02, HW067-09); the user checks the JLC placement preview (pin 1 / polarity per `_ASSY.pdf`), especially U1-U6, J1-J7, D1/D2/D4-D8, C1, SW1/SW2.
- HW096-03 (info): J5 MPN kept in the LCSC listing spelling "2.54-1*3PPin" (R02 MPN_FIX, schematic field "2.54-1*3P", HW067-06); prices not fetched (stated in the BOM note, as R02).

| Stage | Revision | Check / evidence | Result |
| :--- | :--- | :--- | :--- |
| Designer manufacturing export | R03 c1650ed, variant Full-assembled | check-bom BOM OK, manifest 16 files, PnP 80 = BOM 80, Gerber render + drill / paste / outline / mask scripts, STEP product list | Outputs ready for the independent manufacturing review (REL-04) |

## HW-098 Reviewer 2 of 2 (independent): R03 manufacturing review of HW-096 outputs (design c1650ed)

Work files `E:\Tools\work\ASELGATE_4021\rev_mfg_b\`. Re-exported from `git archive c1650ed Hardware` with kicad-cli 10.0.8 and compared with `Manufacturing/R03/`.

| Item | Evidence | Result |
| :--- | :--- | :--- |
| MANIFEST | `sha256sum -c MANIFEST.sha256`: 16 / 16 OK; `projectctl.py check-bom` = BOM OK | PASS |
| Gerber set | zip = F/B Cu, F/B Mask, F/B Silk, F.Paste, Edge.Cuts, PTH, NPTH (JLC 2-layer complete). Own re-plot (same options, `--subtract-soldermask`): F.Cu, B.Cu, F.Mask, B.Mask, F/B Silk, Edge.Cuts byte-identical (ignoring timestamps); drill hits identical to own `pcb export drill` (only Excellon header formatting differs); Edge.Cuts arcs R2, 84.75 x 57.10; NPTH 0.65 x 2 | PASS |
| Paste | F.Paste differs from design-plot only by DNP removal: 269 flashes, 0 fitted SMD pad without opening (269 / 269), 0 opening at C25 / C26 / R20 / R21 (8 pads) | PASS |
| Mask / ring | F/B.Mask identical to the design plot (open CHASSIS ring and stitching vias come from the design, PCB PASS x2) | PASS |
| BOM vs schematic | own `sch export bom`: all 88 refs present, MPN / LCSC / DNP agree (only J5 MPN spelling "2.54-1*3PPin" = documented LCSC listing, HW096-03; DNP column uses "Yes" vs schematic "Monte Etme" text); footprints consistent; F1 C720075 + alt C883126, FB1 C1002 present; DNP set C25 C26 R20 R21 M1 M2 M3 W1; M3 / W1 user-supplied, BOM-only, not in JLC BOM / PnP. LCSC numbers / stock not re-verified online (no network check done by me; relies on the Designer's Checked / Stock columns) | PASS (LCSC online check not independent) |
| JLC BOM / CPL | headers `Comment,Designator,Footprint,LCSC Part #` and `Designator,Mid X,Mid Y,Layer,Rotation`; BOM_JLC 36 lines / 80 designators = PnP 80 designators, set difference empty; all Top | PASS |
| PnP vs own pos export | own `pcb export pos --exclude-dnp`: 80 rows, positions and rotations (mod 360) identical for all except J1-J5, which differ exactly as documented (pad-pattern centre; I recomputed from pcbnew pad extents: J1 104.25 / 128.95, J2 152.37 / 111.64, J3 137.13 / 111.64, J4 121.66 / 105.55, J5 144.29 / 153.60, Y sign flipped in CPL) | PASS |
| SCH PDF | own `sch export pdf` text vs release PDF: same 8 pages, identical text apart from page order (cover first) and one header line; R03 | PASS |
| ASSY / FAB | text and notes read: R03 / Full-assembled, 84.75 x 57.10 x 1.6, H1-H2 76.75 / H3-H1 49.10, DNP list, M3 / W1 BOM-only, stack-up 35 / 1.51 / 35, via treatment, drill table = design drill counts; ASSY / FAB not visually pixel-checked beyond text | PASS |
| STEP | no product for C25 / C26 / R20 / R21 / M1 / M2; models for J1 (DSUB), J2-J5, J6, U3, U6, F1 present | PASS |

Findings:
- HW096-01 (minor, DFM; agree with Designer "info", I rate minor): U3 EPAD has 1 x 0.30 mm GND via-in-pad (166.15, 111.0) with mask open (via is inside the pad opening, not tented) and the F.Paste aperture over it: solder can wick into the via, possible small paste loss / void under the module ground pad. Low electrical / mechanical risk with one 0.3 mm hole in a large EPAD, JLC standard process accepts it; no filling needed for function. Optional: order "via in pad / resin filled" is not worth the cost; alternative in a later revision: move the via out of the paste area or tent it. The 0.30 mm CHASSIS via at (156.85, 101.05) inside the open-mask ring is harmless (copper is exposed anyway). Not a blocker; document accepted risk (already in FAB.md).
- HW096-02 (minor, process; Designer says info): rotations are raw KiCad values with no JLC offset table. I cannot verify the JLC library zero orientation offline; JLC commonly needs corrections for SOT-23-x, TSSOP / SOIC, D_SMA, LED, polarised C, USB-C / u.FL and modules, so some of C1, D1, D2, D4-D8, U1, U2, U4, U5, U3, U6, J6 will likely show wrong in the JLC preview. Also J6 (pad centre -1.50 mm in x from origin) and J7 (-0.76 mm) have origin != pad-pattern centre; JLC places by its library centre, so check position as well as rotation. Mitigation exists (FAB.md and ASSY ask for the preview check, JLC engineering review), hence not a blocker, but make it a mandatory hold point before the order is confirmed (compare each polarised part with `_ASSY.pdf` pin 1 / K marks, J6 and J7 especially), not an optional note.
- HW098-01 (info): PnP, drawings and BOM are consistent with each other; BOM DNP text for C25 etc. differs from schematic wording ("Yes" vs "Monte Etme"), cosmetic.

Verdict manufacturing at R03 (c1650ed): PASS (Reviewer 2). 0 blocker, 0 major, 2 minor (HW096-01, HW096-02 as hold-point), 1 info. Not covered: online LCSC validity / stock, JLC preview.

## HW-097 Reviewer 1 of 2 (independent): R03 manufacturing review of HW-096 outputs (design c1650ed)

Scope: `Manufacturing/R03/` (16 files + MANIFEST, uncommitted) against `git archive c1650ed Hardware` (`git diff c1650ed HEAD -- Hardware` empty). Re-exports with kicad-cli 10.0.8 / KiCad python in `E:\Tools\work\ASELGATE_4021\rev_mfg_a\`. Design and manufacturing files not changed.

| Item | Evidence | Result |
| :--- | :--- | :--- |
| MANIFEST | `sha256sum -c MANIFEST.sha256`: 16/16 OK; 17 files in folder | PASS |
| check-bom / check-export | `projectctl.py check-bom` = BOM OK.; `check-export` = EXPORT READY | PASS |
| Gerber zip | 10 files: F/B Cu, F/B Mask, F/B Silk, F.Paste, Edge.Cuts, PTH.drl, NPTH.drl (no B.Paste: no bottom parts, OK). Own re-export (`--board-plot-params`) vs zip, timestamps masked: F/B Cu, F/B Mask, Edge.Cuts, PTH, NPTH byte-identical; silk = re-export + mask-subtraction (LPC) part only; B silk contains only LPC clear regions (= empty) | PASS |
| Outline / drill | Edge.Cuts 100.00..184.75 x 100.00..157.10 = 84.75 x 57.10, 4 x R2 arcs; PTH T1..T8 (0.30/0.40/0.50/0.60 slots/0.80/1.00/1.10/3.20), NPTH 2 x 0.65 (J6 pegs) | PASS |
| Paste | pcbnew pad check vs F.Paste flashes: 277 paste pads in design, all fitted pads have an opening, missing only C25/C26/R20/R21 (2 pads each), 0 orphan flashes; TP1-3/10/11 and H1-H4 have no paste | PASS |
| Mask | F/B.Mask identical to design; ring opening visible both sides; vias tented (setup tenting F/B yes) except via inside ring / EPAD openings | PASS |
| BOM vs schematic | own `sch export bom` 88 refs = BOM.csv refs (no missing/extra); LCSC per footprint field = BOM_JLC for all 80 fitted; DNP set C25/C26/R20/R21/M1/M2 + M3/W1 BOM-only; differing Comment = MPN (intended). LCSC pages checked: C720075 = Jinrui JK-nSMD050-30 1206 0.5 A hold / 1 A trip / 30 V; C883126 = BHFUSE BSMD1206-050-30V, same ratings; C1002 = Sunlord GZ1608D601TF 0603 600 R@100 MHz 200 mA (JLC Basic) | PASS |
| JLC BOM / CPL | BOM_JLC header Comment,Designator,Footprint,LCSC Part # (36 lines / 80 refs, 0 dups); PnP Designator,Mid X,Mid Y,Layer,Rotation, 80 rows = BOM_JLC refs = kicad-cli pos (exclude DNP) refs; all Top; Y in Gerber frame | PASS |
| PnP positions | all SMD = KiCad origin and rotation; only J1-J5 differ, each exactly = pad-pattern bbox centre (0.000 mm) | PASS |
| Rotations (spot) | pin 1 / cathode from pcbnew: U2 TSSOP 180, U1/U4 SOT-23-6 90, U5 SOT-23-5 0, U3/U6 0, D1/D2 SMA 270, D7 90, D4-D6 270, C1 270, J6 90, J7 0; consistent with ASSY pin-1 marks. JLC library zero offsets not applied (HW096-02) | see HW097-02 |
| ASSY / FAB | rendered (pdftoppm): R03 title block, 84.75 x 57.10, 4.00 / 76.75 / 49.10, J1 overhang 5.25 / 11.25, DNP red X on C25/C26/R20/R21, M1/M2 outlines, stack-up 1.6 mm 2L 1 oz HASL, drill table = drill files, PTC / via notes | PASS |
| STEP | 80 NAUO instances = PnP set exactly (no C25/C26/R20/R21, no M1/M2/M3/W1) | PASS |
| SCH PDF | own `sch export pdf`: 8 pages, text of each page = delivered page (order cover/contents/top first, as pdf_pages.py) | PASS |

Findings:
- HW097-01 (minor, DFM, = HW096-01): U3 EPAD GND via (166.15, 111.0, 0.30/0.60, unfilled, B side tented) lies under the centre paste window (F.Paste D45 flash at 166.15,-111.0 of the 3x3 EPAD grid). Solder wicks into the via, trapped by the bottom tent: possible small void / bump on the bottom tent; electrical and thermal risk low (EPAD is GND/thermal, 8 other windows). Not a release blocker; via filling not required. Options for the order / next rev: JLC "via-in-pad epoxy filled + capped" (cost), or drop the centre paste window. The 0.30 CHASSIS via inside the open ring (156.85, 101.05) has no paste: info only.
- HW097-02 (minor, assembly, = HW096-02): rotations are KiCad CCW without JLC library offsets. Typical JLC zero-orientation differences are on U2 (TSSOP-16), U1/U4/U5 (SOT-23), D1/D2/D7 (SMA), C1 (electrolytic), J6. Mitigated by documented preview check and JLC's own placement confirmation; user must check pin 1 / polarity of these parts on the JLC preview against `_ASSY.pdf` before paying. Not a release blocker.
- HW097-03 (info): FAB note 6 says ring mask "OPEN ... continuous (also under J6)"; the F.Mask render shows the ring copper continuous but the mask opening interrupted along J6 (mask over the ring under the shell). Gerber is correct; note wording only.
- HW097-04 (info): `_BOM.csv` is UTF-8 without BOM ("–", "ü" in the USER-SUPPLIED supplier notes); Excel opening the .csv directly may show mojibake. Use the `.xlsx` / `.pdf` copies (not checked for this); the JLC upload file `_BOM_JLC.csv` is ASCII.

Verdict at R03 c1650ed: manufacturing PASS. 0 blocker, 0 major, 2 minor, 2 info.
