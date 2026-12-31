"""Fault 2 (PR 606, 2026-12-31): for ``random_filtered`` runs, the tested new aluminum alloys, how many are over the
mineral-burden cap (each tested alloy's ``mbs`` in the run's row against ``bo7.AL_MBS_MAX`` plus its tolerance, the
planners' own rule), how many have a true utility above 0, and the run's B, R and fail share as the paired table
computes them (``paired_s0.load_run``). The truth is used only to classify. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/overcap_s0.py OUT.json RUN_DIR [RUN_DIR ...]
"""
import json
import lzma
import pickle
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paired_s0 as P  # noqa: E402

from twin.opt import bo7  # noqa: E402

LIM = bo7.AL_MBS_MAX + bo7.AL_MBS_TOL
out = {}
for d in map(Path, sys.argv[2:]):
    r = P.load_run(d)
    row = pickle.load(lzma.open(d / f"{d.name}.row.pkl.xz", "rb"))
    H = float(r.get("H") or 365)
    dem = [x for x in row["campaigns"]["flaime_al"]["demonstrated"] if not x.get("ref") and x["t_h"] / 24 <= H + 1e-9]
    first = {}
    for x in sorted(dem, key=lambda x: x["t_h"]):
        first.setdefault(int(x["design"]), x)
    alloys = list(first.values())
    rec = dict(tested=len(alloys), over_cap=sum(float(x["mbs"]) > LIM for x in alloys),
               u_pos=sum(float(x["u"]) > 0 for x in alloys), feasible=sum(bool(x["feasible"]) for x in alloys),
               B=r.get("B"), R=r.get("R"), fail=r.get("fail"), reached=r.get("reached"), days=r.get("days"),
               usd=r.get("usd"), cpu_h=r.get("cpu_h"))
    out[d.name] = rec
    print(d.name, rec, flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
