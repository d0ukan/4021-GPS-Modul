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


PRJ3D = "${KIPRJMOD}/ASELGATE_4021-R01.3dshapes/"   # simplified models from tools/models3d.py


# ------------------------------------------------------------------ J1 XUNPU D-SUB-DR-15PCG-AB
def dsub15_xunpu():
    """XUNPU drawing C19077347 (DR15M): pitch 2.77, row 2.84, row offset 1.385, pin hole 1.09,
    2x board-lock 3.20 at 33.32, 8.08 from the front flange (PCB edge) to the nearer (7-pin) row,
    body 39.14 wide, D-shell 6.00 in front of the flange, 18.35 total depth (shell tip to body rear)."""
    name = "DSUB-15_Male_Horizontal_XUNPU_D-SUB-DR-15PCG-AB"
    P, R, E = 2.77, 2.84, 8.08
    cx = 3.5 * P                     # 9.695, connector centre
    edge = R + E                     # 10.92, front flange = PCB edge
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
    s += text("PCB EDGE (flange)", cx, edge - 1.0, "F.Fab", 0.8, 0.12)
    s += line(cx - bw - 2, edge, cx + bw + 2, edge, "Dwgs.User", 0.15)
    s += text("Board edge = connector flange (8.08 to pin row 9-15)", cx, edge + 1.0, "Dwgs.User", 0.7, 0.1)
    s += text("${REFERENCE}", cx, 6.0, "F.Fab")
    # silk: body outline behind the board edge, clear of pads
    o = 0.12
    s += line(cx - bw - o, rear - o, cx + bw + o, rear - o, "F.SilkS")
    s += line(cx - bw - o, rear - o, cx - bw - o, edge - 2.3, "F.SilkS")  # stop 2.3 mm before the edge (CHASSIS ring, open mask)
    s += line(cx + bw + o, rear - o, cx + bw + o, edge - 2.3, "F.SilkS")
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
def supermini():
    """J2 = socket row 5V,G,3.3,4,3,2,1,0 (RIGHT row, component side up, USB-C up). Pin 1 (5V) at origin.
    J3 row (IO5..IO21) lands 15.24 mm to the LEFT (row spacing per protosupplies.com, confirm on received part).
    Module 22.52 x 18.00 (components101 / manuals.plus); pin block assumed centred lengthwise (UNVERIFIED)."""
    name = "ESP32-C3_SuperMini_Socket_5V-Row_Outline"
    rs = 15.24
    cx = -rs / 2
    top = (17.78 - 22.52) / 2      # -2.37 (USB-C end)
    bot = top + 22.52               # 20.15 (antenna end)
    xl, xr = cx - 9.0, cx + 9.0
    s = header(name, "ESP32-C3 SuperMini on 2.54 mm female headers: this footprint = 5V/G/3.3/IO4..IO0 row (J2, right row "
               "with USB-C up, component side up) plus module outline 22.52x18.00 and antenna keep-out; J3 row (IO5..IO21) "
               "at x=-15.24 (row spacing per protosupplies.com, CONFIRM ON RECEIVED PART)",
               "ESP32-C3 SuperMini socket keepout", (cx, top - 1.6), (cx, bot + 6.5))
    for i in range(8):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += rect(xl, top, xr, bot, "F.Fab")
    for i in range(8):
        s += circle(-rs, i * 2.54, 0.5, "F.Fab")
    s += text("J3 IO5..IO21", -rs + 3.2, 0, "F.Fab", 0.6, 0.1)
    s += text("USB-C end", cx, top + 2.6, "F.Fab", 0.8, 0.12)
    s += text("ANT", cx, bot - 1.5, "F.Fab", 0.8, 0.12)
    s += text("${REFERENCE}", cx, 8.9, "F.Fab")
    o = 0.12
    # USB-C end sits at the board edge (X-04): no silk across the USB end / CHASSIS ring opening
    s += line(xl - o, top + 1.4, xl - o, bot + o, "F.SilkS")
    s += line(xr + o, top + 1.4, xr + o, bot + o, "F.SilkS")
    s += line(xl - o, bot + o, xr + o, bot + o, "F.SilkS")
    s += text("USB", cx, top + 2.6, "F.SilkS", 1.0, 0.15)
    s += text("5V", -2.4, 0, "F.SilkS", 1.0, 0.15)   # inside the module outline
    s += rect(xl - 0.5, top - 0.5, xr + 0.5, bot + 5.5, "F.CrtYd", 0.05)
    # antenna keep-out: from just below the lowest logic lane (y 14.3, no pour sliver above it) to 5 mm beyond the module
    # end, module width + 2 mm each side (HW-024)
    s += keepout("ESP32_ANT_KEEPOUT", [(xl - 2, 14.3), (xr + 2, 14.3), (xr + 2, bot + 5), (xl - 2, bot + 5)])
    s += text("ANTENNA KEEP-OUT all copper, board edge here", cx, bot + 2.5, "Dwgs.User", 0.7, 0.1)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x08_P2.54mm_Vertical.step",
                         extra=[PRJ3D + "ESP32-C3_SuperMini_Module.wrl"])  # socket + module envelope


# ------------------------------------------------------------------ GY-NEO6MV2 socket + placeholder outline
def neo6m():
    name = "GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED"
    cy = 1.5 * 2.54
    s = header(name, "GY-NEO6MV2 (Robotistan 12028) on 1x4 2.54 mm female header VCC/RX/TX/GND; module outline 25x35 mm "
               "PLACEHOLDER (UNVERIFIED, measure received part); 25x25 patch antenna off-board on its cable",
               "GPS NEO-6M socket", (3, -10.5), (3, 18.5))
    for i in range(4):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += rect(-2.0, cy - 12.5, 33.0, cy + 12.5, "F.Fab")
    s += text("GY-NEO6MV2 25x35 UNVERIFIED", 15.5, cy, "F.Fab", 0.8, 0.12)
    s += text("${REFERENCE}", 15.5, cy + 2.0, "F.Fab")
    for i, n in enumerate(("VCC", "RX", "TX", "GND")):
        s += text(n, -3.2, i * 2.54, "F.SilkS", 1.0, 0.15)
    s += line(-1.4, -1.4, 1.4, -1.4, "F.SilkS")
    s += line(-1.4, -1.4, -1.4, 9.0, "F.SilkS")
    s += line(1.4, -1.4, 1.4, 9.0, "F.SilkS")
    s += line(-1.4, 9.0, 1.4, 9.0, "F.SilkS")
    s += rect(-4.8, cy - 12.75, 33.25, cy + 12.75, "F.CrtYd", 0.05)
    s += text("Patch antenna: off-board via cable, keep in enclosure top", 15.5, cy + 14.0, "Dwgs.User", 0.7, 0.1)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x04_P2.54mm_Vertical.step",
                         extra=[PRJ3D + "GY-NEO6MV2_Module_PLACEHOLDER.wrl"])  # socket + placeholder module


def supermini_io_row():
    """J3 = IO5..IO21 row; sits inside the J2 module courtyard (x=-15.24 from J2 pin 1), so no own courtyard."""
    name = "ESP32-C3_SuperMini_Socket_IO-Row"
    s = header(name, "ESP32-C3 SuperMini IO5..IO21 socket row (J3), 1x8 2.54 mm; place at x=-15.24 from J2 pin 1 "
               "(module courtyard is in the J2 footprint ESP32-C3_SuperMini_Socket_5V-Row_Outline)",
               "ESP32-C3 SuperMini socket", (0, -2.2), (0, 20.0))
    for i in range(8):
        s += pad(str(i + 1), 0, i * 2.54, 1.7, 1.0, "rect" if i == 0 else "circle")
    s += text("IO5", 2.6, 0, "F.SilkS", 1.0, 0.15)  # inside the module outline (J2 courtyard)
    s += rect(-1.27, -1.27, 1.27, 19.05, "F.Fab")
    s += text("${REFERENCE}", 0, 9.0, "F.Fab", 0.8, 0.12)
    return name, s + end("${KICAD10_3DMODEL_DIR}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x08_P2.54mm_Vertical.step")  # 8.5 mm socket (LAY-34)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for fn in (dsub15_xunpu, blx_a_eats, supermini, supermini_io_row, neo6m):
        n, s = fn()
        with open(os.path.join(out, n + ".kicad_mod"), "w", encoding="utf8", newline="\n") as fh:
            fh.write(s)
        print(n)
