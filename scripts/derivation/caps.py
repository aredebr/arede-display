"""Maiúsculas na régua do r: haste 113.4, horizontal 96.1, ombro do r escalado pela altura."""
import pathops
from a2 import N_OUT, N_IN, STEM
from harmonia import box, uni, sub, inter
from harmonia2 import rrect2
from study import to_skia, from_skia

HZ = 96.1
CUT0 = 162.5


def caps(H=700.0):
    s = H / 494.2
    cs = CUT0 * s
    SH = (N_OUT, s)          # ombro do r escalado
    IN = (N_IN, s)
    ME = (N_OUT, s * 0.5)    # pé do A4 escalado
    NO = (N_OUT, 0)

    def ring(x0, y0, x1, y1, tl=SH, tr=SH, br=SH, bl=SH, itl=IN, itr=IN, ibr=IN, ibl=IN, side=STEM, tb=HZ):
        # cantos que não cabem na altura ou largura são reduzidos
        h, w = y1 - y0, x1 - x0
        def fit(c, lim_v, lim_h):
            sh, sc = c
            if not sc: return c
            sc = min(sc, (lim_v - 4) / (2 * sh[0][1]), (lim_h - 4) / (2 * sh[-1][0]))
            return (sh, sc)
        outer = rrect2(x0, y0, x1, y1, *[fit(c, h, w) for c in (tl, tr, br, bl)])
        hi, wi = h - 2 * tb, w - 2 * side
        inner = rrect2(x0 + side, y0 + tb, x1 - side, y1 - tb, *[fit(c, hi, wi) for c in (itl, itr, ibr, ibl)])
        return sub(outer, inner)

    G = {}
    G["O"] = (674.125, ring(52, 0, 621, H))
    c = ring(52, 0, 598, H)
    G["C"] = (643.4375, sub(c, box(598 - STEM - 1, cs, 610, H - cs)))
    g = sub(ring(52, 0, 598, H), box(598 - STEM - 1, cs, 610, H - cs))
    g = uni(g, box(598 - STEM, cs - 5, 598, H * 0.5))
    G["G"] = (661.4375, uni(g, box(598 - STEM - 200, H * 0.5 - HZ, 598, H * 0.5)))
    d = ring(46, 0, 618, H, tl=NO, bl=NO, itl=(N_IN, 0), ibl=(N_IN, 0))
    G["D"] = (665.25, uni(d, box(46, 0, 46 + STEM, H)))
    ym = H * 0.53
    b1 = ring(46, ym - HZ / 2, 600, H, tl=NO, bl=NO, itl=(N_IN, 0), ibl=(N_IN, 0))
    b2 = ring(46, 0, 618, ym + HZ / 2, tl=NO, bl=NO, itl=(N_IN, 0), ibl=(N_IN, 0))
    G["B"] = (663.25, uni(uni(b1, b2), box(46, 0, 46 + STEM, H)))
    yp = H * 0.44
    p = ring(69, yp, 575, H, tl=NO, bl=NO, itl=(N_IN, 0), ibl=(N_IN, 0))
    G["P"] = (603.25, uni(p, box(69, 0, 69 + STEM, H)))
    ye = H * 0.52
    e = uni(box(69, 0, 69 + STEM, H), box(69, H - HZ, 520, H))
    e = uni(e, box(69, 0, 520, HZ))
    G["E"] = (556.4375, uni(e, box(69, ye - HZ / 2, 492, ye + HZ / 2)))
    f = uni(box(69, 0, 69 + STEM, H), box(69, H - HZ, 505, H))
    G["F"] = (535.5, uni(f, box(69, ye - HZ / 2, 477, ye + HZ / 2)))
    h = uni(box(69, 0, 69 + STEM, H), box(586 - STEM, 0, 586, H))
    G["H"] = (656.0, uni(h, box(69, H / 2 - HZ / 2, 586, H / 2 + HZ / 2)))
    G["I"] = (258.75, box(69, 0, 69 + STEM, H))
    G["L"] = (542.9375, uni(box(69, 0, 69 + STEM, H), box(69, 0, 518, HZ)))
    G["T"] = (588.0, uni(box(24, H - HZ, 563, H), box((24 + 563) / 2 - STEM / 2, 0, (24 + 563) / 2 + STEM / 2, H)))
    u = ring(65, 0, 605, H + 600, tl=NO, tr=NO, br=ME, bl=SH, itl=(N_IN, 0), itr=(N_IN, 0))
    G["U"] = (670.5, inter(u, box(50, -10, 620, H)))
    j = ring(34, 0, 563, H + 600, tl=NO, tr=NO, br=SH, bl=SH, itl=(N_IN, 0), itr=(N_IN, 0))
    j = inter(j, box(20, -10, 580, H))
    j = sub(j, box(20, cs, 563 - STEM - 1, H + 10))
    G["J"] = (605.875, j)
    return G
