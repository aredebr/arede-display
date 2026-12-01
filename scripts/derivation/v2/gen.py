"""Structure-preserving weight change for the redrawn Arede Display glyphs.

Each master is derived from the 600 outlines by (1) a parallel offset of the control polygon
(pen gets thinner or heavier, anisotropic in x and y), then (2) a per-zone linear map that puts
the zone lines (baseline, x-height, tops, bottoms) and the glyph width back on target. Point
structure never changes, so the result interpolates with the 600 master.
"""
import math, copy
import ufoLib2
from ufoLib2.objects import Glyph, Contour, Point

XH = 494.125
STEM = 113.5      # vertical stem of the 600
BAR = 95.1        # horizontal stroke of the 600
T625 = 0.8125     # where the 600 sits between the Space Grotesk Light and Bold masters

# ---------------------------------------------------------------- offset

CAP_SHARE = 0.5   # a stroke end inside a zone gives up half the thinning, so its skeleton keeps its length
CLUSTER = 8.0     # points closer than this move together: tiny joins and flicks stay rigid

def _unit(dx, dy):
    l = math.hypot(dx, dy)
    return (dx / l, dy / l) if l > 1e-9 else None

def small_chains(contour, thin=20.0, long=110.0):
    """Runs of curve segments joined smoothly that form a shallow flick or dip ending in a corner.

    They are joints left by the construction (a bowl edge dipping into a stem). They translate with
    their corner instead of being re-offset, so the dip keeps its size at every weight."""
    pts = contour.points; n = len(pts)
    on = [i for i in range(n) if pts[i].type]
    if not on: return []
    segs = []                                   # (start on-curve, end on-curve, is curve)
    for a, b in zip(on, on[1:] + on[:1]):
        segs.append((a, b, pts[b].type == "curve"))
    m = len(segs); chains = []; used = [False] * m
    for s0 in range(m):
        a, b, cv = segs[s0]
        prev = segs[(s0 - 1) % m]
        starts = cv and not (prev[2] and pts[a].smooth)
        if not starts or used[s0]: continue
        run = [s0]; used[s0] = True; j = s0
        while True:
            nxt = (j + 1) % m
            if nxt == s0 or not segs[nxt][2] or not pts[segs[j][1]].smooth: break
            run.append(nxt); used[nxt] = True; j = nxt
        first, last = segs[run[0]][0], segs[run[-1]][1]
        idx = []; i = first
        while True:
            idx.append(i)
            if i == last: break
            i = (i + 1) % n
        xs = [pts[i].x for i in idx]; ys = [pts[i].y for i in idx]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        corner = (not pts[first].smooth) or (not pts[last].smooth)
        if min(w, h) < thin and max(w, h) < long and corner:
            chains.append(idx)
    return chains

def analyze(contour):
    """Points, clusters of near-coincident consecutive points, and the edges between clusters."""
    P = [(p.x, p.y) for p in contour.points]; n = len(P)
    link = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) < CLUSTER for i in range(n)]
    for chain in small_chains(contour):
        for i in chain[:-1]:
            link[i] = True
    start = next((i for i in range(n) if not link[(i - 1) % n]), 0)
    clusters = []; cur = [start]
    for s in range(1, n):
        i = (start + s) % n
        if link[(i - 1) % n]: cur.append(i)
        else: clusters.append(cur); cur = [i]
    clusters.append(cur)
    m = len(clusters); edges = []
    for j in range(m):
        a, b = clusters[j][-1], clusters[(j + 1) % m][0]
        d = _unit(P[b][0] - P[a][0], P[b][1] - P[a][1])
        line = contour.points[b].type == "line" and contour.points[a].type is not None
        edges.append(dict(a=a, b=b, d=d, line=line, len=math.hypot(P[b][0] - P[a][0], P[b][1] - P[a][1])))
    return P, clusters, edges

def find_caps(contour, xmin, xmax, lines_y, tol=12.0, maxlen=1.4 * STEM):
    """Edges (by index) that end a stroke away from the zone lines and from the sides of the glyph."""
    P, clusters, edges = analyze(contour); m = len(edges); caps = {}
    for j, e in enumerate(edges):
        if not e["line"] or e["len"] > maxlen or e["len"] < 20 or e["d"] is None:
            continue
        din, dout, d = edges[(j - 1) % m]["d"], edges[(j + 1) % m]["d"], e["d"]
        if din is None or dout is None:
            continue
        c1 = din[0] * d[1] - din[1] * d[0]; c2 = d[0] * dout[1] - d[1] * dout[0]
        if c1 < 0.8 or c2 < 0.8:                        # two convex, near-square corners
            continue
        if din[0] * dout[0] + din[1] * dout[1] > -0.8:   # the stroke sides run back parallel
            continue
        p0, p1 = P[e["a"]], P[e["b"]]
        if abs(d[0]) <= abs(d[1]):
            continue                                     # ends of horizontal strokes follow the width
        y = (p0[1] + p1[1]) / 2
        if any(abs(y - ly) < tol for ly in lines_y): continue
        caps[j] = "h"
    return caps

def _cross(a, b): return a[0] * b[1] - a[1] * b[0]

def _meet(p1, d1, p2, d2):
    cr = _cross(d1, d2)
    t = _cross((p2[0] - p1[0], p2[1] - p1[1]), d2) / cr
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])

def offset_contour(contour, ox, oy, caps=()):
    P, clusters, edges = analyze(contour); m = len(clusters)
    vec = []
    for j, e in enumerate(edges):
        d = e["d"]
        # ink is on the left of the direction of travel, so the outward normal is the right one
        if d is None: vec.append((0.0, 0.0))
        elif j in caps: vec.append((ox * d[1], CAP_SHARE * oy * -d[0]))
        else: vec.append((ox * d[1], oy * -d[0]))
    out = list(P)
    for j, cl in enumerate(clusters):
        e1, e2 = edges[(j - 1) % m], edges[j]
        d1, v1, d2, v2 = e1["d"], vec[(j - 1) % m], e2["d"], vec[j]
        if d1 is None or d2 is None:
            continue
        A, B = P[cl[0]], P[cl[-1]]
        if abs(_cross(d1, d2)) < 0.02:
            delta = ((v1[0] + v2[0]) / 2, (v1[1] + v2[1]) / 2)
        else:
            q = _meet((A[0] + v1[0], A[1] + v1[1]), d1, (B[0] + v2[0], B[1] + v2[1]), d2)
            q0 = _meet(A, d1, B, d2)
            delta = (q[0] - q0[0], q[1] - q0[1])
            lim = 3.0 * max(abs(ox), abs(oy), 1.0); dd = math.hypot(*delta)
            if dd > lim: delta = (delta[0] * lim / dd, delta[1] * lim / dd)
        for i in cl:
            out[i] = (P[i][0] + delta[0], P[i][1] + delta[1])
    return out

# ---------------------------------------------------------------- vertical map

def piecewise(knots):
    knots = sorted(knots)
    def f(y):
        if y <= knots[0][0]:
            (a, fa), (b, fb) = knots[0], knots[1]
        elif y >= knots[-1][0]:
            (a, fa), (b, fb) = knots[-2], knots[-1]
        else:
            for (a, fa), (b, fb) in zip(knots, knots[1:]):
                if a <= y <= b: break
        return fa + (y - a) * (fb - fa) / (b - a) if b != a else fa
    return f

def nonvertical_ys(contours_pts, keep):
    """y of points that sit on at least one non-vertical edge and satisfy keep(y)."""
    ys = []
    for pts in contours_pts:
        n = len(pts)
        for i in range(n):
            x, y = pts[i]
            if not keep(y): continue
            xa, xb = pts[(i - 1) % n][0], pts[(i + 1) % n][0]
            if abs(xa - x) > 2.5 or abs(xb - x) > 2.5:
                ys.append(y)
    return ys

def solve_oy(Z, Zt, bar_t, bar):
    oy = (bar_t * Z - bar * Zt) / (2 * (Zt - bar_t))
    return oy, Zt / (Z + 2 * oy)

# ---------------------------------------------------------------- one glyph

def bbox(contours_pts):
    xs = [x for c in contours_pts for x, y in c]; ys = [y for c in contours_pts for x, y in c]
    return min(xs), min(ys), max(xs), max(ys)

def oncurve_bbox(glyph, pts=None):
    xs, ys = [], []
    for ci, c in enumerate(glyph.contours):
        for pi, p in enumerate(c.points):
            if p.type:
                x, y = (p.x, p.y) if pts is None else pts[ci][pi]
                xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)

def make_master(g600, spec):
    """spec: stem_t, bar_t, zone (Z, Zt), width_t, lsb_t, rsb_t, top_t, bottom_t."""
    Z, Zt = spec["zone"]
    x0, y0, x1, y1 = oncurve_bbox(g600)
    lines_y = [0.0, Z, y0, y1]
    caps = [find_caps(c, x0, x1, lines_y) for c in g600.contours]
    oy, k = solve_oy(Z, Zt, spec["bar_t"], spec.get("bar", BAR))
    stem = spec.get("stem", STEM)

    def run(ox):
        return [offset_contour(c, ox, oy, caps[i]) for i, c in enumerate(g600.contours)]

    # horizontal: find ox so that (stem + 2 ox) * sx hits the target stem while the width hits its target
    W_t = spec["width_t"]
    if abs((x1 - x0) - stem) < 6:                      # a bare stem: nothing to balance against
        ox = spec["ox_default"]; W_t = spec["stem_t"] * (x1 - x0) / stem
    else:
        lo, hi = -50.0, 30.0
        for _ in range(40):
            ox = (lo + hi) / 2
            pts = run(ox); bx = oncurve_bbox(g600, pts)
            sx = W_t / (bx[2] - bx[0])
            if (stem + 2 * ox) * sx > spec["stem_t"]: hi = ox
            else: lo = ox
    pts = run(ox); bx = oncurve_bbox(g600, pts); sx = W_t / (bx[2] - bx[0])

    # vertical: main zone formula, plus the parts above and below it
    F = lambda y: (y + oy) * k            # baseline edge sits at -oy after the offset; maps it to 0
    lo_src, hi_src = -9.0 - oy, Z + 9.0 + oy
    knots = [(lo_src, F(lo_src)), (hi_src, F(hi_src))]
    if y1 > Z + 20:                                        # ascender or dot part
        top_src = max(y for c in pts for x, y in c)
        ys = nonvertical_ys(pts, lambda y: y > hi_src + 1)
        band_hi = min(ys) if ys else top_src
        f_top = lambda y: spec["top_t"] + (y - top_src) * k
        if band_hi - hi_src < 3: band_hi = hi_src + 3
        knots += [(band_hi, f_top(band_hi)), (top_src + 50, f_top(top_src + 50))]
    if y0 < -20:                                           # descender part
        bot_src = min(y for c in pts for x, y in c)
        ys = nonvertical_ys(pts, lambda y: y < lo_src - 1)
        band_lo = max(ys) if ys else bot_src
        f_bot = lambda y: spec["bottom_t"] + (y - bot_src) * k
        if lo_src - band_lo < 3: band_lo = lo_src - 3
        knots += [(band_lo, f_bot(band_lo)), (bot_src - 50, f_bot(bot_src - 50))]
    fy = piecewise(knots)

    cx = (bx[0] + bx[2]) / 2
    new_left = spec["lsb_t"]
    fx = lambda x: new_left + W_t / 2 + (x - cx) * sx
    g = Glyph(g600.name)
    g.unicodes = list(g600.unicodes)
    for ci, c in enumerate(g600.contours):
        nc = Contour()
        for pi, p in enumerate(c.points):
            x, y = pts[ci][pi]
            nc.points.append(Point(round(fx(x), 3), round(fy(y), 3), p.type, p.smooth))
        g.contours.append(nc)
    g.width = round(spec["lsb_t"] + W_t + spec["rsb_t"], 3)
    g.lib["maps"] = (fx, fy, oy)
    info = dict(ox=round(ox, 2), sx=round(sx, 4), oy=round(oy, 2), k=round(k, 4),
                caps=[c for c in caps if c], knots=[(round(a, 1), round(b, 1)) for a, b in sorted(knots)])
    return g, info
