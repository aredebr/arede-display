"""Um canto por letra: o bojo fica como estava (cantos do o); só o encontro com a
haste que termina ganha o ângulo mais reto (pé do A4 ou canto do E4)."""
import pathops
from a2 import _corner, N_OUT, N_IN, TOP, STEM
from study import to_skia, from_skia, load
from variants import a_var, e_var
from harmonia import box, uni, inter, sub, tail_shape, R, L, CUT
from refine import y4

# canto do o, normalizado (u pra dentro na horizontal, v pra dentro na vertical)
O_OUT = [(0, 192.3), (0, 106.7), (44.5, 36.9), (126.5, 10.7), (149.5, 3.4), (172.4, 0), (196.7, 0)]
O_IN = [(0, 102.7), (0, 82.9), (6.3, 61.9), (16.9, 45.0), (31.9, 21.1), (58.6, 5.5),
        (87.1, 2.5), (105.7, 0.6), (124.1, 0), (142.7, 0)]
OY0, OY1 = -5.3, 495.9          # overshoot do o
SIDE, TB = 115.5, 96.1          # lateral e topo/base do o
MEIO = (N_OUT, 0.5)             # pé do A4: 83.4 × 81.3
E4 = (N_IN, 1.0)                # canto do E4: 66.8 × 71.5
O = (O_OUT, 1.0)
OI = (O_IN, 1.0)


def rrect2(x0, y0, x1, y1, tl, tr, br, bl):
    """Retângulo com um (shape, escala) por canto; escala 0 = canto vivo."""
    def dims(c):
        sh, s = c
        return (sh[-1][0] * s, sh[0][1] * s) if s else (0, 0)
    out = [("moveTo", ((x0 + dims(bl)[0], y0),)), ("lineTo", ((x1 - dims(br)[0], y0),))]
    if br[1]:
        _, c = _corner(br[0], (x1, y0), -1, +1, s=br[1], reverse=True); out += c
    out.append(("lineTo", ((x1, y1 - dims(tr)[1]),)))
    if tr[1]:
        _, c = _corner(tr[0], (x1, y1), -1, -1, s=tr[1]); out += c
    out.append(("lineTo", ((x0 + dims(tl)[0], y1),)))
    if tl[1]:
        _, c = _corner(tl[0], (x0, y1), +1, -1, s=tl[1], reverse=True); out += c
    out.append(("lineTo", ((x0, y0 + dims(bl)[1]),)))
    if bl[1]:
        _, c = _corner(bl[0], (x0, y0), +1, +1, s=bl[1]); out += c
    out.append(("closePath", ()))
    return out


def o_ring(tl=O, tr=O, br=O, bl=O):
    outer = rrect2(L, OY0, R, OY1, tl, tr, br, bl)
    inner = rrect2(L + SIDE, OY0 + TB, R - SIDE, OY1 - TB, OI, OI, OI, OI)
    return sub(outer, inner)


def _h(c):
    return c[0][0][1] * c[1]


def d_1(c=MEIO):
    return 638.0, uni(o_ring(br=c), box(R - STEM, OY0 + _h(c), R, 661.5))


def q_1(c=MEIO):
    return 638.0, uni(o_ring(tr=c), box(R - STEM, -200.0, R, OY1 - _h(c)))


def g_1(c=MEIO):
    body = uni(o_ring(tr=c), box(R - STEM, -200.0 + CUT, R, OY1 - _h(c)))
    return 638.0, uni(body, tail_shape(L, R))


def mirror(item, W):
    w, segs = item
    m = [(op, tuple((W - x, y) for x, y in args)) for op, args in segs]
    return w, from_skia(pathops.simplify(to_skia(m)))


def b_1(c=MEIO):
    return mirror(d_1(c), 638.0)


def p_1(c=MEIO):
    return mirror(q_1(c), 638.0)


def u_1(c=MEIO, x0=69.6, x1=542.0):
    body = rrect2(x0, 0.0, x1, TOP + 400, (N_OUT, 0), (N_OUT, 0), c, (N_OUT, 1.0))
    inner = rrect2(x0 + STEM, 96.1, x1 - STEM, TOP + 800, (N_IN, 0), (N_IN, 0), (N_IN, 1.0), (N_IN, 1.0))
    return 615.0, inter(sub(body, inner), box(x0 - 10, -10, x1 + 10, TOP))


def um_canto(c=MEIO):
    return {
        "a": a_var(R=R, foot="meio"), "e": e_var(R=R, mode="pequeno"),
        "d": d_1(c), "b": b_1(c), "q": q_1(c), "p": p_1(c), "g": g_1(c), "u": u_1(c),
        "y": y4(),
    }
