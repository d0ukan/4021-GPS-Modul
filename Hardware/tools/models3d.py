"""Simplified VRML 3D models for ASELGATE_4021-R01 project footprints (LAY-34). All coordinates are in the footprint's
own frame (mm, Y down as in KiCad, Z up from the board top); KiCad VRML unit = 0.1 inch and VRML +Y = footprint -Y.

- Fuseholder_5x20mm_EATS_BLX-A.wrl: EATS drawing C55232906, body 28.14 x 9.80 x 13.30, pitch 22.30, pins centred
  (4.90 of 9.80), 5.0 mm long. Origin = pin 1.
- ESP32-C3_SuperMini_Module.wrl (HW-033, SnapEDA ESP32-C3_SUPERMINI_TH): module on 8.5 mm female sockets, its own
  2.5 mm male-header bodies between socket top (z 8.5 = seating plane) and the module PCB (z 11.0), PCB 18.00 x 22.70
  x 1.0 with pin 1 1.45 mm from the USB end and pin 8 3.47 mm from the antenna end, USB-C receptacle 9.0 wide
  protruding 1.30 beyond the USB end (3.2 high), ESP32-C3 and chip-antenna blocks. Origin = J2 pin 1 (5V).
- GY-NEO6MV2_Module.wrl (HW-033, SnapEDA ZC323200): 2.5 mm male-header body on the socket (z 8.5..11.0), PCB
  26.08 x 35.60 x 1.2 (header 1.66 mm from the short edge), NEO-6M block and a wire-frame max-height envelope to
  8.5 + 12.3 = 20.8 mm above the board (SnapEDA max height 12.3 from the seating plane). Origin = J4 pin 1 (VCC).
Module values per SnapEDA (OPEN-02): confirm on the received parts.
Usage: python models3d.py <3dshapes dir>
"""
import os, sys

U = 1 / 2.54


def box(x0, y0, z0, x1, y1, z1, rgb, transp=0.0):
    v = [(x, -y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    pts = ", ".join("%.4f %.4f %.4f" % (x * U, y * U, z * U) for x, y, z in v)
    faces = "0,1,3,2,-1, 4,6,7,5,-1, 0,4,5,1,-1, 2,3,7,6,-1, 0,2,6,4,-1, 1,5,7,3,-1"
    tr = (" transparency %.2f" % transp) if transp else ""
    return ("Shape { appearance Appearance { material Material { diffuseColor %s%s } }\n"
            " geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n"
            % (rgb, tr, pts, faces))


BLACK, DARK, METAL, BLUE, GREEN, GOLD = "0.1 0.1 0.1", "0.15 0.15 0.15", "0.8 0.8 0.8", "0.1 0.2 0.6", "0.1 0.45 0.15", "0.8 0.65 0.2"


def fuse():
    p, L, Wd, Hh = 22.30, 28.14, 9.80, 13.30
    cx = p / 2
    s = box(cx - L / 2, -Wd / 2, 0.0, cx + L / 2, Wd / 2, Hh - 1.0, BLACK)
    s += box(cx - L / 2 + 0.6, -Wd / 2 + 0.6, Hh - 1.0, cx + L / 2 - 0.6, Wd / 2 - 0.6, Hh, DARK)
    for x in (0.0, p):
        s += box(x - 0.5, -0.5, -5.0, x + 0.5, 0.5, 0.0, METAL)
    return s


SEAT, HDR = 8.5, 2.5      # female socket height (seating plane), male-header body under the module PCB
GPS_H = 12.3              # GY-NEO6MV2 max height above the seating plane (SnapEDA ZC323200)


def frame(x0, y0, z0, x1, y1, z1, w=0.2):
    """wire-frame box (12 thin bars): a height envelope that does not hide the parts inside"""
    s = ""
    for y in (y0, y1):
        for z in (z0, z1):
            s += box(x0, y - w / 2, z - w / 2, x1, y + w / 2, z + w / 2, GOLD)
    for x in (x0, x1):
        for z in (z0, z1):
            s += box(x - w / 2, y0, z - w / 2, x + w / 2, y1, z + w / 2, GOLD)
        for y in (y0, y1):
            s += box(x - w / 2, y - w / 2, z0, x + w / 2, y + w / 2, z1, GOLD)
    return s


def supermini():
    rs = 15.24
    cx = -rs / 2
    top, bot = -1.45, 7 * 2.54 + 3.47  # USB end, antenna end (SnapEDA)
    z = SEAT + HDR                     # module PCB underside
    s = box(cx - 9.0, top, z, cx + 9.0, bot, z + 1.0, BLUE)                       # module PCB 18.00 x 22.70
    s += box(cx - 4.5, top - 1.3, z + 1.0, cx + 4.5, top - 1.3 + 7.35, z + 4.2, METAL)    # USB-C, 1.30 beyond the end
    s += box(cx - 2.5, 7.5, z + 1.0, cx + 2.5, 12.5, z + 1.9, DARK)               # ESP32-C3 chip
    s += box(cx - 5.0, bot - 3.0, z + 1.0, cx + 5.0, bot - 0.5, z + 1.8, BLACK)    # chip antenna area
    for x in (0.0, -rs):
        s += box(x - 1.27, -1.27, SEAT, x + 1.27, 7 * 2.54 + 1.27, z, BLACK)     # male-header bodies
        for i in range(8):                                                         # header pins
            s += box(x - 0.32, i * 2.54 - 0.32, SEAT - 2.0, x + 0.32, i * 2.54 + 0.32, z + 1.5, GOLD)
    return s


def neo6m():
    xa, xb, ya, yb = -1.66, 33.94, -8.966, 17.114      # footprint GY-NEO6MV2 module outline (SnapEDA ZC323200)
    cx, cy = (xa + xb) / 2, (ya + yb) / 2
    z = SEAT + HDR
    s = box(-1.27, -1.27, SEAT, 1.27, 3 * 2.54 + 1.27, z, BLACK)                 # male-header body
    s += box(xa, ya, z, xb, yb, z + 1.2, BLUE)                                    # 26.08 x 35.60 PCB
    s += box(cx - 6.1, cy - 8.0, z + 1.2, cx + 6.1, cy + 8.0, z + 3.6, METAL)      # NEO-6M module
    s += frame(xa, ya, z + 1.2, xb, yb, SEAT + GPS_H)                              # max-height envelope (wire frame)
    for i in range(4):
        s += box(-0.32, i * 2.54 - 0.32, SEAT - 2.0, 0.32, i * 2.54 + 0.32, z + 1.5, GOLD)
    return s


MODELS = {"Fuseholder_5x20mm_EATS_BLX-A.wrl": fuse, "ESP32-C3_SuperMini_Module.wrl": supermini,
          "GY-NEO6MV2_Module.wrl": neo6m}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in MODELS.items():
        with open(os.path.join(out, name), "w", encoding="utf8", newline="\n") as fh:
            fh.write("#VRML V2.0 utf8\n# %s - simplified model, Hardware/tools/models3d.py\n" % name + fn())
        print(name)
