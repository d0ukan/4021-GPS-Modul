"""4021-R01 schematic generator (HW-001, rework HW-004). Run: python build.py <Hardware dir>"""
import json, os, sys
from sexp import dump, q
from schgen import Sheet, sheet_symbol, PROJECT
import projlib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
syms = projlib.build()
CHK = "2026-11-30"
DS = json.load(open(os.path.join(HERE, "datasheets.json"), encoding="utf8"))
KICAD_FP = "C:/Program Files/KiCad/10.0/share/kicad/footprints/"


def P(fp, mpn, mfr, lcsc, jlc, alt_mpn, alt_lcsc, stock, desc, ds="", notes="", lifecycle="Active",
      dropin="drop-in (same package, equal or better rating)"):
    return {"Footprint": fp, "Datasheet": ds or DS.get(lcsc, ""), "Description": desc, "MPN": mpn,
            "Manufacturer": mfr, "LCSC": lcsc, "JLC_Type": jlc, "Alt_MPN": alt_mpn, "Alt_LCSC": alt_lcsc,
            "Alt_DropIn": dropin, "Lifecycle": lifecycle, "Stock": stock, "Checked": CHK, "Notes": notes}


FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
R2K2 = P(FP_R, "0603WAF2201T5E", "UNI-ROYAL", "C4190", "Basic", "RC0603FR-072K2L (YAGEO)", "C114662",
         "JLC 3640512", "Resistor 2.2k 1% 0603")
R10K = P(FP_R, "0603WAF1002T5E", "UNI-ROYAL", "C25804", "Basic", "RC0603FR-0710KL (YAGEO)", "C98220",
         "JLC 38731487", "Resistor 10k 1% 0603")
C100N = P(FP_C, "CC0603KRX7R9BB104", "YAGEO", "C14663", "Basic", "CL10B104KB8NNNC (Samsung)", "C1591",
          "JLC 47266202", "MLCC 100nF 50V X7R 0603")
C10U = P("Capacitor_SMD:C_0805_2012Metric", "CL21A106KAYNNNE", "Samsung", "C15850", "Basic",
         "GRM21BR61E106KA73L (Murata)", "C84416", "JLC 9735428", "MLCC 10uF 25V X5R 0805")
C10U50 = P("Capacitor_SMD:C_1206_3216Metric", "CL31A106KBHNNNE", "Samsung", "C13585", "Basic",
           "1206X106K500NT (FH)", "C116702", "JLC 3469285", "MLCC 10uF 50V X5R 1206",
           notes="U1 VIN HF input ceramic (LMR51420 SLUSEF6C 9.2.2.6: >= 4.7 uF X5R/X7R, 2x Vin rating); "
                 "~4 uF effective at 15 V DC bias each")
CP100 = P("Capacitor_SMD:CP_Elec_6.3x7.7", "RVE100UF35V67RV0072", "KNSCHA", "C2836437", "Extended",
          "RVT1V101M0607 (DMBJ)", "C970686", "JLC 453982", "Alu electrolytic 100uF 35V 6.3x7.7 (ESR 0.6 ohm)",
          notes="VIN bulk / cable damping (SLUSEF6C 9.3: bulk electrolytic when the source is remote); 35V = 2.3x 15V")
C22U = P("Capacitor_SMD:C_0805_2012Metric", "CL21A226MAQNNNE", "Samsung", "C45783", "Basic",
         "CL21A226MAYNNNE (Samsung)", "C602037", "JLC 4200172", "MLCC 22uF 25V X5R 0805",
         notes="U1 output cap (HW-027): 3 in parallel, ~13 uF each at 3.3 V DC bias (-40 % assumed) = ~39 uF")
R120K = P(FP_R, "0603WAF1203T5E", "UNI-ROYAL", "C25808", "Basic", "RC0603FR-07120KL (YAGEO)", "C114607",
          "JLC 813443", "Resistor 120k 1% 0603", notes="RFBT, U1 FB divider top")
R27K = P(FP_R, "0603WAF2702T5E", "UNI-ROYAL", "C22967", "Basic", "RC0603FR-0727KL (YAGEO)", "C114614",
         "JLC 533296", "Resistor 27k 1% 0603", notes="RFBB, U1 FB divider bottom")
SS34 = P("Diode_SMD:D_SMA", "SS34", "MDD", "C8678", "Basic", "SS34 (Changzhou Starsea)", "C83961",
         "JLC 2139450", "Schottky 40V 3A SMA")
LEDR = P("LED_SMD:LED_0603_1608Metric", "KT-0603R", "Hubei KENTO", "C2286", "Basic",
         "NCD0603R1 (NationStar)", "C84263", "JLC 8349541", "LED red 0603, ~0.6 mA")
SOCK8 = P("Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical", "PM2.54-1X8PM-H85", "JXTCONN",
          "C42431840", "Extended", "KH-2.54FH-1X8P-H8.5 (Kinghelm)", "C2905417", "JLC 16011",
          "Female header 1x8 2.54mm 8.5mm THT", notes="PCBA THT; module plugs in",
          dropin="drop-in (1x8 2.54 mm socket, 8.5 mm)")

# ---------------- R02 (HW-045): assembled (JLC SMD) alternatives to the plug-in modules ----------------
FP_R4 = "Resistor_SMD:R_0402_1005Metric"
FP_C4 = "Capacitor_SMD:C_0402_1005Metric"
C1U = P(FP_C, "CL10A105KB8NNNC", "Samsung", "C15849", "Basic", "GRM188R61H105KAALD (Murata)", "C77386",
        "JLC 16190240", "MLCC 1uF 50V X5R 0603")
R5K1 = P(FP_R, "0603WAF5101T5E", "UNI-ROYAL", "C23186", "Basic", "RC0603FR-075K1L (YAGEO)", "C105580",
         "JLC 16756258", "Resistor 5.1k 1% 0603")
R0R4 = P(FP_R4, "0402WGF0000TCE", "UNI-ROYAL", "C17168", "Basic", "RC0402FR-070RL (YAGEO)", "C106231",
         "JLC 11427643", "Resistor 0 ohm jumper 0402")
R10R4 = P(FP_R4, "0402WGF100JTCE", "UNI-ROYAL", "C25077", "Basic", "RC0402FR-0710RL (YAGEO)", "C138066",
          "JLC 2924251", "Resistor 10 ohm 1% 0402")
C100N4 = P(FP_C4, "CL05B104KO5NNNC", "Samsung", "C1525", "Basic", "0402B104K160NT (FH)", "C41851",
           "JLC 26467565", "MLCC 100nF 16V X7R 0402")
CDNP4 = P(FP_C4, "-", "-", "", "DNP", "-", "", "-", "Capacitor 0402 position, not fitted (RF pi-match shunt, tune on test)",
          notes="RF-07 pi-match placeholder: value found with a VNA if needed; DNP in every variant", lifecycle="n/a",
          dropin="-")
SW_TACT = P("Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "TS-1187A-B-A-B", "XKB Connection", "C318884", "Basic",
            "TS-1187A-B-B-B (XKB)", "C528026", "JLC 578299", "Tactile switch SPST-NO 5.1x5.1 mm SMD, 1.5 mm stem, 1.6 N",
            dropin="drop-in (same XKB TS-1187A body/pads, 1.6 mm stem)")
# R03 (HW-073, REQ-19): default variant = Full-assembled (U3 ESP32-C3-MINI-1 + U6 ATGM336H blocks fitted by JLC, module
# sockets J2/J3/J4 FITTED too (REQ-20, HW-074)). The R02 default Full-module becomes the variant FULL_MOD; the
# R02 ALL_ASM variant is the new default (no separate variant). HW-048 (REQ-16): GPSONLY_* fit R20, no ESP32.
VAR_NAMES = ("FULL_MOD", "ESP_ASM", "GPS_ASM", "GPSONLY_MOD", "GPSONLY_ASM")
V_ESP = dict(variants={"FULL_MOD": True, "GPS_ASM": True, "GPSONLY_MOD": True, "GPSONLY_ASM": True})  # U3 block
V_GPS = dict(variants={"FULL_MOD": True, "ESP_ASM": True, "GPSONLY_MOD": True})                       # U6 block
V_ESP_SOCK = dict(variants={"ESP_ASM": True, "GPSONLY_MOD": True, "GPSONLY_ASM": True})                 # J2/J3 (fitted in default, HW-074)
V_GPS_SOCK = dict(variants={"GPS_ASM": True, "GPSONLY_ASM": True})                                      # J4 (fitted in default, HW-074)
# R03 (HW-073, REQ-21): removable isolation parts (0603, hand-removable); they follow their block's variants
R0R = P(FP_R, "0603WAF0000T5E", "UNI-ROYAL", "C21189", "Basic", "RC0603JR-070RL (YAGEO)", "C95177",
        "JLC 14046044", "Resistor 0 ohm jumper 0603")
# JLC API 2026-12-13: C1002 Basic, stock 940149, 600 ohm +-25 % @ 100 MHz, 200 mA, DCR 450 mohm, 1 line, 0603
FB600 = dict(
    P("Inductor_SMD:L_0603_1608Metric", "GZ1608D601TF", "Sunlord", "C1002", "Basic",
      "BLM18KG601SN1D (Murata, 1.3 A, 150 mohm)", "C85833", "JLC 940149",
      "Ferrite bead 600 ohm @ 100 MHz, 200 mA, DCR 0.45 ohm, 0603",
      ds="https://datasheet.lcsc.com/lcsc/2310301640_Sunlord-GZ1608D601TF_C1002.pdf",
      dropin="drop-in (BLM18KG601SN1D: 0603, 600 ohm @ 100 MHz, higher current / lower DCR)"), Checked="2026-12-13")
TB = dict(title="GPS Modul - AselGate APRS iGate", date="2026-12-13", rev="R03", company="yATÖLYE",
          comments=["ASELGATE_4021", "Full-assembled (+5 PCBA variants)", "TA2DOU - Dogu",
                    "TA2DOU - Dogu"])

# Sheet order (SCH-15, v1.64): 1 Cover, 2 Contents, 3 TOP LEVEL, 4 Power, 5 RS232 & Modules, 6 Connector & Test.
# KiCad: the root file is TOP LEVEL (page 3) and holds the sheet symbols; Cover and Contents are port-less
# hierarchical sheets numbered 1 and 2, so the printed order follows the page numbers (HW-021).
root = Sheet("TOP LEVEL", PROJECT + ".kicad_sch", 3)
root.is_root = True
root_uuid = root.file_uuid
cv = Sheet("Cover", "cover.kicad_sch", 1)
ct = Sheet("Contents", "contents.kicad_sch", 2)
pw = Sheet("Power", "power.kicad_sch", 4)
it = Sheet("RS232 & Modules", "interface.kicad_sch", 5)
cn = Sheet("Connector & Test", "connector.kicad_sch", 6)
es = Sheet("ESP32 (assembled)", "esp32.kicad_sch", 7)     # R02 (HW-045)
gn = Sheet("GNSS (assembled)", "gnss.kicad_sch", 8)       # R02 (HW-045)
# R03 (HW-073, REQ-18): sheet 9 "Display (OLED)" removed with the OLED block
# HW-073: keep the UUIDs of the current Hardware/*.kicad_sch (schematic <-> board link survives a regeneration)
import keepuuid
OLD = keepuuid.load(os.path.join(REPO, "Hardware"), PROJECT + ".kicad_sch")
keepuuid.apply_sheets(OLD, (root, cv, ct, pw, it, cn, es, gn))
root_uuid = root.file_uuid

# ======================= POWER SHEET =======================
s = pw
s.text("POWER INPUT & PROTECTION", 12, 22, 2, True)
s.text("3V3 BUCK REGULATOR (TI LMR51420, 1.1 MHz synchronous)", 86, 22, 2, True)
s.text("POWER LED", 178, 22, 2, True)
s.pwr("VIN_RAW", 16, 36)
s.wire((16, 36), (16, 40), (21, 40))
# R03 HW-086 (REQ-23): 5x20 glass fuse holder + FC1 cartridge replaced by one SMD resettable PPTC (JLC placed).
# Jinrui datasheet (LCSC C720075): Ihold 0.50 A / Itrip 1.00 A @ 25 C, Vmax 30 V, Imax 100 A, Pd 0.6 W, trip <= 0.1 s
# at 8 A, Ri 0.15-0.30 ohm, R1max 1.00 ohm; no derating table -> 1206 0.5 A series derating from the alternate's
# datasheet (BHFUSE BSMD1206-050: 0.42 A @ 40 C, 0.35 A @ 60 C, 0.31 A @ 70 C, 0.25 A @ 85 C).
# JLC 2026-12-14: C720075 Extended, stock 558415; C883126 Extended, stock 135696.
F1 = s.add("Device:Polyfuse", "F1", "PTC 0.5A 30V", 24, 40, 90, ref_at=(24, 36.5, "center"), val_at=(24, 43.5, "center"),
           fields=dict(P(PROJECT + ":Fuse_PTC_1206_3216Metric_JK-nSMD", "JK-nSMD050-30", "Jinrui", "C720075", "Extended",
                         "BSMD1206-050-30V (BHFUSE)", "C883126", "JLC 558415",
                         "PPTC resettable fuse 1206, Ihold 0.5 A, Itrip 1.0 A, 30 V, Imax 100 A, R1max 1.0 ohm",
                         ds="https://www.lcsc.com/datasheet/lcsc_datasheet_2008122036_Jinrui-Electronic-Materials-Co-"
                            "JK-NSMD050-30V_C720075.pdf",
                         notes="REQ-23 input protection J1.2 -> F1 -> D1. Load <= 0.2 A at 11 V; Ihold derating 0.35 A "
                               "@ 60 C / 0.31 A @ 70 C / 0.25 A @ 85 C (>= 1.5x load up to 70 C, 1.25x at 85 C) is from the alternate BHFUSE "
                               "BSMD1206-050-30V (C883126) datasheet (Jinrui: 25 C data only); drop <= 0.2 V at 0.2 A (R1max 1.0 ohm); "
                               "Vmax 30 V > 15 V + upstream of the SMAJ18A TVS",
                         dropin="drop-in (BSMD1206-050-30V: same 1206 land pattern, 0.5 A / 1.0 A / 30 V, R1max "
                                "0.85 ohm, Imax 40 A)"),
                    Checked="2026-12-14"))
D1 = s.add("Device:D_Schottky", "D1", "SS34", 36, 40, 180, ref_at=(36, 36.5, "center"), val_at=(36, 43.5, "center"),
           fields=dict(SS34, Notes="Reverse-polarity series diode, 0.2A typ input -> ~0.35V drop"))
s.wire(F1.pin(2), D1.pin("A"))
U1X = 108
s.wire(D1.pin("K"), (U1X - 10, 40))
s.label("VIN_F", 29, 40)
s.pwr("VIN", 44, 36)
s.wire((44, 36), (44, 40))
s.pwr("PWR_FLAG", 70, 36)
s.wire((70, 36), (70, 40))
D2 = s.add("Diode:SMAJ18A", "D2", "SMAJ18A", 48, 46, 270, ref_at=(44.5, 45, "center"), val_at=(43, 47.5, "center"),
           fields=P("Diode_SMD:D_SMA", "SMAJ18A", "MDD", "C173513", "Extended", "SMAJ18A (DOWO)", "C283892",
                    "JLC 17215", "TVS unidirectional 18V standoff, 29.2V clamp, 400W SMA",
                    notes="Input TVS, fitted (user decision 2026-11-30, AI-03)"))
s.wire((48, 40), D2.pin(1))
s.pwr("GND", 48, 51, hide_val=True)
s.wire(D2.pin(2), (48, 51))
C1 = s.add("Device:C_Polarized", "C1", "100uF 35V", 53, 46, ref_at=(55, 45, "left"), val_at=(55, 47, "left"), fields=CP100)
C15 = s.add("Device:C", "C15", "10uF 50V", 66, 46, ref_at=(68, 45, "left"), val_at=(68, 47, "left"), fields=C10U50)
C16 = s.add("Device:C", "C16", "10uF 50V", 78, 46, ref_at=(80, 45, "left"), val_at=(80, 47, "left"), fields=C10U50)
C2 = s.add("Device:C", "C2", "100nF", 90, 46, ref_at=(92, 45, "left"), val_at=(92, 47, "left"),
           fields=dict(C100N, Notes="U1 VIN HF decoupling, closest to U1 pins 3/1 (SLUSEF6C 9.2.2.6)"))
for c in (C1, C15, C16, C2):
    s.wire((c.pin(1)[0], 40), c.pin(1))
    s.pwr("GND", c.pin(2)[0], 51, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 51))
# HW-027: TI LMR51420YDDCR 1.1 MHz synchronous buck (SLUSEF6C), replaces LM2596S-3.3 + D3 + 100uH + 2x220uF
U1 = s.add(PROJECT + ":LMR51420", "U1", "LMR51420YDDCR", U1X, 42, ref_at=(U1X - 6, 36.5, "left"),
           val_at=(U1X - 2, 49.5, "right"),
           fields=P("Package_TO_SOT_SMD:TSOT-23-6", "LMR51420YDDCR", "Texas Instruments", "C5383002", "Extended",
                    "LMR51430YDDCR (Texas Instruments)", "C5210749", "JLC 14344",
                    "Sync. buck 4.5-36 V, 2 A, 1.1 MHz, PFM, adj. (0.6 V FB), SOT-23-6 DDC (MO-193 thin)",
                    ds="https://www.ti.com/lit/ds/symlink/lmr51420.pdf",
                    notes="SLUSEF6C. Footprint TSOT-23-6 (TI DDC0006A ref. JEDEC MO-193). Alt LMR51430YDDCR C5210749 "
                          "(SLUSEF4A) - pin/footprint drop-in; its max current limit 6.68 A exceeds L1 Isat 6 A "
                          "(fault-only; use Isat >= 7 A inductor if it is fitted)",
                    dropin="drop-in (LMR51430YDDCR C5210749 - pin/footprint drop-in; its max current limit 6.68 A exceeds "
                           "L1 Isat 6 A (fault-only; use Isat >= 7 A inductor if it is fitted))"))
assert U1.pin("VIN") == (U1X - 8, 40), U1.pin("VIN")
s.wire(U1.pin("VIN"), (U1X - 10, 40))
# EN tied to VIN (SLUSEF6C Table 6-1 / 8.3.3: "can be tied to VIN"; internal UVLO 3.89..4.5 V < 10.6 V min)
s.wire(U1.pin("EN"), (U1X - 10, 44), (U1X - 10, 40))
s.wire(U1.pin("GND"), (U1X, 51))
s.pwr("GND", U1X, 51, hide_val=True)
s.wire((U1X, 50), (U1X + 5, 50))
s.pwr("PWR_FLAG", U1X + 5, 50)
CBX = U1X + 11
C17 = s.add("Device:C", "C17", "100nF", CBX, 37, ref_at=(CBX + 2, 36, "left"), val_at=(CBX + 2, 38, "left"),
            fields=dict(C100N, Notes="CBOOT CB-SW (SLUSEF6C 8.3.5 / 9.2.2.7: 0.1 uF X7R >= 16 V)"))
s.wire(U1.pin("CB"), (U1X + 9, 40), (U1X + 9, 34), C17.pin(1))
L1X = U1X + 22
s.wire(C17.pin(2), (CBX, 42))
L1 = s.add("Device:L", "L1", "3.3uH", L1X, 42, 90, ref_at=(L1X, 37.5, "center"), val_at=(L1X, 39.3, "center"),
           fields=P("Inductor_SMD:L_Sunlord_MWSA0503S", "MWSA0503S-3R3MT", "Sunlord", "C408409", "Extended",
                    "FXL0530-3R3-M (cjiang)", "C475518", "JLC 19608",
                    "Power inductor 3.3uH 20% molded shielded 5.4x5.2x2.8, Isat 6 A, Irms 5.5 A, DCR 38 mohm",
                    ds="https://www.lcsc.com/product-detail/C408409.html",
                    notes="SLUSEF6C Table 9-2 (1.1 MHz, 3.3 V): 3.3 uH. Isat 6 A > HS current limit max 5.1 A "
                          "(9.2.2.4); dIL 0.71 App at 15 V",
                    dropin="drop-in (FXL0530: same 5.4x5.2 molded size, KiCad L_Changjiang_FXL0530 = same pads)"))
s.wire(U1.pin("SW"), L1.pin(1))
s.label("SW", U1X + 13, 42)
RAILX = 186
s.wire(L1.pin(2), (RAILX, 42))
RFX = U1X + 30
R7 = s.add("Device:R", "R7", "120k", RFX, 45, ref_at=(RFX - 2, 44, "right"), val_at=(RFX - 2, 46, "right"), fields=R120K)
R8 = s.add("Device:R", "R8", "27k", RFX, 51, ref_at=(RFX - 2, 50, "right"), val_at=(RFX - 2, 52, "right"), fields=R27K)
s.wire((RFX, 42), R7.pin(1))
s.wire(R7.pin(2), R8.pin(1))
s.wire(R8.pin(2), (RFX, 56))
s.pwr("GND", RFX, 56, hide_val=True)
s.wire(U1.pin("FB"), (U1X + 13, 44), (U1X + 13, 48), (RFX, 48))
s.label("FB", U1X + 15, 48)
COUT = []
for i, (ref, x) in enumerate((("C3", 144), ("C4", 155), ("C5", 166))):
    c = s.add("Device:C", ref, "22uF 25V", x, 45, ref_at=(x + 2, 44, "left"), val_at=(x + 2, 46, "left"), fields=C22U)
    s.wire((x, 42), c.pin(1))
    s.pwr("GND", x, 51, hide_val=True)
    s.wire(c.pin(2), (x, 51))
    COUT.append(c)
s.pwr("+3V3", 173, 38)
s.wire((173, 38), (173, 42))
# R02 (HW-045): the +3V3 PWR_FLAG (R01) is removed - U5 AP2112K VOUT (power output) now drives +3V3 for ERC;
# a PWR_FLAG on the same net would be a power-output conflict. U1 still supplies the rail through L1.
R1 = s.add("Device:R", "R1", "2.2k", RAILX, 50, ref_at=(RAILX + 2, 49, "left"), val_at=(RAILX + 2, 51, "left"), fields=R2K2)
s.wire((RAILX, 42), R1.pin(1))
D4 = s.add("Device:LED", "D4", "RED PWR", RAILX, 59, 90, ref_at=(RAILX + 3.5, 58, "center"), val_at=(RAILX + 5, 60, "center"),
           fields=dict(LEDR, Notes="Power LED on 3V3"))
s.wire(R1.pin(2), D4.pin("A"))
s.pwr("GND", RAILX, 64, hide_val=True)
s.wire(D4.pin("K"), (RAILX, 64))
s.text("Unlabelled ground symbols = net GND.", 12, 64, 1.27)
s.text(
    "NOTES (power) - buck designed per TI LMR51420 datasheet SLUSEF6C (Nov 2022); section / table / equation numbers given\n"
    "1. F1 resettable PTC 1206 (REQ-23): Ihold 0.5 A / Itrip 1.0 A @ 25 C, 30 V (Jinrui datasheet: 25 C data only).\n"
    "   Input ~0.19 A at 11 V (3V3 <= 0.5 A peak, eta >= 80 %). Derating 0.35 A @ 60 C / 0.31 A @ 70 C / 0.25 A @ 85 C\n"
    "   is from the alternate BHFUSE BSMD1206-050-30V (C883126) datasheet. Not a fast trip: seconds to minutes near 1 A\n"
    "   (<= 0.1 s only at 8 A); it protects the board / cable against shorts. The radio's 1 A output limit (DB15-2)\n"
    "   relies on the radio's own protection. R1max 1 ohm.\n"
    "2. D1 series Schottky = cheapest reverse-polarity protection (1 basic part). Drop ~0.35 V + F1 <= 0.2 V -> U1 VIN 10.45..14.65 V.\n"
    "3. D2 SMAJ18A input TVS (user decision 2026-11-30), pin 1 = K on VIN, after D1. 18 V standoff > 15 V max;\n"
    "   29.2 V clamp < U1 VIN 36 V operating / 38 V abs max (7.1, 7.3); C15/C16 50 V, C1 35 V.\n"
    "4. U1 LMR51420YDDCR (Y = 1.1 MHz, PFM at light load, Table 5). EN tied to VIN (Table 6-1, 8.3.3: allowed, EN <= VIN+0.3 V\n"
    "   always met); no UVLO divider: internal UVLO 3.89..4.5 V (7.5) << 10.45 V min. CBOOT C17 100 nF X7R 50 V (8.3.5, 9.2.2.7).\n"
    "   CIN C15+C16 2x10 uF/50 V X5R (~4 uF each at 15 V) + C2 100 nF at U1 pins 3/1 (9.2.2.6: >= 4.7 uF, 2x Vin rating, +0.1 uF);\n"
    "   C1 100 uF electrolytic = bulk / cable damping (9.3). No feed-forward cap (internal compensation, none in the datasheet).\n"
    "5. FB divider (Eq. 3 / 9): VOUT = VREF x (1 + RFBT/RFBB) = 0.6 V x (1 + 120k/27k) = 3.267 V (R7/R8 1 % E24, JLC Basic).\n"
    "   VREF 0.591..0.609 V (7.5); PFM regulation -1.5/+2.5 % (7.6, includes VREF); divider ratio with 1 % parts +-1.63 %.\n"
    "   Worst-case DC: 3.267 x 0.985 x 0.984 = 3.166 V .. 3.267 x 1.025 x 1.016 = 3.404 V vs REQ-02 3.135..3.465 V: PASS\n"
    "   (31 / 61 mV margin). Set point below 3.30 V on purpose to centre the asymmetric PFM band (100k/22.1k: 3.454 V high).\n"
    "   RFBT 120k is just above the 10..100k recommendation (8.3.2), far below the 1 MOhm limit; divider current 22 uA.\n"
    "6. L1 3.3 uH (Table 9-2: 1.1 MHz, 3.3 V). Eq. 10 at VIN 15 V: dIL = 3.3 x (15-3.3) / (15 x 3.3u x 1.1M) = 0.71 App,\n"
    "   KIND = 0.71 / 2 A = 0.36 (0.2..0.6, 9.2.2.4); worst (L -20 %, 0.95 MHz) 1.03 App; peak at 0.5 A load 0.86..1.02 A.\n"
    "   Isat 6 A > HS peak current limit max 5.1 A (7.5) as 9.2.2.4 requires -> no saturation at short / hiccup.\n"
    "   ton_min (Eq. 6): VIN_MAX without foldback = 3.3 / (1.25 MHz x 70 ns) = 37.7 V > 29.2 V clamp; Eq. 7: VIN_MIN = 4.1 V.\n"
    "7. COUT C3-C5 3x22 uF/25 V X5R 0805 (~13 uF each at 3.3 V = ~39 uF; Table 9-2: 2x10 uF). Ripple (Eq. 12/13):\n"
    "   0.71 / (8 x 1.1M x 39u) = 2 mV + 0.71 A x ~3 mOhm = 2 mV -> < 5 mVpp (worst 1.03 App: < 8 mVpp); PFM < 10 mVpp.\n"
    "   Load step 0.3 A (ESP32-C3 Wi-Fi TX), Eq. 14: dV = 4 x 0.3 / (1.1M x 39u) = 28 mV (~21 mV with C11/C13 at the modules).\n"
    "   Worst DC + step + ripple: 3.166 - 0.021 - 0.004 = 3.141 V .. 3.404 + 0.025 = 3.429 V: inside +-5 % (verify on scope).\n"
    "8. Efficiency / thermal: estimate 80..88 % at 12 V, 0.1..0.5 A (Fig. 7-3 class). Worst loss 1.65 W x (1/0.8 - 1) = 0.41 W\n"
    "   at 0.5 A peak (~0.1 W at 0.15 A average); 2-layer RthJA ~80 C/W (7.4 note) -> Tj <= 70 + 33 = 103 C < 125 C (9.4.1).\n"
    "   Input ripple 0.5 A x D(1-D) / (f x 8 uF) = 11 mVpp; CIN RMS 0.22 A.\n"
    "9. Layout (9.4 / PCB notes SCH-16): C2, C15, C16 at U1 pins 3/1 with top-side GND; small SW copper; R7/R8 at U1 pin 4,\n"
    "   FB trace away from SW / L1; COUT GND returned close to U1 pin 1.\n"
    "10. DUAL SUPPLY WARNING (F-205/HW002-F08, accepted): disconnect radio power (DB15) while the ESP32-C3 SuperMini USB-C\n"
    "   is connected. The module LDO output and this 3V3 rail are tied together (no OR-ing diode). Silkscreen warning at PCB.\n"
    "   With VIN = 0 the 3V3 rail back-feeds VIN through the U1 high-side body diode (~2.7 V < UVLO, U1 stays off).",
    12, 70, 1.27)

# ---- R02 (HW-045, REQ-13): USB VBUS -> 3V3 LDO, source-only OR-ing with the buck (assembled ESP32 option)
s.text("USB 5 V -> 3V3 LDO (assembled ESP32 option, REQ-13)", 118, 68, 1.5, True)
s.pwr("VBUS", 122, 74)
s.wire((122, 74), (122, 78), (127, 78))
# HW047-S2-03: VBUS hot-plug clamp (cable L + ceramic C21 ringing vs AP2112 VIN abs max 6.5 V); place at J6
D8 = s.add("Diode:SMF5V0A", "D8", "SMF5.0A", 122, 82, 270, ref_at=(125.5, 80.6, "left"), val_at=(127.6, 84.6, "left"),
           fields=P("Diode_SMD:D_SOD-123F", "SMF5.0A", "MDD", "C193402", "Extended", "SMF5.0A (Jingdao)", "C169426",
                    "JLC 413287", "TVS unidirectional 5 V standoff, 6.4-7.0 V breakdown, 9.2 V clamp, 200 W, SOD-123F",
                    notes="VBUS hot-plug / ESD clamp at J6 (HW047-S2-03); pin 1 = K on VBUS",
                    dropin="drop-in (SMF5.0A SOD-123FL, same pads)"), **V_ESP)
s.wire((122, 78), D8.pin(1))
s.wire(D8.pin(2), (122, 87))
s.pwr("GND", 122, 87, hide_val=True)
D7 = s.add("Device:D_Schottky", "D7", "SS34", 130, 78, 180, ref_at=(128, 75.5, "center"), val_at=(132.5, 75.5, "center"),
           fields=dict(SS34, Notes="USB VBUS reverse-feed blocker: no current from +3V3 (LDO body diode) or the "
                                    "radio supply back into the USB host (REQ-13)"), **V_ESP)
s.wire(D7.pin("K"), (152, 78))
s.label("VBUS_D", 135, 78)
s.pwr("PWR_FLAG", 139, 74)
s.wire((139, 74), (139, 78))
C21 = s.add("Device:C", "C21", "10uF", 144, 81, ref_at=(146, 80, "left"), val_at=(146, 82, "left"),
            fields=dict(C10U, Notes="U5 input cap (AP2112 >= 1 uF); total on VBUS < 10 uF (USB 2.0 inrush limit)"), **V_ESP)
s.wire((144, 78), C21.pin(1))
s.wire(C21.pin(2), (144, 87))
s.pwr("GND", 144, 87, hide_val=True)
U5 = s.add("Regulator_Linear:AP2112K-3.3", "U5", "AP2112K-3.3", 158, 80, ref_at=(152, 74.5, "left"), val_at=(156, 74.5, "left"),
           fields=P("Package_TO_SOT_SMD:SOT-23-5", "AP2112K-3.3TRG1", "Diodes Inc.", "C51118", "Extended",
                    "ME6211C33M5G-N (MICRONE)", "C82942", "JLC 36335",
                    "LDO 3.3 V 600 mA, dropout 250 mV typ / 400 mV max at 600 mA, EN, SOT-23-5",
                    ds="https://www.diodes.com/assets/Datasheets/AP2112.pdf",
                    dropin="drop-in (ME6211C33M5G-N: same SOT-23-5 pinout VIN/GND/EN/NC/VOUT, 500 mA >= 0.41 A peak)"),
           **V_ESP)
assert U5.pin("VIN") == (152, 78), U5.pin("VIN")
s.wire(U5.pin("EN"), (150, 80), (150, 78))
s.nc(U5.pin("NC"))
s.wire(U5.pin("GND"), (158, 88))
s.pwr("GND", 158, 88, hide_val=True)
s.wire(U5.pin("VOUT"), (180, 78))
C22 = s.add("Device:C", "C22", "1uF", 172, 81, ref_at=(174, 80, "left"), val_at=(174, 82, "left"),
            fields=dict(C1U, Notes="U5 output cap at the LDO (AP2112 >= 1 uF); +3V3 rail bulk = C3-C5"), **V_ESP)
s.wire((172, 78), C22.pin(1))
s.wire(C22.pin(2), (172, 87))
s.pwr("GND", 172, 87, hide_val=True)
s.pwr("+3V3", 180, 74)
s.wire((180, 74), (180, 78))
s.text(
    "NOTES (USB power path, REQ-13) - assembled ESP32 option (DNP in FULL_MOD / GPS_ASM / GPSONLY_*)\n"
    "11. Why not VBUS -> diode -> buck VIN: LMR51420 VIN UVLO rising is up to 4.5 V (SLUSEF6C 7.5); USB VBUS min\n"
    "    4.75 V at the host (4.4 V at the device after cable drop) minus 0.3-0.45 V Schottky = 3.95-4.45 V -> buck\n"
    "    would not start reliably. A separate LDO from VBUS is used instead.\n"
    "12. Topology: two SOURCE-ONLY regulators in parallel on +3V3 (LMR51420 in PFM cannot sink; AP2112 cannot sink),\n"
    "    each input isolated: D7 SS34 stops +3V3 / U5 body diode feeding the USB host; D1 stops VIN feeding the radio.\n"
    "    USB only: U5 supplies +3V3; U1 back-feeds VIN through its HS body diode (~2.6 V < UVLO, U1 off, D1 blocks).\n"
    "    Radio only: U1 supplies; +3V3 lifts VBUS_D to ~3.2 V through U5 in reverse (EN = VBUS_D stays high, U5 in\n"
    "    reverse dropout, no regulation); D7 is reverse-biased -> toward J6 VBUS / a host only the SS34 reverse\n"
    "    leakage flows (<= 0.5 mA at 25 C, more when hot): REQ-13 'no back-feed' holds to leakage level.\n"
    "    Both: the higher regulator (3.25-3.35 V LDO vs 3.17-3.40 V buck) carries the load, the other idles; no\n"
    "    current path between USB VBUS and DB15 in either direction. Switching either source causes no 3V3 gap.\n"
    "13. U5 headroom: VIN = 4.4 V - 0.45 V (D7 at 0.4 A) = 3.95 V min; AP2112 dropout <= 0.4 V at 0.6 A -> 3.3 V OK at\n"
    "    0.41 A peak (ESP32 TX + GNSS + SP3232E). Thermal (AP2112 DS: SOT-25 184 C/W): 0.41 A continuous at 4.65 V\n"
    "    in = 0.55 W -> ~100 K rise (thermal shutdown 160 C) -> continuous USB-only load limit ~0.3 A at 25 C ambient;\n"
    "    Wi-Fi TX peaks are short (avg ~0.15 A -> 0.2 W, +37 K). USB 2.0: 100 mA unconfigured / 500 mA configured;\n"
    "    the ESP32-C3 USB-Serial-JTAG does not request 500 mA -> most hosts allow it, a strict host may limit it.\n"
    "14. AP2112 foldback: 50 mA short current at VOUT = 0; a USB-only cold start must ramp +3V3 (C3-C5, C22 ~70 uF +\n"
    "    module/U6 load) through the foldback region. Inrush at plug-in: +3V3 caps and, via the U1 body diode, the VIN\n"
    "    caps (~0.6 mC total) exceed the USB 10 uF / 50 uC guideline; limited by the U5 current limit (hobby use).\n"
    "15. D8 SMF5.0A clamps VBUS hot-plug ringing (cable L + C21 ceramic) toward AP2112 VIN abs max 6.5 V\n"
    "    (D8 breakdown 6.4-7.0 V, then -0.3 V over D7); confirm on the scope. U4 VBUS pin is ESD only.\n"
    "16. BRING-UP CHECKS (REQ-13): (a) USB-only cold start with the J4 GPS module or U6: +3V3 rises\n"
    "    monotonic, ESP32 boots; (b) VBUS at U5 VIN on hot-plug (scope, < 6.5 V); (c) sustained Wi-Fi TX + GNSS on\n"
    "    USB only: U5 case temperature, no thermal shutdown; (d) VBUS current at enumeration (host limit);\n"
    "    (e) radio only, USB cable to an unpowered host: J6 VBUS voltage / current (D7 leakage, bleed R if needed).\n"
    "17. FULL_MOD / GPS_ASM (SuperMini): D7/D8/C21/U5/C22 DNP; SuperMini USB back-feed rule (note 10) applies.\n"
    "    Default Full-assembled with a SuperMini plugged by hand (R25-R31 removed): U5 may stay (source-only, note 12).",
    118, 92, 1.27)

# ======================= INTERFACE SHEET =======================
s = it
s.text("RS232 TRANSCEIVER - SP3232E (MAX3232 pin-compatible) @ 3.3 V", 84, 22, 2, True)
s.text("GPS MODULE SOCKET (GY-NEO6MV2, user-supplied)", 12, 39.5, 1.5, True)
s.text("ESP32-C3 SUPERMINI SOCKETS (user-supplied; USB-C up: J3 left, J2 right)", 12, 85.5, 1.5, True)
U2 = s.add("Interface_UART:MAX3232", "U2", "SP3232EEY-L/TR", 110, 60, ref_at=(112, 35, "left"), val_at=(112, 87, "left"),
           fields=P("Package_SO:TSSOP-16_4.4x5mm_P0.65mm", "SP3232EEY-L/TR", "MaxLinear", "C13482", "Basic",
                    "MAX3232ECPWR (TI)", "C11317", "JLC 199998",
                    "3.0-5.5V dual RS232 transceiver, MAX3232 pinout, TSSOP-16",
                    dropin="drop-in (TSSOP-16, MAX3232 pinout)"))
assert U2.pin("C1+") == (94, 42), U2.pin("C1+")
C6 = s.add("Device:C", "C6", "100nF", 88, 45, ref_at=(85.5, 44, "right"), val_at=(85.5, 46, "right"), fields=C100N)
s.wire(U2.pin("C1+"), C6.pin(1))
s.wire(U2.pin("C1-"), C6.pin(2))
C7 = s.add("Device:C", "C7", "100nF", 132, 45, ref_at=(134, 44, "left"), val_at=(134, 46, "left"), fields=C100N)
s.wire(U2.pin("C2+"), C7.pin(1))
s.wire(U2.pin("C2-"), C7.pin(2))
C8 = s.add("Device:C", "C8", "100nF", 137, 52, 90, ref_at=(135, 50, "center"), val_at=(139.5, 50, "center"), fields=C100N)
C9 = s.add("Device:C", "C9", "100nF", 137, 58, 90, ref_at=(135, 56, "center"), val_at=(139.5, 56, "center"), fields=C100N)
s.wire(U2.pin("VS+"), (134, 52))
s.wire(U2.pin("VS-"), (134, 58))
s.wire((140, 52), (144, 52), (144, 58), (140, 58))
s.pwr("GND", 144, 58, hide_val=True)
s.pwr("+3V3", 110, 30)
s.wire((110, 30), U2.pin("VCC"))
C10 = s.add("Device:C", "C10", "100nF", 101, 32, 90, ref_at=(99, 29.5, "center"), val_at=(103.5, 29.5, "center"), fields=C100N)
s.wire((104, 32), (110, 32))
s.pwr("GND", 98, 32, 270, va=(93, 32, "center"))
s.wire(U2.pin("GND"), (110, 89))
s.pwr("GND", 110, 89)
# radio side (channel 1)
s.wire(U2.pin("T1OUT"), (156, 62))
s.hlabel("RADIO_RX_232", 156, 62, 0, "output")
s.wire(U2.pin("R1IN"), (156, 70))
s.hlabel("RADIO_TX_232", 156, 70, 0, "input")
s.text("to DB15-15 (radio RX)", 158, 64.5, 1.27)
s.text("from DB15-7 (radio TX)", 158, 72.5, 1.27)
# port 2 (channel 2, REQ-11)
assert U2.pin("T2OUT") == (126, 66) and U2.pin("R2IN") == (126, 74)
s.wire(U2.pin("T2OUT"), (140, 66))
s.hlabel("RS232_TX2", 140, 66, 0, "output")
s.wire(U2.pin("R2IN"), (140, 74))
s.hlabel("RS232_RX2", 140, 74, 0, "input")
s.text("port 2 -> J5 (REQ-11)", 141, 76.5, 1.27)
assert U2.pin("T2IN") == (94, 66) and U2.pin("R2OUT") == (94, 74)
R5 = s.add("Device:R", "R5", "10k", 73, 66, 90, ref_at=(73, 63.8, "center"), val_at=(73, 68.2, "center"),
           fields=dict(R10K, Notes="T2IN pull-up (REQ-11): GPIO6 high-Z at reset/boot and absent in variant A -> port 2 idle mark"))
s.pwr("+3V3", 68, 66, 90, va=(64, 66, "center"))
s.wire((68, 66), R5.pin(1))
s.wire(R5.pin(2), U2.pin("T2IN"))
s.label("ESP_TX2", 82, 66)
s.wire(U2.pin("R2OUT"), (86, 74))
s.label("ESP_RX2", 86, 74)
# GPS socket
J4 = s.add(PROJECT + ":GY-NEO6MV2_Socket", "J4", "GY-NEO6MV2 socket", 24, 58, ref_at=(18, 54.5, "left"), **V_GPS_SOCK,
           val_at=(18, 70, "left"),
           fields=P(PROJECT + ":GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED", "2.54-1*4PFemale", "BOOMELE",
                    "C2718488", "Extended", "PM2.54-1x4PZZ-H8.5 (SHOU HAN)", "C54876726", "JLC 142840",
                    "Female header 1x4 2.54mm THT for GY-NEO6MV2 (VCC RX TX GND)",
                    notes="Robotistan 12028 GY-NEO6MV2, VCC-RX-TX-GND; module outline 25x35 placeholder UNVERIFIED; "
                          "25x25 patch antenna off-board on its cable",
                    dropin="drop-in (1x4 2.54 mm socket)"))
assert J4.pin(3) == (28, 62), J4.pin(3)
s.wire(J4.pin(1), (34, 58), (34, 46))
s.pwr("+3V3", 34, 46)
s.wire((34, 50), (48, 50))
C13 = s.add("Device:C", "C13", "10uF", 40, 53, ref_at=(42, 52, "left"), val_at=(42, 54, "left"), fields=C10U)
C14 = s.add("Device:C", "C14", "100nF", 48, 53, ref_at=(50, 52, "left"), val_at=(50, 54, "left"), fields=C100N)
for c in (C13, C14):
    s.pwr("GND", c.pin(2)[0], 58, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 58))
# R02 (HW-048, REQ-16): GPS data goes through the ESP32. GPS_TX (J4.3 / U6 TXD) -> ESP32 GPIO4; ESP32 GPIO3 -> ESP_TX
# -> T1IN; ESP32 GPIO10 -> GPS_RX -> J4.2 / U6 RXD. R20 (DNP) bridges GPS_TX -> T1IN only in variants without ESP32.
s.wire(J4.pin(2), (31, 60))
s.label("GPS_RX", 31, 60)
s.wire(J4.pin(3), (70, 62))
s.wire(J4.pin(4), (34, 64))
s.pwr("GND", 34, 64)
s.label("GPS_TX", 40, 62)
# R02 (HW-045): GPS_TX also driven by the assembled ATGM336H (sheet GNSS (assembled)); only one GNSS fitted
s.wire((52, 62), (52, 65), (49, 65))
s.hlabel("GPS_TX", 49, 65, 180, "input")
R20 = s.add("Device:R", "R20", "0R", 73, 62, 90, ref_at=(71.5, 60.2, "center"), val_at=(76.5, 60.2, "center"),
            fields=dict(P(FP_R, "0603WAF0000T5E", "UNI-ROYAL", "C21189", "Basic", "RC0603JR-070RL (YAGEO)", "C95177",
                          "JLC 14046044", "Resistor 0 ohm jumper 0603"), Notes="REQ-16 bypass GPS_TX -> T1IN (GPS straight to the radio). FIT ONLY in variants "
                                    "WITHOUT an ESP32 (GPSONLY_MOD / GPSONLY_ASM); never with an ESP32 fitted "
                                    "(GPIO3 and the GPS TX would drive T1IN together)"),
            dnp=True, variants={"GPSONLY_MOD": False, "GPSONLY_ASM": False})
s.wire(R20.pin(2), U2.pin("T1IN"))
s.label("ESP_TX", 87, 62)
s.wire((86, 62), (86, 57))
s.hlabel("ESP_TX", 86, 57, 90, "input")
# GPS LED (sinks from GPS_TX)
s.pwr("+3V3", 66, 41)
R3 = s.add("Device:R", "R3", "2.2k", 66, 46, ref_at=(68, 45, "left"), val_at=(68, 47, "left"), fields=R2K2)
s.wire((66, 41), R3.pin(1))
D5 = s.add("Device:LED", "D5", "RED GPS", 66, 55, 90, ref_at=(69.5, 54, "center"), val_at=(71, 56, "center"),
           fields=dict(LEDR, Notes="GPS data LED: cathode on idle-high GPS_TX, lights on low bits"))
s.wire(R3.pin(2), D5.pin("A"))
s.wire(D5.pin("K"), (66, 62))
# pull-up
s.pwr("+3V3", 80, 52)
R2 = s.add("Device:R", "R2", "10k", 80, 58, ref_at=(82, 57, "left"), val_at=(82, 59, "left"),
           fields=dict(R10K, Notes="T1IN (ESP_TX) pull-up: radio sees idle mark while the ESP32 boots (GPIO3 high-Z) "
                                   "or is absent, and when no GPS feeds the R20 bypass (REQ-16)"))
s.wire((80, 52), R2.pin(1))
s.wire(R2.pin(2), (80, 62))
# R03 HW-086 (REQ-25): GPS_TX probe pad TP4 removed
# ESP32 sockets
J3 = s.add(PROJECT + ":ESP32C3_SuperMini_IORow", "J3", "SuperMini LEFT row (IO5..IO21)", 24, 92, ref_at=(18, 88.5, "left"), **V_ESP_SOCK,
           val_at=(18, 109.5, "left"), fields=dict(SOCK8, Footprint=PROJECT + ":ESP32-C3_SuperMini_Socket_IO-Row",
                                                    Notes=SOCK8["Notes"] + "; LEFT row (USB-C up, component side), 15.24 mm from J2 "
                                                          "per sources - confirm on received part"))
J2 = s.add(PROJECT + ":ESP32C3_SuperMini_5VRow", "J2", "SuperMini RIGHT row (5V..IO0)", 24, 116, ref_at=(18, 112.5, "left"), **V_ESP_SOCK,
           val_at=(18, 133.5, "left"), fields=dict(SOCK8, Footprint=PROJECT + ":ESP32-C3_SuperMini_Socket_5V-Row_Outline",
                                                    Notes=SOCK8["Notes"] + "; RIGHT row (USB-C up, component side); footprint "
                                                          "carries module outline 22.52x18.00 + antenna keep-out"))
assert J3.pin(1) == (28, 92), J3.pin(1)
s.wire(U2.pin("R1OUT"), (60, 70), (60, 92), J3.pin(1))
s.label("ESP_RX", 62, 70)
s.wire(J3.pin(2), (36, 94))
s.label("ESP_TX2", 36, 94)
# R02 (HW-045): ESP_RX / ESP_TX2 / ESP_RX2 shared with the assembled ESP32-C3-MINI-1 (sheet ESP32 (assembled))
s.wire((36, 94), (48, 94))
s.hlabel("ESP_TX2", 48, 94, 0, "input")
s.wire((60, 76), (64, 76))
s.hlabel("ESP_RX", 64, 76, 0, "output")
s.wire(J3.pin(3), (36, 96))
s.label("ESP_RX2", 36, 96)
s.wire((36, 96), (48, 96))
s.hlabel("ESP_RX2", 48, 96, 0, "output")
for n in (4, 5, 7, 8):
    s.nc(J3.pin(n))
# REQ-16: J3.6 = SuperMini IO10 -> GPS_RX (GPS configuration)
s.wire(J3.pin(6), (46, 102))
s.label("GPS_RX", 30, 102)
s.hlabel("GPS_RX", 46, 102, 0, "output")
s.pwr("+3V3", 40, 76)
R4 = s.add("Device:R", "R4", "2.2k", 46, 80, 90, ref_at=(46, 77.5, "center"), val_at=(46, 82.5, "center"), fields=R2K2)
D6 = s.add("Device:LED", "D6", "RED RADIO", 55, 80, 180, ref_at=(55, 77.5, "center"), val_at=(55, 83, "center"),
           fields=dict(LEDR, Notes="Radio data LED: cathode on idle-high ESP_RX (R1OUT), lights on low bits"))
s.wire((40, 76), (40, 80), R4.pin(1))
s.wire(R4.pin(2), D6.pin("A"))
s.wire(D6.pin("K"), (60, 80))
# R03 HW-086 (REQ-25): ESP_RX probe pad TP7 removed
s.nc(J2.pin(1))
s.wire(J2.pin(2), (32, 118))
s.pwr("GND", 32, 118, 90)
s.wire(J2.pin(3), (58, 120))
s.pwr("+3V3", 48, 116)
s.wire((48, 116), (48, 120))
C11 = s.add("Device:C", "C11", "10uF", 52, 123, ref_at=(54, 122, "left"), val_at=(54, 124, "left"), fields=C10U)
C12 = s.add("Device:C", "C12", "100nF", 60, 123, ref_at=(62, 122, "left"), val_at=(62, 124, "left"), fields=C100N)
s.wire((60, 120), C12.pin(1))
s.wire((58, 120), (60, 120))
for c in (C11, C12):
    s.pwr("GND", c.pin(2)[0], 128, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 128))
s.nc(J2.pin(6))
# R03 (HW-073, REQ-18): OLED removed -> J2.7 (IO1) / J2.8 (IO0) unused again
s.nc(J2.pin(7))
s.nc(J2.pin(8))
# REQ-16: J2.4 = SuperMini IO4 (UART RX from the GPS), J2.5 = IO3 (UART TX -> T1IN, radio RX)
s.wire(J2.pin(4), (31, 122))
s.label("GPS_TX", 31, 122)
s.wire(J2.pin(5), (31, 124))
s.label("ESP_TX", 31, 124)
s.text(
    "NOTES (RS232 / modules)\n"
    "1. Channel 1 RX: DB15-7 radio TX (RS232) -> R1IN -> R1OUT (TTL) -> ESP32-C3 GPIO5 (UART RX).\n"
    "   R1IN has internal ~5k pull-down: with radio absent R1OUT idles high. With ESP32 absent R1OUT drives only D6.\n"
    "2. Channel 1 TX (R02, REQ-16): GPS TX (NMEA 9600, J4.3 or U6) -> GPS_TX -> ESP32 GPIO4 (UART RX); ESP32 GPIO3\n"
    "   (UART TX) -> ESP_TX -> T1IN -> T1OUT -> DB15-15 radio RX. ESP32 GPIO10 -> GPS_RX -> GPS RX (J4.2 / U6) for\n"
    "   GPS configuration. R2 10k holds T1IN at idle mark while the ESP32 boots or is absent. R20 0R (DNP) bridges\n"
    "   GPS_TX -> T1IN ONLY in variants without an ESP32 (GPSONLY_*); never fitted with an ESP32 (two drivers).\n"
    "   Firmware: the ESP32-C3 has 2 HW UARTs; radio RX (GPIO5) + radio TX (GPIO3), GPS (GPIO4/10) and port 2\n"
    "   (GPIO6/7) need 3 -> one link runs as a software UART at 9600 baud. GPIO20/21 (U0) stay free (boot log).\n"
    "3. Channel 2 = RS232 port 2 on J5 (REQ-11): ESP32 GPIO6 (UART TX) -> T2IN -> T2OUT -> J5-1 TX;\n"
    "   J5-2 RX -> R2IN -> R2OUT -> ESP32 GPIO7 (UART RX). R5 10k holds T2IN high (GPIO6 high-Z at reset, absent in\n"
    "   variant A) -> port 2 idles at mark. R2IN internal ~5k pull-down. C6-C9 = 0.1uF for 3.0-3.6 V VCC.\n"
    "4. Data LEDs sink from the idle-high TTL line through 2.2k: off at idle, blink on data, ~0.6 mA load when low.\n"
    "5. ESP32-C3 SuperMini is fed on its 3V3 pin from this board's buck; its 5V pin is NOT connected. R03: J2/J3/J4\n"
    "   fitted by default with U3 / U6 (HW-074); plug a module only after removing its REMOVE FOR MODULE parts (REQ-21).\n"
    "   Do not power the radio side while USB-C is plugged in (dual supply). Antenna end of module at board edge.\n"
    "6. C13/C14 decouple the GPS socket supply (HW002-F04); C11/C12 the ESP32 socket supply.\n"
    "7. SuperMini (local shop A0755) seen from component side, USB-C up: J2 5V..IO0 = RIGHT row, J3 IO5..IO21 = LEFT\n"
    "   row, 15.24 mm apart (per sources, confirm on received part); antenna end opposite USB-C. GPS: Robotistan 12028.",
    84, 96, 1.27)

# ======================= CONNECTOR SHEET =======================
s = cn
s.text("RADIO CONNECTOR J1 - DA-15 male (to radio option port via 1:1 M/F cable)", 12, 22, 2, True)
s.text("TEST PADS", 98, 46, 1.5, True)
s.text("MECHANICAL / USER-SUPPLIED MODULES", 86, 76, 1.5, True)
s.text("RS232 PORT 2 - J5 (REQ-11)", 12, 97, 1.5, True)
J1 = s.add("Connector:DA15_Pins_MountingHoles", "J1", "DA-15 male R/A", 60, 70, ref_at=(58, 46, "left"),
           val_at=(58, 48, "left"),
           fields=P(PROJECT + ":DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB",
                    "D-SUB-DR-15PCG-AB", "XUNPU", "C19077347", "Extended", "D15P33E4GV00LF (Amphenol ICC)", "C3139986",
                    "JLC 3182", "D-Sub DA-15 male, right angle, PCB THT, 2 rows",
                    notes="Radio manual p.1-6: 1 GND, 2 SW 13.2V (1A max), 7 RS232 TX out, 15 RS232 RX in. "
                          "Footprint per XUNPU drawing DR15M: 2.77/2.84, hole 1.09, board-locks 3.20 at 33.32 (SH = CHASSIS_GND), "
                          "8.08 flange-to-row",
                    dropin="not drop-in verified (Amphenol drawing not available)"))
assert J1.pin(1) == (54, 84), J1.pin(1)
s.wire(J1.pin(1), (44, 84))
s.pwr("GND", 44, 84)
s.wire(J1.pin(2), (34, 80))
s.pwr("VIN_RAW", 34, 76)
s.wire((34, 76), (34, 80))
s.pwr("PWR_FLAG", 42, 76)
s.wire((42, 76), (42, 80))
s.wire(J1.pin(7), (24, 60))
s.hlabel("RADIO_TX_232", 24, 60, 180, "output")
s.wire(J1.pin(15), (48, 58), (48, 54), (24, 54))
s.hlabel("RADIO_RX_232", 24, 54, 180, "input")
s.wire(J1.pin("SH"), (60, 90), (74, 90))
s.wire((60, 90), (60, 92))
s.pwr("CHASSIS_GND", 60, 92, va=(53, 93.5, "center"))
R6 = s.add("Device:R", "R6", "0R", 68, 93, ref_at=(70, 92, "left"), val_at=(70, 94, "left"),
           fields=P(FP_R, "0603WAF0000T5E", "UNI-ROYAL", "C21189", "Basic", "RC0603JR-070RL (YAGEO)", "C95177",
                    "JLC 14046044", "Resistor 0 ohm jumper 0603",
                    notes="Single-point GND-CHASSIS_GND bond next to J1 (G0.5 PCB-1), removable"))
s.pwr("GND", 68, 96)
s.wire(R6.pin(2), (68, 96))
s.pwr("PWR_FLAG", 74, 90)
s.text("R6 = single-point GND-CHASSIS_GND bond near J1, removable", 71, 99, 1.27)
for n in (3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14):
    s.nc(J1.pin(n))
s.text("<- pin 2 = SW 13.2 V", 64, 79.3, 1.27)
s.text("<- pin 7 = RS232 TX from radio", 64, 59.3, 1.27)
s.text("<- pin 15 = RS232 RX into radio", 64, 57.3, 1.27)
TPF = {"Footprint": "TestPoint:TestPoint_Pad_1.5x1.5mm", "Description": "SMD probe pad 1.5x1.5 mm (no BOM part)"}
# R03 HW-086 (REQ-25): radio probe pads TP5 / TP6 (and their GND pad TP9) removed; J1 pins are the probe points
s.pwr("VIN", 102, 54)
s.wire((102, 54), (102, 58))
s.add("Connector:TestPoint", "TP1", "VIN", 102, 58, 180, ref_at=(105, 59.5, "center"), val_at=(105, 61.5, "center"),
      in_bom=False, fields=TPF)
s.pwr("+3V3", 116, 54)
s.wire((116, 54), (116, 58))
s.add("Connector:TestPoint", "TP2", "3V3", 116, 58, 180, ref_at=(119, 59.5, "center"), val_at=(119, 61.5, "center"),
      in_bom=False, fields=TPF)
s.add("Connector:TestPoint", "TP3", "GND", 130, 58, ref_at=(131.5, 53, "left"), val_at=(131.5, 55, "left"),
      in_bom=False, fields=TPF)
s.wire((130, 58), (130, 60))
s.pwr("GND", 130, 60)
# R03 HW-086 (REQ-25): TP4-TP9 / TP12 removed; one PCB test group TP1 VIN, TP2 3V3, TP3 GND, TP10 TX0, TP11 RX0
s.text("Test group: TP1 VIN, TP2 3V3, TP3 GND (GND of the group), TP10 TX0 / TP11 RX0 (ESP32 page)", 102, 66, 1.27)
J5 = s.add("Connector:Conn_01x03_Pin", "J5", "RS232 port 2", 36, 104, ref_at=(30, 100.2, "left"), val_at=(30, 109, "left"),
           fields=P("Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "2.54-1*3P", "BOOMELE", "C49257",
                    "Extended", "HX PZ2.54-1x3P ZZ (hanxia)", "C32713269", "JLC 412899",
                    "Pin header 1x3 2.54 mm male vertical THT: 1 TX (RS232 out), 2 RX (RS232 in), 3 GND",
                    dropin="drop-in (1x3 2.54 mm straight header)"))
assert J5.pin(1) == (40, 102), J5.pin(1)
s.wire(J5.pin(1), (56, 102))
s.hlabel("RS232_TX2", 56, 102, 0, "input")
s.wire(J5.pin(2), (56, 104))
s.hlabel("RS232_RX2", 56, 104, 0, "output")
s.wire(J5.pin(3), (46, 106))
s.pwr("GND", 46, 106)
s.text("1 TX out / 2 RX in / 3 GND (board side;\nPC needs null-modem TX<->RX crossover)", 50, 107.5, 1.27)
for i, x in enumerate((90, 102, 114, 126), 1):
    h = s.add("Mechanical:MountingHole_Pad", "H%d" % i, "M3", x, 82, in_bom=False, ref_at=(x + 2, 81, "left"),
          val_at=(x + 2, 83, "left"),
          fields={"Footprint": "MountingHole:MountingHole_3.2mm_M3_Pad_Via",
                  "Description": "M3 mounting hole, 3.2 mm PTH, on CHASSIS_GND (G0.5 PCB-1)"})
    s.wire(h.pin(1), (x, 88))
    s.pwr("CHASSIS_GND", x, 88, hide_val=True)
s.add(PROJECT + ":Module_UserSupplied", "M1", "ESP32-C3 SuperMini", 96, 106, dnp=True, ref_at=(89, 102.5, "left"),
      val_at=(96, 106, "center"),
      fields=dict(P("", "ESP32-C3 SuperMini (Nologo/generic)", "generic", "", "USER-SUPPLIED", "-", "",
                    "AliExpress", "ESP32-C3 SuperMini 22.5x18 mm, USB-C, 2x8 pins 2.54 mm, plugs into J2+J3",
                    ds="https://www.espboards.dev/esp32/esp32-c3-super-mini/",
                    notes="USER-SUPPLIED - hand assembly; DNP in PCBA BOM, not in PnP (DFM-16)", lifecycle="n/a",
                    dropin="-")))
s.add(PROJECT + ":Module_UserSupplied", "M2", "GY-NEO6MV2", 126, 106, dnp=True, ref_at=(119, 102.5, "left"),
      val_at=(126, 106, "center"),
      fields=dict(P("", "GY-NEO6MV2 (u-blox NEO-6M) + 25x25 patch antenna", "generic", "", "USER-SUPPLIED", "-", "",
                    "AliExpress", "GPS module, 1x4 2.54 mm header VCC RX TX GND, plugs into J4",
                    ds="https://www.u-blox.com/en/product/neo-6-series",
                    notes="USER-SUPPLIED - hand assembly; DNP in PCBA BOM, not in PnP (DFM-16)", lifecycle="n/a",
                    dropin="-")))
s.text(
    "NOTES\n"
    "1. J1 shell (SH), J6 USB-C shell (ESP32 sheet, HW-093) and H1-H4 (M3 PTH) on CHASSIS_GND = perimeter ring (G0.5 PCB-1);\n"
    "   R6 0R bonds it to GND at one point (the only GND-CHASSIS_GND bond).\n"
    "2. Unused DB15 pins 3-6, 8-14 not connected. VIN_RAW = DB15-2 before fuse (power symbol, PWR_FLAG here).\n"
    "3. TP1-TP3, TP10, TP11 (REQ-25): 1.5x1.5 mm SMD probe pads, top side, no BOM line. J1 / J5 pins are the RS232 probe points.\n"
    "4. M1/M2 are BOM-only placeholders for the user-supplied modules (variants FULL_MOD / GPS_ASM / ESP_ASM / GPSONLY_MOD).\n"
    "5. J5 RS232 levels (+-5.5 V); port 2 idles at mark when ESP32 absent (GPSONLY_*). J5 TX/RX are board-side\n"
    "   names: a PC / USB-RS232 adapter needs a null-modem (TX<->RX crossover) cable (F-302).",
    12, 116, 1.27)

# ======================= ESP32 (ASSEMBLED) SHEET - R02 (HW-045, REQ-12/13) =======================
s = es
s.text("ESP32-C3-MINI-1 (assembled by default; J2/J3 sockets fitted too - plug a SuperMini only after REMOVE FOR MODULE)", 12, 22, 2, True)
s.text("USB-C (device, USB 2.0 FS) + ESD", 30, 40, 1.5, True)
s.text("RESET / EN (RC 10k / 1uF)", 66, 28, 1.5, True)
# HW-060 (HW058-09): -N4 is NRND (DS v2.2 Table 1-1, since v1.5 2024-06-05) -> -H4X (Recommended, JLC C41349510)
U3 = s.add(PROJECT + ":ESP32-C3-MINI-1", "U3", 'ESP32-C3-MINI-1-H4X', 120, 62, ref_at=(108, 39.5, "left"),
           val_at=(118.5, 83, "right"),
           fields=dict(P(PROJECT + ":ESP32-C3-MINI-1", 'ESP32-C3-MINI-1-H4X', "Espressif Systems", 'C41349510', "Extended",
                         'ESP32-C3-MINI-1-N4X (Espressif, -40..85 C, Recommended; JLC stock 0 on 2026-12-01)', 'C50390200', 'JLC 3624', 'ESP32-C3 (chip rev. v1.1, ESP32-C3FH4X) Wi-Fi 4 / BLE 5 module, 4 MB flash, -40..105 C, PCB antenna, 13.2x16.6x2.4 mm, 53 pads',
                         ds="https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf",
                         notes="Datasheet v2.2: Table 1-1 H4X = Recommended (N4 / H4 / H4-AZ NRND since DS v1.5, 2024-06-05); Table 3-1 pins, 4 strapping, 9 peripheral schematic, 11.1 land pattern (same 13.2x16.6 MINI footprint). Chip rev. v1.1: follow Espressif's compatibility advisory (ESP-IDF release that supports ESP32-C3 v1.1). Antenna end at a board edge, keep-out both layers (footprint zone); MSL 3",
                         dropin='drop-in (ESP32-C3-MINI-1-N4X: same module / pinout / land pattern, -40..85 C)'), Lifecycle='Active (Espressif Recommended)', Checked="2026-12-01"), **V_ESP)
assert U3.pin("3V3") == (120, 42) and U3.pin("EN") == (108, 46) and U3.pin("IO5") == (132, 46), U3.pin("EN")
# 3V3 + decoupling (DS fig. 9-1: 10 uF + 0.1 uF at pin 3)
# R03 (HW-073, REQ-21): U3 supply through R25 0R (remove for a SuperMini) -> local rail +3V3_ESP
s.pwr("+3V3", 104, 28)
s.wire((104, 28), (104, 30))
R25 = s.add("Device:R", "R25", "0R", 110, 30, 90, ref_at=(110, 27.8, "center"), val_at=(110, 32.2, "center"),
            fields=dict(R0R, Notes="REMOVE FOR MODULE (REQ-21): U3 3V3 supply link +3V3 -> +3V3_ESP; remove when a "
                                   "SuperMini is plugged into J2/J3 (U3 then unpowered, R26-R31 removed too)"), **V_ESP)
s.wire((104, 30), R25.pin(1))
s.wire(R25.pin(2), (128, 30))
s.wire((120, 30), U3.pin("3V3"))
s.wire((128, 30), (128, 28))
s.pwr("+3V3_ESP", 128, 28)
s.pwr("PWR_FLAG", 124, 30)
s.wire((120, 34), (150, 34))
C18 = s.add("Device:C", "C18", "10uF", 142, 37, ref_at=(144, 36, "left"), val_at=(144, 38, "left"),
            fields=dict(C10U, Notes="U3 3V3 bulk (DS fig. 9-1 C1 10 uF), at pin 3"), **V_ESP)
C19 = s.add("Device:C", "C19", "100nF", 150, 37, ref_at=(152, 36, "left"), val_at=(152, 38, "left"),
            fields=dict(C100N, Notes="U3 3V3 HF decoupling (DS fig. 9-1 C2 0.1 uF), closest to pin 3"), **V_ESP)
for c in (C18, C19):
    s.wire(c.pin(2), (c.pin(1)[0], 42))
    s.pwr("GND", c.pin(1)[0], 42, hide_val=True)
s.wire(U3.pin("GND"), (120, 84))
s.pwr("GND", 120, 84)
# EN: R9 10k pull-up + C20 1 uF (DS 9: RC delay R = 10k, C = 1 uF) + SW1 RESET to GND
s.wire(U3.pin("EN"), (75, 46))
s.label("ESP_EN", 94, 46)
s.pwr("+3V3_ESP", 90, 35)
R9 = s.add("Device:R", "R9", "10k", 90, 41, ref_at=(92, 40, "left"), val_at=(92, 42, "left"),
           fields=dict(R10K, Notes="EN pull-up of the RC delay (ESP32-C3-MINI-1 DS 9: R = 10k)"), **V_ESP)
s.wire((90, 35), R9.pin(1))
s.wire(R9.pin(2), (90, 46))
C20 = s.add("Device:C", "C20", "1uF", 75, 50, ref_at=(76.5, 48.5, "left"), val_at=(76.5, 50.3, "left"),
            fields=dict(C1U, Notes="EN delay cap (DS 9: C = 1 uF -> tau 10 ms > 3V3 rise)"), **V_ESP)
s.wire((75, 46), C20.pin(1))
s.wire(C20.pin(2), (75, 57))
s.pwr("GND", 75, 57, hide_val=True)
SW1 = s.add("Switch:SW_Push", "SW1", "RESET", 84, 50, ref_at=(81.5, 52.6, "center"), val_at=(85.5, 52.6, "center"),
            fields=dict(SW_TACT, Notes="RESET: pulls EN low"), **V_ESP)
assert SW1.pin(1) == (80, 50), SW1.pin(1)
s.wire((80, 46), SW1.pin(1))
s.wire(SW1.pin(2), (88, 54))
s.pwr("GND", 88, 54, hide_val=True)
# GPIO2 strap pull-up (DS Table 4-3 note 2: recommended high)
R12 = s.add("Device:R", "R12", "10k", 100, 50, 90, ref_at=(100, 48, "center"), val_at=(100, 52.2, "center"),
            fields=dict(R10K, Notes="GPIO2 strap pull-up (DS Table 4-3 note 2: pull up against glitches)"), **V_ESP)
s.wire(R12.pin(2), U3.pin("IO2"))
s.pwr("+3V3_ESP", 95, 50, 90, va=(93, 47.6, "center"))
s.wire((95, 50), R12.pin(1))
# R03 (HW-073, REQ-18): GPIO0 / GPIO1 unused after the OLED removal -> no-connect (free in firmware)
for nm in ("IO0", "IO1"):
    s.nc(U3.pin(nm))
# R03 (HW-073, REQ-21): every shared U3 signal goes through a series 0R (block "REMOVABLE ISOLATION" below); the U3
# side of each link is a local net U3_IOx, the shared side keeps its hierarchical port name (REQ-16 GPIO map)
ISO_U3 = (("IO3", "ESP_TX", "output", "R26"), ("IO4", "GPS_TX", "input", "R27"), ("IO10", "GPS_RX", "output", "R31"),
          ("IO5", "ESP_RX", "input", "R28"), ("IO6", "ESP_TX2", "output", "R29"), ("IO7", "ESP_RX2", "input", "R30"))
for nm, net, shape, ref in ISO_U3[:3]:
    pt = U3.pin(nm)
    s.wire(pt, (100, pt[1]))
    s.label("U3_" + nm, 100, pt[1])
for nm, net, shape, ref in ISO_U3[3:]:
    pt = U3.pin(nm)
    s.wire(pt, (136, pt[1]))
    s.label("U3_" + nm, 136, pt[1])
s.text("REMOVABLE ISOLATION - REMOVE FOR MODULE (REQ-21)", 112, 90, 1.5, True)
for i, (nm, net, shape, ref) in enumerate(sorted(ISO_U3, key=lambda t: int(t[0][2:]))):
    y = 96 + 6 * i
    r = s.add("Device:R", ref, "0R", 126, y, 90, ref_at=(126, y - 1.9, "center"), val_at=(126, y + 1.9, "center"),
              fields=dict(R0R, Notes="REMOVE FOR MODULE (REQ-21): series link U3 GPIO%s <-> shared net "
                                                    "%s; remove with R25 when a SuperMini is plugged" % (nm[2:], net)),
              **V_ESP)
    s.wire((114, y), r.pin(1))
    s.label("U3_" + nm, 114, y)
    s.wire(r.pin(2), (140, y))
    s.hlabel(net, 140, y, 0, {"output": "output", "input": "input"}[shape])
s.text("U3 side -> shared nets; all 0R 0603 (C21189), next to U3", 112, 131.5, 1.27)
s.text(
    "REMOVE FOR MODULE (silkscreen list U3 block):\n"
    "R25 R26 R27 R28 R29 R30 R31\n"
    "\n"
    "Remove these 7 parts before plugging an ESP32-C3\n"
    "SuperMini into J2/J3: U3 is then unpowered and has\n"
    "no link to +3V3 or any shared net (no back-feed\n"
    "through its I/O ESD diodes). All U3 strap / EN\n"
    "pull-ups sit on +3V3_ESP behind R25.\n"
    "USB-C J6 / U4 / D7 / D8 / U5 LDO may stay: J6\n"
    "then only feeds +3V3 through U5 (source-only OR,\n"
    "Power note 12); remove D7 to disable it.", 156, 94, 1.27)
# U0TXD/U0RXD probe pads (boot log, UART download fallback)
TPF2 = {"Footprint": "TestPoint:TestPoint_Pad_1.5x1.5mm", "Description": "SMD probe pad 1.5x1.5 mm (no BOM part)"}
s.wire(U3.pin("TXD0/IO21"), (140, 54))
s.add("Connector:TestPoint", "TP10", "U0TX", 140, 54, 270, ref_at=(144, 54, "left"), val_at=(148, 54, "left"),
      in_bom=False, fields=TPF2)
s.wire(U3.pin("RXD0/IO20"), (140, 56))
s.add("Connector:TestPoint", "TP11", "U0RX", 140, 56, 270, ref_at=(144, 56, "left"), val_at=(148, 56, "left"),
      in_bom=False, fields=TPF2)
# GPIO8 / GPIO9 strap pull-ups to a short +3V3 bus, BOOT button on GPIO9 (DS Table 4-3: download = IO8 1, IO9 0)
R11 = s.add("Device:R", "R11", "10k", 141, 62, 90, ref_at=(141, 60, "center"), val_at=(141, 64.2, "center"),
            fields=dict(R10K, Notes="GPIO8 strap pull-up (must be 1 for USB/UART download, DS Table 4-3)"), **V_ESP)
R10 = s.add("Device:R", "R10", "10k", 141, 70, 90, ref_at=(141, 68, "center"), val_at=(141, 72.2, "center"),
            fields=dict(R10K, Notes="GPIO9 BOOT strap pull-up (DS fig. 9-1 R8 10k): 1 = SPI boot"), **V_ESP)
s.wire(U3.pin("IO8"), R11.pin(1))
s.wire(U3.pin("IO9"), (136, 66), (136, 70), R10.pin(1))
s.wire(R11.pin(2), (156, 62), (156, 70), R10.pin(2))
s.pwr("+3V3_ESP", 156, 58)
s.wire((156, 58), (156, 62))
s.label("ESP_BOOT", 136, 68, 90)
SW2 = s.add("Switch:SW_Push", "SW2", "BOOT", 136, 76, 90, ref_at=(139.5, 75, "center"), val_at=(139.5, 77.5, "center"),
            fields=dict(SW_TACT, Notes="BOOT: hold low during reset -> joint download boot (USB-Serial-JTAG / UART0)"),
            **V_ESP)
s.wire((136, 70), SW2.pin(2))
s.wire(SW2.pin(1), (136, 82))
s.pwr("GND", 136, 82, hide_val=True)
# USB-C receptacle J6 (device: CC1/CC2 5.1k Rd), ESD U4, series R15/R16 (DS fig. 9-1 R4/R6 = 0 ohm)
J6 = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J6", "USB-C", 46, 68, ref_at=(38, 47, "left"), val_at=(38, 49, "left"),
           fields=P("Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "TYPE-C-31-M-12", "Korean Hroparts Elec",
                    "C165948", "Extended", "USB-TYPE-C-018 (DEALON)", "C2927038", "JLC 382071",
                    "USB Type-C receptacle 16P, USB 2.0, SMD + 4 THT shell tabs, right angle, 7.35 mm",
                    ds="https://www.lcsc.com/datasheet/C165948.pdf",
                    notes="Shell (SH) on CHASSIS_GND = ring (HW-093, user 2026-12-14; USB shield to chassis, GND only via R6); "
                          "GND pins A1/A12/B1/B12 on GND. HRO footprint: shell tab 0.27 mm from the GND pads (documented DRC "
                          "exception); VBUS powers the option",
                    dropin="not drop-in verified (DEALON C2927038 footprint not compared)"), **V_ESP)
assert J6.pin("A4") == (58, 56) and J6.pin("A7") == (58, 66) and J6.pin("B6") == (58, 72), J6.pin("A4")
s.wire((58, 56), (58, 50), (72, 50))
s.pwr("VBUS", 66, 46)
s.wire((66, 46), (66, 50))
s.pwr("PWR_FLAG", 62, 50, 180, va=(62, 54, "center"))
R13 = s.add("Device:R", "R13", "5.1k", 63, 60, 90, ref_at=(61.5, 58.6, "center"), val_at=(65.5, 58.6, "center"),
            fields=dict(R5K1, Notes="CC1 Rd 5.1k (USB Type-C device / sink)"), **V_ESP)
R14 = s.add("Device:R", "R14", "5.1k", 64, 64, 90, ref_at=(62.5, 65.4, "center"), val_at=(66.5, 65.4, "center"),
            fields=dict(R5K1, Notes="CC2 Rd 5.1k (own resistor per CC pin, Type-C spec)"), **V_ESP)
s.wire(J6.pin("A5"), R13.pin(1))
s.wire(J6.pin("B5"), (60, 62), (60, 64), R14.pin(1))
s.wire(R13.pin(2), (69, 60), (69, 64), R14.pin(2))
s.wire((69, 60), (69, 58))
s.pwr("GND", 69, 58, 180, hide_val=True)
s.wire(J6.pin("A7"), J6.pin("B7"))
s.wire(J6.pin("A6"), J6.pin("B6"))
s.nc(J6.pin("A8"))
s.nc(J6.pin("B8"))
s.wire(J6.pin("A1"), (46, 88))
s.pwr("GND", 46, 88)
# HW-093 (user 2026-12-14): J6 shell (SH) on CHASSIS_GND - the CHASSIS ring continues under J6 on F.Cu and B.Cu and
# touches the shell tabs; R6 stays the only GND-CHASSIS_GND bond. (Board file: this symbol is #PWR83, added by a
# direct edit; a full regeneration renumbers the later #PWR references.)
s.wire(J6.pin("SH"), (40, 88))
s.pwr("CHASSIS_GND", 40, 88, va=(40, 93.5, "center"))
U4 = s.add("Power_Protection:USBLC6-2SC6", "U4", "USBLC6-2SC6", 72, 68, ref_at=(74, 62.5, "left"), val_at=(74, 76.5, "left"),
           fields=P("Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6", "STMicroelectronics", "C7519", "Extended",
                    "USBLC6-2SC6 (UMW)", "C2687116", "JLC 37651",
                    "USB 2.0 ESD protection, 2 lines + VBUS, 3.5 pF, IEC 61000-4-2 8 kV contact, SOT-23-6",
                    ds="https://www.st.com/resource/en/datasheet/usblc6-2.pdf",
                    notes="Flow-through: I/O1 = D- (pins 1/6), I/O2 = D+ (pins 3/4); place at J6, before R15/R16",
                    dropin="drop-in (UMW USBLC6-2SC6, same SOT-23-6 pinout)"), **V_ESP)
s.wire((72, 50), U4.pin(5))
s.wire(U4.pin(2), (72, 78))
s.pwr("GND", 72, 78, hide_val=True)
s.wire(J6.pin("B7"), U4.pin(1))
s.wire(J6.pin("A6"), U4.pin(3))
s.label("USB_D-", 60, 68)
s.label("USB_D+", 60, 70)
R15 = s.add("Device:R", "R15", "0R", 96, 66, 90, ref_at=(96, 64, "center"), val_at=(96, 64, "center"), hide_val=True,
            fields=dict(R0R4, Notes="USB D- series position (DS fig. 9-1 R6 = 0 ohm); fit 22R if EMI requires"), **V_ESP)
R16 = s.add("Device:R", "R16", "0R", 96, 70, 90, ref_at=(96, 72.3, "center"), val_at=(96, 72.3, "center"), hide_val=True,
            fields=dict(R0R4, Notes="USB D+ series position (DS fig. 9-1 R4 = 0 ohm)"), **V_ESP)
s.wire(U4.pin(6), (86, 68), (86, 66), R15.pin(1))
s.wire(U4.pin(4), R16.pin(1))
s.wire(R15.pin(2), U3.pin("IO18/USB_D-"))
s.wire(R16.pin(2), U3.pin("IO19/USB_D+"))
s.label("USB_ESD_D-", 77, 68)
s.label("USB_ESD_D+", 77, 70)
s.label("ESP_D-", 100, 66)
s.label("ESP_D+", 100, 70)
s.text("R15/R16 0R (D-/D+ series)", 88, 74.5, 1.27)
s.text("USB D+/D- pair: USB 2.0 Full Speed 12 Mbit/s,\n90 ohm diff nominal, net class USB (DIF-08: FS,\n"
       "< 50 mm -> coupled pair, no controlled impedance)", 50, 96, 1.27)
s.text(
    "NOTES (assembled ESP32, REQ-12/REQ-13) - ESP32-C3-MINI-1 datasheet v2.2 (Espressif)\n"
    "1. U3 fitted in the default Full-assembled and ESP_ASM; SuperMini sockets J2/J3 in FULL_MOD / GPS_ASM\n"
    "   (or by hand after removing R25-R31, REQ-20/21); no ESP32 in GPSONLY_*.\n"
    "   U3 uses the SuperMini GPIOs: GPIO5 = UART RX from R1OUT (ESP_RX), GPIO6/7 = port 2 TX2/RX2\n"
    "   (REQ-11), GPIO4 = UART RX from the GPS (GPS_TX), GPIO3 = UART TX -> T1IN radio RX (ESP_TX), GPIO10 = GPS RX\n"
    "   (GPS_RX, REQ-16). 3 serial links on 2 HW UARTs -> one is a software UART (9600). GPIO20/21 free (boot log).\n"
    "   U3 reaches the shared nets only through R26-R31 and +3V3 only through R25 (REQ-21). GPIO0/GPIO1 unused (NC).\n"
    "2. Strapping (DS 4, Table 4-3): GPIO9 R10 10k pull-up + SW2 BOOT to GND (0 = download); GPIO8 R11 10k pull-up\n"
    "   (must be 1 for download); GPIO2 R12 10k pull-up (recommended). EN: R9 10k + C20 1 uF (DS 9) + SW1 RESET.\n"
    "3. Programming / debug: native USB-Serial-JTAG on GPIO18 (D-) / GPIO19 (D+) via J6 USB-C; hold BOOT, tap RESET\n"
    "   for download mode. U0TXD/U0RXD (boot log) on TP10/TP11. CC1/CC2 5.1k Rd each = USB device, 5 V only.\n"
    "4. U4 USBLC6-2SC6 at the connector (ESD on D+/D-/VBUS); J6 shell (SH) on CHASSIS_GND (ring; GND only via R6, HW-093).\n"
    "   USB pair segments USB_D+/-, USB_ESD_D+/-, ESP_D+/- = net class USB (diff pair, 90 ohm nominal).\n"
    "5. VBUS powers the board through D7 + U5 LDO (+ D8 TVS) on the Power sheet (REQ-13, notes 11-16 there); radio\n"
    "   and USB may be connected together (no back-feed beyond D7 leakage).\n"
    "6. Antenna: U3 antenna end at a board edge, copper keep-out both layers (footprint zone), no parts/traces\n"
    "   under the antenna; RS232 and buck away from the antenna (RF-B, PCB notes).",
    12, 102, 1.27)

# ======================= GNSS (ASSEMBLED) SHEET - R02 (HW-045, REQ-14) =======================
s = gn
s.text("ATGM336H-5N GNSS (assembled by default; J4 socket fitted too - plug a GY-NEO6MV2 only after REMOVE FOR MODULE)", 12, 22, 2, True)
s.text("ACTIVE-ANTENNA BIAS + RF (50 ohm) -> u.FL", 110, 40, 1.5, True)
U6 = s.add(PROJECT + ":ATGM336H-5N", "U6", "ATGM336H-5NR32", 100, 64, ref_at=(88, 46.5, "left"), val_at=(112, 46.5, "right"),
           fields=P("RF_GPS:ublox_MAX", "ATGM336H-5NR32", "ZHONGKEWEI", "C5117921", "Extended",
                    "ATGM336H-5N71 (ZHONGKEWEI) C2940946 / MAX-M10S-00B (u-blox) C4153167", "C2940946", "JLC 3415",
                    "BDS/GPS/GLONASS/Galileo/QZSS GNSS module, UART NMEA 9600, VCC 3.3 V +-10 % <26 mA, VCC_RF active "
                    "antenna supply with 50 mA short limit, LCC-18 10.1x9.7 mm",
                    ds="https://www.lcsc.com/datasheet/C5117921.pdf",
                    notes="ZKW user manual v1.0 2020-07-30: 2.4 pins, 2.5 ratings (Iant short 50 mA), 2.7.1 ref. "
                          "circuit (47 nH VCC_RF -> RF_IN), 2.8 (LDO ripple < 50 mVpp, 50 ohm RF). u-blox MAX footprint",
                    dropin="UNVERIFIED, needs bring-up: ATGM336H-5N71 (same ZKW LCC-18 family, pinout not checked on "
                           "its datasheet); MAX-M10S (pin map from the KiCad symbol only; needs R21 fitted for VCC_IO "
                           "and an external antenna current limiter - VCC_RF has none); L76K not checked"), **V_GPS)
assert U6.pin("VCC") == (88, 54) and U6.pin("RF_IN") == (112, 72) and U6.pin("TXD") == (88, 72), U6.pin("TXD")
# R03 (HW-073, REQ-21): U6 supply through FB1 600 ohm bead (filter + removable link) -> local rail +3V3_GNSS
s.pwr("+3V3", 80, 31)
FB1 = s.add("Device:FerriteBead", "FB1", "600R@100MHz", 80, 37, ref_at=(78, 36, "right"), val_at=(78, 38, "right"),
            fields=dict(FB600, Notes="REMOVE FOR MODULE (REQ-21): U6 VCC supply link +3V3 -> +3V3_GNSS and GNSS supply "
                                     "filter (buck ripple / ESP32 Wi-Fi noise). 200 mA rating >= 2x U6 worst case 76 mA "
                                     "(26 mA module + 50 mA VCC_RF antenna limit); DC drop <= 34 mV at 76 mA"), **V_GPS)
s.wire((80, 31), FB1.pin(1))
s.wire(FB1.pin(2), (80, 56))
s.wire((80, 43), (96, 43), (96, 41))
s.pwr("+3V3_GNSS", 96, 41)
s.pwr("PWR_FLAG", 90, 43)
for nm in ("VCC", "VBAT"):
    s.wire(U6.pin(nm), (80, U6.pin(nm)[1]))
# HW047-S2-01: pin 7 is reserved (leave floating) on the ATGM336H; R21 (DNP) feeds VCC_IO only for a MAX-M10S
R21 = s.add("Device:R", "R21", "0R", 84, 60, 90, ref_at=(84, 58.7, "center"), val_at=(84, 61.4, "center"),
            fields=dict(R0R4, Notes="Fit ONLY if a u-blox MAX-M10S replaces U6 (pin 7 = VCC_IO). ATGM336H: pin 7 reserved, "
                                    "leave floating (ZKW manual 2.4) -> DNP in every variant"), dnp=True)
s.wire((80, 56), (80, 60), R21.pin(1))
s.wire(R21.pin(2), U6.pin(7))
s.wire((80, 46), (66, 46))
C23 = s.add("Device:C", "C23", "10uF", 66, 49, ref_at=(64, 48, "right"), val_at=(64, 50, "right"),
            fields=dict(C10U, Notes="U6 VCC bulk (ZKW ref. 2.7.1: 10 uF)"), **V_GPS)
C24 = s.add("Device:C", "C24", "100nF", 74, 49, ref_at=(72, 48, "right"), val_at=(72, 50, "right"),
            fields=dict(C100N, Notes="U6 VCC HF decoupling, at pin 8"), **V_GPS)
for c in (C23, C24):
    s.wire(c.pin(2), (c.pin(1)[0], 54))
    s.pwr("GND", c.pin(1)[0], 54, hide_val=True)
R17 = s.add("Device:R", "R17", "10k", 78, 64, 90, ref_at=(78, 62.5, "center"), val_at=(78, 65.8, "center"),
            fields=dict(R10K, Notes="ON/OFF pull-up: module always on (pin 5 active-low shutdown); EXTINT on MAX-M10S"),
            **V_GPS)
s.pwr("+3V3_GNSS", 73, 64, 90, va=(66.5, 64, "center"))
s.wire((73, 64), (75, 64))
s.wire(R17.pin(2), U6.pin("ON/~{OFF}"))
s.nc(U6.pin("~{RESET}"))
# REQ-16: RXD driven by ESP32 GPIO10 (GPS_RX); R22 pull-up keeps it idle when the ESP32 boots or is absent (R1-07)
# R03 (HW-073, REQ-21): R33 (RXD) / R32 (TXD) series 0R, removable; U6 side = local nets U6_RXD / U6_TXD
s.wire(U6.pin("RXD"), (49, 68))
s.label("U6_RXD", 51, 68)
R33 = s.add("Device:R", "R33", "0R", 46, 68, 90, ref_at=(46, 64.4, "center"), val_at=(46, 66.1, "center"),
            fields=dict(R0R, Notes="REMOVE FOR MODULE (REQ-21): series link shared GPS_RX (ESP32 GPIO10) -> U6 RXD; "
                                   "remove with FB1 / R32 when a GY-NEO6MV2 is plugged into J4"), **V_GPS)
s.wire(R33.pin(1), (38, 68))
s.hlabel("GPS_RX", 38, 68, 180, "input")
R22 = s.add("Device:R", "R22", "10k", 60, 65, ref_at=(58, 64, "right"), val_at=(58, 66, "right"),
            fields=dict(R10K, Notes="U6 RXD idle pull-up (GPIO10 high-Z at boot, no ESP32 in GPSONLY_ASM; ZKW manual "
                                    "gives no internal pull-up)"), **V_GPS)
s.pwr("+3V3_GNSS", 60, 59)
s.wire((60, 59), R22.pin(1))
s.wire(R22.pin(2), (60, 68))
s.nc(U6.pin("1PPS"))                       # R03 HW-086 (REQ-25): 1PPS probe pad TP12 removed, pin left open
s.wire(U6.pin("TXD"), (49, 72))
s.label("U6_TXD", 51, 72)
R32 = s.add("Device:R", "R32", "0R", 46, 72, 90, ref_at=(46, 73.9, "center"), val_at=(46, 75.6, "center"),
            fields=dict(R0R, Notes="REMOVE FOR MODULE (REQ-21): series link U6 TXD -> shared GPS_TX (ESP32 GPIO4, D5, "
                                   "R20); remove with FB1 / R33 when a GY-NEO6MV2 is plugged into J4"), **V_GPS)
s.wire(R32.pin(1), (38, 72))
s.hlabel("GPS_TX", 38, 72, 180, "output")
s.text("NMEA 9600 -> ESP32 GPIO4 (REQ-16; R20 bypass to T1IN\nonly without ESP32); shared with J4 pin 3 / pin 2", 34, 78.5, 1.27)
s.text(
    "REMOVE FOR MODULE (silkscreen list U6 block):\n"
    "FB1 R32 R33\n"
    "Remove these 3 parts before plugging a GY-NEO6MV2\n"
    "into J4: U6 is then unpowered and has no link to\n"
    "+3V3 or GPS_TX / GPS_RX. VCC_RF / antenna bias\n"
    "(R19, L2, J7) is fed from U6 itself: no other path.", 12, 30, 1.27)
for pin in (13, 15, 16, 17, 18):
    s.nc(U6.pin(pin))
s.wire(U6.pin("GND"), (100, 80))
s.pwr("GND", 100, 80)
# active antenna bias: VCC_RF (module 3.3 V output, internal 50 mA short limit + open/short detection) -> R19 -> L2
R19 = s.add("Device:R", "R19", "10R", 118, 54, 90, ref_at=(118, 51.8, "center"), val_at=(118, 56.2, "center"),
            fields=dict(R10R4, Notes="Antenna bias enable (remove for a DC-shorted passive antenna) and bias-current sense "
                                     "point (0.15 V at 15 mA). NOT a current limiter: the limit is the ATGM336H internal "
                                     "50 mA VCC_RF limit; a MAX-M10S alternate would need an external limiter"), **V_GPS)
s.wire(U6.pin("VCC_RF"), R19.pin(1))
s.wire(R19.pin(2), (138, 54))
s.label("ANT_BIAS", 124, 54)
C27 = s.add("Device:C", "C27", "100nF", 130, 57, ref_at=(132, 56, "left"), val_at=(132, 58, "left"),
            fields=dict(C100N4, Notes="RF choke cold-end bypass (ZKW ref. C2 0.1 uF on VCC_RF)"), **V_GPS)
s.wire((130, 54), C27.pin(1))
s.wire(C27.pin(2), (130, 62))
s.pwr("GND", 130, 62, hide_val=True)
L2 = s.add("Device:L", "L2", "27nH", 138, 63, ref_at=(140, 62, "left"), val_at=(140, 64, "left"),
           fields=P("Inductor_SMD:L_0402_1005Metric", "LQG15HS27NJ02D", "Murata", "C12669", "Extended",
                    "SDCL1005C27NJTDF (Sunlord)", "C18830", "JLC 53188",
                    "RF inductor 27nH 5% 0402 multilayer, 350 mA, SRF >= 1.7 GHz",
                    ds="https://www.murata.com/en-global/products/productdetail?partno=LQG15HS27NJ02%23",
                    notes="RF bias-T choke (HW046-R1-01): 27 nH, SRF above 1575 MHz -> still inductive, ~270 ohm at "
                          "L1 vs 50 ohm line (u-blox MAX-M10S IM uses 27 nH LQG15H); the ZKW reference 47 nH "
                          "(SRF ~1 GHz) would be capacitive at L1",
                    dropin="drop-in (Sunlord SDCL1005C27NJTDF 0402 27 nH, SRF 1.6 GHz, 300 mA)"), **V_GPS)
s.wire((138, 54), L2.pin(1))
s.wire(L2.pin(2), (138, 72))
# RF line U6 RF_IN -> pi match (C26 DNP, R18 0R, C25 DNP) -> u.FL J7; bias joins on the antenna side
s.wire(U6.pin("RF_IN"), (123, 72))
s.label("GNSS_RF_IN", 113, 72)
C26 = s.add("Device:C", "C26", "DNP", 120, 75, ref_at=(118, 76, "right"), val_at=(118, 78, "right"), fields=CDNP4, dnp=True)
s.wire((120, 72), C26.pin(1))
s.wire(C26.pin(2), (120, 80))
s.pwr("GND", 120, 80, hide_val=True)
R18 = s.add("Device:R", "R18", "0R", 126, 72, 90, ref_at=(126, 69.8, "center"), val_at=(126, 74.2, "center"),
            fields=dict(R0R4, Notes="RF-07 pi-match series position (0R; DC must pass for the antenna bias)"), **V_GPS)
s.wire(R18.pin(2), (146, 72))
C25 = s.add("Device:C", "C25", "DNP", 132, 75, ref_at=(134, 76, "left"), val_at=(134, 78, "left"), fields=CDNP4, dnp=True)
s.wire((132, 72), C25.pin(1))
s.wire(C25.pin(2), (132, 80))
s.pwr("GND", 132, 80, hide_val=True)
s.label("GNSS_ANT", 139, 72)
J7 = s.add("Connector:Conn_Coaxial", "J7", "u.FL", 150, 72, ref_at=(150, 67, "center"), val_at=(150, 69, "center"),
           fields=P("Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical", "U.FL-R-SMT-1(80)", "Hirose", "C88374",
                    "Extended", "GT-RF1125A-01G (G-Switch)", "C5299419", "JLC 432861",
                    "U.FL (IPEX gen 1) receptacle 50 ohm, 6 GHz, SMD vertical",
                    ds="https://www.hirose.com/product/document?clcode=CL0331-0471-0-80",
                    notes="GNSS antenna (active 3.3 V or passive); RF-07 manufacturer footprint; centre pin carries "
                          "the 3.3 V bias when R19 fitted",
                    dropin="likely drop-in (IPEX gen-1 2.0x2.0 mm) - verify G-Switch drawing"), **V_GPS)
assert J7.pin(1) == (146, 72), J7.pin(1)
s.wire(J7.pin(2), (150, 80))
s.pwr("GND", 150, 80, hide_val=True)
s.text("50 ohm GCPW: 1.2 mm / 0.2 mm gap on 1.6 mm FR-4 (est.),\nas short as possible (< 10 mm), RF-03..07", 112, 84, 1.27)
s.text(
    "NOTES (assembled GNSS, REQ-14) - ZHONGKEWEI ATGM336H-5NR32 user manual v1.0 (2020-07-30)\n"
    "1. U6 fitted in the default Full-assembled, GPS_ASM, GPSONLY_ASM; GY-NEO6MV2 on J4 in FULL_MOD / ESP_ASM /\n"
    "   GPSONLY_MOD (or by hand after removing FB1 / R32 / R33, REQ-20/21).\n"
    "   REQ-16: U6 TXD -> GPS_TX -> ESP32 GPIO4 (like J4 pin 3); ESP32 GPIO10 -> GPS_RX -> U6 RXD (like J4 pin 2),\n"
    "   R22 idles RXD high. Without ESP32 (GPSONLY_*) R20 bridges GPS_TX to T1IN. Never two drivers on GPS_TX.\n"
    "2. VCC = +3V3_GNSS behind FB1 + C23 10 uF / C24 100 nF (ref. 2.7.1; ripple < 50 mVpp, 2.8). R17 / R22 / R21 on\n"
    "   +3V3_GNSS too, so removing FB1 / R32 / R33 leaves U6 unpowered and off every shared net (REQ-21).\n"
    "   VBAT (pin 6) tied to VCC: no backup battery (REQ-14). Pin 7 reserved on the ATGM336H -> floating; R21 (DNP)\n"
    "   would feed VCC_IO for an unverified u-blox MAX-M10S alternate only. VCC 3.3 V +-10 % (ZKW 2.4).\n"
    "3. ON/OFF (pin 5, active-low shutdown) held high by R17; nRESET (pin 9) open (manual: leave floating if unused);\n"
    "   1PPS (pin 4) open (REQ-25, no probe pad). Pins 13/15/18 reserved, 16/17 = RXD1/TXD1 (2nd UART, unused) - all open.\n"
    "4. Antenna bias: module VCC_RF (pin 14, 3.3 V) has an internal 50 mA short-circuit limit and open/short\n"
    "   detection (GPTXT ANTENNA OK/OPEN/SHORT) - this is the REQ-14 limiter. R19 10R = bias enable / sense only\n"
    "   -> C27 bypass -> L2 27 nH choke -> antenna side of the RF line -> J7 centre pin. Passive antennas also work\n"
    "   (DC-open patch: no current; DC-shorted antenna: remove R19). RF_IN is DC-blocked inside the module (ref.\n"
    "   2.7.1 feeds VCC_RF straight into RF_IN through 47 nH; L2 = 27 nH because 47 nH is above its SRF at L1).\n"
    "5. RF-07 pi network C26 / R18 0R / C25 (shunts DNP) next to J7; 50 ohm GCPW from J7 to U6 pin 11, solid GND\n"
    "   below, via fence; keep the buck (SW node, L1) and the ESP32 antenna away. RF not measured (RF-09).",
    12, 96, 1.27)
# R02 (user 2026-12-01): user-supplied antenna items for the assembled-GNSS variants (BOM-only, no pins / footprint)
s.text("USER-SUPPLIED ANTENNA (Full-assembled / GPS_ASM / GPSONLY_ASM)", 120, 96, 1.5, True)
s.add(PROJECT + ":Module_UserSupplied", "M3", "Taoglas AA.162.301111", 135, 104, ref_at=(128, 100.5, "left"),
      val_at=(135, 104, "center"), **V_GPS,
      fields=dict(P("", "AA.162.301111", "Taoglas", "", "USER-SUPPLIED", "-", "", "DigiKey / Mouser",
                    "Active GPS/GLONASS antenna Taoglas Ulysses AA.162.301111, magnetic mount, 3 m RG174, SMA(M) "
                    "plug; supply 1.8-5.5 V, 5-23 mA (Mouser range), IP67, -40..85 C",
                    notes="USER-SUPPLIED - not assembled; DNP in the PCBA BOM, not in PnP (DFM-16). Fitted in the "
                          "variants with U6. 1.8 V minimum supply covers the HW076-06 bias margin (~2.92 V worst "
                          "case at the antenna). Check the current in the datasheet at bring-up (ATGM336H VCC_RF "
                          "limit 50 mA)",
                    lifecycle="n/a", dropin="-")))
s.add(PROJECT + ":Module_UserSupplied", "W1", "Taoglas CAB.011", 135, 114, ref_at=(128, 110.5, "left"),
      val_at=(135, 114, "center"), **V_GPS,
      fields=dict(P("", "CAB.011", "Taoglas", "", "USER-SUPPLIED", "-", "", "DigiKey 931-1098-ND",
                    "RF pigtail Taoglas CAB.011: U.FL (I-PEX MHF1) plug (mates J7) to SMA(F) bulkhead jack, "
                    "1.13 mm cable, 95 mm, 50 ohm",
                    notes="USER-SUPPLIED - hand-fitted into the enclosure; DNP in the PCBA BOM, not in PnP (DFM-16). "
                          "Carries the 3.3 V antenna bias (DC-through, no DC block)",
                    lifecycle="n/a", dropin="-")))

# Cover, Contents and TOP LEVEL (SCH-15) are drawn by docsheets.py
import docsheets
docsheets.cover(cv, TB, REPO, HERE)
docsheets.contents(ct)
extra = docsheets.top_level(root, cv, ct, pw, it, cn, root_uuid, es, gn)

# ======================= WRITE =======================
print("uuids kept/new:", keepuuid.apply_comps(OLD, (root, cv, ct, pw, it, cn, es, gn)))
for sh in (cv, ct, pw, it, cn, es, gn):
    with open(os.path.join(OUT, sh.filename), "w", encoding="utf8", newline="\n") as fh:
        fh.write(dump(sh.sexp(root_uuid, TB)) + "\n")
with open(os.path.join(OUT, root.filename), "w", encoding="utf8", newline="\n") as fh:
    fh.write(dump(root.sexp(root_uuid, TB, extra)) + "\n")
with open(os.path.join(OUT, PROJECT + ".kicad_sym"), "w", encoding="utf8", newline="\n") as fh:
    fh.write(projlib.lib_file(syms) + "\n")
with open(os.path.join(OUT, "sym-lib-table"), "w", encoding="utf8", newline="\n") as fh:
    fh.write('(sym_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "4021 project symbols"))\n)\n'
             % (PROJECT, PROJECT))
# project footprints are written by footprints.py (run from export.sh)
with open(os.path.join(OUT, "fp-lib-table"), "w", encoding="utf8", newline="\n") as fh:
    fh.write('(fp_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "ASELGATE_4021 project footprints"))\n)\n'
             % (PROJECT, PROJECT))
# HW-073: merge into the existing .kicad_pro (keeps the board / net-class sections written by pcb_build.py)
pro_path = os.path.join(OUT, PROJECT + ".kicad_pro")
if not os.path.exists(pro_path) and os.path.exists(os.path.join(REPO, "Hardware", PROJECT + ".kicad_pro")):
    pro_path_src = os.path.join(REPO, "Hardware", PROJECT + ".kicad_pro")
else:
    pro_path_src = pro_path
pro_old = json.load(open(pro_path_src, encoding="utf8")) if os.path.exists(pro_path_src) else {}
pro = {"meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
       "schematic": {"page_layout_descr_file": "hfa-title-block.kicad_wks",
                     "drawing": {"default_text_size": 50.0},
                     # one top-level sheet (the root = TOP LEVEL, HW-021); a second top-level sheet would rename
                     # every local net (/TOP LEVEL/...), so Cover/Contents are hierarchical sheets instead
                     "top_level_sheets": [{"filename": root.filename, "name": root.name, "uuid": root_uuid}]},
       "sheets": [[root_uuid, "Root"]] + [[sh.uuid, sh.name] for sh in (cv, ct, pw, it, cn, es, gn)],
       "text_variables": {}}
sch_old = pro_old.get("schematic", {})
sch_old.update(pro["schematic"])
pro_old.update(pro, schematic=sch_old)
with open(pro_path, "w", encoding="utf8", newline="\n") as fh:
    json.dump(pro_old, fh, indent=2)
    fh.write("\n")
print("ok")
