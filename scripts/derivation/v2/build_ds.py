"""Arede Display 2.0, step 4: font info on the three masters, designspace (v5) and gftools config."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ufoLib2
from fontTools.designspaceLib import (DesignSpaceDocument, AxisDescriptor, SourceDescriptor,
                                     InstanceDescriptor, AxisLabelDescriptor)
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "sources")
FAMILY = "Arede Display"
MASTERS = [("Light", 300, 59.95), ("SemiBold", 600, 113.5), ("Bold", 700, 132.0)]
STEPS = [(300, "Light", 59.95), (400, "Regular", 78.0), (500, "Medium", 96.0), (600, "SemiBold", 113.5), (700, "Bold", 132.0)]

def info(font, style, weight):
    i = font.info
    i.familyName = FAMILY; i.styleName = style
    i.styleMapFamilyName = None; i.styleMapStyleName = None
    i.versionMajor, i.versionMinor = 2, 0
    i.openTypeOS2WeightClass = weight
    i.capHeight = 661; i.ascender = 700; i.descender = -214
    i.openTypeNameVersion = None; i.openTypeNameUniqueID = None
    i.postscriptFontName = None; i.postscriptFullName = None
    i.openTypeNamePreferredFamilyName = None; i.openTypeNamePreferredSubfamilyName = None
    i.openTypeOS2Selection = [7]
    i.postscriptBlueValues = [-6, 0, 494, 500, 661, 671]
    i.openTypeHeadCreated = "2026/11/30 00:00:00"
    src = ufoLib2.Font.open(os.path.join(HERE, "build", "AredeDisplay-SemiBold.ufo")).info
    for k in ("copyright", "openTypeNameDesigner", "openTypeNameDesignerURL", "openTypeNameManufacturer", "openTypeNameManufacturerURL",
              "openTypeNameLicense", "openTypeNameLicenseURL", "openTypeNameDescription", "openTypeNameSampleText", "openTypeOS2VendorID",
              "openTypeHheaAscender", "openTypeHheaDescender", "openTypeHheaLineGap", "openTypeOS2TypoAscender", "openTypeOS2TypoDescender",
              "openTypeOS2TypoLineGap", "openTypeOS2WinAscent", "openTypeOS2WinDescent", "unitsPerEm", "italicAngle",
              "openTypeOS2StrikeoutSize", "openTypeOS2StrikeoutPosition", "postscriptUnderlineThickness", "postscriptUnderlinePosition"):
        setattr(i, k, getattr(src, k))
    i.openTypeOS2WinDescent = 310
    i.copyright = "Copyright 2026 The Arede Display Project Authors (https://github.com/aredebr/arede-display), derived from Space Grotesk, Copyright 2020 The Space Grotesk Project Authors (https://github.com/floriankarsten/space-grotesk)"

def cleanup(fonts):
    """Same edit on every master so they stay compatible."""
    import math
    names = fonts["SemiBold"].keys()
    removed = []
    for n in names:
        gs = [f[n] for f in fonts.values() if n in f]
        if len(gs) != 3 or not gs[0].contours: continue
        for ci in range(len(gs[0].contours)):
            cs = [g.contours[ci] for g in gs]
            k = len(cs[0].points); drop = []
            for i in range(k):
                j = (i + 1) % k
                if all(c.points[i].type == "line" or c.points[i].type is not None for c in cs) and \
                   all(c.points[j].type == "line" for c in cs) and \
                   all(math.hypot(c.points[i].x - c.points[j].x, c.points[i].y - c.points[j].y) < 1.0 for c in cs):
                    drop.append(j)
            for j in sorted(set(drop), reverse=True):
                for c in cs: del c.points[j]
                removed.append(n)
    for f in fonts.values():                      # outer contour drawn the wrong way round
        if "verticallinemod" in f:
            for c in f["verticallinemod"].contours:
                pts = list(c.points); first = pts[0]
                c.points[:] = [pts[0]] + pts[1:][::-1] if pts[0].type else pts[::-1]
    t = fonts["SemiBold"].features.text
    if "figuredash.case" in fonts["SemiBold"] and "sub figuredash by figuredash.case" not in t:
        t = t.replace("feature case {", "feature case {\nsub figuredash by figuredash.case;", 1)
        fonts["SemiBold"].features.text = t
    print("duplicate points removed in", sorted(set(removed)))
    import outline_fix
    for style, f in fonts.items():
        print(style, "outline fixes", outline_fix.fix_font(f))

def main():
    os.makedirs(SRC, exist_ok=True)
    doc = DesignSpaceDocument()
    ax = AxisDescriptor(); ax.name = "Weight"; ax.tag = "wght"; ax.minimum = 300; ax.maximum = 700; ax.default = 600
    ax.map = [(u, d) for u, _, d in STEPS]
    ax.axisLabels = [AxisLabelDescriptor(name=n, userValue=u, elidable=(n == "Regular")) for u, n, _ in STEPS]
    doc.addAxis(ax)
    fonts = {style: ufoLib2.Font.open(os.path.join(HERE, "build", f"AredeDisplay-{style}.ufo")) for style, _, _ in MASTERS}
    cleanup(fonts)
    for style, weight, loc in MASTERS:
        f = fonts[style]
        info(f, style, weight)
        if style != "SemiBold":
            f.features.text = ""
        name = f"AredeDisplay-{style}.ufo"; f.save(os.path.join(SRC, name), overwrite=True)
        s = SourceDescriptor(); s.filename = name; s.name = f"{FAMILY} {style}"
        s.familyName = FAMILY; s.styleName = style; s.location = {"Weight": loc}
        doc.addSource(s)
    for user, style, loc in STEPS:
        i = InstanceDescriptor(); i.familyName = FAMILY; i.styleName = style; i.name = f"{FAMILY} {style}"
        i.designLocation = {"Weight": loc}; i.filename = f"instances/AredeDisplay-{style}.ufo"
        ribbi = style in ("Regular", "Bold")
        i.styleMapFamilyName = FAMILY if ribbi else f"{FAMILY} {style}"
        i.styleMapStyleName = style.lower() if ribbi else "regular"
        doc.addInstance(i)
    doc.write(os.path.join(SRC, "AredeDisplay.designspace"))
    open(os.path.join(SRC, "config.yaml"), "w").write(
        "# gftools builder configuration (https://github.com/googlefonts/gftools)\n"
        "# Build with: gftools builder sources/config.yaml\n"
        "sources:\n  - AredeDisplay.designspace\n"
        "familyName: Arede Display\n"
        "axisOrder:\n  - wght\n"
        "buildVariable: true\nbuildStatic: true\nbuildOTF: true\nbuildTTF: true\nbuildWebfont: true\n"
        "autohintTTF: false\n"
        "outputDir: ../fonts\n")
    print("sources written")

if __name__ == "__main__":
    main()
