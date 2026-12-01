"""Quick raster proof of a UFO: rows of glyph names or text -> PNG."""
import sys, os, subprocess
import ufoLib2
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen

def glyph_d(font, name):
    rp = DecomposingRecordingPen(font); font[name].draw(rp)
    sp = SVGPathPen(None); rp.replay(sp); return sp.getCommands()

def cmap(font):
    return {chr(u): g.name for g in font for u in g.unicodes}

def render(font, rows, out, scale=0.06, kern=None):
    cm = cmap(font); lh = 1100 * scale; parts = []; W = 0
    for i, row in enumerate(rows):
        names = row if isinstance(row, list) else [cm.get(ch, "space") for ch in row]
        x = 20.0; y0 = 20 + i * lh + 0.8 * lh; prev = None
        for n in names:
            if n not in font: n = "space"
            if kern and prev: x += kern(prev, n) * scale
            d = glyph_d(font, n)
            if d: parts.append('<path transform="translate(%.2f %.2f) scale(%g %g)" d="%s"/>' % (x, y0, scale, -scale, d))
            x += font[n].width * scale; prev = n
        W = max(W, x)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W + 20, 40 + len(rows) * lh, "".join(parts))
    open(out + ".svg", "w").write(svg); subprocess.run(["rsvg-convert", out + ".svg", "-o", out], check=True)

if __name__ == "__main__":
    f = ufoLib2.Font.open(sys.argv[1])
    rows = sys.argv[3:]
    render(f, rows, sys.argv[2])
