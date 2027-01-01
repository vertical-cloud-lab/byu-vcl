"""Run (method x kappa x seed) cells of PR 606's MS&T level, one after another in this process, resumably.

    python run_msnt.py --methods random ax_bo --kappas 0 0.5 1 --seeds 0-19 --out ../../results --logs ../../logs

Each cell writes one JSON, results/k<kappa>/<method>_s<seed>.json, atomically when the run ends; a cell whose file
exists is skipped, so a killed job resumes at the next unfinished cell. Each cell's own console output goes to
logs/<method>_k<kappa>_s<seed>.txt (.txt: the repository ignores *.log); this process prints one line per cell. CPU seconds are this process's
(time.process_time, all threads) for the cell alone; run one thread (OMP_NUM_THREADS=1 etc.).

With --process-per-run (the workflow's setting) each cell runs in a child process of its own instead.

The planners are the copied bofn-prelim code (../bofn-prelim, see SOURCES.md) and the new ones in planners_new.py.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import platform
import resource
import sys
import time
import traceback
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRELIM = HERE.parent / "bofn-prelim"
for p in (PRELIM / "rerun-651", PRELIM / "library-reference", PRELIM, HERE):
    sys.path.insert(0, str(p))
os.environ.setdefault("BOFN_NO_REC", "1")  # skip the stored code's paper-protocol recommender, as PRs 652 and 656 did

SOURCE = {"repo": "vertical-cloud-lab/digital-alloy-lab", "pr652_head": "a14314c19af6b5d2d675c6d784e35d03ca1d2d91",
          "pr656_head": "b9c08a0cb2cc4e597c4da85353f501b16c6bec5e", "path": "benchmarks/bofn-prelim"}

# name -> (label, implementation); the order is cheapest first (by this session's timings)
METHODS = {
    "random": ("Uniform random", "stored code, policies.run('random') via library-reference/random_stored.py (PR 656)"),
    "random_feasible": ("Feasible-only random", "new: uniform random among designs the CALPHAD screen passes (planners_new.py)"),
    "researcher": ("Researcher-led (one factor at a time, with the screen)", "new: round 6g's expert rules without time (planners_new.py)"),
    "ax_bo": ("Standard BO (Ax)", "library-reference/ax_standard_bo.py (PR 656), Ax 1.4.0 defaults"),
    "tiered": ("Tiered CALPHAD screening", "library-reference/tiered_lib.py (PR 656), BoTorch"),
    "ei": ("Plain EI", "rerun-651/policies_opt.py kind 'ei_nofloor' (PR 652's optimized search, its output-scale floor removed)"),
    "saasbo": ("SAASBO", "new: BoTorch SaasFullyBayesianSingleTaskGP + NUTS + qLogNEI (planners_new.py)"),
    "eifn": ("BOFN without powder reuse (full pipeline)", "library-reference/bofn_reuse.py (PR 656) with reuse=False"),
    "bofn_reuse": ("BOFN with powder reuse", "library-reference/bofn_reuse.py (PR 656)"),
    "pkgfn_twin": ("pKGFN, hand-written stand-in (not the authors' code)", "rerun-651/policies_opt.py kind 'pkgfn' (PR 652's search)"),
}


def _fn(method):
    """Import lazily so a job only loads what its methods need."""
    if method == "random":
        import random_stored

        return lambda k, s, b, log: random_stored.run(k, s, b, ckpt_dir=None, log=log)
    if method in ("random_feasible", "researcher", "saasbo"):
        import planners_new as PN

        return {"random_feasible": PN.run_random_feasible, "researcher": PN.run_researcher, "saasbo": PN.run_saasbo}[method]
    if method == "ax_bo":
        import ax_standard_bo

        return lambda k, s, b, log: ax_standard_bo.run(k, s, b, ckpt_dir=None, log=log)
    if method == "tiered":
        import tiered_lib

        return lambda k, s, b, log: tiered_lib.run(k, s, b, ckpt_dir=None, log=log)
    if method in ("bofn_reuse", "eifn"):
        import bofn_reuse

        return lambda k, s, b, log: bofn_reuse.run(k, s, b, ckpt_dir=None, log=log, reuse=method == "bofn_reuse")
    if method in ("ei", "pkgfn_twin"):
        import policies_opt

        kind = {"ei": "ei_nofloor", "pkgfn_twin": "pkgfn"}[method]

        def f(k, s, b, log):
            os.environ["OPT_VERBOSE"] = "1"  # pKGFN prints one line per step (into the cell's log)
            res = policies_opt.run(kind, k, s, b, ckpt_dir=None)
            for e in res.get("iters", []):
                log(f"{kind} k{k:g} s{s} it {e.get('it')} {e.get('choice')} ${e.get('spent', 0):7.0f} best {e.get('best_validated', float('nan')):.4f} {e.get('seconds', 0):.1f}s")
            return res

        return f
    raise KeyError(method)


def cpu_model():
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


def parse_seeds(s):
    out = []
    for part in str(s).split(","):
        lo, _, hi = part.partition("-")
        out += list(range(int(lo), int(hi or lo) + 1))
    return out


def run_cell(method, kappa, seed, out_dir: Path, log_dir: Path, budget=100_000.0):
    path = out_dir / f"k{kappa:g}" / f"{method}_s{seed}.json"
    if path.exists():  # finished before (this budget only: a smoke test's short runs never count as done)
        try:
            if abs(float(json.loads(path.read_text()).get("budget", budget)) - budget) < 1e-6:
                return path, None
        except ValueError:
            pass
    log_dir.mkdir(parents=True, exist_ok=True)
    claim = log_dir / f".claim_{method}_k{kappa:g}_s{seed}"  # two processes sharing one list never run the same cell
    try:
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f"{os.getpid()}\n".encode())
        os.close(fd)
    except FileExistsError:
        return path, "claimed"
    try:
        return _run_claimed(method, kappa, seed, path, log_dir, budget)
    finally:
        claim.unlink(missing_ok=True)


def _run_claimed(method, kappa, seed, path, log_dir, budget):
    import torch

    torch.set_num_threads(1)
    fn = _fn(method)
    logp = log_dir / f"{method}_k{kappa:g}_s{seed}.txt"
    with open(logp, "a") as logf:
        def log(msg):
            logf.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
            logf.flush()

        log(f"start {method} kappa={kappa:g} seed={seed} budget={budget:.0f} host_cpu='{cpu_model()}' pid={os.getpid()}")
        c0, w0 = time.process_time(), time.time()
        with contextlib.redirect_stdout(logf), contextlib.redirect_stderr(logf):
            res = fn(kappa, seed, budget, log)
        cpu, wall = time.process_time() - c0, time.time() - w0
        log(f"done {method} kappa={kappa:g} seed={seed}: final best {res['rows'][-1]['best_validated']:.4f} spent ${res['rows'][-1]['spent']:.0f} cpu {cpu:.1f}s wall {wall:.1f}s")
    import common

    res.update({
        "method": method, "label": METHODS[method][0], "implementation": METHODS[method][1], "kappa": kappa, "seed": seed,
        "cpu_s": cpu, "wall_s": wall, "maxrss_mb_process": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
        "host_cpu": cpu_model(), "source": SOURCE,
        "threads_env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "XLA_FLAGS")},
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    })
    res.setdefault("versions", common.versions())
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, default=float))
    tmp.rename(path)
    return path, (cpu, wall)


def _per_process(a):
    """--process-per-run: the same cells, order and stop rule as main's loop, each cell `run_msnt.py` in a child process
    (which inherits this one's limits, e.g. the workflow's `ulimit -v`, as a limit of its own). Exit 1 if any child
    failed, as main does."""
    import subprocess

    cells = ([(m, k, s) for m in a.methods for k in a.kappas for s in parse_seeds(a.seeds)] if a.order == "method-kappa-seed"
             else [(m, k, s) for k in a.kappas for m in a.methods for s in parse_seeds(a.seeds)])
    t_start, n_fail = time.time(), 0
    for m, k, s in cells:
        if a.stop_after_s is not None and time.time() - t_start > a.stop_after_s:
            print(f"{time.strftime('%H:%M:%S')} stop: --stop-after-s {a.stop_after_s:.0f} reached; later cells left for a resume", flush=True)
            break
        cmd = [sys.executable, str(Path(__file__).resolve()), "--methods", m, "--kappas", f"{k:g}", "--seeds", str(s),
               "--budget", repr(a.budget), "--out", a.out, "--logs", a.logs]
        rc = subprocess.run(cmd).returncode
        if rc != 0:
            n_fail += 1
            print(f"{time.strftime('%H:%M:%S')} FAIL {m} k{k:g} s{s}: its process exited {rc}", flush=True)
    return 1 if n_fail else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--methods", nargs="+", required=True, choices=list(METHODS))
    ap.add_argument("--kappas", nargs="+", type=float, default=[0.0, 0.5, 1.0])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--budget", type=float, default=100_000.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--logs", required=True)
    ap.add_argument("--order", choices=["method-kappa-seed", "kappa-method-seed"], default="method-kappa-seed",
                    help="method-kappa-seed finishes all seeds of a method and kappa before the next")
    ap.add_argument("--stop-after-s", type=float, default=None, help="start no new cell after this many seconds")
    ap.add_argument("--process-per-run", action="store_true",
                    help="run each cell in a child process of its own (ci/msnt606.yml does): SAASBO's address space "
                         "grows from run to run in one process, and its second and third runs in one process ran out "
                         "of memory under a 6 GB cap (2026-12-31); a fresh process starts each run from the same "
                         "memory as a single run (peak 4.5-5.2 GB)")
    a = ap.parse_args(argv)
    if a.process_per_run:
        return _per_process(a)
    warnings.filterwarnings("ignore")
    import logging

    # import the libraries before any cell redirects stdout/stderr, so their log handlers keep this process's
    # stderr (a handler made inside a cell would hold that cell's closed log file)
    import common

    common.versions()
    logging.getLogger("ax").setLevel(logging.WARNING)
    out_dir, log_dir = Path(a.out), Path(a.logs)
    if a.order == "method-kappa-seed":
        cells = [(m, k, s) for m in a.methods for k in a.kappas for s in parse_seeds(a.seeds)]
    else:
        cells = [(m, k, s) for k in a.kappas for m in a.methods for s in parse_seeds(a.seeds)]
    t_start = time.time()
    n_fail = 0
    for m, k, s in cells:
        if a.stop_after_s is not None and time.time() - t_start > a.stop_after_s:
            print(f"{time.strftime('%H:%M:%S')} stop: --stop-after-s {a.stop_after_s:.0f} reached; later cells left for a resume", flush=True)
            break
        try:
            path, t = run_cell(m, k, s, out_dir, log_dir, a.budget)
        except Exception:
            n_fail += 1
            print(f"{time.strftime('%H:%M:%S')} FAIL {m} k{k:g} s{s}\n{traceback.format_exc()}", flush=True)
            with open(log_dir / f"{m}_k{k:g}_s{s}.txt", "a") as f:
                f.write(traceback.format_exc())
            continue
        if t is None:
            print(f"{time.strftime('%H:%M:%S')} skip {path} (exists)", flush=True)
        elif t == "claimed":
            print(f"{time.strftime('%H:%M:%S')} skip {path} (another process is running it)", flush=True)
        else:
            print(f"{time.strftime('%H:%M:%S')} done {path} cpu {t[0]:.1f}s wall {t[1]:.1f}s", flush=True)
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
