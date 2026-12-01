"""Construction kit for the capitals study: the same ruler the released capitals were built on
(scripts/derivation/caps.py): stem 113.4, horizontal 96.1, the shoulder of the r scaled to cap height."""
import pathops
from fontTools.pens.recordingPen import RecordingPen

H = 700.0
STEM = 113.4
HZ = 96.1
S = H / 494.2
CUT = 162.5 * S
# outer and inner shoulder of the r, from the side (vertical) to the flat (horizontal)
N_OUT = [(0.0, 162.5), (0.0, 124.6), (10.2, 86.7), (34.0, 57.7), (66.8, 17.9), (116.4, 3.7), (166.8, 0.0)]
N_IN = [(0.0, 71.5), (0.0, 31.9), (27.6, 4.3), (66.8, 0.0)]
SH, IN, NO, NI = (N_OUT, S), (N_IN, S), (N_OUT, 0), (N_IN, 0)

def _corner(shape, V, sx, sy, s=1.0, reverse=False):
    pts = [(V[0] + sx * u * s, V[1] + sy * v * s) for u, v in shape]
    if reverse: pts = pts[::-1]
    return pts[0], [("curveTo", tuple(pts[i:i + 3])) for i in range(1, len(pts), 3)]

def rrect(x0, y0, x1, y1, tl, tr, br, bl):
    def dims(c):
        sh, s = c
        return (sh[-1][0] * s, sh[0][1] * s) if s else (0, 0)
    out = [("moveTo", ((x0 + dims(bl)[0], y0),)), ("lineTo", ((x1 - dims(br)[0], y0),))]
    if br[1]: out += _corner(br[0], (x1, y0), -1, +1, s=br[1], reverse=True)[1]
    out.append(("lineTo", ((x1, y1 - dims(tr)[1]),)))
    if tr[1]: out += _corner(tr[0], (x1, y1), -1, -1, s=tr[1])[1]
    out.append(("lineTo", ((x0 + dims(tl)[0], y1),)))
    if tl[1]: out += _corner(tl[0], (x0, y1), +1, -1, s=tl[1], reverse=True)[1]
    out.append(("lineTo", ((x0, y0 + dims(bl)[1]),)))
    if bl[1]: out += _corner(bl[0], (x0, y0), +1, +1, s=bl[1])[1]
    out.append(("closePath", ()))
    return out

def to_path(segs):
    p = pathops.Path(); pen = p.getPen()
    for op, a in segs: getattr(pen, op)(*a)
    return p
def from_path(p):
    pen = RecordingPen(); p.draw(pen); return pen.value
def _op(a, b, kind):
    return from_path(pathops.op(to_path(a), to_path(b), kind, fix_winding=True))
def uni(a, *rest):
    for b in rest: a = _op(a, b, pathops.PathOp.UNION)
    return a
def sub(a, b): return _op(a, b, pathops.PathOp.DIFFERENCE)
def inter(a, b): return _op(a, b, pathops.PathOp.INTERSECTION)
def box(x0, y0, x1, y1):
    return [("moveTo", ((x0, y0),)), ("lineTo", ((x1, y0),)), ("lineTo", ((x1, y1),)), ("lineTo", ((x0, y1),)), ("closePath", ())]
def poly(*pts):
    return [("moveTo", (pts[0],))] + [("lineTo", (p,)) for p in pts[1:]] + [("closePath", ())]
def flip_v(segs, h=H):
    return from_path(pathops.simplify(to_path([(op, tuple((x, h - y) for x, y in a)) for op, a in segs]), fix_winding=True))
def flip_h(segs, w):
    return from_path(pathops.simplify(to_path([(op, tuple((w - x, y) for x, y in a)) for op, a in segs]), fix_winding=True))

def fit(c, lim_v, lim_h):
    sh, sc = c
    if not sc: return c
    return (sh, min(sc, (lim_v - 4) / (2 * sh[0][1]), (lim_h - 4) / (2 * sh[-1][0])))

def ring(x0, y0, x1, y1, tl=SH, tr=SH, br=SH, bl=SH, itl=IN, itr=IN, ibr=IN, ibl=IN, side=STEM, tb=HZ):
    h, w = y1 - y0, x1 - x0
    outer = rrect(x0, y0, x1, y1, *[fit(c, h, w) for c in (tl, tr, br, bl)])
    hi, wi = h - 2 * tb, w - 2 * side
    inner = rrect(x0 + side, y0 + tb, x1 - side, y1 - tb, *[fit(c, hi, wi) for c in (itl, itr, ibr, ibl)])
    return sub(outer, inner)

def arch(x0, x1, top=H, floor=0.0):
    """Two stems joined by the shoulder of the r on both sides: the n of the lowercase at cap height."""
    w = x1 - x0
    outer = rrect(x0, floor - 600, x1, top, fit(SH, 9999, w), fit(SH, 9999, w), NO, NO)
    inner = rrect(x0 + STEM, floor - 900, x1 - STEM, top - HZ, fit(IN, 9999, w - 2 * STEM), fit(IN, 9999, w - 2 * STEM), NI, NI)
    return inter(sub(outer, inner), box(x0 - 10, floor, x1 + 10, top + 10))

def cup(x0, x1, bottom=0.0, top=H):
    """The u of the lowercase: two stems joined at the bottom."""
    w = x1 - x0
    outer = rrect(x0, bottom, x1, top + 600, NO, NO, fit(SH, 9999, w), fit(SH, 9999, w))
    inner = rrect(x0 + STEM, bottom + HZ, x1 - STEM, top + 900, NI, NI, fit(IN, 9999, w - 2 * STEM), fit(IN, 9999, w - 2 * STEM))
    return inter(sub(outer, inner), box(x0 - 10, bottom - 10, x1 + 10, top))

def bounds(segs):
    xs = [x for op, a in segs for x, y in a]; ys = [y for op, a in segs for x, y in a]
    return min(xs), min(ys), max(xs), max(ys)

def svg_d(segs):
    out = []
    for op, a in segs:
        if op == "moveTo": out.append("M%.1f %.1f" % a[0])
        elif op == "lineTo": out.append("L%.1f %.1f" % a[0])
        elif op == "curveTo": out.append("C" + " ".join("%.1f %.1f" % p for p in a))
        elif op == "qCurveTo": out.append("Q" + " ".join("%.1f %.1f" % p for p in a))
        elif op == "closePath": out.append("Z")
    return "".join(out)
