"""Arede Display 2.0, step 3: Light (300) and Bold (700) masters derived from the new SemiBold."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/work"); sys.path.insert(0, HERE)
import ufoLib2
M_PATH = os.path.join(HERE, "build", "AredeDisplay-SemiBold.ufo")
import specs
specs.D = ufoLib2.Font.open(M_PATH)
import masters
masters.D = specs.D; masters.SRC = M_PATH
from gen import make_master
import comp

CAP_H = 661.0
FIG = "zero one two three four five six seven eight nine".split()
UPPER = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
SMALL = dict(stem=86.0, bar=72.0, sg_stem=tuple(v * 86.0 / 113.4 for v in specs.UC["sg_stem"]),
             sg_bar=tuple(v * 72.0 / 96.1 for v in specs.UC["sg_bar"]))
_spec_for = specs.spec_for

def spec_for(name, master, glyph=None):
    s = _spec_for(name, master, glyph)
    base = name.split(".")[0]
    if name in UPPER or name in FIG or name == "I":
        s["zone"] = (CAP_H, CAP_H)
    if name.endswith(".dnom"):
        st, bt = specs.targets(SMALL, master)
        s.update(stem=SMALL["stem"], bar=SMALL["bar"], stem_t=st, bar_t=bt, zone=(330.5, 330.5))
        s["ox_default"] = (st - SMALL["stem"]) / 2
    return s

specs.spec_for = spec_for; masters.spec_for = spec_for
specs.CAPS |= set(UPPER) | set(FIG) | {"I"}
FORCE = set(UPPER) | set(FIG) | {n + ".dnom" for n in FIG} | {"I", "l"}
_struct = masters.struct
def struct(g):                       # forced glyphs never count as Space Grotesk-compatible
    return ("forced", id(g)) if g.name in FORCE else _struct(g)
masters.struct = struct

def lb(master, style, weight, xh):
    F, log = masters.build(master)
    P = comp.plan(specs.D)
    comp.apply(F, P); comp.apply(F, P)
    masters.finish(F, style, weight, xh)
    F.info.familyName = "Arede Display"; F.info.capHeight = CAP_H
    out = os.path.join(HERE, "build", f"AredeDisplay-{style}.ufo")
    F.save(out, overwrite=True)
    print(style, "generated", len(log["generated"]), "transferred", log["transferred"], "kept", log["kept"])

if __name__ == "__main__":
    lb("L", "Light", 300, 486)
    lb("B", "Bold", 700, 496)
