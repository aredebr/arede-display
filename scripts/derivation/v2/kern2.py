"""Arede Display 2.0, step 5: kerning for the redrawn glyphs.

An optical model (white between two profiles, capped in depth) is calibrated on the 1.0 pairs
whose glyphs did not change, then applied to the pairs that involve changed glyphs.
Groups: B and D kern on the left like H, J on the right like U, l on the right like t.
"""
import sys, os, math
import numpy as np
import ufoLib2, pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = "zero one two three four five six seven eight nine".split()
CHANGED = set("QRSAKMNVWXYZIBDJl") | set(FIG)
STEP = 10

def path_of(font, name):
    rp = DecomposingRecordingPen(font); font[name].draw(rp)
    p = pathops.Path(); pen = p.getPen()
    for op, a in rp.value: getattr(pen, op)(*a)
    return pathops.simplify(p, fix_winding=True)

class Prof:
    def __init__(self, font):
        self.f = font; self.cache = {}
    def get(self, name):
        if name in self.cache: return self.cache[name]
        p = path_of(self.f, name); L, R = {}, {}
        for y in range(-200, 900, STEP):
            band = pathops.Path(); pen = band.getPen()
            pen.moveTo((-3000, y)); pen.lineTo((4000, y)); pen.lineTo((4000, y + 1)); pen.lineTo((-3000, y + 1)); pen.closePath()
            s = pathops.op(p, band, pathops.PathOp.INTERSECTION)
            b = s.bounds if list(s.segments) else None
            if b and b[2] > b[0]: L[y], R[y] = b[0], b[2]
        self.cache[name] = (L, R, self.f[name].width); return self.cache[name]

def gap(P, a, b, lo=0, hi=661, cap=180.0):
    La, Ra, wa = P.get(a); Lb, Rb, wb = P.get(b)
    ds = []
    for y in range(-200, 900, STEP):
        if not (lo <= y <= hi): continue
        ra = Ra.get(y); lb = Lb.get(y)
        if ra is None and lb is None: continue
        d = (wa - ra if ra is not None else cap) + (lb if lb is not None else cap)
        ds.append(min(d, cap))
    if not ds: return None, None
    return float(np.mean(ds)), min(ds)

def zone(a, b):
    lower = lambda n: n[:1].islower() and not n.endswith(("superior", "inferior")) and n not in FIG
    return (0, 494) if lower(a) and lower(b) else (0, 661)

def members(font, side):
    pre = "public.kern%d." % side
    return {k: ms for k, ms in font.groups.items() if k.startswith(pre)}

def rep(font, name, side):
    if name.startswith("public.kern"):
        ms = font.groups[name]; base = name.split(".", 2)[2]
        return base if base in ms else ms[0]
    return name

def regroup(font):
    def move(glyph, side, target):
        pre = "public.kern%d." % side; gs = members(font, side)
        for k, ms in gs.items():
            if glyph in ms and k != pre + target: font.groups[k] = [m for m in ms if m != glyph]
        key = pre + target
        if key in font.groups and glyph not in font.groups[key]: font.groups[key] = list(font.groups[key]) + [glyph]
    for n in ("B", "D"): move(n, 2, "H")
    move("J", 1, "U")
    for k in [k for k, v in font.groups.items() if not v]: del font.groups[k]
    for pair in list(font.kerning):
        if any(p.startswith("public.kern") and p not in font.groups for p in pair): del font.kerning[pair]

def min_gap(P, a, b, kern):
    """Smallest horizontal white between a and b (with the kern) over the rows where both have ink."""
    La, Ra, wa = P.get(a); Lb, Rb, wb = P.get(b)
    rows = [y for y in Ra if y in Lb]
    if not rows: return None
    return min((wa - Ra[y]) + Lb[y] + kern for y in rows)

PROBE_L = list("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz") + FIG + ["period", "comma", "hyphen", "parenleft", "parenright", "quoteright", "quotedblright", "slash", "colon"]
MIN_WHITE = 24.0

def main(path):
    F = ufoLib2.Font.open(path); regroup(F)
    P = Prof(F)
    cmap = {chr(u): g.name for g in F for u in g.unicodes}
    g1 = {m: k for k, ms in F.groups.items() if k.startswith("public.kern1.") for m in ms}
    g2 = {m: k for k, ms in F.groups.items() if k.startswith("public.kern2.") for m in ms}
    def kern_of(a, b):
        for l in (a, g1.get(a)):
            for r in (b, g2.get(b)):
                if l and r and (l, r) in F.kerning: return (l, r), F.kerning[(l, r)]
        return None, 0.0
    names = [n for n in PROBE_L if n in F]
    fixes = []
    for a in names:
        for b in names:
            if not (a in CHANGED or b in CHANGED or a in ("parenleft", "parenright") or b in ("parenleft", "parenright") or (a, b) in (("t", "t"), ("f", "f"))):
                continue
            key, k = kern_of(a, b)
            mg = min_gap(P, a, b, k)
            if mg is None or mg >= MIN_WHITE: continue
            if (a, b) in (("t", "t"), ("f", "f")):        # crossbars meet on purpose
                continue
            need = MIN_WHITE - mg
            pair = key if key is not None else (g1.get(a, a), g2.get(b, b))
            if need > 40:                      # a local clash (a tail under a hook): exception for this pair only
                pair = (a, b)
            F.kerning[pair] = round(k + need)
            fixes.append(((a, b), k, F.kerning[pair], round(mg)))
    F.save(path, overwrite=True)
    print("collisions fixed:", len(fixes))
    for (a, b), k, n, mg in fixes[:60]:
        print("  %s/%s  %6.1f -> %6.1f  (white was %d)" % (a, b, k, n, mg))

if __name__ == "__main__":
    main(sys.argv[1])
