"""Gera sources/AredeDisplay-Regular.ufo a partir do UFO da Grotesk + os glifos do estudo."""
import os, shutil, plistlib, sys
import xml.etree.ElementTree as ET
from fontTools.ufoLib.glifLib import GlyphSet, readGlyphFromString, writeGlyphToString
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.areaPen import AreaPen
import pathops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study import to_skia, from_skia
from harmonia2 import um_canto, MEIO, rrect2
from caps import caps
from harmonia import box, inter, sub
from a2 import N_OUT, N_IN
from redondo import _contours
from measure import raster, extent

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../arede-grotesk/sources/AredeGrotesk-Regular.ufo")
DST = sys.argv[1]

# ---- conjunto final
G = dict(um_canto(MEIO))
C = caps(700.0)
s = 700 / 494.2
u = rrect2(65, 0, 605, 1300, (N_OUT, 0), (N_OUT, 0), (N_OUT, s), (N_OUT, s))
ui = rrect2(65 + 113.4, 96.1, 605 - 113.4, 1900, (N_IN, 0), (N_IN, 0), (N_IN, s), (N_IN, s))
C["U"] = (670.5, inter(sub(u, ui), box(50, -10, 620, 700)))
G.update(C)
# n.alt vira o n padrão; m, u redondinhos vêm do estudo
from redondo import n_r, m_r, e_r, t_r, jdot_r, j_r
from proposals import v_new, w_new
from redondo import s_r
G.update({"n": n_r(), "m": m_r(), "s": s_r(), "v": v_new(), "w": w_new(), "t": t_r(), "jdotless": j_r()})


def clean(segs):
    """Simplifica com pathops, garante externo anti-horário (área positiva)."""
    p = to_skia(segs)
    out = from_skia(pathops.simplify(p, fix_winding=True))
    # se o contorno de maior área ficou horário, inverte tudo
    areas = []
    for c in _contours(out):
        pen = AreaPen()
        for op, args in c:
            getattr(pen, op)(*args)
        areas.append(pen.value)
    if areas and max(areas, key=abs) < 0:
        rev = pathops.Path(); p2 = to_skia(out); p2.reverse(); out = from_skia(p2)
    return [(op, tuple((round(float(x), 3), round(float(y), 3)) for x, y in args)) for op, args in out]


def center(segs):
    x0, x1, _, _ = extent(raster((0, segs)))
    return float(x0 + x1) / 2


if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST)
gs = GlyphSet(os.path.join(DST, "glyphs"))
old_gs = GlyphSet(os.path.join(SRC, "glyphs"))


class Glyph:
    pass


def read(name, src=gs):
    g = Glyph()
    src.readGlyph(name, g)
    return g


shifts = {}
for name, (width, segs) in G.items():
    old = read(name, old_gs)
    segs = clean(segs)
    # centro antigo x novo (para recentrar acentos nos compostos)
    from study import load
    ow, osegs = load(name)
    shifts[name] = center(segs) - center(osegs)
    g = Glyph()
    g.width = width
    g.unicodes = getattr(old, "unicodes", [])
    g.name = name
    # âncoras: top/bottom acompanham o centro da letra nova; as demais ficam onde estavam
    sh = 0.0 if name == "jdotless" else shifts[name]
    g.anchors = [dict(a, x=round(a["x"] + (sh if a.get("name") in ("top", "bottom") else 0.0), 3))
                 for a in getattr(old, "anchors", [])]

    def draw_points(pen, segs=segs):
        spen = SegmentToPointPen(pen)
        for op, args in segs:
            getattr(spen, op)(*args)

    g.drawPoints = draw_points
    gs.writeGlyph(name, g, drawPointsFunc=draw_points)

# j: o gancho mudou mas a haste não, então os acentos ficam sobre a haste como antes
shifts["jdotless"] = 0.0

# compostos: recentrar acentos sobre bases que mudaram, e ajustar largura
for name in list(gs.keys()):
    fn = gs.contents[name]
    path = os.path.join(DST, "glyphs", fn)
    tree = ET.parse(path)
    root = tree.getroot()
    comps = root.findall(".//component")
    if not comps:
        continue
    base = comps[0].get("base")
    if base not in G:
        continue
    dx = shifts[base]
    dw = G[base][0] - load(base)[0]
    for c in comps[1:]:
        c.set("xOffset", str(round(float(c.get("xOffset", 0)) + dx, 3)))
    adv = root.find("advance")
    if adv is not None and adv.get("width"):
        adv.set("width", str(round(float(adv.get("width")) + dw, 3)))
    tree.write(path, encoding="UTF-8", xml_declaration=True)

# j: pingo igual ao do i (quadrado arredondado), centrado na haste do j
I_STEM_C = (73 + 187) / 2
J_STEM_C = (75.4 + 189.0) / 2
dx = J_STEM_C - I_STEM_C
DOT = [(107.0, 519.0), (153.0, 519.0), (180.5, 519.0), (203.0, 541.5), (203.0, 569.0), (203.0, 615.0),
       (203.0, 642.5), (180.5, 665.0), (153.0, 665.0), (107.0, 665.0), (79.5, 665.0), (57.0, 642.5),
       (57.0, 615.0), (57.0, 569.0), (57.0, 541.5), (79.5, 519.0)]
TYPES = ["curve", "line", None, None, "curve", "line", None, None, "curve", "line", None, None, "curve", "line", None, None]
pts = "\n".join(
    f'      <point x="{x + dx:g}" y="{y:g}"' + (f' type="{t}"' if t else "") + "/>"
    for (x, y), t in zip(DOT, TYPES))
jpath = os.path.join(DST, "glyphs", gs.contents["j"])
with open(jpath, encoding="utf-8") as f:
    jx = f.read()
import re
jx = re.sub(r'\s*<component base="dotaccentcomb"[^>]*/>',
            "\n    <contour>\n" + pts + "\n    </contour>", jx)
with open(jpath, "w", encoding="utf-8") as f:
    f.write(jx)

# n.alt: mantém como está (é o próprio n agora); ss06 continua válido
# fontinfo
fi_path = os.path.join(DST, "fontinfo.plist")
with open(fi_path, "rb") as f:
    fi = plistlib.load(f)
fi.update({
    "familyName": "Arede Display",
    "styleName": "Regular",
    "styleMapFamilyName": "Arede Display",
    "postscriptFontName": "AredeDisplay-Regular",
    "postscriptFullName": "Arede Display Regular",
    "versionMajor": 1, "versionMinor": 0,
    "openTypeNameVersion": "Version 1.000",
    "openTypeNameUniqueID": "1.000;ARDE;AredeDisplay-Regular",
    "copyright": 'Copyright 2026 The Arede Display Project Authors (https://github.com/aredebr/arede-display), with Reserved Font Name "Arede Display". Derived from Space Grotesk, Copyright 2020 The Space Grotesk Project Authors (https://github.com/floriankarsten/space-grotesk).',
    "openTypeNameDesigner": "Marcel Arêde; Marcio Arêde; Florian Karsten; Květoslav Bartoš",
    "openTypeNameDesignerURL": "https://github.com/aredebr/arede-display",
    "openTypeNameDescription": "Arede Display is the display typeface of the Arede brand: every curve grows out of the hooked r of the arede wordmark. Derived from Space Grotesk.",
    "postscriptBlueValues": [-6, 0, 494.125, 500, 700, 714],
    "postscriptStemSnapV": [113.4],
    "openTypeNameLicense": "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org",
})
with open(fi_path, "wb") as f:
    plistlib.dump(fi, f)
print("glifos trocados:", len(G))
print("ufo:", DST)
