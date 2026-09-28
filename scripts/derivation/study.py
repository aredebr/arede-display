"""Arede Grotesk – estudo sem serifa. Utilities: load UFO glyphs, build proposals, render plates."""
import os
import copy
import xml.etree.ElementTree as ET

from fontTools.ufoLib.glifLib import GlyphSet
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.pointPen import PointToSegmentPen
import pathops

UFO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../arede-grotesk/sources/AredeGrotesk-Regular.ufo")
GS = GlyphSet(os.path.join(UFO, "glyphs"))

XHEIGHT = 494.125
ASC = 700
DESC = -214

class GObj:
    pass

_cache = {}

def load_raw(name):
    """Return (width, segment list) without decomposing components."""
    if name in _cache:
        return _cache[name]
    g = GObj()
    pen = RecordingPen()
    GS.readGlyph(name, g, PointToSegmentPen(pen))
    segs = [(op, args) for op, args in pen.value if op != "addComponent"]
    _cache[name] = (getattr(g, "width", 0), segs)
    return _cache[name]

def components_of(name):
    fn = GS.contents.get(name)
    if not fn:
        return []
    tree = ET.parse(os.path.join(UFO, "glyphs", fn))
    out = []
    for c in tree.iter("component"):
        a = c.attrib
        out.append((a["base"], float(a.get("xOffset", 0)), float(a.get("yOffset", 0)),
                    float(a.get("xScale", 1)), float(a.get("yScale", 1))))
    return out

def load(name):
    """Return (width, segments) with components decomposed (translate/scale only)."""
    width, segs = load_raw(name)
    segs = list(segs)
    for base, dx, dy, sx, sy in components_of(name):
        bw, bsegs = load(base)
        for op, args in bsegs:
            segs.append((op, tuple((x * sx + dx, y * sy + dy) for x, y in args)))
    return width, segs

# ---------- segment helpers ----------

def to_skia(segs):
    p = pathops.Path()
    pen = p.getPen()
    for op, args in segs:
        getattr(pen, op)(*args)
    return p

def from_skia(path):
    pen = RecordingPen()
    path.draw(pen)
    return pen.value

def union(*seglists):
    paths = [to_skia(s) for s in seglists]
    out = pathops.Path()
    pathops.union(paths, out.getPen())
    return from_skia(out)

def rect(x0, y0, x1, y1):
    return [("moveTo", ((x0, y0),)), ("lineTo", ((x1, y0),)),
            ("lineTo", ((x1, y1),)), ("lineTo", ((x0, y1),)), ("closePath", ())]

def translate(segs, dx, dy):
    return [(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in segs]

def mutate_points(segs, fn):
    """fn(x, y) -> (x, y) applied to every point."""
    return [(op, tuple(fn(x, y) for x, y in args)) for op, args in segs]

def replace_point(segs, old, new, tol=0.15):
    ox, oy = old
    hits = [0]
    def f(x, y):
        if abs(x - ox) <= tol and abs(y - oy) <= tol:
            hits[0] += 1
            return new
        return (x, y)
    out = mutate_points(segs, f)
    if hits[0] != 1:
        raise ValueError(f"replace_point {old}: {hits[0]} hits")
    return out

# ---------- rendering ----------

import matplotlib
matplotlib.use("Agg")
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
import matplotlib.pyplot as plt

BEGE = "#F6EBDB"
VERDE = "#29553D"
VERDE2 = "#6A8D82"
TERRA = "#8F5447"
LARANJA = "#D67457"

def segs_to_mpl(segs, dx=0.0, dy=0.0):
    verts, codes = [], []
    cur = None
    start = None
    for op, args in segs:
        pts = [(x + dx, y + dy) for x, y in args]
        if op == "moveTo":
            verts.append(pts[0]); codes.append(MplPath.MOVETO)
            cur = pts[0]; start = pts[0]
        elif op == "lineTo":
            verts.append(pts[0]); codes.append(MplPath.LINETO)
            cur = pts[0]
        elif op == "curveTo":
            # may carry multiple triplets
            for i in range(0, len(pts), 3):
                tri = pts[i:i + 3]
                if len(tri) == 3:
                    verts.extend(tri); codes.extend([MplPath.CURVE4] * 3)
                    cur = tri[-1]
        elif op == "qCurveTo":
            # TrueType style: implied on-curves between off-curves
            if pts[-1] is None:
                pts = pts[:-1] + [pts[0]]
            prev = cur
            offs = pts[:-1]
            last = pts[-1]
            if len(offs) == 0:
                verts.append(last); codes.append(MplPath.LINETO)
            else:
                for i, off in enumerate(offs):
                    if i < len(offs) - 1:
                        nxt = offs[i + 1]
                        end = ((off[0] + nxt[0]) / 2, (off[1] + nxt[1]) / 2)
                    else:
                        end = last
                    verts.extend([off, end]); codes.extend([MplPath.CURVE3] * 2)
                    prev = end
            cur = last
        elif op == "closePath":
            if start is not None:
                verts.append(start); codes.append(MplPath.CLOSEPOLY)
    return verts, codes

def draw_line(ax, items, color, x0=0.0, y0=0.0, tracking=0.0, alpha=1.0, edge=None, lw=0.0, fill=True):
    """items: list of (width, segs). Returns pen x after the line."""
    x = x0
    allv, allc = [], []
    for width, segs in items:
        v, c = segs_to_mpl(segs, dx=x, dy=y0)
        allv.extend(v); allc.extend(c)
        x += width + tracking
    if allv:
        patch = PathPatch(MplPath(allv, allc), facecolor=color if fill else "none",
                          edgecolor=edge if edge else "none", lw=lw, alpha=alpha, zorder=3 if edge else 2)
        ax.add_patch(patch)
    return x

def line_width(items, tracking=0.0):
    return sum(w for w, _ in items) + tracking * len(items)

def guides(ax, x0, x1, y0=0.0, lines=(0, XHEIGHT, ASC, DESC)):
    for gy in lines:
        ax.plot([x0, x1], [y0 + gy, y0 + gy], color=VERDE2, lw=0.7, alpha=0.55, zorder=0)
