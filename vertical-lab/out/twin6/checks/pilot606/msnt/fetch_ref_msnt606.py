"""Gather the runs PRs 652 and 656 committed (and the talk's stored runs) into one file for check_repro_msnt606.py.

    git clone --filter=blob:none https://github.com/vertical-cloud-lab/digital-alloy-lab /tmp/dal
    cd /tmp/dal && git fetch origin claude/issue-651-20261225-0644 claude/issue-655-20261225-0902
    python /path/to/fetch_ref_msnt606.py a14314c19af6b5d2d675c6d784e35d03ca1d2d91 \
        b9c08a0cb2cc4e597c4da85353f501b16c6bec5e /tmp/dalres/ref_runs.json

Run it inside the digital-alloy-lab clone (it calls `git ls-tree` and `git show` there). Keeps only each run's
purchase sequence (spend, best tested alloy, action), its stage counts and its wall seconds, so nothing of the
committed runs is copied into this repository. Sources: pr656 = library-reference/results (b9c08a0), pr652 =
rerun-651/results-opt (a14314c, the kinds compared here), stored = results/ (the talk's runs, at b9c08a0).
"""
import json
import subprocess
import sys

PR652, PR656, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PR652_KINDS = ("pkgfn_s", "ei_nofloor_s", "eifn_s", "eifn_reuse_s", "tiered_nofloor_s", "random_s", "ei_s")


def ls(sha, d):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", sha, d], capture_output=True, text=True,
                         check=True).stdout.split()
    return [p for p in out if p.endswith(".json")]


jobs = []
for k in ("k0", "k0.5", "k1"):
    jobs += [("pr656", PR656, k, p) for p in ls(PR656, f"benchmarks/bofn-prelim/library-reference/results/{k}/")]
    jobs += [("pr652", PR652, k, p) for p in ls(PR652, f"benchmarks/bofn-prelim/rerun-651/results-opt/{k}/")
             if p.rsplit("/", 1)[1].startswith(PR652_KINDS)]
    jobs += [("stored", PR656, k, p) for p in ls(PR656, f"benchmarks/bofn-prelim/results/{k}/")]
out = {}
for src, sha, k, p in jobs:
    raw = subprocess.run(["git", "show", f"{sha}:{p}"], capture_output=True, check=True).stdout
    try:
        d = json.loads(raw)
    except ValueError:
        continue
    kind, _, seed = p.rsplit("/", 1)[1][:-5].rpartition("_s")
    out[f"{src}|{k}|{kind}|{seed}"] = {"rows": [[r["spent"], r["best_validated"], r.get("action")] for r in d["rows"]],
                                       "counts": d.get("counts"), "wall_s": d.get("wall_s") or d.get("wall_s_this_process")}
with open(OUT, "w") as f:
    json.dump(out, f)
print(len(out), "runs ->", OUT)
