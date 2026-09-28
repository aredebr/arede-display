"""Variações de a e e para escolha."""
from fontTools.misc.bezierTools import splitCubic
from a2 import _corner, N_OUT, N_IN, TOP, ARM_Y, STEM
from tails import ARM

BAR = 94.0
CUT = 162.5
L = 49.0


def counter_cw(x0, y0, x1, y1, s_top=1.0, s_bot=1.0):
    """Contraforma com cantos N_IN (horário). Se os cantos não cabem na altura,
    reduz os dois proporcionalmente."""
    h = y1 - y0
    need = 71.5 * (s_top + s_bot)
    if need > h - 2:
        f = (h - 2) / need
        s_top, s_bot = s_top * f, s_bot * f
    cnt = [("moveTo", ((x0 + 66.8 * s_top, y1),)),
           ("lineTo", ((x1 - 66.8 * s_top, y1),))]
    _, c = _corner(N_IN, (x1, y1), -1, -1, s=s_top, reverse=True); cnt += c
    cnt.append(("lineTo", ((x1, y0 + 71.5 * s_bot),)))
    _, c = _corner(N_IN, (x1, y0), -1, +1, s=s_bot); cnt += c
    cnt.append(("lineTo", ((x0 + 66.8 * s_bot, y0),)))
    _, c = _corner(N_IN, (x0, y0), +1, +1, s=s_bot, reverse=True); cnt += c
    cnt.append(("lineTo", ((x0, y1 - 71.5 * s_top),)))
    _, c = _corner(N_IN, (x0, y1), +1, -1, s=s_top); cnt += c
    cnt.append(("closePath", ()))
    return cnt


def _inner_cut(x_edge, y_flat, ty, sx, sy=+1):
    """Canto interno N_IN em (x_edge, y_flat), do lado para o plano, cortado em ty.
    sx: sentido do plano; sy=+1 canto acima do plano, -1 abaixo."""
    p = [(x_edge + sx * u, y_flat + sy * v) for u, v in N_IN]
    cross = (ty < p[0][1]) if sy > 0 else (ty > p[0][1])
    if cross:
        seg = splitCubic(p[0], p[1], p[2], p[3], ty, True)[-1]
        return [("lineTo", (seg[0],)), ("curveTo", tuple(seg[1:4]))]
    return [("lineTo", ((x_edge, ty),)), ("lineTo", (p[0],)), ("curveTo", tuple(p[1:4]))]


def a_var(R=529.0, foot="redondo", bar_top=298.0, width=None):
    """a de dois andares: arco do n em cima, gancho em curva à esquerda, bojo
    com ombros do r. foot: redondo | meio | recorte | plano."""
    width = R + 70.0 if width is None else width
    xl, xr = L + STEM, R - STEM
    bt, bb = bar_top, bar_top - BAR
    ty = TOP - CUT
    out = [("moveTo", ((L + 166.8, 0.0),))]
    if foot == "redondo":
        out.append(("lineTo", ((R - 166.8, 0.0),)))
        _, c = _corner(N_OUT, (R, 0.0), -1, +1, reverse=True); out += c
    elif foot == "meio":
        out.append(("lineTo", ((R - 83.4, 0.0),)))
        _, c = _corner(N_OUT, (R, 0.0), -1, +1, s=0.5, reverse=True); out += c
    elif foot == "recorte":
        out += [("lineTo", ((xr - 53.9, 0.8),)),
                ("curveTo", ((xr - 35.6, 1.8), (xr - 17.4, 4.3), (xr, 9.1))),
                ("lineTo", ((xr, 0.0),)),
                ("lineTo", ((R, 0.0),))]
    else:  # plano
        out.append(("lineTo", ((R, 0.0),)))
    out.append(("lineTo", ((R, ty),)))
    _, c = _corner(N_OUT, (R, TOP), -1, -1); out += c
    out.append(("lineTo", ((L + 166.8, TOP),)))
    _, c = _corner(N_OUT, (L, TOP), +1, -1, reverse=True); out += c
    out += _inner_cut(xl, ARM_Y, ty, +1, sy=-1)
    out.append(("lineTo", ((xr - 66.8, ARM_Y),)))
    _, c = _corner(N_IN, (xr, ARM_Y), -1, -1, reverse=True); out += c
    out.append(("lineTo", ((xr, bt),)))
    out.append(("lineTo", ((L + 166.8 * 0.83, bt),)))
    _, c = _corner(N_OUT, (L, bt), +1, -1, s=0.83, reverse=True); out += c
    out.append(("lineTo", ((L, CUT),)))
    _, c = _corner(N_OUT, (L, 0.0), +1, +1); out += c
    out.append(("closePath", ()))
    cnt = counter_cw(xl, 95.0, xr, bb, s_top=0.5, s_bot=1.0)
    return width, cnt + out


def e_var(R=529.0, mode="vivo", bar_bottom=206.0, width=None):
    """e: mode girado (a redondo girado 180°) | vivo (lado reto, canto vivo na barra)
    | pequeno (lado reto, canto interno N_IN na barra)."""
    width = R + 48.0 if width is None else width
    if mode == "girado":
        w, segs = a_var(R, foot="redondo", bar_top=TOP - bar_bottom)
        C = L + R
        return width, [(op, tuple((C - x, TOP - y) for x, y in args)) for op, args in segs]
    xl, xr = L + STEM, R - STEM
    bb, bt = bar_bottom, bar_bottom + BAR
    fy = ARM
    out = [("moveTo", ((L + 166.8, 0.0),)),
           ("lineTo", ((R - 166.8, 0.0),))]
    _, c = _corner(N_OUT, (R, 0.0), -1, +1, reverse=True); out += c
    out.append(("lineTo", ((xr, CUT),)))
    out += _inner_cut(xr, fy, CUT, -1)
    out.append(("lineTo", ((xl + 66.8, fy),)))
    _, c = _corner(N_IN, (xl, fy), +1, +1, reverse=True); out += c
    out.append(("lineTo", ((xl, bb),)))
    if mode == "pequeno":
        out.append(("lineTo", ((R - 66.8, bb),)))
        _, c = _corner(N_IN, (R, bb), -1, +1, reverse=True); out += c   # sobe até (R, bb+71.5)
    else:
        out.append(("lineTo", ((R, bb),)))
    out.append(("lineTo", ((R, TOP - CUT),)))
    _, c = _corner(N_OUT, (R, TOP), -1, -1); out += c
    out.append(("lineTo", ((L + 166.8, TOP),)))
    _, c = _corner(N_OUT, (L, TOP), +1, -1, reverse=True); out += c
    out.append(("lineTo", ((L, CUT),)))
    _, c = _corner(N_OUT, (L, 0.0), +1, +1); out += c
    out.append(("closePath", ()))
    eye = counter_cw(xl, bt, xr, ARM_Y, s_top=1.0, s_bot=0.45)
    return width, eye + out


W480, W516 = 529.0, 565.5

A_OPTS = [
    ("A1", "pé redondo · caixa 480", dict(R=W480, foot="redondo")),
    ("A2", "pé redondo · caixa 516 (largura do o)", dict(R=W516, foot="redondo")),
    ("A3", "pé meio-redondo · 480", dict(R=W480, foot="meio")),
    ("A4", "pé meio-redondo · 516", dict(R=W516, foot="meio")),
    ("A5", "haste reta com o recorte do u · 480", dict(R=W480, foot="recorte")),
    ("A6", "haste reta com o recorte do u · 516", dict(R=W516, foot="recorte")),
]
E_OPTS = [
    ("E1", "a girado · caixa 480", dict(R=W480, mode="girado")),
    ("E2", "a girado · caixa 516 (largura do o)", dict(R=W516, mode="girado")),
    ("E3", "lado reto, canto interno na barra · 480", dict(R=W480, mode="pequeno")),
    ("E4", "lado reto, canto interno na barra · 516", dict(R=W516, mode="pequeno")),
    ("E5", "lado reto, canto vivo na barra · 480", dict(R=W480, mode="vivo")),
    ("E6", "lado reto, canto vivo na barra · 516", dict(R=W516, mode="vivo")),
]


def a_options():
    return [(k, lbl, a_var(**kw)) for k, lbl, kw in A_OPTS]


def e_options():
    return [(k, lbl, e_var(**kw)) for k, lbl, kw in E_OPTS]
