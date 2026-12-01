"""Chosen digits with optical balancing: one diagonal weight, 0 counter matched, area-based side bearings."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from digcand import *
from six2 import shoulder
P = 100.0  # perpendicular weight of every diagonal

def tfor(x_lo, y_lo, x_hi, y_hi, p=P):
    """Horizontal width giving perpendicular weight p for a stroke whose left edge runs (x_lo,y_lo)->(x_hi,y_hi)."""
    th = math.atan2(abs(y_hi - y_lo), abs(x_hi - x_lo))
    return p / math.sin(th)

def two(ys=420):
    a = arch(x0, x1, top=H, floor=ys)
    cu = cu_for(2 * (H - ys)); iw = iw_for(2 * (H - ys))
    a = sub(a, box(x0 - 10, ys - 10, x0 + STEM + iw, H - cu))
    t = STEM * 1.15
    for _ in range(4): t = tfor(x0, HZ, x1 - t, ys)
    diag = inter(poly((x1 - t, ys + 1), (x1, ys + 1), (x0 + t, HZ - 1), (x0, HZ - 1)), box(x0, 0, x1, H))
    return uni(a, diag, box(x0, 0, x1, HZ))

def three(hb=420):
    xm = x0 + W * 0.36
    lo = ring(x0, 0, x1, hb)
    cu = cu_for(hb); iw = iw_for(hb)
    lo = sub(lo, box(x0 - 10, cu, x0 + STEM + iw, hb - HZ + 0.01))
    lo = sub(lo, box(x0 - 10, hb - HZ - 1, xm, hb + 10))
    t = STEM
    for _ in range(4): t = tfor(xm, hb, x1 - t, H - HZ)
    diag = poly((x1 - t, H - HZ + 1), (x1, H - HZ + 1), (xm + t, hb - 1), (xm, hb - 1))
    return uni(lo, diag, box(x0 + 10, H - HZ, x1, H))

def four(yb=190):
    sx = x1 - STEM - 50
    t = STEM
    for _ in range(4): t = tfor(x0, yb + HZ, sx + STEM - t, H)
    diag = poly((x0, yb + HZ - 1), (x0 + t, yb + HZ - 1), (sx + STEM, H), (sx + STEM - t, H))
    return uni(box(sx, 0, sx + STEM, H), box(x0, yb, x1, yb + HZ), inter(diag, box(x0, 0, x1, H)))

def seven(foot=130):
    t = STEM
    for _ in range(4): t = tfor(x0 + foot, 0, x1 - t, H - HZ)
    return uni(box(x0, H - HZ, x1, H), poly((x1 - t, H - HZ + 1), (x1, H - HZ + 1), (x0 + foot + t, 0), (x0 + foot, 0)))

def one():
    s0 = SB + 140
    th = math.atan2(99, 130); v = P / math.cos(th)
    return uni(box(s0, 0, s0 + STEM, H), poly((s0 + 1, H), (s0 + 1, H - v), (SB + 10, H - 140 - v), (SB + 10, H - 140)))

def zero(w=500, side=110):
    return ring(SB, 0, SB + w, H, side=side)

def raw():
    G = {}
    G["0"] = zero(); G["1"] = one(); G["2"] = two(); G["3"] = three(); G["4"] = four()
    G["5"] = five(420, "sharp", bar_cut=10, slant=30)
    G["6"] = shoulder(420, 0.78); G["9"] = flip_v(flip_h(G["6"], ADV))
    G["7"] = seven(); G["8"] = build()["8.b"][1]
    return G

def profile(segs, step=10):
    L, R = [], []
    for y in range(5, 700, step):
        s = inter(segs, box(-2000, y, 3000, y + 1))
        if s:
            a, _, b, _ = bounds(s); L.append(a); R.append(b)
        else:
            L.append(None); R.append(None)
    return L, R

def space(segs, S=60.0, k=0.35, cap=150.0):
    """Area-based side bearings: straight side gets S, open or round sides get less in proportion to the white they bring."""
    L, R = profile(segs)
    l0 = min(v for v in L if v is not None); r0 = max(v for v in R if v is not None)
    dl = [min(cap, (v - l0) if v is not None else cap) for v in L]
    dr = [min(cap, (r0 - v) if v is not None else cap) for v in R]
    lsb = S - k * sum(dl) / len(dl); rsb = S - k * sum(dr) / len(dr)
    return l0, r0, lsb, rsb

def build_final(spaced=True):
    out = {}
    for c, segs in raw().items():
        l0, r0, lsb, rsb = space(segs)
        if not spaced:
            a, _, b, _ = bounds(segs); out[c] = (round(b + (a)), segs); continue
        dx = lsb - l0
        segs2 = [(op, tuple((x + dx, y) for x, y in pts)) for op, pts in segs]
        out[c] = (round(lsb + (r0 - l0) + rsb), segs2)
    return out

if __name__ == "__main__":
    F = build_final()
    for c in "0123456789":
        a, s = F[c]; x0_, _, x1_, _ = bounds(s)
        print(c, "adv", a, "lsb", round(x0_), "rsb", round(a - x1_))
