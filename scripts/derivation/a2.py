"""a de dois andares no padrão do r.

Topo = r espelhado (o ombro direito do n.alt), braço cortado reto como a ponta do r.
Bojo = cantos do u/n (ombro externo 166.8 × 162.5, interno 66.8 × 71.5).
Pé: 'redondo' (canto do u, regra redondinho) ou 'reto' (haste até a base, recorte do u 1.1).
"""

# ombro externo do n.alt, canto superior esquerdo, do lado (vertical) até o plano
# coordenadas locais (u para dentro na horizontal, v para dentro na vertical)
N_OUT = [(0.0, 162.5), (0.0, 124.6), (10.2, 86.7), (34.0, 57.7),
         (66.8, 17.9), (116.4, 3.7), (166.8, 0.0)]
# ombro interno do r / n.alt
N_IN = [(0.0, 71.5), (0.0, 31.9), (27.6, 4.3), (66.8, 0.0)]

TOP = 494.2
ARM_Y = 398.1
STEM = 113.4


def _corner(shape, V, sx, sy, s=1.0, reverse=False):
    """Mapeia o canto normalizado para o vértice V.
    sx=+1: plano segue para a direita; -1: para a esquerda.
    sy=+1: lado segue para cima (canto de baixo); -1: lado segue para baixo (canto de cima).
    Devolve (ponto inicial, lista de curveTo) do lado para o plano (ou o contrário)."""
    pts = [(V[0] + sx * u * s, V[1] + sy * v * s) for u, v in shape]
    if reverse:
        pts = pts[::-1]
    segs = []
    for i in range(1, len(pts), 3):
        segs.append(("curveTo", tuple(pts[i:i + 3])))
    return pts[0], segs


def a2(xo=529.0, width=599.0, left=49.0, bar=(210.0, 303.0), pe="redondo",
       s_top_out=0.85, s_top_in=0.6, tip=None):
    xi = xo - STEM
    tip = xo - 305.2 if tip is None else tip
    lo, hi = bar
    out = []
    # ---- contorno externo (anti-horário)
    out.append(("moveTo", ((left + 166.8, 0.0),)))
    if pe == "redondo":
        out.append(("lineTo", ((xo - 166.8, 0.0),)))
        p0, c = _corner(N_OUT, (xo, 0.0), -1, +1, reverse=True)
        out += c
    else:  # haste reta até a base, bojo entra na haste com o recorte do u 1.1
        out.append(("lineTo", ((xi - 53.9, -0.1),)))
        out.append(("lineTo", ((xi - 53.9, 0.8),)))
        out.append(("curveTo", ((xi - 35.6, 1.8), (xi - 17.4, 4.3), (xi, 9.1))))
        out.append(("lineTo", ((xi, 0.0),)))
        out.append(("lineTo", ((xo, 0.0),)))
    out.append(("lineTo", ((xo, TOP - 162.5),)))
    p0, c = _corner(N_OUT, (xo, TOP), -1, -1)
    out += c
    out.append(("lineTo", ((tip, TOP),)))
    out.append(("lineTo", ((tip, ARM_Y),)))
    out.append(("lineTo", ((xi - 66.8, ARM_Y),)))
    p0, c = _corner(N_IN, (xi, ARM_Y), -1, -1, reverse=True)
    out += c
    out.append(("lineTo", ((xi, hi),)))
    out.append(("lineTo", ((left + 166.8 * s_top_out, hi),)))
    p0, c = _corner(N_OUT, (left, hi), +1, -1, s=s_top_out, reverse=True)
    out += c
    out.append(("lineTo", ((left, 162.5),)))
    p0, c = _corner(N_OUT, (left, 0.0), +1, +1)
    out += c
    out.append(("closePath", ()))

    # ---- contraforma de baixo (horário)
    cl, cb, ct = left + 115.0, 95.0, lo
    cnt = [("moveTo", ((cl + 66.8 * s_top_in, ct),)),
           ("lineTo", ((xi - 66.8 * s_top_in, ct),))]
    p0, c = _corner(N_IN, (xi, ct), -1, -1, s=s_top_in, reverse=True)
    cnt += c
    cnt.append(("lineTo", ((xi, cb + 71.5),)))
    p0, c = _corner(N_IN, (xi, cb), -1, +1)
    cnt += c
    cnt.append(("lineTo", ((cl + 66.8, cb),)))
    p0, c = _corner(N_IN, (cl, cb), +1, +1, reverse=True)
    cnt += c
    cnt.append(("lineTo", ((cl, ct - 71.5 * s_top_in),)))
    p0, c = _corner(N_IN, (cl, ct), +1, -1, s=s_top_in)
    cnt += c
    cnt.append(("closePath", ()))
    return width, cnt + out


def a3(xo=529.0, width=599.0, left=49.0, bar=(205.0, 298.0), s_top_out=0.83, s_top_in=0.5,
       term_y=None, leg=115.0):
    """a de dois andares com o topo = arco do n inteiro: o ombro esquerdo desce na
    vertical do bojo (borda de fora em `left`, traço `leg`) e termina com corte
    horizontal onde a curva fica vertical (494.2 − 162.5 = 331.7). Pé redondo."""
    from fontTools.misc.bezierTools import splitCubic
    xi = xo - STEM
    lo, hi = bar
    ty = TOP - 162.5 if term_y is None else term_y
    li = left + leg  # borda interna da perna do gancho = borda da contraforma
    out = []
    out.append(("moveTo", ((left + 166.8, 0.0),)))
    out.append(("lineTo", ((xo - 166.8, 0.0),)))
    _, c = _corner(N_OUT, (xo, 0.0), -1, +1, reverse=True); out += c
    out.append(("lineTo", ((xo, TOP - 162.5),)))
    _, c = _corner(N_OUT, (xo, TOP), -1, -1); out += c
    out.append(("lineTo", ((left + 166.8, TOP),)))
    # ombro esquerdo externo, do plano até o lado; corta no terminal
    _, c = _corner(N_OUT, (left, TOP), +1, -1, reverse=True); out += c
    if ty < TOP - 162.5:
        out.append(("lineTo", ((left, ty),)))
    # ombro esquerdo interno, cortado na altura do terminal
    p = [(li + u, 398.1 - v) for u, v in N_IN]
    if ty > p[0][1]:
        pieces = splitCubic(p[0], p[1], p[2], p[3], ty, True)
        seg = pieces[-1]
    else:
        seg = p
    out.append(("lineTo", (seg[0],)))
    if ty < p[0][1]:
        out[-1] = ("lineTo", ((li, ty),))
        out.append(("lineTo", (p[0],)))
    out.append(("curveTo", tuple(seg[1:4])))
    out.append(("lineTo", ((xi - 66.8, ARM_Y),)))
    _, c = _corner(N_IN, (xi, ARM_Y), -1, -1, reverse=True); out += c
    out.append(("lineTo", ((xi, hi),)))
    out.append(("lineTo", ((left + 166.8 * s_top_out, hi),)))
    _, c = _corner(N_OUT, (left, hi), +1, -1, s=s_top_out, reverse=True); out += c
    out.append(("lineTo", ((left, 162.5),)))
    _, c = _corner(N_OUT, (left, 0.0), +1, +1); out += c
    out.append(("closePath", ()))

    cl, cb, ct = left + 115.0, 95.0, lo
    cnt = [("moveTo", ((cl + 66.8 * s_top_in, ct),)),
           ("lineTo", ((xi - 66.8 * s_top_in, ct),))]
    _, c = _corner(N_IN, (xi, ct), -1, -1, s=s_top_in, reverse=True); cnt += c
    cnt.append(("lineTo", ((xi, cb + 71.5),)))
    _, c = _corner(N_IN, (xi, cb), -1, +1); cnt += c
    cnt.append(("lineTo", ((cl + 66.8, cb),)))
    _, c = _corner(N_IN, (cl, cb), +1, +1, reverse=True); cnt += c
    cnt.append(("lineTo", ((cl, ct - 71.5 * s_top_in),)))
    _, c = _corner(N_IN, (cl, ct), +1, -1, s=s_top_in); cnt += c
    cnt.append(("closePath", ()))
    return width, cnt + out
