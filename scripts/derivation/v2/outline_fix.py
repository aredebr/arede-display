"""Arede Display 2.0: outline clean-up, applied to each master in the same way (point structure untouched).

- near-flat lines (under 2.5 degrees off horizontal or vertical) made exact;
- tangent breaks at smooth points and small corners (under 10 degrees) where a curve leaves a line made collinear;
- lowercase rounds sit exactly on the baseline and the x-height (removes the 1-2 unit bump of o, c, b, d, p, q, g).
"""
import math, unicodedata

def _norm(dx, dy):
    l = math.hypot(dx, dy); return (dx / l, dy / l, l) if l > 1e-9 else (0, 0, 0)

def flat_lines(c):
    P = c.points; n = len(P); fixed = 0
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if not (a.type and b.type == "line"): continue
        dx, dy = b.x - a.x, b.y - a.y; L = math.hypot(dx, dy)
        if L < 10: continue
        ang = math.degrees(math.atan2(abs(dy), abs(dx)))
        for target, axis in ((0, "y"), (90, "x")):
            off = abs(ang - target)
            if 0.01 < off < 2.5:
                m = (getattr(a, axis) + getattr(b, axis)) / 2
                for p, idx in ((a, i), (b, (i + 1) % n)):
                    d = m - getattr(p, axis)
                    for j in ((idx - 1) % n, (idx + 1) % n):          # handles travel with their point
                        q = P[j]
                        if q.type is None: setattr(q, axis, round(getattr(q, axis) + d, 3))
                    setattr(p, axis, round(m, 3))
                fixed += 1
    return fixed

def tangents(c, max_corner=10.0):
    P = c.points; n = len(P); fixed = 0
    for i in range(n):
        p = P[i]
        if not p.type: continue
        a, b = P[(i - 1) % n], P[(i + 1) % n]
        ia, ib = a.type is None, b.type is None
        if not (ia or ib): continue
        va = _norm(p.x - a.x, p.y - a.y); vb = _norm(b.x - p.x, b.y - p.y)
        if va[2] < 1 or vb[2] < 1: continue
        ang = math.degrees(math.acos(max(-1, min(1, va[0] * vb[0] + va[1] * vb[1]))))
        if ang < 0.05: continue
        if not p.smooth and ang > max_corner: continue
        if ia and ib:                                          # both handles: keep the longer one's direction
            if va[2] >= vb[2]: b.x, b.y = round(p.x + va[0] * vb[2], 3), round(p.y + va[1] * vb[2], 3)
            else: a.x, a.y = round(p.x - vb[0] * va[2], 3), round(p.y - vb[1] * va[2], 3)
        elif ia:                                               # line leaves on the b side: align handle a with it
            a.x, a.y = round(p.x - vb[0] * va[2], 3), round(p.y - vb[1] * va[2], 3)
        else:
            b.x, b.y = round(p.x + va[0] * vb[2], 3), round(p.y + va[1] * vb[2], 3)
        p.smooth = True; fixed += 1
    return fixed

def is_lower(g):
    return any(unicodedata.category(chr(u)) == "Ll" for u in g.unicodes) or g.name in ("idotless", "jdotless", "n.alt")

def zones(g, xh):
    fixed = 0
    for c in g.contours:
        for p in c.points:
            if -8 <= p.y < 0: p.y = 0.0; fixed += 1
            elif xh < p.y <= xh + 8: p.y = round(xh, 3); fixed += 1
    return fixed

def fix_font(font):
    xh = font.info.xHeight
    stats = dict(lines=0, tangents=0, zones=0)
    for g in font:
        if not g.contours: continue
        if is_lower(g): stats["zones"] += zones(g, xh)
        for c in g.contours:
            stats["lines"] += flat_lines(c)
            stats["tangents"] += tangents(c)
    return stats
