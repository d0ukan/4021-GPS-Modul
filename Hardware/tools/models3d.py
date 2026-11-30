"""Simplified VRML 3D models for ASELGATE_4021-R01 project footprints (LAY-34). All coordinates are in the footprint's
own frame (mm, Y down as in KiCad, Z up from the board top); KiCad VRML unit = 0.1 inch and VRML +Y = footprint -Y.

- Fuseholder_5x20mm_EATS_BLX-A.wrl: EATS drawing C55232906, body 28.14 x 9.80 x 13.30, pitch 22.30, pins centred
  (4.90 of 9.80), 5.0 mm long. Origin = pin 1.
- ESP32-C3_SuperMini_Module.wrl: envelope of the module on 8.5 mm female headers: PCB 22.52 x 18.00 x 1.0 at
  z 8.5, USB-C block 8.94 x 7.35 x 3.2 at the USB end (1.0 mm overhang), chip/shield and antenna blocks;
  about 4.2 mm thick. Origin = J2 pin 1 (5V), module outline as footprint ESP32-C3_SuperMini_Socket_5V-Row_Outline.
  Outline values unverified (OPEN-02).
- GY-NEO6MV2_Module_PLACEHOLDER.wrl: 25 x 35 placeholder PCB 1.2 mm at z 8.5 with a 16 x 12.2 component block and a
  component envelope so that the total module height is 6.0 mm. Origin = J4 pin 1. UNVERIFIED (OPEN-02).
Usage: python models3d.py <3dshapes dir>
"""
import os, sys

U = 1 / 2.54


def box(x0, y0, z0, x1, y1, z1, rgb):
    v = [(x, -y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    pts = ", ".join("%.4f %.4f %.4f" % (x * U, y * U, z * U) for x, y, z in v)
    faces = "0,1,3,2,-1, 4,6,7,5,-1, 0,4,5,1,-1, 2,3,7,6,-1, 0,2,6,4,-1, 1,5,7,3,-1"
    return ("Shape { appearance Appearance { material Material { diffuseColor %s } }\n"
            " geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ %s ] } coordIndex [ %s ] } }\n"
            % (rgb, pts, faces))


BLACK, DARK, METAL, BLUE, GREEN, GOLD = "0.1 0.1 0.1", "0.15 0.15 0.15", "0.8 0.8 0.8", "0.1 0.2 0.6", "0.1 0.45 0.15", "0.8 0.65 0.2"


def fuse():
    p, L, Wd, Hh = 22.30, 28.14, 9.80, 13.30
    cx = p / 2
    s = box(cx - L / 2, -Wd / 2, 0.0, cx + L / 2, Wd / 2, Hh - 1.0, BLACK)
    s += box(cx - L / 2 + 0.6, -Wd / 2 + 0.6, Hh - 1.0, cx + L / 2 - 0.6, Wd / 2 - 0.6, Hh, DARK)
    for x in (0.0, p):
        s += box(x - 0.5, -0.5, -5.0, x + 0.5, 0.5, 0.0, METAL)
    return s


def supermini():
    rs, z = 15.24, 8.5
    cx = -rs / 2
    top = (17.78 - 22.52) / 2          # USB-C end
    bot = top + 22.52                  # antenna end
    s = box(cx - 9.0, top, z, cx + 9.0, bot, z + 1.0, BLUE)                       # module PCB
    s += box(cx - 4.47, top - 1.0, z + 1.0, cx + 4.47, top - 1.0 + 7.35, z + 4.2, METAL)   # USB-C receptacle
    s += box(cx - 2.5, 8.0, z + 1.0, cx + 2.5, 13.0, z + 1.9, DARK)               # ESP32-C3 chip
    s += box(cx - 5.0, bot - 3.5, z + 1.0, cx + 5.0, bot - 1.0, z + 1.8, BLACK)    # chip antenna area
    for i in range(8):                                                             # header pins
        for x in (0.0, -rs):
            s += box(x - 0.32, i * 2.54 - 0.32, z - 2.0, x + 0.32, i * 2.54 + 0.32, z, GOLD)
    return s


def neo6m():
    z, cy = 8.5, 1.5 * 2.54
    s = box(-2.0, cy - 12.5, z, 33.0, cy + 12.5, z + 1.2, BLUE)                   # 25 x 35 placeholder PCB
    s += box(9.0, cy - 6.1, z + 1.2, 25.0, cy + 6.1, z + 3.6, METAL)               # NEO-6M module
    s += box(26.0, cy - 6.0, z + 1.2, 32.0, cy + 6.0, z + 6.0, DARK)               # envelope (battery, u.FL, cable)
    for i in range(4):
        s += box(-0.32, i * 2.54 - 0.32, z - 2.0, 0.32, i * 2.54 + 0.32, z, GOLD)
    return s


MODELS = {"Fuseholder_5x20mm_EATS_BLX-A.wrl": fuse, "ESP32-C3_SuperMini_Module.wrl": supermini,
          "GY-NEO6MV2_Module_PLACEHOLDER.wrl": neo6m}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn in MODELS.items():
        with open(os.path.join(out, name), "w", encoding="utf8", newline="\n") as fh:
            fh.write("#VRML V2.0 utf8\n# %s - simplified model, Hardware/tools/models3d.py\n" % name + fn())
        print(name)
