"""e = a girado 180°; rabo de g e y = arco do u comprido, curvando na vertical do bojo."""
from fontTools.misc.bezierTools import splitCubic
from a2 import a3, _corner, N_OUT, N_IN
from redondo import q_r, _idx
from study import load_raw

ARM = 96.1


def e_rot(width=577.0):
    """e = a3 girado 180°: gancho do a vira o terminal do e, bojo vira o olho."""
    w, segs = a3()
    C, D = 578.0, 494.2
    return width, [(op, tuple((C - x, D - y) for x, y in args)) for op, args in segs]


def tail(xo, xi, left, li, bottom=-200.0):
    """Segmentos do rabo: desce pela borda interna da haste, arco do u para a
    esquerda, sobe até cortar na horizontal onde a curva externa fica vertical,
    volta pelo arco externo e sobe pela borda externa."""
    ty = bottom + 162.5
    fy = bottom + ARM
    segs = [("lineTo", ((xi, fy + 71.5),))]
    _, c = _corner(N_IN, (xi, fy), -1, +1); segs += c
    segs.append(("lineTo", ((li + 66.8, fy),)))
    p0, c = _corner(N_IN, (li, fy), +1, +1, reverse=True)
    (op, (c1, c2, p3)), = c
    first, _ = splitCubic(p0, c1, c2, p3, ty, True)[:2]
    segs.append(("curveTo", tuple(first[1:4])))
    segs.append(("lineTo", ((left, ty),)))
    _, c = _corner(N_OUT, (left, bottom), +1, +1); segs += c
    segs.append(("lineTo", ((xo - 166.8, bottom),)))
    _, c = _corner(N_OUT, (xo, bottom), -1, +1, reverse=True); segs += c
    return segs


def g_tail():
    w, segs = q_r()
    segs = list(segs)
    i = _idx(segs, "lineTo", (452.3, -200.0), tol=1.5)
    j = _idx(segs, "lineTo", (565.5, -200.0), tol=1.5, start=i)
    segs[i:j + 1] = tail(565.5, 452.3, 49.0, 164.0)
    return w, segs


def y_tail():
    w, segs = load_raw("u")
    segs = list(segs)
    i = _idx(segs, "lineTo", (428.6, 0.0))
    j = _idx(segs, "lineTo", (542.0, 0.0))
    segs[i:j + 1] = tail(542.0, 428.6, 69.5, 183.0)
    return w, segs
