import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from digcand import *
def counter(hb):
    return rrect(x0 + STEM, HZ, x1 - STEM, hb - HZ, *[fit(c, hb - 2 * HZ, W - 2 * STEM) for c in (IN, IN, IN, IN)])
def sweep(hb, k=2.2, end=0.78, cut="v"):
    """Closed bowl + a big-radius curve: the left side rises and sweeps right into the top."""
    bowl = ring(x0, 0, x1, hb)
    big = ring(x0, -400, x1 + 300, H, tl=(N_OUT, S * k), itl=(N_IN, S * k * 1.6), tr=NO, itr=NI, br=NO, ibr=NI, bl=NO, ibl=NI)
    xe = x0 + W * end
    up = inter(big, box(x0, hb - HZ, xe, H + 1))
    return sub(uni(bowl, up), counter(hb))
def diag_tan(hb, y0f=0.72, top_x=None, t=STEM * 1.12):
    bowl = ring(x0, 0, x1, hb)
    top_x = top_x or (x0 + W * 0.66)
    yb = hb * y0f
    spine = poly((x0, yb), (x0 + t, yb), (top_x + t, H), (top_x, H))
    spine = inter(spine, box(x0, 0, x1, H))
    return sub(uni(bowl, spine), counter(hb))
G = {}
G["6.d"] = (ADV, sweep(430, 2.4, 0.80))
G["6.e"] = (ADV, sweep(400, 3.2, 0.86))
G["6.f"] = (ADV, diag_tan(400, 0.75))
G["6.g"] = (ADV, diag_tan(440, 0.8, top_x=x0 + W * 0.5))
G["6.a"] = build()["6.a"]
for k in list(G):
    G["9" + k[1:]] = (ADV, flip_v(flip_h(G[k][1], ADV)))
if __name__ == "__main__":
    from rend import render, letter
    ks = ["a", "d", "e", "f", "g"]
    render([[(G["6." + k][0], svg_d(G["6." + k][1])) for k in ks], [(G["9." + k][0], svg_d(G["9." + k][1])) for k in ks]], "six2.png", scale=0.22)

def shoulder(hb, rxf=0.78, ya=None):
    """Closed bowl + the r shoulder scaled up: the left side rises from the bowl and turns into a flat top arm."""
    ya = hb - 30 if ya is None else ya
    rx = W * rxf; ry = H - ya
    sx, sy = rx / 166.8, ry / 162.5
    rxi, ryi = rx - STEM, ry - HZ
    sxi, syi = rxi / 66.8, ryi / 71.5
    o = [(x0 + u * sx, H - v * sy) for u, v in N_OUT]
    i = [(x0 + STEM + u * sxi, H - HZ - v * syi) for u, v in N_IN][::-1]
    segs = [("moveTo", ((x0, hb / 2),)), ("lineTo", (o[0],))]
    segs += [("curveTo", tuple(o[k:k + 3])) for k in range(1, len(o), 3)]
    segs += [("lineTo", (i[0],))]
    segs += [("curveTo", tuple(i[k:k + 3])) for k in range(1, len(i), 3)]
    segs += [("lineTo", ((x0 + STEM, hb / 2),)), ("closePath", ())]
    bowl = ring(x0, 0, x1, hb)
    return sub(uni(bowl, segs), counter(hb))

G2 = {}
for k, args in {"h": (420, 0.78), "i": (420, 0.9), "j": (380, 0.72), "k": (450, 0.84)}.items():
    G2["6." + k] = (ADV, shoulder(*args))
    G2["9." + k] = (ADV, flip_v(flip_h(G2["6." + k][1], ADV)))
