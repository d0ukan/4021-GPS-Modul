"""4021-R01 schematic generator (HW-001, rework HW-004). Run: python build.py <Hardware dir>"""
import json, os, sys
from sexp import dump, q
from schgen import Sheet, sheet_symbol, PROJECT
import projlib

HERE = os.path.dirname(os.path.abspath(__file__))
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
           "1206X106K500NT (FH)", "C116702", "JLC 3558519", "MLCC 10uF 50V X5R 1206",
           notes="U1 VIN HF/ripple-current ceramic (HW002-F03); ~4 uF effective at 15 V DC bias")
CP100 = P("Capacitor_SMD:CP_Elec_6.3x7.7", "RVE100UF35V67RV0072", "KNSCHA", "C2836437", "Extended",
          "RVT1V101M0607 (DMBJ)", "C970686", "JLC 453982", "Alu electrolytic 100uF 35V 6.3x7.7 (ESR 0.6 ohm)",
          notes="VIN bulk, 35V rating = 2.3x max 15V; HF ripple current shared with C15")
CP220 = P("Capacitor_SMD:CP_Elec_6.3x7.7", "FZ220UF10V90RV0151", "KNSCHA", "C5155344", "Extended",
          "EEEFKA331XSP (Panasonic FK 330uF 10V, 0.34 ohm)", "C264055", "JLC 9651",
          "Alu electrolytic 220uF 10V low-impedance 6.3x7.7, ESR 0.36 ohm max @100kHz",
          notes="LM2596 output cap (HW002-F02/F-201): 2 in parallel = 0.18 ohm, inside ESR stability window; "
                "no polymer (ESR too low)")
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

root = Sheet("Cover", PROJECT + ".kicad_sch", 1)
root.is_root = True
root_uuid = root.file_uuid
pw = Sheet("Power", "power.kicad_sch", 2)
it = Sheet("RS232 & Modules", "interface.kicad_sch", 3)
cn = Sheet("Connector & Test", "connector.kicad_sch", 4)

# ======================= POWER SHEET =======================
s = pw
s.text("POWER INPUT & PROTECTION", 12, 22, 2, True)
s.text("3V3 BUCK REGULATOR (LM2596S-3.3, fixed)", 86, 22, 2, True)
s.text("POWER LED", 170, 22, 2, True)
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
U1X = 100
s.wire(D1.pin("K"), (U1X - 10, 40))
s.label("VIN_F", 29, 40)
s.pwr("VIN", 44, 36)
s.wire((44, 36), (44, 40))
s.pwr("PWR_FLAG", 74, 36)
s.wire((74, 36), (74, 40))
D2 = s.add("Diode:SMAJ18A", "D2", "SMAJ18A", 48, 46, 270, ref_at=(44.5, 45, "center"), val_at=(43, 47.5, "center"),
           fields=P("Diode_SMD:D_SMA", "SMAJ18A", "MDD", "C173513", "Extended", "SMAJ18A (DOWO)", "C283892",
                    "JLC 17215", "TVS unidirectional 18V standoff, 29.2V clamp, 400W SMA",
                    notes="Input TVS, fitted (user decision 2026-11-30, AI-03)"))
s.wire((48, 40), D2.pin(1))
s.pwr("GND", 48, 51, hide_val=True)
s.wire(D2.pin(2), (48, 51))
C1 = s.add("Device:C_Polarized", "C1", "100uF 35V", 54, 46, ref_at=(56, 45, "left"), val_at=(56, 47, "left"), fields=CP100)
C15 = s.add("Device:C", "C15", "10uF 50V", 67, 46, ref_at=(69, 45, "left"), val_at=(69, 47, "left"), fields=C10U50)
C2 = s.add("Device:C", "C2", "100nF", 79, 46, ref_at=(81, 45, "left"), val_at=(81, 47, "left"), fields=C100N)
for c in (C1, C15, C2):
    s.wire((c.pin(1)[0], 40), c.pin(1))
    s.pwr("GND", c.pin(2)[0], 51, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 51))
U1 = s.add("Regulator_Switching:LM2596S-3.3", "U1", "LM2596S-3.3", U1X, 42, ref_at=(U1X - 10, 35.5, "left"),
           val_at=(U1X - 2, 35.5, "left"),
           fields=P("Package_TO_SOT_SMD:TO-263-5_TabPin3", "LM2596S-3.3", "GR", "C19631822", "Extended",
                    "LM2596SX-3.3/NOPB (Texas Instruments)", "C7929", "JLC 5321",
                    "3A step-down regulator, fixed 3.3V, 150kHz class, TO-263-5",
                    notes="Primary GR part rated -20..+70C; user accepted (indoor 0..70C, F-203). "
                          "Alt TI C7929; 2nd alt HGSEMI LM2596S-3.3/TR C194350",
                    dropin="drop-in (TO-263-5, same pinout)"))
assert U1.pin(1) == (U1X - 10, 40), U1.pin(1)
s.wire(U1.pin(5), (U1X - 12, 44), (U1X - 12, 49))
s.pwr("GND", U1X - 12, 49, hide_val=True)
s.wire(U1.pin(3), (U1X, 54))
s.pwr("GND", U1X, 54)
s.wire((U1X, 52), (U1X + 6, 52))
s.pwr("PWR_FLAG", U1X + 6, 52)
SWX = U1X + 16
s.wire(U1.pin(2), (SWX, 44))
s.label("SW", U1X + 11, 44)
D3 = s.add("Device:D_Schottky", "D3", "SS34", SWX, 50, 270, ref_at=(SWX + 3.5, 49, "center"), val_at=(SWX + 4, 51, "center"),
           fields=dict(SS34, Notes="LM2596 catch diode (datasheet: Schottky, >= load current, 40V)"))
s.wire((SWX, 44), D3.pin("K"))
s.pwr("GND", SWX, 55, hide_val=True)
s.wire(D3.pin("A"), (SWX, 55))
L1 = s.add("Device:L", "L1", "100uH", SWX + 6, 44, 90, ref_at=(SWX + 6, 40.5, "center"), val_at=(SWX + 6, 46.5, "center"),
           fields=P("Inductor_SMD:L_Cenker_CKCS6045", "CKCS6045-100uH/M", "CENKER", "C354637", "Extended",
                    "SWPA6045S101MT (Sunlord)", "C60633", "JLC 1581",
                    "Power inductor 100uH 20% Isat 0.95A Irms 0.8A 0.433 ohm 6x6mm shielded",
                    notes="100uH halves ripple current vs 47uH (HW002-F02). Peak 0.51A < Isat 0.95A in normal use; "
                          "saturation at start-up/short accepted for Hobby (F-202/HW002-F09)",
                    dropin="drop-in likely (6045 2-pad); Sunlord pads per KiCad L_Sunlord_SWPA6045S, verify"))
s.wire((SWX, 44), L1.pin(1))
RAILX = 176
s.wire(L1.pin(2), (RAILX, 44))
s.wire(U1.pin(4), (U1X + 12, 40), (U1X + 12, 36), (U1X + 32, 36), (U1X + 32, 44))
C3 = s.add("Device:C_Polarized", "C3", "220uF 10V", 140, 50, ref_at=(142, 49, "left"), val_at=(142, 51, "left"), fields=CP220)
C4 = s.add("Device:C_Polarized", "C4", "220uF 10V", 154, 50, ref_at=(156, 49, "left"), val_at=(156, 51, "left"), fields=CP220)
C5 = s.add("Device:C", "C5", "100nF", 167, 50, ref_at=(169, 49, "left"), val_at=(169, 51, "left"), fields=C100N)
for c in (C3, C4, C5):
    s.wire((c.pin(1)[0], 44), c.pin(1))
    s.pwr("GND", c.pin(2)[0], 55, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 55))
s.pwr("+3V3", 136, 38)
s.wire((136, 38), (136, 44))
s.pwr("PWR_FLAG", 146, 38)
s.wire((146, 38), (146, 44))
R1 = s.add("Device:R", "R1", "2.2k", RAILX, 50, ref_at=(RAILX + 2, 49, "left"), val_at=(RAILX + 2, 51, "left"), fields=R2K2)
s.wire((RAILX, 44), R1.pin(1))
D4 = s.add("Device:LED", "D4", "RED PWR", RAILX, 59, 90, ref_at=(RAILX + 3.5, 58, "center"), val_at=(RAILX + 5, 60, "center"),
           fields=dict(LEDR, Notes="Power LED on 3V3"))
s.wire(R1.pin(2), D4.pin("A"))
s.pwr("GND", RAILX, 64, hide_val=True)
s.wire(D4.pin("K"), (RAILX, 64))
s.text("Unlabelled ground symbols = net GND.", 12, 64, 1.27)
s.text(
    "NOTES (power)\n"
    "1. F1 holder + FC1 fuse 500 mA fast 5x20: input ~0.2 A at 11 V (3V3 load <= 0.5 A peak, eta ~80 %), 2.5x margin,\n"
    "   below radio DB15-2 limit 1 A. Inrush 100uF/15V I2t ~0.02 A2s << fuse 0.68 A2s. FC1 is hand-inserted after PCBA.\n"
    "2. D1 series Schottky = cheapest reverse-polarity protection (1 basic part, same as D3).\n"
    "   Drop ~0.35 V is irrelevant: LM2596 needs ~4.5 V min, input is 11 V min. P-MOSFET would need 3 parts.\n"
    "3. D2 SMAJ18A input TVS fitted (user decision 2026-11-30), pin 1 = K on VIN. After D1 (reverse polarity blocked).\n"
    "   18 V standoff > 15 V max, 29.2 V clamp < LM2596 40 V max.\n"
    "4. Buck per LM2596 datasheet application: Cin C1 100uF + C15 10uF/50V ceramic + C2 100nF at VIN, D3 SS34 catch,\n"
    "   L1 100uH, Cout C3+C4 2x220uF/10V low-impedance electrolytic (ESR 0.36 ohm max each), FB at Cout node, ON/OFF = GND.\n"
    "5. 3V3 RIPPLE vs REQ-02 (+-5 % = 3.135..3.465 V), worst case at VIN 14.6 V, f 150 kHz, VF 0.5 V:\n"
    "   D = (3.3+0.5)/(14.6+0.5) = 0.252;  dI = (14.6-3.3) x 0.252 / (150k x 100u) = 0.19 App\n"
    "   ESR = 0.36/2 = 0.18 ohm (datasheet max @100 kHz) -> ripple 34 mVpp (+-17 mV). TI SNVS124G gives only a qualitative\n"
    "   two-sided ESR limit (too low -> oscillation, too high -> ripple); 0.18 ohm is a normal low-ESR electrolytic value.\n"
    "   LM2596-3.3 DC tolerance +-4 % (3.168..3.432 V) +- 17 mV -> 3.151..3.449 V: PASS, 16 mV margin.\n"
    "   (47 uH would give 73 mVpp -> 3.132 V = fail.) At 0 C ESR ~1.5x -> 51 mVpp -> 3.142 V still PASS. Verify with scope.\n"
    "6. Accepted (Hobby): L1 may saturate at start-up / output short at LM2596 current limit (F-202, HW002-F09).\n"
    "   U1 GR part -20..+70 C accepted by user for indoor use (F-203).\n"
    "7. DUAL SUPPLY WARNING (F-205/HW002-F08, accepted): disconnect radio power (DB15) while ESP32-C3 SuperMini USB-C\n"
    "   is connected. The module LDO output and this 3V3 rail are tied together (no OR-ing diode). Silkscreen warning at PCB.",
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
s.glabel("RADIO_RX_232", 156, 62, 0, "output")
s.wire(U2.pin("R1IN"), (156, 70))
s.glabel("RADIO_TX_232", 156, 70, 0, "input")
s.text("to DB15-15 (radio RX)", 158, 64.5, 1.27)
s.text("from DB15-7 (radio TX)", 158, 72.5, 1.27)
# port 2 (channel 2, REQ-11)
assert U2.pin("T2OUT") == (126, 66) and U2.pin("R2IN") == (126, 74)
s.wire(U2.pin("T2OUT"), (140, 66))
s.glabel("RS232_TX2", 140, 66, 0, "output")
s.wire(U2.pin("R2IN"), (140, 74))
s.glabel("RS232_RX2", 140, 74, 0, "input")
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
s.glabel("RADIO_TX_232", 24, 60, 180, "output")
s.wire(J1.pin(15), (48, 58), (48, 54), (24, 54))
s.glabel("RADIO_RX_232", 24, 54, 180, "input")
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
J5 = s.add("Connector:Conn_01x03_Pin", "J5", "RS232 port 2", 36, 104, ref_at=(30, 100.2, "left"), val_at=(30, 109, "left"),
           fields=P("Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "2.54-1*3P", "BOOMELE", "C49257",
                    "Extended", "HX PZ2.54-1x3P ZZ (hanxia)", "C32713269", "JLC 412899",
                    "Pin header 1x3 2.54 mm male vertical THT: 1 TX (RS232 out), 2 RX (RS232 in), 3 GND",
                    dropin="drop-in (1x3 2.54 mm straight header)"))
assert J5.pin(1) == (40, 102), J5.pin(1)
s.wire(J5.pin(1), (56, 102))
s.glabel("RS232_TX2", 56, 102, 0, "input")
s.wire(J5.pin(2), (56, 104))
s.glabel("RS232_RX2", 56, 104, 0, "output")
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
    "3. TP1-TP7: 1.5x1.5 mm SMD probe pads, top side, no BOM line. No probe pads on J5 lines (J5 pins are probe points).\n"
    "4. M1/M2 are BOM-only placeholders for the user-supplied modules (variants Full/A/B).\n"
    "5. J5 RS232 levels (+-5.5 V); port 2 idles at mark when ESP32 absent (variant A). J5 TX/RX are board-side\n"
    "   names: a PC / USB-RS232 adapter needs a null-modem (TX<->RX crossover) cable (F-302).",
    12, 116, 1.27)

# ======================= COVER (ROOT) =======================
s = root
s.text("ASELGATE_4021-R01 GPS Modul - AselGate APRS iGate carrier for ASELSAN 4021 radio (DB15 option port)", 12, 18, 2, True)
s.text("BLOCK DIAGRAM (sheet symbols = blocks; inter-sheet nets via global labels / power symbols)", 12, 26, 1.5, True)
extra = [sheet_symbol(cn, 14, 34, 34, 14, root_uuid), sheet_symbol(pw, 64, 34, 34, 14, root_uuid),
         sheet_symbol(it, 114, 34, 40, 14, root_uuid)]
s.text("J1 DA-15 male, J5 RS232 port 2,\nCHASSIS_GND (R6 bond), H1-H4,\nRADIO_TX/RX_232, RS232_TX2/RX2, TPs", 15, 38.5, 1.27)
s.text("F1+FC1 -> D1 -> VIN -> LM2596S-3.3\n-> +3V3 (<=0.5 A), PWR LED", 65, 39, 1.27)
s.text("SP3232E ch1: GPS TX -> radio RX,\nradio TX -> ESP32 GPIO5; ch2: GPIO6/7\n<-> J5; NEO-6M + ESP32 sockets, LEDs",
       115, 38.5, 1.27)
s.text("--VIN_RAW-->", 49, 40, 1.27)
s.text("--+3V3-->", 99, 40, 1.27)
s.text("<--RADIO_TX/RX_232, RS232_TX2/RX2-- (RS232 to/from J1, J5; global labels)", 40, 53, 1.27)
s.text(
    "POWER TREE (SCH-03)\n"
    "DB15-2 SW 13.2 V (11-15 V, radio limit 1 A) -> F1/FC1 500 mA -> D1 SS34 -> VIN (10.6-14.6 V), D2 SMAJ18A TVS\n"
    "VIN -> U1 LM2596S-3.3 (3 A rated), L1 100 uH, Cout 2x220 uF (0.18 ohm) -> +3V3, ripple 34 mVpp calc,\n"
    "       DC +-4 % + ripple -> 3.151..3.449 V within REQ-02 +-5 %; no sequencing needed\n"
    "+3V3 loads: ESP32-C3 SuperMini <= 350 mA peak (Wi-Fi TX), NEO-6M module ~50 mA (via module LDO),\n"
    "            SP3232E ~1 mA + RS232 loads 2 x ~1.5 mA (radio + port 2), LEDs 3 x 0.6 mA -> ~0.41 A peak, ~0.15 A avg\n"
    "Margin: regulator 3 A, L1 Isat 0.95 A vs 0.51 A peak incl. ripple. Input ~0.2 A peak at 11 V (eta ~80 %).",
    12, 58, 1.27)
s.text(
    "VARIANTS (same PCB, same PCBA BOM; modules user-supplied, DNP)\n"
    "Full  ASELGATE_4021-R01     : M1 ESP32-C3 + M2 NEO-6M fitted (GPS -> radio, radio -> iGate, RS232 port 2 on J5)\n"
    "A     ASELGATE_4021-AV-R01  : only M2 NEO-6M fitted (J2/J3 empty; port 2 idle at mark via R5)\n"
    "B     ASELGATE_4021-BV-R01  : only M1 ESP32-C3 fitted (J4 empty; R2 holds T1IN high; port 2 active)",
    12, 88, 1.27)
s.text(
    "GENERAL NOTES\n"
    "1. Hobby profile, cost first, JLCPCB PCBA, 2 layers, all parts top side.\n"
    "2. Fields: MPN, Manufacturer, LCSC, JLC_Type, Alt_MPN, Alt_LCSC, Alt_DropIn, Lifecycle, Stock, Checked, Datasheet.\n"
    "3. No programming header: ESP32-C3 programmed via its own USB-C (radio power off while USB in use).\n"
    "4. RF: module antennas only (GNSS patch, 2.4 GHz PCB antenna) - see PCB notes for keep-out.",
    12, 110, 1.27)
s.text("REVISION HISTORY\n"
       "R01  2026-11-30  First schematic (HW-001), G0 REQ-1\n"
       "R01  2026-11-30  D2 TVS fitted; U1 alt TI (user)\n"
       "R01  2026-11-30  Rework HW-004 (G0 REQ-2): REQ-11 port 2\n"
       "                 (J5, R5), L1 100uH + C3/C4 low-Z ripple fix,\n"
       "                 C15 VIN ceramic, C13/C14 GPS decoupling,\n"
       "                 FC1 fuse line, F1 BLX-A footprint, cosmetics\n"
       "R01  2026-11-30  HW-007 (G0.5 PCB-1): code ASELGATE_4021,\n"
       "                 CHASSIS_GND (J1 SH, H1-H4) + R6 0R bond,\n"
       "                 title block TA2DOU + logo, notes F-301/302\n"
       "R01  2026-11-30  HW-010: J1/F1/J2-J4 footprints from drawings,\n"
       "                 F1 -> EATS BLX-A, v1.57 title block",
       140, 88, 1.27)

# ======================= WRITE =======================
for sh in (pw, it, cn):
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
                     "drawing": {"default_text_size": 50.0}},
       "sheets": [[root_uuid, "Root"], [pw.uuid, pw.name], [it.uuid, it.name], [cn.uuid, cn.name]],
       "text_variables": {}}
with open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w", encoding="utf8", newline="\n") as fh:
    json.dump(pro, fh, indent=2)
print("ok")
