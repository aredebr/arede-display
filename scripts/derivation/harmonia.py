"""Canto do A4 + E4 levado ao alfabeto.

Bojo = retângulo com ombro do r por fora (N_OUT 166.8 × 162.5) e raio interno do r
por dentro (N_IN 66.8 × 71.5). Laterais 113.4, topo/base 96.1, sem overshoot (0–494.2).
Onde bojo encontra haste que termina: canto meio-redondo (N_OUT × 0.5), como o pé do A4.
"""
import pathops
from a2 import _corner, N_OUT, N_IN, TOP, STEM
from study import to_skia, from_skia
from variants import a_var, e_var

ARM = 96.1
CUT = 162.5
L, R = 49.0, 565.5          # caixa 516, a largura do o


def rrect(x0, y0, x1, y1, shape, s):
    """Retângulo com cantos `shape` (anti-horário). s = dict tl/tr/br/bl (0 = canto vivo)."""
    su, sv = shape[-1][0], shape[0][1]
    out = []
    def P(x, y):
        return (x, y)
    # base, da esquerda pra direita
    bl, br, tr, tl = s["bl"], s["br"], s["tr"], s["tl"]
    out.append(("moveTo", ((x0 + su * bl, y0),)))
    out.append(("lineTo", ((x1 - su * br, y0),)))
    if br:
        _, c = _corner(shape, (x1, y0), -1, +1, s=br, reverse=True); out += c
    out.append(("lineTo", ((x1, y1 - sv * tr),)))
    if tr:
        _, c = _corner(shape, (x1, y1), -1, -1, s=tr); out += c
    out.append(("lineTo", ((x0 + su * tl, y1),)))
    if tl:
        _, c = _corner(shape, (x0, y1), +1, -1, s=tl, reverse=True); out += c
    out.append(("lineTo", ((x0, y0 + sv * bl),)))
    if bl:
        _, c = _corner(shape, (x0, y0), +1, +1, s=bl); out += c
    out.append(("closePath", ()))
    return out


def box(x0, y0, x1, y1):
    return rrect(x0, y0, x1, y1, N_OUT, dict(tl=0, tr=0, br=0, bl=0))


def _op(op, a, b):
    return from_skia(pathops.op(to_skia(a), to_skia(b), op))


def sub(a, b): return _op(pathops.PathOp.DIFFERENCE, a, b)
def uni(a, b): return _op(pathops.PathOp.UNION, a, b)
def inter(a, b): return _op(pathops.PathOp.INTERSECTION, a, b)


def ring(x0, y0, x1, y1, so, si, side=STEM, tb=ARM):
    """Anel: externo com ombros (escala por canto so), contraforma com raio interno (si)."""
    outer = rrect(x0, y0, x1, y1, N_OUT, so)
    inner = rrect(x0 + side, y0 + tb, x1 - side, y1 - tb, N_IN, si)
    return sub(outer, inner)


FULL = dict(tl=1, tr=1, br=1, bl=1)


def o_h():
    return 614.0, ring(L, 0, R, TOP, FULL, FULL)


def c_h():
    shape = ring(L, 0, R, TOP, FULL, FULL)
    shape = sub(shape, box(R - STEM - 1, CUT, R + 10, TOP - CUT))
    return 604.0, shape


def d_h():
    bowl = ring(L, 0, R, TOP, dict(tl=1, tr=1, br=0.5, bl=1), FULL)
    return 638.0, uni(bowl, box(R - STEM, 81.25, R, 661.5))


def mirror(item, W):
    w, segs = item
    m = [(op, tuple((W - x, y) for x, y in args)) for op, args in segs]
    return w, from_skia(pathops.simplify(to_skia(m)))


def flipdesc(item):
    """Vira na vertical (altura-x ↔ base) e leva a haste até −200."""
    w, segs = item
    m = [(op, tuple((x, TOP - y) for x, y in args)) for op, args in segs]
    return w, from_skia(pathops.simplify(to_skia(m)))


def b_h():
    return mirror(d_h(), 638.0)


def q_h():
    bowl = ring(L, 0, R, TOP, dict(tl=1, tr=0.5, br=1, bl=1), FULL)
    return 638.0, uni(bowl, box(R - STEM, -200.0, R, TOP - 81.25))


def p_h():
    return mirror(q_h(), 638.0)


def tail_shape(x0, x1, ty=-200.0 + CUT):
    """Rabo = metade de baixo de um anel, cortada na horizontal onde a curva fica vertical."""
    r = ring(x0, -200.0, x1, 300.0, dict(tl=0, tr=0, br=1, bl=1), dict(tl=0, tr=0, br=1, bl=1))
    return inter(r, box(x0 - 10, -210.0, x1 + 10, ty))


def g_h():
    bowl = ring(L, 0, R, TOP, dict(tl=1, tr=0.5, br=1, bl=1), FULL)
    stem = box(R - STEM, -200.0 + CUT, R, TOP - 81.25)
    return 638.0, uni(uni(bowl, stem), tail_shape(L, R))


def u_h(x0=69.6, x1=542.0):
    body = ring(x0, 0, x1, TOP + 400, dict(tl=0, tr=0, br=0.5, bl=1), dict(tl=0, tr=0, br=1, bl=1))
    return 615.0, inter(body, box(x0 - 10, -10, x1 + 10, TOP))


def y_h(x0=69.6, x1=542.0):
    body = ring(x0, 0, x1, TOP + 400, dict(tl=0, tr=0, br=1, bl=1), dict(tl=0, tr=0, br=1, bl=1))
    body = inter(body, box(x0 - 10, -10, x1 + 10, TOP))
    stem = box(x1 - STEM, -200.0 + CUT, x1, TOP)
    return 615.0, uni(uni(body, stem), tail_shape(x0, x1))


def harmonia_set():
    return {
        "a": a_var(R=R, foot="meio"),
        "e": e_var(R=R, mode="pequeno"),
        "o": o_h(), "c": c_h(), "d": d_h(), "b": b_h(), "q": q_h(), "p": p_h(),
        "g": g_h(), "u": u_h(), "y": y_h(),
    }
