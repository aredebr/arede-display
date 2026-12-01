"""Digit candidates on the Arede ruler. Each entry: name -> (advance, segs). Keys like '6.a'."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capslib import *
from digits import build as build_current

W, SB = 520, 52
x0, x1 = SB, SB + W
ADV = W + 2 * SB


def cu_for(hb):
    return 162.5 * fit(SH, hb, W)[1]


def iw_for(hb):
    return 66.8 * fit(IN, hb - 2 * HZ, W - 2 * STEM)[1] + 2


def six_square(hb, arm="c"):
    """Closed lower bowl of height hb, left stem up to the top, top arm to the right."""
    bowl = ring(x0, 0, x1, hb)
    up = ring(x0, hb - HZ, x1, H)
    cu = cu_for(H - hb + HZ); iw = iw_for(H - hb + HZ)
    if arm == "c":      # terminal turns down like the c
        up = sub(up, box(x1 - STEM - iw, hb - HZ - 10, x1 + 10, H - cu))
    elif arm == "flat":  # straight arm, square end
        up = sub(up, box(x0 + STEM, hb - HZ - 10, x1 + 10, H - HZ))
        up = sub(up, box(x1 - 30, H - HZ - 10, x1 + 10, H + 10))
    return uni(bowl, up)


def six_diag(hb, top_x=None, t=None):
    """Closed lower bowl with a straight spine rising to the top right."""
    bowl = ring(x0, 0, x1, hb)
    t = t or STEM * 1.12
    top_x = top_x or (x1 - 40)
    yb = hb * 0.5
    spine = poly((x0, yb), (x0 + t, yb), (top_x, H), (top_x - t, H))
    spine = inter(spine, box(x0, 0, x1, H))
    # keep the counter of the bowl clean
    counter = rrect(x0 + STEM, HZ, x1 - STEM, hb - HZ, *[fit(c, hb - 2 * HZ, W - 2 * STEM) for c in (IN, IN, IN, IN)])
    return sub(uni(bowl, spine), counter)


def five(hb, join="sharp", bar_cut=0, slant=0):
    """Top bar, left stem, lower bowl open at the left with the 2's terminal."""
    if join == "round":
        lo = ring(x0, 0, x1, hb)
    else:
        lo = ring(x0, 0, x1, hb, tl=NO, itl=NO)
    cu = cu_for(hb); iw = iw_for(hb)
    lo = sub(lo, box(x0 - 10, cu, x0 + STEM + iw, hb - HZ + 0.01))
    stem = poly((x0, hb), (x0 + STEM, hb), (x0 + STEM + slant, H), (x0 + slant, H))
    stem = uni(stem, box(x0, hb - HZ, x0 + STEM, hb + 1))
    bar = box(x0 + slant, H - HZ, x1 - bar_cut, H)
    return uni(lo, stem, bar)


def two_diag(ys=400, t=STEM * 1.15):
    a = arch(x0, x1, top=H, floor=ys)
    cu = cu_for(2 * (H - ys)); iw = iw_for(2 * (H - ys))
    a = sub(a, box(x0 - 10, ys - 10, x0 + STEM + iw, H - cu))
    diag = poly((x1 - t, ys + 1), (x1, ys + 1), (x0 + t, HZ - 1), (x0, HZ - 1))
    diag = inter(diag, box(x0, 0, x1, H))
    return uni(a, diag, box(x0, 0, x1, HZ))


def three_flat(hb=420, t=STEM * 1.15):
    xm = x0 + W * 0.36
    lo = ring(x0, 0, x1, hb)
    cu = cu_for(hb); iw = iw_for(hb)
    lo = sub(lo, box(x0 - 10, cu, x0 + STEM + iw, hb - HZ + 0.01))
    lo = sub(lo, box(x0 - 10, hb - HZ - 1, xm, hb + 10))
    diag = poly((x1 - t, H - HZ + 1), (x1, H - HZ + 1), (xm + t, hb - 1), (xm, hb - 1))
    return uni(lo, diag, box(x0 + 10, H - HZ, x1, H))


def four_diag(yb=190, t=STEM * 1.15):
    sx = x1 - STEM - 50
    stem = box(sx, 0, sx + STEM, H)
    bar = box(x0, yb, x1, yb + HZ)
    diag = poly((x0, yb + HZ - 1), (x0 + t, yb + HZ - 1), (sx + STEM, H), (sx + STEM - t, H))
    return uni(stem, bar, inter(diag, box(x0, 0, x1, H)))


def eight_small_top(ins=22, split=420):
    lo = ring(x0, 0, x1, split)
    up = ring(x0 + ins, split - HZ, x1 - ins, H)
    return uni(lo, up)


def one(base=False):
    s0 = SB + 140
    g = uni(box(s0, 0, s0 + STEM, H), poly((s0 + 1, H), (s0 + 1, H - 150), (SB + 10, H - 250), (SB + 10, H - 140)))
    adv = STEM + 290
    if base:
        c = s0 + STEM / 2
        g = uni(g, box(c - 140, 0, c + 140, HZ))
    return adv, g


def seven(foot=130, t=STEM * 1.08):
    return uni(box(x0, H - HZ, x1, H), poly((x1 - t, H - HZ + 1), (x1, H - HZ + 1), (x0 + foot + t, 0), (x0 + foot, 0)))


def build():
    G = {}
    cur = build_current()
    for c in "0123456789":
        G[c + ".hoje"] = cur[c]
    G["0.b"] = (440 + 2 * SB, ring(SB, 0, SB + 440, H))
    G["1.b"] = one(base=True)
    G["2.b"] = (ADV, two_diag())
    G["3.b"] = (ADV, three_flat())
    G["4.b"] = (ADV, four_diag())
    G["5.b"] = (ADV, five(420, "sharp", bar_cut=10))
    G["5.c"] = (ADV, five(420, "sharp", bar_cut=10, slant=30))
    G["6.a"] = (ADV, six_diag(430, top_x=x0 + W * 0.72))
    G["6.b"] = (ADV, six_diag(430))
    G["6.c"] = (ADV, six_square(430, "flat"))
    for k in ("a", "b", "c"):
        G["9." + k] = (ADV, flip_v(flip_h(G["6." + k][1], ADV)))
    G["7.b"] = (ADV, seven(foot=190))
    G["8.b"] = (ADV, eight_small_top())
    return G


if __name__ == "__main__":
    from rend import render, letter
    G = build()
    rows = []
    for c in "0123456789":
        rows.append([(G[k][0], svg_d(G[k][1])) for k in sorted(G) if k.startswith(c + ".")])
    rows.append([letter(c) for c in "OSBGbeZ"])
    render(rows, "cand.png", scale=0.12)
