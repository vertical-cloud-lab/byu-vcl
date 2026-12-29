"""Why charges still wait long with the supply limit on: the pilot's four runs again, every stock wait classified.

    cd vertical-lab && python out/twin6/checks/supply_pilot/why_waits.py       # the four runs, two at a time

Each charge that waited for stock (round 5's ``_materials``) is labelled by where it was drawn (a lot's own charge
as it is admitted, a redo's new cup after a failed run, a print's build plate, a DED's substrates) and by what set its
wait: an order the charge itself placed (a fresh order, at a random lead) or an open order it queued behind. The
instrumentation only reads: it wraps ``Campaign6._materials``, calls it unchanged and draws no random number, so each
run is the pilot's own run (its stock-out counts equal ``pilot.jsonl``'s, checked on writing). Writes
``why_waits.json`` beside this file. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]                                   # vertical-lab/
RUNS = [(lab, sup) for lab in ("vertical", "conventional") for sup in (0, 28)]
SITES = {"_do_print": "print (build plate)", "_ded": "small DED (substrates)", "_do_blend_ded": "blend screen"}


def one(lab: str, sup: str) -> dict:
    sys.path.insert(0, str(VL))
    from twin import bench6 as B
    from twin import round6 as R6
    plan = "parallel" if lab == "vertical" else "external"
    kw = dict(days=365, hpc=dict(scale=1))
    if float(sup) > 0:
        kw["supply"] = float(sup)
    cfg = B._cfg(lab, plan, "fast", "lean", 0, **kw)
    log = []
    orig = R6.Campaign6._materials

    def wrapped(self, bill, now_h):
        f = sys._getframe(1)
        fn = f.f_code.co_name
        if fn == "_do_powder":
            site = "redo cup" if "lot_id" in f.f_locals else "lot charge"     # the redo comes after the lot's id
        else:
            site = SITES.get(fn, fn)
        n0, k0 = len(self.stores.orders), len(self.stockouts)
        out = orig(self, bill, now_h)
        if len(self.stockouts) > k0:
            day, short, wait = self.stockouts[-1]
            placed = self.stores.orders[n0:]
            fresh = bool(placed) and abs(max(o.arrival_day for o in placed) - day - wait) < 0.02
            last = max(placed, key=lambda o: o.arrival_day) if fresh else None
            log.append(dict(camp=self.key, site=site, day=float(day), wait=float(wait), fresh=fresh,
                            item=None if last is None else last.item))
        return out

    R6.Campaign6._materials = wrapped
    _, tw = B.simulate(cfg)
    by = {}
    for e in log:
        k = f"{e['site']}, {'a fresh order' if e['fresh'] else 'an open order'}"
        r = by.setdefault(e["camp"], {}).setdefault(k, dict(n=0, over_28d=0, over_56d=0, over_90d=0, max_d=0.0))
        r["n"] += 1
        r["over_28d"] += int(e["wait"] > 28.0)
        r["over_56d"] += int(e["wait"] > 56.02)
        r["over_90d"] += int(e["wait"] > 90.0)
        r["max_d"] = round(max(r["max_d"], e["wait"]), 1)
    items90 = {}
    for e in log:
        if e["wait"] > 90.0 and e["fresh"]:
            d = items90.setdefault(e["camp"], {})
            d[e["item"]] = d.get(e["item"], 0) + 1
    return dict(run_id=B.run_id(cfg), lab=lab, supply=float(sup),
                n_stockouts={k: len(c.stockouts) for k, c in tw.campaigns.items()},
                by={k: dict(sorted(v.items())) for k, v in sorted(by.items())},
                fresh_over_90d_set_by={k: dict(sorted(v.items(), key=lambda x: -x[1])) for k, v in items90.items()})


def run_all(workers=2):
    env = dict(os.environ, TWIN_PIN="portable", PYTHONHASHSEED="0", TWIN6_OUT="/tmp/twin6_supply_pilot")

    def go(spec):
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "one", spec[0], str(spec[1])], env=env,
                           cwd=VL, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"{spec}: {p.stderr[-1500:]}")
        return json.loads(p.stdout.strip().splitlines()[-1])
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(go, RUNS))
    pilot = {(r["lab"], r["supply"]): r for r in map(json.loads, (HERE / "pilot.jsonl").read_text().splitlines())}
    for r in rows:
        p = pilot[(r["lab"], r["supply"])]
        assert r["run_id"] == p["run_id"], (r["run_id"], p["run_id"])
        assert all(r["n_stockouts"][k] == p["campaigns"][k]["stock"]["n_stockouts"] for k in r["n_stockouts"]), r
    out = dict(what="every stock wait of the supply pilot's four runs (pilot.jsonl), by where the charge was drawn "
                    "and what set its wait; waits in days. Everything is simulated.", runs=rows)
    (HERE / "why_waits.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        print(r["run_id"])
        for camp, v in r["by"].items():
            for k, s in v.items():
                print(f"  {camp:10s} {k:42s} {s}")
        print("  fresh orders that set a wait > 90 d, by item:", r["fresh_over_90d_set_by"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]:
        print(json.dumps(one(sys.argv[2], sys.argv[3])))
    else:
        run_all()
