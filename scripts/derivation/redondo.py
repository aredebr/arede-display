"""Estudo 'redondinho': tudo nasce do r.

Regra: onde bojo/arco encontra uma haste que TERMINA ali (altura-x ou linha de
base), o canto vira ombro redondo (ombro do r nos arcos, canto do o nos bojos).
Onde a haste CONTINUA (ascendente/descendente), o recorte da 1.1 fica.
Ganchos (g, y, j) e pé do t = ombro do r girado/espelhado.
"""
from study import load_raw, load, mutate_points, replace_point

XH = 494.1


# ---------------------------------------------------------------- helpers

def _idx(segs, op, pt, tol=0.25, start=0):
    for i in range(start, len(segs)):
        o, args = segs[i]
        if o == op and args and abs(args[-1][0] - pt[0]) <= tol and abs(args[-1][1] - pt[1]) <= tol:
            return i
    raise ValueError(f"{op} {pt} não encontrado")


def _contours(segs):
    out, cur = [], []
    for s in segs:
        cur.append(s)
        if s[0] == "closePath":
            out.append(cur)
            cur = []
    return out


def _flat(contours):
    return [s for c in contours for s in c]


def _reverse(contour):
    """Inverte a direção de um contorno fechado (moveTo/lineTo/curveTo)."""
    pts = []  # lista de (op, args) com o ponto de início explícito
    start = contour[0][1][0]
    cur = start
    segs = []
    for op, args in contour[1:]:
        if op == "closePath":
            break
        segs.append((op, cur, args))
        cur = args[-1]
    if cur != start:
        segs.append(("lineTo", cur, (start,)))
    rev = [("moveTo", (start,))]
    for op, p0, args in reversed(segs):
        if op == "lineTo":
            rev.append(("lineTo", (p0,)))
        elif op == "curveTo":
            c1, c2, p3 = args
            rev.append(("curveTo", (c2, c1, p0)))
    rev.append(("closePath", ()))
    return rev


def mirror_x(item, width=None):
    w, segs = item
    W = width if width is not None else w
    out = []
    for c in _contours(segs):
        m = [(op, tuple((W - x, y) for x, y in args)) for op, args in c]
        out.append(_reverse(m))
    return w, _flat(out)


def flip_y(item, axis=XH + 0.1):
    w, segs = item
    out = []
    for c in _contours(segs):
        m = [(op, tuple((x, axis - y) for x, y in args)) for op, args in c]
        out.append(_reverse(m))
    return w, _flat(out)


# ---------------------------------------------------------------- arcos (n, m, u)

def n_r():
    return load_raw("n.alt")


def m_r():
    w, segs = load_raw("m")
    segs = list(segs)
    i = _idx(segs, "lineTo", (240.3, 494.1))
    j = _idx(segs, "lineTo", (73.0, 494.1))
    segs[i + 1:j + 1] = [
        ("lineTo", ((240.3, 493.4),)),
        ("curveTo", ((189.9, 490.5), (140.3, 476.3), (107.5, 436.5))),
        ("curveTo", ((83.7, 407.5), (73.7, 369.6), (73.5, 331.7))),
    ]
    return w, segs


def u_r():
    w, segs = load_raw("u")
    segs = list(segs)
    i = _idx(segs, "lineTo", (374.7, 0.8))
    j = _idx(segs, "lineTo", (542.0, 0.0))
    segs[i + 1:j + 1] = [
        ("curveTo", ((425.1, 3.6), (474.7, 17.8), (507.5, 57.6))),
        ("curveTo", ((531.3, 86.6), (541.3, 124.5), (541.5, 162.4))),
    ]
    return w, segs


# ---------------------------------------------------------------- bojos (d, b, q, p, a)

def d_r():
    """d = o + haste: canto inferior direito vira o canto do o (externo e contraforma)."""
    w, segs = load_raw("d")
    counter, outer = _contours(list(segs))
    # contorno externo
    i = _idx(outer, "lineTo", (339.8, -3.3))
    j = _idx(outer, "lineTo", (565.5, 0.1))
    outer[i:j + 1] = [
        ("lineTo", ((307.2, -4.0),)),
        ("lineTo", ((368.7, -5.3),)),
        ("curveTo", ((393.0, -5.9), (415.9, -1.9), (438.9, 5.4))),
        ("curveTo", ((521.0, 31.6), (565.6, 101.4), (565.5, 187.0))),
    ]
    # contraforma: começo e fim trocados pelo canto do o
    assert counter[0][0] == "moveTo" and counter[1][0] == "curveTo"
    head = [("moveTo", ((362.8, 93.3),)),
            ("curveTo", ((344.3, 91.4), (325.9, 90.6), (307.2, 90.8))),
            ("curveTo", ((288.6, 90.6), (270.2, 91.4), (251.6, 93.3)))]
    k = _idx(counter, "lineTo", (450.1, 200.1))
    tail = [("lineTo", ((449.9, 193.5),)),
            ("curveTo", ((449.8, 173.7), (443.7, 152.7), (433.1, 135.8))),
            ("curveTo", ((418.1, 111.9), (391.3, 96.3), (362.8, 93.3))),
            ("closePath", ())]
    counter = head + counter[2:k] + tail
    return w, counter + outer


def _set_stem_end(item, y_from, y_to, xs=(452.4, 565.4), tol=1.5):
    """Move as pontas da haste (pontos em xs com y≈y_from) para y_to."""
    w, segs = item
    def f(x, y):
        if abs(y - y_from) <= tol and any(abs(x - sx) <= tol for sx in xs):
            return (x, y_to)
        return (x, y)
    return w, mutate_points(segs, f)


def b_r():
    return mirror_x(d_r(), 638)


def q_r():
    item = flip_y(d_r())
    return _set_stem_end(item, XH + 0.1 - 661.4, -200.0)


def p_r():
    return mirror_x(q_r(), 638)


def a_r():
    """a de um andar: q redondinho com a haste parando na linha de base (o esporão
    embaixo é o que separa o a do o)."""
    return _set_stem_end(q_r(), -200.0, 0.0)


# ---------------------------------------------------------------- ganchos do r

R_OUT = ((258.2, 493.9), (201.9, 493.5), (144.2, 481.1), (107.5, 436.5),
         (83.7, 407.5), (73.7, 369.6), (73.5, 331.7))
R_IN = ((187.1, 326.6), (187.3, 366.2), (214.7, 393.8), (253.9, 398.1))
R_XO, R_XI, R_TOP, R_ARM = 73.5, 187.05, 494.2, 398.1


def hook_down(xo, bottom, tip, xi=None):
    """Gancho descendente = r girado 180°. xo: borda externa (direita) da haste;
    bottom: base do gancho; tip: x da ponta. Devolve os segmentos do trecho
    que substitui [descida pela borda interna ... subida pela borda externa]."""
    if xi is None:
        xi = xo - (R_XI - R_XO)
    def T(p):  # rotação 180° + translação
        x, y = p
        return (xo + (R_XO - x), bottom + (R_TOP - y))
    o = [T(p) for p in R_OUT]
    n = [T(p) for p in R_IN]
    arm_y = bottom + (R_TOP - R_ARM)
    segs = [
        # desce pela borda interna, curva interna, braço até a ponta
        ("lineTo", (n[0],)),
        ("curveTo", (n[1], n[2], n[3])),
        ("lineTo", ((tip, arm_y),)),
        ("lineTo", ((tip, bottom),)),
        ("lineTo", (o[0],)),
        ("curveTo", (o[1], o[2], o[3])),
        ("curveTo", (o[4], o[5], o[6])),
    ]
    return segs


def g_r():
    w, segs = q_r()
    segs = list(segs)
    # na q_r a haste desce pela borda interna (452.4) até -200 e sobe pela externa
    i = _idx(segs, "lineTo", (452.3, -200.0), tol=1.5)
    j = _idx(segs, "lineTo", (565.5, -200.0), tol=1.5, start=i)
    segs[i:j + 1] = hook_down(565.5, -200.0, 565.5 - 305.2, xi=452.3)
    return w, segs


def y_r():
    w, segs = load_raw("u")
    segs = list(segs)
    i = _idx(segs, "lineTo", (428.6, 0.0))
    j = _idx(segs, "lineTo", (542.0, 0.0))
    segs[i:j + 1] = hook_down(542.0, -200.0, 542.0 - 305.2, xi=428.6)
    return w, segs


def j_r(tip=None):
    w, segs = load_raw("jdotless")
    xo, xi = 189.0, 75.4
    tip = xo - 305.2 if tip is None else tip
    # contorno: sobe pela externa (189), topo, desce pela interna (75.4), gancho
    hook = hook_down(xo, -200.0, tip, xi=xi)
    body = [("moveTo", ((xi, XH),))] + hook + [("lineTo", ((xo, XH),)), ("closePath", ())]
    # direção: igual ao l (anti-horário no UFO? usamos a do jdotless original)
    return w, body


def jdot_r(tip=None):
    w, segs = j_r(tip)
    # ponto do j = componente dotaccentcomb do j original
    from study import components_of, translate
    extra = []
    for base, dx, dy, sx, sy in components_of("j"):
        if base == "jdotless":
            continue
        bw, bsegs = load(base)
        extra.extend(translate(bsegs, dx, dy))
    return w, list(segs) + extra


def t_r():
    """t: pé = r espelhado na vertical (haste à esquerda, braço à direita embaixo)."""
    w, segs = load_raw("t")
    xo, xi, tip = 156.8, 270.4, 398.1
    def T(p):
        x, y = p
        return (xo + (x - R_XO), R_TOP - y)
    o = [T(p) for p in R_OUT]   # externo: de (arm flat) até a haste
    n = [T(p) for p in R_IN]    # interno: da haste até o braço
    arm_y = R_TOP - R_ARM
    body = [
        ("moveTo", (o[0],)),                     # começo do plano externo do pé
        ("lineTo", ((tip, 0.0),)),
        ("lineTo", ((tip, arm_y),)),
        ("lineTo", (n[3],)),
        ("curveTo", (n[2], n[1], n[0])),        # sobe pela contraforma até a haste
        ("lineTo", ((xi, 399.5),)),
        ("lineTo", ((412.8, 399.5),)),
        ("lineTo", ((412.8, 494.1),)),
        ("lineTo", ((xi, 494.1),)),
        ("lineTo", ((xi, 653.4),)),
        ("lineTo", ((xo, 653.4),)),
        ("lineTo", ((xo, 494.1),)),
        ("lineTo", ((26.8, 494.1),)),
        ("lineTo", ((26.8, 399.5),)),
        ("lineTo", ((xo, 399.5),)),
        ("lineTo", (o[6],)),
        ("curveTo", (o[5], o[4], o[3])),
        ("curveTo", (o[2], o[1], o[0])),
        ("closePath", ()),
    ]
    return w, body


# ---------------------------------------------------------------- e

def e_r(bar=(214.0, 308.0)):
    """e: canto inferior direito espelhado do superior; barra com o peso das
    horizontais da família (~94)."""
    w, segs = load_raw("e")
    segs = list(segs)
    i = _idx(segs, "lineTo", (347.4, -5.4))
    segs[i:i + 3] = [
        ("lineTo", ((346.6, -5.4),)),
        ("curveTo", ((407.5, -5.3), (464.7, 12.9), (505.6, 58.7))),
        ("curveTo", ((530.1, 90.7), (544.8, 127.3), (545.0, 168.1))),
        ("lineTo", ((545.7, 176.1),)),
    ]
    lo, hi = bar
    def f(x, y):
        if abs(y - 303.1) <= 0.3 and (abs(x - 431.8) < 0.3 or abs(x - 163.4) < 0.3):
            return (x, hi)
        if abs(y - 219.65) <= 0.2:
            return (x, lo)
        return (x, y)
    segs = mutate_points(segs, f)
    return w, segs


def base_set():
    return {
        "a": a_r(), "b": b_r(), "d": d_r(), "e": e_r(), "g": g_r(),
        "j": jdot_r(), "m": m_r(), "n": n_r(), "p": p_r(), "q": q_r(),
        "t": t_r(), "u": u_r(), "y": y_r(),
    }


# ---------------------------------------------------------------- s, v, w

def _pwl(knots):
    xs = [k[0] for k in knots]; ys = [k[1] for k in knots]
    def f(v):
        if v <= xs[0]:
            return ys[0] + (v - xs[0]) * (ys[1] - ys[0]) / (xs[1] - xs[0])
        for i in range(len(xs) - 1):
            if v <= xs[i + 1]:
                t = (v - xs[i]) / (xs[i + 1] - xs[i])
                return ys[i] + t * (ys[i + 1] - ys[i])
        return ys[-1] + (v - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return f


def s_r():
    """s: terminais horizontais; altura e overshoot do o (-5.3 / 495.9);
    traços de cima e de baixo com 95; espinha intacta."""
    from proposals import s_new
    w, segs = s_new(square=False)
    f = _pwl([(-14.0, -5.3), (77.0, 89.7), (200.1, 200.1), (304.2, 304.2),
              (417.1, 400.9), (508.1, 495.9)])
    return w, mutate_points(segs, lambda x, y: (x, round(f(y), 1)))


def full_set():
    from proposals import v_new, w_new
    s = base_set()
    s.update({"s": s_r(), "v": v_new(), "w": w_new()})
    return s
