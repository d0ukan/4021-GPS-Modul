"""Small grid maze router used by pcb_build.py for the R02 assembled-option parts (HW-051).

Two copper layers, 0.1 mm grid, 8-direction moves (0/45/90 degree segments), vias, per-net track width from the
project net classes and clearance 0.2 mm (CHASSIS_GND copper kept 0.5 mm away). The R01 routes stay as fixed
tracks; this router only connects what is still open. Every result is checked afterwards by KiCad DRC.
Coordinates: board mm (origin top-left board corner, y down); OX/OY place the board on the sheet.
"""
import heapq, math, time
import numpy as np
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

G = 0.1                      # grid pitch, mm
import os as _os
MAXPOP = int(_os.environ.get("ROUTER_MAXPOP", "3000000"))   # HW-060: search cap (env override for local reroutes)
CLR = 0.2                    # copper clearance, mm
SAFETY = float(_os.environ.get("ROUTER_SAFETY", "0.07"))  # raster error margin (0.1 mm grid); HW-061 env override for local dense fan-out
CH_EXTRA = 0.3               # CHASSIS_GND needs 0.5 mm: its copper is grown by 0.3 for everybody else
VIA_D, VIA_DR = 0.6, 0.3
F, B = pcbnew.F_Cu, pcbnew.B_Cu
LAYERS = (F, B)


def _disk(r):
    n = int(math.ceil(r / G))
    return [(dy, dx) for dy in range(-n, n + 1) for dx in range(-n, n + 1) if (dx * dx + dy * dy) * G * G <= r * r + 1e-9]


def _dilate(mask, r):
    if r <= 0:
        return mask.copy()
    out = mask.copy()
    ny, nx = mask.shape
    for dy, dx in _disk(r):
        if dy == 0 and dx == 0:
            continue
        ys0, ys1 = max(0, dy), ny + min(0, dy)
        xs0, xs1 = max(0, dx), nx + min(0, dx)
        out[ys0:ys1, xs0:xs1] |= mask[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    return out


def _ext(a, b, d):
    """point b moved d mm further along the direction a -> b"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    if L < 1e-9:
        return b
    return (b[0] + (b[0] - a[0]) / L * d, b[1] + (b[1] - a[1]) / L * d)


class Router:
    def __init__(self, board, x0, y0, x1, y1, ox, oy, edge=None, width_of=None, log=print):
        self.b, self.ox, self.oy = board, ox, oy
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int(round((x1 - x0) / G)) + 1, int(round((y1 - y0) / G)) + 1
        self.width_of = width_of or (lambda n: 0.3)
        self.log = log
        self.net = {l: np.zeros((self.ny, self.nx), np.int32) for l in LAYERS}   # 0 free, -1 forbidden, else code
        self.drill = np.zeros((self.ny, self.nx), bool)                         # any hole (via, THT, NPTH)
        self.smd = np.zeros((self.ny, self.nx), np.int32)                       # SMD pad copper (no via-in-pad)
        self.chassis = board.GetNetInfo().GetNetItem("CHASSIS_GND").GetNetCode()
        self.gnd = board.GetNetInfo().GetNetItem("GND").GetNetCode()
        self.edge = edge
        self.added = []
        self.items = {}                                   # net code -> board items placed by the router
        self.forbids = []
        self.deadline = None          # HW-055: wall-clock limit (time.time()); route() gives up after it
        self.soft = {l: np.zeros((self.ny, self.nx), np.int32) for l in LAYERS}   # router copper (rip-up-able)
        self._build()

    def rebuild(self):
        """re-rasterise the board (after a rip-up) and re-mark the remaining router copper as soft"""
        self.net = {l: np.zeros((self.ny, self.nx), np.int32) for l in LAYERS}
        self.drill = np.zeros((self.ny, self.nx), bool)
        self.smd = np.zeros((self.ny, self.nx), np.int32)
        self.soft = {l: np.zeros((self.ny, self.nx), np.int32) for l in LAYERS}
        self._build()
        for f in self.forbids:
            self.forbid_rect(*f, keep=False)
        for code, its in self.items.items():
            for it in its:
                self._paint_item(it, code, soft_only=True)

    def _paint_item(self, it, code, soft_only=False):
        if it.GetClass() == "PCB_VIA":
            c = self.bxy(it.GetPosition())
            for l in LAYERS:
                self._paint_seg(l, code, c, c, ToMM(it.GetWidth(F)), self.soft[l])
        else:
            self._paint_seg(it.GetLayer(), code, self.bxy(it.GetStart()), self.bxy(it.GetEnd()), ToMM(it.GetWidth()),
                            self.soft[it.GetLayer()])

    def rip(self, codes):
        for code in codes:
            for it in self.items.pop(code, []):
                self.b.Remove(it)
        self.rebuild()

    # ------------------------------------------------------------------ raster helpers
    def cx(self, ix):
        return float(self.x0 + int(ix) * G)

    def cy(self, iy):
        return float(self.y0 + int(iy) * G)

    def ij(self, x, y):
        return int(round((y - self.y0) / G)), int(round((x - self.x0) / G))

    def V(self, x, y):
        return VECTOR2I(FromMM(float(x) + self.ox), FromMM(float(y) + self.oy))

    def bxy(self, v):
        return ToMM(v.x) - self.ox, ToMM(v.y) - self.oy

    def _window(self, bb, grow=0.0):
        l, t = self.bxy(VECTOR2I(bb.GetLeft(), bb.GetTop()))
        r, b_ = self.bxy(VECTOR2I(bb.GetRight(), bb.GetBottom()))
        i0, j0 = self.ij(l - grow, t - grow)
        i1, j1 = self.ij(r + grow, b_ + grow)
        return max(0, i0), min(self.ny - 1, i1), max(0, j0), min(self.nx - 1, j1)

    def _paint_shape(self, shape, bb, layer, code, arr=None):
        arr = self.net[layer] if arr is None else arr
        i0, i1, j0, j1 = self._window(bb, G)
        for i in range(i0, i1 + 1):
            y = self.cy(i)
            for j in range(j0, j1 + 1):
                if shape.Collide(self.V(self.cx(j), y), 0):
                    if arr[i, j] == 0 or code == -1:
                        arr[i, j] = code
                    elif arr[i, j] != code and arr[i, j] != -1:
                        arr[i, j] = -1                       # two nets on one cell (should not happen)

    def _paint_seg(self, layer, code, a, b, w, arr=None):
        (ax, ay), (bx, by) = a, b
        r = w / 2
        i0, j0 = self.ij(min(ax, bx) - r - G, min(ay, by) - r - G)[::-1][::-1]
        ia, ja = self.ij(min(ax, bx) - r - G, min(ay, by) - r - G)
        ib, jb = self.ij(max(ax, bx) + r + G, max(ay, by) + r + G)
        ia, ja, ib, jb = max(0, ia), max(0, ja), min(self.ny - 1, ib), min(self.nx - 1, jb)
        if ib < ia or jb < ja:
            return
        ys = self.y0 + np.arange(ia, ib + 1)[:, None] * G
        xs = self.x0 + np.arange(ja, jb + 1)[None, :] * G
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        if L2 == 0:
            d2 = (xs - ax) ** 2 + (ys - ay) ** 2
        else:
            u = np.clip(((xs - ax) * dx + (ys - ay) * dy) / L2, 0, 1)
            d2 = (xs - ax - u * dx) ** 2 + (ys - ay - u * dy) ** 2
        m = d2 <= r * r + 1e-9
        if arr is not None:
            arr[ia:ib + 1, ja:jb + 1][m] = code
            return
        sub = self.net[layer][ia:ib + 1, ja:jb + 1]
        conflict = m & (sub != 0) & (sub != code)
        sub[m & (sub == 0)] = code
        sub[conflict] = -1 if code == -1 else sub[conflict]

    def _paint_circle(self, layer, code, c, d, arr=None):
        self._paint_seg(layer, code, c, c, d) if arr is None else None

    def _build(self):
        b = self.b
        # board outline: everything outside the board or closer than 0.3 mm to the edge is forbidden
        for l in LAYERS:
            ys = self.y0 + np.arange(self.ny)[:, None] * G
            xs = self.x0 + np.arange(self.nx)[None, :] * G
            ok = self.edge(xs, ys)
            self.net[l][~ok] = -1
        for fp in b.GetFootprints():
            for p in fp.Pads():
                code = p.GetNetCode() or -1
                for l in LAYERS:
                    if p.IsOnLayer(l):
                        sh = p.GetEffectiveShape(l)
                        self._paint_shape(sh, sh.BBox(), l, code)
                        if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
                            self._paint_shape(sh, sh.BBox(), l, code, self.smd)
                if p.GetDrillSize().x > 0:
                    hs = p.GetEffectiveHoleShape()
                    self._paint_shape(hs, hs.BBox(), F, 1, self.drill.view(np.bool_).astype(np.int32)) if False else None
                    x, y = self.bxy(p.GetPosition())
                    r = ToMM(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2
                    i, j = self.ij(x, y)
                    n = int(math.ceil(r / G))
                    for dy, dx in _disk(r):
                        if 0 <= i + dy < self.ny and 0 <= j + dx < self.nx:
                            self.drill[i + dy, j + dx] = True
                            if code == -1 or p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                                for l in LAYERS:
                                    self.net[l][i + dy, j + dx] = -1
            for z in fp.Zones():
                self._rule_area(z)
        for t in b.GetTracks():
            code = t.GetNetCode()
            if t.GetClass() == "PCB_VIA":
                c = self.bxy(t.GetPosition())
                for l in LAYERS:
                    self._paint_seg(l, code, c, c, ToMM(t.GetWidth(F)))
                i, j = self.ij(*c)
                for dy, dx in _disk(ToMM(t.GetDrillValue()) / 2):
                    if 0 <= i + dy < self.ny and 0 <= j + dx < self.nx:
                        self.drill[i + dy, j + dx] = True
            elif t.GetClass() == "PCB_ARC":
                a, m, e = self.bxy(t.GetStart()), self.bxy(t.GetMid()), self.bxy(t.GetEnd())
                self._paint_seg(t.GetLayer(), code, a, m, ToMM(t.GetWidth()))
                self._paint_seg(t.GetLayer(), code, m, e, ToMM(t.GetWidth()))
            else:
                self._paint_seg(t.GetLayer(), code, self.bxy(t.GetStart()), self.bxy(t.GetEnd()), ToMM(t.GetWidth()))
        for z in b.Zones():
            if z.GetIsRuleArea():
                self._rule_area(z)
            elif z.GetNetCode() not in (0, self.gnd):            # fixed copper shapes (SW node)
                for l in LAYERS:
                    if z.IsOnLayer(l):
                        o = z.Outline()
                        bb = o.BBox()
                        i0, i1, j0, j1 = self._window(bb, G)
                        for i in range(i0, i1 + 1):
                            for j in range(j0, j1 + 1):
                                if o.Contains(self.V(self.cx(j), self.cy(i))):
                                    self.net[l][i, j] = z.GetNetCode()
        # CHASSIS_GND: grow by 0.3 mm so other nets keep 0.5 mm
        for l in LAYERS:
            ch = self.net[l] == self.chassis
            grow = _dilate(ch, CH_EXTRA) & (self.net[l] == 0)
            self.net[l][grow] = self.chassis

    def _rule_area(self, z):
        if not z.GetIsRuleArea() or not z.GetDoNotAllowTracks():
            return
        o = z.Outline()
        bb = o.BBox()
        i0, i1, j0, j1 = self._window(bb, G)
        for l in LAYERS:
            if not z.IsOnLayer(l):
                continue
            for i in range(i0, i1 + 1):
                for j in range(j0, j1 + 1):
                    if o.Contains(self.V(self.cx(j), self.cy(i))):
                        self.net[l][i, j] = -1

    def forbid_rect(self, layer, x0, y0, x1, y1, keep=True):
        if keep:
            self.forbids.append((layer, x0, y0, x1, y1))
        i0, j0 = self.ij(x0, y0)
        i1, j1 = self.ij(x1, y1)
        a = self.net[layer][max(0, i0):i1 + 1, max(0, j0):j1 + 1]
        a[a == 0] = -1

    # ------------------------------------------------------------------ connectivity of one net on the raster
    def soft_nets_on(self, path, code, w):
        """router nets whose copper lies within the clearance band of a cell path"""
        r = int(math.ceil((CLR + w / 2 + SAFETY) / G))
        out = set()
        for l, i, j in path:
            for a in (l,) if True else LAYERS:
                blk = self.soft[a][max(0, i - r):i + r + 1, max(0, j - r):j + r + 1]
                out |= set(int(v) for v in np.unique(blk) if v and v != code)
        # a via on the path occupies both layers
        for k in range(1, len(path)):
            if path[k][0] != path[k - 1][0]:
                _, i, j = path[k]
                rv = int(math.ceil((CLR + VIA_D / 2 + SAFETY) / G))
                for a in LAYERS:
                    blk = self.soft[a][max(0, i - rv):i + rv + 1, max(0, j - rv):j + rv + 1]
                    out |= set(int(v) for v in np.unique(blk) if v and v != code)
        return out

    def components(self, code):
        lab = {l: np.zeros((self.ny, self.nx), np.int32) for l in LAYERS}
        n = 0
        own = {l: self.net[l] == code for l in LAYERS}
        for l0 in LAYERS:
            for i0, j0 in zip(*np.nonzero(own[l0] & (lab[l0] == 0))):
                if lab[l0][i0, j0]:
                    continue
                n += 1
                st = [(l0, i0, j0)]
                lab[l0][i0, j0] = n
                while st:
                    l, i, j = st.pop()
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        a, c = i + di, j + dj
                        if 0 <= a < self.ny and 0 <= c < self.nx and own[l][a, c] and not lab[l][a, c]:
                            lab[l][a, c] = n
                            st.append((l, a, c))
                    o = B if l == F else F
                    if self.drill[i, j] and own[o][i, j] and not lab[o][i, j]:
                        lab[o][i, j] = n
                        st.append((o, i, j))
        return lab, n

    # ------------------------------------------------------------------ search
    def _blocked(self, code, w, soft=False):
        r = CLR + w / 2 + SAFETY
        bl, sc = {}, {}
        for l in LAYERS:
            foreign = (self.net[l] != 0) & (self.net[l] != code)
            if soft:
                s = (self.soft[l] != 0) & (self.soft[l] != code)
                sc[l] = _dilate(s, r)
                foreign &= ~(s & (self.soft[l] == self.net[l]))
            bl[l] = _dilate(foreign, r)
        return (bl, sc) if soft else bl

    def _via_ok(self, code, soft=False):
        r = CLR + VIA_D / 2 + SAFETY + 0.03
        ok = np.ones((self.ny, self.nx), bool)
        for l in LAYERS:
            foreign = (self.net[l] != 0) & (self.net[l] != code)
            if soft:
                foreign &= ~((self.soft[l] != 0) & (self.soft[l] != code) & (self.soft[l] == self.net[l]))
            ok &= ~_dilate(foreign, r)
        ok &= ~_dilate(self.drill, VIA_D / 2 + 0.4)       # hole-to-hole >= 0.5 mm, no via on another drill
        ok &= ~_dilate(self.smd != 0, VIA_D / 2 + 0.1)     # no via in or touching an SMD pad (any net)
        return ok

    def route(self, code, src, dst, w, layer_cost=None, via_cost=12.0, window=12.0, prefer=None, soft=False):
        """src / dst: dict layer -> boolean mask. Returns the cell path [(layer, i, j), ...] or None. soft=True lets
        the path cross router copper of other nets at a high cost (for rip-up and re-route)."""
        layer_cost = layer_cost or {F: 1.0, B: 1.4}
        if soft:
            bl, sc = self._blocked(code, w, soft=True)
        else:
            bl, sc = self._blocked(code, w), None
        vok = self._via_ok(code, soft=soft)
        srcs = [(l, i, j) for l in LAYERS for i, j in zip(*np.nonzero(src[l]))]
        dsts = {l: dst[l] for l in LAYERS}
        if not srcs or not any(dst[l].any() for l in LAYERS):
            return None
        ys = [s[1] for s in srcs] + [i for l in LAYERS for i in np.nonzero(dst[l])[0]]
        xs = [s[2] for s in srcs] + [j for l in LAYERS for j in np.nonzero(dst[l])[1]]
        m = int(window / G)
        wi0, wi1 = max(0, min(ys) - m), min(self.ny - 1, max(ys) + m)
        wj0, wj1 = max(0, min(xs) - m), min(self.nx - 1, max(xs) + m)
        di = np.nonzero(np.any([dst[l] for l in LAYERS], axis=0))
        ti0, ti1, tj0, tj1 = di[0].min(), di[0].max(), di[1].min(), di[1].max()

        def h(i, j):
            dy = 0 if ti0 <= i <= ti1 else min(abs(i - ti0), abs(i - ti1))
            dx = 0 if tj0 <= j <= tj1 else min(abs(j - tj0), abs(j - tj1))
            return (max(dx, dy) + 0.414 * min(dx, dy))

        D8 = [(0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414),
              (-1, -1, 1.414)]
        best = {}
        prev = {}
        dirn = {}
        pq = []
        for l, i, j in srcs:
            k = (l, i, j)
            best[k] = 0.0
            dirn[k] = -1
            heapq.heappush(pq, (h(i, j), 0.0, k))
        end = None
        n_pop = 0
        while pq:
            f, g, k = heapq.heappop(pq)
            if best.get(k, 1e18) < g - 1e-9:
                continue
            n_pop += 1
            if n_pop > MAXPOP:
                break
            if self.deadline and not (n_pop & 4095) and time.time() > self.deadline:
                break
            l, i, j = k
            if dsts[l][i, j] and k in prev:
                end = k
                break
            d = dirn.get(k, -1)
            lc = layer_cost[l]
            for nd, (a, c, s) in enumerate(D8):
                ii, jj = i + a, j + c
                if not (wi0 <= ii <= wi1 and wj0 <= jj <= wj1):
                    continue
                if bl[l][ii, jj] and not dsts[l][ii, jj]:
                    continue
                if a and c and (bl[l][i + a, j] or bl[l][i, j + c]) and not (dsts[l][ii, jj]):
                    continue                                   # no corner cutting on diagonals
                cost = s * lc + (0.6 if d not in (-1, nd) else 0.0)
                if sc is not None and sc[l][ii, jj]:
                    cost += 6.0
                if prefer is not None:
                    cost *= prefer[l][ii, jj]
                nk = (l, ii, jj)
                ng = g + cost
                if ng < best.get(nk, 1e18):
                    best[nk] = ng
                    prev[nk] = k
                    dirn[nk] = nd
                    heapq.heappush(pq, (ng + h(ii, jj), ng, nk))
            o = B if l == F else F
            if vok[i, j] and not bl[o][i, j]:
                nk = (o, i, j)
                ng = g + via_cost
                if ng < best.get(nk, 1e18):
                    best[nk] = ng
                    prev[nk] = k
                    dirn[nk] = -1
                    heapq.heappush(pq, (ng + h(i, j), ng, nk))
        if end is None:
            return None
        path = [end]
        while path[-1] in prev:
            path.append(prev[path[-1]])
        path.reverse()
        return path

    # ------------------------------------------------------------------ commit
    def commit(self, code, path, w, net_item, start_xy=None, end_xy=None, soft=True):
        """Turn a cell path into tracks / vias on the board and paint them into the raster."""
        b = self.b
        runs = []
        cur = [path[0]]
        vias = []
        for p in path[1:]:
            if p[0] != cur[-1][0]:
                runs.append(cur)
                vias.append((p[1], p[2]))
                cur = [p]
            else:
                cur.append(p)
        runs.append(cur)
        segs = []
        for k, run in enumerate(runs):
            pts = [(self.cx(j), self.cy(i)) for _, i, j in run]
            if k == 0 and start_xy:
                pts.insert(0, start_xy)
            if k == len(runs) - 1 and end_xy:
                pts.append(end_xy)
            # HW-055: a path end on a raster cell (not a pad centre) may lie exactly on the edge of the own copper it
            # joins (0.1 mm grid); push it 0.06 mm further along the path direction into that copper so the
            # geometric (DRC) connection is certain
            if len(pts) >= 2:
                if k == 0 and not start_xy:
                    pts[0] = _ext(pts[1], pts[0], 0.06)
                if k == len(runs) - 1 and not end_xy:
                    pts[-1] = _ext(pts[-2], pts[-1], 0.06)
            # merge collinear points
            simp = [pts[0]]
            for q in pts[1:]:
                if len(simp) >= 2:
                    (ax, ay), (bx_, by_) = simp[-2], simp[-1]
                    if abs((bx_ - ax) * (q[1] - ay) - (by_ - ay) * (q[0] - ax)) < 1e-6:
                        simp[-1] = q
                        continue
                if abs(q[0] - simp[-1][0]) < 1e-9 and abs(q[1] - simp[-1][1]) < 1e-9:
                    continue
                simp.append(q)
            l = run[0][0]
            for a, c in zip(simp, simp[1:]):
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(self.V(*a)); t.SetEnd(self.V(*c)); t.SetWidth(FromMM(w)); t.SetLayer(l); t.SetNet(net_item)
                b.Add(t)
                self._paint_seg(l, code, a, c, w)
                if soft:
                    self._paint_seg(l, code, a, c, w, self.soft[l])
                    self.items.setdefault(code, []).append(t)
                segs.append((l, a, c))
        for i, j in vias:
            x, y = self.cx(j), self.cy(i)
            self.add_via(code, net_item, x, y, soft=soft)
        self.added.append((code, segs, vias))
        return segs, vias

    def add_via(self, code, net_item, x, y, d=VIA_D, dr=VIA_DR, soft=True):
        v = pcbnew.PCB_VIA(self.b)
        v.SetPosition(self.V(x, y)); v.SetLayerPair(F, B); v.SetWidth(FromMM(d)); v.SetDrill(FromMM(dr))
        v.SetNet(net_item)
        self.b.Add(v)
        if soft:
            self.items.setdefault(code, []).append(v)
        for l in LAYERS:
            self._paint_seg(l, code, (x, y), (x, y), d)
            if soft:
                self._paint_seg(l, code, (x, y), (x, y), d, self.soft[l])
        i, j = self.ij(x, y)
        for dy, dx in _disk(dr / 2):
            if 0 <= i + dy < self.ny and 0 <= j + dx < self.nx:
                self.drill[i + dy, j + dx] = True
        return v
