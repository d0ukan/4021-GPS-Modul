"""Project footprints for ASELGATE_4021-R01 (HW-010), drawn from the manufacturer drawings in
Hardware-Library/datasheets/local-cache/ (git-ignored). Usage: python footprints.py <pretty dir>
"""
import os, sys, uuid

U = lambda: str(uuid.uuid4())


def f(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def line(x1, y1, x2, y2, layer, w=0.12):
    return ('\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s") (uuid "%s"))\n'
            % (f(x1), f(y1), f(x2), f(y2), f(w), layer, U()))


def rect(x1, y1, x2, y2, layer, w=0.1):
    return ('\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'
            % (f(x1), f(y1), f(x2), f(y2), f(w), layer, U()))


def circle(x, y, r, layer, w=0.1):
    return ('\t(fp_circle (center %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'
            % (f(x), f(y), f(x + r), f(y), f(w), layer, U()))


def text(s, x, y, layer, size=1.0, th=0.15):
    return ('\t(fp_text user "%s" (at %s %s 0) (layer "%s") (uuid "%s")\n\t\t(effects (font (size %s %s) (thickness %s)))\n\t)\n'
            % (s, f(x), f(y), layer, U(), f(size), f(size), f(th)))


def pad(num, x, y, size, drill, shape="circle", layers='"*.Cu" "*.Mask"'):
    return ('\t(pad "%s" thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers %s) (remove_unused_layers no) (uuid "%s"))\n'
            % (num, shape, f(x), f(y), f(size), f(size), f(drill), layers, U()))


def header(name, descr, tags, ref_xy, val_xy, attr="through_hole"):
    return ('(footprint "%s"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n\t(layer "F.Cu")\n'
            '\t(descr "%s")\n\t(tags "%s")\n'
            '\t(property "Reference" "REF**" (at %s %s 0) (layer "F.SilkS") (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)\n'
            '\t(property "Value" "%s" (at %s %s 0) (layer "F.Fab") (uuid "%s")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)\n'
            '\t(attr %s)\n'
            % (name, descr, tags, f(ref_xy[0]), f(ref_xy[1]), U(), name, f(val_xy[0]), f(val_xy[1]), U(), attr))


def keepout(name, pts, pads_allowed=True):
    p = " ".join("(xy %s %s)" % (f(x), f(y)) for x, y in pts)
    return ('\t(zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (uuid "%s") (name "%s") (hatch full 0.5)\n'
            '\t\t(connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no)\n'
            '\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads %s) (copperpour not_allowed) (footprints allowed))\n'
            '\t\t(placement (enabled no) (sheetname ""))\n'
            '\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n'
            '\t\t(polygon (pts %s))\n\t)\n' % (U(), name, "allowed" if pads_allowed else "not_allowed", p))


def end(model=None, offset=(0, 0, 0), extra=()):
    m = ""
    for mdl, off in ([(model, offset)] if model else []) + [(e, (0, 0, 0)) for e in extra]:
        m += ('\t(model "%s"\n\t\t(offset (xyz %s %s %s))\n\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0))\n\t)\n'
              % (mdl, f(off[0]), f(off[1]), f(off[2])))
    return "\t(embedded_fonts no)\n" + m + ")\n"


PRJ3D = "${KIPRJMOD}/ASELGATE_4021.3dshapes/"   # simplified models from tools/models3d.py


# ------------------------------------------------------------------ J1 XUNPU D-SUB-DR-15PCG-AB
def dsub15_xunpu():
    """XUNPU drawing C19077347 (DR15M): pitch 2.77, row 2.84, row offset 1.385, pin hole 1.09,
    2x board-lock 3.20 at 33.32, 8.08 from the front flange (PCB edge) to the nearer (7-pin) row,
    body 39.14 wide, D-shell 6.00 in front of the flange, 18.35 total depth (shell tip to body rear).
    HW-030 / X-12: the flange overhangs the PCB edge by OVH = 5.25 (PCB edge 2.83 in front of pin row 9-15)."""
    name = "DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB"
    P, R, E = 2.77, 2.84, 8.08
    cx = 3.5 * P                     # 9.695, connector centre
    edge = R + E                     # 10.92, front flange
    OVH = 5.25                       # X-12 flange overhang beyond the PCB edge (pcb_build.py XL)
    pcb = edge - OVH                 # 5.67, PCB edge
    hy = R / 2                       # board-lock centre between the rows (drawing)
    rear = edge - (18.35 - 6.00)     # body rear = -1.43
    bw = 39.14 / 2
    s = header(name, "XUNPU D-SUB-DR-15PCG-AB (LCSC C19077347) DA-15 male right angle, per XUNPU drawing DR15M: "
               "pitch 2.77, rows 2.84, pin hole 1.09, board-locks 2x3.20 at 33.32, 8.08 flange-to-row, body 39.14",
               "DSUB DA15 male right angle XUNPU", (cx, rear - 1.2), (cx, edge + 7.5))
    for i in range(8):
        s += pad(str(i + 1), i * P, 0, 1.6, 1.1, "rect" if i == 0 else "circle")
    for i in range(7):
        s += pad(str(9 + i), P / 2 + i * P, R, 1.6, 1.1)
    for x in (cx - 33.32 / 2, cx + 33.32 / 2):
        s += pad("SH", x, hy, 4.0, 3.2)
    # fab: body on board, flange line = board edge, D-shell beyond edge
    s += rect(cx - bw, rear, cx + bw, edge, "F.Fab")
    s += rect(cx - 25.25 / 2 - 0.9, edge, cx + 25.25 / 2 + 0.9, edge + 6.0, "F.Fab")
    s += text("FLANGE (5.25 beyond PCB edge)", cx, edge - 1.0, "F.Fab", 0.8, 0.12)
    s += line(cx - bw - 2, pcb, cx + bw + 2, pcb, "Dwgs.User", 0.15)
    s += text("PCB EDGE: flange 5.25 beyond, 2.83 to pin row 9-15 (X-12)", cx, pcb + 1.0, "Dwgs.User", 0.7, 0.1)
    s += text("${REFERENCE}", cx, 6.0, "F.Fab")
    # silk: body outline behind the board edge, clear of pads
    o = 0.12
    s += line(cx - bw - o, rear - o, cx + bw + o, rear - o, "F.SilkS")
    s += line(cx - bw - o, rear - o, cx - bw - o, pcb - 2.3, "F.SilkS")  # stop 2.3 mm before the PCB edge (CHASSIS ring, open mask)
    s += line(cx + bw + o, rear - o, cx + bw + o, pcb - 2.3, "F.SilkS")
    s += line(-0.8, -1.25, 0.8, -1.25, "F.SilkS")  # pin 1 mark
    s += rect(cx - bw - 0.5, rear - 0.5, cx + bw + 0.5, edge + 6.5, "F.CrtYd", 0.05)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_Dsub.3dshapes/"
                         "DSUB-15_Pins_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm.step",
                         (0, -(E - 7.70), 0))
    # stock model is 7.70 mm flange-to-row (drawing 8.08): model offset y -0.38 puts the flange on the board edge
    # (HW022 F05 / HW023 A-08, LAY-34); the pins then sit 0.38 mm off the pad centres in the approximate model


# ------------------------------------------------------------------ F1 EATS 5X20 BLX-A
def blx_a_eats():
    """EATS drawing C55232906 (5X20 BLX-A): pin pitch 22.30, body 28.14 x 9.80, height 13.30,
    pins centred (4.90 of 9.80), pin length 5.00. Pin cross-section not dimensioned -> drill 1.5 mm (>=1.3)."""
    name = "Fuseholder_5x20mm_EATS_BLX-A_P22.30mm"
    p = 22.30
    cx = p / 2
    L, W = 28.14 / 2, 9.80 / 2
    s = header(name, "EATS 5X20 BLX-A fuse holder with cover (LCSC C55232906), per EATS drawing: pitch 22.30, "
               "body 28.14x9.80, height 13.30, pins centred, pin 5.0 long; pin section not dimensioned -> drill 1.5",
               "fuse holder 5x20 BLX-A", (cx, -W - 1.5), (cx, W + 1.5))
    s += pad("1", 0, 0, 2.6, 1.5, "rect")
    s += pad("2", p, 0, 2.6, 1.5)
    s += rect(cx - L, -W, cx + L, W, "F.Fab")
    s += text("${REFERENCE}", cx, 0, "F.Fab")
    o = 0.12
    s += rect(cx - L - o, -W - o, cx + L + o, W + o, "F.SilkS", 0.12)
    s += rect(cx - L - 0.5, -W - 0.5, cx + L + 0.5, W + 0.5, "F.CrtYd", 0.05)
    s += text("H 13.3 mm, fuse FC1 inserted by hand", cx, W + 3.0, "Dwgs.User", 0.7, 0.1)
    return name, s + end(PRJ3D + "Fuseholder_5x20mm_EATS_BLX-A.wrl")  # simplified model (LAY-34)


# ------------------------------------------------------------------ ESP32-C3 SuperMini, 5V-row socket + module outline
# HW-033 / OPEN-02: module geometry from the user-supplied SnapEDA footprint ESP32-C3_SUPERMINI_TH (mil, Y up):
# board +-354.331 x +-446.85 (18.00 x 22.70), pins 389.764 .. -310.236 at x +-300 (rows 15.24), USB-C block +-177.165
# protruding to 498.032 (9.00 wide, 1.30 beyond the USB end). Pin 1 is 1.45 mm from the USB end, the last pin 3.47 mm
# from the antenna end (pin block NOT centred).
SM_W, SM_USB, SM_ANT = 18.0, 1.45, 3.47          # board width, pin 1 -> USB end, pin 8 -> antenna end
SM_UW, SM_UP = 9.0, 1.30                         # USB-C block width, protrusion beyond the USB end


def poly(pts, layer, w=0.05):
    p = " ".join("(xy %s %s)" % (f(x), f(y)) for x, y in pts)
    return ('\t(fp_poly (pts %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") (uuid "%s"))\n'
            % (p, f(w), layer, U()))


def supermini():
    """J2 = socket row 5V,G,3.3,4,3,2,1,0 (RIGHT row, component side up, USB-C up). Pin 1 (5V) at origin.
    J3 row (IO5..IO21) lands 15.24 mm to the LEFT. Module per SnapEDA ESP32-C3_SUPERMINI_TH (confirm on part)."""
    name = "ESP32-C3_SuperMini_Socket_5V-Row_Outline"
    rs = 15.24
    cx = -rs / 2
    top = -SM_USB                   # -1.45 (USB end of the module board)
    bot = 7 * 2.54 + SM_ANT          # 21.25 (antenna end)
    utop = top - SM_UP               # -2.75 (USB-C receptacle face)
    xl, xr = cx - SM_W / 2, cx + SM_W / 2
    s = header(name, "ESP32-C3 SuperMini on 2.54 mm female headers: this footprint = 5V/G/3.3/IO4..IO0 row (J2, right row "
               "with USB-C up, component side up) plus module outline and antenna keep-out; J3 row (IO5..IO21) at x=-15.24. "
               "Module per SnapEDA ESP32-C3_SUPERMINI_TH: board 18.00x22.70, pin 1 1.45 from the USB end, last pin 3.47 from "
               "the antenna end, USB-C block 9.0 wide protruding 1.30 (confirm on received part)",
               "ESP32-C3 SuperMini socket keepout", (cx, utop - 1.3), (cx, bot + 6.5))
    for i in range(8):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += rect(xl, top, xr, bot, "F.Fab")
    s += rect(cx - SM_UW / 2, utop, cx + SM_UW / 2, top, "F.Fab")          # USB-C block beyond the module end
    for i in range(8):
        s += circle(-rs, i * 2.54, 0.5, "F.Fab")
    s += text("J3 IO5..IO21", -rs + 3.2, 0, "F.Fab", 0.6, 0.1)
    s += text("USB-C end", cx, top + 1.2, "F.Fab", 0.8, 0.12)
    s += text("ANT", cx, bot - 1.5, "F.Fab", 0.8, 0.12)
    s += text("${REFERENCE}", cx, 8.9, "F.Fab")
    o = 0.12
    # USB-C end at the board edge: no silk across the USB end / CHASSIS ring (sides start 0.6 above pin 1)
    s += line(xl - o, -0.6, xl - o, bot + o, "F.SilkS")
    s += line(xr + o, -0.6, xr + o, bot + o, "F.SilkS")
    s += line(xl - o, bot + o, xr + o, bot + o, "F.SilkS")
    s += text("USB", cx, 0, "F.SilkS", 1.0, 0.15)    # HW-036: pin-1 row, >= 1 mm from the C11 ref
    s += text("5V", -2.65, 0, "F.SilkS", 1.0, 0.15)  # inside the module outline; HW-093: >= 0.3 mm off the fitted socket body
    m = 0.5
    s += poly([(cx - SM_UW / 2 - m, utop - m), (cx + SM_UW / 2 + m, utop - m), (cx + SM_UW / 2 + m, top - m),
               (xr + m, top - m), (xr + m, bot + 5.0), (xl - m, bot + 5.0), (xl - m, top - m),
               (cx - SM_UW / 2 - m, top - m)], "F.CrtYd")
    # antenna keep-out: from just below the lowest logic lane (y 14.3, no pour sliver above it) to 5 mm beyond the module
    # end, module width + 2 mm each side (HW-024, REQ-10)
    # HW-055 (REQ-17): notch at the right row for the I2C exits of IO1 / IO0 (J2 pins 7 / 8, the only used pins inside
    # the keep-out): tracks may leave those two pads to the right, the rest of the keep-out is unchanged
    s += keepout("ESP32_ANT_KEEPOUT", [(xl - 2, 14.3), (-0.95, 14.3), (-0.95, 18.95), (xr + 2, 18.95), (xr + 2, bot + 5),
                                       (xl - 2, bot + 5)])
    s += text("ANTENNA KEEP-OUT all copper, 5 mm beyond the antenna end", cx, bot + 2.5, "Dwgs.User", 0.7, 0.1)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x08_P2.54mm_Vertical.step",
                         extra=[PRJ3D + "ESP32-C3_SuperMini_Module.wrl"])  # socket + module envelope


# ------------------------------------------------------------------ GY-NEO6MV2 socket + module outline
# HW-033 / OPEN-02: SnapEDA ZC323200 (mil, Y up): board x -517.323..509.449, y +-700.787 (26.08 x 35.60); header VCC, RX,
# TX, GND (pin 1 VCC) at x -164.335 + n*100, y -635.433 (1.66 mm from the short edge); 4x 3.2 holes (module's own) at
# x 384.280 / -416.508, y -602.362 / 598.425. Footprint frame: pins along +y (pin 1 at 0), module body in +x.
GPS_MIL = dict(bx0=-517.323, bx1=509.449, by=700.787, px1=-164.335, py=-635.433,
               holes=[(384.280, -602.362), (-416.508, -602.362), (-416.508, 598.425), (384.280, 598.425)])
GPS_H = 12.3                                     # max module height (SnapEDA, seating plane = socket top)


def gps_xy(xm, ym):
    """SnapEDA ZC323200 point (mil, top view, Y up) -> footprint mm (pin 1 at origin, pins along +y, body along +x)"""
    m = 0.0254
    return (ym - GPS_MIL["py"]) * m, (xm - GPS_MIL["px1"]) * m


def neo6m():
    name = "GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED"   # name kept (schematic footprint field / netlist unchanged)
    (x0, y0), (x1, y1) = gps_xy(GPS_MIL["bx0"], -GPS_MIL["by"]), gps_xy(GPS_MIL["bx1"], GPS_MIL["by"])
    xa, xb, ya, yb = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)      # -1.66..33.94, -8.97..17.11
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    s = header(name, "GY-NEO6MV2 (Robotistan 12028) on 1x4 2.54 mm female header VCC/RX/TX/GND; module 26.08x35.60 mm, "
               "max height 12.3 mm, header row 1.66 mm from the short edge, 4x 3.2 mm module holes (no board holes), "
               "per SnapEDA ZC323200, confirm on part; 25x25 patch antenna off-board on its cable",
               "GPS NEO-6M socket", (3, ya - 1.5), (3, yb + 1.5))
    for i in range(4):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += rect(xa, ya, xb, yb, "F.Fab")
    for hx, hy in GPS_MIL["holes"]:
        s += circle(*gps_xy(hx, hy), 1.6, "F.Fab")
    s += text("GY-NEO6MV2 26.08x35.6 per SnapEDA ZC323200, confirm on part", cx, cy, "F.Fab", 0.8, 0.12)
    s += text("${REFERENCE}", cx, cy + 2.0, "F.Fab")
    for i, n in enumerate(("VCC", "RX", "TX", "GND")):
        s += text(n, -3.2, i * 2.54, "F.SilkS", 1.0, 0.15)
    # header outline open on the module side (HW-033: pin legends are placed there on the board, under the module)
    s += line(-1.4, -1.4, 1.4, -1.4, "F.SilkS")
    s += line(-1.4, -1.4, -1.4, 9.0, "F.SilkS")
    s += line(-1.4, 9.0, 1.4, 9.0, "F.SilkS")
    s += rect(xa - 0.25, ya - 0.25, xb + 0.25, yb + 0.25, "F.CrtYd", 0.05)
    s += text("Patch antenna: off-board via cable, keep in enclosure top", cx, yb + 1.5, "Dwgs.User", 0.7, 0.1)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x04_P2.54mm_Vertical.step",
                         extra=[PRJ3D + "GY-NEO6MV2_Module.wrl"])  # socket + module envelope


def supermini_io_row():
    """J3 = IO5..IO21 row; sits inside the J2 module courtyard (x=-15.24 from J2 pin 1), so no own courtyard."""
    name = "ESP32-C3_SuperMini_Socket_IO-Row"
    s = header(name, "ESP32-C3 SuperMini IO5..IO21 socket row (J3), 1x8 2.54 mm; place at x=-15.24 from J2 pin 1 "
               "(module courtyard is in the J2 footprint ESP32-C3_SuperMini_Socket_5V-Row_Outline)",
               "ESP32-C3 SuperMini socket", (0, -2.2), (0, 20.0))
    for i in range(8):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += text("IO5", 2.9, 0, "F.SilkS", 1.0, 0.15)  # inside the module outline (J2 courtyard); HW-093: clear of the socket body
    s += rect(-1.27, -1.27, 1.27, 19.05, "F.Fab")
    s += text("${REFERENCE}", 0, 9.0, "F.Fab", 0.8, 0.12)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x08_P2.54mm_Vertical.step")  # 8.5 mm socket (LAY-34)


def esp32c3_mini1():
    """R02 (HW-045) U3 ESP32-C3-MINI-1. Pads = KiCad 10 stock RF_Module:ESP32-C6-MINI-1 (same Espressif MINI form
    factor: 13.2 x 16.6 mm, 48 x 0.4 x 0.8 mm pads P0.8, 9 x 1.45 mm EPAD P1.975, 4 x 0.7 mm corner pads), checked
    against ESP32-C3-MINI-1 datasheet v2.2 Fig. 11-1. The stock 43 x 20 mm courtyard / keep-out (antenna-beyond-edge
    clearance) is replaced by: courtyard = module + 0.25 mm; copper keep-out (both layers) under the antenna area
    (module y -11.0 .. -5.6) widened 2 mm each side and 5 mm beyond the antenna end (same rule as the SuperMini,
    REQ-10 / X-01); the antenna end must face a board edge (Espressif HW design guidelines, module placement)."""
    from sexp import parse, dump, find, unq
    src = "C:/Program Files/KiCad/10.0/share/kicad/footprints/RF_Module.pretty/ESP32-C6-MINI-1.kicad_mod"
    t = parse(open(src, encoding="utf8").read())
    name = "ESP32-C3-MINI-1"
    t[1] = '"%s"' % name
    keep = []
    for e in t:
        if isinstance(e, list) and e and e[0] in ("zone", "model"):
            continue
        if isinstance(e, list) and e and e[0] in ("fp_line", "fp_rect") and any(
                isinstance(x, list) and x[0] == "layer" and unq(x[1]) == "F.CrtYd" for x in e):
            continue
        if isinstance(e, list) and e and e[0] in ("descr", "tags"):
            e = [e[0], '"%s"' % ("ESP32-C3-MINI-1 Wi-Fi/BLE module 13.2x16.6 mm, PCB antenna (pads = stock ESP32-C6-MINI-1, "
                                 "same MINI land pattern, Espressif DS v2.2 Fig. 11-1); antenna end at a board edge"
                                 if e[0] == "descr" else "ESP32-C3 MINI-1 Espressif module")]
        if isinstance(e, list) and e and e[0] == "property" and unq(e[1]) == "Value":
            e[2] = '"%s"' % name
        if isinstance(e, list) and e and e[0] == "embedded_fonts":
            continue
        # HW-056: module fully on the board, antenna end flush with the top edge (board y = module y + 11.0) -> no
        # silk beyond local y -10.75 (0.25 mm inside the edge): drop the antenna-end line, shorten the side lines
        if isinstance(e, list) and e and e[0] == "fp_line" and any(
                isinstance(x, list) and x[0] == "layer" and unq(x[1]) == "F.SilkS" for x in e):
            ys = [float(x[2]) for x in e if isinstance(x, list) and x[0] in ("start", "end")]
            if all(y_ < -10.75 for y_ in ys):
                continue
            for x in e:
                if isinstance(x, list) and x[0] in ("start", "end") and float(x[2]) < -10.75:
                    x[2] = "-10.75"
        keep.append(e)
    s = dump(keep)
    s = s[:s.rstrip().rfind(")")]
    s += "\n" + rect(-6.7, -11.1, 6.7, 5.7, "F.CrtYd", 0.05)   # HW-051: module + 0.1 mm (clear of the J2/J3 pads)
    s += keepout("ESP32-C3 antenna keep-out", [(-8.6, -16.0), (8.6, -16.0), (8.6, -5.6), (-8.6, -5.6)], False)
    return name, s + end(PRJ3D + "WIFIM-SMD_ESP32-C3-MINI-1.step", offset=(0, 2.715, 0))   # HW-078: LCSC C41349510 model, shield on the pad field


# ------------------------------------------------------------------ 0.96" SSD1306 OLED socket + M2 holes (HW-052)
# Source: user package Hardware-Library/datasheets/local-cache/oled-096/ (OKU-BENI.md, Montaj-ve-Header-
# Koordinatlari-mm.csv, CAD/OLED-096.pretty/MC096VB_Reference_27.3x27.8 = LCDwiki MC096VB / MC096-015 drawing, derived
# from PartReel CC BY 4.0). Module front view (= top view of this board), origin of the CSV = module top-left corner:
# header VCC/GND/SCL/SDA at x 9.84 + n*2.54, y 1.50; holes O2.0 at (2.00, 2.00), (25.30, 2.00), (25.30, 25.80),
# (2.00, 25.80); board 27.30 x 27.80; bottom flex notch 14.00 wide from x 6.65, ~2 deep. Footprint origin = pin 1.
OLED_X0, OLED_Y0 = -9.84, -1.50                  # module top-left corner relative to pin 1
OLED_W, OLED_H = 27.30, 27.80
OLED_HOLES = [(2.00, 2.00), (25.30, 2.00), (25.30, 25.80), (2.00, 25.80)]
OLED_SEAT = 8.5                                  # female socket height (C2718488 family, same as J4)
OLED_STEP_Z = 6.06                               # STEP: header plastic underside above the pin tips (z 0)


def oled096():
    name = "OLED-096_MC096VB_Socket_1x04_M2"
    ox, oy = OLED_X0, OLED_Y0
    x1, y1 = ox + OLED_W, oy + OLED_H
    s = header(name, "0.96in SSD1306 I2C OLED (LCDwiki MC096VB, 27.30x27.80 mm) on a 1x4 2.54 mm female socket "
               "(pins VCC GND SCL SDA, front view left to right) + 4x M2 NPTH 2.2 mm at the module holes "
               "(nylon standoffs ~11 mm, isolated, no copper); geometry per the user package oled-096 "
               "(MC096VB_Reference_27.3x27.8, PartReel CC BY 4.0 derived). Some vendors swap VCC/GND: check",
               "SSD1306 OLED 0.96 I2C socket M2", (3.81, oy - 1.1), (3.81, y1 + 1.5))
    for i in range(4):
        s += pad(str(i + 1), i * 2.54, 0, 1.7, 1.0, "rect" if i == 0 else "circle")
    for hx, hy in OLED_HOLES:
        x, y = ox + hx, oy + hy
        s += ('\t(pad "" np_thru_hole circle (at %s %s) (size 2.2 2.2) (drill 2.2) (layers "*.Cu" "*.Mask") '
              '(uuid "%s"))\n' % (f(x), f(y), U()))
        s += circle(x, y, 1.0, "F.Fab")                       # module hole O2.0
        s += circle(x, y, 2.0, "F.Fab")                       # nylon standoff / screw head O4.0
        r = 2.4                                               # no copper under the standoff / screw head
        k = r * 0.4142
        s += keepout("OLED M2 standoff", [(x - k, y - r), (x + k, y - r), (x + r, y - k), (x + r, y + k),
                                          (x + k, y + r), (x - k, y + r), (x - r, y + k), (x - r, y - k)])
    # module outline with the LCDwiki bottom flex notch (14.00 wide from x 6.65, 2.0 deep)
    nx0, nx1, ny = ox + 6.65, ox + 6.65 + 14.0, y1 - 2.0
    for a, b in (((ox, oy), (x1, oy)), ((x1, oy), (x1, y1)), ((x1, y1), (nx1, y1)), ((nx1, y1), (nx1, ny)),
                 ((nx1, ny), (nx0, ny)), ((nx0, ny), (nx0, y1)), ((nx0, y1), (ox, y1)), ((ox, y1), (ox, oy))):
        s += line(a[0], a[1], b[0], b[1], "F.Fab", 0.1)
    # active area 21.74 x 10.86 (reference footprint, centre-relative -10.87..10.87 / -7.53..3.33)
    cx, cy = ox + OLED_W / 2, oy + OLED_H / 2
    s += rect(cx - 10.87, cy - 7.53, cx + 10.87, cy + 3.33, "F.Fab")
    s += text("OLED 0.96 MC096VB 27.3x27.8, h 13.7 above board", cx, cy + 5.5, "F.Fab", 0.8, 0.12)
    s += text("${REFERENCE}", cx, cy + 7.5, "F.Fab")
    # socket outline + pin legends (rotated 90, below each pin, inside the module outline) + VCC/GND warning
    s += rect(-1.4, -1.4, 3 * 2.54 + 1.4, 1.4, "F.SilkS", 0.12)
    for i, n in enumerate(("VCC", "GND", "SCL", "SDA")):
        s += ('\t(fp_text user "%s" (at %s 3.6 90) (layer "F.SilkS") (uuid "%s")\n'
              '\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)\n' % (n, f(i * 2.54), U()))
    s += text("CHECK VCC/GND ORDER", 3.81, 7.2, "F.SilkS", 1.0, 0.15)
    s += rect(ox - 0.25, oy - 0.25, x1 + 0.25, y1 + 0.25, "F.CrtYd", 0.05)
    # 3D: stock 1x4 socket (pins along +y -> rotated to +x) + the user's MC096VB STEP (origin = module PCB centre,
    # +Y = header side, z 0 = pin tips; header plastic underside at z 6.06 sits on the 8.5 mm socket top)
    m = ('\t(model "${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x04_P2.54mm_Vertical.step"\n'
         '\t\t(offset (xyz 0 0 0))\n\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 -90))\n\t)\n')   # verified in a test render
    m += ('\t(model "%sOLED-096_MC096VB.step"\n\t\t(offset (xyz %s %s %s))\n\t\t(scale (xyz 1 1 1))\n'
          '\t\t(rotate (xyz 0 0 0))\n\t)\n' % (PRJ3D, f(cx), f(-cy), f(OLED_SEAT - OLED_STEP_Z)))
    return name, s + "\t(embedded_fonts no)\n" + m + ")\n"


# ------------------------------------------------------------------ F1 1206 PPTC (R03 HW-086, REQ-23)
def ptc1206():
    """Resettable PPTC 1206, land pattern covering both approved parts (datasheets in hw086/ds):
    Jinrui JK-nSMD050-30 (C720075): pads 1.0 x 1.9, gap 2.0 (centres 3.0), body 3.0-3.5 x 1.5-1.8;
    BHFUSE BSMD1206-050-30V (C883126): pads 1.0 x 1.8, gap 1.8 (centres 2.8), body 3.0-3.6 x 1.5-1.9.
    Common pattern: pads 1.1 x 1.9 at +-1.45 (gap 1.8 = BHFUSE, outer span 4.0 = Jinrui), courtyard +0.25."""
    name = "Fuse_PTC_1206_3216Metric_JK-nSMD"
    s = header(name, "PPTC resettable fuse 1206 (3216 metric); land pattern per Jinrui JK-nSMD050-30 (pads 1.0x1.9, "
               "gap 2.0) and BHFUSE BSMD1206 (pads 1.0x1.8, gap 1.8): pads 1.1x1.9 at +-1.45",
               "fuse PTC PPTC polyfuse resettable 1206", (0, -2.0), (0, 2.0), attr="smd")
    for num, x in (("1", -1.45), ("2", 1.45)):
        s += ('\t(pad "%s" smd roundrect (at %s 0) (size 1.1 1.9) (layers "F.Cu" "F.Mask" "F.Paste") '
              '(roundrect_rratio 0.15) (uuid "%s"))\n' % (num, f(x), U()))
    s += rect(-1.6, -0.8, 1.6, 0.8, "F.Fab")
    s += text("${REFERENCE}", 0, 0, "F.Fab", 0.8, 0.12)
    s += line(-0.6, -1.1, 0.6, -1.1, "F.SilkS")
    s += line(-0.6, 1.1, 0.6, 1.1, "F.SilkS")
    s += rect(-2.25, -1.2, 2.25, 1.2, "F.CrtYd", 0.05)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Fuse.3dshapes/Fuse_1206_3216Metric.step")


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    if len(sys.argv) > 2:                      # HW-052: write only the named footprint functions (keeps other UUIDs)
        for fn in sys.argv[2:]:
            n, s = globals()[fn]()
            with open(os.path.join(out, n + ".kicad_mod"), "w", encoding="utf8", newline="\n") as fh:
                fh.write(s)
            print(n)
        sys.exit(0)
    for fn in (dsub15_xunpu, blx_a_eats, supermini, supermini_io_row, neo6m, esp32c3_mini1, oled096, ptc1206):
        n, s = fn()
        with open(os.path.join(out, n + ".kicad_mod"), "w", encoding="utf8", newline="\n") as fh:
            fh.write(s)
        print(n)
