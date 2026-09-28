"""Refino de harmonia: a com base estável, e construído (não girado), medidas unificadas.

Régua da família (unidades):
  haste 113.4 · horizontais 94 (barras) / 96.1 (arcos e rabos)
  ombro do r: externo 166.8 × 162.5, interno 66.8 × 71.5
  terminal: corte horizontal onde o canto externo fica vertical (162.5 do plano)
  respiro entre terminal e barra: 37.5
"""
from fontTools.misc.bezierTools import splitCubic
from a2 import _corner, N_OUT, N_IN, TOP, ARM_Y, STEM
from tails import tail, ARM
from redondo import q_r, _idx
from study import load_raw

BAR = 94.0
CUT = 162.5  # altura do corte do terminal, medida a partir do plano


def rrect_cw(x0, y0, x1, y1, s_top=1.0, s_bot=1.0):
    """Contraforma: retângulo com cantos N_IN, sentido horário."""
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


def _inner_cut(x_edge, y_flat, ty, sx):
    """Canto interno N_IN em (x_edge, y_flat), do lado para o plano, cortado na
    horizontal ty. sx=-1: o plano segue para a esquerda (terminal à direita)."""
    p = [(x_edge + sx * u, y_flat + v) for u, v in N_IN]
    if ty < p[0][1]:
        seg = splitCubic(p[0], p[1], p[2], p[3], ty, True)[-1]
        return [("lineTo", (seg[0],)), ("curveTo", tuple(seg[1:4]))]
    return [("lineTo", ((x_edge, ty),)), ("lineTo", (p[0],)), ("curveTo", tuple(p[1:4]))]


def a4(L=49.0, R=529.0, width=599.0, bar_top=298.0):
    """a de dois andares: arco do n em cima, gancho em curva à esquerda,
    bojo com os ombros do r, haste reta até a base (pé plano, canto vivo)."""
    xl, xr = L + STEM, R - STEM
    bt, bb = bar_top, bar_top - BAR
    ty = TOP - CUT
    out = [("moveTo", ((L + 166.8, 0.0),)),
           ("lineTo", ((R, 0.0),)),
           ("lineTo", ((R, ty),))]
    _, c = _corner(N_OUT, (R, TOP), -1, -1); out += c
    out.append(("lineTo", ((L + 166.8, TOP),)))
    _, c = _corner(N_OUT, (L, TOP), +1, -1, reverse=True); out += c   # até (L, ty)
    # interno do gancho: canto em (xl, ARM_Y) cortado em ty (o plano segue p/ direita)
    p = [(xl + u, ARM_Y - v) for u, v in N_IN]
    if ty > p[0][1]:
        seg = splitCubic(p[0], p[1], p[2], p[3], ty, True)[-1]
        out.append(("lineTo", (seg[0],))); out.append(("curveTo", tuple(seg[1:4])))
    else:
        out.append(("lineTo", ((xl, ty),))); out.append(("lineTo", (p[0],))); out.append(("curveTo", tuple(p[1:4])))
    out.append(("lineTo", ((xr - 66.8, ARM_Y),)))
    _, c = _corner(N_IN, (xr, ARM_Y), -1, -1, reverse=True); out += c  # desce a haste por dentro
    out.append(("lineTo", ((xr, bt),)))
    out.append(("lineTo", ((L + 166.8 * 0.83, bt),)))
    _, c = _corner(N_OUT, (L, bt), +1, -1, s=0.83, reverse=True); out += c
    out.append(("lineTo", ((L, CUT),)))
    _, c = _corner(N_OUT, (L, 0.0), +1, +1); out += c
    out.append(("closePath", ()))
    cnt = rrect_cw(xl, ARM_Y - TOP + TOP - (TOP - 95.0) if False else 95.0, xr, bb, s_top=0.5, s_bot=1.0)
    return width, cnt + out


def e4(L=49.0, R=529.0, width=577.0, bar_bottom=200.0):
    """e: arco do n em cima (olho) e embaixo (bojo com terminal); barra plana até
    a borda direita com canto vivo; terminal cortado onde o canto fica vertical."""
    xl, xr = L + STEM, R - STEM
    bb, bt = bar_bottom, bar_bottom + BAR
    fy = ARM  # teto do bojo de baixo = espessura do arco
    out = [("moveTo", ((L + 166.8, 0.0),)),
           ("lineTo", ((R - 166.8, 0.0),))]
    _, c = _corner(N_OUT, (R, 0.0), -1, +1, reverse=True); out += c   # sobe até (R, CUT)
    out.append(("lineTo", ((xr, CUT),)))                              # corte do terminal
    out += _inner_cut(xr, fy, CUT, -1)                                # desce por dentro do terminal
    out.append(("lineTo", ((xl + 66.8, fy),)))
    _, c = _corner(N_IN, (xl, fy), +1, +1, reverse=True); out += c   # sobe por dentro da haste
    out.append(("lineTo", ((xl, bb),)))
    out.append(("lineTo", ((R, bb),)))                                # barra plana até a borda
    out.append(("lineTo", ((R, TOP - CUT),)))                         # lado direito reto
    _, c = _corner(N_OUT, (R, TOP), -1, -1); out += c
    out.append(("lineTo", ((L + 166.8, TOP),)))
    _, c = _corner(N_OUT, (L, TOP), +1, -1, reverse=True); out += c
    out.append(("lineTo", ((L, CUT),)))
    _, c = _corner(N_OUT, (L, 0.0), +1, +1); out += c
    out.append(("closePath", ()))
    eye = rrect_cw(xl, bt, xr, ARM_Y, s_top=1.0, s_bot=0.45)
    return width, eye + out


def g4():
    w, segs = q_r()
    segs = list(segs)
    i = _idx(segs, "lineTo", (452.3, -200.0), tol=1.5)
    j = _idx(segs, "lineTo", (565.5, -200.0), tol=1.5, start=i)
    segs[i:j + 1] = tail(565.5, 452.3, 49.0, 49.0 + STEM)
    return w, segs


def y4():
    w, segs = load_raw("u")
    segs = list(segs)
    i = _idx(segs, "lineTo", (428.6, 0.0))
    j = _idx(segs, "lineTo", (542.0, 0.0))
    segs[i:j + 1] = tail(542.0, 428.6, 69.6, 69.6 + STEM)
    return w, segs


def refined():
    return {"a": a4(), "e": e4(), "g": g4(), "y": y4()}
