"""Composite glyphs follow their base: mark offsets are re-derived from anchors.

The 1.0 source fixes, for each mark component, the offset from the anchor rule
(base anchor minus mark anchor). That residual is kept, so hand-tuned placements survive.
"""
import ufoLib2

def _anchors(g):
    return {a.name: (a.x, a.y) for a in g.anchors}

def plan(font):
    """For every composite: per component, (anchor name, residual dx, dy) or None for the base/plain parts."""
    out = {}
    for g in font:
        if g.contours or not g.components: continue
        comps = g.components
        base = comps[0]; bt = tuple(base.transformation)
        run = {k: (x + bt[4], y + bt[5]) for k, (x, y) in _anchors(font[base.baseGlyph]).items()} if base.baseGlyph in font else {}
        rows = [None]
        for c in comps[1:]:
            if c.baseGlyph not in font: rows.append(None); continue
            m = font[c.baseGlyph]; ma = _anchors(m); t = tuple(c.transformation)
            hit = None
            for name, (mx, my) in ma.items():
                if name.startswith("_") and name[1:] in run:
                    bx, by = run[name[1:]]
                    hit = (name[1:], t[4] - (bx - mx), t[5] - (by - my)); break
            rows.append(hit)
            for name, (x, y) in ma.items():
                if not name.startswith("_"): run[name] = (x + t[4], y + t[5])
        out[g.name] = dict(rows=rows, same_width=abs(g.width - font[base.baseGlyph].width) < 0.01 if base.baseGlyph in font else False,
                           base_anchor_copy={a.name for a in g.anchors if a.name in _anchors(font[base.baseGlyph])} if base.baseGlyph in font else set())
    return out

def apply(font, P):
    for name, info in P.items():
        if name not in font: continue
        g = font[name]; comps = g.components
        if not comps or comps[0].baseGlyph not in font: continue
        base = font[comps[0].baseGlyph]; bt = tuple(comps[0].transformation)
        run = {k: (x + bt[4], y + bt[5]) for k, (x, y) in _anchors(base).items()}
        for c, row in zip(comps[1:], info["rows"][1:]):
            if c.baseGlyph not in font: continue
            m = font[c.baseGlyph]; ma = _anchors(m); t = list(tuple(c.transformation))
            if row is not None and row[0] in run and ("_" + row[0]) in ma:
                bx, by = run[row[0]]; mx, my = ma["_" + row[0]]
                t[4] = round(bx - mx + row[1], 3); t[5] = round(by - my + row[2], 3)
                c.transformation = tuple(t)
            for an, (x, y) in ma.items():
                if not an.startswith("_"): run[an] = (x + t[4], y + t[5])
        if info["same_width"]:
            g.width = base.width
        ba = _anchors(base)
        for a in g.anchors:
            if a.name in info["base_anchor_copy"] and a.name in ba:
                a.x, a.y = round(ba[a.name][0] + bt[4], 3), round(ba[a.name][1] + bt[5], 3)
