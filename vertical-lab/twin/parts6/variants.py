"""Issue 588's labeled variants, beside the grid (``runs/runs.jsonl``) and not replacing it, from the DAL issue 569
synthesis (DAL PR 645, ``market/cross-field/synthesis/``: README, "What it would take"; CONSISTENCY.md, C2 and C7).

    python -m twin.parts6.variants run [--workers 4]      # every job below; resumes (a run already in its file is kept)
    python -m twin.parts6.variants status
    python -m twin.parts6.variants report                 # variants.md
    python -m twin.parts6.variants diag                   # runs/i1_reuse_diag.json: replays of 8 I1 campaigns

Jobs (files in ``out/parts6-beyond/runs/``):

* ``i1_pkgfn_tg.jsonl``: I1, pKGFN whose acquisition knows that a set failing its tensile screen yields no downstream
  data (``policies.PKGFN_TG``), seeds 0-11, five years. It asks whether pKGFN's stall on I1 is the acquisition or the
  powder.
* ``i1_pkgfn_runner.jsonl``: the control, I1's pKGFN as run in the grid (the same code) on this runner. The grid ran
  on an AVX-512 machine, this runner has none, and the GP arms' floating point differs between the two (twin/repro.py),
  so the variant's own effect is the variant against this control, seed by seed; the control against the grid is the
  machine's.
* ``e2_ten_years.jsonl``: E2, all four arms, seeds 0-11, ten years (3,652 days). A run longer than five years draws
  its breakdowns past day 1,826 on streams of its own (``engine.DRAW_D``), so it is the five-year campaign until day
  1,826, and it keeps that report (``at_draw_d``): the ten years against it are time's effect alone.
* ``relabel.jsonl`` and ``relabel_before.jsonl``: E2 and I3, every arm, seed 0, five years, on this commit and on
  ``e64cc79`` (before the labels changed; run from a worktree of that commit), to show the labels move nothing.

Every requirement is as in the grid: the design-value rule (mean less one standard deviation), E2's 500 h at 900 C and
200 MPa over three lots with the lot effect, I1's 0.13 wt% oxygen after ten reuses, thread 3's specimen counts and the
matrix at ``2b3bc42``.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6-beyond"
RUNS = OUT / "runs"
ARMS = ("pkgfn", "bofn", "gp", "conventional")
JOBS = {
    "i1_pkgfn_tg.jsonl": dict(parts=("I1-interbody-cage",), arms=("pkgfn_tg",), seeds=range(12), days=1826),
    "i1_pkgfn_runner.jsonl": dict(parts=("I1-interbody-cage",), arms=("pkgfn",), seeds=range(12), days=1826),
    "e2_ten_years.jsonl": dict(parts=("E2-cooled-vane",), arms=ARMS, seeds=range(12), days=3652),
    "relabel.jsonl": dict(parts=("E2-cooled-vane", "I3-patient-specific"), arms=ARMS, seeds=(0,), days=1826),
}


def _grid():
    return {(r["part"], r["arm"], r["seed"]): r for r in map(json.loads, (RUNS / "runs.jsonl").read_text().splitlines())}


def _todo():
    from twin.parts6 import bench
    grid = _grid()
    tag = bench._commit()
    out = []
    for f, j in JOBS.items():
        have = bench.done_keys(RUNS / f)
        for p in j["parts"]:
            for a in j["arms"]:
                for s in j["seeds"]:
                    if (p, a, s, j["days"]) in have:
                        continue
                    g = grid.get((p, "pkgfn" if a == "pkgfn_tg" else a, s))
                    cost = (g["cpu_s"] if g else 100.0) * (j["days"] / 1826.0) ** 2
                    out.append((cost, f, (p, a, s, j["days"], tag, None)))
    out.sort(key=lambda r: -r[0])
    return out


def _one(job):
    from twin.parts6 import bench
    f, args = job
    return f, bench.run_one(args)


def run(workers=4):
    todo = _todo()
    print(f"{len(todo)} runs, {workers} workers", flush=True)
    t0 = time.time()
    fh = {}
    with Pool(workers, maxtasksperchild=4) as pool:
        for i, (f, out) in enumerate(pool.imap_unordered(_one, [(f, a) for _, f, a in todo]), 1):
            if f not in fh:
                fh[f] = open(RUNS / f, "a")
            fh[f].write(json.dumps(out) + "\n")
            fh[f].flush()
            g = out["gates_d"]
            print(f"[{i}/{len(todo)} {time.time() - t0:6.0f}s] {f:22s} {out['part']:16s} {out['arm']:12s} "
                  f"s{out['seed']:<2d} d{out['days']} G3 {g.get('G3')} G4 {g.get('G4')} G5 {g.get('G5')} "
                  f"cpu {out['cpu_s']}s", flush=True)
    for h in fh.values():
        h.close()


def _diag_one(args):
    """Replay one I1 campaign and read its bars sets: the reuse count of each set's powder, its build's oxygen over
    the lot's fresh oxygen, and whether it stopped after its tensile. pKGFN's tensile node reads the lot's fresh
    oxygen (``NetModel.lot_oxy``), while the truth's tensile reads the build's, which rises with every reuse."""
    from twin.parts6 import bench, engine as E, network as N, policies as P, sources as S
    arm, seed = args
    S.apply(None, N.wave_of("I1-interbody-cage"))
    r = E.Run("I1-interbody-cage", arm, seed, 1826)
    pol = P.ARMS[arm](r, seed)
    rep = r.run(pol)
    req = r.part.req
    rows = []
    for b in r.bars:
        m = b["meas"]
        L = r.lots[b["lot"]]
        if L.get("oxy") is None or "o_build" not in m:
            continue
        el_m = (m["el"] - req["tensile_el"][0]) / req["tensile_el"][0]
        rows.append(dict(full=bool(b.get("full")), reuse=int(m.get("reuse", 0)), d_ox=float(m["o_build"] - L["oxy"]),
                         el=float(el_m), ys=float((m["ys"] - req["tensile_ys"][0]) / req["tensile_ys"][0])))
    import numpy as np

    def agg(sel):
        if not sel:
            return None
        return dict(n=len(sel), reuse_mean=round(float(np.mean([x["reuse"] for x in sel])), 2),
                    reuse_median=float(np.median([x["reuse"] for x in sel])),
                    d_ox_mean=round(float(np.mean([x["d_ox"] for x in sel])), 4),
                    el_margin_median=round(float(np.median([x["el"] for x in sel])), 3),
                    fresh_share=round(float(np.mean([x["reuse"] == 0 for x in sel])), 3))
    stopped = [x for x in rows if not x["full"]]
    full = [x for x in rows if x["full"]]
    return dict(arm=arm, seed=seed, g4=rep["gates_d"].get("G4"), d2=rep["gates_d"].get("D2"), stopped=agg(stopped),
                full=agg(full), pick_est=rep.get("pick_est"), pick_true=rep.get("pick_true"),
                tag=bench._commit())


def diag(workers=4):
    """runs/i1_reuse_diag.json: the reuse behind I1's stalled and qualifying seeds, control and variant."""
    jobs = [("pkgfn", s) for s in (3, 6, 8, 5)] + [("pkgfn_tg", s) for s in (2, 6, 8, 5)]
    with Pool(workers) as pool:
        out = list(pool.imap(_diag_one, jobs))
    (RUNS / "i1_reuse_diag.json").write_text(json.dumps(out, indent=1))
    for d in out:
        print(d["arm"], d["seed"], "G4", d["g4"], "stopped", d["stopped"], "full", d["full"], flush=True)


def status():
    from twin.parts6 import bench
    for f, j in JOBS.items():
        n = len(j["parts"]) * len(j["arms"]) * len(j["seeds"])
        print(f"{f:24s} {len(bench.done_keys(RUNS / f))}/{n}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "status", "report", "diag"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        run(a.workers)
    elif a.cmd == "status":
        status()
    elif a.cmd == "diag":
        diag(a.workers)
    else:
        from twin.parts6 import variants_report
        variants_report.main()


if __name__ == "__main__":
    main(sys.argv[1:])
