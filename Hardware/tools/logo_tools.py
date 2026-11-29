"""Logo helpers for ASELGATE_4021-R01 (HW-007).
1) wks_logo(svg, wks, ...): render the document logo SVG to PNG and embed it into the .kicad_wks title block.
2) pcb_logo_fp(svg, out_mod): convert the DOU-02-PCB.svg path (M/H/V/C/Z, even-odd) into F.SilkS fp_poly
   polygons (holes joined by zero-width keyhole bridges) and write a KiCad footprint.
Usage: python logo_tools.py <repo root> <Hardware dir> <project name>
"""
import re, sys, os, uuid

# ---------------------------------------------------------------- SVG path parsing
def parse_path(d, nseg=10):
    toks = re.findall(r"[MHVCLZmhvclz]|-?\d+(?:\.\d+)?", d)
    subs, cur, i, cmd = [], [], 0, None
    x = y = 0.0
    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                if cur:
                    subs.append(cur)
                cur = []
            continue
        if cmd == "M":
            if cur:
                subs.append(cur)
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            cur = [(x, y)]
            cmd = "L"
        elif cmd == "L":
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
            cur.append((x, y))
        elif cmd == "H":
            x = float(toks[i]); i += 1
            cur.append((x, y))
        elif cmd == "V":
            y = float(toks[i]); i += 1
            cur.append((x, y))
        elif cmd == "C":
            p = [float(v) for v in toks[i:i + 6]]; i += 6
            x0, y0 = x, y
            for k in range(1, nseg + 1):
                t_ = k / nseg
                a, b, c, e = (1 - t_) ** 3, 3 * (1 - t_) ** 2 * t_, 3 * (1 - t_) * t_ ** 2, t_ ** 3
                cur.append((a * x0 + b * p[0] + c * p[2] + e * p[4], a * y0 + b * p[1] + c * p[3] + e * p[5]))
            x, y = p[4], p[5]
        else:
            raise ValueError(cmd)
    if cur:
        subs.append(cur)
    # drop duplicate closing points
    out = []
    for s in subs:
        if len(s) > 1 and abs(s[0][0] - s[-1][0]) < 1e-9 and abs(s[0][1] - s[-1][1]) < 1e-9:
            s = s[:-1]
        out.append(s)
    return out


def area(r):
    return 0.5 * sum(r[i][0] * r[(i + 1) % len(r)][1] - r[(i + 1) % len(r)][0] * r[i][1] for i in range(len(r)))


def inside(pt, r):
    x, y = pt
    c = False
    for i in range(len(r)):
        x1, y1 = r[i]; x2, y2 = r[(i + 1) % len(r)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def insert_top_point(ring, xq):
    """Return ring rotated to start at a new vertex on its top-most horizontal edge at x=xq."""
    ymin = min(p[1] for p in ring)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        if abs(a[1] - ymin) < 1e-9 and abs(b[1] - ymin) < 1e-9 and min(a[0], b[0]) < xq < max(a[0], b[0]):
            return [(xq, ymin)] + ring[i + 1:] + ring[:i + 1]
    raise ValueError("no top edge at x=%s" % xq)


def build_regions(subs):
    """Even-odd: depth of each subpath = number of other subpaths containing it."""
    depth = []
    for i, s in enumerate(subs):
        depth.append(sum(1 for j, o in enumerate(subs) if j != i and inside(s[0], o) and abs(area(o)) > abs(area(s))))
    polys = []
    for i, s in enumerate(subs):
        if depth[i] % 2:
            continue  # hole
        holes = [subs[j] for j in range(len(subs)) if depth[j] == depth[i] + 1 and inside(subs[j][0], s)]
        polys.append((s, holes))
    return polys


def keyhole(outer, holes):
    if area(outer) < 0:
        outer = outer[::-1]
    ring = list(outer)
    for h in sorted(holes, key=lambda h: min(p[0] for p in h)):
        if area(h) > 0:
            h = h[::-1]
        ymin = min(p[1] for p in h)
        xq = None
        for i in range(len(h)):
            a, b = h[i], h[(i + 1) % len(h)]
            if abs(a[1] - ymin) < 1e-9 and abs(b[1] - ymin) < 1e-9 and abs(a[0] - b[0]) > 2:
                xq = round((a[0] + b[0]) / 2)
                break
        hr = insert_top_point(h, xq)
        # find outer top edge point at same x (outer top edge y = its ymin)
        oy = min(p[1] for p in ring)
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            if abs(a[1] - oy) < 1e-9 and abs(b[1] - oy) < 1e-9 and min(a[0], b[0]) < xq < max(a[0], b[0]):
                bridge = [(xq, oy)] + hr + [hr[0], (xq, oy)]
                ring = ring[:i + 1] + bridge + ring[i + 1:]
                break
        else:
            raise ValueError("bridge not found")
    return ring


def pcb_logo_fp(svg_path, out_mod, name, w_mm=6.0, h_mm=2.2):
    s = open(svg_path, encoding="utf8").read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    d = re.search(r'\bd="([^"]+)"', s).group(1)
    sx, sy = w_mm / vb[2], h_mm / vb[3]
    assert abs(sx - sy) < 1e-6
    polys = build_regions(parse_path(d))
    out = []
    for outer, holes in polys:
        ring = keyhole(outer, holes) if holes else (outer if area(outer) > 0 else outer[::-1])
        pts = " ".join("(xy %.4f %.4f)" % ((x - vb[2] / 2) * sx, (y - vb[3] / 2) * sy) for x, y in ring)
        out.append('\t(fp_poly\n\t\t(pts %s)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n'
                   '\t\t(layer "F.SilkS")\n\t\t(uuid "%s")\n\t)\n' % (pts, uuid.uuid4()))
    hdr = ('(footprint "%s"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "10.0")\n'
           '\t(layer "F.Cu")\n\t(descr "DOU-02 stamp logo %.2f x %.2f mm, filled plate with cut-out letters, top silkscreen; '
           'from Hardware-Library/logos/DOU-02-PCB.svg (min web 0.20 mm, letter stroke 0.33 mm)")\n'
           '\t(tags "logo DOU")\n'
           '\t(property "Reference" "G***"\n\t\t(at 0 -2 0)\n\t\t(layer "F.SilkS")\n\t\t(hide yes)\n\t\t(uuid "%s")\n'
           '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n'
           '\t(property "Value" "DOU-02_Logo"\n\t\t(at 0 2 0)\n\t\t(layer "F.Fab")\n\t\t(hide yes)\n\t\t(uuid "%s")\n'
           '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n'
           '\t(attr board_only exclude_from_pos_files exclude_from_bom)\n'
           % (name, w_mm, h_mm, uuid.uuid4(), uuid.uuid4()))
    with open(out_mod, "w", encoding="utf8", newline="\n") as fh:
        fh.write(hdr + "".join(out) + "\t(embedded_fonts no)\n)\n")
    return len(out)


def wks_logo(svg_path, wks_in, wks_out, png_out, width_mm=15.0, pos=(10.0, 34.0)):
    import pymupdf
    doc = pymupdf.open(svg_path)
    page = doc[0]
    zoom = 4.0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=True)
    pix.save(png_out)
    data = open(png_out, "rb").read()
    px_w = pix.width
    # KiCad drawing-sheet bitmaps default to 300 PPI -> natural width px/300 in
    scale = width_mm / (px_w / 300.0 * 25.4)
    lines = []
    for i in range(0, len(data), 32):
        lines.append('      (data "%s")' % " ".join("%02X" % b for b in data[i:i + 32]))
    bmp = ('  (bitmap (name "DOU-02 logo") (pos %.2f %.2f) (scale %.4f)\n    (pngdata\n%s\n    )\n  )\n'
           % (pos[0], pos[1], scale, "\n".join(lines)))
    src = open(wks_in, encoding="utf8").read().rstrip()
    assert src.endswith(")")
    src = re.sub(r'\n  \(bitmap \(name "DOU-02 logo"\).*?\n  \)\n', "\n", src + "\n", flags=re.S).rstrip()
    out = src[:-1].rstrip() + "\n" + bmp + ")\n"
    open(wks_out, "w", encoding="utf8", newline="\n").write(out)
    return px_w, pix.height, scale


if __name__ == "__main__":
    repo, hw, proj = sys.argv[1], sys.argv[2], sys.argv[3]
    pretty = os.path.join(hw, proj + ".pretty")
    os.makedirs(pretty, exist_ok=True)
    n = pcb_logo_fp(os.path.join(repo, "Hardware-Library/logos/DOU-02-PCB.svg"),
                    os.path.join(pretty, "DOU-02_Logo_6.0x2.2mm.kicad_mod"), "DOU-02_Logo_6.0x2.2mm")
    print("logo polys", n)
    print("wks", wks_logo(os.path.join(repo, "Hardware-Library/logos/DOU-02-Logo.svg"),
                          os.path.join(repo, "Hardware-Library/sheet-templates/hfa-title-block.kicad_wks"),
                          os.path.join(hw, "hfa-title-block.kicad_wks"),
                          os.path.join(os.path.dirname(os.path.abspath(__file__)), "DOU-02-Logo.png")))
