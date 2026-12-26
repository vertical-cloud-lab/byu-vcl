"""PR 606: does a memory restart (``pilot606.py``'s ``mem_restart``: save at a day's boundary, carry on in a fresh
process) change the run? Compares a run that restarted (``step1/memstop/``, the conventional lab's ``gpbo7_cal`` seed 0
with the threshold lowered to 0.35 of its 8 GB cap so that it restarts within minutes) with the same run unbroken
(``measure/conventional_gpbo7_cal_s0/``, stopped by hand at day 163): every decision log both have (the picks, the
data each model saw, the incumbent), and the planners' counters on every day both reached. Also reports each
restart's address space before and after. Writes ``step1/memstop/compare.json``. Reads only. Simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/memstop606.py
    python out/twin6/checks/pilot606/step1/memstop606.py conventional_saasbo7_s0 step1/memstop_saasbo7 \
        measure/conventional_saasbo7_s0          # saasbo7 at the pilot's own threshold (0.6 of 8 GB)
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
NAME = "conventional_gpbo7_cal_s0"
TEST = HERE / "memstop"
REF = HERE.parent / "measure" / NAME
if len(sys.argv) > 1:                       # another pair: memstop606.py NAME RESTARTED_DIR UNBROKEN_DIR (from step1/..)
    NAME, TEST, REF = sys.argv[1], HERE.parent / sys.argv[2], HERE.parent / sys.argv[3]


def _mem(d):
    return [json.loads(x) for x in (d / f"{NAME}.mem.jsonl").read_text().splitlines() if x.strip()]


def logs(a, b):
    out = {}
    for camp in sorted(p.name for p in (a / f"logs_{NAME}").iterdir() if p.is_dir()):
        fa = {p.name for p in (a / f"logs_{NAME}" / camp).glob("d*.npz")}
        fb = {p.name for p in (b / f"logs_{NAME}" / camp).glob("d*.npz")}
        both = sorted(fa & fb)
        diff = []
        for f in both:
            za = np.load(a / f"logs_{NAME}" / camp / f, allow_pickle=True)
            zb = np.load(b / f"logs_{NAME}" / camp / f, allow_pickle=True)
            if set(za.files) != set(zb.files):
                diff.append(dict(file=f, keys=sorted(set(za.files) ^ set(zb.files))))
                continue
            for k in za.files:
                x, y = za[k], zb[k]
                if x.shape != y.shape or not np.array_equal(x, y, equal_nan=x.dtype.kind == "f"):
                    d = dict(file=f, key=k, shapes=[list(x.shape), list(y.shape)])
                    if x.shape == y.shape and x.dtype.kind == "f":
                        d["max_abs_diff"] = float(np.nanmax(np.abs(x - y)))
                        if x.ndim == 2:
                            d["rows_differing"] = int((np.abs(x - y).max(axis=1) > 0).sum())
                            d["rows"] = int(x.shape[0])
                    diff.append(d)
        out[camp] = dict(compared=len(both), only_restarted=len(fa - fb), only_unbroken=len(fb - fa),
                         differing=diff)
    return out


def counts(ma, mb):
    rb = {r["day"]: r.get("counts") for r in mb}
    days = [r["day"] for r in ma if r["day"] in rb]
    bad = [d for d, r in ((r["day"], r) for r in ma) if d in rb and r.get("counts") != rb[d]]
    return dict(days_compared=len(days), last_day=max(days) if days else None, differing_days=bad)


def restarts(d, m):
    f = d / f"{NAME}.restarts.jsonl"
    if not f.exists():
        return []
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
    by = {r["day"]: r for r in m}
    for r in rows:
        nxt = by.get(r["day"] + 1.0, {})
        r["next_day_vmsize_mb"] = nxt.get("VmSize_MB")
        r["next_day_rss_mb"] = nxt.get("VmRSS_MB")
    return rows


def main():
    ma, mb = _mem(TEST), _mem(REF)
    rs = restarts(TEST, ma)
    out = dict(restarted=str(TEST.relative_to(HERE.parent)), unbroken=str(REF.relative_to(HERE.parent)),
               restarted_to_day=ma[-1]["day"], unbroken_to_day=mb[-1]["day"],
               restarts=rs, logs=logs(TEST, REF), counts=counts(ma, mb),
               common_last_day=min(ma[-1]["day"], mb[-1]["day"]),
               peak_vmsize_mb_restarted=max(r.get("VmSize_MB", 0) for r in ma),
               peak_vmpeak_mb_restarted=max(r["VmPeak_MB"] for r in ma if r["day"] <= mb[-1]["day"]),
               peak_vmpeak_mb_unbroken_same_days=max(r["VmPeak_MB"] for r in mb if r["day"] <= ma[-1]["day"]))
    same = all(not v["differing"] for v in out["logs"].values()) and not out["counts"]["differing_days"]
    out["same_run"] = same
    # the picks (Xp: the decision's proposals) and the lots made; a difference elsewhere is reported with its size
    dd = [d for v in out["logs"].values() for d in v["differing"]]
    out["same_picks"] = not any(d.get("key") in ("Xp", "made_X", "made_y", "base") or "keys" in d for d in dd) and \
        not out["counts"]["differing_days"]
    out["max_abs_diff"] = max((d.get("max_abs_diff", float("inf")) for d in dd), default=0.0)
    out["first_differing"] = dd[0] if dd else None
    out["first_pick_differing"] = next((d for d in dd if d.get("key") == "Xp"), None)
    (TEST / "compare.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(same_run=same, same_picks=out["same_picks"], max_abs_diff=out["max_abs_diff"],
                          first_differing=out["first_differing"], first_pick_differing=out["first_pick_differing"], restarts=len(rs), to_day=out["restarted_to_day"],
                          decisions_compared={k: v["compared"] for k, v in out["logs"].items()},
                          days_compared=out["counts"]["days_compared"],
                          restart_vmsize=[(r["day"], r["vmsize_mb"], r["next_day_vmsize_mb"]) for r in rs])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
