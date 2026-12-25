"""PR 606, step 1: issue 605's two ``bofn7`` fixes, through a campaign. Reads the two seed-0 runs in this folder
(``run606.py``: round 8's engine with every switch on, a 3.5 GB address-space cap) and writes ``step1_606.json`` and
``step1_606.md``. Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/step1_606.py

* **The crash** (issue 605: the automated lab's seed 0 out of memory at day 278, from a pruning fallback that kept every
  tested design). Memory day by day (``NAME.mem.jsonl``: VmHWM, the peak resident set, and VmPeak, the peak address
  space, which the cap bounds), and at every ``bofn7`` decision the tested designs (``n_base``) against those kept
  after pruning (``n_base_kept``).
* **Reprints** (issue 605: in the conventional lab 246 reprints chosen, 2 built; the engine turned them away for
  capacity and ``bofn7`` dropped them). Reprints chosen (``bofn7``'s ``reuse`` counter), turned away for capacity and
  put back to wait for the printer (``reuse_retry``), and built and tested (from the trace: a build on a lot printed
  before, as issue 605's ``paired605.reprints`` counts them).
"""
from __future__ import annotations

import json
import lzma
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "bofn605"))
sys.path.insert(0, ".")
import paired605 as P605                                 # noqa: E402

RUNS = ("vertical_bofn7_s0", "conventional_bofn7_s0")
ISSUE605 = {   # issue 605's paired runs (bofn605/README.md, section 4)
    "vertical_bofn7_s0": "out of memory at day 278 (the pruning fallback kept 129 tested designs; it fired in 52 of 170 "
                         "searches)",
    "conventional_bofn7_s0": "143 reprints chosen, 0 built",
    "conventional_bofn7_s1": "103 reprints chosen, 2 built (1 tested)",
    "vertical_bofn7_s1": "16 reprints built (15 tested) by day 256",
}


def main():
    rep = {}
    for name in RUNS:
        mem = [json.loads(x) for x in (HERE / f"{name}.mem.jsonl").read_text().splitlines() if x.strip()]
        end_p = HERE / f"{name}.end.json"
        end = json.loads(end_p.read_text()) if end_p.exists() else {}
        last = mem[-1]
        r = dict(day=last["day"], finished=end_p.exists() and not end.get("stopped"), stopped=end.get("stopped"),
                 vm_hwm_mb=max([m.get("VmHWM_MB", 0) for m in mem] + [end.get("VmHWM_MB") or 0]),
                 vm_peak_mb=max([m.get("VmPeak_MB", 0) for m in mem] + [end.get("VmPeak_MB") or 0]),
                 cpu_h=round((end.get("cpu_s") or last["cpu_s"]) / 3600, 2),
                 wall_h=round((end.get("wall_s") or last["wall_s"]) / 3600, 2))
        r["hwm_at"] = {int(d): round(max((m["VmHWM_MB"] for m in mem if m["day"] <= d), default=0.0))
                       for d in (100, 200, 250, 278, 300, 365) if any(m["day"] >= d for m in mem)}
        r["counts"] = last.get("counts")
        lab, rest = name.split("_", 1)
        pol, seed = rest.rsplit("_s", 1)
        kept = {}
        for k in ("flaime_al", "onr_cu"):
            p = HERE / f"logs_{name}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl"
            if not p.exists():
                continue
            L = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
            nb = np.array([d.get("n_base") or 0 for d in L], float)
            nk = np.array([d.get("n_base_kept") if d.get("n_base_kept") is not None else np.nan for d in L], float)
            npk = np.array([d.get("n_pend_kept") if d.get("n_pend_kept") is not None else np.nan for d in L], float)
            if len(L):
                late = np.array([d["day"] >= 260 for d in L])
                kept[k] = dict(decisions=len(L), tested_max=int(nb.max()), kept_max=int(np.nanmax(nk)) if np.isfinite(nk).any() else None,
                               kept_mean=round(float(np.nanmean(nk)), 1) if np.isfinite(nk).any() else None,
                               kept_all=int(np.sum((nk == nb) & (nb > 20))),
                               kept_max_after_day_260=int(np.nanmax(nk[late])) if late.any() and np.isfinite(nk[late]).any() else None,
                               pend_kept_max=int(np.nanmax(npk)) if np.isfinite(npk).any() else None,
                               search_wall_s_max=round(max(float(d.get("wall_s") or 0) for d in L), 1))
        r["pruning"] = kept
        tr_p = HERE / f"{name}.trace.json.xz"
        if tr_p.exists():
            tr = json.loads(lzma.open(tr_p, "rt").read())
            r["reprints"] = {k: P605.reprints(c) for k, c in tr["campaigns"].items()}
        row_p = HERE / f"{name}.row.pkl.xz"
        if row_p.exists():
            with lzma.open(row_p, "rb") as fh:
                row = pickle.load(fh)
            r["best_new"] = {k: round(float(c.get("best_new") or 0.0), 4) for k, c in row["campaigns"].items()}
            r["n_new_alloys"] = {k: c.get("n_new_alloys") for k, c in row["campaigns"].items()}
        r["issue605"] = ISSUE605.get(name)
        rep[name] = r
    (HERE / "step1_606.json").write_text(json.dumps(rep, indent=1, default=float))
    L = ["# Step 1: `bofn7`'s two fixes, through a campaign (generated by `step1_606.py`)", "",
         "Seed 0, round 8's engine with every switch on, one simulated year, a 3.5 GB address-space cap (`ulimit -v`).", "",
         "| Run | Reached | Peak resident (VmHWM), MB | Peak address space (VmPeak), MB | Resident at day 278, MB | CPU-h | Issue 605 |",
         "|---|---|---|---|---|---|---|"]
    for name, r in rep.items():
        reach = f"day {r['day']:.0f}" + (" (finished)" if r["finished"] else (" (stopped)" if r["stopped"] else " (running)"))
        L.append(f"| `{name}` | {reach} | {r['vm_hwm_mb']:.0f} | {r['vm_peak_mb']:.0f} | {r['hwm_at'].get(278, '–')} | "
                 f"{r['cpu_h']} | {r['issue605']} |")
    L += ["", "**Pruning at every aluminum decision** (tested designs against those kept in the baseline):", "",
          "| Run | Decisions | Tested designs, most | Kept, most (after day 260) | Kept, mean | Decisions that kept every tested design (> 20) | Designs in flight kept, most | Longest decision, s |",
          "|---|---|---|---|---|---|---|---|"]
    for name, r in rep.items():
        p = r["pruning"].get("flaime_al")
        if p:
            L.append(f"| `{name}` | {p['decisions']} | {p['tested_max']} | {p['kept_max']} ({p['kept_max_after_day_260']}) | "
                     f"{p['kept_mean']} | {p['kept_all']} | {p['pend_kept_max']} | {p['search_wall_s_max']} |")
    L += ["", "**Reprints, aluminum**:", "",
          "| Run | Reprints chosen | Turned away for capacity and put back (times) | Built on a lot printed before | Of those, tested | Best true utility | New alloys tested |",
          "|---|---|---|---|---|---|---|"]
    for name, r in rep.items():
        c = (r.get("counts") or {}).get("flaime_al") or {}
        rp = (r.get("reprints") or {}).get("flaime_al") or {}
        L.append(f"| `{name}` | {c.get('reuse', '–')} | {c.get('reuse_retry', '–')} | {rp.get('n', '–')} | "
                 f"{rp.get('n_tested', '–')} | {(r.get('best_new') or {}).get('flaime_al', '–')} | "
                 f"{(r.get('n_new_alloys') or {}).get('flaime_al', '–')} |")
    (HERE / "step1_606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
