import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from gen import XH, T625, oncurve_bbox

SGL = ufoLib2.Font.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sg_masters/SpaceGrotesk-Light.ufo"))
SGB = ufoLib2.Font.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sg_masters/SpaceGrotesk-Bold.ufo"))
D = ufoLib2.Font.open("/home/claude/aredebr/arede-display/sources/AredeDisplay-Regular.ufo")

def bb(font, name):
    bp = BoundsPen(font); font[name].draw(bp); return bp.bounds

def sg_metrics(name):
    l, b = bb(SGL, name), bb(SGB, name)
    m = tuple(x + T625 * (y - x) for x, y in zip(l, b))
    al, ab = SGL[name].width, SGB[name].width; am = al + T625 * (ab - al)
    def pack(box, adv): return dict(w=box[2] - box[0], lsb=box[0], rsb=adv - box[2], ymin=box[1], ymax=box[3])
    return dict(L=pack(l, al), M=pack(m, am), B=pack(b, ab))

LC = dict(stem=113.5, bar=95.1, sg_stem=(60.0, 126.0), sg_bar=(54.0, 104.0))   # bars follow the flat bars of Space Grotesk (z), which the 600 already matches
UC = dict(stem=113.4, bar=96.1, sg_stem=(64.0, 132.0), sg_bar=(58.0, 118.0))
XH_T = {"L": 486.0, "B": 496.0}
# letters whose outline no longer follows the Space Grotesk letter of the same name borrow the
# width and sidebearing behaviour of a letter with the same build: (width, left side, right side)
LIKE = {"a": ("o", "o", "o"), "e": ("o", "o", "o"), "c": ("o", "o", "c"), "n.alt": ("n", "n", "n")}
CAPS = set("BCDGJOPUEFHILT")

def targets(cls, master):
    i = 0 if master == "L" else 1
    s625 = cls["sg_stem"][0] + T625 * (cls["sg_stem"][1] - cls["sg_stem"][0])
    b625 = cls["sg_bar"][0] + T625 * (cls["sg_bar"][1] - cls["sg_bar"][0])
    return cls["sg_stem"][i] * cls["stem"] / s625, cls["sg_bar"][i] * cls["bar"] / b625

def default_ox(cls, master):
    """Offset that takes the 600 'o' or 'O' to its target width and stem; used for bare stems."""
    ref = "O" if cls is UC else "o"
    x0, _, x1, _ = oncurve_bbox(D[ref]); m = sg_metrics(ref)
    stem_t, _ = targets(cls, master)
    w_t = (x1 - x0) + m[master]["w"] - m["M"]["w"]
    sx = (w_t - stem_t) / ((x1 - x0) - cls["stem"])
    return (stem_t / sx - cls["stem"]) / 2

def spec_for(name, master, glyph=None):
    g = glyph if glyph is not None else D[name]
    x0, y0, x1, y1 = oncurve_bbox(g)
    wsrc, lsrc, rsrc = LIKE.get(name, (name, name, name))
    mw, ml, mr, ms = sg_metrics(wsrc), sg_metrics(lsrc), sg_metrics(rsrc), sg_metrics(LIKE.get(name, (name,))[0])
    cls = UC if name in CAPS else LC
    stem_t, bar_t = targets(cls, master)
    zone = (700.0, 700.0) if cls is UC else (XH, XH_T[master])
    return dict(stem=cls["stem"], bar=cls["bar"], stem_t=stem_t, bar_t=bar_t, zone=zone,
                ox_default=default_ox(cls, master),
                width_t=(x1 - x0) + mw[master]["w"] - mw["M"]["w"],
                lsb_t=x0 + ml[master]["lsb"] - ml["M"]["lsb"],
                rsb_t=(D[name].width - x1) + mr[master]["rsb"] - mr["M"]["rsb"],
                top_t=y1 + ms[master]["ymax"] - ms["M"]["ymax"],
                bottom_t=y0 + ms[master]["ymin"] - ms["M"]["ymin"])
