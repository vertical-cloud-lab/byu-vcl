"""Writes slides/fluids.json (one entry per finished clip)."""
import json
import os
import sys

BR = "claude/twin-round5-20261127"
S = [
    {"id": "fluids-1", "discipline": "Fluids",
     "title": "Pumping to 1 mbar first cuts trapped gas 1000×",
     "clip": "clips/fluids-1-trapped-gas.mp4",
     "course_idea": "boundary-condition assumptions",
     "notes": ("Course idea: boundary-condition assumptions: a sealed vent (no gas escapes while the plug goes in) "
               "is the upper bound, so the real pressure is lower. The charge cup (Ø12.70 mm bore) holds 9.61 g "
               "AlSi10Mg; the plug travels 8.03 mm to flush, taking the cavity from 6.005 to 4.987 cm³ and the "
               "powder from 59.9 % to 72.2 % dense. Hand calc: Boyle for the pore volume (2.41 → 1.39 cm³), then "
               "Gay-Lussac from 20 °C to 700 °C: 1013 → 1755 mbar → 5.8 bar in air, 1 → 1.7 → 5.8 mbar if the "
               "die is pumped to 1 mbar first. Caveats: the 20 °C start is assumed; the Ø1/16 in vent really does "
               "breathe, and Edison warns fast pump-down can pull powder out of it, hence the needle valve."),
     "sources": [{"file": "vertical-lab/notes/vacuum_press.md", "branch": BR, "commit": "a159e58"}],
     "script": "src/fluids_1.py"},
    {"id": "fluids-2", "discipline": "Fluids",
     "title": "Argon, not gravity, pushes the melt through the nozzle",
     "clip": "clips/fluids-2-argon-pour.mp4",
     "course_idea": "hand calc vs. FEA",
     "notes": ("Course idea: hand calc vs. FEA: two textbook relations, Laplace (2γ/r) and Bernoulli, give the "
               "flow threshold and the pour rate before anyone runs CFD. The atomizer pours through a 0.7 mm "
               "nozzle under 200 mbar of argon; the melt's own head is only about 7 mbar (about 30 mm of Al at "
               "2.37 g/cm³). Surface tension holds back 2γ/r = 50 mbar (γ = 0.87 N/m, a textbook value for liquid "
               "Al, assumed), so the melt starts to flow above 43 mbar of argon; at 200 mbar, v = √(2ΔP/ρ) = 3.6 m/s "
               "and 3.3 g/s, so the 172.3 g charge pours in about a minute. Caveats: discharge coefficient taken as 1 "
               "(real nozzles 0.6-0.8, so slower), no oxide skin or wetting, constant head; the 0.7 mm nozzle is "
               "AMAZEMET's figure for Al alloys, ours is not yet identified."),
     "sources": [{"file": "vertical-lab/notes/alloy_atomize.md", "branch": BR, "commit": "2fb8f8b"}],
     "script": "src/fluids_2.py"},
    {"id": "fluids-3", "discipline": "Fluids",
     "title": "Two gas washes reach 50 ppm O₂; the third is margin",
     "clip": "clips/fluids-3-gas-wash.mp4",
     "course_idea": "boundary-condition assumptions",
     "notes": ("Course idea: boundary-condition assumptions: the hand calc assumes perfect mixing, no leaks and no "
               "outgassing from the walls or the powder, and those are exactly what the recipe's third cycle covers. "
               "Recipe (via #222): 3 cycles, pump to 0.4 mbar, back-fill with 5N argon, O₂ under 50 ppm. Each "
               "back-fill to 1013 mbar dilutes the gas left behind by 1013/0.4 = 2,500×: air's 209,500 ppm O₂ "
               "falls to 93 ppm after one cycle and 10 ppm after two, where the argon's own purity (5N = 10 ppm of "
               "impurities, all counted as O₂ here, an upper bound) sets the floor. Caveats: the time axis is "
               "schematic, with no measured pump curve in the repo; pump-down is drawn log-linear (constant pump "
               "speed) and the fill linear in pressure."),
     "sources": [{"file": "vertical-lab/notes/alloy_atomize.md", "branch": BR, "commit": "2fb8f8b"}],
     "script": "src/fluids_3.py"},
]
done = [s for s in S if os.path.exists(s["clip"])]
json.dump(done, open("slides/fluids.json", "w"), indent=1, ensure_ascii=False)
print(len(done), "slides written")
