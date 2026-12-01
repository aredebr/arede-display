"""Bold master at stem 132 (equal steps 60-78-96-114-132): extrapolate from SemiBold through the stem-126 Bold."""
import sys, os
import ufoLib2
HERE = os.path.dirname(os.path.abspath(__file__))
SB = os.path.join(HERE, "build", "AredeDisplay-SemiBold.ufo")
B = os.path.join(HERE, "build", "AredeDisplay-Bold.ufo")

def stem(font):
    xs = sorted(set(round(p.x, 2) for p in font["l"].contours[0].points if p.type and p.y > 600))
    return xs[-1] - xs[0]

def main(target=132.0):
    s, b = ufoLib2.Font.open(SB), ufoLib2.Font.open(B)
    f = (target - stem(s)) / (stem(b) - stem(s))
    L = lambda a, c: round(a + f * (c - a), 3)
    bad = []
    for g in b:
        if g.name not in s: continue
        gs = g and s[g.name]
        if len(g.contours) != len(gs.contours) or any(len(c1.points) != len(c2.points) for c1, c2 in zip(g.contours, gs.contours)):
            bad.append(g.name); continue
        for c1, c2 in zip(g.contours, gs.contours):
            for p, q in zip(c1.points, c2.points):
                p.x, p.y = L(q.x, p.x), L(q.y, p.y)
        for c1, c2 in zip(g.components, gs.components):
            t1, t2 = tuple(c1.transformation), tuple(c2.transformation)
            c1.transformation = tuple(L(a, c) for a, c in zip(t2, t1))
        sa = {a.name: a for a in gs.anchors}
        for a in g.anchors:
            if a.name in sa: a.x, a.y = L(sa[a.name].x, a.x), L(sa[a.name].y, a.y)
        g.width = L(gs.width, g.width)
    for k, v in list(b.kerning.items()):
        b.kerning[k] = round(s.kerning.get(k, 0) + f * (v - s.kerning.get(k, 0)), 1)
    for k, v in s.kerning.items():
        if k not in b.kerning: b.kerning[k] = round(v * (1 - f) if False else v, 1)
    b.info.xHeight = L(s.info.xHeight, b.info.xHeight)
    b.save(B, overwrite=True)
    print("factor", round(f, 4), "stem now", round(stem(b), 2), "incompatible", bad)

if __name__ == "__main__":
    main()
