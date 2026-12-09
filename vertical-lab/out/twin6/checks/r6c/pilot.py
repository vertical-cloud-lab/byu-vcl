"""Round 6c's pilot (Sterling's answers, PR 427, 2026-12-05), run again for round 6e (2026-12-09: the consumables
sized from each lab's own use, and the switch ``cold``, the lab learning from cold melts): two seeds of the cheap
policies (the heuristic on aluminum and the funnel on copper), both labs, at HPC scale 1, as round 6b's pilot was.
Round 6d's own pilot is in ``pilot_6d/``, round 6c's in ``pilot_6c/``.

    TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6c/pilot.py run [--lab LAB] [--workers N]
    python out/twin6/checks/r6c/pilot.py table        # pilot.md from pilot.jsonl

Per lab and seed:

* ``main``: round 6e as the grid runs it (every switch on, ``cold`` included, the consumables sized from the lab's own
  use, generous stock), five years, read at two, three and five;
* ``cap``: the same with round 6d's sizing of the consumables (``cons_rule=cap``), five years: what the new sizing
  does to the stock on the shelf and the money at two, three and five years, on the same draws;
* ``on2y``: ``main``, two years: its row must equal ``main``'s two-year readout (prefix identity at a real length);
* ``no-cold``: ``cold`` off (round 6d's lab, with round 6e's sizing), two years: what learning from cold melts
  changes, against ``on2y`` (the same draws);
* ``no-consum``: the consumables on round 5's reorder rule (allowed to run out), two years: tier 2's ``nocons``,
  against ``on2y``.

Each run goes in a fresh interpreter. ``pilot.jsonl`` keeps a summary of each; ``pilot_rows.jsonl.xz`` the rows.
Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
OUT = HERE / "pilot.jsonl"
ROWS = HERE / "pilot_rows.jsonl.xz"
SEEDS = (0, 1)
SCALE = 1
LABS = {"vertical": "parallel", "conventional": "external"}


def cfgs(labs=None):
    from twin import bench6 as B
    out = []
    for lab, plan in LABS.items():
        if labs and lab not in labs:
            continue
        for s in SEEDS:
            h = dict(hpc=dict(scale=SCALE))
            out.append(("main", B._cfg(lab, plan, "fast", "generous", s, days=B.DAYS6C, r6c=True, **h)))
            out.append(("cap", B._cfg(lab, plan, "fast", "generous", s, days=B.DAYS6C, r6c=True, cons_rule="cap",
                                      **h)))
            out.append(("on2y", B._cfg(lab, plan, "fast", "generous", s, days=730, r6c=True, **h)))
            out.append(("no-cold", B._cfg(lab, plan, "fast", "generous", s, days=730, r6c="no-cold", **h)))
            out.append(("no-consum", B._cfg(lab, plan, "fast", "generous", s, days=730, r6c="no-consum", **h)))
    return out


def _summary(label, cfg, out) -> dict:
    r6 = out["r6"]
    rec = dict(label=label, run_id=None, lab=cfg["lab"], seed=cfg["seed"], days=out["days_run"],
               cpu_seconds=out["timing"]["cpu_seconds"], wall_seconds=out["timing"]["wall_seconds"],
               code=dict(commit=out["code"].get("commit"), twin_tree=out["code"].get("twin_tree"),
                         twin_dirty=out["code"].get("twin_dirty")),
               campaigns={k: dict(best_new=c["best_new"], n_new_alloys=c["n_new_alloys"], spent=c["spent"],
                                  spend_by=c["spend_by"], curve_new=c["curve_new"][-3:])
                          for k, c in out["campaigns"].items()},
               spend=r6["spend"]["totals"], stock={k: {kk: v.get(kk) for kk in (
                   "mode", "n_charges", "n_stockouts", "days_waited", "stock_usd", "left_usd", "metal_wait_days",
                   "n_metal_waits", "metal_items_short", "other_wait_days", "other_items_short", "cons_rule",
                   "cons_sizing", "cons_wait_days", "n_cons_waits", "cons_items_short")}
                   for k, v in r6["stock"].items()},
               used=r6.get("used", {}).get("items"), noise=r6.get("dec4", {}).get("noise") if isinstance(
                   r6.get("dec4"), dict) else None)
    if "r6c" in r6:
        rc = json.loads(json.dumps(r6["r6c"]))
        cons = (rc.get("consumables") or {}).get("campaigns") or {}
        for k, cr in cons.items():                  # the weekly stock and the orders stay in the rows
            for it, x in cr.get("items", {}).items():
                w = x.pop("on_hand_weekly", None) or []
                o = x.pop("orders", None) or []
                x.update(min_on_hand=min(w) if w else None, first_order=o[0] if o else None,
                         mean_on_hand=sum(w) / len(w) if w else None)
        for cr in (rc.get("cold") or {}).values():   # round 6e: the first freezes stay here, all of them in the rows
            cr["freezes"] = cr.get("freezes", [])[:20]
        rec["r6c"] = rc
        rec["crucibles"] = {f: {kk: v.get(kk) for kk in ("arrive_d", "melts", "runs_waited", "wait_h_total",
                                                          "wait_h_max", "most_in_use", "n")}
                            for f, v in (r6.get("crucibles") or {}).get("families", {}).items()}
    if "readouts" in out:
        rec["readouts"] = out["readouts"]
    return rec


def one(args):
    label, cfg = args
    os.environ.setdefault("TWIN6_OUT", "/tmp/twin6pilot")
    from twin import bench6 as B
    from twin import bench2 as B2
    t0 = time.time()
    try:
        out, tw = B.simulate(cfg)
    except Exception:
        import traceback
        return dict(label=label, run_id=B.run_id(cfg), error=traceback.format_exc()[-3000:])
    rec = _summary(label, cfg, out)
    rec["run_id"] = B.run_id(cfg)
    rec["seconds"] = round(time.time() - t0, 1)
    row = B2._jsonable(dict(out, label=label))
    return dict(rec=rec, row=row)


def run(labs=None, workers=2):
    todo = cfgs(labs)
    done = set()
    if OUT.exists():
        done = {json.loads(l)["run_id"] for l in OUT.read_text().splitlines() if l.strip()}
    from twin import bench6 as B
    todo = [(l, c) for l, c in todo if B.run_id(c) not in done]
    todo.sort(key=lambda t: -t[1]["days"])                       # the five-year runs first
    print(f"{len(todo)} runs ({len(done)} done before)", flush=True)
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as ex:
        futs = {ex.submit(one, t): t for t in todo}
        for f in as_completed(futs):
            r = f.result()
            if "error" in r:
                print("ERROR", r["run_id"], r["error"].splitlines()[-1], flush=True)
                with (HERE / "pilot.errors.jsonl").open("a") as fh:
                    fh.write(json.dumps(r) + "\n")
                continue
            with OUT.open("a") as fh:
                fh.write(json.dumps(r["rec"]) + "\n")
            with lzma.open(ROWS, "at") as fh:
                fh.write(json.dumps(r["row"]) + "\n")
            rc = r["rec"]
            print(f"  {rc['run_id']}: {rc['cpu_seconds']:.0f} CPU s; Al {rc['campaigns']['flaime_al']['best_new']:.3f}"
                  f" Cu {rc['campaigns']['onr_cu']['best_new']:.3f}", flush=True)


def main(argv):
    if argv[:1] == ["run"]:
        labs = None
        workers = 2
        if "--lab" in argv:
            labs = [argv[argv.index("--lab") + 1]]
        if "--workers" in argv:
            workers = int(argv[argv.index("--workers") + 1])
        run(labs, workers)
        return 0
    if argv[:1] == ["table"]:
        from importlib import import_module
        sys.path.insert(0, str(HERE))
        import_module("pilot_table").main()
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
