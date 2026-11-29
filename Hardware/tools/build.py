import json, os, shutil, sys
from sexp import dump, q
import schgen
from schgen import Sheet, sheet_symbol, uid, PROJECT
import projlib

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
syms = projlib.build()
CHK = "2026-11-30"


def P(fp, mpn, mfr, lcsc, jlc, alt_mpn, alt_lcsc, stock, desc, ds="", notes="", lifecycle="Active"):
    return {"Footprint": fp, "Datasheet": ds, "Description": desc, "MPN": mpn, "Manufacturer": mfr,
            "LCSC": lcsc, "JLC_Type": jlc, "Alt_MPN": alt_mpn, "Alt_LCSC": alt_lcsc,
            "Lifecycle": lifecycle, "Stock": stock, "Checked": CHK, "Notes": notes}


FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
R2K2 = P(FP_R, "0603WAF2201T5E", "UNI-ROYAL", "C4190", "Basic", "RC0603FR-072K2L (YAGEO)", "C114662",
         "JLC 3640566", "Resistor 2.2k 1% 0603")
R10K = P(FP_R, "0603WAF1002T5E", "UNI-ROYAL", "C25804", "Basic", "RC0603FR-0710KL (YAGEO)", "C98220",
         "JLC 38744248", "Resistor 10k 1% 0603")
C100N = P(FP_C, "CC0603KRX7R9BB104", "YAGEO", "C14663", "Basic", "CL10B104KB8NNNC (Samsung)", "C1591",
          "JLC 47284830", "MLCC 100nF 50V X7R 0603")
C10U = P("Capacitor_SMD:C_0805_2012Metric", "CL21A106KAYNNNE", "Samsung", "C15850", "Basic",
         "GRM21BR61E106KA73L (Murata)", "C84416", "JLC 9735783", "MLCC 10uF 25V X5R 0805")
CP100 = P("Capacitor_SMD:CP_Elec_6.3x7.7", "RVE100UF35V67RV0072", "KNSCHA", "C2836437", "Extended",
          "RVT1V101M0607 (DMBJ)", "C970686", "JLC 453982", "Alu electrolytic 100uF 35V low-ESR 6.3x7.7",
          notes="VIN bulk, 35V rating = 2.3x max 15V")
CP220 = P("Capacitor_SMD:CP_Elec_6.3x7.7", "RVE220UF16V67RV0003", "KNSCHA", "C2927909", "Extended",
          "RVT220UF16V67RV0015 (KNSCHA)", "C2887273", "JLC 33582",
          "Alu electrolytic 220uF 16V low-ESR 6.3x7.7 (ESR 0.6 ohm @100kHz)",
          notes="LM2596 output cap; electrolytic ESR needed for loop stability, no polymer")
SS34 = P("Diode_SMD:D_SMA", "SS34", "MDD", "C8678", "Basic", "SS34 (Changzhou Starsea)", "C83961",
         "JLC 2139499", "Schottky 40V 3A SMA")
LEDR = P("LED_SMD:LED_0603_1608Metric", "KT-0603R", "Hubei KENTO", "C2286", "Basic",
         "NCD0603R1 (NationStar)", "C84263", "JLC 8349668", "LED red 0603, ~0.6 mA")
SOCK8 = P("Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical", "PM2.54-1X8PM-H85", "JXTCONN",
          "C42431840", "Extended", "KH-2.54FH-1X8P-H8.5 (Kinghelm)", "C2905417", "JLC 16011",
          "Female header 1x8 2.54mm 8.5mm THT", notes="PCBA THT; module plugs in")

TB = dict(title="GPS Modul - AselGate APRS iGate", date="2026-11-30", rev="R01", company="",
          comments=["4021", "Full / A / B by module fitting",
                    "AI Designer (HW-001)", "Pending (High: 2 independent Reviewers)"])

root = Sheet("Cover", PROJECT + ".kicad_sch", 1)
root.is_root = True
root_uuid = root.file_uuid
pw = Sheet("Power", "power.kicad_sch", 2)
it = Sheet("RS232 & Modules", "interface.kicad_sch", 3)
cn = Sheet("Connector & Test", "connector.kicad_sch", 4)

# ======================= POWER SHEET =======================
s = pw
s.text("POWER INPUT & PROTECTION", 12, 22, 2, True)
s.text("3V3 BUCK REGULATOR (LM2596S-3.3, fixed)", 76, 22, 2, True)
s.text("POWER LED", 158, 22, 2, True)
s.glabel("VIN_RAW", 14, 40, 180, "input")
s.wire((14, 40), (21, 40))
F1 = s.add("Device:Fuse", "F1", "500mA F 5x20", 24, 40, 90, ref_at=(24, 36.5, "center"), val_at=(24, 43.5, "center"),
           fields=P("Fuse:Fuseholder_Cylinder-5x20mm_Stelvio-Kontek_PTF78_Horizontal_Open", "BLX-A-B (holder)",
                    "XFCN", "C41371862", "Extended", "JFH-BLX-A (Shenzhen JDT Fuse)", "C55141822", "JLC 8248",
                    "5x20 PCB fuse holder (P=22.3mm) + glass fuse 500mA fast 250V",
                    notes="Fuse cartridge: Xucheng 5F.0500210000R1 LCSC C3123 (JLC 4367), hand-inserted. "
                          "Footprint placeholder P22.6 - replace by verified BLX-A P22.3 footprint before layout"))
D1 = s.add("Device:D_Schottky", "D1", "SS34", 36, 40, 180, ref_at=(36, 36.5, "center"), val_at=(36, 43.5, "center"),
           fields=dict(SS34, Notes="Reverse-polarity series diode, 0.2A typ input -> ~0.35V drop"))
s.wire(F1.pin(2), D1.pin("A"))
s.wire(D1.pin("K"), (80, 40))
s.label("VIN_F", 29, 40)
s.pwr("VIN", 44, 36)
s.wire((44, 36), (44, 40))
s.pwr("PWR_FLAG", 74, 36)
s.wire((74, 36), (74, 40))
D2 = s.add("Device:D_Zener", "D2", "SMAJ18A", 50, 46, 270, ref_at=(46, 45, "center"), val_at=(45, 47.5, "center"),
           fields=P("Diode_SMD:D_SMA", "SMAJ18A", "MDD", "C173513", "Extended", "SMAJ18A (DOWO)", "C283892",
                    "JLC 17215", "TVS unidirectional 18V standoff, 29.2V clamp, 400W SMA",
                    notes="Input TVS, fitted (user decision 2026-11-30, AI-03)"))
s.wire((50, 40), D2.pin("K"))
s.pwr("GND", 50, 51, hide_val=True)
s.wire(D2.pin("A"), (50, 51))
C1 = s.add("Device:C_Polarized", "C1", "100uF 35V", 56, 46, ref_at=(58, 45, "left"), val_at=(58, 47, "left"), fields=CP100)
s.wire((56, 40), C1.pin(1))
s.pwr("GND", 56, 51, hide_val=True)
s.wire(C1.pin(2), (56, 51))
C2 = s.add("Device:C", "C2", "100nF", 70, 46, ref_at=(72, 45, "left"), val_at=(72, 47, "left"), fields=C100N)
s.wire((70, 40), C2.pin(1))
s.pwr("GND", 70, 51, hide_val=True)
s.wire(C2.pin(2), (70, 51))
U1 = s.add("Regulator_Switching:LM2596S-3.3", "U1", "LM2596S-3.3", 90, 42, ref_at=(80, 35.5, "left"),
           val_at=(88, 35.5, "left"),
           fields=P("Package_TO_SOT_SMD:TO-263-5_TabPin3", "LM2596S-3.3", "GR", "C19631822", "Extended",
                    "LM2596S-3.3 (Texas Instruments)", "C7929", "JLC 5321",
                    "3A step-down regulator, fixed 3.3V, 150kHz class, TO-263-5",
                    ds="https://www.ti.com/lit/ds/symlink/lm2596.pdf",
                    notes="Primary GR part rated -20..+70C (meets 0..70C req). User decision 2026-11-30. Alt TI C7929; 2nd alt HGSEMI LM2596S-3.3/TR C194350"))
assert U1.pin(1) == (80, 40), U1.pin(1)
s.wire(U1.pin(5), (78, 44), (78, 49))
s.pwr("GND", 78, 49, hide_val=True)
s.wire(U1.pin(3), (90, 54))
s.pwr("GND", 90, 54)
s.wire((90, 52), (96, 52))
s.pwr("PWR_FLAG", 96, 52)
s.wire(U1.pin(2), (106, 44))
s.label("SW", 101, 44)
D3 = s.add("Device:D_Schottky", "D3", "SS34", 106, 50, 270, ref_at=(109.5, 49, "center"), val_at=(110, 51, "center"),
           fields=dict(SS34, Notes="LM2596 catch diode (datasheet: Schottky, >= load current, 40V)"))
s.wire((106, 44), D3.pin("K"))
s.pwr("GND", 106, 55, hide_val=True)
s.wire(D3.pin("A"), (106, 55))
L1 = s.add("Device:L", "L1", "47uH", 112, 44, 90, ref_at=(112, 40.5, "center"), val_at=(112, 46.5, "center"),
           fields=P("Inductor_SMD:L_Cenker_CKCS6045", "CKCS6045-47uH/M", "CENKER", "C354636", "Extended",
                    "SWPA6045S470MT (Sunlord)", "C36414", "JLC 1587",
                    "Power inductor 47uH 20% Isat 1.6A Irms 1.2A 200mohm 6x6mm shielded"))
s.wire((106, 44), L1.pin(1))
s.wire(L1.pin(2), (164, 44))
s.wire(U1.pin(4), (102, 40), (102, 36), (122, 36), (122, 44))
C3 = s.add("Device:C_Polarized", "C3", "220uF 16V", 128, 50, ref_at=(130, 49, "left"), val_at=(130, 51, "left"), fields=CP220)
C4 = s.add("Device:C_Polarized", "C4", "220uF 16V", 142, 50, ref_at=(144, 49, "left"), val_at=(144, 51, "left"), fields=CP220)
C5 = s.add("Device:C", "C5", "100nF", 155, 50, ref_at=(157, 49, "left"), val_at=(157, 51, "left"), fields=C100N)
for c in (C3, C4, C5):
    s.wire((c.pin(1)[0], 44), c.pin(1))
    s.pwr("GND", c.pin(2)[0], 55, hide_val=True)
    s.wire(c.pin(2), (c.pin(2)[0], 55))
s.pwr("+3V3", 126, 38)
s.wire((126, 38), (126, 44))
s.pwr("PWR_FLAG", 134, 38)
s.wire((134, 38), (134, 44))
R1 = s.add("Device:R", "R1", "2.2k", 164, 50, ref_at=(166, 49, "left"), val_at=(166, 51, "left"), fields=R2K2)
s.wire((164, 44), R1.pin(1))
D4 = s.add("Device:LED", "D4", "RED PWR", 164, 59, 90, ref_at=(167.5, 58, "center"), val_at=(169, 60, "center"),
           fields=dict(LEDR, Notes="Power LED on 3V3"))
s.wire(R1.pin(2), D4.pin("A"))
s.pwr("GND", 164, 64, hide_val=True)
s.wire(D4.pin("K"), (164, 64))
s.text("Unlabelled ground symbols = net GND.", 12, 64, 1.27)
s.text(
    "NOTES (power)\n"
    "1. F1 500 mA fast 5x20: max input current ~0.2 A at 11 V (3V3 load <= 0.5 A peak, eta ~80 %),\n"
    "   so 2.5x margin; below radio DB15-2 limit 1 A. Inrush 100uF/15V I2t ~0.02 A2s << fuse 0.68 A2s.\n"
    "2. D1 series Schottky = cheapest reverse-polarity protection (1 basic part, same as D3).\n"
    "   Drop ~0.35 V is irrelevant: LM2596 needs ~4.5 V min, input is 11 V min. P-MOSFET would need 3 parts.\n"
    "3. D2 SMAJ18A input TVS fitted (user decision 2026-11-30). After D1, so reverse polarity is blocked by D1.\n"
    "   18 V standoff > 15 V max, 29.2 V clamp < LM2596 40 V max.\n"
    "4. Buck per LM2596 datasheet typical application: Cin 100uF+100nF, L 47uH (Isat 1.6 A), D3 SS34 catch,\n"
    "   Cout 2x220uF low-ESR electrolytic (ESR needed for stability), FB to Cout node, ON/OFF tied to GND (always on).\n"
    "   Ripple @15 V, 0.5 A: dI ~0.40 App -> ~0.12 Vpp at 0.3 ohm ESR. DCM at light load is allowed by datasheet.\n"
    "5. DUAL SUPPLY WARNING: disconnect radio power (DB15) while ESP32-C3 SuperMini USB-C is connected.\n"
    "   The module LDO output and this 3V3 rail are tied together (no OR-ing diode).",
    12, 70, 1.27)

# ======================= INTERFACE SHEET =======================
s = it
s.text("RS232 TRANSCEIVER - SP3232E (MAX3232 pin-compatible) @ 3.3 V", 84, 22, 2, True)
s.text("GPS MODULE SOCKET (GY-NEO6MV2, user-supplied)", 12, 48, 1.5, True)
s.text("ESP32-C3 SUPERMINI SOCKETS (user-supplied, J2+J3)", 12, 85.5, 1.5, True)
U2 = s.add("Interface_UART:MAX3232", "U2", "SP3232EEY-L/TR", 110, 60, ref_at=(112, 35, "left"), val_at=(112, 87, "left"),
           fields=P("Package_SO:TSSOP-16_4.4x5mm_P0.65mm", "SP3232EEY-L/TR", "MaxLinear", "C13482", "Basic",
                    "MAX3232ECPWR (TI)", "C11317", "JLC 199998",
                    "3.0-5.5V dual RS232 transceiver, MAX3232 pinout, TSSOP-16",
                    ds="https://www.maxlinear.com/ds/sp3222e-sp3232e.pdf"))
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
s.nc(U2.pin("T2OUT"))
s.nc(U2.pin("R2IN"))
s.nc(U2.pin("R2OUT"))
s.wire(U2.pin("T2IN"), (90, 66))
s.pwr("GND", 90, 66, 270)
s.pwr("+3V3", 110, 30)
s.wire((110, 30), U2.pin("VCC"))
C10 = s.add("Device:C", "C10", "100nF", 100, 35, ref_at=(97.5, 34, "right"), val_at=(97.5, 36, "right"), fields=C100N)
s.wire((100, 32), (110, 32))
s.pwr("GND", 100, 40, hide_val=True)
s.wire(C10.pin(2), (100, 40))
s.wire(U2.pin("GND"), (110, 89))
s.pwr("GND", 110, 89)
# radio side
s.wire(U2.pin("T1OUT"), (156, 62))
s.glabel("RADIO_RX_232", 156, 62, 0, "output")
s.wire(U2.pin("R1IN"), (156, 70))
s.glabel("RADIO_TX_232", 156, 70, 0, "input")
s.text("to DB15-15 (radio RX)", 158, 64.5, 1.27)
s.text("from DB15-7 (radio TX)", 158, 72.5, 1.27)
# GPS socket
J4 = s.add(PROJECT + ":GY-NEO6MV2_Socket", "J4", "GY-NEO6MV2 socket", 24, 58, ref_at=(18, 54.5, "left"),
           val_at=(18, 70, "left"),
           fields=P("Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical", "2.54-1*4PFemale", "BOOMELE",
                    "C2718488", "Extended", "PM2.54-1x4PZZ-H8.5 (SHOU HAN)", "C54876726", "JLC 142840",
                    "Female header 1x4 2.54mm THT for GY-NEO6MV2 (VCC RX TX GND)",
                    notes="Pin order per GY-NEO6MV2 silkscreen VCC-RX-TX-GND; confirm on bought module"))
assert J4.pin(3) == (28, 62), J4.pin(3)
s.wire(J4.pin(1), (34, 58), (34, 54))
s.pwr("+3V3", 34, 54)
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
TP4 = s.add("Connector:TestPoint", "TP4", "GPS_TX", 88, 62, ref_at=(89.5, 57, "left"), val_at=(89.5, 59, "left"),
            in_bom=False, fields={"Footprint": "TestPoint:TestPoint_Pad_1.5x1.5mm",
                                  "Description": "SMD probe pad 1.5x1.5 mm (no BOM part)"})
# ESP32 sockets
J3 = s.add(PROJECT + ":ESP32C3_SuperMini_R", "J3", "SuperMini right row", 24, 92, ref_at=(18, 88.5, "left"),
           val_at=(18, 109.5, "left"), fields=dict(SOCK8, Notes=SOCK8["Notes"] + "; row with IO5..IO21 (UNVERIFIED order)"))
J2 = s.add(PROJECT + ":ESP32C3_SuperMini_L", "J2", "SuperMini left row", 24, 116, ref_at=(18, 112.5, "left"),
           val_at=(18, 133.5, "left"), fields=dict(SOCK8, Notes=SOCK8["Notes"] + "; row with 5V/GND/3V3 (UNVERIFIED order)"))
assert J3.pin(1) == (28, 92), J3.pin(1)
s.wire(U2.pin("R1OUT"), (60, 70), (60, 92), J3.pin(1))
s.label("ESP_RX", 62, 70)
for n in range(2, 9):
    s.nc(J3.pin(n))
s.pwr("+3V3", 40, 76)
R4 = s.add("Device:R", "R4", "2.2k", 46, 80, 90, ref_at=(46, 77.5, "center"), val_at=(46, 82.5, "center"), fields=R2K2)
D6 = s.add("Device:LED", "D6", "RED RADIO", 55, 80, 180, ref_at=(55, 77.5, "center"), val_at=(55, 83, "center"),
           fields=dict(LEDR, Notes="Radio data LED: cathode on idle-high ESP_RX (R1OUT), lights on low bits"))
s.wire((40, 76), (40, 80), R4.pin(1))
s.wire(R4.pin(2), D6.pin("A"))
s.wire(D6.pin("K"), (60, 80))
TP7 = s.add("Connector:TestPoint", "TP7", "ESP_RX", 44, 92, ref_at=(45.5, 88.3, "left"), val_at=(49.5, 88.3, "left"),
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
    "2. Channel 1 TX: NEO-6M TX (NMEA 9600) -> T1IN -> T1OUT -> DB15-15 radio RX. NEO-6M RX not used.\n"
    "   R2 10k holds T1IN high = RS232 idle mark when the GPS module is not fitted.\n"
    "3. Unused channel 2 per datasheet: T2IN tied to GND, T2OUT/R2IN/R2OUT open. C6-C9 = 0.1uF for 3.0-3.6 V VCC.\n"
    "4. Data LEDs sink from the idle-high TTL line through 2.2k: off at idle, blink on data, ~0.6 mA load when low,\n"
    "   no current when high. No transistor needed (cheapest correct option).\n"
    "5. ESP32-C3 SuperMini is fed on its 3V3 pin from this board's buck; its 5V pin is NOT connected.\n"
    "   Do not power the radio side while USB-C is plugged in (dual supply). Antenna end of module at board edge.\n"
    "6. Module socket pin order taken from common AliExpress listings - UNVERIFIED, check bought product (OPEN-02).",
    84, 96, 1.27)

# ======================= CONNECTOR SHEET =======================
s = cn
s.text("RADIO CONNECTOR J1 - DA-15 male (to radio option port via 1:1 M/F cable)", 12, 22, 2, True)
s.text("TEST PADS", 98, 46, 1.5, True)
s.text("MECHANICAL / USER-SUPPLIED MODULES", 86, 76, 1.5, True)
J1 = s.add("Connector:DA15_Pins_MountingHoles", "J1", "DA-15 male R/A", 60, 70, ref_at=(58, 46, "left"),
           val_at=(58, 48, "left"),
           fields=P("Connector_Dsub:DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm",
                    "D-SUB-DR-15PCG-AB", "XUNPU", "C19077347", "Extended", "D15P33E4GV00LF (Amphenol ICC)", "C3139986",
                    "JLC 3182", "D-Sub DA-15 male, right angle, PCB THT, 2 rows",
                    notes="Radio manual p.1-6: 1 GND, 2 SW 13.2V (1A max), 7 RS232 TX out, 15 RS232 RX in. "
                          "Footprint offsets to verify vs XUNPU drawing before layout"))
assert J1.pin(1) == (54, 84), J1.pin(1)
s.wire(J1.pin(1), (44, 84))
s.pwr("GND", 44, 84)
s.wire(J1.pin(2), (24, 80))
s.glabel("VIN_RAW", 24, 80, 180, "output")
s.wire(J1.pin(7), (24, 60))
s.glabel("RADIO_TX_232", 24, 60, 180, "output")
s.wire(J1.pin(15), (48, 58), (48, 54), (24, 54))
s.glabel("RADIO_RX_232", 24, 54, 180, "input")
s.wire(J1.pin("SH"), (60, 92))
s.pwr("GND", 60, 92)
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
for i, x in enumerate((90, 102, 114, 126), 1):
    s.add("Mechanical:MountingHole", "H%d" % i, "M3", x, 84, in_bom=False, ref_at=(x + 2, 83, "left"),
          val_at=(x + 2, 85, "left"),
          fields={"Footprint": "MountingHole:MountingHole_3.2mm_M3",
                  "Description": "M3 mounting hole (count/position set at G0.5)"})
s.add(PROJECT + ":Module_UserSupplied", "M1", "ESP32-C3 SuperMini", 96, 98, dnp=True, ref_at=(89, 94.5, "left"),
      val_at=(96, 98, "center"),
      fields=dict(P("", "ESP32-C3 SuperMini (Nologo/generic)", "generic", "", "USER-SUPPLIED", "-", "",
                    "AliExpress", "ESP32-C3 SuperMini 22.5x18 mm, USB-C, 2x8 pins 2.54 mm, plugs into J2+J3",
                    notes="USER-SUPPLIED - hand assembly; DNP in PCBA BOM, not in PnP (DFM-16)", lifecycle="n/a")))
s.add(PROJECT + ":Module_UserSupplied", "M2", "GY-NEO6MV2", 126, 98, dnp=True, ref_at=(119, 94.5, "left"),
      val_at=(126, 98, "center"),
      fields=dict(P("", "GY-NEO6MV2 (u-blox NEO-6M) + 25x25 patch antenna", "generic", "", "USER-SUPPLIED", "-", "",
                    "AliExpress", "GPS module, 1x4 2.54 mm header VCC RX TX GND, plugs into J4",
                    notes="USER-SUPPLIED - hand assembly; DNP in PCBA BOM, not in PnP (DFM-16)", lifecycle="n/a")))
s.text(
    "NOTES\n"
    "1. J1 shell / mounting pins (SH) tied to GND (no CHASSIS_GND ring unless approved at G0.5).\n"
    "2. Unused DB15 pins 3-6, 8-14 not connected.\n"
    "3. TP1-TP7: 1.5x1.5 mm SMD probe pads, top side, no BOM line.\n"
    "4. M1/M2 are BOM-only placeholders for the user-supplied modules (variants Full/A/B).",
    12, 104, 1.27)

# ======================= COVER (ROOT) =======================
s = root
s.text("4021-R01 GPS Modul - AselGate APRS iGate carrier for ASELSAN 4021 radio (DB15 option port)", 12, 18, 2, True)
s.text("BLOCK DIAGRAM (sheet symbols = blocks; inter-sheet nets via global labels / power symbols)", 12, 26, 1.5, True)
extra = [sheet_symbol(cn, 14, 34, 34, 14, root_uuid), sheet_symbol(pw, 64, 34, 34, 14, root_uuid),
         sheet_symbol(it, 114, 34, 40, 14, root_uuid)]
s.text("J1 DA-15 male\nVIN_RAW, RADIO_TX/RX_232,\nTP1-TP7, H1-H4, M1/M2", 15, 39, 1.27)
s.text("F1 -> D1 -> VIN -> LM2596S-3.3\n-> +3V3 (<=0.5 A), PWR LED", 65, 39, 1.27)
s.text("SP3232E: GPS TX -> radio RX,\nradio TX -> ESP32 GPIO5;\nNEO-6M + ESP32-C3 sockets, LEDs", 115, 39, 1.27)
s.text("--VIN_RAW-->", 49, 40, 1.27)
s.text("--+3V3-->", 99, 40, 1.27)
s.text("<--RADIO_TX/RX_232-- (RS232 to/from J1, carried by global labels)", 40, 53, 1.27)
s.text(
    "POWER TREE (SCH-03)\n"
    "DB15-2 SW 13.2 V (11-15 V, radio limit 1 A) -> F1 500 mA -> D1 SS34 -> VIN (10.6-14.6 V)\n"
    "VIN -> U1 LM2596S-3.3 (3 A rated) -> +3V3, ripple target < 100 mVpp class, no sequencing needed\n"
    "+3V3 loads: ESP32-C3 SuperMini <= 350 mA peak (Wi-Fi TX), NEO-6M module ~50 mA (via module LDO),\n"
    "            SP3232E ~1 mA + RS232 load ~1.5 mA, LEDs 3 x 0.6 mA  ->  total ~0.41 A peak, ~0.15 A avg\n"
    "Margin: regulator 3 A / L1 Isat 1.6 A vs 0.41 A peak (>3x). Input ~0.2 A peak at 11 V (eta ~80 %).",
    12, 58, 1.27)
s.text(
    "VARIANTS (same PCB, same PCBA BOM; modules user-supplied, DNP)\n"
    "Full  4021-R01     : M1 ESP32-C3 + M2 NEO-6M fitted (GPS -> radio, radio -> iGate)\n"
    "A     4021-AV-R01  : only M2 NEO-6M fitted (J2/J3 empty)\n"
    "B     4021-BV-R01  : only M1 ESP32-C3 fitted (J4 empty; R2 holds T1IN high)",
    12, 86, 1.27)
s.text(
    "GENERAL NOTES\n"
    "1. Hobby profile, cost first, JLCPCB PCBA, 2 layers, all parts top side.\n"
    "2. Fields per part: MPN, Manufacturer, LCSC, JLC_Type, Alt_MPN, Alt_LCSC, Lifecycle, Stock, Checked.\n"
    "3. No programming header: ESP32-C3 programmed via its own USB-C (radio power off while USB in use).\n"
    "4. RF: module antennas only (GNSS patch, 2.4 GHz PCB antenna) - see PCB notes for keep-out.",
    12, 108, 1.27)
s.text("REVISION HISTORY\nR01  2026-11-30  First schematic (HW-001), G0 REQ-1", 150, 86, 1.27)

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
pro = {"meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
       "schematic": {"page_layout_descr_file": "hfa-title-block.kicad_wks",
                     "drawing": {"default_text_size": 50.0}},
       "sheets": [[root_uuid, "Root"], [pw.uuid, pw.name], [it.uuid, it.name], [cn.uuid, cn.name]],
       "text_variables": {}}
with open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w", encoding="utf8", newline="\n") as fh:
    json.dump(pro, fh, indent=2)
print("ok")
