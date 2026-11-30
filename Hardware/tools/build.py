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

TB = dict(title="GPS Modul - AselGate APRS iGate", date="2026-11-30", rev="R01", company="",
          comments=["ASELGATE_4021", "Full / A / B by module fitting", "TA2DOU - Dogu", "TA2DOU - Dogu"])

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

# ======================= POWER SHEET =======================
s = pw
s.text("POWER INPUT & PROTECTION", 12, 22, 2, True)
s.text("3V3 BUCK REGULATOR (TI LMR51420, 1.1 MHz synchronous)", 86, 22, 2, True)
s.text("POWER LED", 178, 22, 2, True)
s.pwr("VIN_RAW", 16, 36)
s.wire((16, 36), (16, 40), (21, 40))
s.add(PROJECT + ":BOM_Item", "FC1", "Fuse 500mA F", 24, 29, dnp=True, ref_at=(17, 26.4, "left"), val_at=(24, 29, "center"),
      fields=P("", "5F.0500210000R1", "Xucheng Elec", "C3123", "Extended", "-", "", "JLC 4367",
               "Glass fuse 5x20 mm 500 mA fast-acting (5F series) 250 V, I2t 0.676 A2s, for holder F1",
               notes="HAND-INSERTED into F1 after PCBA (not placeable): order C3123 with the LCSC parts or locally; "
                     "DNP for PCBA, not in PnP", dropin="no alternate checked"))
F1 = s.add("Device:Fuse", "F1", "BLX-A 5x20 holder", 24, 40, 90, ref_at=(24, 36.5, "center"), val_at=(24, 43.5, "center"),
           fields=P(PROJECT + ":Fuseholder_5x20mm_EATS_BLX-A_P22.30mm", "5X20 BLX-A", "EATS", "C55232906", "Extended",
                    "BLX-A-B (XFCN) C41371862; JFH-BLX-A (JDT) C55141822", "C41371862", "JLC 450",
                    "5x20 PCB fuse holder with cover, pitch 22.30 mm, body 28.14x9.80x13.30 mm, THT (EATS drawing)",
                    notes="Holds fuse cartridge FC1. Footprint per EATS drawing C55232906 (pitch 22.30, pins centred, "
                          "pin section not dimensioned -> drill 1.5 mm)",
                    dropin="XFCN C41371862: drop-in likely (P=22.3 per LCSC, no drawing, unverified); "
                           "JDT C55141822: not drop-in verified (drawing pitch 22.0+-0.5, body 9.5 wide)"))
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
s.pwr("PWR_FLAG", 180, 38)
s.wire((180, 38), (180, 42))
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
    "1. F1 holder + FC1 fuse 500 mA fast 5x20: input ~0.19 A at 11 V (3V3 load <= 0.5 A peak, eta >= 80 %), 2.5x margin,\n"
    "   below radio DB15-2 limit 1 A. Inrush 100uF/15V I2t ~0.02 A2s << fuse 0.68 A2s. FC1 is hand-inserted after PCBA.\n"
    "2. D1 series Schottky = cheapest reverse-polarity protection (1 basic part). Drop ~0.35 V -> U1 VIN 10.65..14.65 V.\n"
    "3. D2 SMAJ18A input TVS (user decision 2026-11-30), pin 1 = K on VIN, after D1. 18 V standoff > 15 V max;\n"
    "   29.2 V clamp < U1 VIN 36 V operating / 38 V abs max (7.1, 7.3); C15/C16 50 V, C1 35 V.\n"
    "4. U1 LMR51420YDDCR (Y = 1.1 MHz, PFM at light load, Table 5). EN tied to VIN (Table 6-1, 8.3.3: allowed, EN <= VIN+0.3 V\n"
    "   always met); no UVLO divider: internal UVLO 3.89..4.5 V (7.5) << 10.65 V min. CBOOT C17 100 nF X7R 50 V (8.3.5, 9.2.2.7).\n"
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
J4 = s.add(PROJECT + ":GY-NEO6MV2_Socket", "J4", "GY-NEO6MV2 socket", 24, 58, ref_at=(18, 54.5, "left"),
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
s.nc(J4.pin(2))
s.wire(J4.pin(3), U2.pin("T1IN"))
s.wire(J4.pin(4), (34, 64))
s.pwr("GND", 34, 64)
s.label("GPS_TX", 40, 62)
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
           fields=dict(R10K, Notes="T1IN pull-up: radio sees idle mark when GPS not fitted (variant B)"))
s.wire((80, 52), R2.pin(1))
s.wire(R2.pin(2), (80, 62))
s.add("Connector:TestPoint", "TP4", "GPS_TX", 88, 62, ref_at=(89.5, 57, "left"), val_at=(89.5, 59, "left"),
      in_bom=False, fields={"Footprint": "TestPoint:TestPoint_Pad_1.5x1.5mm",
                            "Description": "SMD probe pad 1.5x1.5 mm (no BOM part)"})
# ESP32 sockets
J3 = s.add(PROJECT + ":ESP32C3_SuperMini_IORow", "J3", "SuperMini LEFT row (IO5..IO21)", 24, 92, ref_at=(18, 88.5, "left"),
           val_at=(18, 109.5, "left"), fields=dict(SOCK8, Footprint=PROJECT + ":ESP32-C3_SuperMini_Socket_IO-Row",
                                                    Notes=SOCK8["Notes"] + "; LEFT row (USB-C up, component side), 15.24 mm from J2 "
                                                          "per sources - confirm on received part"))
J2 = s.add(PROJECT + ":ESP32C3_SuperMini_5VRow", "J2", "SuperMini RIGHT row (5V..IO0)", 24, 116, ref_at=(18, 112.5, "left"),
           val_at=(18, 133.5, "left"), fields=dict(SOCK8, Footprint=PROJECT + ":ESP32-C3_SuperMini_Socket_5V-Row_Outline",
                                                    Notes=SOCK8["Notes"] + "; RIGHT row (USB-C up, component side); footprint "
                                                          "carries module outline 22.52x18.00 + antenna keep-out"))
assert J3.pin(1) == (28, 92), J3.pin(1)
s.wire(U2.pin("R1OUT"), (60, 70), (60, 92), J3.pin(1))
s.label("ESP_RX", 62, 70)
s.wire(J3.pin(2), (36, 94))
s.label("ESP_TX2", 36, 94)
s.wire(J3.pin(3), (36, 96))
s.label("ESP_RX2", 36, 96)
for n in range(4, 9):
    s.nc(J3.pin(n))
s.pwr("+3V3", 40, 76)
R4 = s.add("Device:R", "R4", "2.2k", 46, 80, 90, ref_at=(46, 77.5, "center"), val_at=(46, 82.5, "center"), fields=R2K2)
D6 = s.add("Device:LED", "D6", "RED RADIO", 55, 80, 180, ref_at=(55, 77.5, "center"), val_at=(55, 83, "center"),
           fields=dict(LEDR, Notes="Radio data LED: cathode on idle-high ESP_RX (R1OUT), lights on low bits"))
s.wire((40, 76), (40, 80), R4.pin(1))
s.wire(R4.pin(2), D6.pin("A"))
s.wire(D6.pin("K"), (60, 80))
s.add("Connector:TestPoint", "TP7", "ESP_RX", 44, 92, ref_at=(45.5, 88.3, "left"), val_at=(49.5, 88.3, "left"),
      in_bom=False, fields={"Footprint": "TestPoint:TestPoint_Pad_1.5x1.5mm",
                            "Description": "SMD probe pad 1.5x1.5 mm (no BOM part)"})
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
for n in range(4, 9):
    s.nc(J2.pin(n))
s.text(
    "NOTES (RS232 / modules)\n"
    "1. Channel 1 RX: DB15-7 radio TX (RS232) -> R1IN -> R1OUT (TTL) -> ESP32-C3 GPIO5 (UART RX).\n"
    "   R1IN has internal ~5k pull-down: with radio absent R1OUT idles high. With ESP32 absent R1OUT drives only D6.\n"
    "2. Channel 1 TX: NEO-6M TX (NMEA 9600) -> T1IN -> T1OUT -> DB15-15 radio RX. NEO-6M RX open (F-209 accepted).\n"
    "   R2 10k holds T1IN high = RS232 idle mark when the GPS module is not fitted.\n"
    "3. Channel 2 = RS232 port 2 on J5 (REQ-11): ESP32 GPIO6 (UART TX) -> T2IN -> T2OUT -> J5-1 TX;\n"
    "   J5-2 RX -> R2IN -> R2OUT -> ESP32 GPIO7 (UART RX). R5 10k holds T2IN high (GPIO6 high-Z at reset, absent in\n"
    "   variant A) -> port 2 idles at mark. R2IN internal ~5k pull-down. C6-C9 = 0.1uF for 3.0-3.6 V VCC.\n"
    "4. Data LEDs sink from the idle-high TTL line through 2.2k: off at idle, blink on data, ~0.6 mA load when low.\n"
    "5. ESP32-C3 SuperMini is fed on its 3V3 pin from this board's buck; its 5V pin is NOT connected.\n"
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
s.add("Connector:TestPoint", "TP5", "RADIO_RX", 40, 54, ref_at=(41.5, 49, "left"), val_at=(41.5, 51, "left"),
      in_bom=False, fields=TPF)
s.add("Connector:TestPoint", "TP6", "RADIO_TX", 36, 60, 180, ref_at=(39.5, 61.5, "center"), val_at=(41, 63.5, "center"),
      in_bom=False, fields=TPF)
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
# HW-025 (LAY-06, X-11): one GND probe pad per PCB test group: TP3 power, TP8 logic UART (GTX/ERX), TP9 radio (RTX/RRX)
for ref, x in (("TP8", 144), ("TP9", 158)):
    s.add("Connector:TestPoint", ref, "GND", x, 58, ref_at=(x + 1.5, 53, "left"), val_at=(x + 1.5, 55, "left"),
          in_bom=False, fields=TPF)
    s.wire((x, 58), (x, 60))
    s.pwr("GND", x, 60)
s.text("GND pads: TP3 power group, TP8 UART group (TP4/TP7), TP9 radio group (TP5/TP6)", 102, 66, 1.27)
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
    "1. J1 shell (SH) and H1-H4 (M3 PTH) on CHASSIS_GND = perimeter ring (G0.5 PCB-1); R6 0R bonds it to GND at one point.\n"
    "2. Unused DB15 pins 3-6, 8-14 not connected. VIN_RAW = DB15-2 before fuse (power symbol, PWR_FLAG here).\n"
    "3. TP1-TP9: 1.5x1.5 mm SMD probe pads, top side, no BOM line. No probe pads on J5 lines (J5 pins are probe points).\n"
    "4. M1/M2 are BOM-only placeholders for the user-supplied modules (variants Full/A/B).\n"
    "5. J5 RS232 levels (+-5.5 V); port 2 idles at mark when ESP32 absent (variant A). J5 TX/RX are board-side\n"
    "   names: a PC / USB-RS232 adapter needs a null-modem (TX<->RX crossover) cable (F-302).",
    12, 116, 1.27)

# Cover, Contents and TOP LEVEL (SCH-15) are drawn by docsheets.py
import docsheets
docsheets.cover(cv, TB, REPO, HERE)
docsheets.contents(ct)
extra = docsheets.top_level(root, cv, ct, pw, it, cn, root_uuid)

# ======================= WRITE =======================
for sh in (cv, ct, pw, it, cn):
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
pro = {"meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
       "schematic": {"page_layout_descr_file": "hfa-title-block.kicad_wks",
                     "drawing": {"default_text_size": 50.0},
                     # one top-level sheet (the root = TOP LEVEL, HW-021); a second top-level sheet would rename
                     # every local net (/TOP LEVEL/...), so Cover/Contents are hierarchical sheets instead
                     "top_level_sheets": [{"filename": root.filename, "name": root.name, "uuid": root_uuid}]},
       "sheets": [[root_uuid, "Root"]] + [[sh.uuid, sh.name] for sh in (cv, ct, pw, it, cn)],
       "text_variables": {}}
with open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w", encoding="utf8", newline="\n") as fh:
    json.dump(pro, fh, indent=2)
print("ok")
