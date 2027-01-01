"""PR 606's pilot: each run's CPU per simulated day, rebuilt from the run's own records, with the data the planners
had by that day.

The memory log (``NAME.mem.jsonl``) has, at every day's boundary, the process's CPU seconds since it started
(``time.process_time()``, which carries on through a memory restart's ``os.execv`` and starts again at 0 in a new
job step). A new step does not always show as a drop (a step that starts at day 315 and reaches day 316 after 5,712 s
reads more than the 4,784 s its predecessor had at day 315), so the step boundaries are taken from the row's
``timing.segments`` (one per process image: its CPU, first and last day), and a segment's first day gets what the
segment's CPU leaves after its later days. A run that never stopped has one segment (no ``segments`` key).

Writes ``cpu606.json``: per run, the CPU seconds of each day 1..365, the aluminum and copper tests by each day, and the
CPU model behind each day.

    python out/twin6/checks/pilot606/plan/cpu606.py
"""
import json
import lzma
import pickle
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "results" / "runs"


def per_day(name):
    L = [json.loads(x) for x in lzma.open(RUNS / name / f"{name}.mem.jsonl.xz", "rt").read().splitlines() if x.strip()]
    cum = {int(round(r["day"])): r["cpu_s"] for r in L}
    row = pickle.load(lzma.open(RUNS / name / f"{name}.row.pkl.xz"))
    tm = row["timing"]
    segs = tm.get("segments") or [dict(cpu=None, from_day=0.0, to_day=365.0, cpu_seconds=tm["cpu_seconds"])]
    days = np.zeros(366)
    cpu_of = [None] * 366
    for s in segs:
        a, b = int(round(s["from_day"])), int(round(s["to_day"]))
        if b <= a:
            continue
        later = sum(cum[d] - cum[d - 1] for d in range(a + 2, b + 1))
        days[a + 1] = s["cpu_seconds"] - later
        for d in range(a + 2, b + 1):
            days[d] = cum[d] - cum[d - 1]
        for d in range(a + 1, b + 1):
            cpu_of[d] = s["cpu"]
    return days, cpu_of, tm["cpu_seconds"]


def tests_by_day(name):
    t = json.load(lzma.open(RUNS / name / f"{name}.trace_tested.json.xz", "rt"))
    out = {}
    for k, c in t["campaigns"].items():
        td = sorted(x["t_d"] for D in c["designs"] for x in D.get("tests", []))
        out[k] = np.searchsorted(np.asarray(td), np.arange(366) + 1e-9, side="right").tolist()
    return out


def main():
    res = {}
    for p in sorted(RUNS.iterdir()):
        if not p.is_dir():
            continue
        n = p.name
        d, cpu_of, tot = per_day(n)
        res[n] = dict(cpu_day_s=[round(float(x), 1) for x in d], cpu_total_s=tot, cpu_model=cpu_of,
                      tests=tests_by_day(n))
        bad = (d < -1.0).sum()
        print(n, "total h", round(tot / 3600, 2), "rebuilt h", round(d.sum() / 3600, 2), "negative days", int(bad),
              "al tests", res[n]["tests"]["flaime_al"][-1], "cu tests", res[n]["tests"]["onr_cu"][-1], flush=True)
    (HERE / "cpu606.json").write_text(json.dumps(res))


if __name__ == "__main__":
    main()
