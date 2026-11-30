"""ASELGATE_4021-R01 PCB generator (HW-013): placement, CHASSIS_GND ring, GND pours, routing, silkscreen.

Run with KiCad's Python:  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" pcb_build.py
Reads the schematic netlist (kicad-cli), writes Hardware/ASELGATE_4021-R01.kicad_pcb and the board/net-class
sections of the .kicad_pro (the schematic section of the .kicad_pro is preserved). All coordinates in this file
are board coordinates in mm (origin = top-left board corner, Y down); OX/OY place the board on the sheet.
"""
import json, math, os, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
PRJ = "ASELGATE_4021-R01"
KCLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SYSFP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
OX, OY = 100.0, 100.0
W, H, RC = 88.0, 62.5, 2.0          # board size, corner radius
JY = H - 10.92                      # J1 pin-1 row (J1 flange line = bottom edge)
SHY = JY + 1.42                     # J1 board-lock (SH) pads
DATE = "2026-11-30"
ROUTE = "--noroute" not in sys.argv

F, B = pcbnew.F_Cu, pcbnew.B_Cu


def V(x, y):
    return VECTOR2I(FromMM(x + OX), FromMM(y + OY))


def bxy(v):
    return (round(ToMM(v.x) - OX, 4), round(ToMM(v.y) - OY, 4))


# ---------------------------------------------------------------- placement table: ref -> (x, y, rot)
PLACE = {
    # mechanical / connectors
    "H1": (4.0, H - 4.0, 0), "H2": (84.0, H - 4.0, 0), "H3": (4.0, 4.0, 0), "H4": (84.0, 4.0, 0),
    "J1": (49.4, H - 10.92, 0),            # flange line (footprint y+10.92) = bottom board edge
    "F1": (34.4, H - 8.46, 180),           # courtyard 3.0 mm from the bottom edge (HW015-F02 / PR2-01)
    "J4": (41.8, 17.6, 180),               # GY-NEO6MV2, header at right end of module
    # ESP32-C3 SuperMini (X-04): USB-C at the top board edge (module edge 0.83 mm inside, USB-C block ~0.2 mm
    # over the edge), antenna end facing into the board with the keep-out below it. J3 = J2 - 15.24, same Y.
    "J2": (65.24, 3.2, 0),                 # 5V row (right row with USB-C up)
    "J3": (50.0, 3.2, 0),                  # IO row (left row)
    "J5": (84.5, 32.6, 0),
    # buck
    # HW-027 TEMPORARY buck placement (LMR51420): parts parked in the old LM2596 TO-263 area, buck nets mostly
    # unrouted; the whole board is re-placed in HW-026 (shrink). C3-C5 are now 22 uF 0805 at the old C3/C4 node.
    "U1": (12.0, 33.0, 0), "C17": (12.0, 29.6, 0), "R7": (7.6, 31.4, 90), "R8": (7.6, 35.4, 90),
    "C16": (15.6, 37.8, 0), "L1": (33.15, 35.0, 0),
    "C3": (42.1, 35.0, 0), "C4": (42.1, 43.6, 0), "C5": (42.1, 38.0, 0),
    # input caps: VIN -> C15 (10u) -> C2 (100n) -> U1.1 : smallest value closest to the VIN pin (HW015-F03)
    "C2": (20.3, 40.8, 0), "C15": (21.0, 43.8, 0), "D2": (12.6, 44.0, 270), "D1": (8.0, 44.0, 270),
    "C1": (29.1, 44.0, 0),
    # module decoupling: GPS at J4; ESP: C12 (100n) / C11 (10u) above the 3V3 feed line to J2.3 (HW-020)
    "C13": (40.2, 28.65, 180), "C14": (44.5, 28.65, 0),
    "C12": (70.0, 6.9, 90), "C11": (74.5, 6.4, 90),
    # LAY-06 / X-11 (HW-025): bottom test row, one straight row at y 47.3, pitch 4.60, net label below each pad:
    # power group TP1 VIN, TP2 3V3, TP3 GND | radio RS232 group TP6 RTX, TP5 RRX, TP9 GND
    "TP1": (49.56, 47.3, 0), "TP2": (54.16, 47.3, 0), "TP3": (58.76, 47.3, 0), "TP6": (63.36, 47.3, 0),
    "TP5": (67.96, 47.3, 0), "TP9": (72.56, 47.3, 0),
    # HW-024 SP3232E cluster moved 12.5 mm down / 0.3 mm left (REQ-10, HW023 A-01): the radio RS232 lanes leave U2.13/14
    # up to y 33.6 / 34.25 (>= 5.1 mm below the antenna keep-out) and run left/down to J1; logic pins 9..12 go
    # straight up to the J2 gaps 9.55 / 12.09 / 14.63 / 17.17 (ESP_RX2, ESP_TX2, GPS_TX, ESP_RX); pins 7/8 to J5.
    # Pocket left of U2: C10 (VCC, U2.16 row) and C6 (C1+/C1-, U2.1 row); C8 (V+) left-below, C7 / C9 below.
    "U2": (74.55, 38.5, 90),
    "C10": (69.0, 36.413, 90), "C6": (69.0, 40.587, 90),
    "C7": (74.55, 44.2, 0), "C8": (70.4, 44.2, 180), "C9": (78.6, 44.2, 0),
    "R5": (74.0, 10.82, 0), "R2": (69.9, 13.36, 180),
    # LAY-06 / X-11: logic UART group TP4 GTX / TP7 ERX / TP8 GND in one column at x 73.65 (pitch 3.9), labels left
    "TP4": (73.65, 15.9, 0), "TP7": (73.65, 19.8, 0), "TP8": (73.65, 23.7, 0),
    "R6": (77.9, 47.3, 0),                 # right of C7 (designators apart); R6.1 drops into the J1 shell pad
    # X-05: status LEDs in one column at the right edge between H4 and J5, top->bottom PWR, GPS, RADIO, 4.75 mm
    # pitch; each row: series resistor (inboard) -> LED anode, cathode outboard (pad 3.08 mm from the edge).
    # Designator above each part, inverse-contrast function label below each LED (X-07, X-08).
    # HW-024 (HW022 F03): column 0.3 mm left -> LED courtyards 3.08 mm from the right edge
    "R1": (79.3, 10.9, 0), "D4": (83.4, 10.9, 180),
    "R3": (79.3, 15.65, 0), "D5": (83.4, 15.65, 180),
    "R4": (79.3, 20.4, 0), "D6": (83.4, 20.4, 180),
}
LOCKED = {"H1", "H2", "H3", "H4", "J1", "J2", "J3", "J4", "J5", "F1"}
FULL_CONNECT = set()                    # HW-027: no TO-263 tab any more (U1 SOT-23-6)
# high-current / hot-loop GND pads: solid zone connection (GND-06, HW015-F04 / PR2-04)
SOLID_PADS = {("U1", "1"), ("C16", "2"), ("C15", "2"), ("C2", "2"), ("C1", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"),
              ("D2", "2"), ("J5", "3")}   # J5.3: only the pour below it remains after the J5 notch (A-04)


def netlist():
    tmp = os.path.join(tempfile.gettempdir(), PRJ + "_pcb_net.xml")
    subprocess.run([KCLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", tmp,
                    os.path.join(HW, PRJ + ".kicad_sch")], check=True, capture_output=True)
    return ET.parse(tmp).getroot()


def load_fp(fpid):
    lib, name = fpid.split(":")
    path = os.path.join(HW, PRJ + ".pretty") if lib == PRJ else os.path.join(SYSFP, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("footprint not found: " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def build(path=None):
    root = netlist()
    # --dump passes a temp path: NewBoard() writes the file it is given (HW-020: never the real board)
    board = pcbnew.NewBoard(path or os.path.join(HW, PRJ + ".kicad_pcb"))
    board.SetCopperLayerCount(2)
    nets = {}

    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name)
            board.Add(n)
            nets[name] = n
        return nets[name]

    padnet = {}
    for n in root.find("nets"):
        for node in n:
            nm = n.get("name")
            if nm.startswith("unconnected-("):
                nm = nm.replace("/", "{slash}")       # KiCad escapes '/' in no-connect net names (IO20/RX)
            padnet[(node.get("ref"), node.get("pin"))] = nm
    fps = {}
    for c in root.find("components"):
        ref, fpid = c.get("ref"), c.findtext("footprint")
        if not fpid:
            continue                                  # FC1, M1, M2: no footprint (cartridge / modules)
        fp = load_fp(fpid)
        fp.SetReference(ref)
        fp.SetValue(c.findtext("value"))
        props = {p.get("name"): p.get("value") for p in c.findall("property")}
        for fld in list(c.find("fields")):
            nm = fld.get("name")
            if nm == "Footprint":
                continue
            fp.SetField(nm, fld.text or "")
            f = fp.GetField(nm)
            if f:
                f.SetVisible(False)
                f.SetLayer(pcbnew.F_Fab)
        sp = c.find("sheetpath")
        fp.SetPath(pcbnew.KIID_PATH(sp.get("tstamps") + c.findtext("tstamps")))
        fp.SetSheetname(sp.get("names"))
        fp.SetSheetfile(props.get("Sheetfile", ""))
        if "dnp" in props:
            fp.SetDNP(True)
        if "exclude_from_bom" in props:
            fp.SetExcludedFromBOM(True)
        x, y, rot = PLACE[ref]
        board.Add(fp)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(V(x, y))
        for pad in fp.Pads():
            nm = padnet.get((ref, pad.GetNumber()))
            if nm:
                pad.SetNet(net(nm))
            if ref in FULL_CONNECT or (ref, pad.GetNumber()) in SOLID_PADS:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        fp.SetLocked(ref in LOCKED)
        fps[ref] = fp
    missing = set(PLACE) - set(fps)
    if missing:
        raise SystemExit("placement for unknown refs: %s" % missing)
    return board, fps, net


def pad_xy(fps, ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == num:
            return bxy(p.GetPosition())
    raise KeyError((ref, num))


# ---------------------------------------------------------------- net classes (X-06 / LAY-15: one width per class)
# name: (track width, clearance, via dia, via drill, exact net names). Every track is drawn with its class width;
# the same table writes the min = max width rules of Hardware/<PRJ>.kicad_dru.
NETCLASSES = {
    "Default": (0.3, 0.2, 0.6, 0.3, []),
    "GND": (0.5, 0.2, 0.6, 0.3, ["GND"]),
    "3V3": (0.6, 0.2, 0.6, 0.3, ["+3V3"]),
    "VIN": (0.8, 0.2, 0.8, 0.4, ["VIN", "/Power/VIN_F"]),
    "VIN_RAW": (0.6, 0.2, 0.8, 0.4, ["VIN_RAW"]),
    "SW": (1.5, 0.2, 0.8, 0.4, ["/Power/SW"]),
    "Chassis": (1.5, 0.5, 1.3, 0.8, ["CHASSIS_GND"]),
}
# X-06 / LAY-15 / LAY-22 neck-down exceptions (HW-024, HW022 F01/F02): each its own narrow rule, min = max. The only
# track of that net touching the part courtyard is the neck itself (pad -> <= 0.5 mm visible outside the pad).
NECKS = [
    ("Neck U2.16 +3V3 0.3", "A.Type == 'track' && A.NetName == '+3V3' && A.intersectsCourtyard('U2')", 0.3),
    ("Neck U2.15 GND 0.3", "A.Type == 'track' && A.NetName == 'GND' && A.intersectsCourtyard('U2')", 0.3),
    ("Neck R6.1 CHASSIS_GND 0.5", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.intersectsCourtyard('R6')", 0.5),
]


def class_of(net):
    for name, v in NETCLASSES.items():
        if net in v[4]:
            return name
    return "Default"


def cw(net):
    return NETCLASSES[class_of(net)][0]


def write_dru():
    lines = ["(version 1)",
             "# ASELGATE_4021-R01 (X-06, LAY-15): one track width per net class, min = max. Generated by pcb_build.py",
             "# from Hardware-Library/drc-rules/hfa-netclass-width.kicad_dru; later rules win in KiCad."]
    for name, v in NETCLASSES.items():
        lines += ['', '(rule "%s width fixed"' % name,
                  "  (condition \"(A.Type == 'track' || A.Type == 'arc') && A.NetClass == '%s'\")" % name,
                  "  (constraint track_width (min %smm) (max %smm)))" % (v[0], v[0])]
    for nm, cond, w in NECKS:
        lines += ['', '(rule "%s"' % nm, '  (condition "%s")' % cond,
                  "  (constraint track_width (min %smm) (max %smm)))" % (w, w)]
    with open(os.path.join(HW, PRJ + ".kicad_dru"), "w", encoding="utf8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


# ---------------------------------------------------------------- routing (net, layer, width, points)
# A point is (x, y) in board mm or "REF.PAD" (pad centre). Routes are listed per net; see the routing summary.
ROUTES = [
    # --- input: J1.2 -> F1 -> D1 -> VIN bus (D2 TVS, C15 10u, C2 100n, C1 bulk) -> U1.1
    ("VIN_RAW", F, 0, ["J1.2", (52.17, H - 6.0), (36.86, H - 6.0), "F1.1"]),
    ("/Power/VIN_F", F, 0, ["F1.2", (12.1, 52.6), (8.0, 48.5), "D1.2"]),
    ("VIN", F, 0, ["D1.1", "D2.1", (14.4, 42.0), (16.2, 43.8), "C15.1"]),
    ("VIN", F, 0, ["C15.1", "C2.1"]),                              # C15 -> C2 (HW-027: U1 feed unrouted)
    ("VIN", F, 0, ["C15.1", (19.525, 46.3), (24.1, 46.3), "C1.1"]),  # -> C1.1 bulk
    # LAY-06: VIN test pad TP1 in the bottom test row (below C1/C4, above the F1 holder)
    ("VIN", F, 0, [(24.1, 46.3), (24.1, 47.6), (24.9, 48.4), (48.46, 48.4), "TP1.1"]),
    # --- buck hot loop / switch node / output
    ("GND", F, 0, ["C15.2", (22.475, 42.2), "C2.2"]),                # Cin GND (HW-027: U1 hot loop unrouted)
    ("+3V3", F, 0, ["L1.2", "C3.1"]),
    ("+3V3", F, 0, ["C3.1", "C5.1"]),                                # HW-027: C3 -> C5 (x 41.15)
    ("+3V3", F, 0, ["C5.1", "C4.1"]),                                # C5 -> C4 (x 41.15)
    # --- 3V3 distribution: C3 -> GPS (C13/C14/J4.1); C4 -> straight bus y 45.4 -> TP2 -> hop 1 under the radio lanes
    ("+3V3", F, 0, [(41.15, 35.0), (41.15, 17.6), "J4.1"]),                    # C3.1 -> C13.1 -> J4.1 (GPS VCC)
    ("+3V3", F, 0, ["C13.1", "C14.1"]),
    ("+3V3", F, 0, ["C4.1", (39.8, 45.4), (65.37, 45.4)]),
    ("+3V3", F, 0, ["TP2.1", (54.16, 45.4)]),
    ("+3V3", B, 0, [(65.37, 45.4), (67.32, 45.4)]),                    # hop 1 (B.Cu 1.95) under RADIO_TX/RX
    # riser into the U2 pocket -> C10.2 -> neck-down (0.3, inside the U2 courtyard) -> U2.16
    ("+3V3", F, 0, [(67.32, 45.4), (67.32, 35.638), "C10.2", (71.42, 35.638)]),
    ("+3V3", F, 0.3, [(71.42, 35.638), "U2.16"]),
    # below the charge pump -> right -> hop 2 (B.Cu 2.15) under RS232_RX2/TX2 -> LED / ESP bus x 77.55
    ("+3V3", F, 0, [(67.32, 45.4), (83.55, 45.4), (83.55, 39.3)]),
    ("+3V3", B, 0, [(83.55, 39.3), (81.4, 39.3)]),
    ("+3V3", F, 0, [(81.4, 39.3), (81.4, 37.35), (77.55, 33.5), (77.55, 8.28), "J2.3"]),
    ("+3V3", F, 0, ["C12.1", (70.0, 8.28)]),
    ("+3V3", F, 0, ["C11.1", (74.5, 8.28)]),
    ("+3V3", F, 0, ["R1.1", (77.55, 10.9)]),
    ("+3V3", F, 0, ["R3.1", (77.55, 15.65)]),
    ("+3V3", F, 0, ["R4.1", (77.55, 20.4)]),
    # hop 3 (B.Cu 4.5 mm) from the feed line down into the lane channels: R5 (ESP_TX2) and R2 (GPS_TX) pull-ups
    ("+3V3", F, 0, [(71.95, 8.28), (71.95, 8.9)]),
    ("+3V3", B, 0, [(71.95, 8.9), (71.95, 10.82), (71.95, 13.36)]),
    ("+3V3", F, 0, [(71.95, 10.82), "R5.1"]),
    ("+3V3", F, 0, [(71.95, 13.36), "R2.1"]),
    # --- SP3232E: GND neck-down (0.3) to a via under the body, decoupling, charge pump
    ("GND", F, 0.3, ["U2.15", (72.925, 36.875)]),
    ("GND", F, 0, ["C10.1", (69.0, 38.5)]),
    ("Net-(U2-C1+)", F, 0, ["U2.1", "C6.1"]),
    ("Net-(U2-C1-)", F, 0, ["U2.3", (73.575, 39.812), "C6.2"]),
    ("Net-(U2-VS+)", F, 0, ["U2.2", (72.925, 42.45), "C8.1"]),
    ("Net-(U2-C2+)", F, 0, ["U2.4", (74.225, 43.4), (73.775, 43.85), "C7.1"]),
    ("Net-(U2-C2-)", F, 0, ["U2.5", (74.875, 43.4), (75.325, 43.85), "C7.2"]),
    ("Net-(U2-VS-)", F, 0, ["U2.6", (75.525, 42.9), (77.825, 42.9), "C9.1"]),
    # --- RS232 port 2 (J5): TX2 under the U2 body, both lanes 0.65 mm apart up the left side of J5
    ("RS232_TX2", F, 0, ["U2.7", (76.175, 40.0), (82.25, 40.0), (82.25, 32.6), "J5.1"]),
    ("RS232_RX2", F, 0, ["U2.8", (82.9, 41.3625), (82.9, 35.14), "J5.2"]),
    # --- radio RS232 (J1): up out of U2.13/14 to y 33.6 / 34.25 (>= 5.1 mm from the antenna keep-out), left,
    # down to J1.7 / J1.15 as a 0.65 mm pair; RX jogs to the J1.15 column above J1
    ("RADIO_TX_232", F, 0, ["U2.13", (74.225, 33.6), (66.02, 33.6), "J1.7"]),
    ("RADIO_TX_232", F, 0, ["TP6.1", (66.02, 47.3)]),
    ("RADIO_RX_232", F, 0, ["U2.14", (73.575, 34.25), (66.67, 34.25), (66.67, 49.0), (67.405, 49.735), "J1.15"]),
    ("RADIO_RX_232", F, 0, [(66.67, 47.3), "TP5.1"]),
    # --- logic lanes to the ESP32 (J3) and GPS (J4) through the J2/J3 header gaps above the keep-out
    ("/RS232 & Modules/ESP_RX2", F, 0, ["U2.9", (76.825, 9.55), (51.6, 9.55), (50.33, 8.28), "J3.3"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["U2.10", (76.175, 12.09), (48.4, 12.09), (48.4, 5.74), "J3.2"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["R5.2", (74.825, 12.09)]),
    ("/RS232 & Modules/GPS_TX", F, 0, ["U2.11", (75.525, 14.63), (45.6, 14.63), (43.49, 12.52), "J4.3"]),
    ("/RS232 & Modules/GPS_TX", F, 0, ["R2.2", (69.075, 14.63)]),
    ("/RS232 & Modules/GPS_TX", F, 0, ["TP4.1", (73.65, 14.63)]),
    ("/RS232 & Modules/ESP_RX", F, 0, ["U2.12", (74.875, 17.17), (47.7, 17.17), (47.7, 15.9)]),
    ("/RS232 & Modules/ESP_RX", B, 0, [(47.7, 15.9), (47.7, 13.36)]),          # hop under GPS_TX (2.5 mm)
    ("/RS232 & Modules/ESP_RX", F, 0, [(47.7, 13.36), (47.7, 3.2), "J3.1"]),
    ("/RS232 & Modules/ESP_RX", F, 0, ["TP7.1", (74.875, 19.8)]),
    # --- status LEDs: short B.Cu hops under ESP_TX2 / ESP_RX2 / 3V3 bus, then F.Cu to the cathodes from below
    ("/RS232 & Modules/GPS_TX", B, 0, [(75.525, 20.3), (77.825, 18.0), (78.45, 18.0)]),
    ("/RS232 & Modules/GPS_TX", F, 0, [(78.45, 18.0), (84.1875, 18.0), "D5.1"]),
    ("/RS232 & Modules/ESP_RX", B, 0, [(74.875, 21.6), (76.275, 23.0), (78.45, 23.0)]),
    ("/RS232 & Modules/ESP_RX", F, 0, [(78.45, 23.0), (84.1875, 23.0), "D6.1"]),
    ("Net-(D4-A)", F, 0, ["R1.2", "D4.2"]),
    ("Net-(D5-A)", F, 0, ["R3.2", "D5.2"]),
    ("Net-(D6-A)", F, 0, ["R4.2", "D6.2"]),
    # --- chassis bond: J1 shells -> ring; R6.1 (0603) entered with a 0.5 mm neck-down inside the R6 courtyard
    ("CHASSIS_GND", B, 0, [(42.435, SHY), (42.435, H - 1.05)]),      # J1 shell -> ring (bottom, under VIN_RAW)
    ("CHASSIS_GND", F, 0, [(75.755, SHY), (75.755, H - 1.05)]),
    ("CHASSIS_GND", F, 0.5, ["R6.1", (77.075, 48.86)]),
    ("CHASSIS_GND", F, 0, [(77.075, 48.86), (77.075, 52.2)]),     # ends inside the J1 shell pad (r 2.0)
    # --- GND pad stubs to vias (vias right at the high-current pads)
    ("GND", F, 0, ["C15.2", (23.6, 43.8)]),
    ("GND", F, 0, ["C1.2", (34.2, 44.0)]),
    ("GND", F, 0, ["C1.2", (31.8, 46.2)]),
    ("GND", F, 0, ["D2.2", (14.3, 46.0)]),
    ("GND", F, 0, ["C3.2", (47.6, 35.0)]),
    ("GND", F, 0, ["C4.2", (47.6, 43.6)]),                           # via 0.25 mm clear of the pad (HW023 A-05)
    ("GND", F, 0, ["C5.2", (44.6, 38.0)]),
    ("GND", F, 0, ["D4.1", (85.0, 11.7125)]),
    ("GND", F, 0, ["C13.2", (39.25, 27.1)]),
    ("GND", F, 0, ["C14.2", (45.275, 27.1)]),
    ("GND", F, 0, ["C12.2", (70.0, 4.7)]),
    ("GND", F, 0, ["C11.2", (74.5, 3.9)]),
    ("GND", F, 0, ["C8.2", (69.625, 42.9)]),
    ("GND", F, 0, ["C9.2", (79.375, 42.9)]),
    ("GND", F, 0, ["TP3.1", (58.76, 48.8)]),
    ("GND", F, 0, ["TP9.1", (72.56, 48.8)]),
    ("GND", F, 0, ["TP8.1", (73.65, 25.25)]),
    ("GND", F, 0, ["R6.2", (80.1, 47.3)]),
]
VIAS = [  # (net, x, y, diameter, drill)
    ("+3V3", 65.37, 45.4, 0.6, 0.3), ("+3V3", 67.32, 45.4, 0.6, 0.3), ("+3V3", 83.55, 39.3, 0.6, 0.3),
    ("+3V3", 81.4, 39.3, 0.6, 0.3), ("+3V3", 71.95, 8.9, 0.6, 0.3), ("+3V3", 71.95, 10.82, 0.6, 0.3),
    ("+3V3", 71.95, 13.36, 0.6, 0.3),
    ("/RS232 & Modules/ESP_RX", 47.7, 15.9, 0.6, 0.3), ("/RS232 & Modules/ESP_RX", 47.7, 13.36, 0.6, 0.3),
    ("/RS232 & Modules/ESP_RX", 74.875, 21.6, 0.6, 0.3), ("/RS232 & Modules/ESP_RX", 78.45, 23.0, 0.6, 0.3),
    ("/RS232 & Modules/GPS_TX", 75.525, 20.3, 0.6, 0.3), ("/RS232 & Modules/GPS_TX", 78.45, 18.0, 0.6, 0.3),
    ("CHASSIS_GND", 42.435, H - 1.05, 1.3, 0.8),
    # hot-loop / output-cap GND vias right at the pads
    ("GND", 23.6, 43.8, 0.8, 0.4), ("GND", 22.475, 42.2, 0.8, 0.4),
    ("GND", 34.2, 44.0, 0.8, 0.4), ("GND", 31.8, 46.2, 0.8, 0.4), ("GND", 47.6, 35.0, 0.8, 0.4),
    ("GND", 47.6, 43.6, 0.8, 0.4), ("GND", 44.6, 38.0, 0.8, 0.4),
    # other pad GND vias
    ("GND", 14.3, 46.0, 0.8, 0.4), ("GND", 39.25, 27.1, 0.6, 0.3), ("GND", 45.275, 27.1, 0.6, 0.3),
    ("GND", 70.0, 4.7, 0.6, 0.3), ("GND", 74.5, 3.9, 0.6, 0.3), ("GND", 72.925, 36.875, 0.6, 0.3),
    ("GND", 69.0, 38.5, 0.6, 0.3), ("GND", 69.625, 42.9, 0.6, 0.3), ("GND", 79.375, 42.9, 0.6, 0.3),
    ("GND", 44.0, 46.9, 0.6, 0.3),     # stitches the 1.8 mm pour strip between the 3V3 bus and the TP1 VIN feed (X-09)
    ("GND", 85.0, 11.7125, 0.6, 0.3), ("GND", 58.76, 48.8, 0.6, 0.3), ("GND", 72.56, 48.8, 0.6, 0.3), ("GND", 73.65, 25.25, 0.6, 0.3), ("GND", 80.1, 47.3, 0.6, 0.3),
]


def chamfer_routes(routes, vias, chamfer=0.5):
    """LAY-05: replace every 90-degree corner of an axis-aligned route with a 45-degree chamfer, except corners that
    are junctions (shared with another route end or a via)."""
    from collections import Counter
    key = lambda q: (round(q[0], 4), round(q[1], 4))
    use = Counter()
    for _, _, _, pts in routes:
        for q in pts:
            use[key(q)] += 1
        use[key(pts[0])] += 1
        use[key(pts[-1])] += 1
    for v in vias:
        use[key(v)] += 2
    axis = lambda d: abs(d[0]) < 1e-3 or abs(d[1]) < 1e-3
    out = []
    for nm, layer, w, pts in routes:
        new = [pts[0]]
        for k in range(1, len(pts) - 1):
            a, p, b = pts[k - 1], pts[k], pts[k + 1]
            d1 = (a[0] - p[0], a[1] - p[1])
            d2 = (b[0] - p[0], b[1] - p[1])
            L1, L2 = math.hypot(*d1), math.hypot(*d2)
            perp = abs(d1[0] * d2[0] + d1[1] * d2[1]) < 1e-3 * (L1 + L2)   # pad centres are rounded to 0.1 um
            if use[key(p)] > 1 or not (axis(d1) and axis(d2) and perp) or min(L1, L2) < 0.3:
                new.append(p)
                continue
            c = min(chamfer, 0.45 * L1, 0.45 * L2)
            new.append((p[0] + d1[0] / L1 * c, p[1] + d1[1] / L1 * c))
            new.append((p[0] + d2[0] / L2 * c, p[1] + d2[1] / L2 * c))
        new.append(pts[-1])
        out.append((nm, layer, w, new))
    return out


def resolve(fps, p):
    if isinstance(p, str):
        ref, num = p.split(".", 1)
        return pad_xy(fps, ref, num)
    return p


def add_track(board, net, layer, w, a, b):
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net)
    board.Add(t)


def add_arc(board, net, layer, w, a, m, b):
    t = pcbnew.PCB_ARC(board)
    t.SetStart(V(*a)); t.SetMid(V(*m)); t.SetEnd(V(*b)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net)
    board.Add(t)


def add_via(board, net, x, y, d, drill):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(F, B); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(drill)); v.SetNet(net)
    board.Add(v)
    return v


def gshape(board, layer, w, a, b=None, mid=None, end=None):
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC if mid else pcbnew.SHAPE_T_SEGMENT)
    if mid:
        s.SetArcGeometry(V(*a), V(*mid), V(*end))
    else:
        s.SetStart(V(*a)); s.SetEnd(V(*b))
    s.SetLayer(layer); s.SetWidth(FromMM(w))
    board.Add(s)


def text(board, s, x, y, size=1.0, th=0.15, angle=0, layer=pcbnew.F_SilkS, just=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetLayer(layer); t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(th)); t.SetTextAngleDegrees(angle); t.SetPosition(V(x, y))
    if just:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if just < 0 else pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    board.Add(t)


def poly_zone(board, pts, layers, net=None, rule=False):
    z = pcbnew.ZONE(board)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(FromMM(x + OX), FromMM(y + OY))
    if rule:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net)
        z.SetLocalClearance(FromMM(0.25)); z.SetMinThickness(FromMM(0.5))         # X-09: no necks < 0.5 mm
        z.SetThermalReliefGap(FromMM(0.4)); z.SetThermalReliefSpokeWidth(FromMM(0.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


def outline_and_ring(board, fps, net):
    r = RC
    # Edge.Cuts: rectangle with R2 corners
    for (a, b) in (((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))):
        gshape(board, pcbnew.Edge_Cuts, 0.1, a, b)
    k = r * (1 - 1 / math.sqrt(2))
    for c in (((0, r), (k, k), (r, 0)), ((W - r, 0), (W - k, k), (W, r)),
              ((W, H - r), (W - k, H - k), (W - r, H)), ((r, H), (k, H - k), (0, H - r))):
        gshape(board, pcbnew.Edge_Cuts, 0.1, c[0], mid=c[1], end=c[2])
    # CHASSIS_GND ring: 1.50 mm copper on both layers, centre line 1.05 mm from the edge, open mask
    c, w = 1.05, 1.5
    ch = net("CHASSIS_GND")
    # closed ring (X-04: the ESP32 antenna is no longer at an edge; the USB-C end at the top edge sits 8.5 mm
    # above the board on the sockets, so the ring stays continuous under it)
    rr = r - c
    m = rr / math.sqrt(2)
    segs = [((r, c), (W - r, c)), ((W - c, r), (W - c, H - r)),
            ((W - r, H - c), (r, H - c)), ((c, H - r), (c, r))]
    kx0 = kx1 = None
    arcs = [((c, r), (r - m, r - m), (r, c)), ((W - r, c), (W - r + m, r - m), (W - c, r)),
            ((W - c, H - r), (W - r + m, H - r + m), (W - r, H - c)), ((r, H - c), (r - m, H - r + m), (c, H - r))]
    for layer, mask in ((F, pcbnew.F_Mask), (B, pcbnew.B_Mask)):
        for a, b in segs:
            add_track(board, ch, layer, w, a, b)
            gshape(board, mask, w, a, b)
        for a, mm, b in arcs:
            add_arc(board, ch, layer, w, a, mm, b)
            gshape(board, mask, w, a, mid=mm, end=b)
    # stitching vias every ~3.0 mm along the straight runs, clear of the M3 holes and the antenna gap
    holes = [PLACE[h][:2] for h in ("H1", "H2", "H3", "H4")]
    placed = []
    for a, b in segs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(round(L / 3.0)))
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n
            y = a[1] + (b[1] - a[1]) * i / n
            if min(math.hypot(x - hx, y - hy) for hx, hy in holes) < 4.3:
                continue
            if any(math.hypot(x - px, y - py) < 2.0 for px, py in placed):
                continue
            if abs(x - 42.435) < 1.0 and abs(y - (H - c)) < 0.1:
                continue                                              # already a CHASSIS via there
            add_via(board, ch, x, y, 1.3, 0.8)
            placed.append((x, y))
    return kx0, kx1


def pours(board, net):
    g = net("GND")
    e = 2.3                                                           # 0.5 mm gap to the ring inner edge
    # notch right of the J5 pin column (x > 84.9): no GND tooth fed by one J5.3 spoke (HW023 A-04, X-09)
    rect = [(e, e), (W - e, e), (W - e, 31.3), (84.9, 31.3), (84.9, 38.9), (W - e, 38.9), (W - e, H - e), (e, H - e)]
    zf = poly_zone(board, rect, [F], g)
    zb = poly_zone(board, rect, [B], g)
    zf.SetAssignedPriority(0); zb.SetAssignedPriority(0)
    # screw-head keep-out (M3 head 6.0 + 0.5 mm => r 3.5): no pour, no vias on both layers
    for h in ("H1", "H2", "H3", "H4"):
        hx, hy = PLACE[h][:2]
        poly_zone(board, [(hx + 3.5 * math.cos(2 * math.pi * i / 32), hy + 3.5 * math.sin(2 * math.pi * i / 32))
                          for i in range(32)], [F, B], rule=True)


def design_rules(board):
    ds = board.GetDesignSettings()
    ds.m_MinClearance = FromMM(0.2)
    ds.m_TrackMinWidth = FromMM(0.2)
    ds.m_ViasMinSize = FromMM(0.6)
    ds.m_ViasMinAnnularWidth = FromMM(0.15)
    ds.m_MinThroughDrill = FromMM(0.3)
    ds.m_CopperEdgeClearance = FromMM(0.3)
    ds.m_HoleToHoleMin = FromMM(0.5)
    ds.m_HoleClearance = FromMM(0.25)
    ds.m_SilkClearance = FromMM(0.15)
    ds.m_MinSilkTextHeight = FromMM(0.8)
    ds.m_MinSilkTextThickness = FromMM(0.15)
    ds.m_SolderMaskExpansion = 0
    ds.m_SolderMaskMinWidth = FromMM(0.1)
    ns = ds.m_NetSettings
    d = ns.GetDefaultNetclass()
    d.SetTrackWidth(FromMM(NETCLASSES["Default"][0])); d.SetClearance(FromMM(0.2)); d.SetViaDiameter(FromMM(0.6)); d.SetViaDrill(FromMM(0.3))
    ns.ClearNetclasses(); ns.ClearNetclassPatternAssignments(); ns.ClearNetclassLabelAssignments()
    for name, (tw, cl, vd, vdr, pats) in NETCLASSES.items():
        if name == "Default":
            continue
        nc = pcbnew.NETCLASS(name)
        nc.SetTrackWidth(FromMM(tw)); nc.SetClearance(FromMM(cl)); nc.SetViaDiameter(FromMM(vd)); nc.SetViaDrill(FromMM(vdr))
        ns.SetNetclass(name, nc)
        for pt in pats:
            ns.SetNetclassPatternAssignment(pt, name)
    tb = board.GetTitleBlock()
    tb.SetTitle("GPS Modul - AselGate APRS iGate (ASELGATE-4021)"); tb.SetRevision("R01"); tb.SetDate(DATE)
    tb.SetCompany("TA2DOU - Dogu")


def fix_project(pro_backup, excl=None):
    """SaveBoard rewrites the .kicad_pro: keep its board/net sections, restore the original schematic section,
    set the LAY-30 silkscreen checks to error and record the by-design DRC exclusions."""
    p = os.path.join(HW, PRJ + ".kicad_pro")
    with open(p, encoding="utf8") as fh:
        d = json.load(fh)
    for k in ("schematic", "sheets", "text_variables", "meta"):
        if k in pro_backup:
            d[k] = pro_backup[k]
    # drop the defaults SaveBoard injects into the schematic section (build.py owns that section)
    sch = d.get("schematic", {})
    if [s.get("uuid") for s in sch.get("top_level_sheets", [])] == ["00000000-0000-0000-0000-000000000000"]:
        sch.pop("top_level_sheets")
    for k, v in (("bus_aliases", {}), ("legacy_lib_dir", ""), ("legacy_lib_list", [])):
        if sch.get(k, None) == v:
            sch.pop(k)
    sev = d.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rule_severities", {})
    for k in ("silk_overlap", "silk_over_copper", "silk_edge_clearance", "text_height", "text_thickness",
              "courtyards_overlap", "lib_footprint_mismatch"):
        sev[k] = "error"
    sev["lib_footprint_issues"] = "warning"
    if excl is not None:
        ds = d["board"]["design_settings"]
        ds["drc_exclusions"] = [[k, v] for k, v in sorted(excl.items())]
    with open(p, "w", encoding="utf8", newline="\n") as fh:
        json.dump(d, fh, indent=2)
        fh.write("\n")


def split_tracks(board):
    """Split straight tracks wherever a same-net track end, via or pad centre lies on them (clean T-junctions)."""
    from collections import defaultdict
    pts = defaultdict(set)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            for l in (F, B):
                pts[(t.GetNetCode(), l)].add((t.GetPosition().x, t.GetPosition().y))
        else:
            for q in (t.GetStart(), t.GetEnd()):
                pts[(t.GetNetCode(), t.GetLayer())].add((q.x, q.y))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            for l in (F, B):
                if pad.IsOnLayer(l) and pad.GetNetCode() > 0:
                    pts[(pad.GetNetCode(), l)].add((pad.GetPosition().x, pad.GetPosition().y))
    for t in [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]:
        a, b = t.GetStart(), t.GetEnd()
        ax, ay, bx, by = a.x, a.y, b.x, b.y
        L2 = (bx - ax) ** 2 + (by - ay) ** 2
        if L2 == 0:
            continue
        inner = []
        for (px, py) in pts[(t.GetNetCode(), t.GetLayer())]:
            u = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2
            if u <= 1e-6 or u >= 1 - 1e-6:
                continue
            cross = abs((px - ax) * (by - ay) - (py - ay) * (bx - ax)) / math.sqrt(L2)
            if cross < 2000:                                           # 2 um
                inner.append((u, px, py))
        if not inner:
            continue
        chain = [(ax, ay)] + [(px, py) for u, px, py in sorted(inner)] + [(bx, by)]
        for (x1, y1), (x2, y2) in zip(chain, chain[1:]):
            n = pcbnew.PCB_TRACK(board)
            n.SetStart(VECTOR2I(x1, y1)); n.SetEnd(VECTOR2I(x2, y2)); n.SetWidth(t.GetWidth())
            n.SetLayer(t.GetLayer()); n.SetNet(t.GetNet())
            board.Add(n)
        board.Remove(t)


# ---------------------------------------------------------------- silkscreen (X-07 / X-08, LAY-30, PCB-19/20)
# Designators: 1.0 / 0.15 mm, placed automatically ABOVE the part; fallback BELOW, then LEFT (user order); 0 deg,
# 90 deg (read from the right edge) only if no 0 deg spot exists. Parts whose "part box" is the pin header only
# (the module outline is the module itself, not a place for text): J2, J3.
PIN_BOX_ONLY = {"J2", "J3"}
TXT_H, TXT_T, SILK_GAP = 1.0, 0.15, 0.25
# board texts: (text, x, y, angle, justify -1 left / 0 centre / 1 right, knockout)
TEXTS = [
    # F-205 dual-supply warning + board ID, 0 deg, in the free block right below the ESP32 module (HW-020)
    ("USB takiliyken", 56.0, 30.45, 0, 0, False), ("telsizi kapat", 56.0, 32.05, 0, 0, False),
    ("ASELGATE-4021-R01", 56.0, 34.35, 0, 0, False), (DATE, 56.0, 35.95, 0, 0, False),
    ("TA2DOU - by Dogu", 56.0, 37.55, 0, 0, False),
    ("DB15 RADIO", 81.7, 48.9, 0, 0, False),      # right of the J1 shell (test row above J1)
    # LAY-06 test groups: bottom row (power + radio RS232, label centred below each pad); logic UART column (labels left)
    ("VIN", 49.56, 49.12, 0, 0, False), ("3V3", 54.16, 49.12, 0, 0, False), ("GND", 58.76, 49.12, 0, 0, False),
    ("RTX", 63.36, 49.12, 0, 0, False), ("RRX", 67.96, 49.12, 0, 0, False), ("GND", 72.56, 49.12, 0, 0, False),
    ("GTX", 72.3, 15.9, 0, 1, False), ("ERX", 72.3, 19.8, 0, 1, False), ("GND", 72.3, 23.7, 0, 1, False),
    # J5 pin names, left of the pins
    ("TX", 82.9, 32.6, 0, 1, False), ("RX", 82.9, 35.14, 0, 1, False), ("GND", 82.9, 37.68, 0, 1, False),
    # X-08: inverse-contrast LED function labels right below each LED, and the group marking
    ("PWR", 82.9, 12.6, 0, 0, True), ("GPS", 82.9, 17.35, 0, 0, True), ("RADIO", 82.9, 22.1, 0, 0, True),
    ("DEBUG", 82.7, 24.75, 0, 0, True),
]
LOGO_POS = (56.0, 40.6, 0)
REF_REPORT = []
# fixed designator spots (X-07 'above', checked by DRC): J1 above the left end of its body, because the space above the
# J1 centre is the LAY-06 test-label row
REF_FORCE = {"J1": (44.0, 49.12)}


def _box(item, grow=0.0):
    if item.GetClass() in ("PCB_TEXT", "PCB_FIELD"):
        bb = item.GetEffectiveShape(pcbnew.F_SilkS).BBox()      # glyph (or knockout box) extent, not line height
    else:
        bb = item.GetBoundingBox()
    return (ToMM(bb.GetLeft()) - OX - grow, ToMM(bb.GetTop()) - OY - grow,
            ToMM(bb.GetRight()) - OX + grow, ToMM(bb.GetBottom()) - OY + grow)


def _hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def silk(board, fps):
    """Board texts, DOU-02 logo and automatic designator placement (above -> below -> left)."""
    obst = []
    for s, x, y, a, j, ko in TEXTS:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(VECTOR2I(FromMM(TXT_H), FromMM(TXT_H)))
        t.SetTextThickness(FromMM(TXT_T)); t.SetTextAngleDegrees(a); t.SetPosition(V(x, y))
        if j:
            t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if j < 0 else pcbnew.GR_TEXT_H_ALIGN_RIGHT)
        if ko:
            t.SetIsKnockout(True)
        board.Add(t)
        obst.append(_box(t, 0.15))
    logo = load_fp(PRJ + ":DOU-02_Logo_6.0x2.2mm")
    logo.SetReference("LOGO1")
    board.Add(logo)
    logo.SetOrientationDegrees(LOGO_POS[2])
    logo.SetPosition(V(LOGO_POS[0], LOGO_POS[1]))
    logo.SetLocked(True)
    for g in logo.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() != "PCB_TEXT":
            obst.append(_box(g, 0.15))
    parts = {}
    for ref, fp in fps.items():
        pads = [_box(p) for p in fp.Pads()]
        for p in fp.Pads():
            obst.append(_box(p, 0.2))
        sil = []
        for g in fp.GraphicalItems():
            if g.GetLayer() != pcbnew.F_SilkS or g.GetClass() == "PCB_TEXT":
                continue
            if g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                a_, b_ = g.GetStart(), g.GetEnd()
                n = max(1, int(ToMM((b_ - a_).EuclideanNorm()) / 0.2))
                w = ToMM(g.GetWidth()) / 2 + 0.15
                for i in range(n + 1):
                    px = ToMM(a_.x + (b_.x - a_.x) * i / n) - OX
                    py = ToMM(a_.y + (b_.y - a_.y) * i / n) - OY
                    obst.append((px - w, py - w, px + w, py + w))
            elif g.GetClass() == "PCB_SHAPE" and g.GetShape() in (pcbnew.SHAPE_T_RECT, pcbnew.SHAPE_T_POLY):
                pts = [(ToMM(c.x) - OX, ToMM(c.y) - OY) for c in g.GetCorners()] if g.GetShape() == pcbnew.SHAPE_T_RECT                     else [(ToMM(c.x) - OX, ToMM(c.y) - OY) for c in g.GetPolyPoints()]
                w = ToMM(g.GetWidth()) / 2 + 0.15
                for (ax, ay), (bx_, by_) in zip(pts, pts[1:] + pts[:1]):
                    n = max(1, int(math.hypot(bx_ - ax, by_ - ay) / 0.2))
                    for i in range(n + 1):
                        px, py = ax + (bx_ - ax) * i / n, ay + (by_ - ay) * i / n
                        obst.append((px - w, py - w, px + w, py + w))
            else:
                obst.append(_box(g, 0.15))
            sil.append(_box(g))
        boxes = pads if ref in PIN_BOX_ONLY else pads + sil
        parts[ref] = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                      max(b[2] for b in boxes), max(b[3] for b in boxes))
    lim = (2.1, 2.1, W - 2.1, H - 2.1)
    for ref in sorted(fps, key=lambda r: (parts[r][2] - parts[r][0]) * (parts[r][3] - parts[r][1])):
        t = fps[ref].Reference()
        t.SetTextSize(VECTOR2I(FromMM(TXT_H), FromMM(TXT_H))); t.SetTextThickness(FromMM(TXT_T))
        t.SetVisible(True); t.SetKeepUpright(False); t.SetLayer(pcbnew.F_SilkS)
        x0, y0, x1, y1 = parts[ref]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        done = None
        if ref in REF_FORCE:
            t.SetTextAngleDegrees(0); t.SetPosition(V(*REF_FORCE[ref]))
            obst.append(_box(t, 0.15))
            REF_REPORT.append("%s: above (fixed spot)" % ref)
            continue
        for ang in (0, 90):
            t.SetTextAngleDegrees(ang)
            t.SetPosition(V(cx, cy))
            bx = _box(t)
            w, h = bx[2] - bx[0], bx[3] - bx[1]
            cands = []
            for side, (px, py) in (("above", (cx, y0 - SILK_GAP - h / 2)), ("below", (cx, y1 + SILK_GAP + h / 2)),
                                   ("left", (x0 - SILK_GAP - w / 2, cy))):
                for d in (0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.6, -1.6, 2.0, -2.0):
                    # small gap nudges (+0.1 toward / -0.15 away from the part) before giving up a side (X-07)
                    for g in (0, 0.1, -0.15):
                        sg = -g if side == "below" else g
                        cands.append((side, (px + d, py + sg) if side != "left" else (px + g, py + d)))
            for side, (px, py) in cands:
                t.SetPosition(V(px, py))
                bx = _box(t)
                if bx[0] < lim[0] or bx[1] < lim[1] or bx[2] > lim[2] or bx[3] > lim[3]:
                    continue
                hit = [o for o in obst if _hit(bx, o)]
                if hit:
                    if os.environ.get("DBGREF") == ref and ang == 0 and side != "left":
                        print(ref, side, [round(v, 2) for v in bx], "blocked by", [[round(v, 2) for v in o] for o in hit[:3]])
                    continue
                done = (side, ang)
                break
            if done:
                break
        if not done:
            t.SetTextAngleDegrees(0); t.SetPosition(V(cx, y0 - SILK_GAP - 0.5))
            done = ("NOT PLACED", 0)
        obst.append(_box(t, 0.15))
        if done != ("above", 0):
            REF_REPORT.append("%s: %s, %d deg" % (ref, done[0], done[1]))
    print("designator fallbacks:", "; ".join(REF_REPORT) or "none")


def main():
    pro = os.path.join(HW, PRJ + ".kicad_pro")
    with open(pro, encoding="utf8") as fh:
        pro_backup = json.load(fh)
    board, fps, net = build()
    design_rules(board)
    write_dru()
    outline_and_ring(board, fps, net)
    pours(board, net)
    if ROUTE:
        routes = [(nm, layer, w, [resolve(fps, p) for p in pts]) for nm, layer, w, pts in ROUTES]
        for nm, layer, w, pts in chamfer_routes(routes, [(x, y) for _, x, y, _, _ in VIAS]):
            n = net(nm)
            for a, b in zip(pts, pts[1:]):
                add_track(board, n, layer, w or cw(nm), a, b)
        for nm, x, y, d, dr in VIAS:
            add_via(board, net(nm), x, y, d, dr)
    split_tracks(board)
    silk(board, fps)
    group = pcbnew.PCB_GROUP(board)
    group.SetName("ESP32-C3 SuperMini J2+J3 (15.24 mm, locked)")
    board.Add(group)
    group.AddItem(fps["J2"]); group.AddItem(fps["J3"]); group.SetLocked(True)
    out = os.path.join(HW, PRJ + ".kicad_pcb")
    pcbnew.SaveBoard(out, board)
    fix_project(pro_backup)
    # reload so the net classes from the project file are resolved, then fill the pours
    board = pcbnew.LoadBoard(out)
    if ROUTE:
        stitch(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out, board)
    fix_project(pro_backup, exclusions(board))
    print("saved", out)


def stitch(board, step=3.5, d=0.6, drill=0.3):
    """GND stitching vias on a grid: only where both GND pours fill around the via, clear of every other copper
    item (>= 0.35 mm), pads, holes, keep-outs and silkscreen text (GND-05, GND-07)."""
    gnd = board.GetNetInfo().GetNetItem("GND")
    r = FromMM(d / 2)
    obst = []                                        # (shape, clearance)
    for fp in board.GetFootprints():
        for p in fp.Pads():
            for l in (F, B):
                if p.IsOnLayer(l):
                    obst.append((p.GetEffectiveShape(l), r + FromMM(0.35)))
            if p.GetDrillSize().x:
                obst.append((p.GetEffectiveHoleShape(), r + FromMM(0.5)))
        texts = [fp.Reference()] + [g for g in fp.GraphicalItems()
                                    if g.GetClass() == "PCB_TEXT" and g.GetLayer() == pcbnew.F_SilkS]
        for t in texts:
            obst.append((t.GetEffectiveShape(), r + FromMM(0.2)))
        for z in fp.Zones():
            obst.append((z.Outline(), FromMM(0.8)))
    for t in board.GetTracks():
        clr = FromMM(0.1) if t.GetNetCode() == gnd.GetNetCode() else FromMM(0.35)
        if t.GetClass() == "PCB_VIA":
            obst.append((t.GetEffectiveShape(F), r + FromMM(0.5)))
        else:
            obst.append((t.GetEffectiveShape(t.GetLayer()), r + clr))
    for dr in board.GetDrawings():
        if dr.GetClass() == "PCB_TEXT":
            obst.append((dr.GetEffectiveShape(), r + FromMM(0.2)))
    holes = [PLACE[h][:2] for h in ("H1", "H2", "H3", "H4")]
    cands = []
    y = 3.4
    while y < H - 3.0:
        x = 3.4
        while x < W - 3.0:
            if min(math.hypot(x - hx, y - hy) for hx, hy in holes) > 4.3:
                pt = V(x, y)
                if not any(s.Collide(pt, c) for s, c in obst):
                    cands.append((x, y))
            x += step
        y += step
    vias = [add_via(board, gnd, x, y, d, drill) for x, y in cands]
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    zf = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"]
    kept = 0
    for v in vias:
        ok = True
        for l in (F, B):
            inside = False
            for z in zf:
                if z.IsOnLayer(l):
                    fp_ = z.GetFilledPolysList(l)
                    # require filled copper all around the via (ring of 8 probe points at r + 0.3 mm)
                    pr = r + FromMM(0.3)
                    pts = [VECTOR2I(int(v.GetPosition().x + pr * math.cos(a * math.pi / 4)),
                                    int(v.GetPosition().y + pr * math.sin(a * math.pi / 4))) for a in range(8)]
                    inside = all(fp_.Contains(p) for p in pts)
            ok = ok and inside
        if ok:
            kept += 1
        else:
            board.Remove(v)
    print("stitching vias: %d candidates, %d kept" % (len(vias), kept))


def exclusions(board):
    """By-design DRC exclusions: J3 (SuperMini IO row) pads sit inside the J2 module courtyard (one module, two
    footprints, F-501/F-504). Key format = PCB_MARKER::SerializeToString (code|x|y|mainUUID|auxUUID)."""
    fp = {f.GetReference(): f for f in board.GetFootprints()}
    out = {}
    for p in fp["J3"].Pads():
        pos = p.GetPosition()
        key = "pth_inside_courtyard|%d|%d|%s|%s" % (pos.x, pos.y, p.m_Uuid.AsString(), fp["J2"].m_Uuid.AsString())
        out[key] = "J3 = SuperMini IO row of the same module; J2 courtyard is the whole module (by design, HW-010)"
    return out


if __name__ == "__main__" and "--dump" not in sys.argv:
    main()

if __name__ == "__main__" and "--dump" in sys.argv:
    board, fps, net = build(os.path.join(tempfile.mkdtemp(), "dump.kicad_pcb"))
    if "--dump" in sys.argv:
        for ref in sorted(fps):
            fp = fps[ref]
            pads = " ".join("%s(%.3f,%.3f)" % ((p.GetNumber(),) + bxy(p.GetPosition())) for p in fp.Pads()
                            if p.GetNumber() not in ("",))
            cy = fp.GetCourtyard(pcbnew.F_CrtYd)
            bb = cy.BBox() if cy.OutlineCount() else None
            bbs = "(%.2f,%.2f,%.2f,%.2f)" % (bxy(bb.GetOrigin()) + bxy(bb.GetEnd())) if bb else "-"
            print(ref, bbs, pads[:400])
