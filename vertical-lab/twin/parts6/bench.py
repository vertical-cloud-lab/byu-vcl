"""The grid: six parts x four arms x seeds, the full horizon, no stopping rule; at most three workers.

    python -m twin.parts6.bench run [--days 1826] [--seeds 12] [--workers 3]     # out/parts6/runs/runs.jsonl
    python -m twin.parts6.bench run --parts P3-fuelnozzle --file p3.jsonl [--src DIR]   # one part, another file
    python -m twin.parts6.bench status

Each run is one JSON line (``engine.Run.report`` plus the CPU seconds, the commit and the sources used). A run that is
already in the file is not run again, so the command can be repeated after an interruption. ``--src`` reads thread 1's
and thread 3's copies from another directory than ``out/parts6/sources`` (``out/parts6/before-394e5fa/sources`` for the
control of the P3 rerun: the old matrix on the new runner).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
RUNS = OUT / "runs"
OUT_X = HERE.parents[1] / "out" / "parts6-beyond"      # the next wave (issue 588): --wave beyond
ARMS = ("pkgfn", "bofn", "gp", "conventional", "random", "sobol", "random_conv")   # the grid's arms, random search
# in both labs among them (issue 592); ``--arms pkgfn_tg`` runs issue 588's variant
DAYS = 1826            # round 6c's grid horizon: five years (twin/bench6.py DAYS6C)


def _commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=HERE).stdout.strip()
    except Exception:
        return None


def run_one(args):
    part, arm, seed, days, tag = args[:5]
    src = args[5] if len(args) > 5 else None
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from twin.parts6 import engine as E, network as N, policies as P, sources as S
    t0 = time.process_time()
    w0 = time.time()
    srcs = S.apply(src, N.wave_of(part))
    r = E.Run(part, arm, seed, days)
    pol = P.ARMS[arm](r, seed)
    out = r.run(pol)
    if getattr(pol, "stats", None) and r.beyond:      # pKGFN's stop rule and its variant's gate, counted (issue 588)
        out["policy_stats"] = dict(pol.stats)
    out.update(cpu_s=round(time.process_time() - t0, 2), wall_s=round(time.time() - w0, 2), tag=tag,
               sources=srcs)
    return out


def done_keys(path):
    keys = set()
    if path.exists():
        for line in path.read_text().splitlines():
            try:
                d = json.loads(line)
                keys.add((d["part"], d["arm"], d["seed"], d["days"]))
            except Exception:
                pass
    return keys


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "status"))
    ap.add_argument("--days", type=int, default=DAYS)
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--parts", default="")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--file", default="runs.jsonl")
    ap.add_argument("--src", default="", help="directory of thread 1's and thread 3's copies (default out/parts6/sources)")
    ap.add_argument("--wave", default="aerospace", choices=("aerospace", "beyond"),
                    help="#568's six (out/parts6) or the next wave's six outside aerospace (out/parts6-beyond)")
    a = ap.parse_args(argv)
    src = str(Path(a.src).resolve()) if a.src else None
    from twin.parts6 import network as N
    parts = [p for p in (a.parts.split(",") if a.parts else N.wave_parts(a.wave))]
    arms = a.arms.split(",")
    runs = RUNS if a.wave == "aerospace" else OUT_X / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    path = runs / a.file
    have = done_keys(path)
    todo = [(p, arm, s, a.days, _commit(), src) for s in range(a.seeds) for arm in arms for p in parts
            if (p, arm, s, a.days) not in have]
    if a.cmd == "status":
        print(f"{len(have)} done in {path.name}, {len(todo)} to run")
        return
    print(f"{len(todo)} runs, {a.workers} workers -> {path}", flush=True)
    t0 = time.time()
    with Pool(a.workers, maxtasksperchild=8) as pool, open(path, "a") as f:
        for i, out in enumerate(pool.imap_unordered(run_one, todo), 1):
            f.write(json.dumps(out) + "\n")
            f.flush()
            g = out["gates_d"]
            print(f"[{i}/{len(todo)} {time.time() - t0:6.0f}s] {out['part']:16s} {out['arm']:12s} s{out['seed']:<2d} "
                  + " ".join(f"{k} {v}" for k, v in g.items()) + f"  cpu {out['cpu_s']}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
