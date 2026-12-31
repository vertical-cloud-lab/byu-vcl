"""PR 606's MS&T level: the workflow's job list, a job's spec, the status of a results directory, and collection.

    cd vertical-lab
    python out/twin6/checks/pilot606/msnt/jobs_msnt606.py list [--methods a,b] [--kappas 0,0.5,1] [--seeds 0-19]
                                                               [--only NAME,...] [--results DIR]     # JSON matrix
    python out/twin6/checks/pilot606/msnt/jobs_msnt606.py table [--results DIR]                     # markdown
    python out/twin6/checks/pilot606/msnt/jobs_msnt606.py spec NAME [--seeds 0-19]   # METHOD KAPPA SEEDS MEM_KB STOP_AFTER_S
    python out/twin6/checks/pilot606/msnt/jobs_msnt606.py status DIR       # JSON: per cell, done or missing
    python out/twin6/checks/pilot606/msnt/jobs_msnt606.py collect DIR OUT.json   # one compact record per finished cell

A job is one method at one kappa over a chunk of seeds, run one after another in one single-threaded process
(``src/msnt606/run_msnt.py``), each run's JSON written when it ends, so a job that is stopped loses at most the run in
progress. The chunk is as many seeds as fit in ``JOB_CPU_H`` CPU-hours at ``SAFETY`` times the per-run CPU measured
on this session's runner (``RUN_CPU_S``), so every job ends well inside a hosted job's 6 hours. A run whose JSON
already exists (committed from this session, or restored from an earlier dispatch) is skipped, and ``list
--results`` leaves out jobs with nothing left to do. Everything is simulated.

The authors' pKGFN (``pkgfn_authors.py``, PR 656) is not on the list: it needs its own Python 3.9 environment and
14-44 CPU-hours a run with its cut-down search (about 850-2,700 CPU-hours for 60 runs), which is ORC's scale, not a
hosted runner's.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
METHODS = ("random", "random_feasible", "researcher", "ax_bo", "tiered", "ei", "saasbo", "eifn", "bofn_reuse", "pkgfn_twin")
KAPPAS = (0.0, 0.5, 1.0)
SEEDS = tuple(range(20))
JOB_CPU_H = 4.0   # a job's planned CPU-hours: a hosted job has 6 h, less set-up, upload and a margin
SAFETY = 1.5      # hosted runners' CPUs vary (round 6 saw seven models); plan for runs 1.5 times this session's
# CPU seconds of one run (mean over the seeds measured here; see msnt606.md, "CPU per run"). Measured on this session's
# runner (AMD EPYC 7763, one thread, sharing 4 vCPUs with three other workers, so likely a little high). Where a
# method was not timed at a kappa here, the estimate says what it is from (`est`).
RUN_CPU_S = {
    "random": {0.0: 12, 0.5: 12, 1.0: 12},              # 60 runs: 11.6, 12.1, 12.2
    "random_feasible": {0.0: 1, 0.5: 1, 1.0: 1},       # 60 runs: 0.1 each
    "researcher": {0.0: 1, 0.5: 1, 1.0: 1},            # 60 runs: under 0.1 each
    "ax_bo": {0.0: 26, 0.5: 25, 1.0: 23},              # 60 runs: 25.7, 25.0, 22.7 (all done here)
    "tiered": {0.0: 115, 0.5: 114, 1.0: 107},          # seed 0 at each kappa
    "ei": {0.0: 21, 0.5: 23, 1.0: 23},                 # seed 0 at kappa = 0 and 0.5; 11 runs at kappa = 1
    "saasbo": {0.0: 478, 0.5: 453, 1.0: 463},          # seed 0 at each kappa
    "eifn": {0.0: 85, 0.5: 91, 1.0: 96},               # seed 0 at each kappa
    "bofn_reuse": {0.0: 854, 0.5: 854, 1.0: 854},      # seed 0 at kappa = 1 (est at 0 and 0.5: same; PR 656's wall medians are 765, 799, 785 s)
    "pkgfn_twin": {0.0: 1175, 0.5: 1958, 1.0: 1958},   # seed 0 at kappa = 1; est at 0: x 0.60, PR 652's kappa 0/1 ratio of wall medians (2,063/3,438 s); est at 0.5: as kappa = 1
}
# address-space cap of a job's process (ulimit -v, kB). SAASBO's JAX reserves about 4.4 GB of address space while
# its resident peak is about 1.9 GB, and a 4 GB cap segfaults it at its second NUTS fit (this session)
MEM_KB = {"saasbo": 8_000_000}
MEM_KB_DEFAULT = 4_000_000
JOB_HOURS = 5.0   # no new run starts after JOB_HOURS less SAFETY times one run's CPU time


def parse_seeds(s):
    out = []
    for part in str(s).split(","):
        if part.strip():
            lo, _, hi = part.partition("-")
            out += list(range(int(lo), int(hi or lo) + 1))
    return out


def fmt_seeds(seeds):
    seeds = sorted(seeds)
    return f"{seeds[0]}-{seeds[-1]}" if seeds == list(range(seeds[0], seeds[-1] + 1)) else ",".join(map(str, seeds))


def chunk(method, kappa):
    per = SAFETY * RUN_CPU_S[method][kappa]
    return max(1, min(len(SEEDS), int(JOB_CPU_H * 3600 // per)))


def all_jobs(methods=METHODS, kappas=KAPPAS, seeds=SEEDS):
    """Job name -> (method, kappa, seeds). The chunks depend only on the constants above, so a name always means the
    same seeds (resuming restores by artifact pattern anyway, so a changed chunking only renames jobs)."""
    out = {}
    for m in methods:
        for k in kappas:
            n = chunk(m, k)
            for i in range(0, len(SEEDS), n):
                part = [s for s in SEEDS[i:i + n] if s in seeds]
                if part:
                    out[f"{m}_k{k:g}_s{fmt_seeds(SEEDS[i:i + n])}"] = (m, k, part)
    return out


def done(results: Path, m, k, s, budget=100_000.0):
    """A finished run at the benchmark's budget (a smoke test's shorter runs don't count)."""
    p = results / f"k{k:g}" / f"{m}_s{s}.json"
    if not p.exists():
        return False
    try:
        return abs(float(json.loads(p.read_text()).get("budget", budget)) - budget) < 1e-6
    except ValueError:
        return False


def todo(name, spec, results: Path | None):
    m, k, seeds = spec
    return [s for s in seeds if results is None or not done(results, m, k, s)]


def cpu_h(m, k, n):
    return n * RUN_CPU_S[m][k] / 3600


def cmd_list(argv):
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", default=",".join(METHODS))
    ap.add_argument("--kappas", default=",".join(f"{k:g}" for k in KAPPAS))
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--only", default="")
    ap.add_argument("--results", default=None)
    a = ap.parse_args(argv)
    methods = [m for m in a.methods.split(",") if m]
    bad = [m for m in methods if m not in METHODS]
    if bad:
        raise SystemExit(f"unknown methods {bad}; known: {METHODS}")
    kappas = [float(k) for k in a.kappas.split(",") if k]
    jobs = all_jobs(methods, kappas, parse_seeds(a.seeds))
    if a.only:
        jobs = {n: v for n, v in jobs.items() if n in set(a.only.split(","))}
    res = Path(a.results) if a.results else None
    names = [n for n, v in jobs.items() if todo(n, v, res)]
    print(json.dumps(names))


def cmd_table(argv):
    res = Path(argv[argv.index("--results") + 1]) if "--results" in argv else RESULTS
    jobs = all_jobs()
    print("| Job | Method | kappa | Seeds | Runs left | Expected CPU-h (left) | Plan CPU-h with the safety factor |")
    print("|---|---|---|---|---|---|---|")
    tot = tot_safe = 0.0
    n_jobs = 0
    for n, (m, k, seeds) in jobs.items():
        left = todo(n, (m, k, seeds), res)
        if not left:
            continue
        n_jobs += 1
        h = cpu_h(m, k, len(left))
        tot += h
        tot_safe += SAFETY * h
        print(f"| `{n}` | {m} | {k:g} | {fmt_seeds(seeds)} | {len(left)} | {h:.2f} | {SAFETY * h:.2f} |")
    print(f"| **total** | | | | | **{tot:.1f}** | {tot_safe:.1f} |")
    print(f"\n{n_jobs} jobs.")


def cmd_spec(argv):
    """A job's method, kappa, seeds (its chunk, less any seed the dispatch's `seeds` input leaves out), memory cap
    and the seconds after which it starts no new run."""
    name = argv[0]
    m, k, seeds = all_jobs()[name]
    if "--seeds" in argv and argv[argv.index("--seeds") + 1].strip():
        keep = set(parse_seeds(argv[argv.index("--seeds") + 1]))
        seeds = [s for s in seeds if s in keep] or seeds
    stop = max(600, int(JOB_HOURS * 3600 - SAFETY * RUN_CPU_S[m][k]))
    print(m, f"{k:g}", fmt_seeds(seeds), MEM_KB.get(m, MEM_KB_DEFAULT), stop)


def cmd_status(argv):
    res = Path(argv[0])
    out = {}
    for n, (m, k, seeds) in all_jobs().items():
        for s in seeds:
            out[f"{m}_k{k:g}_s{s}"] = {"job": n, "status": "done" if done(res, m, k, s) else "missing"}
    print(json.dumps(out, indent=1))


def cmd_collect(argv):
    res, outp = Path(argv[0]), Path(argv[1])
    recs = []
    for p in sorted(res.glob("k*/*.json")):
        try:
            d = json.loads(p.read_text())
        except ValueError:
            continue
        recs.append({
            "method": d.get("method"), "kappa": d.get("kappa"), "seed": d.get("seed"), "cpu_s": d.get("cpu_s"),
            "wall_s": d.get("wall_s"), "host_cpu": d.get("host_cpu"), "counts": d.get("counts"),
            "curve": [[r["spent"], r["best_validated"], r.get("action")] for r in d["rows"]],
        })
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(recs))
    print(f"{len(recs)} runs -> {outp}")


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    {"list": cmd_list, "table": cmd_table, "spec": cmd_spec, "status": cmd_status, "collect": cmd_collect}[cmd](rest)
