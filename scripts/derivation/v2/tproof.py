"""Proof of built binary fonts with HarfBuzz shaping (kerning, features)."""
import sys, subprocess, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

def shape(path, text, features=None, variations=None):
    blob = hb.Blob.from_file_path(path); face = hb.Face(blob); font = hb.Font(face)
    if variations: font.set_variations(variations)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return buf.glyph_infos, buf.glyph_positions, font

def render(rows, out, scale=0.05, bg="#fff"):
    """rows: (fontpath, text, variations) tuples."""
    parts = []; W = 0; lh = 1100 * scale
    cache = {}
    for i, (path, text, var) in enumerate(rows):
        tt = cache.setdefault(path, TTFont(path)); gs = tt.getGlyphSet(location=var) if var else tt.getGlyphSet(); order = tt.getGlyphOrder()
        infos, pos, _ = shape(path, text, variations=var)
        x = 20.0; y0 = 20 + i * lh + 0.8 * lh
        for inf, p in zip(infos, pos):
            name = order[inf.codepoint]; pen = SVGPathPen(gs); gs[name].draw(pen); d = pen.getCommands()
            if d: parts.append('<path transform="translate(%.2f %.2f) scale(%g %g)" d="%s"/>' % (x + p.x_offset * scale, y0 - p.y_offset * scale, scale, -scale, d))
            x += p.x_advance * scale
        W = max(W, x)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="%s"/>%s</svg>' % (W + 20, 40 + len(rows) * lh, bg, "".join(parts))
    open(out + ".svg", "w").write(svg); subprocess.run(["rsvg-convert", out + ".svg", "-o", out], check=True)
