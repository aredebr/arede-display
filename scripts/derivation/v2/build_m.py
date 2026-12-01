"""Arede Display 2.0, step 1: the SemiBold (600) master.

Starts from the 1.0 source and applies the approved drawing decisions:
redrawn capitals, all cap-height glyphs at 661, short-foot l, serifed I,
new figures and small figures, alternates removed. Spacing and kerning follow in later steps.
"""
import sys, os, copy, math
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("/home/claude/work", "/home/claude/work/caps", "/home/claude/work/kern"):
    sys.path.insert(0, p)
import ufoLib2
from ufoLib2.objects import Glyph, Contour, Point, Anchor
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from gen import make_master, oncurve_bbox
from specs import UC, sg_metrics
from candidates import build as build_candidates
import final as FIG
import comp

V1 = "/home/claude/aredebr/arede-display/sources/AredeDisplay-Regular.ufo"
OUT = os.path.join(HERE, "build", "AredeDisplay-SemiBold.ufo")
CAP_H, OLD_H = 661.0, 700.0
SG_CAP_M = (119.25, 106.75)

def bounds(font, g):
    p = BoundsPen(font); g.draw(p); return p.bounds

def set_segs(g, segs):
    g.clearContours()
    pen = g.getPen()
    for op, a in segs: getattr(pen, op)(*a)

def zone_map(g, stem, bar, z_from, z_to, top_shift=None):
    """Bar-preserving vertical remap of a contour glyph from height z_from to z_to (gen.make_master)."""
    x0, y0, x1, y1 = oncurve_bbox(g)
    spec = dict(stem=stem, bar=bar, stem_t=stem, bar_t=bar, zone=(z_from, z_to), ox_default=0.0,
                width_t=x1 - x0, lsb_t=x0, rsb_t=g.width - x1,
                top_t=y1 - (z_from - z_to) if top_shift is None else y1 + top_shift, bottom_t=y0)
    new, info = make_master(g, spec)
    fx, fy, oy = new.lib.pop("maps")
    return new, fx, fy

def replace(g, new, fx=None, fy=None):
    g.clearContours()
    for c in new.contours: g.contours.append(c)
    g.width = new.width
    if fy is not None:
        for a in g.anchors:
            a.x = round(fx(a.x), 3); a.y = round(fy(a.y), 3)

# ------------------------------------------------------------------ capitals
def capitals(M):
    cand = build_candidates()
    for ch in "AKMNVWXYZ":                     # reweighted on the Arede ruler (study: glyphset.reweight)
        g = M[ch]; x0, y0, x1, y1 = oncurve_bbox(g); s0, b0 = SG_CAP_M
        spec = dict(stem=s0, bar=b0, stem_t=UC["stem"], bar_t=UC["bar"], zone=(OLD_H, OLD_H), ox_default=(UC["stem"] - s0) / 2,
                    width_t=x1 - x0, lsb_t=x0, rsb_t=g.width - x1, top_t=y1, bottom_t=y0)
        new, _ = make_master(g, spec); fx, fy, oy = new.lib.pop("maps")
        replace(g, new, fx, fy)
    for ch, key in {"Q": "Q.diag", "R": "R.diag", "S": "S.square"}.items():
        g = M[ch]; a0 = oncurve_bbox(g)
        adv, segs = cand[key]; set_segs(g, segs); g.width = adv
        a1 = oncurve_bbox(g)
        for a in g.anchors:                    # anchors keep their relative place in the new box
            a.x = round(a1[0] + (a.x - a0[0]) * (a1[2] - a1[0]) / (a0[2] - a0[0]), 3)

# ------------------------------------------------------------------ cap height 700 -> 661
NOT_CAPCLASS = {".notdef", "eth"}
def is_capclass(M, g):
    if g.name in NOT_CAPCLASS or not g.contours: return False
    if g.name.endswith(".case") and ("comb" in g.name): return False     # marks move by translation
    b = bounds(M, g)
    return b is not None and b[3] >= 685

def to_cap_height(M):
    done, shifted = [], []
    for g in M:
        if is_capclass(M, g):
            new, fx, fy = zone_map(g, UC["stem"], UC["bar"], OLD_H, CAP_H)
            replace(g, new, fx, fy); done.append(g.name)
    d = CAP_H - OLD_H
    for g in M:                                # case marks: translate contours and anchors
        if "comb" in g.name and g.name.endswith(".case"):
            for c in g.contours:
                for p in c.points: p.y = round(p.y + d, 3)
            for a in g.anchors: a.y = round(a.y + d, 3)
            shifted.append(g.name)
    for g in M:                                # anchors on the remaining capitals made of components
        if g.components and not g.contours and g.name[:1].isupper():
            for a in g.anchors:
                if a.y > 600: a.y = round(a.y + d, 3)
    for g in M:                                # other case forms are centred on the capitals: half the drop
        if g.name.endswith(".case") and "comb" not in g.name and g.name not in done and g.name not in QUOTES:
            for c in g.contours:
                for p in c.points: p.y = round(p.y + d / 2, 3)
            for c in g.components:
                if not M[c.baseGlyph].name.endswith(".case"):
                    t = list(tuple(c.transformation)); t[5] = round(t[5] + d / 2, 3); c.transformation = tuple(t)
            for a in g.anchors: a.y = round(a.y + d / 2, 3)
    for n in QUOTES:                           # quotes built from commas sit at cap height
        for c in M[n].components:
            t = list(tuple(c.transformation)); t[5] = round(t[5] + d, 3); c.transformation = tuple(t)
    return done, shifted

QUOTES = ("quotedbl", "quotedblleft", "quotedblright", "quoteleft", "quoteright", "quotesingle", "exclamdown.case", "questiondown.case")

# ------------------------------------------------------------------ l and I
def short_l(M):
    t = M["t"].contours[0]; dx = 73.4 - 156.8; stem_r = 270.4
    pts = []
    for p in t.points:
        pts.append([p.x, p.y, p.type, p.smooth])
    # foot end 78 past the stem; flat bottom; drop the crossbar and top, stem straight to 661
    out = Contour()
    seq = [("curve", 341.5, 0.0), ("line", stem_r + 78, 0.0), ("line", stem_r + 78, 96.1), ("line", 337.2, 96.1),
           (None, 298.0, 100.4), (None, 270.6, 128.0), ("curve", 270.4, 167.6), ("line", 270.4, 661.0), ("line", 156.8, 661.0),
           ("line", 156.8, 162.5), (None, 157.0, 124.6), (None, 167.0, 86.7), ("curve", 190.8, 57.7), (None, 227.5, 13.1), (None, 285.2, 0.0)]
    for typ, x, y in seq:
        out.points.append(Point(round(x + dx, 3), y, typ, typ == "curve"))
    g = M["l"]; g.clearContours(); g.contours.append(out); g.width = 304.0

def serif_I(M):
    w, sb, hz = 262.0, 46.0, UC["bar"]
    cx = sb + w / 2; s0, s1 = cx - UC["stem"] / 2, cx + UC["stem"] / 2
    pts = [(sb, 0), (sb + w, 0), (sb + w, hz), (s1, hz), (s1, CAP_H - hz), (sb + w, CAP_H - hz), (sb + w, CAP_H),
           (sb, CAP_H), (sb, CAP_H - hz), (s0, CAP_H - hz), (s0, hz), (sb, hz)]
    c = Contour()
    for x, y in pts: c.points.append(Point(round(x, 3), round(y, 3), "line"))
    g = M["I"]; g.clearContours(); g.contours.append(c); g.width = sb + w + sb
    for a in g.anchors: a.x = round(cx, 3)

# ------------------------------------------------------------------ figures
FIG_NAMES = "zero one two three four five six seven eight nine".split()

def figure_segs():
    """Approved figures (caps/final.py), drawn at 700 and spacing included."""
    F = FIG.build_final()
    return {FIG_NAMES[int(c)]: F[c] for c in "0123456789"}

def figures(M):
    for name, (adv, segs) in figure_segs().items():
        g = M[name]; set_segs(g, segs); g.width = float(adv)
        new, fx, fy = zone_map(g, UC["stem"], UC["bar"], OLD_H, CAP_H)
        replace(g, new)
    small_figures(M)

SMALL = dict(h=330.5, stem=86.0, bar=72.0, wscale=0.6)
def small_figures(M):
    """dnom on the baseline, numr/sups up to cap height, sinf/subs below; built from the new figures."""
    for name in FIG_NAMES:
        src = M[name]; x0, y0, x1, y1 = oncurve_bbox(src)
        lsb, rsb = x0, src.width - x1
        w_t = (x1 - x0) * SMALL["wscale"]
        spec = dict(stem=UC["stem"], bar=UC["bar"], stem_t=SMALL["stem"], bar_t=SMALL["bar"], zone=(CAP_H, SMALL["h"]),
                    ox_default=(SMALL["stem"] - UC["stem"]) / 2, width_t=w_t, lsb_t=lsb * 0.55, rsb_t=rsb * 0.55,
                    top_t=SMALL["h"], bottom_t=0.0)
        new, _ = make_master(src, spec); new.lib.pop("maps", None)
        d = M[name + ".dnom"]; d.clearContours(); d.clearComponents()
        for c in new.contours: d.contours.append(c)
        d.width = new.width
    for name in FIG_NAMES:                       # composites keep their offsets (numr/sups +330.5, subs/sinf -200)
        w = M[name + ".dnom"].width
        for suffix in (".numr", ".sups", "superior", ".subs", "inferior", ".sinf"):
            n = name + suffix
            if n not in M: continue
            g = M[n]; g.width = w
            for c in g.components:
                t = list(tuple(c.transformation))
                if suffix in (".numr", ".sups", "superior"): t[5] = CAP_H - SMALL["h"]
                c.transformation = tuple(t)

def fractions(M):
    """Precomposed fractions keep the 1.0 relation: slash 201.7 before the numerator ends, denominator 401.9 after the slash."""
    for g in M:
        comps = [c.baseGlyph for c in g.components]
        if len(comps) == 3 and comps[1] == "fraction" and comps[0].endswith(".numr") and comps[2].endswith(".dnom"):
            slash_x = M[comps[0]].width - 201.7; den_x = slash_x + 401.9
            for c, xx in zip(g.components, (0.0, slash_x, den_x)):
                t = list(tuple(c.transformation)); t[4] = round(xx, 3); c.transformation = tuple(t)
            g.width = round(den_x + M[comps[2]].width, 3)

# ------------------------------------------------------------------ alternates and figure variants
DROP_SUFFIXES = (".ss01", ".ss02", ".ss03", ".ss04", ".ss05", ".tf", ".tosf", ".osf", ".lf", ".zero", ".sups", ".subs", ".sinf")
DROP_NAMES = {"NULL"}
def drop_alternates(M):
    gone = [n for n in M.keys() if any(s in n for s in DROP_SUFFIXES) or n in DROP_NAMES]
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen
    gs = set(gone)
    for g in M:                                   # keep glyphs that borrowed a dropped alternate
        if g.name in gs: continue
        hit = [c for c in g.components if c.baseGlyph in gs]
        for c in hit:
            rp = DecomposingRecordingPen(M); M[c.baseGlyph].draw(rp)
            g.components.remove(c)
            rp.replay(TransformPen(g.getPen(), tuple(c.transformation)))
    for n in gone: del M[n]
    for k in list(M.groups.keys()):
        M.groups[k] = [n for n in M.groups[k] if n in M]
        if not M.groups[k]: del M.groups[k]
    for pair in list(M.kerning.keys()):
        if any(not (p.startswith("public.kern") and p in M.groups) and p not in M for p in pair):
            del M.kerning[pair]
    for key in ("public.glyphOrder",):
        if key in M.lib: M.lib[key] = [n for n in M.lib[key] if n in M]
    if "public.skipExportGlyphs" in M.lib:
        M.lib["public.skipExportGlyphs"] = [n for n in M.lib["public.skipExportGlyphs"] if n in M]
    return gone

DROP_FEATURES = {"aalt", "lnum", "pnum", "tnum", "onum", "zero", "salt", "ss01", "ss02", "ss03", "ss04", "ss05"}
KEYWORDS = {"sub", "by", "pos", "lookup", "lookupflag", "feature", "script", "language", "from", "ignore", "IgnoreMarks", "enum", "include_dflt", "exclude_dflt"}
def clean_features(M):
    import re
    text = M.features.text
    # drop whole feature blocks
    for tag in DROP_FEATURES:
        text = re.sub(r"\nfeature %s \{.*?\} %s;\n" % (tag, tag), "\n", text, flags=re.S)
    names = set(M.keys())
    text = re.sub(r"(@[A-Za-z0-9_.]+\s*=\s*\[)(.*?)(\];)",
                  lambda m: m.group(1) + " " + " ".join(t for t in m.group(2).split() if t in names or t.startswith("@")) + " " + m.group(3),
                  text, flags=re.S)
    out = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("@") and "=" in s and s.endswith("];"):
            head, body = s.split("=", 1)
            items = body.strip()[1:-2].split()
            line = head + "= [ " + " ".join(i for i in items if i in names or i.startswith("@")) + " ];"
        elif s.startswith(("sub ", "pos ", "ignore sub")):
            toks = re.findall(r"[A-Za-z_.][A-Za-z0-9_.\-]*", s.replace("'", " "))
            if any(t not in names and t not in KEYWORDS and not t.startswith("@") for t in toks):
                continue
        out.append(line)
    text = "\n".join(out)
    D = "zero one two three four five six seven eight nine".split()
    L = lambda suf: " ".join(d + suf for d in D)
    blocks = {
        "sups": "sub [%s parenleft parenright] by [%s parenleftsuperior parenrightsuperior];" % (" ".join(D), L("superior")),
        "subs": "sub [%s parenleft parenright] by [%s parenleftinferior parenrightinferior];" % (" ".join(D), L("inferior")),
        "sinf": "sub [%s parenleft parenright] by [%s parenleftinferior parenrightinferior];" % (" ".join(D), L("inferior")),
        "numr": "sub [%s] by [%s];" % (" ".join(D), L(".numr")),
        "dnom": "sub [%s] by [%s];" % (" ".join(D), L(".dnom")),
        "frac": ("lookup FRAC { sub slash by fraction; } FRAC;\n"
                 "lookup UP { sub [%s] by [%s]; } UP;\n"
                 "lookup DOWN { sub fraction [%s]' by [%s]; sub [%s] [%s]' by [%s]; } DOWN;") %
                (" ".join(D), L(".numr"), L(".numr"), L(".dnom"), L(".dnom"), L(".numr"), L(".dnom")),
    }
    for tag, body in blocks.items():
        new = "feature %s {\n%s\n} %s;" % (tag, body, tag)
        text, n = re.subn(r"feature %s \{.*?\} %s;" % (tag, tag), lambda m: new, text, flags=re.S)
        if not n: text += "\n" + new + "\n"
    M.features.text = text

def main():
    M = ufoLib2.Font.open(V1)
    P = comp.plan(M)
    capitals(M)
    done, shifted = to_cap_height(M)
    short_l(M); serif_I(M)
    figures(M); fractions(M)
    gone = drop_alternates(M)
    comp.apply(M, P); comp.apply(M, P)
    clean_features(M)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    M.save(OUT, overwrite=True)
    print("cap height:", len(done), "case marks:", len(shifted), "dropped:", len(gone))

if __name__ == "__main__":
    main()
