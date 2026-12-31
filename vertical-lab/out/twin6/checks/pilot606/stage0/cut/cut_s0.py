"""PR 606 stage 0: two runs of one (lab, planner, seed) compared decision by decision, for the cut check (fast606's
cuts on and off: the ``cutcheck`` group's ``_cf`` and ``_nf``, or a smoke run and its ``fast=1`` rerun) and for any
other pair that should make the same decisions (a save and reload, an in-day stop).

    python out/twin6/checks/pilot606/stage0/cut/cut_s0.py DIR_A DIR_B [OUT.json]

Each directory holds one run (``NAME.row.pkl.xz`` when finished, ``logs_NAME/CAMPAIGN_*/decisions.jsonl``). For each
campaign: the decisions in order, whether each one's picks (the designs' unit coordinates) are the same bit for bit,
within 1e-9, or different, the first that differs, and each run's planner wall time; for finished runs, whether the
row's campaigns (best new alloy, alloys, spend, demonstrated tests, spend curve) are the same. Once two runs pick a
different design they are different runs, so only the decisions before the first difference compare like with like.
Everything is simulated."""
import glob
import json
import lzma
import pickle
import sys
from pathlib import Path

import numpy as np


def decisions(d: Path):
    out = {}
    for f in sorted(glob.glob(str(d / "logs_*" / "*" / "decisions.jsonl"))):
        rows = [json.loads(x) for x in open(f) if x.strip()]
        if rows:
            out[rows[0]["campaign"]] = rows
    return out


def row(d: Path):
    f = sorted(d.glob("*.row.pkl.xz"))
    if not f:
        return None
    with lzma.open(f[0], "rb") as fh:
        return pickle.load(fh)


def picks(r):
    return [np.asarray(p["z"], float) for p in r.get("picks", [])]


def compare(a: Path, b: Path) -> dict:
    da, db = decisions(a), decisions(b)
    out = dict(a=str(a), b=str(b), campaigns={})
    for k in sorted(set(da) | set(db)):
        ra, rb = da.get(k, []), db.get(k, [])
        n = min(len(ra), len(rb))
        first, kinds = None, []
        for i in range(n):
            pa, pb = picks(ra[i]), picks(rb[i])
            if len(pa) == len(pb) and all(np.array_equal(x, y) for x, y in zip(pa, pb)):
                kinds.append("same")
            elif len(pa) == len(pb) and all(x.shape == y.shape and np.allclose(x, y, rtol=0, atol=1e-9)
                                            for x, y in zip(pa, pb)):
                kinds.append("1e-9")
            else:
                kinds.append("differ")
                if first is None:
                    first = dict(i=i, day_a=ra[i]["day"], day_b=rb[i]["day"])
        before = kinds[:first["i"]] if first else kinds
        out["campaigns"][k] = dict(
            decisions_a=len(ra), decisions_b=len(rb), compared=n,
            same_before_first_difference=sum(1 for x in before if x == "same"),
            within_1e9_before_first_difference=sum(1 for x in before if x == "1e-9"),
            first_difference=first,
            wall_s_a=round(sum(float(r.get("wall_s", 0.0)) for r in ra[:n]), 1),
            wall_s_b=round(sum(float(r.get("wall_s", 0.0)) for r in rb[:n]), 1),
            wall_s_a_before=round(sum(float(r.get("wall_s", 0.0)) for r in ra[:(first or {"i": n})["i"]]), 1),
            wall_s_b_before=round(sum(float(r.get("wall_s", 0.0)) for r in rb[:(first or {"i": n})["i"]]), 1))
    wa, wb = row(a), row(b)
    if wa is not None and wb is not None:
        out["row_same"] = {k: {f: wa["campaigns"][k].get(f) == wb["campaigns"][k].get(f)
                               for f in ("best_new", "n_new_alloys", "spent", "demonstrated", "spend_curve")}
                           for k in wa["campaigns"]}
    return out


if __name__ == "__main__":
    res = compare(Path(sys.argv[1]), Path(sys.argv[2]))
    txt = json.dumps(res, indent=1, default=str)
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(txt)
    print(txt)
