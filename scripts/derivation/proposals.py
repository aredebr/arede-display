"""Constrói as propostas do estudo sem serifa a partir dos glifos 1.1."""
from study import load, load_raw, replace_point, mutate_points

ARM = 191.7  # comprimento do braço do gancho do r (haste -> ponta)


def _find(segs, op, pt, tol=0.15):
    for i, (o, args) in enumerate(segs):
        if o == op and args and abs(args[-1][0] - pt[0]) <= tol and abs(args[-1][1] - pt[1]) <= tol:
            return i
    raise ValueError(f"segment {op} {pt} not found")


def a_new():
    """a de um andar: q com a haste cortada na baseline."""
    w, segs = load_raw("q")
    segs = replace_point(segs, (452.4, -200.0), (452.4, 0.0))
    segs = replace_point(segs, (565.4, -200.0), (565.4, 0.0))
    return w, segs


def g_new():
    """g: bojo quadrado do q + gancho do r girado 180 (métricas do jdotless)."""
    w, segs = load_raw("q")
    segs = list(segs)
    i = _find(segs, "lineTo", (452.4, -200.0))
    j = _find(segs, "lineTo", (565.4, -200.0))
    assert j == i + 1
    tip = round(452.4 - ARM, 1)  # 260.7
    tail = [
        ("lineTo", ((452.4, -70.5),)),
        ("curveTo", ((452.4, -90.5), (442.6, -100.5), (423.8, -100.5))),
        ("lineTo", ((tip, -100.5),)),
        ("lineTo", ((tip, -200.0),)),
        ("lineTo", ((461.5, -200.0),)),
        ("curveTo", ((524.9, -200.0), (565.4, -159.0), (565.4, -94.8))),
    ]
    segs[i:j + 1] = tail
    return w, segs


def y_new():
    """y: u da família com a haste direita descendo em gancho."""
    w, segs = load_raw("u")
    segs = list(segs)
    i = _find(segs, "lineTo", (428.6, 0.0))
    j = _find(segs, "lineTo", (542.0, 0.0))
    assert j == i + 1
    tip = round(428.6 - ARM, 1)  # 236.9
    tail = [
        ("lineTo", ((428.6, -70.5),)),
        ("curveTo", ((428.6, -90.5), (418.8, -100.5), (400.0, -100.5))),
        ("lineTo", ((tip, -100.5),)),
        ("lineTo", ((tip, -200.0),)),
        ("lineTo", ((438.1, -200.0),)),
        ("curveTo", ((501.5, -200.0), (542.0, -159.0), (542.0, -94.8))),
    ]
    segs[i:j + 1] = tail
    return w, segs


def e_new():
    """e: canto externo inferior direito espelhado do superior (y' = 490.5 - y)."""
    w, segs = load_raw("e")
    segs = list(segs)
    i = _find(segs, "lineTo", (347.4, -5.4))
    # os dois curveTo seguintes formam o canto atual
    assert segs[i + 1][0] == "curveTo" and segs[i + 2][0] == "curveTo"
    mirror = [
        ("lineTo", ((346.6, -5.4),)),
        ("curveTo", ((407.5, -5.3), (464.7, 12.9), (505.6, 58.7))),
        ("curveTo", ((530.1, 90.7), (544.8, 127.3), (545.0, 168.1))),
        ("lineTo", ((545.7, 176.1),)),
    ]
    segs[i:i + 3] = mirror
    return w, segs


def _slide_flat(segs, pts_edges, target_y):
    """Desliza um plano de vértice ao longo das bordas (mesma técnica da 1.1)."""
    for (px, py), (ex, ey) in pts_edges:
        t = (target_y - py) / (ey - py)
        nx = px + (ex - px) * t
        segs = replace_point(segs, (px, py), (round(nx, 1), target_y))
    return segs


def v_new():
    w, segs = load_raw("v")
    segs = _slide_flat(list(segs), [
        ((264.4, 83.4), (141.0, 494.1)),
        ((281.3, 83.4), (404.8, 494.1)),
    ], 96.0)
    return w, segs


def w_new():
    w, segs = load_raw("w")
    segs = list(segs)
    segs = _slide_flat(segs, [
        ((210.3, 76.6), (156.6, 494.1)),
        ((227.2, 76.6), (302.6, 494.1)),
        ((561.3, 76.6), (485.9, 494.1)),
        ((578.2, 76.6), (631.9, 494.1)),
    ], 96.0)
    # vértice do meio, medido a partir do topo: 494.1 - 96 = 398.1
    segs = _slide_flat(segs, [
        ((385.8, 417.6), (310.4, 0.0)),
        ((402.7, 417.6), (478.1, 0.0)),
    ], 398.1)
    return w, segs


def s_new(square=False):
    """s: terminais ortogonais; square=True também aquadrada as curvas."""
    w, segs = load_raw("s")
    segs = list(segs)
    # terminal superior direito: (358.8,340.4)-(464.3,371.9) -> horizontal
    segs = replace_point(segs, (358.8, 340.4), (358.8, 356.2))
    segs = replace_point(segs, (464.3, 371.9), (464.3, 356.2))
    # terminal inferior esquerdo: (44.2,151.6)-(149.6,178.0) -> horizontal
    segs = replace_point(segs, (44.2, 151.6), (44.2, 164.8))
    segs = replace_point(segs, (149.6, 178.0), (149.6, 164.8))
    if square:
        f = 1.15
        out = []
        cur = None
        for op, args in segs:
            if op == "curveTo" and cur is not None and len(args) == 3:
                c1, c2, p3 = args
                nc1 = (cur[0] + (c1[0] - cur[0]) * f, cur[1] + (c1[1] - cur[1]) * f)
                nc2 = (p3[0] + (c2[0] - p3[0]) * f, p3[1] + (c2[1] - p3[1]) * f)
                out.append((op, (nc1, nc2, p3)))
            else:
                out.append((op, args))
            if args:
                cur = args[-1]
        segs = out
    return w, segs


def proposals(s_square=False):
    """Dict nome -> (width, segs) das letras alteradas."""
    return {
        "a": a_new(),
        "e": e_new(),
        "g": g_new(),
        "s": s_new(square=s_square),
        "v": v_new(),
        "w": w_new(),
        "y": y_new(),
    }
