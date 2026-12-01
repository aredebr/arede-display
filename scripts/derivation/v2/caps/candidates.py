import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capslib import *

def build():
    G = {}
    # reference shapes exactly as the released capitals build them
    O = ring(52, 0, 621, H)
    yp = H * 0.44
    P = uni(ring(69, yp, 575, H, tl=NO, bl=NO, itl=NI, ibl=NI), box(69, 0, 69 + STEM, H))

    # A: the arch of the n with a bar
    a = arch(65, 605)
    G["A.arch"] = (670.5, uni(a, box(65 + STEM - 1, 214, 605 - STEM + 1, 214 + HZ)))
    # N: the n of the lowercase at cap height
    G["N.arch"] = (670.5, a)
    # M: the m of the lowercase at cap height; counters keep the m to n ratio of the lowercase
    cw = 0.757 * (540 - 2 * STEM); aw = cw + 2 * STEM
    m = uni(arch(65, 65 + aw), arch(65 + aw - STEM, 65 + 2 * aw - STEM))
    G["M.arch"] = (65 + 2 * aw - STEM + 65.5, m)
    # W: the same double arch turned over
    G["W.cup"] = (65 + 2 * aw - STEM + 65.5, flip_v(m))
    # Y: the cup of the u on a stem
    x0, x1, yc = 40, 566, 262
    cx = (x0 + x1) / 2
    y = uni(cup(x0, x1, bottom=yc), box(cx - STEM / 2, 0, cx + STEM / 2, yc + HZ))
    G["Y.cup"] = (606.0, y)
    # Q: the O that already exists, with a tail
    t = 108.0; top, bot = (395.0, 178.0), (560.0, -92.0)
    dx, dy = bot[0] - top[0], bot[1] - top[1]; L = (dx * dx + dy * dy) ** 0.5; wh = t * L / abs(dy)
    G["Q.diag"] = (674.125, uni(O, poly((top[0] - wh / 2, top[1]), (top[0] + wh / 2, top[1]), (bot[0] + wh / 2, bot[1]), (bot[0] - wh / 2, bot[1]))))
    G["Q.tick"] = (674.125, uni(O, box(404, -112, 404 + STEM, 60)))
    # R: the P that already exists, with a leg
    top, bot = (392.0, yp + 30), (552.0, 0.0)
    dx, dy = bot[0] - top[0], bot[1] - top[1]; L = (dx * dx + dy * dy) ** 0.5; wh = t * L / abs(dy) * 1.03
    G["R.diag"] = (640.0, uni(P, poly((top[0] - wh / 2, top[1]), (top[0] + wh / 2, top[1]), (bot[0] + wh / 2, bot[1]), (bot[0] - wh / 2, bot[1]))))
    # R as an open B: the bowl of the P over an arch whose right leg reaches the baseline
    w = 575 - 69; sc = fit(SH, H - yp, w)[1]
    leg_out = rrect(69, -600, 575, yp + HZ, NO, (N_OUT, sc), NO, NO)
    leg_in = rrect(69 + STEM, -900, 575 - STEM, yp, NI, fit(IN, 9999, w - 2 * STEM), NI, NI)
    G["R.leg"] = (603.25, uni(P, inter(sub(leg_out, leg_in), box(0, 0, 700, yp + HZ + 1))))
    # S: the two bowls of the B, each opened on one side, ending like the C
    x0, x1 = 52, 588; ym = H * 0.5
    up = ring(x0, ym - HZ / 2, x1, H); lo = ring(x0, 0, x1, ym + HZ / 2)
    hb = H - (ym - HZ / 2); sc = fit(SH, hb, x1 - x0)[1]; cu = 162.5 * sc
    iw = 66.8 * fit(IN, hb - 2 * HZ, x1 - x0 - 2 * STEM)[1] + 2
    up = sub(up, box(x1 - STEM - iw, ym - HZ / 2 - 10, x1 + 10, H - cu))
    lo = sub(lo, box(x0 - 10, cu, x0 + STEM + iw, ym + HZ / 2 + 10))
    G["S.square"] = (640.0, uni(up, lo))
    return G

if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as MP
    from matplotlib.patches import PathPatch
    G = build(); names = list(G)
    fig, axes = plt.subplots(2, 6, figsize=(24, 9)); axes = axes.ravel()
    for ax in axes: ax.axis("off")
    for ax, n in zip(axes, names):
        adv, segs = G[n]; v, c = [], []
        for op, a in segs:
            if op == "moveTo": v += a; c += [MP.MOVETO]; st = a[0]
            elif op == "lineTo": v += a; c += [MP.LINETO]
            elif op == "curveTo": v += a; c += [MP.CURVE4] * 3
            elif op == "qCurveTo": v += a; c += [MP.CURVE3] * len(a)
            elif op == "closePath": v += [st]; c += [MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, c), facecolor="#121514", edgecolor="none"))
        for yy in (0, 700): ax.axhline(yy, color="#bbb", lw=0.5)
        ax.axvline(0, color="#bbb", lw=0.5); ax.axvline(adv, color="#bbb", lw=0.5)
        ax.set_xlim(-40, 1000); ax.set_ylim(-160, 760); ax.set_aspect("equal"); ax.set_title(n, fontsize=11)
    fig.tight_layout(); fig.savefig("cand.png", dpi=55)
    for n in names: print(n, G[n][0], [round(v) for v in bounds(G[n][1])])
