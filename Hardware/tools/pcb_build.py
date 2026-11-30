"""ASELGATE_4021-R01 PCB generator (HW-013, re-placed HW-026, HW-033 real module geometry 62.30 x 57.90): placement, CHASSIS_GND ring, pours, routing, silkscreen.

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
PRJ = "ASELGATE_4021"   # HW-048: revision-neutral project name
KCLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SYSFP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
W, H, RC = 67.55, 57.9, 2.0         # right / bottom edge, corner radius (HW-033: +1.15 for the real GY-NEO6MV2 width)
# HW-033 / OPEN-02 real module geometry (SnapEDA): GY-NEO6MV2 26.08 wide -> J4 courtyard 26.58 between the J1 body
# (courtyard x 12.85) and the SuperMini courtyard needs 27.58 -> the ESP32 pair and everything right of it moved
# DX = +1.15 (board 61.15 -> 62.30 wide). SuperMini pin 1 is 1.45 mm from the USB end (USB-C block 1.30 beyond):
# J2/J3 pin 1 at y ESPY = 2.75 puts the USB-C receptacle face on the top board edge (flush).
DX, ESPY = 1.15, 2.75
DY = ESPY - 3.2                     # -0.45: J2/J3 pin rows moved up
# HW-030 / X-12 (PCB-3): J1 flange overhangs the left edge. The layout frame keeps J1 and all parts in place; the
# left board edge moved in to x = XL (board width W - XL). Limits: J1 front pin row (8.08 behind the flange, pad
# 1.6) + 0.5 copper-to-edge -> 6.78; with the CHASSIS ring kept along the edge as a 0.5 mm neck -> 5.98; H3 >= 4 mm
# from the edge AND >= 0.5 mm courtyard gap to the GY-NEO6MV2 module courtyard (J4, left side x 13.30 at HW-030, now
# 13.36 with the real module, no holes under the module) -> 13.30 - 0.5 - 3.5 - 4.0 = 5.30 (governing). XL = 5.25: pin row 2.83 / pad 2.03 from the edge; the
# ring runs there as a 0.9 mm neck on the ring centre line (copper 0.6..1.5 from the edge, 0.53 to the pads).
XL = 5.25
OX, OY = 100.0 - XL, 100.0          # board top-left corner stays at sheet (100, 100)
J1Y = 19.255                        # J1 pin-1 Y (J1 on the LEFT edge, rot 270: flange line = x 0 = XL - overhang)
DATE = "2026-11-30"
ROUTE = "--noroute" not in sys.argv

F, B = pcbnew.F_Cu, pcbnew.B_Cu


def V(x, y):
    return VECTOR2I(FromMM(x + OX), FromMM(y + OY))


def bxy(v):
    return (round(ToMM(v.x) - OX, 4), round(ToMM(v.y) - OY, 4))


# ---------------------------------------------------------------- buck block (HW-026, SLUSEF6C 9.4)
# Local frame: U1 at (0, 0) rot 0 (pins 1 GND / 2 SW / 3 VIN west, 4 FB / 5 EN / 6 CB east). L1 west of the SW pin,
# input caps C2 (closest) / C16 / C15 stacked south (VIN pad west, GND pad east, GND back to U1.1 under the IC body),
# CBOOT C17 north, FB divider R8/R7 east, output caps C3-C5 west of L1. The block is rotated BUCK_ROT about U1.
BUCK_U, BUCK_ROT = (28.0, 16.3), 90
# HW-033 (P1-01..05): C17 moved south-west next to L1.1 (CB reaches U1.6 through a short B.Cu hop) so U1.1 opens to
# a local top GND plane on its west side; R7 west of R8 (FB sense arrives from the west, dedicated trace from C3.1).
BUCK_LOCAL = {
    "U1": (0.0, 0.0, 0), "L1": (-5.9, 0.0, 180), "C17": (-3.425, -4.15, 180),
    "C2": (-0.3625, 3.05, 0), "C16": (-0.4, 5.525, 0), "C15": (-0.4, 8.415, 0),
    "R8": (4.15, 0.95, 0), "R7": (3.325, -1.85, 270),
    "C3": (-11.7, -2.6, 0), "C4": (-11.7, 0.0, 0), "C5": (-11.7, 2.6, 0),
}


def bk(x, y):
    """local buck-block point -> board point"""
    c, s_ = math.cos(math.radians(BUCK_ROT)), math.sin(math.radians(BUCK_ROT))
    return (round(BUCK_U[0] + x * c + y * s_, 4), round(BUCK_U[1] - x * s_ + y * c, 4))


# ---------------------------------------------------------------- placement table: ref -> (x, y, rot)
# HW-026 shrink (88.0 x 62.5 -> 66.4 x 57.9): J1 on the LEFT edge, GY-NEO6MV2 (J4) top-left with its header at the
# top, ESP32-C3 (J2/J3) top-right with USB-C at the top edge, fuse F1 below the GPS module. Low SMD parts (buck,
# SP3232E cluster, TVS, pull-ups, decoupling) sit under the GPS module outline (8.5 mm socket height, X-rules:
# no tall parts / TPs / LEDs / holes there). Right block (RB): D1, C1, LED rows, UART + power test groups.
# Bottom strip below F1: radio test group, J5, board texts.
LEDX, LEDY = 62.5 + DX, (31.6, 37.85, 44.1)    # HW-030 status LED column (D5 GPS, D6 RADIO, D4 PWR); HW-033 pitch 6.25
# (designator above each LED, function label below it)
TPP = 3.7                                # HW-033 test-point pitch (designators >= 1 mm apart)
PLACE = {
    "H1": (XL + 4.0, H - 4.0, 0), "H2": (W - 4.0, H - 4.0, 0), "H3": (XL + 4.0, 4.0, 0), "H4": (W - 4.0, 4.0, 0),
    "J1": (10.92, J1Y, 270),               # flange line (footprint y+10.92) at x 0 = XL mm beyond the left edge (X-12)
    # GY-NEO6MV2 header at the top (VCC right .. GND left); HW-033 real module 26.08 x 35.6: courtyard x 13.36..39.94
    # (0.51 to J1, 0.56 to J2), y 3.64..39.74 (header 1.66 from the module edge)
    "J4": (30.72, 5.55, 270),
    "J2": (56.47 + DX, ESPY, 0),           # ESP32-C3 SuperMini 5V row (right row, USB-C face flush with the top edge)
    "J3": (41.23 + DX, ESPY, 0),           # IO row, exactly 15.24 mm left of J2, same Y
    "F1": (16.77, 45.7, 0),               # fuse holder below the GPS module (courtyard 0.52 below J4), F1.1 (VIN_RAW) left
    # SP3232E: west column 9..16 faces J1 (radio pins 13/14 -> J1.7/J1.15), logic 9..12 go north to J3/J4,
    # east column 1..8: charge pump caps (old proven cluster rotated +90 deg), 7/8 -> J5 (south)
    "U2": (19.6, 32.15, 180),
    "C10": (17.513, 37.7, 180), "C6": (21.687, 37.7, 180), "C7": (25.3, 32.15, 90), "C8": (25.3, 36.3, 270),
    "C9": (21.0, 27.5, 0),
    # GPS decoupling + GPS_TX pull-up next to the J4 header (north of the logic lanes)
    "C13": (33.61, 4.8, 90), "C14": (36.11, 4.975, 90),
    "R2": (62.825, 15.0, 0),               # GPS_TX pull-up on the right edge: R2.1 on the 3V3 riser, R2.2 on the GPS_TX lane
    "R5": (35.0, 10.85, 0),                # ESP_TX2 pull-up (T2IN, variant A)
    "D2": (35.4, 23.1, 270),               # input TVS on the VIN feed to the buck
    "D1": (41.2 + DX, 35.45, 270),         # reverse-polarity diode right at F1.2
    "C1": (47.1 + DX, 34.75, 270),         # VIN bulk 100 uF (7.7 mm tall: not under a module)
    # ESP32 decoupling between the header rows at J2.2 (GND) / J2.3 (3V3)
    "C11": (53.6 + DX, 5.74 + DY, 0), "C12": (53.0 + DX, 8.28 + DY, 180),
    # X-05 status LEDs outermost at the right edge (HW-030, rows 5.5 mm): LED vertical (cathode north, anode south,
    # courtyard 3.1 / pads 3.4 mm from the edge), its resistor right behind on the anode line, the UART test group
    # (TP4 GTX / TP7 ERX / TP8 GND, pitch 5.5) inward on the cathode line; 3V3 feeds the resistors from x 53.6
    "D5": (LEDX, LEDY[0], 270), "R3": (LEDX - 2.8, LEDY[0] + 0.7875, 0), "TP4": (LEDX - 6.15, LEDY[0] - 0.7875, 0),
    "D6": (LEDX, LEDY[1], 270), "R4": (LEDX - 2.8, LEDY[1] + 0.7875, 0), "TP7": (LEDX - 6.15, LEDY[1] - 0.7875, 0),
    "D4": (LEDX, LEDY[2], 270), "R1": (LEDX - 2.8, LEDY[2] + 0.7875, 0), "TP8": (LEDX - 6.15, LEDY[2] - 0.7875, 0),
    # LAY-06 / X-11 power group (pitch TPP) below C1 (HW-033: lower row, clear of the UART group labels)
    "TP1": (48.85 - TPP, 47.35, 0), "TP2": (48.85, 47.35, 0), "TP3": (48.85 + TPP, 47.35, 0),
    # bottom strip: radio group TP9 GND / TP6 RTX / TP5 RRX (pitch TPP), J5 at the bottom edge
    "TP9": (16.65, 53.3, 0), "TP6": (16.65 + TPP, 53.3, 0), "TP5": (16.65 + 2 * TPP, 53.3, 0),
    "J5": (29.5, 54.5, 90),
    "R6": (14.05, 53.37, 90),              # single GND-CHASSIS bond between H1 and the radio test group (R6.1 south)
}
for _r, (_x, _y, _a) in BUCK_LOCAL.items():
    PLACE[_r] = bk(_x, _y) + ((_a + BUCK_ROT) % 360,)
LOCKED = {"H1", "H2", "H3", "H4", "J1", "J2", "J3", "J4", "J5", "F1"}
FULL_CONNECT = set()
# high-current / hot-loop GND pads: solid zone connection (GND-06)
SOLID_PADS = {("U1", "1"), ("C16", "2"), ("C15", "2"), ("C2", "2"), ("C1", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"),
              ("D2", "2"), ("C8", "2")}


_PARKED = []


def park(ref):
    """R02 (HW-045): parts without a layout position yet (assembled options) are parked OFF the board on a 25 mm
    grid right of the board edge (not stacked), until the R02 layout places them; they stay unrouted."""
    i = len(_PARKED)
    _PARKED.append(ref)
    return (W + 20.0 + 25.0 * (i % 5), 5.0 + 25.0 * (i // 5), 0)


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
            if nm.startswith("unconnected-(") or nm.startswith("Net-("):   # HW-045: auto names of '/' pins too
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
        x, y, rot = PLACE.get(ref) or park(ref)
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
    # HW-048 (HW047-S2-02): R02 assembled options. USB = USB 2.0 FS pair (90 ohm diff nominal, DIF-08: not
    # impedance-controlled on 2 layers; diff-pair width/gap below); RF = 50 ohm GCPW GNSS line (1.2 mm / 0.2 mm gap
    # estimate on 1.6 mm FR-4, confirm with the JLC calculator at layout, RF-03)
    "USB": (0.3, 0.2, 0.6, 0.3, ["/ESP32 (assembled)/USB_D+", "/ESP32 (assembled)/USB_D-",
                                 "/ESP32 (assembled)/USB_ESD_D+", "/ESP32 (assembled)/USB_ESD_D-",
                                 "/ESP32 (assembled)/ESP_D+", "/ESP32 (assembled)/ESP_D-"]),
    "RF": (1.2, 0.2, 0.6, 0.3, ["/GNSS (assembled)/GNSS_ANT", "/GNSS (assembled)/GNSS_RF_IN"]),
}
DIFFPAIR = {"USB": (0.3, 0.2)}      # diff-pair track width / gap (mm)
# X-06 / LAY-15 / LAY-22 neck-down exceptions (HW-024, HW022 F01/F02): each its own narrow rule, min = max. The only
# track of that net touching the part courtyard is the neck itself (pad -> <= 0.5 mm visible outside the pad).
NECKS = [
    ("Neck U2.16 +3V3 0.3", "A.Type == 'track' && A.NetName == '+3V3' && A.intersectsCourtyard('U2')", 0.3),
    ("Neck U2.15 GND 0.3", "A.Type == 'track' && A.NetName == 'GND' && A.intersectsCourtyard('U2')", 0.3),
    ("Neck R6.1 CHASSIS_GND 0.5", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.intersectsCourtyard('R6')", 0.5),
    # HW-026: U1.5 EN (on net VIN, 0.6 mm pad between FB and CB) -> VIN via; the neck is the only track in EN_NECK
    ("Neck U1.5 EN VIN 0.5", "A.Type == 'track' && A.NetName == 'VIN' && A.Layer == 'F.Cu' && A.intersectsArea('EN_NECK')", 0.5),
    # HW-030 / X-12: CHASSIS ring along the left edge between the J1 board locks (J1 front pin row 2.13 mm from edge)
    ("Neck ring at J1 CHASSIS_GND 0.9", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.intersectsArea('RING_NECK')", 0.9),
    # HW-033: CHASSIS ring under the SuperMini USB end (J2/J3 pin-1 pads 1.9 mm from the edge, USB-C face flush)
    ("Neck ring at USB end CHASSIS_GND 0.6", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.intersectsArea('RING_NECK_USB')", 0.6),
]
RING_NECK_Y = (15.5, 42.2)          # full-width ring ends (round caps to 16.25 / 41.45); 0.9 mm neck in between
# Low parts allowed under the module outlines (8.5 mm socket height; G0.5 / Manager HW-026: no tall parts, TPs, LEDs
# or holes). The module courtyards (J4 GY-NEO6MV2 26.08 x 35.6, J2 SuperMini) may overlap these courtyards only.
UNDER = {"J4": ["U1", "U2", "L1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C13", "C14", "C15", "C16",
                "C17", "R5", "R7", "R8", "D2"],
         "J2": ["C11", "C12"]}


def class_of(net):
    for name, v in NETCLASSES.items():
        if net in v[4]:
            return name
    return "Default"


def cw(net):
    return NETCLASSES[class_of(net)][0]


def write_dru():
    lines = ["(version 1)",
             "# ASELGATE_4021 (X-06, LAY-15): one track width per net class, min = max. Generated by pcb_build.py",
             "# from Hardware-Library/drc-rules/hfa-netclass-width.kicad_dru; later rules win in KiCad."]
    for name, v in NETCLASSES.items():
        lines += ['', '(rule "%s width fixed"' % name,
                  "  (condition \"(A.Type == 'track' || A.Type == 'arc') && A.NetClass == '%s'\")" % name,
                  "  (constraint track_width (min %smm) (max %smm)))" % (v[0], v[0])]
    for nm, cond, w in NECKS:
        lines += ['', '(rule "%s"' % nm, '  (condition "%s")' % cond,
                  "  (constraint track_width (min %smm) (max %smm)))" % (w, w)]
    lines += ['', '# PCB-23 Medium density (G0.5, user PCB-2): >= 0.5 mm between courtyards',
              '(rule "Medium density courtyard gap"', '  (constraint courtyard_clearance (min 0.5mm)))']
    for mod, refs in UNDER.items():
        lst = " || ".join("B.Reference == '%s'" % r for r in refs)
        lines += ['', '(rule "Low parts under %s module outline"' % mod, '  (severity ignore)',
                  "  (condition \"A.Reference == '%s' && (%s)\")" % (mod, lst),
                  '  (constraint courtyard_clearance (min 0mm)))']
    with open(os.path.join(HW, PRJ + ".kicad_dru"), "w", encoding="utf8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


# ---------------------------------------------------------------- routing (net, layer, width, points)
# A point is (x, y) in board mm or "REF.PAD" (pad centre). Routes are listed per net; see the routing summary.
# Lane grid (HW-026): SP3232E logic lanes leave the U2 west column, run north between J1 and the GPS module
# (x 12.5 / 13.15 / 13.8 / 14.45) and east above the buck (y 7.2 / 7.9 / 8.6 / 9.3) to J3; GPS_TX and ESP_RX continue
# between the J3/J2 rows and leave through the J2 gaps (9.55 / 12.09) down the right edge (63.25 / 62.5) to the
# LED cathodes + UART test pads. 3V3 distribution line (y 10.1) above the buck; hops to B.Cu are listed in VIAS + B routes.
# HW-033 (P1-03): SW copper = L1.1 pad outline + 0.9 mm neck to U1.2 + 0.9 mm link to C17.2 (board coordinates; the
# C17 courtyard must stay >= 0.5 mm from the L1 courtyard, so the C17 link is 2.4 mm long)
SW_POLY = [(23.85, 20.05), (26.75, 20.05), (26.75, 19.2), (27.55, 19.2), (27.55, 17.3), (28.45, 17.3), (28.45, 19.2),
           (29.25, 19.2), (29.25, 21.1), (26.75, 21.1), (26.75, 20.95), (23.85, 20.95)]
EN_NECK_AREA = [(27.72, 13.35), (28.28, 13.35), (28.28, 15.5), (27.72, 15.5)]
# CHASSIS ring neck under the SuperMini USB end (HW-033): J2/J3 pin-1 pads 1.9 mm from the top edge -> 0.6 mm neck on
# the ring centre line (copper 0.75..1.35, 0.55 to the pads) between x RING_USB[0] and RING_USB[1]
RING_USB = (40.3, 59.7)
E3 = (38.4, 28.95)                      # +3V3 east branch hop end (0.3 mm left of the antenna keep-out, x < 39.0)
RISER = 62.0                            # +3V3 riser at the right edge, 1.0 mm right of the keep-out edge (x 61.0)
ROUTES = [
    # --- input: J1.2 -> channel between the two J1 pin rows (x 9.5, 0.32 mm to the pads) -> F1.1; F1.2 -> D1 (VIN_F)
    ("VIN_RAW", F, 0, ["J1.2", (9.5, 23.445), (9.5, 40.0), (12.2, 42.7), (13.77, 42.7), "F1.1"]),
    ("/Power/VIN_F", F, 0, ["F1.2", (39.07, 40.73), "D1.2"]),
    # --- VIN: D1.K -> up the buck feed (x 37.3) -> C15/C16/C2 -> U1.3; D2 TVS; C1; TP1
    ("VIN", F, 0, ["D1.1", (38.1, 33.45), (37.3, 32.65), (37.3, 18.175), "C15.1", "C16.1", (31.7875, 18.175), "C2.1",
                   "U1.3"]),
    ("VIN", F, 0, ["D2.1", (37.3, 21.1)]),
    ("VIN", F, 0, ["D1.1", (44.15, 33.45), (45.55, 32.05), "C1.1"]),
    ("VIN", F, 0, [(44.15, 33.45), (44.15, PLACE["TP1"][1] - 1.0), "TP1.1"]),
    # EN (U1.5) tied to VIN: 0.5 mm neck (EN_NECK) to a VIN via, B.Cu hop under U1 to the U1.3 - C2.1 VIN track
    ("VIN", F, 0.5, ["U1.5", (28.0, 13.85)]),
    ("VIN", B, 0, [(28.0, 13.85), (28.0, 15.4375), (30.0, 17.4375)]),
    # --- buck GND (SLUSEF6C 9.4, fig 9-10): U1.1 -> C2.2 under the U1 body (input hot loop, top only); U1.1 also opens
    # west into a local top GND plane (4 vias) that joins the C3-C5 / D2 output-side GND (under L1, west of C17)
    ("GND", F, 0, ["U1.1", (27.05, 16.3), (30.6375, 16.3), "C2.2"]),
    ("GND", F, 0, ["C2.2", (31.7125, 15.225), "C16.2", "C15.2"]),
    ("GND", F, 0, ["U1.1", (26.05, 18.4375)]),
    # CBOOT: U1.6 -> via west of the pin -> B.Cu 3.7 mm -> via north of C17.1 (keeps U1.1 open on top)
    ("Net-(U1-CB)", F, 0, ["U1.6", (26.0, 15.1625)]),
    ("Net-(U1-CB)", B, 0, [(26.0, 15.1625), (23.85, 17.3125), (23.85, 17.95)]),
    ("Net-(U1-CB)", F, 0, [(23.85, 17.95), "C17.1"]),
    # FB: U1.4 -> R8.1 pad centre -> R7.2 (R7 west of R8, away from SW)
    ("/Power/FB", F, 0, ["U1.4", "R8.1"]),            # HW-036 / P1-05: ends on the R8.1 pad centre
    ("/Power/FB", F, 0, ["R8.1", "R7.2"]),
    # --- 3V3 output: L1.2 -> east of C5 -> output bus C3.1/C4.1/C5.1 (GND pads face L1 and stay one copper area)
    ("+3V3", F, 0, ["L1.2", (31.2, 24.25), (32.0, 25.05), (32.0, 28.95)]),
    ("+3V3", F, 0, ["C3.1", "C4.1", "C5.1", (32.0, 28.95), (36.1, 28.95)]),
    ("GND", F, 0, ["C3.2", "C4.2", "C5.2"]),
    # FB sense (P1-04): dedicated trace from the C3.1 output pad, west of C17 (>= 1.5 mm from SW, GND between), to R7.1
    ("+3V3", F, 0, ["C3.1", (23.25, 28.95), (22.9, 28.6), (22.9, 26.3), (21.5, 24.9), (21.5, 13.7), (22.225, 12.975),
                    "R7.1"]),
    # south: hop under the J5 lanes, down x 26.7, under U2 (y 38.9) to C10 / U2.16 (0.3 mm neck at the pad)
    ("+3V3", B, 0, [(26.7, 28.95), (26.7, 31.2)]),
    ("+3V3", F, 0, [(26.7, 31.2), (26.7, 38.9), (16.738, 38.9), "C10.2"]),
    ("+3V3", F, 0, ["C10.2", (16.738, 35.3)]),
    ("+3V3", F, 0.3, [(16.738, 35.3), "U2.16"]),
    # east: hop under the VIN feed, y 29.55 (0.25 below the antenna keep-out end) -> LED resistors / TP2, right edge
    ("+3V3", B, 0, [(36.1, 28.95), E3]),
    ("+3V3", F, 0, [E3, (39.0, 29.55), (54.75, 29.55), (RISER, 29.55), (RISER, 12.3)]),
    ("+3V3", F, 0, [(54.75, 29.55), (54.75, LEDY[2] + 0.7875), (54.75, 45.3), (50.9, 45.3), "TP2.1"]),
    ("+3V3", F, 0, [(54.75, LEDY[0] + 0.7875), "R3.1"]),
    ("+3V3", F, 0, [(54.75, LEDY[1] + 0.7875), "R4.1"]),
    ("+3V3", F, 0, [(54.75, LEDY[2] + 0.7875), "R1.1"]),
    # north: riser beside the VIN feed (x 38.4, left of the keep-out) -> y 11.8 -> R5 pull-up, J4 VCC hop
    ("+3V3", F, 0, [E3, (38.4, 12.7), (37.7, 12.0), (33.0, 12.0), (31.1, 10.1), (30.72, 10.1)]),
    ("+3V3", F, 0, [(34.175, 12.0), "R5.1"]),
    # right edge: hop under the GPS_TX / ESP_RX lanes into J2.3 (ESP32 3V3) and the decoupling between the rows
    ("+3V3", B, 0, [(RISER, 12.3), (RISER, 8.45)]),
    ("+3V3", F, 0, [(RISER, 8.45), (RISER - 0.62, 7.83), "J2.3", "C12.1"]),
    ("+3V3", F, 0, ["C12.1", (53.8, 6.705), "C11.1"]),
    ("GND", F, 0, ["C11.2", "J2.2"]),
    # GPS module: VCC hop from the north +3V3 line, decoupling C13/C14, GPS_TX pull-up R2
    ("+3V3", B, 0, [(30.72, 10.1), "J4.1"]),
    ("+3V3", F, 0, ["J4.1", (30.92, 5.75), "C13.1", "C14.1"]),
    ("/RS232 & Modules/GPS_TX", B, 0, [(24.37, 7.9), (24.37, 6.82), "J4.3"]),   # via between the GND / TX legends
    ("GND", F, 0, ["C13.2", (35.76, 3.85), "C14.2"]),
    # --- SP3232E charge pump (old proven cluster rotated +90 deg) + decoupling
    ("Net-(U2-C1+)", F, 0, ["U2.1", "C6.1"]),
    ("Net-(U2-C1-)", F, 0, ["U2.3", (20.912, 33.125), "C6.2"]),
    ("Net-(U2-VS+)", F, 0, ["U2.2", (23.55, 33.775), "C8.1"]),
    ("Net-(U2-C2+)", F, 0, ["U2.4", (24.5, 32.475), (24.95, 32.925), "C7.1"]),
    ("Net-(U2-C2-)", F, 0, ["U2.5", (24.5, 31.825), (24.95, 31.375), "C7.2"]),
    ("Net-(U2-VS-)", F, 0, ["U2.6", (21.2, 31.175), (21.2, 28.475), "C9.1"]),
    ("GND", F, 0.3, ["U2.15", (17.975, 33.775)]),
    ("GND", F, 0, ["C10.1", (18.288, 36.4)]),
    ("GND", F, 0, ["C8.2", (25.3, 38.0)]),
    ("GND", F, 0, ["C9.2", (21.775, 26.4)]),
    # --- radio RS232 (J1): straight west from the U2 west column; TX hops under RX for its test-pad branch
    # (HW-030: RX reaches J1.15 on B.Cu between J1.7 / J1.8, so TX and the VIN_RAW pin-row channel stay on F.Cu)
    ("RADIO_TX_232", F, 0, ["U2.13", (12.6, 32.475), (12.6, 35.875), "J1.7"]),
    ("RADIO_TX_232", F, 0, [(12.6, 35.875), (12.6, 40.3), (16.65 + TPP, 40.3), "TP6.1"]),
    ("RADIO_RX_232", F, 0, ["U2.14", (13.4, 33.125), (13.4, 37.26)]),
    ("RADIO_RX_232", B, 0, [(13.4, 37.26), "J1.15"]),
    ("RADIO_RX_232", F, 0, [(13.4, 37.26), (13.4, 39.65), (16.65 + 2 * TPP, 39.65), "TP5.1"]),
    # --- RS232 port 2 (J5 at the bottom edge)
    ("RS232_TX2", F, 0, ["U2.7", (28.0, 30.525), (28.0, 53.0), "J5.1"]),
    ("RS232_RX2", F, 0, ["U2.8", (28.65, 29.875), (28.65, 51.11), "J5.2"]),
    # --- logic lanes to the ESP32 (J3) and GPS (J4 TX via the hop above); J3 pin n at y ESPY + (n - 1) * 2.54.
    # ESP_RX2 enters J3.3 with one 45-degree segment (P1-10: no short kink)
    ("/RS232 & Modules/ESP_RX2", F, 0, ["U2.9", (14.45, 29.875), (14.45, 9.3), (41.23 + DX - (9.3 - ESPY - 5.08), 9.3),
                                        "J3.3"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["U2.10", (13.8, 30.525), (13.8, 8.6), (39.3 + DX, 8.6), (39.3 + DX, ESPY + 2.54),
                                        "J3.2"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["R5.2", (35.825, 9.95)]),
    ("/RS232 & Modules/ESP_TX2", B, 0, [(35.825, 9.95), (35.825, 8.6)]),
    ("/RS232 & Modules/GPS_TX", F, 0, ["U2.11", (13.15, 31.175), (13.15, 7.9), (38.6 + DX, 7.9), (38.6 + DX, ESPY + 1.27),
                                      (43.4 + DX, ESPY + 1.27), (43.4 + DX, ESPY + 8.89), (LEDX, ESPY + 8.89), "D5.1"]),
    ("/RS232 & Modules/GPS_TX", F, 0, ["D5.1", "TP4.1"]),
    ("/RS232 & Modules/ESP_RX", F, 0, ["U2.12", (12.5, 31.825), (12.5, 7.2), (37.9 + DX, 7.2), (37.9 + DX, ESPY), "J3.1"]),
    # ESP_RX LED / test-pad branch: from J3.1 through the J3/J2 pin gap, down the right edge outside the LED column
    # (east of D5, all F.Cu, HW-033: no B.Cu hop) into the D6 cathode, then on to TP7
    ("/RS232 & Modules/ESP_RX", F, 0, ["J3.1", (44.05 + DX, ESPY), (44.05 + DX, ESPY + 6.35), (LEDX + 0.95, ESPY + 6.35),
                                      (LEDX + 0.95, LEDY[1] - 0.7875), "D6.1"]),
    ("/RS232 & Modules/ESP_RX", F, 0, ["D6.1", "TP7.1"]),
    # --- status LEDs (R -> anode, cathode -> test pad of the same net)
    ("Net-(D5-A)", F, 0, ["R3.2", "D5.2"]),
    ("Net-(D6-A)", F, 0, ["R4.2", "D6.2"]),
    ("Net-(D4-A)", F, 0, ["R1.2", "D4.2"]),
    ("GND", F, 0, ["D4.1", (58.0 + DX, LEDY[2] - 0.7875), "TP8.1"]),
    # --- chassis: J1 shell pads -> ring; single bond R6 (0.5 mm neck inside the R6 courtyard)
    ("CHASSIS_GND", F, 0, [(9.5, 12.29), (XL + 1.05, 12.29)]),
    ("CHASSIS_GND", F, 0, [(9.5, 45.61), (XL + 1.05, 45.61)]),
    ("CHASSIS_GND", F, 0, [(14.05, H - 1.05), (14.05, 55.9)]),
    ("CHASSIS_GND", F, 0.5, [(14.05, 55.9), "R6.1"]),
    # --- GND pad stubs to vias
    ("GND", F, 0, ["C12.2", (51.0 + DX, 8.28 + DY)]),
    ("GND", F, 0, ["R8.2", (27.8, 11.325)]),
    ("GND", F, 0, ["R6.2", (15.2, 52.775)]),
    ("GND", F, 0, ["D2.2", (35.4, 27.1)]),
]
VIAS = [  # (net, x, y, diameter, drill)
    ("VIN", 28.0, 13.85, 0.8, 0.4), ("VIN", 30.0, 17.4375, 0.8, 0.4),
    ("Net-(U1-CB)", 26.0, 15.1625, 0.6, 0.3), ("Net-(U1-CB)", 23.85, 17.95, 0.6, 0.3),
    ("+3V3", 26.7, 28.95, 0.6, 0.3), ("+3V3", 26.7, 31.2, 0.6, 0.3), ("+3V3", 36.1, 28.95, 0.6, 0.3),
    ("+3V3", E3[0], E3[1], 0.6, 0.3), ("+3V3", RISER, 12.3, 0.6, 0.3), ("+3V3", RISER, 8.45, 0.6, 0.3),
    ("+3V3", 30.72, 10.1, 0.6, 0.3),
    ("/RS232 & Modules/GPS_TX", 24.37, 7.9, 0.6, 0.3),
    ("/RS232 & Modules/ESP_TX2", 35.825, 9.95, 0.6, 0.3), ("/RS232 & Modules/ESP_TX2", 35.825, 8.6, 0.6, 0.3),
    ("RADIO_RX_232", 13.4, 37.26, 0.6, 0.3),
    # buck GND: U1.1 thermal / local plane (4 vias west of U1.1, 1 at the under-body exit), input-cap row, output caps,
    # FB divider, TVS
    ("GND", 26.05, 16.35, 0.6, 0.3), ("GND", 26.05, 18.4375, 0.6, 0.3), ("GND", 25.0, 17.55, 0.6, 0.3),
    ("GND", 25.0, 18.65, 0.6, 0.3), ("GND", 29.95, 16.05, 0.6, 0.3),
    ("GND", 32.0, 14.1, 0.8, 0.4), ("GND", 34.97, 15.225, 0.6, 0.3), ("GND", 36.4, 13.6, 0.6, 0.3),
    ("GND", 26.7, 26.0, 0.8, 0.4), ("GND", 29.3, 26.0, 0.8, 0.4), ("GND", 27.8, 11.325, 0.6, 0.3),
    ("GND", 35.4, 27.1, 0.8, 0.4),
    # other pad GND vias
    ("GND", 17.975, 33.775, 0.6, 0.3), ("GND", 18.288, 36.4, 0.6, 0.3), ("GND", 25.3, 38.0, 0.6, 0.3),
    ("GND", 21.775, 26.4, 0.6, 0.3), ("GND", 51.0 + DX, 8.28 + DY, 0.6, 0.3), ("GND", 34.86, 3.85, 0.6, 0.3),
    ("GND", 15.2, 52.775, 0.6, 0.3), ("GND", 58.0 + DX, LEDY[2] - 0.7875, 0.6, 0.3), ("GND", 49.2 + DX, 38.0, 0.8, 0.4),
    # X-09: stitch pour pockets that would otherwise be removed (west of U2, between the LED rows)
    ("GND", 14.6, 36.0, 0.6, 0.3), ("GND", 54.6 + DX, LEDY[0] + 2.3, 0.6, 0.3), ("GND", 54.6 + DX, LEDY[1] + 2.3, 0.6, 0.3),
    # P1-08 (HW-033): second via on single-via GND pieces (west of U2, at C8, LED rows 1-2, above D1, J1 top, right of J2)
    ("GND", 15.0, 38.6, 0.6, 0.3), ("GND", 24.0, 35.6, 0.6, 0.3), ("GND", 59.0, 35.3, 0.6, 0.3),
    ("GND", 40.0, 31.0, 0.6, 0.3), ("GND", 9.5, 16.6, 0.6, 0.3), ("GND", 59.4, 4.0, 0.6, 0.3), ("GND", 59.6, 6.4, 0.6, 0.3), ("GND", 46.0, 30.9, 0.6, 0.3),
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
    L = XL                                                            # left edge (X-12)
    # Edge.Cuts: rectangle with R2 corners
    for (a, b) in (((L + r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (L + r, H)), ((L, H - r), (L, r))):
        gshape(board, pcbnew.Edge_Cuts, 0.1, a, b)
    k = r * (1 - 1 / math.sqrt(2))
    for c in (((L, r), (L + k, k), (L + r, 0)), ((W - r, 0), (W - k, k), (W, r)),
              ((W, H - r), (W - k, H - k), (W - r, H)), ((L + r, H), (L + k, H - k), (L, H - r))):
        gshape(board, pcbnew.Edge_Cuts, 0.1, c[0], mid=c[1], end=c[2])
    # CHASSIS_GND ring: 1.50 mm copper on both layers, centre line 1.05 mm from the edge, open mask
    c, w = 1.05, 1.5
    ch = net("CHASSIS_GND")
    # closed ring (X-04: the ESP32 antenna is no longer at an edge; the USB-C end at the top edge sits 8.5 mm
    # above the board on the sockets, so the ring stays continuous under it)
    rr = r - c
    m = rr / math.sqrt(2)
    # left edge (X-12): the J1 front pin row is 2.83 mm from the edge, so the ring runs there as a documented
    # 0.9 mm neck on the ring centre line (copper 0.6..1.5 from the edge) between the two J1 board locks
    n0, n1, nc = RING_NECK_Y[0], RING_NECK_Y[1], L + c
    u0, u1 = RING_USB
    segs = [((L + r, c), (u0, c)), ((u1, c), (W - r, c)), ((W - c, r), (W - c, H - r)),
            ((W - r, H - c), (L + r, H - c)), ((L + c, H - r), (L + c, n1)), ((L + c, n0), (L + c, r))]
    kx0 = kx1 = None
    arcs = [((L + c, r), (L + r - m, r - m), (L + r, c)), ((W - r, c), (W - r + m, r - m), (W - c, r)),
            ((W - c, H - r), (W - r + m, H - r + m), (W - r, H - c)),
            ((L + r, H - c), (L + r - m, H - r + m), (L + c, H - r))]
    for layer, mask in ((F, pcbnew.F_Mask), (B, pcbnew.B_Mask)):
        add_track(board, ch, layer, 0.9, (nc, n0), (nc, n1))               # shares the full-width ring end points
        gshape(board, mask, 0.9, (nc, n0), (nc, n1))
        add_track(board, ch, layer, 0.6, (u0, c), (u1, c))                 # HW-033 USB-end neck
        gshape(board, mask, 0.6, (u0, c), (u1, c))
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
            if x < XL + 2 and RING_NECK_Y[0] - 1.0 < y < RING_NECK_Y[1] + 1.0:
                continue                                              # no 1.3 mm vias on/near the neck
            if y < 2 and RING_USB[0] - 1.0 < x < RING_USB[1] + 1.0:
                continue                                              # nor on/near the USB-end neck
            if any(math.hypot(x - px, y - py) < 2.0 for px, py in placed):
                continue
            add_via(board, ch, x, y, 1.3, 0.8)
            placed.append((x, y))
    return kx0, kx1


def pours(board, net):
    g = net("GND")
    e = 2.3                                                           # 0.5 mm gap to the ring inner edge
    rect = [(XL + e, e), (W - e, e), (W - e, H - e), (XL + e, H - e)]
    zf = poly_zone(board, rect, [F], g)
    zb = poly_zone(board, rect, [B], g)
    zf.SetAssignedPriority(0); zb.SetAssignedPriority(0)
    # screw-head keep-out (M3 head 6.0 + 0.5 mm => r 3.5): no pour, no vias on both layers
    for h in ("H1", "H2", "H3", "H4"):
        hx, hy = PLACE[h][:2]
        poly_zone(board, [(hx + 3.5 * math.cos(2 * math.pi * i / 32), hy + 3.5 * math.sin(2 * math.pi * i / 32))
                          for i in range(32)], [F, B], rule=True)
    # HW-026 buck SW node: one small solid copper shape U1.2 - L1.1 - C17.2 (SLUSEF6C 9.4.1.1), above the GND pour
    sw = poly_zone(board, SW_POLY, [F], net("/Power/SW"))
    sw.SetAssignedPriority(2); sw.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); sw.SetIslandRemovalMode(
        pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    # DRC-only rule area for the documented EN neck (no keep-out restrictions)
    en = poly_zone(board, EN_NECK_AREA, [F], rule=True)
    en.SetDoNotAllowZoneFills(False); en.SetDoNotAllowVias(False); en.SetZoneName("EN_NECK")
    # DRC-only rule area for the documented CHASSIS ring neck along the left edge at J1 (X-12)
    rn = poly_zone(board, [(XL + 0.4, RING_NECK_Y[0] + 0.85), (XL + 1.2, RING_NECK_Y[0] + 0.85),
                           (XL + 1.2, RING_NECK_Y[1] - 0.85), (XL + 0.4, RING_NECK_Y[1] - 0.85)], [F, B], rule=True)
    rn.SetDoNotAllowZoneFills(False); rn.SetDoNotAllowVias(False); rn.SetZoneName("RING_NECK")
    # HW-033: DRC-only rule area for the 0.6 mm ring neck under the SuperMini USB end (between the full-width caps)
    ru = poly_zone(board, [(RING_USB[0] + 0.9, 0.85), (RING_USB[1] - 0.9, 0.85), (RING_USB[1] - 0.9, 1.25),
                           (RING_USB[0] + 0.9, 1.25)], [F, B], rule=True)
    ru.SetDoNotAllowZoneFills(False); ru.SetDoNotAllowVias(False); ru.SetZoneName("RING_NECK_USB")
    # HW-036 / PCB3-04: no GND fill in the 1 mm2 via-less pocket below J4.3 / J4.4 (above the ESP_RX lane)
    nf = poly_zone(board, [(23.35, 5.75), (25.05, 5.75), (25.05, 6.95), (23.35, 6.95)], [F], rule=True)
    nf.SetDoNotAllowVias(False); nf.SetZoneName("NOFILL_J4")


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
    ds.m_MinSilkTextHeight = FromMM(1.0)              # X-07 / PCB2-01: 1.0 mm minimum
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
        if name in DIFFPAIR:
            nc.SetDiffPairWidth(FromMM(DIFFPAIR[name][0])); nc.SetDiffPairGap(FromMM(DIFFPAIR[name][1]))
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
    # X-10 / F-205 dual-supply warning, 0 deg, directly below the ESP32 module end (antenna keep-out: silk only)
    ("USB takiliyken", 48.85 + DX, 25.2, 0, 0, False), ("telsizi kapat", 48.85 + DX, 27.0, 0, 0, False),
    # PCB-18 / PCB-21 board code, date, signature (bottom strip, right of the logo)
    ("ASELGATE-4021-R01", 51.6, 51.6, 0, 0, False), (DATE, 51.6, 53.2, 0, 0, False),
    ("TA2DOU - by Dogu", 51.6, 54.8, 0, 0, False),
    ("RADIO DB15", 13.4, 25.0, 90, 0, False),     # J1 label along the J1 body rear (no 0 deg spot left of the module)
    # LAY-06 / X-11 test groups, net label centred below each pad
    ("GND", PLACE["TP9"][0], 55.2, 0, 0, False), ("RTX", PLACE["TP6"][0], 55.2, 0, 0, False),
    ("RRX", PLACE["TP5"][0], 55.2, 0, 0, False),
    # UART group: label left of each pad (below is the LED designator / label line)
    ("GTX", LEDX - 7.2, LEDY[0] - 0.7875, 0, 1, False), ("ERX", LEDX - 7.2, LEDY[1] - 0.7875, 0, 1, False),
    ("GND", LEDX - 7.2, LEDY[2] - 0.7875, 0, 1, False),
    ("VIN", PLACE["TP1"][0], 49.25, 0, 0, False), ("3V3", PLACE["TP2"][0], 49.25, 0, 0, False),
    ("GND", PLACE["TP3"][0], 49.25, 0, 0, False),
    # J5 pin names (PCB2-01: 1.0 / 0.15 mm) in one row above the pins; GND shifted 0.75 mm right (still over pin 3) and
    # TX 0.15 left for >= 1 mm gaps between the words
    ("TX", 29.35, 52.3, 0, 0, False), ("RX", 32.04, 52.3, 0, 0, False), ("GND", 35.38, 52.3, 0, 0, False),
    # X-08: inverse-contrast LED function labels below each LED (right-aligned to the LED), and the group marking
    ("GPS", LEDX + 0.75, LEDY[0] + 2.35, 0, 1, True), ("RADIO", LEDX + 0.75, LEDY[1] + 2.35, 0, 1, True),
    ("PWR", LEDX + 0.75, LEDY[2] + 2.35, 0, 1, True), ("DEBUG", LEDX - 3.15, LEDY[2] + 4.2, 0, 1, True),   # HW-036: under D4 / PWR, shifted left (>= 1 mm from H2 ref)
]
LOGO_POS = (40.3, 53.2, 0)
REF_REPORT = []
# fixed designator spots (X-07), each checked by DRC; all others are placed automatically (above -> below -> left)
REF_FORCE = {# PCB2-02 / P1-07: LED refs above the LED, resistor refs above the resistor
             # HW-036 / PCB3-01: LED ref below its own LED, in one row with (1 mm left of) its own function label, so
             # ref + label sit together under the LED (above = previous LED label; right: no room before the ring)
             **{d: (LEDX + 0.75 - w - 1.2 - 0.84, y + dy, "below, left of its own label")
                for d, y, w, dy in zip(("D5", "D6", "D4"), LEDY, (2.95, 4.33, 3.09), (2.05, 2.05, 2.2))},
             **{r: (LEDX - 2.8, y + 0.7875 - 1.29, "above") for r, y in zip(("R3", "R4", "R1"), LEDY)},
             # test-point refs above the pads (radio group: in the strip between F1 and the pads); J5 ref above its
             # pin-name row; H3 ref below H3 and J1 ref above the J1 board lock, stacked (no "H3J1" run-together)
             **{t: (PLACE[t][0], 51.58, "above") for t in ("TP9", "TP6", "TP5")},
             "J5": (27.31, 53.75, "left, 90 deg (above = pin names, below = board edge)"), "R8": (28.45, 10.05, "above (shifted left)"),
             # buck (HW-033 re-placement): no silk over vias, >= 1 mm between neighbouring refs
             "U1": (24.6, 14.25, "above (shifted left, between R7 and U1)"), "C17": (23.6, 21.95, "below"),
             "C2": (30.6, 14.55, "above (shifted left)"), "L1": (31.85, 22.2, "right (above = U1, below = C3-C5, left = C17 ref)"), "C16": (34.0, 13.75, "above (shifted right)"),
             "C15": (36.9, 12.1, "above (raised, staggered against C16)"),
             # C7 / C8 (vertical, stacked): above/below would sit between the two caps, left is the U2 pin row
             "C7": (27.2, 32.3, "right (above/below between C7 and C8, left = U2 pins)"),
             "C8": (27.2, 36.3, "right (above/below between C7 and C8 / GND via, left = U2 pins)"),
             "H3": (13.95, 4.0, "right (below = J1 ref, left/above = board edge)"), "J1": (9.6, 8.05, "above the J1 body"),
             # R6: above, shifted left (clear of the TP9 designator by > 1 mm; its GND via sits right of R6.2)
             "R6": (12.65, 51.15, "above-left (clear of F1 silk, R6.2 pad and the H1 pad)")}
# J4 pin legends (footprint rotated 270, PCB2-02): 2.54 mm pitch leaves no 1 mm gap at 0 deg -> 90 deg (X-07), each
# directly below its pin (inside the module outline, over the masked lanes, no via under them), reading upwards and
# ending 0.2 mm below the pad (no room above: CHASSIS ring opening 1.8 mm from the edge)
J4_LEGEND = {n: (PLACE["J4"][0] - 2.54 * i, PLACE["J4"][1] + 0.85) for i, n in enumerate(("VCC", "RX", "TX", "GND"))}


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
    for s, x, y, a, j, ko, *sz in TEXTS:
        t = pcbnew.PCB_TEXT(board)
        h = sz[0] if sz else TXT_H
        t.SetText(s); t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(VECTOR2I(FromMM(h), FromMM(h)))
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
    for g in fps["J4"].GraphicalItems():
        if g.GetClass() == "PCB_TEXT" and g.GetLayer() == pcbnew.F_SilkS:
            g.SetKeepUpright(False)
            if g.GetText() in J4_LEGEND:
                g.SetTextAngleDegrees(90); g.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
                g.SetPosition(V(*J4_LEGEND[g.GetText()]))
            else:
                g.SetTextAngleDegrees(0)
    parts = {}
    for ref, fp in fps.items():
        pads = [_box(p) for p in fp.Pads()]
        for p in fp.Pads():
            obst.append(_box(p, 0.2))
        sil = []
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_TEXT" and g.IsVisible():
                obst.append(_box(g, 0.15))                    # footprint silk legends (J2 5V/IO5, J4 VCC..GND)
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
    lim = (XL + 2.1, 2.1, W - 2.1, H - 2.1)
    for ref in sorted(fps, key=lambda r: (r not in REF_FORCE, (parts[r][2] - parts[r][0]) * (parts[r][3] - parts[r][1]))):
        t = fps[ref].Reference()
        t.SetTextSize(VECTOR2I(FromMM(TXT_H), FromMM(TXT_H))); t.SetTextThickness(FromMM(TXT_T))
        t.SetVisible(True); t.SetKeepUpright(False); t.SetLayer(pcbnew.F_SilkS)
        x0, y0, x1, y1 = parts[ref]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        done = None
        if ref in REF_FORCE:
            t.SetTextAngleDegrees(90 if "90 deg" in REF_FORCE[ref][2] else 0); t.SetPosition(V(*REF_FORCE[ref][:2]))
            obst.append(_box(t, 0.15))
            REF_REPORT.append("%s: %s (fixed spot)" % (ref, REF_FORCE[ref][2]))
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
            obst.append((t.GetEffectiveShape(), r + FromMM(0.5)))       # HW-033: no via dot next to a word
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
            obst.append((dr.GetEffectiveShape(), r + FromMM(0.5)))
    holes = [PLACE[h][:2] for h in ("H1", "H2", "H3", "H4")]
    cands = []
    y = 3.4
    while y < H - 3.0:
        x = XL + 3.4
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
