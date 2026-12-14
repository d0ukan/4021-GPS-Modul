"""ASELGATE_4021-R01 PCB generator (HW-013, re-placed HW-026, HW-033 real module geometry 62.30 x 57.90): placement, CHASSIS_GND ring, pours, routing, silkscreen.

Run with KiCad's Python:  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" pcb_build.py
Reads the schematic netlist (kicad-cli), writes Hardware/ASELGATE_4021-R01.kicad_pcb and the board/net-class
sections of the .kicad_pro (the schematic section of the .kicad_pro is preserved). All coordinates in this file
are board coordinates in mm (origin = top-left board corner, Y down); OX/OY place the board on the sheet.
"""
import json, math, os, re, subprocess, sys, tempfile, time
import numpy as np
import xml.etree.ElementTree as ET
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
PRJ = "ASELGATE_4021"   # HW-048: revision-neutral project name
KCLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
SYSFP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
DU6 = 3.0                           # HW-061 (user): U6 + RF chain / J7 + SW1 / SW2 3 mm south (pocket channel)
DXR = 4.0                           # HW-061 (user option c): +4 mm between the J2 antenna keep-out and U3 / U6
#                                     (whole right-hand group shifts right; HW-055's 8 mm widening was withdrawn in HW-056)
DYR = 5.3                           # HW-056: U3 fully on the board (antenna end flush with the top edge) -> the
#                                     right strip below it moves down 5.3 mm
W, H, RC = 86.0 + DXR, 57.1, 2.0          # right / bottom edge, corner radius (HW-033: +1.15 for the real GY-NEO6MV2 width;
#                                     R02 HW-051: +18.45 mm right strip for J6 USB-C, U6 GNSS + J7, LDO, buttons;
#                                     R02 HW-055 (user: option B): +30.3 mm bottom strip for the 0.96" OLED J8)
#                                     R03 HW-077 (REQ-18, PCB-5 option A): OLED J8 removed -> bottom edge 75.5 -> 64.0;
#                                     governed by the right-edge LED column (X-05) below J7 + the H2 corner hole
#                                     R03 HW-086 (REQ-23/24/25): F1 holder, 7 TPs and the right-edge LED column gone ->
#                                     64.0 -> 57.1, governed by J1 (courtyard bottom y 49.06) + 0.5 mm + H1 courtyard
#                                     (r 3.49) = H1 centre 53.1, 4.0 mm from the bottom edge
H0 = 57.9                           # HW-055: old bottom edge (R01 / HW-051 bottom strip content stays above it)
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
DATE = "2026-12-14"
ROUTE = "--noroute" not in sys.argv
PRE_FR = os.environ.get("PRE_FR") == "1"      # HW-061: hybrid flow, stop before the autorouter (see main)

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
# R03 HW-086 (REQ-24): status LEDs leave the right edge -> one row along the bottom edge (bottom-left strip freed by
# the F1 holder). Per unit (as the old column unit): LED vertical (cathode north), its resistor left on the anode line,
# R ref above the R, LED ref + inverse function label below the LED. Unit x pitch from the label widths (>= 1 mm silk
# gap between units): GPS / RADIO / PWR, then the DEBUG group label right of PWR.
LEDROW_Y = 51.6                                        # LED centre y (labels end ~1.6 mm above the bottom ring)
LEDXS = {"D5": 21.0, "D6": 29.5, "D4": 36.8}           # GPS, RADIO, PWR
LEDR = {"D5": "R3", "D6": "R4", "D4": "R1"}
LEDLBL = {"D5": ("GPS", 2.95, 2.05), "D6": ("RADIO", 4.33, 2.05), "D4": ("PWR", 3.09, 2.2)}   # text, width, ref dy
# R02 HW-051: LED / UART-TP block moved with the right edge (X-05 outermost), 1.0 mm lower (U6 above it)
# (designator above each LED, function label below it)
TPP = 3.7                                # HW-033 test-point pitch (designators >= 1 mm apart)
# R03 HW-086 (REQ-25): one test group TP1 VIN / TP2 3V3 / TP3 GND / TP10 TX0 / TP11 RX0 in a row below F1, pitch 4.5
# (4-character refs TP10 / TP11 >= 1 mm apart without staggering), refs above, net labels below each pad
TPG_X, TPG_Y, TPG_P = 16.65, 45.6, 4.5
RFY = 27.3 + DYR + DU6                               # R02 HW-051: GNSS RF line centre (U6 pin 11 -> J7 pin 1)
J6X, J6Y = 82.35 + DXR, 13.4 + DYR                   # R02 HW-051: USB-C (rot 90, receptacle face flush with the right edge)
U3X, U3Y = 67.4 + DXR, 11.0                    # R02 HW-051: ESP32-C3-MINI-1 origin (antenna end 0.1 mm inside the top edge)
PLACE = {
    "H1": (XL + 4.0, H - 4.0, 0), "H2": (W - 4.0, H - 4.0, 0), "H3": (XL + 4.0, 4.0, 0), "H4": (W - 4.0, 4.0, 0),
    "J1": (10.92, J1Y, 270),               # flange line (footprint y+10.92) at x 0 = XL mm beyond the left edge (X-12)
    # GY-NEO6MV2 header at the top (VCC right .. GND left); HW-033 real module 26.08 x 35.6: courtyard x 13.36..39.94
    # (0.51 to J1, 0.56 to J2), y 3.64..39.74 (header 1.66 from the module edge)
    "J4": (30.72, 5.55, 270),
    "J2": (56.47 + DX, ESPY, 0),           # ESP32-C3 SuperMini 5V row (right row, USB-C face flush with the top edge)
    "J3": (41.23 + DX, ESPY, 0),           # IO row, exactly 15.24 mm left of J2, same Y
    "F1": (16.0, 41.5, 0),                # R03 HW-086 (REQ-23): 1206 PTC right below the GPS module outline (0.52 mm)
    #                                       and right of J1 (0.86 mm), F1.1 (VIN_RAW) west next to the J1.2 channel exit
    # SP3232E: west column 9..16 faces J1 (radio pins 13/14 -> J1.7/J1.15), logic 9..12 go north to J3/J4,
    # east column 1..8: charge pump caps (old proven cluster rotated +90 deg), 7/8 -> J5 (south)
    "U2": (19.6, 32.15, 180),
    "C10": (17.513, 37.7, 180), "C6": (21.687, 37.7, 180), "C7": (25.3, 32.15, 90), "C8": (25.3, 36.3, 270),
    "C9": (21.0, 27.5, 0),
    # GPS decoupling + GPS_TX pull-up next to the J4 header (north of the logic lanes)
    "C13": (33.61, 4.8, 90), "C14": (36.11, 4.975, 90),
    "R2": (39.95, 11.6, 90),               # HW-055: silk 0.2 mm clear of the J2 module outline silk                # R02 (REQ-16): T1IN / ESP_TX pull-up at the ESP_TX lane end, beside J3
    "R5": (35.0, 10.85, 0),                # ESP_TX2 pull-up (T2IN, variant A)
    "D2": (35.4, 23.1, 270),               # input TVS on the VIN feed to the buck
    "D1": (41.2 + DX, 35.45, 270),         # reverse-polarity diode right at F1.2
    "C1": (47.1 + DX, 34.75, 270),         # VIN bulk 100 uF (7.7 mm tall: not under a module)
    # ESP32 decoupling between the header rows at J2.2 (GND) / J2.3 (3V3)
    # --- R02 (HW-051) assembled ESP32: U3 directly right of the J2 header row (the 0.47 mm left between the J2/J3
    # socket pads and the module pads leaves no escape for the side pad columns between the rows); antenna end over
    # the top edge (outside the board, best case of the Espressif placement guide)
    "U3": (U3X, U3Y, 0),
    # between the J2/J3 rows (ESP_ASM: no SuperMini fitted; all <= 1.5 mm, under the socket height): BOOT / RESET,
    # U3 + SuperMini decoupling at J2.3, EN RC, R20 bypass at J2.4 / J2.5, IO2 pull-up
    # HW-055: SW1 RESET / SW2 BOOT moved to the new bottom strip (right of the OLED, at the bottom edge): between the
    # J2/J3 rows the SuperMini antenna keep-out (y >= 17.05) leaves no room for the buttons plus the 8 small parts
    # with 0 deg designators
    "SW1": (79.2 + DXR, 38.9, 0), "SW2": (79.2 + DXR, 46.6, 0),       # HW-056: right edge below J7, above the LED column
    # HW-055 (X-07): one column of horizontal parts at x 54.3 (pitch for a 0 deg designator above each part) and a
    # row below SW2; the old two vertical columns at 2.5 mm pitch left no 0 deg designator spot
    # three columns x 45.3 / 49.6 / 53.9, rows y 5.7 / 8.9 / 12.1 / 15.3 (all copper above the antenna keep-out at
    # y 17.05); U3 decoupling C19/C18 and IO9 pull-up R10 / R20 bypass in the column next to J2, SuperMini
    # decoupling C12/C11 and the EN RC R9/C20 in the middle column; left column free for the lanes
    "C19": (53.9, 5.7, 0), "C18": (53.9, 8.9, 0), "R9": (53.9, 12.1, 0), "C20": (53.9, 14.8, 0),   # HW-061: C20 0.5 up (ESP_EN via off the pad)
    "C12": (49.6, 5.7, 0), "C11": (49.6, 8.9, 0), "R10": (49.6, 12.1, 0), "R20": (49.6, 15.3, 0),
    # HW-057: EN RC R9 / C20 in the column next to J2 (closest legal spot to U3 pin 8, ~7.5 mm; the 2.6 mm channel
    # between the J2 pins and U3 is crossed by the J2 module silk outline, no room for parts)
    # right of / below U3: USB ESD, series R, CC, VBUS TVS, strap pull-ups IO8 / IO9
    # USB series R right of the U3 D+/D- pins, ESD U4 (rot 90: ESP-side pins up, connector-side pins down) between
    # them and the J6 fan-out, CC Rd left of U4, VBUS TVS above
    "J6": (J6X, J6Y, 90), "U4": (74.6, 14.4, 90), "R13": (70.7, 15.95, 0), "R14": (70.7, 13.75, 0),
    "D8": (80.7, 21.1, 0), "R15": (74.95, 9.65, 180), "R16": (74.95, 8.1, 180),
    # EN RC + strap pull-ups IO2 / IO8 in one row under U3
    "R12": (64.2, 15.0, 90), "R11": (66.8, 15.0, 90),
    # USB LDO path in the old LED area
    "D7": (60.1, 33.0, 0), "U5": (60.0, 38.0, 0), "C21": (63.6, 38.0, 90), "C22": (56.5, 38.0, 90),
    # --- R02 assembled GNSS: U6 right strip, J7 u.FL at the right edge; RF chain on the line y RFY: U6.11 -> C26
    # shunt (below) -> R18 series -> C25 shunt (below) / L2 bias choke (above) -> J7; shunt / choke pads sit 0.75 mm
    # off the line centre so the 1.2 mm GCPW line needs no neck (it only overlaps their pad 1 / 2)
    "U6": (70.05, 24.0, 0), "J7": (84.545, RFY, 0),
    "C26": (77.005, RFY + 1.23, 270), "R18": (79.065, RFY, 0), "C25": (81.035, RFY + 1.23, 270),
    "L2": (81.035, RFY - 1.235, 270), "C27": (79.49, 24.6, 90), "R19": (77.5, 23.7, 0),
    # U6 VCC decoupling / ON-OFF / RXD pull-ups / R21 below U6 (above the +3V3 east line)
    "C24": (65.0, 32.4, 270), "C23": (67.4, 32.4, 270), "R17": (69.8, 32.4, 270),
    "R21": (62.6, 26.2, 0),                                                 # DNP MAX-M10S VCC_IO link right at U6.7
    "R22": (67.4, 37.1, 270),              # HW-055: room for the C23 designator below C23
    # UART0 probe pads continue the power test row (TP3 = GND of the group, X-11)
    "TP10": (TPG_X + 3 * TPG_P, TPG_Y, 0), "TP11": (TPG_X + 4 * TPG_P, TPG_Y, 0),     # R03 HW-086: TP12 removed
    # R03 HW-086: LED row (see LEDXS); TP4 / TP7 / TP8 removed (REQ-25)
    **{d: (x, LEDROW_Y, 270) for d, x in LEDXS.items()},
    **{LEDR[d]: (x - 2.8, LEDROW_Y + 0.7875, 0) for d, x in LEDXS.items()},
    # LAY-06 / X-11 power group (pitch TPP) below C1 (HW-033: lower row, clear of the UART group labels)
    "TP1": (TPG_X, TPG_Y, 0), "TP2": (TPG_X + TPG_P, TPG_Y, 0), "TP3": (TPG_X + 2 * TPG_P, TPG_Y, 0),   # R03 HW-086
    # R03 HW-086: radio group TP5 / TP6 / TP9 removed (REQ-25); J5 at the bottom edge right of the LED row
    "J5": (47.0, H - 3.5, 90),             # R03 HW-086: bottom edge right of the LED row (pins 3.5 mm from the edge as R02)
    "R6": (14.05, 51.5, 90),               # single GND-CHASSIS bond right of H1 (0.54 mm), R6.1 south to the bottom ring
    # R03 HW-077 (REQ-18): OLED J8 / C28 / C29 / R23 / R24 removed
}
for _r, (_x, _y, _a) in BUCK_LOCAL.items():
    PLACE[_r] = bk(_x, _y) + ((_a + BUCK_ROT) % 360,)
# HW-055: the R02 right group (assembled ESP32 / USB / LDO / GNSS + RF) moves right with the widened strip (U3 / J6
# already via U3X / J6X; LEDs / UART TPs / H2 / H4 follow W)
# HW-056: U3 sits 5.3 mm lower (whole module on the board) -> its USB / strap / GNSS neighbours follow (RF chain via RFY)
# HW-061: the right-hand group (USB / LDO / GNSS + RF) moves right with DXR (U3 / J6 via U3X / J6X, LEDs via W)
for _r in ("U4", "U5", "U6", "J7", "D7", "D8", "C21", "C22", "C23", "C24", "C25", "C26", "C27", "L2", "R11", "R12",
           "R13", "R14", "R15", "R16", "R17", "R18", "R19"):
    _x, _y, _a = PLACE[_r]
    PLACE[_r] = (_x + DXR, _y, _a)
for _r in ("U4", "U6", "D8", "C27", "R11", "R12", "R13", "R14", "R15", "R16", "R19", "C23", "C24", "R17"):
    _x, _y, _a = PLACE[_r]
    PLACE[_r] = (_x, _y + DYR, _a)
for _r in ("R15", "R16"):                   # clear of the U3 courtyard (U3 0.65 mm further right)
    _x, _y, _a = PLACE[_r]
    PLACE[_r] = (_x + 0.65, _y, _a)
for _r in ("C24", "C23", "R17"):            # clear of C21 (LDO block stays)
    _x, _y, _a = PLACE[_r]
    PLACE[_r] = (_x + 1.0, _y, _a)
PLACE["R21"] = (62.6 + DXR, 30.0, 0)

PLACE["R22"] = (62.6 + DXR, 26.6, 90)             # U6 RXD pull-up left of U6, clear of the J2 antenna keep-out (x 61)
for _r in ("U6", "C27", "R19", "C23", "C24", "R17"):   # HW-061: GNSS block 3 mm south
    _x, _y, _a = PLACE[_r]                                                          # (J7 / C25 / C26 / R18 / L2 via RFY)
    PLACE[_r] = (_x, _y + DU6, _a)
PLACE["SW1"] = (80.6, 41.2, 0)        # HW-061: RF chain 3 mm south -> SW1 RESET between the U6 block and SW2 (x clear
PLACE["SW2"] = (83.2, 47.35, 0)        # of C25 / R17), SW2 BOOT 0.75 mm lower (courtyards clear, above the LEDs)
PLACE["C21"] = (67.65, 39.95, 90)  # HW-061: LDO output cap turned below the moved U6 corner
PLACE["R12"] = (62.6, 8.6, 180)       # HW-061 option B: IO2 pull-up beside U3 pin 5 / pin 3 (+3V3), out of the pocket
# ---- R03 HW-077 placement (REQ-18..21, PCB-5 option A: board shrunk to 84.75 x 64.0 after the OLED removal)
# U3 isolation (REQ-21): left of U3 one column x 62.6 (R25 supply link at pin 3, R12 IO2 as R02, R26 IO3 at pin 6,
# R11 IO8 pull-up moved here from under U3); one row of vertical 0R under the U3 bottom pad row (R31 IO10, R27 IO4,
# R28 IO5, R29 IO6, R30 IO7, pad 1 = U3 side up, ~2 mm stubs). CC Rd R13 / R14 moved below U4 (closer to J6).
# The J2-antenna / U3 north-south channel (x 59.5..64.7, HW-061) stays free.
# U6 isolation: one column x 66.0 left of U6 (R32 TXD, R33 RXD, R22 RXD pull-up, FB1 VCC, R21 DNP VCC_IO), 0.57 mm
# from the U6 courtyard; LDO block (D7 vertical, C22 / U5 / C21 row) below it; SW1 / SW2 in the former OLED area.
PLACE.update({
    "R25": (62.6, 6.0, 0), "R12": (62.6, 8.6, 180), "R26": (62.6, 11.2, 180), "R11": (62.6, 13.8, 180),
    "R31": (67.3, 18.8, 270), "R27": (69.35, 18.8, 270), "R28": (71.4, 18.8, 270), "R29": (73.45, 18.8, 270),
    "R30": (75.5, 18.8, 270),
    "R13": (78.9, 23.1, 0), "R14": (78.9, 25.6, 0),
    "R32": (66.0, 29.4, 0), "R33": (66.0, 31.5, 0), "R22": (66.0, 33.6, 0), "FB1": (66.0, 35.7, 0),
    "R21": (66.3, 37.6, 0),
    "D7": (56.8, 36.3, 90), "C22": (60.0, 41.4, 90), "U5": (63.6, 41.4, 0), "C21": (67.4, 41.4, 90),
    "SW1": (65.1, 48.0, 0), "SW2": (73.5, 48.0, 0),    # R03 HW-086: 3 mm up (bottom edge 57.1), 2.0 mm below C21
    "C20": (60.5, 15.82, 0),      # HW-079: EN RC cap east of the J2 pins (GND reachable), next to the ESP_EN feed to U3
})
LOCKED = {"H1", "H2", "H3", "H4", "J1", "J2", "J3", "J4", "J5"}      # R03 HW-086: F1 is a 1206 SMD now
FULL_CONNECT = set()          # R02: filled below with the assembled-option parts (fine-pitch GND pads, no starved spokes)
# high-current / hot-loop GND pads: solid zone connection (GND-06)
SOLID_PADS = {("C11", "2"), ("C12", "2"), ("U1", "1"), ("C16", "2"), ("C15", "2"), ("C2", "2"), ("C1", "2"), ("C3", "2"), ("C4", "2"), ("C5", "2"),
              ("D2", "2"), ("C8", "2"), ("J5", "3")}           # HW-057: J5.3 next to the ring (starved thermal)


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


# R03 HW-078: 3D models. Stock KiCad 10 lacks the STEP of U3 / U6 / J6 / SW1 / SW2; replacement models live in
# ASELGATE_4021.3dshapes (EasyEDA / LCSC C41349510, C5117921, C165948 via easyeda2kicad, XKB TS-1187A simplified).
# (file, offset xyz mm, rotate xyz deg). KiCad offset +Y = footprint -Y (board up). Verified by close-up renders.
M3D = "${KIPRJMOD}/ASELGATE_4021.3dshapes/"
MODELS_3D = {
    "U3": ("WIFIM-SMD_ESP32-C3-MINI-1.step", (0, 2.715, 0), (0, 0, 0)),    # shield centred on the pad field, antenna up
    "U6": ("GPS-SMD_18P-L10.1-W9.7-P1.10-TL.step", (0, 0, 0), (0, 0, 0)),   # pin 1 dot top-left = pad 1
    "J6": ("USB-C_SMD-TYPE-C-31-M-12_1.step", (0, -0.85, 0), (0, 0, 180)),  # model turned 180: pins on the pad row, opening +Y
    "SW1": ("SW_Push_1P1T_XKB_TS-1187A.step", (0, 0, 0), (0, 0, 0)),
    "SW2": ("SW_Push_1P1T_XKB_TS-1187A.step", (0, 0, 0), (0, 0, 0)),
}
SHOW_MODULE_MODELS = False   # J2 SuperMini / J4 GY-NEO6MV2 modules are user-supplied, not fitted: sockets only (HW-078)


def apply_models(fp, ref):
    ms = fp.Models()
    if ref in MODELS_3D:
        while len(ms):
            ms.pop_back()
        name, off, rot = MODELS_3D[ref]
        m = pcbnew.FP_3DMODEL()
        m.m_Filename = M3D + name
        m.m_Offset = pcbnew.VECTOR3D(*off)
        m.m_Rotation = pcbnew.VECTOR3D(*rot)
        m.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
        ms.push_back(m)
    elif not SHOW_MODULE_MODELS and ref in ("J2", "J3", "J4"):
        keep = [m for m in ms if not m.m_Filename.endswith("_Module.wrl")]
        while len(ms):
            ms.pop_back()
        for m in keep:
            ms.push_back(m)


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
    vdnp = {}
    for c in root.find("components"):
        ref, fpid = c.get("ref"), c.findtext("footprint")
        if not fpid:
            continue                                  # FC1, M1, M2: no footprint (cartridge / modules)
        fp = load_fp(fpid)
        apply_models(fp, ref)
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
        # R03 HW-077: KiCad 10 design variants from the schematic (per-variant DNP overrides, REQ-19 / REQ-20)
        vs = c.find("variants")
        for v in (vs.findall("variant") if vs is not None else []):
            for pp in v.findall("property"):
                if pp.get("name") == "dnp":
                    vdnp.setdefault(v.get("name"), {})[ref] = pp.get("value") == "1"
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
    names = sorted(vdnp)
    if names:
        for vn in names:
            board.AddVariant(vn)
        for vn in names:
            for ref, dnp in vdnp[vn].items():
                if ref in fps:
                    fps[ref].AddVariant(vn)
                    fps[ref].GetVariant(vn).SetDNP(dnp)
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
    "3V3": (0.6, 0.2, 0.6, 0.3, ["+3V3", "+3V3_ESP", "+3V3_GNSS"]),    # R03: local rails behind R25 / FB1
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
    # HW-060 (HW058-04): USB supply path after D7 (LDO input) 0.5 mm. VBUS itself (J6 / U4 / D8 / D7) stays in Default
    # 0.3 mm: J6 0.5 mm pad pitch and the USBLC6 pin pitch leave no room for 0.5 mm; 0.3 mm 1 oz outer layer carries
    # ~1 A at 10 K rise (IPC-2221), 0.4 A USB-only load -> ~25 mV drop over ~40 mm (accepted, PCB note updated)
    "VBUS": (0.5, 0.2, 0.6, 0.3, ["/Power/VBUS_D"]),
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
    ("Neck ring at USB end CHASSIS_GND 0.6", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.intersectsArea('RING_NECK_USB')", 0.6),
    # HW-093: J6 shell (SH) on CHASSIS_GND; bottom rear shell tab -> top rear tab on B.Cu between the CC2 lane and the
    # NPTH pegs (no room for 1.5 mm) - the only CHASSIS copper in J6_SHELL_NECK (RING_NECK_J6 of HW-060 removed)
    ("Neck J6 shell link CHASSIS_GND 0.5", "A.Type == 'track' && A.NetName == 'CHASSIS_GND' && A.Layer == 'B.Cu' && A.intersectsArea('J6_SHELL_NECK')", 0.5),
    # HW-061: J6.A5 CC1 escape between the D- loop and SBU2 (0.5 mm pad pitch, USB pair fan-out on both sides):
    # 0.15 mm from the pad to (81.0, 20.99), then 0.3 mm (Default) to R13 - the only CC1 copper in CC1_NECK
    ("Neck J6.A5 CC1 0.15", "A.Type == 'track' && A.NetName == 'Net-(J6-CC1)' && A.intersectsArea('CC1_NECK')", 0.15),
    # R03 HW-079 (REQ-21): +3V3_ESP through the J2.3 / J2.4 pin gap (0.84 mm copper gap) to the C18 / C19 / R9 / R10
    # cluster between the J2 / J3 rows - the only +3V3_ESP copper in J2_GAP_NECK
    ("Neck J2 gap +3V3_ESP 0.3", "A.Type == 'track' && A.NetName == '+3V3_ESP' && A.intersectsArea('J2_GAP_NECK')", 0.3),
    # HW-033: CHASSIS ring under the SuperMini USB end (J2/J3 pin-1 pads 1.9 mm from the edge, USB-C face flush)

]
RING_NECK_Y = (15.5, 42.2)          # full-width ring ends (round caps to 16.25 / 41.45); 0.9 mm neck in between
# Low parts allowed under the module outlines (8.5 mm socket height; G0.5 / Manager HW-026: no tall parts, TPs, LEDs
# or holes). The module courtyards (J4 GY-NEO6MV2 26.08 x 35.6, J2 SuperMini) may overlap these courtyards only.
UNDER = {"J4": ["U1", "U2", "L1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C13", "C14", "C15", "C16",
                "C17", "R5", "R7", "R8", "D2"],
         "J2": ["C11", "C12", "R20", "R2", "C18", "C19", "R10", "R9", "C20"]}
UNDER["J4"].append("R2")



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
    lines += ['', '# HW-093: J6 shell (SH, CHASSIS_GND) - the HRO TYPE-C-31-M-12 land pattern puts the shell tabs 0.27 mm from the',
              '# A1/B12 and A12/B1 GND pads (fixed by the footprint, < 0.5 mm Chassis clearance); only these pad pairs, 0.25 mm',
              '(rule "J6 shell tab to own GND pads"',
              "  (condition \"A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('J6') && B.memberOfFootprint('J6') && (A.NetName == 'CHASSIS_GND' || B.NetName == 'CHASSIS_GND')\")",
              '  (constraint clearance (min 0.25mm)))']
    lines += ['', '# R02 HW-051: stock Hirose U.FL footprint carries its own F.Mask rectangle next to pad 1 (by design)',
              '(rule "J7 U.FL stock mask opening"', '  (severity ignore)',
              "  (condition \"A.memberOfFootprint('J7') || B.memberOfFootprint('J7')\")",
              '  (constraint bridged_mask))']
    lines += ['', '# HW-055: stock J6 USB-C / J7 U.FL silk reaches the board edge (connector faces flush with the edge by',
              '# design); fabrication clips silk at the outline',
              '(rule "J6 J7 stock silk at the board edge"', '  (severity ignore)',
              "  (condition \"(A.memberOfFootprint('J6') || A.memberOfFootprint('J7')) && B.Layer == 'Edge.Cuts'\")",
              '  (constraint silk_clearance))']
    lines += ['', '# HW-093: stock J6 silk (shell outline, x >= 88.35) crosses the open-mask CHASSIS ring that now runs under J6;',
              '# fabrication clips silk at mask openings (same handling as the board-edge rule above)',
              '(rule "J6 stock silk over the CHASSIS ring opening"', '  (severity ignore)',
              "  (condition \"A.memberOfFootprint('J6') && A.Layer == 'F.Silkscreen' && A.Type == 'Graphic'\")",
              '  (constraint silk_clearance))']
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
# R02 HW-051: no ring under the ESP32-C3-MINI-1 top pad row (GND, 0.4 mm from the edge): neck stops 1.0 mm before U3
RING_GAP = (U3X - 9.3, U3X + 9.5)   # HW-056: no ring along the U3 antenna keep-out (+-8.6) at the top edge          # R02: neck end via / full ring restart around the U3 top pad row
# R02 HW-051: ring gaps along the right edge at the J6 USB-C shell tabs and the J7 u.FL GND pads (0.5 mm Chassis
# clearance); every ring end sits on a CHASSIS stitching via (no dangling copper)
RING_RIGHT_GAPS = ((7.2 + DYR, 20.05 + DYR), (24.05 + DYR + DU6, 30.55 + DYR + DU6))   # HW-055: gap-end via 3.7 mm from H4 (outside its keep-out)
E3 = (38.4, 28.95)                      # +3V3 east branch hop end (0.3 mm left of the antenna keep-out, x < 39.0)
RISER = 62.0                            # (R01 only; R02 HW-051: riser removed, U6 / J6 strip)
# R03 HW-086 (REQ-23/24/25, placement only): fixed copper of the bottom strip that referenced the removed / moved parts
# (F1 holder VIN_RAW / VIN_F, TP1 / TP2 drops, TP4-TP9 branches, RS232 port-2 lanes to the old J5 spot, LED column
# GND / cathode links and their vias) is deleted; the routing step after the user's placement OK defines it anew.
# R03 HW-087 (routing): new bottom-strip fixed copper = VIN_RAW J1.2 -> F1.1, VIN_F F1.2 -> D1.2, TP1 VIN branch,
# TP2 / LED-resistor +3V3 feed, RS232 port 2 to J5 (B.Cu under VIN_F), R6.2 GND via. The LED cathodes (GPS_TX /
# ESP_RX) and TP10 / TP11 (U3 TXD0 / RXD0) are routed by Freerouting (DSN with an extra B.Cu keep-out over the buck,
# x 22.5..37.6 / y 11..30: solid B.Cu GND return under U1 / L1 / C2-C5 / C15-C17 / D2).
ROUTES = [
    # --- input: J1.2 -> channel between the two J1 pin rows (x 9.5, 0.32 mm to the pads) -> F1.1; F1.2 -> D1 (VIN_F)
    # R03 HW-087 (REQ-23): PTC F1 below the J4 outline. VIN_RAW at its class width 0.6 (the J1 pin-row channel takes
    # no wider track), VIN_F at the VIN class width 0.8 straight east at the F1 pad line y 41.5, 45 deg into D1.2
    ("VIN_RAW", F, 0, ["J1.2", (9.5, 23.445), (9.5, 39.9), (11.1, 41.5), "F1.1"]),
    ("/Power/VIN_F", F, 0, ["F1.2", (38.3, 41.5), "D1.2"]),
    # R03 HW-087 (REQ-25): TP1 VIN probe - branch of the D1.1 -> C1 link, down east of D1 (x 44.65, 0.65 mm to the
    # D1.2 pad), west at y 43.2 between VIN_F and the TP row into TP1 (F.Cu only, VIN class 0.8)
    ("VIN", F, 0, [(44.15, 33.45), (44.65, 33.95), (44.65, 42.7), (44.15, 43.2), (17.6, 43.2), (16.65, 44.15),
                   "TP1.1"]),
    # --- VIN: D1.K -> up the buck feed (x 37.3) -> C15/C16/C2 -> U1.3; D2 TVS; C1; TP1
    ("VIN", F, 0, ["D1.1", (38.1, 33.45), (37.3, 32.65), (37.3, 18.175), "C15.1", "C16.1", (31.7875, 18.175), "C2.1",
                   "U1.3"]),
    ("VIN", F, 0, ["D2.1", (37.3, 21.1)]),
    ("VIN", F, 0, ["D1.1", (44.15, 33.45), (45.55, 32.05), "C1.1"]),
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
    ("+3V3", F, 0, [E3, (39.0, 29.55), (54.75, 29.55)]),       # HW-057: rest of the east branch by the router
    # R02 HW-051: LED resistors fed from a B.Cu line at V3X (the TP -> LED cathode tracks cross it on F.Cu)

    # north: riser beside the VIN feed (x 38.4, left of the keep-out) -> y 11.8 -> R5 pull-up, J4 VCC hop
    ("+3V3", F, 0, [E3, (38.4, 12.7), (37.7, 12.0), (33.0, 12.0), (31.1, 10.1), (30.72, 10.1)]),
    ("+3V3", F, 0, [(34.175, 12.0), "R5.1"]),
    # right edge: hop under the GPS_TX / ESP_RX lanes into J2.3 (ESP32 3V3) and the decoupling between the rows

    # GPS module: VCC hop from the north +3V3 line, decoupling C13/C14, GPS_TX pull-up R2
    ("+3V3", B, 0, [(30.72, 10.1), "J4.1"]),
    ("+3V3", F, 0, ["J4.1", (30.92, 5.75), "C13.1", "C14.1"]),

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
    ("RADIO_RX_232", F, 0, ["U2.14", (13.4, 33.125), (13.4, 37.26)]),
    ("RADIO_RX_232", B, 0, [(13.4, 37.26), "J1.15"]),
    # --- logic lanes to the ESP32 (J3) and GPS (J4 TX via the hop above); J3 pin n at y ESPY + (n - 1) * 2.54.
    # ESP_RX2 enters J3.3 with one 45-degree segment (P1-10: no short kink)
    ("/RS232 & Modules/ESP_RX2", F, 0, ["U2.9", (14.45, 29.875), (14.45, 9.3), (41.23 + DX - (9.3 - ESPY - 5.08), 9.3),
                                        "J3.3"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["U2.10", (13.8, 30.525), (13.8, 8.6), (39.3 + DX, 8.6), (39.3 + DX, ESPY + 2.54),
                                        "J3.2"]),
    ("/RS232 & Modules/ESP_TX2", F, 0, ["R5.2", (35.825, 9.95)]),
    ("/RS232 & Modules/ESP_TX2", B, 0, [(35.825, 9.95), (35.825, 8.6)]),
    # R02 (REQ-16): the R01 GPS_TX lane from U2.11 (T1IN) now carries ESP_TX and ends at x 39.75 (R2 / router)
    ("/RS232 & Modules/ESP_TX", F, 0, ["U2.11", (13.15, 31.175), (13.15, 7.9), (38.6 + DX, 7.9)]),
    ("/RS232 & Modules/ESP_RX", F, 0, ["U2.12", (12.5, 31.825), (12.5, 7.2), (37.9 + DX, 7.2), (37.9 + DX, ESPY), "J3.1"]),
    # ESP_RX LED / test-pad branch: from J3.1 through the J3/J2 pin gap, down the right edge outside the LED column
    # (east of D5, all F.Cu, HW-033: no B.Cu hop) into the D6 cathode, then on to TP7

    # --- status LEDs (R -> anode, cathode -> test pad of the same net)
    ("Net-(D5-A)", F, 0, ["R3.2", "D5.2"]),
    ("Net-(D6-A)", F, 0, ["R4.2", "D6.2"]),
    ("Net-(D4-A)", F, 0, ["R1.2", "D4.2"]),
    # R03 HW-087 (REQ-25): +3V3 for TP2 and the LED resistors: B.Cu drop from the y 38.9 line (x 21.15) under VIN_F and
    # the TP1 line to a via above TP2; from TP2 west (y 47.35, north of the D5 GPS_TX entry), down x 15.8 (between R6
    # and R3) and east along y 53.75 below the LED row into R3.1 / R4.1 / R1.1 (the R -> anode links stay closed)
    ("+3V3", B, 0, [(21.15, 38.9), (21.15, 44.2)]),
    ("+3V3", F, 0, [(21.15, 44.2), "TP2.1"]),
    ("+3V3", F, 0, ["TP2.1", (21.15, 47.35), (16.6, 47.35), (15.8, 48.15), (15.8, 53.0), (16.55, 53.75), (17.375, 53.75)]),
    ("+3V3", F, 0, ["R3.1", (17.375, 53.75), (25.875, 53.75), (33.175, 53.75), "R1.1"]),
    ("+3V3", F, 0, ["R4.1", (25.875, 53.75)]),
    # R03 HW-087: RS232 port 2 (U2.7 / U2.8 -> J5 at the bottom edge). F.Cu down x 28.0 / 28.65 as before to vias
    # north of VIN_F, then B.Cu 45 deg under the bottom strip into the J5 THT pins (keeps the F.Cu strip open for the
    # TP / LED feeds; one crossing of VIN_F is unavoidable: U2 sits inside the VIN_RAW - F1 - VIN_F - D1 - VIN chain)
    ("RS232_TX2", F, 0, ["U2.7", (28.0, 30.525), (28.0, 39.9)]),
    ("RS232_TX2", B, 0, [(28.0, 39.9), (41.7, 53.6), "J5.1"]),
    ("RS232_RX2", F, 0, ["U2.8", (28.65, 29.875), (28.65, 38.75), (29.2, 39.3)]),
    ("RS232_RX2", B, 0, [(29.2, 39.3), (41.5, 51.6), (47.54, 51.6), "J5.2"]),
    # R03 HW-087: R6.2 GND stub to a via north of the pad
    ("GND", F, 0, ["R6.2", (14.05, 49.3)]),
    # --- chassis: J1 shell pads -> ring; single bond R6 (0.5 mm neck inside the R6 courtyard)
    ("CHASSIS_GND", F, 0, [(9.5, 12.29), (XL + 1.05, 12.29)]),
    ("CHASSIS_GND", F, 0, [(9.5, 45.61), (XL + 1.05, 45.61)]),
    # R03 HW-086: R6 straight up from the bottom ring (1.5 mm ends 0.05 mm outside the R6 courtyard, then the 0.5 neck)
    ("CHASSIS_GND", F, 0, [(14.05, H - 1.05), (14.05, 53.85)]),
    ("CHASSIS_GND", F, 0.5, [(14.05, 53.85), "R6.1"]),
    # --- GND pad stubs to vias

    ("GND", F, 0, ["R8.2", (27.8, 11.325)]),
    ("GND", F, 0, ["D2.2", (35.4, 27.1)]),
]
VIAS = [  # (net, x, y, diameter, drill)
    ("VIN", 28.0, 13.85, 0.8, 0.4), ("VIN", 30.0, 17.4375, 0.8, 0.4),
    ("Net-(U1-CB)", 26.0, 15.1625, 0.6, 0.3), ("Net-(U1-CB)", 23.85, 17.95, 0.6, 0.3),
    ("+3V3", 26.7, 28.95, 0.6, 0.3), ("+3V3", 26.7, 31.2, 0.6, 0.3), ("+3V3", 36.1, 28.95, 0.6, 0.3),
    ("+3V3", E3[0], E3[1], 0.6, 0.3),
    ("+3V3", 30.72, 10.1, 0.6, 0.3),
    ("/RS232 & Modules/ESP_TX2", 35.825, 9.95, 0.6, 0.3), ("/RS232 & Modules/ESP_TX2", 35.825, 8.6, 0.6, 0.3),
    ("RADIO_RX_232", 13.4, 37.26, 0.6, 0.3),
    # R03 HW-087: bottom strip (TP2 +3V3 drop, RS232 port-2 hops, R6.2 GND)
    ("+3V3", 21.15, 38.9, 0.6, 0.3), ("+3V3", 21.15, 44.2, 0.6, 0.3),
    ("RS232_TX2", 28.0, 39.9, 0.6, 0.3), ("RS232_RX2", 29.2, 39.3, 0.6, 0.3), ("GND", 14.05, 49.3, 0.6, 0.3),
    # buck GND: U1.1 thermal / local plane (4 vias west of U1.1, 1 at the under-body exit), input-cap row, output caps,
    # FB divider, TVS
    ("GND", 26.05, 16.35, 0.6, 0.3), ("GND", 26.05, 18.4375, 0.6, 0.3), ("GND", 25.0, 17.55, 0.6, 0.3),
    ("GND", 25.0, 18.65, 0.6, 0.3), ("GND", 29.95, 16.05, 0.6, 0.3),
    ("GND", 32.0, 14.1, 0.8, 0.4), ("GND", 34.97, 15.225, 0.6, 0.3), ("GND", 36.4, 13.6, 0.6, 0.3),
    ("GND", 26.7, 26.0, 0.8, 0.4), ("GND", 29.3, 26.0, 0.8, 0.4), ("GND", 27.8, 11.325, 0.6, 0.3),
    ("GND", 35.4, 27.1, 0.8, 0.4),
    # other pad GND vias
    ("GND", 17.975, 33.775, 0.6, 0.3), ("GND", 18.288, 36.4, 0.6, 0.3), ("GND", 25.3, 38.0, 0.6, 0.3),
    ("GND", 21.775, 26.4, 0.6, 0.3), ("GND", 34.86, 3.85, 0.6, 0.3),
    ("GND", 49.2 + DX, 38.0, 0.8, 0.4),
    # X-09: stitch pour pockets that would otherwise be removed (west of U2, between the LED rows)
    ("GND", 14.6, 36.0, 0.6, 0.3),
    # P1-08 (HW-033): second via on single-via GND pieces (west of U2, at C8, LED rows 1-2, above D1, J1 top, right of J2)
    ("GND", 15.0, 38.6, 0.6, 0.3), ("GND", 24.0, 35.6, 0.6, 0.3),
    ("GND", 40.0, 31.0, 0.6, 0.3), ("GND", 9.5, 16.6, 0.6, 0.3), ("GND", 46.0, 30.9, 0.6, 0.3),
]


# ---------------------------------------------------------------- R02 (HW-051) assembled options: fixed RF + router
E_ = "/ESP32 (assembled)/"
M_ = "/RS232 & Modules/"
RF_IN, RF_ANT = "/GNSS (assembled)/GNSS_RF_IN", "/GNSS (assembled)/GNSS_ANT"
R02_ROUTES = [
    # 50 ohm GCPW 1.2 mm (net class RF): starts 0.35 mm past the U6 pin-11 pad end (clear of pins 10 / 12, overlaps
    # pin 11), ends 0.2 mm before the R18 pad centres (overlaps the own pad, 0.28 mm to the other); shunts / choke
    # overlap the line edge with their pad 1 / 2 only
    (RF_IN, F, 0, [(76.15 + DXR, RFY), (78.335 + DXR, RFY)]),
    (RF_ANT, F, 0, [(79.795 + DXR, RFY), (PLACE["J7"][0] - 1.6, RFY)]),     # ends 0.6 mm before the J7 keep-out
]
def _j6(pts):
    return [(J6X + ly, J6Y - lx) for lx, ly in pts]


R02_ROUTES += [
    ("/ESP32 (assembled)/USB_D+", F, 0, _j6([(-0.25, -4.045), (-0.25, -2.8), (0.75, -2.8), (0.75, -4.045)])),
    ("/ESP32 (assembled)/USB_D+", F, 0, _j6([(0.75, -4.045), (0.75, -5.55)])),
    ("/ESP32 (assembled)/USB_D-", F, 0, _j6([(-0.75, -4.045), (-0.75, -5.4), (0.25, -5.4)])),
    ("/ESP32 (assembled)/USB_D-", F, 0, _j6([(0.25, -4.045), (0.25, -5.55)])),
    ("Net-(J6-CC1)", F, 0.15, _j6([(-1.25, -4.045), (-1.25, -5.55)])),   # HW-061: CC1 neck (LAY-15 exception)
    ("Net-(J6-CC2)", F, 0, _j6([(1.75, -4.045), (1.75, -5.55)])),
    ("VBUS", F, 0.3, _j6([(-2.45, -4.045), (-2.45, -5.55)])),     # HW-060: 0.3 neck between the J6 pads
    ("VBUS", F, 0.3, _j6([(2.45, -4.045), (2.45, -5.55)])),
]
R02_ROUTES += [
    # J6 GND pads to the neighbouring shell tabs (THT, both pours); U4 GND (middle of the connector-side row) to a via
    # HW-093: J6 shell (SH) on CHASSIS_GND - the R02 GND ties A1 / A12 -> rear shell tabs removed. Shell tabs: top
    # rear tab -> front tab -> ring on F.Cu (1.5 mm), front tabs -> ring on B.Cu, bottom rear tab -> top rear tab on
    # B.Cu (0.5 mm, J6_SHELL_NECK); A12/B1 GND leaves its pad on the outer end to the escape via (>= 0.5 mm to the tab)
    ("CHASSIS_GND", F, 0, [(J6X - 2.25, J6Y - 4.32), (W - 1.05, J6Y - 4.32)]),
    ("CHASSIS_GND", F, 0, [(J6X + 1.05, J6Y + 4.32), (W - 1.05, J6Y + 4.32)]),
    ("CHASSIS_GND", B, 0, [(J6X + 1.05, J6Y - 4.32), (W - 1.05, J6Y - 4.32)]),
    ("CHASSIS_GND", B, 0, [(J6X + 1.05, J6Y + 4.32), (W - 1.05, J6Y + 4.32)]),
    ("CHASSIS_GND", B, 0.5, [(J6X - 3.6, J6Y - 4.32), (J6X - 3.6, J6Y + 4.32)]),
    ("GND", F, 0, [(J6X - 4.6, J6Y - 3.25), (J6X - 5.2, J6Y - 3.3)]),
    # R03 HW-079: U4.2 GND gets its router escape via under the U4 body (the R02 stub south of U4.2 would block the
    # CC1 lane to R13 below U4)
]
# HW-055 (X-09): GND pads that the router traffic would otherwise leave as closed islands get a fixed GND track to a
# GND pad that is tied to the main GND: U3 edge pads 11 / 52 / 14 -> EPAD (pin 49) under the module body, corner pad
# 51 -> R14.2 -> R13.2 (escape via), U6.1 under the U6 body -> U6.12 (next to the RF fence vias)
R02_ROUTES += [
    ("GND", F, 0, ["U3.52", "U3.11"]),
    ("GND", F, 0, ["U3.11", (63.25 + DXR, 15.0), (65.05 + DXR, 13.2)]),
    ("GND", F, 0, ["U3.14", (64.2 + DXR, 14.05)]),
    # U3.51 (corner, boxed in by the NC pads 24 / 25): short F stub to a GND via (B.Cu pour)
    # R03 HW-079: the R14.2 stub / B.Cu link of R02 removed (R13 / R14 moved below U4; their GND pads get router
    # escapes)
    ("GND", F, 0, ["U3.51", (74.2 + DXR, 16.8)]),
    ("GND", F, 0, ["U6.1", (68.0 + DXR, 24.9 + DU6), (72.5 + DXR, 29.4 + DU6), (72.5 + DXR, 31.5 + DU6), "U6.12"]),
]
# R03 HW-079 (REQ-21): +3V3_ESP only behind R25. U3.3 <- R12.1 <- R25.2 (3V3 class 0.6) and the decoupling / strap
# cluster between the J2 / J3 rows (C19.1, C18.1, R9.1, R10.2). The only way in is a J2 pin gap (2.54 pitch, 1.7 pads
# -> 0.84 mm copper gap): 0.3 mm neck through the J2.3 / J2.4 gap (rule area J2_GAP_NECK, DRU rule; LAY-15 exception)
E3V3 = "+3V3_ESP"
GAPY = ESPY + 2.5 * 2.54                   # J2.3 / J2.4 gap centre (y 9.10)
R02_ROUTES += [
    (E3V3, F, 0, ["R25.2", "R12.1", (65.5 - 0.6, 8.6), "U3.3"]),
    (E3V3, F, 0, [(63.425, 7.3), (60.9, 7.3), (60.4, 7.8), (60.4, 8.3), (59.6, GAPY), (58.8, GAPY)]),
    (E3V3, F, 0.3, [(58.8, GAPY), (56.45, GAPY)]),
    (E3V3, F, 0, [(56.45, GAPY), (56.0, GAPY + 0.45), (56.0, 10.3), (55.7, 10.6), (53.05, 10.6)]),
    (E3V3, F, 0, ["C19.1", (53.05, 5.7), (53.05, 8.9), "C18.1"]),
    (E3V3, F, 0, [(53.05, 8.9), (53.05, 12.1), "R9.1"]),
    (E3V3, F, 0, [(53.05, 12.1), "R10.2"]),
]
J2_GAP_NECK = (56.8, GAPY - 0.35, 58.45, GAPY + 0.35)     # 0.6 mm ends outside (x <= 56.75 / >= 58.5)
# R03 HW-079: CC Rd R13 / R14 below U4. CC1 on F.Cu from the J6.A5 neck stub between U4 and R13 into R13.1; CC2 from the
# J6.B5 stub through a via, on B.Cu outside the USB pair fan-out (x 81.8) and between R13 / R14 to a via at R14.1.
# R13.2 GND tied to R14.2 (one escape via at R14.2; the R13.2 escape would block the CC2 drop)
R02_ROUTES += [
    ("Net-(J6-CC1)", F, 0, [(80.8, 19.95), (80.8, 21.3), (79.85, 22.25), (78.6, 22.25), (78.075, 22.775), "R13.1"]),
    ("Net-(J6-CC2)", B, 0, [(81.2, 16.95), (81.8, 17.55), (81.8, 21.3), (80.65, 22.45), (80.65, 24.35), (77.35, 24.35)]),
    ("Net-(J6-CC2)", F, 0, [(77.35, 24.35), (78.075, 25.075), "R14.1"]),
    ("GND", F, 0, ["R13.2", "R14.2"]),
]
# R03 HW-079: +3V3 of the SuperMini side (J2.3, R25.1, C11 / C12 between the rows) - the J2 / J3 pin gaps take no
# 0.6 mm track, so J2.3 (THT) is the hub: B.Cu west to C11 / C12, B.Cu south-east under R12 / R26 / R11 and down
# x 65.53 (under the R32 / R33 / R22 pads, B.Cu) to a via west of the U6 isolation column, F.Cu into FB1.1
# (FB1.1 also takes the main +3V3 from the LDO side)
R02_ROUTES += [
    ("+3V3", F, 0, ["C12.1", (48.65, 5.875), "C11.1"]),
    ("+3V3", B, 0, [(48.65, 7.268), (57.058, 7.268), "J2.3"]),
    ("+3V3", B, 0, ["J2.3", (57.62, 7.962), (65.526, 15.868), (65.526, 32.4), (64.0, 33.926)]),
    ("+3V3", F, 0, [(64.0, 33.926), (64.0, 35.3), (64.4, 35.7), "FB1.1"]),
]
# HW-079: USB pair fixed (the grid router's D+ loop around U4 closed a GND island under U4): D+ hops on B.Cu east of
# the D- via (J6 side), D- on B.Cu under the U4 pin row; U4.2 GND via between the pin rows + a 2nd via below the pad
# (X-09, CC1 0.2 mm lower), R13.2 / R14.2 GND via to the B plane. C20 (EN RC) moved east of J2 (HW-079): its old
# spot between the J2 / J3 rows had no GND path on either layer (closed by +3V3_ESP, the J2 pins and the lanes).
DP_, DM_ = "/ESP32 (assembled)/USB_D+", "/ESP32 (assembled)/USB_D-"
R02_ROUTES += [
    (DP_, F, 0, [(80.8, 17.95), (80.55, 17.7)]),
    (DP_, B, 0, [(80.55, 17.7), (81.15, 18.3), (81.15, 19.6), (80.95, 19.8), (79.85, 19.8)]),
    (DP_, F, 0, [(79.85, 19.8), (79.75, 19.9), (79.75, 20.2), "U4.3"]),
    (DM_, F, 0, [(80.95, 19.0), (80.45, 19.0)]),
    (DM_, B, 0, [(80.45, 19.0), (78.05, 19.0), (77.35, 19.7), (77.35, 19.8)]),
    (DM_, F, 0, [(77.35, 19.8), (77.45, 19.9), (77.45, 20.2), "U4.1"]),
    ("GND", F, 0, [(78.6, 19.75), "U4.2"]),
    ("GND", F, 0, [(79.0, 23.65), "R13.2"]),
]
GND_ESC_SKIP = {("R13", "2"), ("U4", "2"), ("C20", "2")}   # HW-079: tied by fixed copper (R14.2); HW-093: J6 A1/B12 no longer tied to the SH tab
R02_VIAS = [("GND", 74.2 + DXR, 16.8, 0.6, 0.3), ("Net-(J6-CC2)", 81.2, 16.95, 0.6, 0.3),
            ("Net-(J6-CC2)", 77.35, 24.35, 0.6, 0.3), ("+3V3", 48.65, 7.268, 0.6, 0.3), ("+3V3", 64.0, 33.926, 0.6, 0.3),
            (DP_, 80.55, 17.7, 0.6, 0.3), (DP_, 79.85, 19.8, 0.6, 0.3), (DM_, 80.45, 19.0, 0.6, 0.3), (DM_, 77.35, 19.8, 0.6, 0.3),
            ("GND", 78.6, 19.75, 0.6, 0.3), ("GND", 78.6, 21.6, 0.6, 0.3), ("GND", 79.0, 23.65, 0.6, 0.3)] + \
           [("GND", U3X, U3Y, 0.6, 0.3)]          # U3 EPAD thermal via (centre pad; F pour around the module)
# RF-04 via fence candidates (kept only where a GND via fits)
# HW-060 (HW058-01): B.Cu signal-free areas (solid GND): U6 body + RF line to J7, U3 centre. NOT enforced yet
# (NO_B_SIGNAL_ENFORCE = False): with the approved HW-056 placement the only north-south channel between the SuperMini
# antenna keep-out (J2) and U6 is ~2.8 mm wide, so the U3 / U6 nets cannot be routed without B.Cu under U6 / U3
# (HW-060 per-net reroute attempts all failed). Needs a placement change (see the HW-060 report / README).
NO_B_SIGNAL_ENFORCE = os.environ.get("NOB_ENFORCE", "1") == "1"     # HW-061: enforced with the 4 mm wider board (user); env 0 = diagnostic only
NO_B_SIGNAL = [# HW-061 option 3 (user): U6 module outline (F.Fab 9.8 x 10.2) + 0.25 mm, and the whole RF line / J7 strip
               # incl. its GND via fence (RFY +-1.5) inside the ring; the old box (U6 - 6.2 .. W - 2.3, U6 +-5.6) blocked
               # the only north-south lane between the U3 pocket and the board south half
               (PLACE["U6"][0] - 5.15, PLACE["U6"][1] - 5.35, PLACE["U6"][0] + 5.15, PLACE["U6"][1] + 5.35),
               (PLACE["U6"][0] + 5.15, RFY - 1.85, W - 2.3, RFY + 1.85),
               # U3: centre under the module (EPAD area) + antenna side; the outer pad band stays usable for short
               # escape hops of the edge pins (the J2 socket channel leaves no other exit) - HW-060 deviation
               # HW-061 option A (user): antenna side + EPAD / GND pad field + right pad column stay B-signal-free;
               # a 2 mm band under the left and bottom pad rows is left open for short B.Cu fan-out hops
               (U3X - 6.75, 5.4, U3X + 6.75, 8.2),              # top: GND pad row next to the antenna
               # HW-061 option (1) (manager): band under the bottom pad row widened to ~3 mm - the centre box now
               # ends at the EPAD field edge (U3Y + 2.7 = EPAD pad bottom 13.7 mm); EPAD field + antenna side clean
               (U3X - 4.75, 8.2, U3X + 6.75, U3Y + 2.7)]        # centre EPAD field + right pad column
RF_FENCE = [(x + DXR, RFY + s * 1.5) for x in (76.6, 77.9, 79.2, 80.5, 82.2) for s in (-1, 1)]
# R02 router: nets in priority order (USB pair first, then the U3 / J2 channel nets, then the rest)
R02_ORDER = ["+3V3", E_ + "ESP_D-", E_ + "ESP_D+", E_ + "ESP_EN", "Net-(U3-IO2)", "Net-(U3-IO8)", E_ + "ESP_BOOT",
             "Net-(U6-ON{slash}~{OFF})", "Net-(R21-Pad2)", M_ + "GPS_RX", M_ + "GPS_TX", "Net-(U6-1PPS)",
             M_ + "ESP_RX", M_ + "ESP_TX2", M_ + "ESP_RX2", M_ + "ESP_TX",
             E_ + "USB_ESD_D-", E_ + "USB_ESD_D+", E_ + "USB_D-", E_ + "USB_D+", "VBUS", "/Power/VBUS_D",
             "Net-(U3-TXD0{slash}IO21)", "Net-(U3-RXD0{slash}IO20)"]
R02_REFS = {"U3", "U4", "U5", "U6", "J6", "J7", "D7", "D8", "SW1", "SW2", "L2", "TP10", "TP11", "C11", "C12",
            "R2"} | {"C%d" % i for i in range(18, 28)} | {"R%d" % i for i in range(9, 23)} | {
            "R%d" % i for i in range(25, 34)} | {"FB1"}                      # R03: REQ-21 isolation parts
FULL_CONNECT |= R02_REFS | {"J2"}


def edge_ok(xs, ys, m=0.3):
    """inside the rounded board outline with m mm edge clearance (numpy grids)"""
    x0, x1, y0, y1 = XL + m, W - m, m, H - m
    inside = (xs >= x0) & (xs <= x1) & (ys >= y0) & (ys <= y1)
    r = RC - m
    for cx_, cy_ in ((XL + RC, RC), (W - RC, RC), (XL + RC, H - RC), (W - RC, H - RC)):
        corner = (np.abs(xs - cx_) <= RC) & (np.abs(ys - cy_) <= RC) & \
                 (((xs < XL + RC) | (xs > W - RC)) & ((ys < RC) | (ys > H - RC)))
        inside &= ~(corner & ((xs - cx_) ** 2 + (ys - cy_) ** 2 > r * r))
    return inside


# HW-055: long nets from the top cluster to the new bottom strip (OLED I2C, RESET / BOOT buttons) prefer B.Cu so the
# F.Cu fan-out of U3 / U4 / J6 / U6 stays free
CRIT_NETS = [E_ + "ESP_D-", E_ + "ESP_D+", E_ + "USB_ESD_D-", E_ + "USB_ESD_D+", E_ + "USB_D-", E_ + "USB_D+",
             "VBUS", "/Power/VBUS_D"]          # HW-061: hand / grid-router nets in the hybrid flow (LAY-14)
LONG_NETS = {E_ + "ESP_EN", E_ + "ESP_BOOT"}
LONG_LC = {F: 1.0, B: 1.4}       # HW-061 (user): both layers used freely (router default costs)
NET_LC = {F: 1.0, B: 1.4}
NTRY = 14
ROUTE_BUDGET = 20 * 60.0      # HW-055: hard wall-clock cap for route_r02 (s); the best attempt so far is kept


def _snapshot(rt):
    """router copper (all nets except GND escapes) as plain data"""
    out = []
    for code, its in rt.items.items():
        for it in its:
            if it.GetClass() == "PCB_VIA":
                out.append(("via", it.GetNetname(), it.GetPosition().x, it.GetPosition().y, it.GetWidth(F), it.GetDrillValue()))
            else:
                out.append(("trk", it.GetNetname(), it.GetLayer(), it.GetStart().x, it.GetStart().y, it.GetEnd().x,
                            it.GetEnd().y, it.GetWidth()))
    return out


def _restore(board, snap, net):
    for s in snap:
        if s[0] == "via":
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(VECTOR2I(s[2], s[3])); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(F, B)
            v.SetWidth(s[4]); v.SetDrill(s[5]); v.SetNet(net(s[1]))
            board.Add(v)
        else:
            tr = pcbnew.PCB_TRACK(board)
            tr.SetStart(VECTOR2I(s[3], s[4])); tr.SetEnd(VECTOR2I(s[5], s[6])); tr.SetWidth(s[7]); tr.SetLayer(s[2])
            tr.SetNet(net(s[1]))
            board.Add(tr)


def route_r02(board, fps, net, only=None):
    import router as R
    rt = R.Router(board, XL, 0.0, W, H, OX, OY, edge=edge_ok)
    t_end = time.time() + ROUTE_BUDGET
    rt.deadline = t_end
    # RF-03: solid GND under the GCPW line, no other copper under / next to it on B.Cu
    rt.forbid_rect(B, 75.0 + DXR, RFY - 0.7, 84.0 + DXR, RFY + 0.7)
    # HW-061: NO_B_SIGNAL boxes are NOT forbidden here (phase 1 routes freely); enforce_no_b() rips and re-routes
    gnd = net("GND")
    gcode = gnd.GetNetCode()
    vok = rt._via_ok(gcode)
    fence = 0
    for x, y in RF_FENCE:
        i, j = rt.ij(x, y)
        if vok[i, j]:
            rt.add_via(gcode, gnd, x, y, soft=False)
            vok = rt._via_ok(gcode)
            fence += 1
    log = []
    # --- GND: every SMD GND pad of an R02 part gets its own via (B.Cu pour), escape <= 3 mm on the pad layer
    for ref in sorted(R02_REFS):
        fp = fps.get(ref)
        if not fp:
            continue
        for p in fp.Pads():
            if p.GetNetCode() != gcode or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            if ref == "U3" or (ref, p.GetNumber()) in GND_ESC_SKIP:
                continue                                    # U3: EPAD vias + F.Cu pour under the module (HW-055:
                #                                             edge pads 11/14/51/52 tied by fixed tracks, R02_ROUTES)
            x, y = bxy(p.GetPosition())
            src = {l: np.zeros_like(rt.drill) for l in R.LAYERS}
            dst = {l: np.zeros_like(rt.drill) for l in R.LAYERS}
            i, j = rt.ij(x, y)
            src[F][i, j] = True
            w = cw("GND")
            bl = rt._blocked(gcode, w)
            vok = rt._via_ok(gcode)
            n = int(1.6 / R.G)
            sl = (slice(max(0, i - n), i + n + 1), slice(max(0, j - n), j + n + 1))
            dst[F][sl] = vok[sl] & ~bl[F][sl] & ~bl[B][sl]
            dst[F][i, j] = False
            path = rt.route(gcode, src, dst, w, window=4.0, layer_cost={F: 1.0, B: 50.0}, via_cost=1e6)
            if not path:
                log.append("GND escape FAILED %s.%s" % (ref, p.GetNumber()))
                continue
            rt.commit(gcode, path, w, gnd, start_xy=(x, y), soft=False)
            ex, ey = rt.cx(path[-1][2]), rt.cy(path[-1][1])
            rt.add_via(gcode, gnd, ex, ey, soft=False)
    todo = route_open_nets(board, fps, net, rt, log, t_end, only=only, fence=fence, prune=not NO_B_SIGNAL_ENFORCE)
    return rt, todo


def route_open_nets(board, fps, net, rt, log, t_end, only=None, fence=0, prune=True):
    """HW-060: connect every pad-bearing component of the router nets (all nets touched by an R02 part, or `only`);
    rip-up / re-route of the router's own copper, keeps the best attempt, then prunes dangling pieces."""
    import router as R
    gcode = net("GND").GetNetCode()
    padnets = {}
    for ref, fp in fps.items():
        if ref in _PARKED:
            continue                    # HW-052: parked parts (OLED J8/R23/R24/C28/C29) sit off-board, not routed yet
        for p in fp.Pads():
            if p.GetNetCode() > 0:
                padnets.setdefault(p.GetNetname(), []).append((ref, p))
    touched = {n for n, lst in padnets.items() if any(r in R02_REFS for r, _ in lst)}
    todo = [n for n in R02_ORDER if n in touched] + sorted(
        n for n in touched if n not in R02_ORDER and n not in ("GND", "CHASSIS_GND", RF_IN, RF_ANT))
    if only is not None:
        todo = [n for n in todo if n in only] + [n for n in only if n not in todo and n in padnets]
    order = list(todo)
    gcode0 = net("GND").GetNetCode()
    best = None
    for attempt_all in range(NTRY):
        log = [l_ for l_ in log if l_.startswith("GND escape")]
        from collections import deque
        queue = deque(order)
        ripped = {}
        steps = 0
        passes = 0
        while queue and steps < 600 and time.time() < t_end:
            steps += 1
            nm = queue.popleft()
            ni = net(nm)
            code = ni.GetNetCode()
            w = cw(nm)
            for attempt in range(60):
                lab, n = rt.components(code)
                comp = {}
                for ref, p in padnets[nm]:
                    x, y = bxy(p.GetPosition())
                    i, j = rt.ij(x, y)
                    k = 0
                    for l in R.LAYERS:
                        if p.IsOnLayer(l) and lab[l][i, j]:
                            k = lab[l][i, j]
                    comp.setdefault(k, []).append((ref, p))
                if len(comp) <= 1:
                    break
                keys = sorted(comp, key=lambda k: (len(comp[k]), k))
                k0 = keys[0]
                if not k0:
                    log.append("%s: pad without raster cell %s" % (nm, comp[k0]))
                    break
                src = {l: lab[l] == k0 for l in R.LAYERS}
                keep = set(k for k in comp if k and k != k0)
                dst = {l: np.isin(lab[l], list(keep)) for l in R.LAYERS}
                lc = LONG_LC if nm in LONG_NETS else NET_LC
                path = rt.route(code, src, dst, w, window=14.0, layer_cost=lc) or                     rt.route(code, src, dst, w, window=40.0, layer_cost=lc)
                if not path:
                    # rip-up and re-route: cross other router nets at a cost, remove them, route this one, requeue them
                    path = rt.route(code, src, dst, w, window=40.0, soft=True, layer_cost=lc)
                    victims = rt.soft_nets_on(path, code, w) if path else set()
                    victims = {v for v in victims if ripped.get(v, 0) < 4}
                    if not path or not victims:
                        log.append("%s: FAILED from %s to %s" % (nm, ["%s.%s" % (r, q.GetNumber()) for r, q in comp[k0]],
                                                                  ["%s.%s" % (r, q.GetNumber()) for k in keep for r, q in comp[k]][:8]))
                        break
                    names = {board.FindNet(v).GetNetname() if False else None for v in victims}
                    vnames = [nn for nn in padnets if net(nn).GetNetCode() in victims]
                    for v in victims:
                        ripped[v] = ripped.get(v, 0) + 1
                    rt.rip(victims)
                    for vn in vnames:
                        if vn not in queue:
                            queue.append(vn)
                        if vn not in todo:
                            todo.append(vn)              # HW-061: a ripped victim must be connected again
                    path = rt.route(code, src, dst, w, window=40.0, layer_cost=lc)
                    if not path:
                        log.append("%s: FAILED after rip-up of %s" % (nm, vnames))
                        break
                sxy = exy = None
                for (ref, p) in padnets[nm]:
                    if p.IsOnLayer(path[0][0]) and p.GetEffectiveShape(path[0][0]).Collide(
                            rt.V(rt.cx(path[0][2]), rt.cy(path[0][1])), 0):
                        sxy = bxy(p.GetPosition())
                    if p.IsOnLayer(path[-1][0]) and p.GetEffectiveShape(path[-1][0]).Collide(
                            rt.V(rt.cx(path[-1][2]), rt.cy(path[-1][1])), 0):
                        exy = bxy(p.GetPosition())
                rt.commit(code, path, w, ni, start_xy=sxy, end_xy=exy)
            else:
                log.append("%s: still open after 60 attempts (%d groups)" % (nm, len(comp)))
            if not queue and passes < 3:
                passes += 1
                ripped = {}
                for nn in todo:
                    c_ = net(nn).GetNetCode()
                    lab_, _ = rt.components(c_)
                    ks_ = set()
                    for ref, p in padnets[nn]:
                        x, y = bxy(p.GetPosition())
                        i, j = rt.ij(x, y)
                        ks_.add(max(int(lab_[l][i, j]) for l in R.LAYERS if p.IsOnLayer(l)))
                    if len(ks_) > 1:
                        queue.append(nn)
                if queue:
                    log.append("pass %d: retry %s" % (passes, list(queue)))
        # final check
        for nm in todo:
            code = net(nm).GetNetCode()
            lab, n = rt.components(code)
            ks = set()
            for ref, p in padnets[nm]:
                x, y = bxy(p.GetPosition())
                i, j = rt.ij(x, y)
                ks.add(max(int(lab[l][i, j]) for l in R.LAYERS if p.IsOnLayer(l)))
            if len(ks) > 1:
                log.append("OPEN %s (%d groups)" % (nm, len(ks)))

        open_ = [l_.split(" ", 1)[1].rsplit(" (", 1)[0] for l_ in log if l_.startswith("OPEN ")]
        print("routing try %d: %d open %s" % (attempt_all + 1, len(open_), open_))
        if best is None or len(open_) < best[0]:
            best = (len(open_), _snapshot(rt), list(log), attempt_all + 1)
        if not open_:
            break
        if time.time() >= t_end:
            print("routing: time budget used up after try %d" % (attempt_all + 1))
            break
        if attempt_all < NTRY - 1:
            if only is None:
                rt.rip(set(rt.items) - {gcode0})
            else:                                        # HW-061 phase 2: keep the rest of the board
                rt.rip({net(n_).GetNetCode() for n_ in todo} - {gcode0})
            order = open_ + [n_ for n_ in order if n_ not in open_]
    if best is not None and best[0] < len(open_):
        # HW-055: the rip-up attempts do not converge monotonically -> restore the best attempt
        rt.rip(set(rt.items) - {gcode0})          # _snapshot holds every router item, so all are restored
        _restore(board, best[1], net)
        log = best[2]
        print("routing: restored try %d (%d open)" % (best[3], best[0]))
    print("RF fence vias:", fence)
    print("router:", "; ".join(log) or "all nets connected")
    if prune:
        prune_dangling(board, {net(n_).GetNetCode() for n_ in todo})
    return todo


def prune_dangling(board, codes):
    """Clean the router / fan-out copper of the given nets (HW-055 rewrite). A track end that touches nothing of its own
    net is pulled back to the last point where the track still overlaps own-net copper (a T-junction into the middle
    of a fan-out stub keeps the stub, cut at the junction); a track that touches own copper only at its other end is
    removed; a via that touches fewer than two own-net items (or only items on one layer) is removed. The old
    version deleted whole fan-out stubs when the router had joined them mid-length (HW-052 opens: VBUS, USB_D+/-,
    CC1, +3V3)."""
    removed = shortened = vias_out = 0

    def touches(item, layer, pt, others):
        for o in others:
            if o is item:
                continue
            if o.GetClass() == "PCB_VIA" or (o.GetClass() == "PAD" and o.IsOnLayer(layer)) or \
                    (o.GetClass() not in ("PCB_VIA", "PAD") and o.GetLayer() == layer):
                if o.GetEffectiveShape(layer).Collide(pt, 0):
                    return True
        return False

    for _ in range(40):
        changed = False
        per = {}
        for t_ in board.GetTracks():
            if t_.GetNetCode() in codes:
                per.setdefault(t_.GetNetCode(), []).append(t_)
        for fp in board.GetFootprints():
            for p in fp.Pads():
                if p.GetNetCode() in codes:
                    per.setdefault(p.GetNetCode(), []).append(p)
        for code, items in per.items():
            for t_ in [i for i in items if i.GetClass() in ("PCB_TRACK", "PCB_ARC")]:
                if t_.GetClass() == "PCB_ARC":
                    continue
                lay = t_.GetLayer()
                a, b = t_.GetStart(), t_.GetEnd()
                ta, tb = touches(t_, lay, a, items), touches(t_, lay, b, items)
                if ta and tb:
                    continue
                if not ta and not tb:
                    board.Remove(t_); items.remove(t_); removed += 1; changed = True
                    continue
                free, fixed = (a, b) if not ta else (b, a)
                L = (fixed - free).EuclideanNorm()
                n = max(2, int(ToMM(L) / 0.02))
                cut = None
                for k in range(1, n):
                    q = VECTOR2I(int(free.x + (fixed.x - free.x) * k / n), int(free.y + (fixed.y - free.y) * k / n))
                    if touches(t_, lay, q, items):
                        cut = q
                        break
                if cut is None or (fixed - cut).EuclideanNorm() < t_.GetWidth() + FromMM(0.05):
                    board.Remove(t_); items.remove(t_); removed += 1; changed = True
                    continue
                if free == a:
                    t_.SetStart(cut)
                else:
                    t_.SetEnd(cut)
                shortened += 1
                changed = True
            for v in [i for i in items if i.GetClass() == "PCB_VIA"]:
                hits = {}
                for o in items:
                    if o is v:
                        continue
                    for l in (F, B):
                        on = (o.GetClass() == "PAD" and o.IsOnLayer(l)) or \
                             (o.GetClass() == "PCB_VIA") or (o.GetClass() not in ("PAD", "PCB_VIA") and o.GetLayer() == l)
                        if on and o.GetEffectiveShape(l).Collide(v.GetEffectiveShape(l), 0):
                            hits.setdefault(l, 0)
                            hits[l] += 1
                n_items = sum(hits.values())
                if len(hits) < 2 and n_items < 2:
                    board.Remove(v); items.remove(v); vias_out += 1; changed = True
        if not changed:
            break
    print("prune: %d pieces removed, %d shortened, %d vias removed" % (removed, shortened, vias_out))


def drop_dangling_gnd_vias(board):
    """HW-055 (after the zone fill): remove GND vias that are not tied on both layers (inside the GND fill or touching
    a GND track / pad on that layer); DRC via_dangling otherwise."""
    gnd = board.GetNetInfo().GetNetItem("GND").GetNetCode()
    zf = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetCode() == gnd]
    items = [t for t in board.GetTracks() if t.GetNetCode() == gnd and t.GetClass() != "PCB_VIA"]
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetCode() == gnd]
    out = 0
    for v in [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetCode() == gnd]:
        ok = 0
        for l in (F, B):
            sh = v.GetEffectiveShape(l)
            if any(z.IsOnLayer(l) and z.GetFilledPolysList(l).Contains(v.GetPosition()) for z in zf) or \
                    any(t.GetLayer() == l and t.GetEffectiveShape(l).Collide(sh, 0) for t in items) or \
                    any(p.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(sh, 0) for p in pads):
                ok += 1
        if ok < 2:
            board.Remove(v)
            out += 1
    print("dangling GND vias removed:", out)
    return out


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
        z.SetLocalClearance(FromMM(0.2)); z.SetMinThickness(FromMM(0.5))          # X-09: no necks < 0.5 mm
        # HW-060 (HW058-03): 0.2 mm = the GCPW gap of the RF line (was 0.25 -> 52.6..54.7 ohm)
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
    g = RING_RIGHT_GAPS
    # HW-093 (user): J6 shell on CHASSIS_GND -> the ring runs on through the former J6 gap g[0] (F.Cu + B.Cu, open mask)
    segs = [((L + r, c), (u0, c)), ((RING_GAP[1], c), (W - r, c)), ((W - c, r), (W - c, g[0][0])),
            ((W - c, g[0][0]), (W - c, g[0][1])), ((W - c, g[0][1]), (W - c, g[1][0])), ((W - c, g[1][1]), (W - c, H - r)),
            ((W - r, H - c), (L + r, H - c)), ((L + c, H - r), (L + c, n1)), ((L + c, n0), (L + c, r))]
    # B.Cu (R02): the gaps over U3 and at J7 are F-only (SMD); only the J6 shell tabs (THT) cut both layers, so the
    # B.Cu ring keeps every F.Cu piece tied to the rest through the stitching vias
    # HW-056: B.Cu also gapped along the U3 antenna keep-out
    segs_b = [((L + r, c), (u0, c)), ((RING_GAP[1], c), (W - r, c)), ((W - c, r), (W - c, g[0][0])),
              ((W - c, g[0][0]), (W - c, g[0][1])), ((W - c, g[0][1]), (W - c, H - r)),
              ((W - r, H - c), (L + r, H - c)), ((L + c, H - r), (L + c, n1)), ((L + c, n0), (L + c, r))]
    kx0 = kx1 = None
    arcs = [((L + c, r), (L + r - m, r - m), (L + r, c)), ((W - r, c), (W - r + m, r - m), (W - c, r)),
            ((W - c, H - r), (W - r + m, H - r + m), (W - r, H - c)),
            ((L + r, H - c), (L + r - m, H - r + m), (L + c, H - r))]
    for layer, mask in ((F, pcbnew.F_Mask), (B, pcbnew.B_Mask)):
        add_track(board, ch, layer, 0.6, (u0, c), (RING_GAP[0], c))          # HW-033 USB-end neck (R02: ends at U3)
        gshape(board, mask, 0.6, (u0, c), (RING_GAP[0], c))
        add_track(board, ch, layer, 0.9, (nc, n0), (nc, n1))               # shares the full-width ring end points
        # HW-057 (user): ring continues under J6 as a 0.6 mm neck 0.2 mm outboard of the ring centre line (>= 0.65 mm
        # to the J6 front shell tabs, 0.55 mm to the edge), solder-mask covered (J6 silk crosses it)
        # (HW-060 B.Cu-only 0.6 mm neck under J6 removed in HW-093: full ring on both layers)
        gshape(board, mask, 0.9, (nc, n0), (nc, n1))
        for a, b in (segs if layer == F else segs_b):
            add_track(board, ch, layer, w, a, b)
            gshape(board, mask, w, a, b)
        for a, mm, b in arcs:
            add_arc(board, ch, layer, w, a, mm, b)
            gshape(board, mask, w, a, mid=mm, end=b)
    add_via(board, ch, RING_GAP[0], c, 0.6, 0.3)                          # R02: neck end (no dangling copper)
    # stitching vias every ~3.0 mm along the straight runs, clear of the M3 holes and the antenna gap
    holes = [PLACE[h][:2] for h in ("H1", "H2", "H3", "H4")]
    placed = []
    for a, b in segs:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(round(L / 3.0)))
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n
            y = a[1] + (b[1] - a[1]) * i / n
            gap_end = (i in (0, n)) and ((abs(x - (W - c)) < 0.01 and any(abs(y - e_) < 0.01 for e_ in
                                                                    sum(RING_RIGHT_GAPS, ())))
                                         or (abs(x - RING_GAP[1]) < 0.01 and y < 2))
            if min(math.hypot(x - hx, y - hy) for hx, hy in holes) < 4.3 and not gap_end:
                continue
            if x < XL + 2 and RING_NECK_Y[0] - 1.0 < y < RING_NECK_Y[1] + 1.0:
                continue                                              # no 1.3 mm vias on/near the neck
            if y < 2 and RING_USB[0] - 1.0 < x < RING_GAP[1] - 0.1:
                continue                                              # neither on the USB-end neck nor over U3
            if any(math.hypot(x - px, y - py) < 2.0 for px, py in placed):
                continue
            add_via(board, ch, x, y, 1.3, 0.8)
            placed.append((x, y))
    return kx0, kx1


def pours(board, net):
    g = net("GND")
    e = 2.3                                                           # 0.5 mm gap to the ring inner edge
    # R02 HW-051: the pour reaches up into the ring gap to tie the U3 top-row GND pads (0.4 mm from the edge)
    rect = [(XL + e, e), (W - e, e), (W - e, H - e), (XL + e, H - e)]   # HW-056: U3 pads clear of the edge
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

    ru = poly_zone(board, [(RING_USB[0] + 0.9, 0.85), (RING_GAP[0] - 0.9, 0.85), (RING_GAP[0] - 0.9, 1.25),
                           (RING_USB[0] + 0.9, 1.25)], [F, B], rule=True)
    ru.SetDoNotAllowZoneFills(False); ru.SetDoNotAllowVias(False); ru.SetZoneName("RING_NECK_USB")
    # HW-093: J6 shell on CHASSIS_GND. DRC-only area of the 0.5 mm B.Cu shell-tab link; no GND fill on F.Cu under the
    # metal shell (shell on CHASSIS, only solder mask between) - R6 stays the only GND-CHASSIS bond
    sn = poly_zone(board, [(J6X - 3.9, J6Y - 3.5), (J6X - 3.3, J6Y - 3.5), (J6X - 3.3, J6Y + 3.5), (J6X - 3.9, J6Y + 3.5)],
                   [B], rule=True)
    sn.SetDoNotAllowZoneFills(False); sn.SetDoNotAllowVias(False); sn.SetZoneName("J6_SHELL_NECK")
    sg = poly_zone(board, [(J6X - 3.7, J6Y - 4.52), (J6X + 3.7, J6Y - 4.52), (J6X + 3.7, J6Y + 4.52), (J6X - 3.7, J6Y + 4.52)],
                   [F], rule=True)
    sg.SetDoNotAllowVias(False); sg.SetZoneName("J6_SHELL_NO_GND")
    cn = poly_zone(board, [(J6X - 5.35, J6Y + 1.05), (J6X - 3.45, J6Y + 1.05), (J6X - 3.45, J6Y + 2.0),
                           (J6X - 5.35, J6Y + 2.0)], [F], rule=True)
    cn.SetDoNotAllowTracks(False); cn.SetDoNotAllowVias(False); cn.SetDoNotAllowPads(False)
    cn.SetDoNotAllowFootprints(False); cn.SetDoNotAllowZoneFills(False); cn.SetZoneName("CC1_NECK")    # HW-061 DRC-only
    gx0, gy0, gx1, gy1 = J2_GAP_NECK                                                    # R03 HW-079 DRC-only
    gn = poly_zone(board, [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)], [F], rule=True)
    gn.SetDoNotAllowTracks(False); gn.SetDoNotAllowVias(False); gn.SetDoNotAllowPads(False)
    gn.SetDoNotAllowFootprints(False); gn.SetDoNotAllowZoneFills(False); gn.SetZoneName("J2_GAP_NECK")
    # HW-036 / PCB3-04: no GND fill in the 1 mm2 via-less pocket below J4.3 / J4.4 (above the ESP_RX lane)
    if not ROUTE:                       # HW-061: with routing the areas are added by enforce_no_b (phase 2)
        add_no_b_areas(board)
    nf = poly_zone(board, [(23.35, 5.75), (25.05, 5.75), (25.05, 6.95), (23.35, 6.95)], [F], rule=True)
    nf.SetDoNotAllowVias(False); nf.SetZoneName("NOFILL_J4")


def add_no_b_areas(board):
    """HW-060/061: B.Cu signal-free rule areas (no tracks; vias and the GND fill allowed)."""
    for k, (rx0, ry0, rx1, ry1) in enumerate(NO_B_SIGNAL if NO_B_SIGNAL_ENFORCE else []):
        nb = poly_zone(board, [(rx0, ry0), (rx1, ry0), (rx1, ry1), (rx0, ry1)], [B], rule=True)
        nb.SetDoNotAllowTracks(True); nb.SetDoNotAllowVias(False); nb.SetDoNotAllowZoneFills(False)
        nb.SetZoneName("NO_B_SIGNAL_%d" % k)


def enforce_no_b(board, fps, net, rt, todo1, budget):
    """HW-061 phase 2: the router closes the board freely first (phase 1, same Router object, all copper still
    rip-up-able). Every net with B.Cu signal copper reaching into a NO_B_SIGNAL box is ripped completely, the rule
    areas are added (the router reads them as B.Cu blockage) and only those nets are re-routed; other router nets may
    be ripped as victims and are re-routed in the same pass. Finally the dangling-copper prune runs on all nets."""
    if not NO_B_SIGNAL_ENFORCE:
        return []
    skip = {net("GND").GetNetCode(), net("CHASSIS_GND").GetNetCode()}

    def inb(x, y, m):
        return any(bx[0] - m <= x <= bx[2] + m and bx[1] - m <= y <= bx[3] + m for bx in NO_B_SIGNAL)
    kill, nets = [], set()
    for t in board.GetTracks():
        if t.GetClass() != "PCB_TRACK" or t.GetLayer() != B or t.GetNetCode() in skip:
            continue
        (xa, ya), (xb, yb) = bxy(t.GetStart()), bxy(t.GetEnd())
        m = ToMM(t.GetWidth()) / 2 + 0.05
        n = max(2, int(math.hypot(xb - xa, yb - ya) / 0.05))
        if any(inb(xa + (xb - xa) * k / n, ya + (yb - ya) * k / n, m) for k in range(n + 1)):
            kill.append(t.m_Uuid.AsString())
            nets.add(t.GetNetname())
    codes = {net(n_).GetNetCode() for n_ in nets}
    own = {it.m_Uuid.AsString() for c in codes for it in rt.items.get(c, [])}
    fixed = [t for t in board.GetTracks() if t.m_Uuid.AsString() in kill and t.m_Uuid.AsString() not in own]
    for t in fixed:                                  # generator fixed tracks in a box (none expected)
        board.Delete(t)
    print("enforce_no_b: %d B.Cu tracks in the boxes (%d fixed), nets %s" % (len(kill), len(fixed), sorted(nets)))
    add_no_b_areas(board)
    for rx0, ry0, rx1, ry1 in NO_B_SIGNAL:
        rt.forbid_rect(B, rx0, ry0, rx1, ry1)
    rt.rip(codes)                                    # removes their router copper and re-rasterises (rule areas too)
    t_end = time.time() + budget
    rt.deadline = t_end
    todo2 = route_open_nets(board, fps, net, rt, [], t_end, only=sorted(nets), prune=False) if nets else []
    prune_dangling(board, {net(n_).GetNetCode() for n_ in set(todo1) | set(todo2)})
    return todo2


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
    tb.SetTitle("GPS Modul - AselGate APRS iGate (ASELGATE-4021)"); tb.SetRevision("R03"); tb.SetDate(DATE)
    tb.SetCompany("TA2DOU - Dogu")


def keep_sch_setup(d):
    """HW-068: the schematic section must keep the SCH-14 drawing sheet and the sheet list. It was lost once (3212b58)
    when the backup itself came from a .kicad_pro saved without it; then the KiCad default title block was used.
    Set the drawing sheet and rebuild top_level_sheets / sheets from the root schematic if they are missing."""
    sch = d.setdefault("schematic", {})
    if not sch.get("page_layout_descr_file"):
        sch["page_layout_descr_file"] = "hfa-title-block.kicad_wks"
    sch.setdefault("drawing", {"default_text_size": 50.0})
    if sch.get("top_level_sheets") and d.get("sheets"):
        return
    root = os.path.join(HW, PRJ + ".kicad_sch")
    with open(root, encoding="utf8") as fh:
        txt = fh.read()
    root_uuid = re.search(r'^\t\(uuid "([^"]+)"\)', txt, re.M).group(1)
    subs = re.findall(r'^\t\(sheet\n.*?^\t\t\(uuid "([^"]+)"\)\n\t\t\(property "Sheetname" "([^"]*)"', txt, re.M | re.S)
    sch["top_level_sheets"] = [{"filename": PRJ + ".kicad_sch", "name": "TOP LEVEL", "uuid": root_uuid}]
    d["sheets"] = [[root_uuid, "Root"]] + [[u, n] for u, n in subs]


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
    keep_sch_setup(d)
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
    # R03 HW-077: text block in the former OLED area (x 52.5): DOU logo, yATOLYE (REQ-22), board code, date, signature
    # R03 HW-086: block 4.5 mm up (logo centre 41.5) above J5, the bottom edge moved up
    ("yAT\u00d6LYE", 52.5, 43.8, 0, 0, False),
    ("ASELGATE-4021-R03", 52.5, 45.8, 0, 0, False), (DATE, 52.5, 47.4, 0, 0, False),
    ("TA2DOU - by Dogu", 52.5, 49.0, 0, 0, False),
    # R03 HW-077 (REQ-21): "REMOVE FOR MODULE" group labels next to each block (not under a plugged module)
    ("REMOVE FOR MODULE", 67.8, 24.25, 0, 0, False), ("ESP: R25-R31", 67.8, 25.75, 0, 0, False),
    # HW-083: GPS list right-aligned (justify 1) in the free strip left of the FB1 / R32 / R33 / R22 refs (4 lines, 1.3 mm pitch)
    # HW-086 (HW084-D1 / HW085 D-1): x 60.65 = the board position of HW-083 (right edge 155.40); line 1 0.02 up
    # (float rounding put lines 1 / 2 at 0.149999 < 0.15 mm silk clearance)
    ("GPS: REMOVE", 60.65, 28.63, 0, 1, False), ("FOR MODULE", 60.65, 29.95, 0, 1, False),
    ("FB1 R32", 60.65, 31.25, 0, 1, False), ("R33", 60.65, 32.55, 0, 1, False),
    ("RADIO DB15", 13.4, 25.0, 90, 0, False),     # J1 label along the J1 body rear (no 0 deg spot left of the module)
    # LAY-06 / X-11 test group (R03 HW-086, REQ-25: one group), net label centred below each pad
    *[(lb, PLACE[tp][0], TPG_Y + 1.9, 0, 0, False) for tp, lb in
      (("TP1", "VIN"), ("TP2", "3V3"), ("TP3", "GND"), ("TP10", "TX0"), ("TP11", "RX0"))],
    ("R20 only w/o ESP32", 50.0, 22.4, 0, 0, False),        # HW-055: one line inside the J2 module silk
    ("RST", 66.9, 52.1, 0, 0, False), ("BOOT", 75.3, 52.1, 0, 0, False),    # R03 (HW-086: 3 mm up): below the buttons
    # J5 pin names (PCB2-01: 1.0 / 0.15 mm) in one row above the pins; GND shifted 0.75 mm right (still over pin 3) and
    # TX 0.15 left for >= 1 mm gaps between the words
    # HW-093: 0.25 mm up -> >= 0.3 mm from the J5 header body (was 0.08)
    ("TX", PLACE["J5"][0] - 0.15, PLACE["J5"][1] - 2.45, 0, 0, False),
    ("RX", PLACE["J5"][0] + 2.54, PLACE["J5"][1] - 2.45, 0, 0, False),
    ("GND", PLACE["J5"][0] + 5.88, PLACE["J5"][1] - 2.45, 0, 0, False),
    # X-08: inverse-contrast LED function labels below each LED (right-aligned to the LED), and the group marking
    # R03 HW-086: LED row along the bottom edge; DEBUG group label on the label line right of PWR
    *[(LEDLBL[d][0], x + 0.75, LEDROW_Y + 2.35, 0, 1, True) for d, x in LEDXS.items()],
    ("DEBUG", LEDXS["D4"] + 2.1, LEDROW_Y + 2.35, 0, -1, True),
]
LOGO_POS = (52.5, 41.5, 0)                 # R03 HW-086: 4.5 mm up (was 46.0)
REF_REPORT = []
# fixed designator spots (X-07), each checked by DRC; all others are placed automatically (above -> below -> left)
REF_FORCE = {# PCB2-02 / P1-07: LED refs above the LED, resistor refs above the resistor
             # HW-036 / PCB3-01: LED ref below its own LED, in one row with (1 mm left of) its own function label, so
             # ref + label sit together under the LED (above = previous LED label; right: no room before the ring)
             **{d: (x + 0.75 - LEDLBL[d][1] - 1.2 - 0.84, LEDROW_Y + LEDLBL[d][2], "below, left of its own label")
                for d, x in LEDXS.items()},
             **{LEDR[d]: (x - 2.8, LEDROW_Y + 0.7875 - 1.29, "above") for d, x in LEDXS.items()},
             # test-point refs above the pads (radio group: in the strip between F1 and the pads); J5 ref above its
             # pin-name row; H3 ref below H3 and J1 ref above the J1 board lock, stacked (no "H3J1" run-together)
             "J5": (PLACE["J5"][0] - 2.19, PLACE["J5"][1] - 0.75, "left, 90 deg (above = pin names, below = board edge)"), "R8": (28.45, 10.05, "above (shifted left)"),
             # buck (HW-033 re-placement): no silk over vias, >= 1 mm between neighbouring refs
             "U1": (24.6, 14.25, "above (shifted left, between R7 and U1)"), "C17": (23.6, 21.95, "below"),
             "C2": (30.6, 14.55, "above (shifted left)"), "L1": (24.24, 23.4, "left (HW-060)"), "C16": (34.0, 13.75, "above (shifted right)"),
             "C15": (36.9, 12.1, "above (raised, staggered against C16)"),
             # C7 / C8 (vertical, stacked): above/below would sit between the two caps, left is the U2 pin row
             "C7": (25.3, 34.2, "below (HW-060)"), "C8": (25.3, 38.6, "below (HW-060)"),
             "H3": (9.25, 8.15, "below (HW-060)"),
             "H1": (13.85, 49.25, "above-right of H1, right of the J1 silk end (HW-086: above = J1 silk / H1 mask)"),
             "J1": (13.4, 31.2, "90 deg along the J1 body rear under RADIO DB15 (HW-086: H1 now below J1)"),
             "F1": (19.85, 41.5, "right (HW-086)"),
             "J3": (42.0, 25.2, "below the J2 outline (HW-060)"),
             "SW1": (63.1, 52.1, "below, left of its RST label (R03)"), "SW2": (71.5, 52.1, "below, left of its BOOT label (R03)"),
             # R03 HW-077: U3 bottom-row isolation 0R at 2.05 mm pitch -> designators 90 deg directly below each part
             **{r: (x, 21.95, "below, 90 deg (2.05 mm pitch)") for r, x in
                (("R31", 67.3), ("R27", 69.35), ("R28", 71.4), ("R29", 73.45), ("R30", 75.5))},
             "D8": (83.5, 24.52, "above, 1.0 mm left (HW-064: clear of the J6 ref)"), "R17": (75.6, 42.75, "below (HW-064)"), "C20": (61.35, 17.3, "below, shifted right (HW-079: clear of the J2 outline and the ESP_RX2 via)"), "R11": (63.07, 15.21, "below, shifted right (HW-079: clear of the C20.2 pad; above = R26 silk)"), "C26": (75.95, 38.35, "left-below (HW-061: above = RF line / fence)"), "C25": (82.54 + DXR, 35.56 + DU6, "below"),
             # R6 (HW-086): right of R6, 90 deg (left = H1 pad, above = J1 lock / H1, below = bottom ring)
             "R6": (15.55, 51.5, "right, 90 deg (HW-086)"),
             # HW-055: R02 parts whose "above" spot is off the board / taken (U3 antenna over the top edge, buttons
             # under the J2/J3 pin legends, J6 at the H4 corner)
             "U3": (80.3, 9.6, "right (R03: below = isolation row R27-R31)"),
             "U4": (81.05, 19.7, "right, 90 deg (R03)"), "U6": (76.0, 26.15, "above, shifted right (R03: clear of the ESP label)"), "R12": (60.4, 8.05, "left, 90 deg, shifted up so it ends at its own part (HW-078: 1.07 mm clear of the R26 ref)"),
             "R26": (60.4, 11.75, "left, 90 deg, shifted down so it starts at its own part (HW-078)"), "R13": (80.9, 23.35, "right, 90 deg (HW-083: own part, >= 1 mm to the R14 ref)"),
             "R14": (80.97, 27.5, "right, 90 deg, shifted down so it starts at its own part (HW-083)"), "D7": (59.6, 36.3, "right of the body, 90 deg (HW-083: clear of the GPS remove label)"), "R21": (64.0, 37.6, "left (R03)"), "C21": (67.4, 38.95, "above (R03)"), "U5": (63.6, 44.1, "below (R03)"),

             "C23": (71.9, 42.9, "below"), "R19": (77.55 + DXR, 30.25 + DU6, "below (above = D8)"),
             "C27": (80.09 + DXR, 28.31 + DU6, "above (HW-060)"), "J6": (81.8 + DXR, 19.2 + DYR, "below")}
# J4 pin legends (footprint rotated 270, PCB2-02): 2.54 mm pitch leaves no 1 mm gap at 0 deg -> 90 deg (X-07), each
# directly below its pin (inside the module outline, over the masked lanes, no via under them), reading upwards and
# ending 0.2 mm below the pad (no room above: CHASSIS ring opening 1.8 mm from the edge)
# HW-093 (user): sockets are fitted - legends start 0.33 mm below the 1x04 socket body (pin line + 1.27), not under it
J4_LEGEND = {n: (PLACE["J4"][0] - 2.54 * i, PLACE["J4"][1] + 1.6) for i, n in enumerate(("VCC", "RX", "TX", "GND"))}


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
                for d in (0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.6, -1.6, 2.0, -2.0, 2.4, -2.4, 2.8, -2.8):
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
    sys.stdout.reconfigure(line_buffering=True)          # HW-055: progress visible in the log while running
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
        # R02 (HW-051): fixed RF line + U3 EPAD vias, then the grid router for everything still open
        for nm, layer, w, pts in [(nm, l, w, [resolve(fps, p) for p in pts]) for nm, l, w, pts in R02_ROUTES]:
            for a, b in zip(pts, pts[1:]):
                add_track(board, net(nm), layer, w or cw(nm), a, b)
        for nm, x, y, d, dr in R02_VIAS:
            add_via(board, net(nm), x, y, d, dr)
        if PRE_FR:
            # HW-061 / LAY-14 hybrid: the grid router places only the GND escapes and the critical nets (USB pair, VBUS);
            # the keep-out rule areas go in, and Freerouting (Specctra DSN / SES) routes the rest afterwards
            rt, todo1 = route_r02(board, fps, net, only=CRIT_NETS)
            prune_dangling(board, {net(n_).GetNetCode() for n_ in todo1})
            add_no_b_areas(board)
        else:
            rt, todo1 = route_r02(board, fps, net)
            enforce_no_b(board, fps, net, rt, todo1, ROUTE_BUDGET)      # HW-061 phase 2 (own 20 min budget)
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
    if ROUTE and not PRE_FR:
        stitch(board)
        # HW-057: Wi-Fi / GNSS coexistence - dense GND stitching between the U3 module / antenna and the U6 / J7 RF part
        stitch(board, step=1.6, box=(U3X - 8.0, U3Y + 6.4, W - 2.6, RFY + 4.0))
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    if ROUTE and not PRE_FR:
        for _ in range(3):
            if not island_vias(board):
                break
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        for _ in range(2):
            if fix_gnd_fragments(board):
                pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        for _ in range(4):
            if not join_gnd_components(board):
                break
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        if drop_dangling_gnd_vias(board):
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out, board)
    fix_project(pro_backup, exclusions(board))
    print("saved", out)


def stitch(board, step=3.5, d=0.6, drill=0.3, box=None):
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
    if box:                                          # HW-057: denser local grid
        xs = [box[0] + k * step for k in range(int((box[2] - box[0]) / step) + 1)]
        ys = [box[1] + k * step for k in range(int((box[3] - box[1]) / step) + 1)]
        for y in ys:
            for x in xs:
                pt = V(x, y)
                if min(math.hypot(x - hx, y - hy) for hx, hy in holes) > 4.3 and \
                        not any(s.Collide(pt, c) for s, c in obst):
                    cands.append((x, y))
        y = H                                        # skip the board-wide grid below
    else:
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


def island_vias(board, d=0.6, drill=0.3):
    """R02 HW-051 (X-09): every GND fill piece on either layer gets at least one via to the other layer (pieces that
    only touch a pad island would otherwise stay unconnected)."""
    gnd = board.GetNetInfo().GetNetItem("GND")
    r = FromMM(d / 2)
    obst = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == gnd.GetNetCode() and not p.GetDrillSize().x:
                for l in (F, B):
                    if p.IsOnLayer(l):
                        obst.append((p.GetEffectiveShape(l), r + FromMM(0.1)))     # no via in a GND SMD pad
                continue
            for l in (F, B):
                if p.IsOnLayer(l):
                    obst.append((p.GetEffectiveShape(l), r + FromMM(0.22)))
            if p.GetDrillSize().x:
                obst.append((p.GetEffectiveHoleShape(), r + FromMM(0.5)))
    for t in board.GetTracks():
        if t.GetNetCode() == gnd.GetNetCode():
            if t.GetClass() == "PCB_VIA":
                obst.append((t.GetEffectiveShape(F), r + FromMM(0.4)))
            continue
        if t.GetClass() == "PCB_VIA":
            obst.append((t.GetEffectiveShape(F), r + FromMM(0.4)))
        else:
            obst.append((t.GetEffectiveShape(t.GetLayer()), r + FromMM(0.22)))
    zf = {l: [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.IsOnLayer(l)]
          for l in (F, B)}
    keep = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    vias = [v.GetPosition() for v in board.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetCode() == gnd.GetNetCode()]
    thts = [p.GetPosition() for fp in board.GetFootprints() for p in fp.Pads()
            if p.GetNetCode() == gnd.GetNetCode() and p.GetDrillSize().x]
    added = 0
    for l, o in ((F, B), (B, F)):
        for z in zf[l]:
            polys = z.GetFilledPolysList(l)
            for k in range(polys.OutlineCount()):
                one = pcbnew.SHAPE_POLY_SET(polys.Outline(k))
                if any(one.Contains(v) for v in vias + thts):
                    continue
                bb = one.BBox()
                step = FromMM(0.1)
                done = False
                y = bb.GetTop() + step
                while y < bb.GetBottom() and not done:
                    x = bb.GetLeft() + step
                    while x < bb.GetRight() and not done:
                        pt = VECTOR2I(int(x), int(y))
                        pr = r + FromMM(0.12)
                        ring = [VECTOR2I(int(x + pr * math.cos(a * math.pi / 4)), int(y + pr * math.sin(a * math.pi / 4)))
                                for a in range(8)]
                        if all(one.Contains(q) for q in ring) and                                 any(all(zz.GetFilledPolysList(o).Contains(q) for q in ring) for zz in zf[o]) and                                 not any(s.Collide(pt, c) for s, c in obst) and                                 not any(kz.Outline().Contains(pt) for kz in keep):
                            v = pcbnew.PCB_VIA(board)
                            v.SetPosition(pt); v.SetLayerPair(F, B); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(drill))
                            v.SetNet(gnd)
                            board.Add(v)
                            vias.append(pt)
                            obst.append((v.GetEffectiveShape(F), r + FromMM(0.4)))
                            added += 1
                            done = True
                        x += step
                    y += step
                if not done:
                    c_ = bb.GetCenter()
                    print("island without via: %s (%.2f, %.2f) %.2f x %.2f mm" % (
                        "F" if l == F else "B", ToMM(c_.x) - OX, ToMM(c_.y) - OY, ToMM(bb.GetWidth()), ToMM(bb.GetHeight())))
    print("island vias:", added)
    return added


def gnd_components(board):
    """HW-055: geometric connectivity of the GND net (fill pieces, tracks, vias, pads) -> list of components, each a
    list of (layer, SHAPE_POLY_SET) fill pieces; the largest component first."""
    g = board.GetNetInfo().GetNetItem("GND").GetNetCode()
    nodes = []
    for z in board.Zones():
        if z.GetIsRuleArea() or z.GetNetCode() != g:
            continue
        for l in (F, B):
            if z.IsOnLayer(l):
                ps = z.GetFilledPolysList(l)
                for k in range(ps.OutlineCount()):
                    nodes.append((l, pcbnew.SHAPE_POLY_SET(ps.Outline(k))))
    items = [(t, {F, B} if t.GetClass() == "PCB_VIA" else {t.GetLayer()}) for t in board.GetTracks()
             if t.GetNetCode() == g]
    items += [(p, {l for l in (F, B) if p.IsOnLayer(l)}) for fp in board.GetFootprints() for p in fp.Pads()
              if p.GetNetCode() == g]
    n0 = len(nodes)
    par = list(range(n0 + len(items)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    bbs = [poly.BBox() for _, poly in nodes]
    for i, (it, ls) in enumerate(items):
        for l in ls:
            sh = it.GetEffectiveShape(l)
            sb = sh.BBox()
            for n, (nl, poly) in enumerate(nodes):
                if nl == l and bbs[n].Intersects(sb) and poly.Collide(sh, 0):
                    par[find(n0 + i)] = find(n)
            for j in range(i):
                it2, ls2 = items[j]
                if l in ls2 and it2.GetEffectiveShape(l).BBox().Intersects(sb) and it2.GetEffectiveShape(l).Collide(sh, 0):
                    par[find(n0 + i)] = find(n0 + j)
    comp = {}
    for n in range(n0 + len(items)):
        comp.setdefault(find(n), []).append(n)
    out = sorted(comp.values(), key=len, reverse=True)
    return [[nodes[n] for n in c if n < n0] for c in out]


def join_gnd_components(board, d=0.6, drill=0.3):
    """HW-055 (X-09): GND copper enclosed by router tracks forms closed islands (own via, but no path to the main
    GND); put one via where an island fill on one layer overlaps the main fill on the other layer."""
    gnd = board.GetNetInfo().GetNetItem("GND")
    comps = gnd_components(board)
    if len(comps) < 2:
        print("GND components: 1")
        return 0
    r = FromMM(d / 2)
    obst = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            for l in (F, B):
                if p.IsOnLayer(l):
                    obst.append((p.GetEffectiveShape(l), r + FromMM(0.22)))
            if p.GetDrillSize().x:
                obst.append((p.GetEffectiveHoleShape(), r + FromMM(0.5)))
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            obst.append((t.GetEffectiveShape(F), r + FromMM(0.4)))
        elif t.GetNetCode() != gnd.GetNetCode():
            obst.append((t.GetEffectiveShape(t.GetLayer()), r + FromMM(0.22)))
    keep = [z for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    keep += [z for fp in board.GetFootprints() for z in fp.Zones() if z.GetIsRuleArea()]
    main = comps[0]
    added = 0
    for c in comps[1:]:
        done = False
        for l, piece in c:
            o = B if l == F else F
            for ml, mpoly in main:
                if ml != o or not mpoly.BBox().Intersects(piece.BBox()) or done:
                    continue
                bb = piece.BBox()
                step = FromMM(0.1)
                y = bb.GetTop() + step
                while y < bb.GetBottom() and not done:
                    x = bb.GetLeft() + step
                    while x < bb.GetRight() and not done:
                        pt = VECTOR2I(int(x), int(y))
                        pr = r + FromMM(0.12)
                        ring = [VECTOR2I(int(x + pr * math.cos(a * math.pi / 4)), int(y + pr * math.sin(a * math.pi / 4)))
                                for a in range(8)]
                        if all(piece.Contains(q) for q in ring) and all(mpoly.Contains(q) for q in ring) and \
                                not any(s.Collide(pt, cl) for s, cl in obst) and \
                                not any(kz.Outline().Contains(pt) for kz in keep):
                            v = pcbnew.PCB_VIA(board)
                            v.SetPosition(pt); v.SetLayerPair(F, B); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(drill))
                            v.SetNet(gnd)
                            board.Add(v)
                            obst.append((v.GetEffectiveShape(F), r + FromMM(0.4)))
                            added += 1
                            done = True
                        x += step
                    y += step
        if not done:
            bb = c[0][1].BBox() if c else None
            print("GND component not joined:", "(%.2f, %.2f)" % (ToMM(bb.GetCenter().x) - OX, ToMM(bb.GetCenter().y) - OY)
                  if bb else "(no fill)")
    print("GND components: %d, join vias: %d" % (len(comps), added))
    return added


def fix_gnd_fragments(b):
    """HW-060 (X-09): every GND pour piece tied by >= 2 vias / THT GND pads; pad-less single-via pieces lose the via
    (the zone filler then drops them), pieces with GND pads get a second via where the other layer is filled."""
    g = b.GetNetInfo().GetNetItem("GND")
    gc = g.GetNetCode()
    vias = [(t.GetX(), t.GetY(), t) for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetCode() == gc]
    tht = [(p.GetX(), p.GetY()) for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode() == gc and p.GetDrillSizeX() > 0]
    smd = {l: [(p.GetX(), p.GetY()) for f in b.GetFootprints() for p in f.Pads()
               if p.GetNetCode() == gc and p.GetDrillSizeX() == 0 and p.IsOnLayer(l)] for l in (F, B)}
    zones = {l: [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetCode() == gc and z.IsOnLayer(l)] for l in (F, B)}
    removed, added, lone = 0, 0, []
    kill = []
    for l in (F, B):
        o = B if l == F else F
        for z in zones[l]:
            ps = z.GetFilledPolysList(l)
            for k in range(ps.OutlineCount()):
                one = pcbnew.SHAPE_POLY_SET(ps.Outline(k))
                inv = [v for v in vias if one.Contains(VECTOR2I(v[0], v[1]))]
                ith = [q for q in tht if one.Contains(VECTOR2I(q[0], q[1]))]
                ipad = [q for q in smd[l] if one.Contains(VECTOR2I(q[0], q[1]))]
                n = len(inv) + len(ith)
                if n >= 2 or n == 0:
                    continue
                bb = one.BBox()
                area = ToMM(bb.GetWidth()) * ToMM(bb.GetHeight())
                if not ipad and inv:
                    kill.append(inv[0][2]); removed += 1
                    lone.append("removed via piece %s (%.1f, %.1f)" % ("F" if l == F else "B", ToMM(bb.GetCenter().x) - OX, ToMM(bb.GetCenter().y) - OY))
                    continue
                # add a second via inside this piece where the other layer is filled, clear of other copper
                done = False
                step = FromMM(0.2)
                r = FromMM(0.3)
                y = bb.GetTop() + step
                while y < bb.GetBottom() and not done:
                    x = bb.GetLeft() + step
                    while x < bb.GetRight() and not done:
                        ring = [VECTOR2I(int(x + (r + FromMM(0.15)) * math.cos(a * math.pi / 4)),
                                         int(y + (r + FromMM(0.15)) * math.sin(a * math.pi / 4))) for a in range(8)]
                        if all(one.Contains(q) for q in ring) and any(all(zz.GetFilledPolysList(o).Contains(q) for q in ring) for zz in zones[o]) \
                                and all(math.hypot(x - v[0], y - v[1]) > FromMM(1.0) for v in vias):
                            v = pcbnew.PCB_VIA(b)
                            v.SetPosition(VECTOR2I(int(x), int(y))); v.SetLayerPair(F, B); v.SetWidth(FromMM(0.6))
                            v.SetDrill(FromMM(0.3)); v.SetNet(g); b.Add(v)
                            vias.append((int(x), int(y), v)); added += 1; done = True
                        x += step
                    y += step
                lone.append("%s piece %s (%.1f, %.1f)" % ("2nd via added" if done else "NO SPOT", "F" if l == F else "B",
                                                         ToMM(bb.GetCenter().x) - OX, ToMM(bb.GetCenter().y) - OY))

    for v in kill:
        b.Delete(v)
    print("GND fragments: vias removed %d, added %d" % (removed, added))
    return removed + added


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
