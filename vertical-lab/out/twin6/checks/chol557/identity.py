"""Issue 557: the engine with the retry (this tree) against round 6g's (commit dbcb303, twin tree 8a547b5, the tree the
ORC plans run) on short SAASBO and GP-BO runs that never need a retry: the row (less what the GP check leaves out of
it, ``gpcheck6.NOT_IN_ROW``: timing, provenance and the paths of its outputs), the event log, the GP state and every
SAAS timing row's deterministic fields (each NUTS chain's step size, leapfrog steps, acceptance, divergences, tree
depths; each acquisition's n) must be the same, bit for bit. Each top-level key of the row is hashed too, so a
difference is named.

    python out/twin6/checks/chol557/identity.py [--days D] [RUN ...]    # from vertical-lab; writes identity.json

Each run goes in a fresh interpreter under the pin (TWIN_PIN=portable, PYTHONHASHSEED=0), JAX on the CPU with
XLA_FLAGS=--xla_cpu_max_isa=AVX2 (on an AVX-512 machine that gives ORC's EPYC 7763 draws: checks/chol557/README.md).
Round 6g's engine runs from a git worktree under /tmp. Everything is simulated."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]                      # vertical-lab
OLD = "dbcb3030b6e0d7343df75e4378e35dcf864137ee"
RUNS = {"vertical_saasbo_s0": ("vertical", "parallel", "saasbo", 0),
        "conventional_saasbo_s0": ("conventional", "external", "saasbo", 0),
        "vertical_gpbo_s0": ("vertical", "parallel", "gpbo", 0)}

CHILD = r'''
import hashlib, json, os, sys
import twin
from twin import bench6 as B6, gpcheck6 as G6
from twin.opt import saas6
lab, plan, pol, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
cfg = B6._cfg(lab, plan, pol, "generous", seed, r6c=True)
out, tw = B6.simulate(cfg)
full = json.loads(json.dumps(B6.B2._jsonable(out)))
row = {k: v for k, v in full.items() if k not in G6.NOT_IN_ROW}
log = json.dumps(B6.event_log(tw, cfg)).encode()
sha = lambda b: hashlib.sha256(b).hexdigest()
keep = ("event", "campaign", "sim_day", "n", "n_rows", "d", "acq")
nz = ("step_size", "leapfrog", "accept_prob", "divergences", "tree_depth", "n_eff_min", "r_hat_max", "kept")
rows = []
if saas6.REC.path is not None and saas6.REC.path.exists():
    for l in saas6.REC.path.read_text().splitlines():
        r = json.loads(l)
        x = {k: r.get(k) for k in keep}
        if r.get("nuts"):
            x["nuts"] = {k: r["nuts"].get(k) for k in nz}
        rows.append(x)
camp = {k: dict(n_demonstrated=c["n_demonstrated"], best_new=c["best_new"]) for k, c in out["campaigns"].items()}
keys = {k: sha(json.dumps(v, sort_keys=True).encode()) for k, v in full.items()}
print(json.dumps(dict(row=sha(json.dumps(row, sort_keys=True).encode()), log=sha(log), keys=keys,
                      not_in_row=list(G6.NOT_IN_ROW),
                      gp=sha(json.dumps(G6.gp_state(tw), sort_keys=True).encode()),
                      saas_rows=sha(json.dumps(rows, sort_keys=True).encode()), n_saas_rows=len(rows),
                      nuts_fits=sum(1 for r in rows if r["event"] == "nuts_fit"),
                      acq=sum(1 for r in rows if r["event"] == "acq_opt"), campaigns=camp,
                      retries={k: c.get("chol_retries") for k, c in (row.get("r6", {}).get("r6c", {}).get("r6f", {})
                                                                      .get("campaigns", {}) or {}).items()
                               if c.get("chol_retries")})))
'''


def child(tree: Path, run: tuple, days: int, out: Path) -> dict:
    env = dict(os.environ, TWIN_PIN="portable", PYTHONHASHSEED="0", JAX_PLATFORMS="cpu", TWIN6_DAYS=str(days),
               XLA_FLAGS="--xla_cpu_max_isa=AVX2", PYTHONPATH=str(tree), TWIN6_OUT=str(out / "twin6"),
               TWIN_SAAS_OUT=str(out / "saas"))
    t0 = time.time()
    p = subprocess.run([sys.executable, "-c", CHILD, *map(str, run)], cwd=tree, env=env, capture_output=True,
                       text=True)
    if p.returncode:
        raise SystemExit(f"{tree}: {run}: {p.stderr[-3000:]}")
    r = json.loads(p.stdout.strip().splitlines()[-1])
    r["seconds"] = round(time.time() - t0, 1)
    return r


def main(argv):
    days = 200
    if "--days" in argv:
        i = argv.index("--days")
        days = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    names = argv or list(RUNS)
    wt = Path("/tmp/twin_r6g_dbcb303")
    if not wt.exists():
        subprocess.run(["git", "worktree", "add", "-q", "--detach", str(wt), OLD], cwd=VL, check=True)
    new_tree = subprocess.run(["git", "rev-parse", "HEAD:vertical-lab/twin"], cwd=VL, capture_output=True,
                              text=True).stdout.strip()
    dirty = subprocess.run(["git", "status", "--porcelain", "--", "twin"], cwd=VL, capture_output=True,
                           text=True).stdout.strip()
    res = dict(what="issue 557's engine (the retry) against round 6g's on short runs that need no retry",
               old=dict(commit=OLD, twin_tree="8a547b595f9508f937ffcf9c49fd9e0c0df64ddc"),
               new=dict(twin_tree=new_tree, twin_dirty=bool(dirty)), days=days, runs={})
    ok = True
    for name in names:
        run = RUNS[name]
        a = child(wt / "vertical-lab", run, days, Path(f"/tmp/chol557_identity/old/{name}"))
        b = child(VL, run, days, Path(f"/tmp/chol557_identity/new/{name}"))
        same = {k: a[k] == b[k] for k in ("row", "log", "gp", "saas_rows")}
        differ = sorted(k for k in set(a["keys"]) | set(b["keys"]) if a["keys"].get(k) != b["keys"].get(k))
        ok = ok and all(same.values()) and not b["retries"]
        res["runs"][name] = dict(same=same, row_keys_that_differ=differ, old=a, new=b)
        print(name, same, "row keys that differ:", differ, "nuts fits", b["nuts_fits"], "acquisitions", b["acq"], "seconds", a["seconds"], b["seconds"],
              flush=True)
    res["ok"] = ok
    (HERE / "identity.json").write_text(json.dumps(res, indent=1) + "\n")
    print("identity:", "the same" if ok else "DIFFERENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
