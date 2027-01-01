"""Random search (issue 655, planner 5): the stored code, re-run and checked against the stored runs.

Random search has no model or acquisition, so there is nothing to rebuild from a library. This
runs the stored planner (`policies.run("random", ...)`) unchanged. Where a stored run exists
(`../results/k<kappa>/random_s<seed>.json`, 20 seeds at `kappa = 1`), the result records whether
the re-run matches it purchase for purchase; at `kappa = 0` and 0.5 there are no stored random
runs, so these runs are the only ones.

Custom code: none beyond this wrapper.
"""

from __future__ import annotations

import json
import math

import common  # noqa: F401  (puts ../ on sys.path)
import policies
from common import PRELIM, versions


def compare(new, old):
    a, b = new["rows"], old["rows"]
    same_len = len(a) == len(b)
    out = {"steps_new": len(a), "steps_stored": len(b), "same_actions": same_len and all(x["action"] == y["action"] for x, y in zip(a, b)),
           "same_spend": same_len and all(abs(x["spent"] - y["spent"]) < 1e-6 for x, y in zip(a, b))}
    for key in ("best_validated", "rec_printed", "rec"):
        if same_len:
            d = [abs(x[key] - y[key]) for x, y in zip(a, b) if not (math.isnan(x[key]) or math.isnan(y[key]))]
            out[f"max_abs_diff_{key}"] = max(d) if d else None
    out["match"] = bool(out["same_actions"] and out["same_spend"] and (out.get("max_abs_diff_best_validated") or 0.0) < 1e-9)
    return out


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
    res = policies.run("random", kappa, seed, budget)
    stored = PRELIM / "results" / f"k{kappa:g}" / f"random_s{seed}.json"
    if stored.exists():
        res["check_against_stored"] = compare(res, json.loads(stored.read_text()))
        log(f"random k{kappa:g} s{seed}: {res['check_against_stored']}")
    else:
        res["check_against_stored"] = None
        log(f"random k{kappa:g} s{seed}: no stored run; final best {res['rows'][-1]['best_validated']:.4f}")
    res["kind"] = "random_stored"
    res["versions"] = versions()
    return res
