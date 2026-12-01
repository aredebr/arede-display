"""Arede Display 2.0, step 2: spacing on the SemiBold master (before the other masters are derived)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ufoLib2
import comp

TRACK = -17.5            # every pair 35 units tighter
SIDE = {                 # extra (left, right) per glyph, approved in the spacing study
    "B": (22, 0), "D": (22, 0), "J": (0, 22),
    "o": (6, 6), "c": (6, 0), "e": (6, 6), "d": (6, 0), "q": (6, 0), "g": (6, 0), "b": (0, 6), "p": (0, 6),
    "n": (-3, -3), "m": (-3, -3), "r": (0, -6),
}
LOGO = [("a", "r"), ("r", "e"), ("e", "d"), ("d", "e")]   # "arede" stays identical to the logo

def is_spacing_glyph(g):
    return g.width > 0 and (g.contours or g.components)

def shift(g, dx):
    for c in g.contours:
        for p in c.points: p.x = round(p.x + dx, 3)
    for a in g.anchors: a.x = round(a.x + dx, 3)

def sequences(font, ref):
    """Composites made of letters side by side (fi, f_f, LJ, DZcaron ...): positions follow the widths."""
    out = []
    for g in ref:
        if g.contours or len(g.components) < 2: continue
        x = 0.0; ok = True
        for c in g.components:
            if abs(tuple(c.transformation)[4] - x) > 1.0 or c.baseGlyph not in ref: ok = False; break
            x += ref[c.baseGlyph].width
        if ok and abs(g.width - x) < 1.0: out.append(g.name)
    return out

def main(path):
    M = ufoLib2.Font.open(path)
    P = comp.plan(M); seq = sequences(M, M)
    old = {g.name: g.width for g in M}
    mixed_base = {}
    delta = {}
    for g in M:
        if not g.contours or g.components or g.width <= 0: continue
        l, r = SIDE.get(g.name, (0, 0))
        dl, dr = TRACK + l, TRACK + r
        shift(g, dl); g.width = round(g.width + dl + dr, 3); delta[g.name] = (dl, dr)
    for g in M:                                   # glyphs with a component and their own contours (j)
        if g.contours and g.components:
            b = g.components[0].baseGlyph
            dl, dr = delta.get(b, (TRACK, TRACK))
            for c in g.contours:
                for p in c.points: p.x = round(p.x + dl, 3)
            for a in g.anchors: a.x = round(a.x + dl, 3)
            g.width = round(g.width + dl + dr, 3); delta[g.name] = (dl, dr)
    for g in M:                                   # other composites (quotes, ...) are tracked as a whole
        if g.contours or not g.components or g.width <= 0 or g.name in seq or P.get(g.name, {}).get("same_width"): continue
        for c in g.components:
            t = list(tuple(c.transformation)); t[4] = round(t[4] + TRACK, 3); c.transformation = tuple(t)
        g.width = round(g.width + 2 * TRACK, 3)
    comp.apply(M, P); comp.apply(M, P)
    for n in seq:
        g = M[n]; x = 0.0
        for c in g.components:
            t = list(tuple(c.transformation)); t[4] = round(x, 3); c.transformation = tuple(t); x += M[c.baseGlyph].width
        g.width = round(x, 3)
    # kerning: the four logo pairs absorb whatever the sidebearings changed
    g1 = {m: k for k, ms in M.groups.items() if k.startswith("public.kern1.") for m in ms}
    g2 = {m: k for k, ms in M.groups.items() if k.startswith("public.kern2.") for m in ms}
    for a, b in LOGO:
        change = delta[a][1] + delta[b][0]
        key = next(((l, r) for l in (a, g1.get(a)) for r in (b, g2.get(b)) if l and r and (l, r) in M.kerning), None)
        if key is None: key = (a, b); M.kerning[key] = 0
        M.kerning[key] = round(M.kerning[key] - change, 2)
        print("logo pair", a + b, key, "->", M.kerning[key])
    M.save(path, overwrite=True)
    print("spaced", len(delta), "sequences", seq)

if __name__ == "__main__":
    main(sys.argv[1])
