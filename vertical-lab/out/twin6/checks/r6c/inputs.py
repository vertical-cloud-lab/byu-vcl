"""Round 6c's two inputs taken from tier 1's rows (``runs/arms_pre.jsonl.xz``, twin tree e3d828c), frozen into
``twin/round6c.py`` (``BIND_U`` and ``STOCK_PEAK``) so that a run never reads rows:

* ``bind``: each in-house role's utilization in the automated lab, by quarter (both campaigns' busy hours over the
  role's available hours, round 6's ``shared`` block), the peak quarter from the third on (days 183-730), median over
  the stocked and lean arms of all three policies (96 runs). It weights a used purchase's days by what they do to the
  campaigns (``round6c.used_rule6c``).
* ``stock``: the most metal each campaign used in any 30 days (from the weekly use, ``stock.use_weekly``), the 95th
  percentile over every run of each lab (all policies, both stock rules): the demand the generous stock rule is sized
  on (``round6c.GEN``).

    python out/twin6/checks/r6c/inputs.py      # -> inputs.json beside it
"""
import json
import lzma
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1] / "runs" / "arms_pre.jsonl.xz"


def main():
    rows = [json.loads(l) for l in lzma.open(RUNS, "rt")]
    util = {}
    for r in rows:
        if r["cfg"]["lab"] != "vertical":
            continue
        for role, s in r["r6"]["shared"].items():
            if s.get("external"):
                continue
            av = s["avail"]
            qs = []
            for q in range(2, len(av)):
                b = sum(v[q] for v in s["busy"].values())
                if av[q] > 1e-9:
                    qs.append(b / av[q])
            if qs:
                util.setdefault(role, []).append(max(qs))
    bind = {k: round(float(np.median(v)), 3) for k, v in sorted(util.items())}
    peak = {}
    for r in rows:
        lab = r["cfg"]["lab"]
        for k, st in r["r6"]["stock"].items():
            for item, wk in (st.get("use_weekly") or {}).items():
                a = np.array(wk[:104], dtype=float)
                if len(a) < 5:
                    continue
                roll = np.convolve(a, np.ones(4), "valid") * (30.0 / 28.0)
                peak.setdefault(lab, {}).setdefault(k, {}).setdefault(item, []).append(float(roll.max()))
    stock = {lab: {k: {i: round(float(np.percentile(v, 95)), 4) for i, v in sorted(d.items())}
                   for k, d in sorted(dd.items())} for lab, dd in sorted(peak.items())}
    out = dict(source=str(RUNS.relative_to(HERE.parents[3])), n_rows=len(rows), bind=bind, stock_peak_30d=stock)
    (HERE / "inputs.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
