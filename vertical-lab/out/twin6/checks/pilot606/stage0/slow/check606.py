"""Stage 0, slow day 359: the checks of the cuts' picks.

    python out/twin6/checks/pilot606/stage0/slow/check606.py ART_DIR FW_DIR RUNS_DIR OUT_JSON

1. **The same decision states as the stuck run.** Each full search of the forward run (``snap606.py ... fast=1``,
   ``FW_DIR/calls.jsonl`` and its decision log ``FW_DIR/acqlog``) against the stuck run's own record of the same
   decision (``ART_DIR/.../decisions.jsonl`` and ``dNNNNN.npz``, the last record of each index): the hour, and the
   model rows, baseline and designs in flight bit for bit.
2. **The picks.** The cut run's picks (``z``, the acquisition value) against the stuck run's, made without the cuts
   (BoTorch's own path, on the pilot's runners without the portable pin): equal designs, and the values' difference.
3. **The shadow checks.** The forward run scored a sample of the search's candidates both ways
   (``fast606.CHECK``): the largest difference in the MC objective and samples.
4. **Ranks.** For a replayed decision (``prof606.py``, ``RUNS_DIR/*.evals.npz``: every candidate the search scored,
   with its value), the smallest gap between two distinct values among those scored for one pick, against the largest
   difference measured: the genetic search uses values only through comparisons (tournaments, survival, the final
   ranking), so while every gap is larger than twice the difference, it makes the same choices both ways.
5. **Reproducible.** The forward run's picks against a replay of the same state in another process
   (``prof606.py``): bit for bit.

Writes ``OUT_JSON``. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ART, FW, RUNS, OUT = (Path(x) for x in sys.argv[1:5])
LOGD = ART / "logs_vertical_gpbo7_cal_s6" / "flaime_al_gpbo7_cal_s6"
orig = {}
for x in (LOGD / "decisions.jsonl").open():
    r = json.loads(x)
    orig[r["idx"]] = r
by_day = {round(r["day"], 4): (i, r) for i, r in orig.items()}
calls = [json.loads(x) for x in (FW / "calls.jsonl").open()]
full = [c for c in calls if c.get("what") == "full search"]
fwlog = FW / "acqlog"
if (fwlog / "flaime_al_gpbo7_cal_s6").is_dir():
    fwlog = fwlog / "flaime_al_gpbo7_cal_s6"
fw_recs = [json.loads(x) for x in (fwlog / "decisions.jsonl").open()] if (fwlog / "decisions.jsonl").exists() else []
out = dict(decisions=[], shadow=None, ranks=[], replay=[])
ARR = ("base", "Xp", "made_X", "made_y", "obs", "ys_X", "ys_Y", "log_el_X", "log_el_Y", "log_por_X", "log_por_Y",
       "log_crack_X", "log_crack_Y")
for k, c in enumerate(full):
    day = c["day"]
    rec = dict(k=k + 1, hour=c["hour"], day=day, cpu_s=c.get("cpu_s"), cpu_s_without_checks=c.get("cpu_s_without_checks"),
               pending=c["decision"]["pending"], fast606=c.get("fast606"))
    o = by_day.get(round(day, 4))
    fr = fw_recs[k] if k < len(fw_recs) else None
    if o is None:
        rec["orig"] = None
        out["decisions"].append(rec)
        continue
    idx, r = o
    rec["orig_idx"], rec["orig_wall_s"] = idx, r["wall_s"]
    # 1. the state
    if fr is not None:
        a = np.load(fwlog / f"d{fr['idx']:05d}.npz")
        b = np.load(LOGD / f"d{idx:05d}.npz")
        rec["state_bitwise"] = {n: bool(a[n].shape == b[n].shape and np.array_equal(a[n], b[n])) for n in ARR
                                if n in a.files and n in b.files}
        rec["state_maxdiff"] = {n: (float(np.max(np.abs(a[n] - b[n]))) if a[n].shape == b[n].shape and a[n].size
                                    else None) for n in ARR if n in a.files and n in b.files}
        rec["n_q"], rec["orig_n_q"] = fr["n_q"], r["n_q"]
        rec["what"], rec["orig_what"] = fr["what"], r["what"]
    # 2. the picks
    P = c["decision"]["picks"]
    Q = r["picks"]
    rec["picks"] = []
    for i, (p, q) in enumerate(zip(P, Q)):
        zp, zq = np.asarray(p["z"]), np.asarray(q["z"])
        rec["picks"].append(dict(i=i + 1, z_equal=bool(np.array_equal(zp, zq)),
                                 z_maxdiff=float(np.max(np.abs(zp - zq))),
                                 comp_equal=bool(np.array_equal(zp[:15], zq[:15])),
                                 value_cut=p["value"], value_orig=q["value"],
                                 value_diff=float(p["value"] - q["value"])))
    rec["all_picks_equal"] = all(x["z_equal"] for x in rec["picks"]) and len(P) == len(Q)
    out["decisions"].append(rec)
if full and full[-1].get("fast606"):
    f = full[-1]["fast606"]
    out["shadow"] = dict(max_abs_obj=f["max_abs_obj_cum"], max_rel_obj=f["max_rel_obj_cum"],
                         max_abs_samples=f["max_abs_samples_cum"],
                         checked_calls=sum((c.get("fast606") or {}).get("checked", 0) for c in full),
                         fast_calls=sum((c.get("fast606") or {}).get("calls_fast", 0) for c in full),
                         fallbacks=sum((c.get("fast606") or {}).get("fallback", 0) for c in full), CHECK=f["CHECK"])
# 4. ranks, 5. replay
for js in sorted(RUNS.glob("fast*.json")):
    R = json.loads(js.read_text())
    ev = Path(str(js)[:-5] + ".evals.npz")
    if ev.exists():
        E = np.load(ev)
        V, pk = E["V"], E["pick"]
        for i in sorted(set(pk.tolist())):
            v = np.sort(np.unique(V[(pk == i) & np.isfinite(V)]))
            gaps = np.diff(v)
            out["ranks"].append(dict(run=js.stem, pick=int(i) + 1, n_scored=int(np.sum(pk == i)), n_distinct=int(len(v)),
                                     min_gap=float(gaps.min()) if len(gaps) else None,
                                     min_gap_top10=float(np.diff(v[-11:]).min()) if len(v) > 10 else None))
    snap = R["snap"]
    k = int(snap.replace("snap", "").replace(".pkl", "")) if snap.startswith("snap") else None
    c = full[k - 1] if k and k <= len(full) else None
    if c is not None:
        same = [bool(np.array_equal(np.asarray(p["z"]), np.asarray(q["z"])) and p["value"] == q["value"])
                for p, q in zip(R["picks"], c["decision"]["picks"])]
        out["replay"].append(dict(run=js.stem, snap=snap, picks_bitwise_equal_forward=same, cpu_s=R["cpu_s"],
                                  fast606=R.get("fast606")))
OUT.write_text(json.dumps(out, indent=1, default=float))
for d in out["decisions"]:
    print(f"search {d['k']} hour {d['hour']}: orig idx {d.get('orig_idx')}, picks equal {d.get('all_picks_equal')}, "
          f"state bitwise {all((d.get('state_bitwise') or {}).values()) if d.get('state_bitwise') else None}, "
          f"cpu {d['cpu_s']} s (without checks {d['cpu_s_without_checks']}), orig wall {d.get('orig_wall_s')} s")
    for p in d.get("picks", []):
        print(f"   pick {p['i']}: z equal {p['z_equal']} (max diff {p['z_maxdiff']:.3g}), value cut {p['value_cut']!r} "
              f"orig {p['value_orig']!r} (diff {p['value_diff']:.3g})")
print("shadow:", out["shadow"])
for r in out["ranks"]:
    print("ranks:", r)
for r in out["replay"]:
    print("replay:", {k: r[k] for k in ("run", "snap", "picks_bitwise_equal_forward", "cpu_s")})
