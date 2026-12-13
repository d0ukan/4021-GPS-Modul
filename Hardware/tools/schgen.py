"""Small KiCad 10 schematic writer used for 4021-R01 (HW-001)."""
import math, uuid, copy
from sexp import *

U = 1.27  # grid unit, mm
PROJECT = "ASELGATE_4021"   # HW-048: revision-neutral project name (was ASELGATE_4021-R01)


def uid():
    return str(uuid.uuid4())


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def eff(size=1.27, justify=None, hide=False):
    e = ["effects", ["font", ["size", f(size), f(size)]]]
    if justify:
        e.append(["justify"] + justify.split())
    if hide:
        e.append(["hide", "yes"])
    return e


class LibStore:
    def __init__(self):
        self.syms = {}  # lib_id -> sexp (named lib_id)
        self.local = {}

    def add_local(self, name, sexp):
        self.local[name] = sexp

    def get(self, lib_id):
        if lib_id not in self.syms:
            lib, name = lib_id.split(":")
            if lib == PROJECT:
                s = copy.deepcopy(self.local[name])
            else:
                s = getsym(lib, name)
            s = copy.deepcopy(s)
            s[1] = q(lib_id)
            self.syms[lib_id] = s
        return self.syms[lib_id]


LIBS = LibStore()


def rot_pt(px, py, rot, mirror_x=False):
    # library coords (y up) -> offset in schematic coords (y down)
    if mirror_x:
        py = -py
    r = math.radians(rot)
    rx = px * math.cos(r) - py * math.sin(r)
    ry = px * math.sin(r) + py * math.cos(r)
    return round(rx, 4), round(-ry, 4)


class Comp:
    def __init__(self, sheet, lib_id, ref, value, x, y, rot=0, fields=None, dnp=False,
                 in_bom=True, on_board=True, ref_at=None, val_at=None, unit=1, hide_val=False, variants=None):
        self.sheet = sheet
        self.lib_id = lib_id
        self.ref = ref
        self.value = value
        self.x, self.y = x * U, y * U
        self.rot = rot
        self.fields = fields or {}
        self.dnp = dnp
        self.in_bom = in_bom
        self.on_board = on_board
        self.unit = unit
        self.sym = LIBS.get(lib_id)
        self.pins = [p for p in pins(self.sym) if p["unit"] in (0, unit)]
        self.ref_at = ref_at
        self.val_at = val_at
        self.hide_val = hide_val
        self.variants = variants or {}   # R02 (HW-045): KiCad 10 design variants {name: dnp}
        self.uuid = uid()

    def pin(self, key):
        for p in self.pins:
            if p["num"] == str(key):
                break
        else:
            for p in self.pins:
                if p["name"] == str(key):
                    break
            else:
                raise KeyError((self.ref, key))
        dx, dy = rot_pt(p["x"], p["y"], self.rot)
        return (round((self.x + dx) / U, 3), round((self.y + dy) / U, 3))

    def sexp(self, root_uuid):
        power = self.ref.startswith("#")
        out = ["symbol", ["lib_id", q(self.lib_id)], ["at", f(self.x), f(self.y), f(self.rot)],
               ["unit", str(self.unit)], ["exclude_from_sim", "no"],
               ["in_bom", "yes" if self.in_bom else "no"],
               ["on_board", "yes" if self.on_board else "no"],
               ["dnp", "yes" if self.dnp else "no"], ["uuid", q(self.uuid)]]
        # default field positions
        if self.ref_at:
            rx, ry, rj = self.ref_at
        else:
            rx, ry, rj = self.x / U + 2, self.y / U - 1, "left"
        if self.val_at:
            vx, vy, vj = self.val_at
        else:
            vx, vy, vj = self.x / U + 2, self.y / U + 1, "left"
        fa = str(self.rot) if self.rot in (90, 270) else "0"
        if self.rot != 0:
            rj = vj = "center"
        out.append(["property", q("Reference"), q(self.ref), ["at", f(rx * U), f(ry * U), fa],
                    eff(justify=rj if rj != "center" else None, hide=power)])
        out.append(["property", q("Value"), q(self.value), ["at", f(vx * U), f(vy * U), fa],
                    eff(justify=vj if vj != "center" else None, hide=self.hide_val)])
        for k in ["Footprint", "Datasheet", "Description"]:
            out.append(["property", q(k), q(self.fields.get(k, "")), ["at", f(self.x), f(self.y), "0"],
                        eff(hide=True)])
        for k, v in self.fields.items():
            if k in ("Footprint", "Datasheet", "Description"):
                continue
            out.append(["property", q(k), q(v), ["at", f(self.x), f(self.y), "0"], eff(hide=True)])
        for p in self.pins:
            out.append(["pin", q(p["num"]), ["uuid", q(uid())]])
        path = ["path", q(self.sheet.path(root_uuid)), ["reference", q(self.ref)], ["unit", str(self.unit)]]
        for vn, vdnp in self.variants.items():
            path.append(["variant", ["name", q(vn)], ["dnp", "yes" if vdnp else "no"]])
        out.append(["instances", ["project", q(PROJECT), path]])
        return out


class Sheet:
    def __init__(self, name, filename, page, title_extra=None):
        self.name = name
        self.filename = filename
        self.page = page
        self.uuid = uid()  # sheet-symbol uuid in root (for sub sheets)
        self.file_uuid = uid()
        self.comps = []
        self.wires = []  # list of ((x1,y1),(x2,y2)) in grid units
        self.labels = []
        self.ncs = []
        self.texts = []
        self.sheet_syms = []
        self.pwr_count = 0
        self.is_root = False
        self.extra = []

    def path(self, root_uuid):
        return "/" + root_uuid if self.is_root else "/" + root_uuid + "/" + self.uuid

    def add(self, *a, **k):
        c = Comp(self, *a, **k)
        self.comps.append(c)
        return c

    def pwr(self, kind, x, y, rot=0, hide_val=False, va=None):
        PWR.n += 1
        va_o = va
        lib = {"GND": "power:GND", "+3V3": "power:+3V3", "VIN": PROJECT + ":VIN", "VIN_RAW": PROJECT + ":VIN_RAW", "CHASSIS_GND": PROJECT + ":CHASSIS_GND",
               "PWR_FLAG": "power:PWR_FLAG", "VBUS": "power:VBUS",
               "+3V3_ESP": PROJECT + ":+3V3_ESP", "+3V3_GNSS": PROJECT + ":+3V3_GNSS"}[kind]
        ref = ("#FLG%02d" if kind == "PWR_FLAG" else "#PWR%02d") % PWR.n
        if kind == "GND":
            va = (x, y + 3.2, "center")
        elif kind == "CHASSIS_GND":
            va = (x, y + 5, "center")
        elif kind == "PWR_FLAG":
            va = (x, y - 3.2, "center")
        else:
            va = (x, y - 3, "center")
        if rot in (90, 270):
            va = (x - 5 if rot == 270 else x + 5, y, "center")
        if va_o:
            va = va_o
        c = self.add(lib, ref, kind, x, y, rot, val_at=va, hide_val=hide_val)
        return c

    def wire(self, *pts):
        for a, b in zip(pts, pts[1:]):
            assert a[0] == b[0] or a[1] == b[1], ("non-orthogonal", a, b)
            self.wires.append((tuple(a), tuple(b)))

    def glabel(self, name, x, y, rot=0, shape="bidirectional"):
        self.labels.append(("global_label", name, x, y, rot, shape))

    def label(self, name, x, y, rot=0):
        self.labels.append(("label", name, x, y, rot, None))

    def hlabel(self, name, x, y, rot=0, shape="bidirectional"):
        """Hierarchical label = port of this sheet; matches a sheet pin of the same name on TOP LEVEL (HW-021)."""
        self.labels.append(("hierarchical_label", name, x, y, rot, shape))

    def nc(self, pt):
        self.ncs.append(tuple(pt))

    def text(self, s, x, y, size=1.27, bold=False, justify="left"):
        self.texts.append((s, x, y, size, bold, justify))

    # ---- connectivity helpers
    def _points(self):
        pts = set()
        for c in self.comps:
            for p in c.pins:
                pts.add(c.pin(p["num"]))
        for a, b in self.wires:
            pts.add(a)
            pts.add(b)
        for l in self.labels:
            pts.add((l[2], l[3]))
        return pts

    def finalize(self):
        # split wires at interior points
        pts = self._points()
        changed = True
        while changed:
            changed = False
            nw = []
            for a, b in self.wires:
                split = None
                for p in pts:
                    if p in (a, b):
                        continue
                    if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                        split = p
                        break
                    if a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                        split = p
                        break
                if split:
                    nw += [(a, split), (split, b)]
                    changed = True
                else:
                    nw.append((a, b))
            self.wires = nw
        # junctions: degree >= 3 counting wire ends + pins
        deg = {}
        for a, b in self.wires:
            deg[a] = deg.get(a, 0) + 1
            deg[b] = deg.get(b, 0) + 1
        for c in self.comps:
            for p in c.pins:
                pp = c.pin(p["num"])
                if pp in deg:
                    deg[pp] += 1
        self.junctions = [p for p, d in deg.items() if d >= 3]

    def sexp(self, root_uuid, title_block, extra_children=None):
        self.finalize()
        out = ["kicad_sch", ["version", "20250610"], ["generator", q("eeschema")],
               ["generator_version", q("10.0")], ["uuid", q(self.file_uuid)], ["paper", q("A4")]]
        tb = ["title_block", ["title", q(title_block["title"])], ["date", q(title_block["date"])],
              ["rev", q(title_block["rev"])], ["company", q(title_block["company"])]]
        for i, cmt in enumerate(title_block["comments"], 1):
            tb.append(["comment", str(i), q(cmt)])
        out.append(tb)
        used = []
        for c in self.comps:
            if c.lib_id not in used:
                used.append(c.lib_id)
        out.append(["lib_symbols"] + [LIBS.get(u) for u in used])
        for p in self.junctions:
            out.append(["junction", ["at", f(p[0] * U), f(p[1] * U)], ["diameter", "0"],
                        ["color", "0", "0", "0", "0"], ["uuid", q(uid())]])
        for p in self.ncs:
            out.append(["no_connect", ["at", f(p[0] * U), f(p[1] * U)], ["uuid", q(uid())]])
        for a, b in self.wires:
            out.append(["wire", ["pts", ["xy", f(a[0] * U), f(a[1] * U)], ["xy", f(b[0] * U), f(b[1] * U)]],
                        ["stroke", ["width", "0"], ["type", "default"]], ["uuid", q(uid())]])
        for kind, name, x, y, rot, shape in self.labels:
            just = "left" if rot == 0 else ("right" if rot == 180 else "left")
            if kind == "global_label":
                out.append(["global_label", q(name), ["shape", shape], ["at", f(x * U), f(y * U), str(rot)],
                            ["fields_autoplaced", "yes"], eff(justify=just), ["uuid", q(uid())],
                            ["property", q("Intersheetrefs"), q("${INTERSHEET_REFS}"),
                             ["at", f(x * U), f(y * U), "0"], eff(justify=just, hide=True)]])
            elif kind == "hierarchical_label":
                out.append(["hierarchical_label", q(name), ["shape", shape], ["at", f(x * U), f(y * U), str(rot)],
                            eff(justify=just), ["uuid", q(uid())]])
            else:
                out.append(["label", q(name), ["at", f(x * U), f(y * U), str(rot)],
                            eff(justify=just + " bottom"), ["uuid", q(uid())]])
        for s, x, y, size, bold, justify in self.texts:
            e = ["effects", ["font", ["size", f(size), f(size)]] + ([["bold", "yes"]] if bold else []),
                 ["justify", justify, "top"]]
            out.append(["text", q(s), ["exclude_from_sim", "no"], ["at", f(x * U), f(y * U), "0"], e,
                        ["uuid", q(uid())]])
        out += self.extra
        if extra_children:
            out += extra_children
        for c in self.comps:
            out.append(c.sexp(root_uuid))
        if self.is_root:
            out.append(["sheet_instances", ["path", q("/"), ["page", q(str(self.page))]]])
        out.append(["embedded_fonts", "no"])
        return out


class _P:
    n = 0


PWR = _P()


def sheet_symbol(sub, x, y, w, h, root_uuid, pins=()):
    """Sheet symbol in grid units. pins = [(name, shape, side 'L'/'R', y)] -> sheet pins on the left/right edge."""
    pin_sx = []
    for name, shape, side, py in pins:
        px, ang, just = (x, "180", "left") if side == "L" else (x + w, "0", "right")
        pin_sx.append(["pin", q(name), shape, ["at", f(px * U), f(py * U), ang], ["uuid", q(uid())],
                       eff(justify=just)])
    return ["sheet", ["at", f(x * U), f(y * U)], ["size", f(w * U), f(h * U)],
            ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"], ["dnp", "no"],
            ["fields_autoplaced", "yes"], ["stroke", ["width", "0.1524"], ["type", "solid"]],
            ["fill", ["color", "0", "0", "0", "0.0000"]], ["uuid", q(sub.uuid)],
            ["property", q("Sheetname"), q(sub.name), ["at", f(x * U), f(y * U - 0.7), "0"],
             eff(justify="left bottom")],
            ["property", q("Sheetfile"), q(sub.filename), ["at", f(x * U), f((y + h) * U + 0.6), "0"],
             eff(justify="left top")]] + pin_sx + [
            ["instances", ["project", q(PROJECT), ["path", q("/" + root_uuid), ["page", q(str(sub.page))]]]]]


# ---------------------------------------------------------------- documentation-sheet graphics (mm, HW-021)
def mtext(s, x, y, size=1.27, bold=False, h="left", v="top"):
    """Free text at absolute mm position (Cover / Contents / TOP LEVEL graphics; not on the wire grid)."""
    font = ["font", ["size", f(size), f(size)]] + ([["bold", "yes"]] if bold else [])
    j = ["justify"] + [t for t in (h if h != "center" else None, v if v != "center" else None) if t]
    e = ["effects", font] + ([j] if len(j) > 1 else [])
    return ["text", q(s), ["exclude_from_sim", "no"], ["at", f(x), f(y), "0"], e, ["uuid", q(uid())]]


def mline(pts, dash=False, width=0):
    return ["polyline", ["pts"] + [["xy", f(px), f(py)] for px, py in pts],
            ["stroke", ["width", f(width)], ["type", "dash" if dash else "solid"]], ["uuid", q(uid())]]


def mrect(x1, y1, x2, y2, dash=False, width=0):
    return ["rectangle", ["start", f(x1), f(y1)], ["end", f(x2), f(y2)],
            ["stroke", ["width", f(width)], ["type", "dash" if dash else "solid"]], ["fill", ["type", "none"]],
            ["uuid", q(uid())]]


def mimage(png_path, cx, cy, box_w, box_h, max_px=1200):
    """Embed a PNG centred at (cx, cy) mm, scaled to fit box_w x box_h mm (aspect kept). The image is re-encoded at
    300 PPI (KiCad's size basis) and down-sampled to <= max_px wide to keep the schematic file small."""
    import base64, io
    from PIL import Image
    im = Image.open(png_path).convert("RGBA")
    if im.width > max_px:
        im = im.resize((max_px, round(im.height * max_px / im.width)), Image.LANCZOS)
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, im).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG", dpi=(300, 300), optimize=True)
    nat_w, nat_h = im.width / 300 * 25.4, im.height / 300 * 25.4
    sc = min(box_w / nat_w, box_h / nat_h)
    b64 = base64.b64encode(buf.getvalue()).decode()
    chunks = [q(b64[i:i + 76]) for i in range(0, len(b64), 76)]
    img = ["image", ["at", f(cx), f(cy)], ["scale", "%.6f" % sc], ["uuid", q(uid())], ["data"] + chunks]
    return img, (nat_w * sc, nat_h * sc)
