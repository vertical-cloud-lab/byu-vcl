"""Round 6g's pilot: every GP bounded past a threshold (``bound``), in real runs of the twin.

    python out/twin6/checks/r6g/pilot.py run <label> [...]   # each run in this interpreter, its row to pilot_rows/
    python out/twin6/checks/r6g/pilot.py summary             # pilot.md and pilot.json from pilot_rows/

From vertical-lab, under round 6's pin (TWIN_PIN=portable PYTHONHASHSEED=0), one run a process (at most two at once on
the runner). Each run is the grid's config (``bench6._cfg``, ``r6c=True``: every round 6c switch on, round 6f's
``uncap`` and ``think`` and round 6g's ``bound`` with them), seed 0, shortened. At the grid's threshold
(``round6c.BOUND_H``, 0.5 h) the automated lab's first node to pass it is copper's ded node, around day 440, and its
networks' runs take hours of GP work a simulated year even bounded (``checks/r6g/cost6g.md``), past a pilot's reach, so
these runs lower the threshold until the law (``think6.bound_rows``) puts the switches early:

* ``bofn3_auto_b``: the automated lab's BOFN for a year at 0.002 h a suggestion (7.2 s), which bounds aluminum's
  nodes at 140-180 rows (its print node, of two outputs, at 154) and copper's at 236-318: that each switch happens where
  the law puts it and is recorded (the day, n, the predicted hours and why), that the nodes keep learning from new rows
  on their refreshed rows, and what it does to the hours charged and the longest suggestion. The cost model, on tier
  1's rates, put the first switches on days 58-100, but a first try over 120 days switched nothing: by day 120 aluminum
  had 12 atomize results and no other node had rows;
* ``bofn3_conv_b``: the conventional lab's BOFN for two years at the same 0.002 h: aluminum's print node passes it in
  the second year (the conventional lab's nodes never reach the grid's 0.5 h in ten years);
* ``gpbo_auto_b``: the automated lab's GP-BO for a year at 0.00018 h (0.65 s), which bounds its GP at about 100 rows,
  late in the year: GP-BO's switch, its subset (``gp.subset_rows``), its acquisition charged on the subset's rows and
  its refits past the switch on ``gp.BOUND_GROWTH``.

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
    "bofn3_auto_b": dict(lab="vertical", plan="parallel", policy="bofn3", days=365, bound_h=0.002),
    "bofn3_conv_b": dict(lab="conventional", plan="external", policy="bofn3", days=730, bound_h=0.002),
    "gpbo_auto_b": dict(lab="vertical", plan="parallel", policy="gpbo", days=365, bound_h=0.00018),
}


def run(label: str) -> dict:
    from twin import bench2 as B2
    from twin import bench6 as B6
    r = RUNS[label]
    cfg = B6._cfg(r["lab"], r["plan"], r["policy"], "generous", 0, days=r["days"], r6c=True, bound_h=r["bound_h"])
    t0, c0 = time.time(), time.process_time()
    out, tw = B6.simulate(cfg)
    row = json.loads(json.dumps(B2._jsonable(out)))
    row["pilot"] = dict(label=label, run_id=B6.run_id(cfg), wall_s=round(time.time() - t0, 1),
                        cpu_s=round(time.process_time() - c0, 1), cpu=_cpu(),
                        gp_rows={k: {f"{n}[{i}]": dict(n=int(nd.n), rows=int(getattr(nd, "rows", nd.n) or 0),
                                                         m=(getattr(nd, "bound", None) or {}).get("m"))
                                     for n, nodes in (getattr(c.policy, "nodes", None) or {"utility": [c.policy.node]}
                                                      ).items() for i, nd in enumerate(nodes) if nd.ready()}
                                 for k, c in tw.campaigns.items()})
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
    from twin.opt import think6 as T
    rows = {p.name.split(".")[0]: json.loads(lzma.open(p, "rt").read()) for p in sorted(ROWS.glob("*.json.xz"))}
    L = ["# Round 6g's pilot", "", "Seed 0 of the grid's config, shortened (`pilot.py`): every round 6c switch on, "
         "round 6f's `uncap` and `think` and round 6g's `bound` with them, the bound's threshold lowered so that the "
         "switches come within the run. Hours are the reference machine's (`twin/opt/think6.py`, `REF`). Everything is "
         "simulated.", "",
         "| run | policy | threshold h | campaign | switched (node: day, n, predicted h, rows kept; fits / rebuilds on "
         "the subset since) | GP rows at the end, all (kept) | suggestions charged | hours charged | of which fits / "
         "rebuilds / acquisitions | the longest (h) | held past the hour | results (new alloys) | best new | "
         "run's wall s |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    J = {}
    for label, row in rows.items():
        r6f = row["r6"]["r6c"].get("r6f", {})
        c = row["cfg"]
        J[label] = dict(cfg=c, r6f=r6f, pilot=row.get("pilot"),
                        campaigns={k: dict(best_new=v.get("best_new"), n_new_alloys=v.get("n_new_alloys"),
                                           results=len(v.get("demonstrated") or []))
                                   for k, v in row["campaigns"].items()})
        for k, v in (r6f.get("campaigns") or {}).items():
            by = v.get("by", {})
            b = v.get("bound") or {}
            sw = "; ".join(f"{x['node']}: day {x['sim_day']}, n = {x['n']}, {x['predicted_h']:.4g} h, {x['m']} kept; "
                           f"{x['fits']} / {x['rebuilds']}" for x in sorted(b.get("switched", []),
                                                                            key=lambda x: (x['sim_day'] or 0)))
            gr = row["pilot"]["gp_rows"].get(k, {})
            big = max(gr.items(), key=lambda kv: kv[1]["rows"]) if gr else None
            rows_s = f"{big[0]}: {big[1]['rows']:,} ({big[1]['n']:,})" if big else "-"
            cr = row["campaigns"][k]
            L.append(f"| {label} | {c['policy']} | {b.get('threshold_h')} | {k} | {sw or '-'} | {rows_s} | "
                     f"{v.get('calls_charged')} | {v.get('charged_h')} | "
                     f"{' / '.join(str(by.get(w, {}).get('h', 0)) for w in ('fit', 'rebuild', 'acq'))} | "
                     f"{v.get('max_call_h')} | {v.get('calls_held')} | {len(cr.get('demonstrated') or [])} "
                     f"({cr.get('n_new_alloys')}) | {cr.get('best_new')} | {row['pilot']['wall_s']} |")
    # each switch against the law: the n it came at is the first n past bound_rows, and its prediction is the law's
    chk = []
    for label, row in rows.items():
        for k, v in ((row["r6"]["r6c"].get("r6f") or {}).get("campaigns") or {}).items():
            for x in (v.get("bound") or {}).get("switched", []):
                bd = dict(h=x["threshold_h"], law="net" if row["cfg"]["policy"] != "gpbo" else "gp",
                          fam=row["cfg"]["policy"], key=k, outs=_outs(row["cfg"]["policy"], k, x["node"]))
                m = T.bound_rows(lambda n, _b=bd, _d=x["d"]: T.suggest_s(_b, n, _d), bd["h"])
                chk.append(dict(run=label, campaign=k, node=x["node"], n=x["n"], m=x["m"], law_m=m,
                                m_is_law=x["m"] == m, n_past_m=x["n"] > m,
                                predicted_is_law=abs(x["predicted_h"] - T.suggest_s(bd, x["n"], x["d"]) / 3600)
                                < 1e-4))
    ok = all(c["m_is_law"] and c["n_past_m"] and c["predicted_is_law"] for c in chk)
    L += ["", f"Each switch against the law (`think6.bound_rows`, `suggest_s`): {len(chk)} switches, "
          f"{'every one' if ok else 'NOT every one'} kept the law's rows, came past them and predicted the law's "
          "hours."]
    (HERE / "pilot.md").write_text("\n".join(L) + "\n")
    (HERE / "pilot.json").write_text(json.dumps(dict(runs=J, switches_vs_law=dict(ok=ok, switches=chk)), indent=1)
                                     + "\n")
    print("\n".join(L))
    return 0


def _outs(policy, key, node):
    from twin.opt import net6
    if policy == "gpbo":
        return 1
    pol = net6.make6(policy, key, 0)
    return len(pol.nodes[node.split("[")[0]])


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
