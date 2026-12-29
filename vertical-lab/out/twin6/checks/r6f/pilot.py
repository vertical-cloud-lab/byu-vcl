"""Round 6f's pilot: SAASBO's switch, and the hours each GP arm's suggestions hold the lab back.

    python out/twin6/checks/r6f/pilot.py run <label> [...]   # each run in this interpreter, its row to pilot_rows/
    python out/twin6/checks/r6f/pilot.py summary             # pilot.md and pilot.json from pilot_rows/

From vertical-lab, under round 6's pin (TWIN_PIN=portable PYTHONHASHSEED=0), one run a process (at most two at once on
the runner). Each run is the grid's config (``bench6._cfg``, ``r6c=True``: every round 6c switch on, round 6f's
``uncap`` and ``think`` with them), seed 0, shortened:

* ``saasbo_auto_switch``: the automated lab's SAASBO for a year with the threshold at 0.0055 h (19.8 s; JAX's compile
  alone is 15.7 s of a chain), so that its aluminum GP switches at n = 43, within the year (at the grid's 0.5 h it
  switches in year three or four, past a pilot's reach; a first try at 0.01 h, n = 150, was still at n = 19 on day
  232 and was stopped): that the switch happens, is recorded (when, at what n, why) and the run carries on with the
  default GP;
* ``saasbo_conv``: the conventional lab's SAASBO for two years at the grid's threshold: the hours its NUTS chains hold
  the lab back where results come slowly;
* ``gpbo_auto``: the automated lab's GP-BO for a year: the default GP's charges where results come fast;
* ``bofn3_conv``: the conventional lab's BOFN for two years: a network's charges (its nodes' fits and rebuilds and
  its decisions), in the one lab where a network run is cheap enough for a pilot.

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
ROWS = HERE / "pilot_rows"
RUNS = {
    "saasbo_auto_switch": dict(lab="vertical", plan="parallel", policy="saasbo", days=365, saas_max_h=0.0055),
    "saasbo_conv": dict(lab="conventional", plan="external", policy="saasbo", days=730),
    "gpbo_auto": dict(lab="vertical", plan="parallel", policy="gpbo", days=365),
    "bofn3_conv": dict(lab="conventional", plan="external", policy="bofn3", days=730),
}


def run(label: str) -> dict:
    from twin import bench2 as B2
    from twin import bench6 as B6
    r = RUNS[label]
    extra = {"saas_max_h": r["saas_max_h"]} if "saas_max_h" in r else {}
    cfg = B6._cfg(r["lab"], r["plan"], r["policy"], "generous", 0, days=r["days"], r6c=True, **extra)
    t0, c0 = time.time(), time.process_time()
    out, tw = B6.simulate(cfg)
    row = json.loads(json.dumps(B2._jsonable(out)))
    row["pilot"] = dict(label=label, run_id=B6.run_id(cfg), wall_s=round(time.time() - t0, 1),
                        cpu_s=round(time.process_time() - c0, 1), cpu=_cpu())
    ROWS.mkdir(parents=True, exist_ok=True)
    with lzma.open(ROWS / f"{label}.json.xz", "wt") as f:
        f.write(json.dumps(row))
    r6f = row["r6"]["r6c"].get("r6f", {})
    print(label, json.dumps(dict(seconds=row["pilot"]["wall_s"], r6f=r6f))[:3000], flush=True)
    return row


def _cpu() -> str:
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "?"


def summary() -> int:
    rows = {p.name.split(".")[0]: json.loads(lzma.open(p, "rt").read()) for p in sorted(ROWS.glob("*.json.xz"))}
    L = ["# Round 6f's pilot", "", "Seed 0 of the grid's config, shortened (`pilot.py`): every round 6c switch on, "
         "round 6f's `uncap` and `think` with them. Hours are the reference machine's (`twin/opt/think6.py`, `REF`). "
         "Everything is simulated.", "",
         "| run | lab | policy | days | threshold h | campaign | GP rows at the end | suggestions charged | hours charged "
         "| of which fits / rebuilds / NUTS / acquisitions | the longest (h) | held past the hour | over 0.25 h / 1 h "
         "| switched | run's wall s |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    J = {}
    for label, row in rows.items():
        r6f = row["r6"]["r6c"].get("r6f", {})
        c = row["cfg"]
        J[label] = dict(cfg=c, r6f=r6f, pilot=row.get("pilot"),
                        best={k: v.get("best") for k, v in row["campaigns"].items()})
        for k, v in (r6f.get("campaigns") or {}).items():
            by = v.get("by", {})
            sw = (v.get("saas") or {}).get("switched") or []
            swt = "; ".join(f"day {x['sim_day']}, n = {x['n']} (predicted {x['predicted_h']:.4g} h, threshold "
                            f"{x['threshold_h']:g} h)" for x in sw) or "-"
            thr = r6f.get('saas_max_h') if c['policy'] in ('saasbo', 'bofn3_saas') else '-'
            ov = v.get('calls_over_h') or {}
            L.append(f"| {label} | {c['lab']} | {c['policy']} | {c['days']} | {thr} | {k} | "
                     f"{v.get('gp_rows_max')} | {v.get('calls_charged')} | {v.get('charged_h')} | "
                     f"{' / '.join(str(by.get(w, {}).get('h', 0)) for w in ('fit', 'rebuild', 'nuts', 'acq'))} | "
                     f"{v.get('max_call_h')} | {v.get('calls_held')} | {ov.get('0.25', 0)} / {ov.get('1', 0)} | "
                     f"{swt} | {row['pilot']['wall_s']} |")
    (HERE / "pilot.md").write_text("\n".join(L) + "\n")
    (HERE / "pilot.json").write_text(json.dumps(J, indent=1) + "\n")
    print("\n".join(L))
    return 0


def main(argv) -> int:
    if argv and argv[0] == "run":
        for label in argv[1:]:
            run(label)
        return 0
    if argv and argv[0] == "summary":
        return summary()
    print(__doc__)
    return 2


if __name__ == "__main__":
    os.environ.setdefault("JAX_PLATFORMS", "cpu")
    sys.exit(main(sys.argv[1:]))
