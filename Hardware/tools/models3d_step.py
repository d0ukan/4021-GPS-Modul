"""STEP twins of the simplified VRML models in models3d.py (HW-039), so the board STEP export carries the F1 holder
and the two module bodies (kicad-cli --subst-models uses <name>.step next to <name>.wrl).
Same boxes as models3d.py; STEP is in mm, footprint frame with +Y = footprint -Y, Z up from the board top.
Run with FreeCAD's command line (FreeCAD 1.0):
  "C:\\Program Files\\FreeCAD 1.0\\bin\\freecadcmd.exe" models3d_step.py   (writes into ../ASELGATE_4021-R01.3dshapes)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
sys.path.insert(0, HERE)
import FreeCAD, Part, Import  # noqa: E402
import models3d  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "ASELGATE_4021-R01.3dshapes")
_boxes = []


def _box(x0, y0, z0, x1, y1, z1, rgb, transp=0.0):
    xa, xb = sorted((x0, x1))
    ya, yb = sorted((-y0, -y1))
    za, zb = sorted((z0, z1))
    _boxes.append(Part.makeBox(xb - xa, yb - ya, zb - za, FreeCAD.Vector(xa, ya, za)))
    return ""


models3d.box = _box
for name, fn in models3d.MODELS.items():
    _boxes.clear()
    fn()
    doc = FreeCAD.newDocument("m")
    obj = doc.addObject("Part::Feature", "body")
    obj.Shape = Part.makeCompound(_boxes)
    path = os.path.join(OUT, name[:-4] + ".step")
    Import.export([obj], path)
    FreeCAD.closeDocument(doc.Name)
    print(path, len(_boxes), "boxes")
