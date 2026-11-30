"""ASSY and FAB drawing PDFs for ASELGATE_4021-R01 (HW-039, section 09 REL-03/05, assembly-drawing.md, fab-notes.md).

Inputs (made by kicad-cli from a scratch copy of the board with the title block filled, see the HW-039 notes):
  <work>/ASSY_frame.pdf, <work>/FAB_frame.pdf   A4 frame + hfa-title-block (logo, Sheet name, Code, Variant, ...)
  <work>/fab_noref.pdf   F.Fab + Edge.Cuts, no refdes/values (KiCad plots page coordinates = board mm)
  <work>/edge_mask.pdf   Edge.Cuts + F.Mask (FAB view)
  <work>/pads.json       footprint data from pcbnew (position, pad 1, courtyard bbox)
  <work>/PTH.drl, <work>/NPTH.drl   Excellon drill files of the release
Usage: python drawings.py <work dir> <out dir>
The board is drawn at 2:1 inside the frame; notes are bilingual (English first, then Turkish).
"""
import json, os, re, sys
import pymupdf

W, OUT = sys.argv[1], sys.argv[2]
PT = 72 / 25.4
FONT = 'C:/Windows/Fonts/DejaVuSans.ttf'
FONTB = 'C:/Windows/Fonts/DejaVuSans-Bold.ttf'
PRE = 'ASELGATE_4021-R01'
d = json.load(open(os.path.join(W, 'pads.json')))
EX0, EY0, EX1, EY1 = [v + o for v, o in zip(d['_edge'], (0.05, 0.05, -0.05, -0.05))]  # outline centre line (bbox incl. 0.1 line)
SC = 2.0
CLIP = (86.0, 97.0, 165.0, 161.0)                     # board mm region placed on paper (incl. J1 overhang)
OX, OY = 16.0, 22.0                                   # paper mm of CLIP top-left
RED, BLUE, GREY, BLACK = (0.8, 0.0, 0.0), (0.0, 0.25, 0.65), (0.45, 0.45, 0.45), (0, 0, 0)


def P(x, y):
    """board mm -> paper point"""
    return pymupdf.Point((OX + (x - CLIP[0]) * SC) * PT, (OY + (y - CLIP[1]) * SC) * PT)


def Q(x, y):
    """paper mm -> point"""
    return pymupdf.Point(x * PT, y * PT)


class Page:
    def __init__(self, frame):
        self.doc = pymupdf.open(frame)
        self.pg = self.doc[0]
        self.pg.insert_font(fontname='dv', fontfile=FONT)
        self.pg.insert_font(fontname='dvb', fontfile=FONTB)

    def place(self, src):
        s = pymupdf.open(src)
        r = pymupdf.Rect(P(CLIP[0], CLIP[1]), P(CLIP[2], CLIP[3]))
        self.pg.show_pdf_page(r, s, 0, clip=pymupdf.Rect(CLIP[0] * PT, CLIP[1] * PT, CLIP[2] * PT, CLIP[3] * PT))

    def text(self, pt, s, size=2.2, color=BLACK, bold=False, rotate=0, center=False):
        """size in paper mm (cap height ~0.7 of it); pt = baseline start (or centre if center)."""
        fs = size * PT
        f = pymupdf.Font(fontfile=FONTB if bold else FONT)
        if center:
            w = f.text_length(s, fontsize=fs)
            if rotate == 90:
                pt = pymupdf.Point(pt.x + fs * 0.35, pt.y + w / 2)
            else:
                pt = pymupdf.Point(pt.x - w / 2, pt.y + fs * 0.35)
        self.pg.insert_text(pt, s, fontsize=fs, fontname='dvb' if bold else 'dv', color=color, rotate=rotate)
        return f.text_length(s, fontsize=fs) / PT

    def para(self, x, y, lines, size=2.1, lead=1.35, width=None):
        """lines: list of (text, style) with style '', 'b', 'tr' (Turkish line, blue), '-' (gap). Returns new y."""
        for s, st in lines:
            if st == '-':
                y += size * 0.6
                continue
            col = BLUE if st == 'tr' else BLACK
            for chunk in wrap(s, size, width) if width else [s]:
                y += size * lead
                self.text(Q(x, y), chunk, size, col, bold=(st == 'b'))
        return y

    def line(self, a, b, color=BLACK, w=0.18, dashes=None):
        self.pg.draw_line(a, b, color=color, width=w * PT, dashes=dashes)

    def arrow(self, a, b, color=BLACK, w=0.15, head=1.4):
        import math
        self.line(a, b, color, w)
        ang = math.atan2(b.y - a.y, b.x - a.x)
        h = head * PT
        for s in (-1, 1):
            c = pymupdf.Point(b.x - h * math.cos(ang + s * 0.35), b.y - h * math.sin(ang + s * 0.35))
            self.line(b, c, color, w)

    def dim_h(self, x0, x1, yb, yd, label, color=BLACK):
        """horizontal dimension between board x0..x1 (extension lines from board y yb to dimension line at paper y yd)"""
        a, b = P(x0, yb), P(x1, yb)
        yd *= PT
        for p in (a, b):
            self.line(p, pymupdf.Point(p.x, yd + (1.2 * PT if yd > p.y else -1.2 * PT)), color, 0.12)
        m = pymupdf.Point((a.x + b.x) / 2, yd)
        self.arrow(m, pymupdf.Point(a.x, yd), color)
        self.arrow(m, pymupdf.Point(b.x, yd), color)
        self.text(pymupdf.Point(m.x, yd - 1.6 * PT), label, 2.2, color, center=True)

    def dim_v(self, y0, y1, xb, xd, label, color=BLACK):
        a, b = P(xb, y0), P(xb, y1)
        xd *= PT
        for p in (a, b):
            self.line(p, pymupdf.Point(xd + (1.2 * PT if xd > p.x else -1.2 * PT), p.y), color, 0.12)
        m = pymupdf.Point(xd, (a.y + b.y) / 2)
        self.arrow(m, pymupdf.Point(xd, a.y), color)
        self.arrow(m, pymupdf.Point(xd, b.y), color)
        self.text(pymupdf.Point(xd + 1.6 * PT, m.y), label, 2.2, color, rotate=90, center=True)

    def save(self, path):
        self.doc.save(path, garbage=3, deflate=True)


def wrap(s, size, width):
    f = pymupdf.Font(fontfile=FONT)
    out, cur = [], ''
    for w in s.split(' '):
        t = (cur + ' ' + w).strip()
        if f.text_length(t, fontsize=size * PT) / PT > width and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    return out + [cur]


def redact_fab(src, dst):
    """Remove the footprints' own helper texts (they overlap at this scale); labels are drawn here instead."""
    doc = pymupdf.open(src)
    pg = doc[0]
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip():
                    pg.add_redact_annot(pymupdf.Rect(s['bbox']))
    pg.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    doc.save(dst)


# ----------------------------------------------------------------------------------------------- ASSY
PLACED_BY_HAND = {'J1': (99.0, 146.5, 0), 'J2': (150.4, 113.0, 90), 'J3': (139.3, 113.0, 90), 'J4': (121.7, 102.6, 0),
                  'J5': (121.3, 154.5, 0), 'F1': (122.6, 143.6, 0), 'H1': (104.0, 149.6, 0), 'H2': (158.3, 149.6, 0),
                  'H3': (104.0, 108.6, 0), 'H4': (158.3, 108.3, 0),
                  'D1': (137.1, 130.7, 0), 'D2': (133.3, 123.1, 90), 'D4': (160.9, 144.1, 0), 'D5': (160.9, 131.6, 0),
                  'D6': (160.9, 137.85, 0),
                  # HW-041 MFG40-02: clear of the M2 module outline / mounting-hole circles, with leader lines
                  'C10': (113.9, 135.95, 0, 1.8, True), 'C13': (128.2, 101.55, 0, 1.8, True),
                  'C14': (131.2, 101.55, 0, 1.8, True), 'U1': (119.4, 116.1, 0, 2.2, False)}
NOT_PLACED = {'TP1', 'TP2', 'TP3', 'TP4', 'TP5', 'TP6', 'TP7', 'TP8', 'TP9', 'H1', 'H2', 'H3', 'H4', 'LOGO1'}
POL_NOTE = {'D1': 'K', 'D2': 'K', 'D4': 'K', 'D5': 'K', 'D6': 'K', 'C1': '+'}


def assy():
    pg = Page(os.path.join(W, 'ASSY_frame.pdf'))
    fab = os.path.join(W, 'fab_clean.pdf')
    redact_fab(os.path.join(W, 'fab_noref.pdf'), fab)
    pg.place(fab)
    pg.text(Q(14, 17), 'ASSEMBLY DRAWING - TOP VIEW (component side), scale 2:1', 3.0, bold=True)
    pg.text(Q(14, 20.6), 'MONTAJ RESMİ - ÜST GÖRÜNÜŞ (komponent yüzü), ölçek 2:1', 2.4, BLUE)
    # designators
    for ref, v in d.items():
        if ref.startswith('_') or ref == 'LOGO1':
            continue
        if ref in PLACED_BY_HAND:
            x, y, rot, size, lead = (PLACED_BY_HAND[ref] + (2.6, False))[:5]
            pg.text(P(x, y), ref, size, BLACK, bold=True, rotate=rot, center=True)
            if lead:
                bx0, by0, bx1, by1 = v['bbox']
                tx, ty = min(max(x, bx0 + 0.3), bx1 - 0.3), by0 + 0.35 if y < by0 else by1 - 0.35
                ly = y + 0.55 if y < by0 else y - 0.55
                pg.line(P(x, ly), P(tx, ty), GREY, 0.12)
            continue
        x0, y0, x1, y1 = v['bbox']
        w, h = x1 - x0, y1 - y0
        rot = 90 if h > w * 1.15 else 0
        long_, short = (h, w) if rot else (w, h)
        f = pymupdf.Font(fontfile=FONTB)
        size = min(2.6, short * SC * 0.62, long_ * SC * 0.85 / max(1e-3, f.text_length(ref, 1) * 0.72 / 0.70) * 0.70)
        size = max(size, 1.5)
        pg.text(P((x0 + x1) / 2, (y0 + y1) / 2), ref, size, GREY if ref.startswith('TP') else BLACK, bold=True,
                rotate=rot, center=True)
    # pin 1 / polarity marks
    for ref, v in d.items():
        if ref.startswith('_') or ref in NOT_PLACED or not v['pad1'] or ref[0] not in 'UDJ' and ref != 'C1':
            continue
        x, y, _ = v['pad1'][0]
        pg.pg.draw_circle(P(x, y), 0.32 * SC * PT, color=RED, fill=RED)
    # user-supplied modules / hand-fitted fuse
    j2, j4 = d['J2']['bbox'], d['J4']['bbox']
    for bb, tag, tx, ty in ((j2, 'M1', 144.7, 116.2), (j4, 'M2', 112.6, 101.9)):
        pg.pg.draw_rect(pymupdf.Rect(P(bb[0], bb[1]), P(bb[2], bb[3])), color=BLUE, width=0.35 * PT, dashes='[4 2] 0')
        r = pymupdf.Rect(P(tx - 2.2, ty - 1.1), P(tx + 2.2, ty + 1.1))
        pg.pg.draw_rect(r, color=BLUE, fill=(1, 1, 1), width=0.3 * PT)
        pg.text(P(tx, ty), tag, 2.6, BLUE, bold=True, center=True)
    pg.text(P(144.7, 119.6), 'USER-SUPPLIED / DNP', 1.9, BLUE, center=True)
    pg.text(P(144.7, 121.3), 'ESP32-C3 SuperMini', 1.9, BLUE, center=True)
    pg.text(P(122.6, 148.2), 'FC1 fuse: hand-inserted (DNP)', 1.9, BLUE, center=True)
    # dimensions (board mm values from the outline)
    pg.dim_h(EX0, EX1, EY0, OY - 0.5 + 0.0, '%.2f' % (EX1 - EX0))
    pg.dim_v(EY0, EY1, EX1, OX + (EX1 - CLIP[0]) * SC + 7, '%.2f' % (EY1 - EY0))
    fl = EX0 - 5.25
    yb = OY + (EY1 - CLIP[1]) * SC + 6
    pg.dim_h(fl, EX0, 150.5, yb, '5.25')
    pg.dim_h(EX0 - 11.25, EX0, 152.0, yb + 7, '11.25')
    pg.text(Q(OX + 1, yb + 11.5), 'J1 flange / D-shell tip beyond the PCB edge', 1.9, BLACK)
    pg.text(Q(OX + 1, yb + 14.0), 'J1 flanş / D-gövde ucu PCB kenarı dışında', 1.9, BLUE)
    pg.dim_h(d['H2']['pos'][0], EX1, EY1, yb, '%.2f' % (EX1 - d['H2']['pos'][0]))
    # legend
    lx, ly = OX + 66, yb - 1.5
    pg.pg.draw_circle(Q(lx + 1, ly), 0.32 * SC * PT, color=RED, fill=RED)
    pg.text(Q(lx + 3, ly + 0.7), 'Pin 1 of U, J / cathode (K) of D1, D2, D4-D6 / + of C1', 2.0)
    pg.text(Q(lx + 3, ly + 3.4), 'U, J pin 1 / D1, D2, D4-D6 katot (K) / C1 +', 2.0, BLUE)
    pg.pg.draw_rect(pymupdf.Rect(Q(lx - 0.5, ly + 5.3), Q(lx + 2.5, ly + 7.3)), color=BLUE, width=0.35 * PT, dashes='[4 2] 0')
    pg.text(Q(lx + 3, ly + 7.0), 'User-supplied module outline (not placed by PCBA)', 2.0)
    pg.text(Q(lx + 3, ly + 9.7), 'Kullanıcı modül sınırı (PCBA yerleştirmez)', 2.0, BLUE)
    pg.text(Q(lx + 0.0, ly + 13.0), 'TPx (grey): bare test pads, H1-H4: M3 holes - no parts', 2.0, GREY)
    pg.text(Q(lx + 0.0, ly + 15.7), 'TPx (gri): çıplak test pedleri, H1-H4: M3 delikleri - parça yok', 2.0, BLUE)
    # notes
    notes = [
        ('NOTES', 'b'),
        ('1. Top-side assembly only. Bottom side has no components; no bottom view (not mirrored, not needed).', ''),
        ('Sadece üst yüz montaj. Alt yüzde parça yok; alt görünüş yok (aynalanmamış, gerekmez).', 'tr'),
        ('-', '-'),
        ('2. PCBA (JLCPCB) places all SMD and THT parts of the BOM: 39 parts, incl. J1, J2-J5 sockets/header, F1 holder.', ''),
        ('PCBA (JLCPCB) BOM\'daki tüm SMD ve THT parçaları yerleştirir: 39 parça (J1, J2-J5, F1 dahil).', 'tr'),
        ('-', '-'),
        ('3. USER-SUPPLIED, hand-fitted after PCBA (DNP, not in PnP): M1 ESP32-C3 SuperMini on J2/J3, USB-C at the top '
         'board edge; M2 GY-NEO6MV2 on J4, VCC = J4 pin 1; FC1 500 mA fast 5x20 fuse into F1.', ''),
        ('KULLANICI TEMİNİ, PCBA sonrası elle takılır (DNP, PnP\'de yok): M1 ESP32-C3 SuperMini J2/J3\'e, USB-C üst '
         'kenarda; M2 GY-NEO6MV2 J4\'e, VCC = J4 pin 1; FC1 500 mA hızlı 5x20 sigorta F1\'e.', 'tr'),
        ('-', '-'),
        ('4. Variants: Full = M1 + M2; A (ASELGATE_4021-AV-R01) = M1 not fitted; B (ASELGATE_4021-BV-R01) = M2 not '
         'fitted. PCBA content is the same for all variants.', ''),
        ('Varyantlar: Full = M1 + M2; A = M1 takılmaz; B = M2 takılmaz. PCBA içeriği tüm varyantlarda aynı.', 'tr'),
        ('-', '-'),
        ('5. J1 DA-15 male R/A overhangs the left edge (flange 5.25 mm, D-shell tip 11.25 mm). Use the 4-40 jack '
         'screws when mated. Check pin 1 and pins 1, 2, 7, 15 continuity before first power-up.', ''),
        ('J1 DA-15 erkek sol kenardan taşar (flanş 5,25 mm, uç 11,25 mm). Takılıyken 4-40 vidaları kullanın. '
         'İlk enerjiden önce pin 1 ve 1, 2, 7, 15 sürekliliğini kontrol edin.', 'tr'),
        ('-', '-'),
        ('6. Polarity: D1, D2, D4-D6 cathode and C1 + as marked; U1, U2 pin 1 as marked. R6 0R = only GND-CHASSIS bond.', ''),
        ('Polarite: D1, D2, D4-D6 katot ve C1 + işaretli; U1, U2 pin 1 işaretli. R6 0R = tek GND-CHASSIS bağı.', 'tr'),
        ('-', '-'),
        ('7. Do not power from the radio while USB is plugged into M1 (silk: "USB takiliyken telsizi kapat").', ''),
        ('M1\'e USB takılıyken telsizden besleme yapmayın (serigrafi uyarısı).', 'tr'),
        ('-', '-'),
        ('8. Dimensions in mm. Board 62.30 x 57.90 x 1.6, 4 corners R2. 4x M3 holes 4.00 mm from the edges.', ''),
        ('Ölçüler mm. Kart 62,30 x 57,90 x 1,6, 4 köşe R2. 4x M3 delik kenarlardan 4,00 mm.', 'tr'),
    ]
    pg.para(190, 14, notes, size=2.05, lead=1.33, width=95)
    pg.save(os.path.join(OUT, PRE + '_ASSY.pdf'))


# ----------------------------------------------------------------------------------------------- FAB
def drills(path):
    t = open(path, encoding='utf-8').read()
    tools = {m.group(1): float(m.group(2)) for m in re.finditer(r'^T(\d+)C([\d.]+)', t, re.M)}
    fn = {m.group(1): m.group(2) for m in re.finditer(r'TA\.AperFunction,[^,]+,[^,]+,(\w+)\nT(\d+)', t)}
    cnt, cur = {}, None
    for line in t.splitlines():
        m = re.match(r'^T(\d+)$', line)
        if m:
            cur = m.group(1)
        elif re.match(r'^X', line) and cur:
            cnt[cur] = cnt.get(cur, 0) + 1
    kinds = {}
    for m in re.finditer(r'TA\.AperFunction,(\w+),(\w+),(\w+)\s*\nT(\d+)C', t):
        kinds[m.group(4)] = m.group(3)
    return [(tools[k], cnt.get(k, 0), kinds.get(k, '')) for k in sorted(tools, key=int)]


def fab(fab_rows, stack):
    pg = Page(os.path.join(W, 'FAB_frame.pdf'))
    pg.place(os.path.join(W, 'edge_mask.pdf'))
    pg.text(Q(14, 17), 'FABRICATION DRAWING - TOP VIEW (F.Mask openings shown), scale 2:1', 3.0, bold=True)
    pg.text(Q(14, 20.6), 'ÜRETİM RESMİ - ÜST GÖRÜNÜŞ (F.Mask açıklıkları), ölçek 2:1', 2.4, BLUE)
    pg.dim_h(EX0, EX1, EY0, OY - 0.5, '%.2f' % (EX1 - EX0))
    pg.dim_v(EY0, EY1, EX1, OX + (EX1 - CLIP[0]) * SC + 7, '%.2f' % (EY1 - EY0))
    yb = OY + (EY1 - CLIP[1]) * SC + 6
    pg.dim_h(EX0, d['H1']['pos'][0], EY1, yb, '%.2f' % (d['H1']['pos'][0] - EX0))
    pg.dim_h(d['H1']['pos'][0], d['H2']['pos'][0], EY1, yb + 7, '%.2f' % (d['H2']['pos'][0] - d['H1']['pos'][0]))
    # callouts
    a = P(EX0 + 0.6, 130.0)
    pg.arrow(Q(22, 120), a, RED)
    pg.text(Q(13, 123.0), 'CHASSIS_GND ring:', 2.0, RED)
    pg.text(Q(13, 125.6), 'OPEN MASK (both', 2.0, RED)
    pg.text(Q(13, 128.2), 'sides, intended)', 2.0, RED)
    pg.text(Q(13, 130.8), 'Şase halkası: maske', 2.0, BLUE)
    pg.text(Q(13, 133.4), 'AÇIK (bilerek)', 2.0, BLUE)
    pg.arrow(Q(37.5, 36.0), P(EX0 + 0.6, EY0 + 0.6), BLACK)
    pg.text(Q(20.5, 37.0), 'R2 corners (4x)', 2.0)
    pg.text(Q(20.5, 39.6), 'R2 köşe (4x)', 2.0, BLUE)
    pg.text(Q(OX + 1, yb + 11.5), 'Board outline = Edge.Cuts. J1 connector overhangs the left edge (part, not PCB).', 1.9)
    pg.text(Q(OX + 1, yb + 14.0), 'Kart sınırı = Edge.Cuts. J1 konnektörü sol kenardan taşar (parça, PCB değil).', 1.9, BLUE)
    y = pg.para(190, 14, fab_rows, size=2.0, lead=1.32, width=95)
    # stack-up / drill table
    y += 2
    pg.text(Q(190, y + 2.5), 'Drill table (finished hole, PTH) / Delik tablosu', 2.1, bold=True)
    y += 3.0
    for dia, n, kind in stack:
        y += 2.7
        if kind == 'ViaDrill' and abs(dia - 0.8) < 1e-6:     # HW-041 MFG40-04: the 45 CHASSIS_GND ring vias
            label = 'via, CHASSIS_GND ring stitching: solder mask OPEN (intended)'
            tr = 'via, şase halkası dikişi: lehim maskesi AÇIK (bilerek)'
        elif kind == 'ViaDrill':
            label, tr = 'via, tented both sides', 'via, iki yüz kapalı (tented)'
        elif abs(dia - 3.2) < 1e-6:
            label, tr = '4x M3 mounting + 2x J1 board lock, plated', 'M3 montaj + J1 kilit, kaplamalı'
        else:
            label, tr = 'component hole (PTH)', 'komponent deliği (PTH)'
        pg.text(Q(192, y), '%.2f mm  x %3d  %s' % (dia, n, label), 1.9)
        if 'ring' in label:
            y += 2.5
            pg.text(Q(192, y), '                       %s' % tr, 1.9, BLUE)
    pg.save(os.path.join(OUT, PRE + '_FAB.pdf'))
    return y


if __name__ == '__main__':
    assy()
    rows = json.load(open(os.path.join(W, 'fab_rows.json'), encoding='utf-8'))
    dr = drills(os.path.join(W, 'PTH.drl'))
    fab([(r[0], r[1]) for r in rows], dr)
    print('ok', dr)
