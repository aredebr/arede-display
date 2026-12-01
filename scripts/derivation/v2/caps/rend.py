"""Render rows of glyphs to a PNG for internal review. Each row is a list of (adv, d) with d an SVG path in font units."""
import subprocess, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
_G = json.load(open(os.path.join(HERE, "glyphs.json")))
CAPS_PICK = {"Q": "diag", "R": "diag", "S": "square"}

def letter(ch):
    if ch in CAPS_PICK:
        o = [x for x in _G["options"][ch] if x["id"] == CAPS_PICK[ch]][0]["M"]
    elif ch in _G["options"]:
        o = [x for x in _G["options"][ch] if x["id"] == "regua"][0]["M"]
    else:
        o = _G["base"][ch]["M"]
    return (o["adv"], o["d"])

def render(rows, out, scale=0.1, labels=None):
    lh = 1000 * scale
    W = max(sum(a for a, d in r) for r in rows) * scale + 40
    parts = []
    for i, r in enumerate(rows):
        x = 20.0; y0 = 20 + i * lh + 0.8 * lh
        for a, d in r:
            if d:
                parts.append('<path transform="translate(%.1f %.1f) scale(%g %g)" d="%s"/>' % (x, y0, scale, -scale, d))
            x += a * scale
        if labels:
            parts.append('<text x="%.1f" y="%.1f" font-size="12" fill="#c00">%s</text>' % (W - 10, y0, labels[i]))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (W + 60, 40 + len(rows) * lh, "".join(parts))
    open(out + ".svg", "w").write(svg)
    subprocess.run(["rsvg-convert", out + ".svg", "-o", out], check=True)
