# How Arede Display 2.0 was built from 1.0

These scripts record how the 2.0 sources in `sources/` were made from the 1.0 source. They are not part of the build: the masters in `sources/` are the editable sources, and `scripts/build.sh` builds the fonts from them.

Order (see `run_all.sh`, then `build_ds.py`):

1. `build_m.py` — the SemiBold (600) master from the 1.0 source: redrawn capitals (`caps/candidates.py`), every cap-height glyph moved to 661 with its horizontals kept (`gen.make_master`), the short-foot l, the serifed I, the new figures (`caps/final.py`) and small figures, alternates removed, figure features rewritten. Composite glyphs follow their bases through their anchors (`comp.py`).
2. `space.py` — spacing: every pair 35 units tighter, B/D/J and round letters adjusted, the four pairs of "arede" compensated so the word stays identical to the logo.
3. `kern2.py` — kerning groups for B, D and J, and a minimum gap of 24 units for pairs that would touch.
4. `build_lb.py` — Light and Bold derived from SemiBold with the Space Grotesk masters as reference (`masters.py`, `specs.py`, `gen.py`).
5. `extrap.py` — Bold carried to stem 132 so the five weights step evenly.
6. `build_ds.py` — font info, outline clean-up on all masters (`outline_fix.py`), designspace and gftools configuration.

Paths in the scripts point to the workspace where the study was done; the Space Grotesk Light and Bold masters come from the Space Grotesk sources (`glyphs2ufo`).
