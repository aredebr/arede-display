"""Builds the Light and Bold masters of the prototype family next to the untouched 600 source."""
import sys, os, shutil, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ufoLib2
from ufoLib2.objects import Contour, Point, Component
from fontTools.misc.transform import Transform
from gen import make_master, T625, oncurve_bbox
from specs import D, SGL, SGB, spec_for, sg_metrics

SRC = "../aredebr/arede-display/sources/AredeDisplay-Regular.ufo"
OUT = "build"
FAMILY = "Arede Display Proto"
REDRAWN_SAME_STRUCTURE = set("EFHILT")          # rebuilt capitals that kept Space Grotesk's point order
SEQUENCES = {"fi", "fl", "f_f", "f_f_i", "f_f_l"}

def struct(g):
    return ([[p.type for p in c.points] for c in g.contours], [c.baseGlyph for c in g.components])

def lerp(a, b, t=T625): return a + t * (b - a)

def transfer(g, sl, sb, sm):
    """Space Grotesk master plus what the 600 changed against Space Grotesk at the same weight."""
    for c, cl, cb, cm in zip(g.contours, sl.contours, sb.contours, sm.contours):
        for p, pl, pb, pm in zip(c.points, cl.points, cb.points, cm.points):
            p.x = round(pm.x + p.x - lerp(pl.x, pb.x), 3); p.y = round(pm.y + p.y - lerp(pl.y, pb.y), 3)
    for c, cl, cb, cm in zip(g.components, sl.components, sb.components, sm.components):
        t, tl, tb, tm = tuple(c.transformation), tuple(cl.transformation), tuple(cb.transformation), tuple(cm.transformation)
        c.transformation = Transform(*[round(m + v - lerp(a, b), 4) for v, a, b, m in zip(t, tl, tb, tm)])
    al, ab, am = ({a.name: a for a in s.anchors} for s in (sl, sb, sm))
    for a in g.anchors:
        if a.name in al and a.name in ab:
            a.x = round(am[a.name].x + a.x - lerp(al[a.name].x, ab[a.name].x), 3)
            a.y = round(am[a.name].y + a.y - lerp(al[a.name].y, ab[a.name].y), 3)
    g.width = round(sm.width + g.width - lerp(sl.width, sb.width), 3)

def replace_outline(g, new, zone_mid):
    fx, fy, oy = new.lib["maps"]
    g.contours.clear()
    for c in new.contours: g.contours.append(c)
    g.width = new.width
    for a in g.anchors:   # anchors ride the same maps; a top anchor behaves like an edge facing up
        a.x = round(fx(a.x), 3); a.y = round(fy(a.y + oy if a.y >= zone_mid else a.y - oy), 3)
    return fx, fy, oy

def dot_metrics(master):
    def box(f):
        c = f["dotaccentcomb"].contours[0]
        xs = [p.x for p in c.points if p.type]; ys = [p.y for p in c.points if p.type]
        return max(xs) - min(xs), (min(ys) + max(ys)) / 2
    (wl, cl), (wb, cb) = box(SGL), box(SGB); wm, cm = lerp(wl, wb), lerp(cl, cb)
    w, c = (wl, cl) if master == "L" else (wb, cb)
    return w / wm, c - cm

def place_dot(contour, cx_new, master):
    xs = [p.x for p in contour.points if p.type]; ys = [p.y for p in contour.points if p.type]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    f, dy = dot_metrics(master)
    out = Contour()
    for p in contour.points:
        out.points.append(Point(round(cx_new + (p.x - cx) * f, 3), round(cy + dy + (p.y - cy) * f, 3), p.type, p.smooth))
    return out

def build(master):
    sm_font = SGL if master == "L" else SGB
    M = ufoLib2.Font.open(SRC)
    log = dict(generated=[], transferred=0, sequences=[], kept=[])
    maps = {}
    for g in M:
        n = g.name
        if n in ("i", "j") or n in SEQUENCES:
            continue
        has_sg = n in SGL and n in SGB
        compatible = has_sg and struct(D[n]) == struct(SGL[n]) == struct(SGB[n])
        if (not compatible and g.contours) or n in REDRAWN_SAME_STRUCTURE:
            new, info = make_master(D[n], spec_for(n, master))
            maps[n] = replace_outline(g, new, 350.0 if n.isupper() and len(n) == 1 else 247.0)
            log["generated"].append(n)
        elif compatible:
            transfer(g, SGL[n], SGB[n], sm_font[n]); log["transferred"] += 1
        else:
            log["kept"].append(n)
    # i: stem and dot drawn in one glyph
    g = M["i"]; src = D["i"]
    stem_i = max(range(2), key=lambda i: -min(p.y for p in src.contours[i].points))
    tmp = ufoLib2.objects.Glyph("idotless"); tmp.contours.append(copy.deepcopy(src.contours[stem_i]))
    new, _ = make_master(tmp, spec_for("idotless", master, glyph=tmp))
    fx, fy, oy = new.lib["maps"]
    dot = src.contours[1 - stem_i]; dxs = [p.x for p in dot.points if p.type]
    oxs = [p.x for p in src.contours[stem_i].points if p.type]; stem_cx = (min(oxs) + max(oxs)) / 2
    sxs = [p.x for p in new.contours[0].points if p.type]
    order = {stem_i: new.contours[0], 1 - stem_i: place_dot(dot, (min(sxs) + max(sxs)) / 2 + ((min(dxs) + max(dxs)) / 2 - stem_cx), master)}
    g.contours.clear()
    for i in (0, 1): g.contours.append(order[i])
    g.width = round(src.width + sm_font["i"].width - lerp(SGL["i"].width, SGB["i"].width), 3)
    for a in g.anchors: a.x = round(fx(a.x), 3)
    log["generated"].append("i")
    # j: dotless j as a component plus its own dot
    g = M["j"]; src = D["j"]; fx, fy, oy = maps["jdotless"]
    dot = src.contours[0]; dxs = [p.x for p in dot.points if p.type]
    g.contours.clear(); g.contours.append(place_dot(dot, fx((min(dxs) + max(dxs)) / 2), master))
    g.width = round(M["jdotless"].width + src.width - D["jdotless"].width, 3)
    log["generated"].append("j")
    # ligatures written as letters side by side
    for n in SEQUENCES:
        g = M[n]; x = 0.0
        for c in g.components:
            t = list(tuple(c.transformation)); t[4] = round(x, 3); c.transformation = Transform(*t)
            x += M[c.baseGlyph].width
        g.width = round(x, 3); log["sequences"].append(n)
    # kerning
    for pair, v in list(M.kerning.items()):
        if pair in SGL.kerning and pair in SGB.kerning:
            M.kerning[pair] = round(sm_font.kerning[pair] + v - lerp(SGL.kerning[pair], SGB.kerning[pair]), 2)
    for g in M:
        g.lib.pop("maps", None)
    return M, log

def finish(font, style, weight, xh):
    font.info.familyName = FAMILY; font.info.styleName = style
    font.info.openTypeOS2WeightClass = weight; font.info.xHeight = xh
    font.info.styleMapFamilyName = None; font.info.styleMapStyleName = None
    font.info.postscriptFontName = None; font.info.postscriptFullName = None
    font.info.openTypeNamePreferredFamilyName = None; font.info.openTypeNamePreferredSubfamilyName = None
    for k in [k for k in font.lib if k.startswith("com.schriftgestaltung") or k == "designspace.location"]:
        del font.lib[k]

if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    for master, style, weight, xh in (("L", "Light", 300, 486), ("B", "Bold", 700, 496)):
        M, log = build(master)
        finish(M, style, weight, xh)
        M.save(f"{OUT}/AredeDisplayProto-{style}.ufo", overwrite=True)
        print(style, "generated", len(log["generated"]), sorted(log["generated"]))
        print("  transferred", log["transferred"], "sequences", log["sequences"], "kept as is", log["kept"])
    R = ufoLib2.Font.open(SRC); finish(R, "SemiBold", 600, 494.125)
    R.save(f"{OUT}/AredeDisplayProto-SemiBold.ufo", overwrite=True)
