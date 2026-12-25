"""PR 606's pilot: the job list, its status and the collection of finished jobs.

    cd vertical-lab
    python out/twin6/checks/pilot606/jobs606.py list [--arms a,b,...] [--seeds 0-7] [--only NAME,...]   # JSON matrix
    python out/twin6/checks/pilot606/jobs606.py table                                                   # markdown
    python out/twin6/checks/pilot606/jobs606.py status DIR                 # what each run directory holds
    python out/twin6/checks/pilot606/jobs606.py collect DIR OUT.json       # one record per finished run

**The pilot** (one simulated year, both labs, 8 paired seeds, round 8's engine with every switch on; Sterling's step 6
in PR 606): in both labs ``gpbo7``, ``gpbo7_score`` and ``gpbo7_ei`` (step 2's variants), ``bofn7``,
``random_filtered`` (filtered random search) and ``random_uniform`` (uniform random search); ``saasbo7`` in the
conventional lab only; ``gpbo7_cal`` (step 3's fix) only if it earns a place (``--arms`` adds it). One run a job
(``pilot606.py``). ``CPU_H`` is each job's measured or projected CPU-hours for the year on this runner's CPUs (see the
README: what each number rests on). Everything is simulated.
"""
import json
import lzma
import pickle
import sys
from pathlib import Path

sys.path.insert(0, ".")                  # rows unpickle against twin/ (run from vertical-lab)

LABS = ("vertical", "conventional")
ARMS = ("gpbo7", "gpbo7_score", "gpbo7_ei", "bofn7", "random_filtered", "random_uniform")
CONV_ONLY = ("saasbo7",)
SEEDS = tuple(range(8))
DAYS = 365
# CPU-hours for one simulated year of one run (engine, HPC stream, planner, hooks), measured on GitHub-hosted-class
# 4-vCPU runners, one thread a run; filled from the README's cost table (measured where a run exists, else projected
# and marked so there)
CPU_H = {
    ("vertical", "gpbo7"): 1.84, ("vertical", "gpbo7_score"): None, ("vertical", "gpbo7_ei"): None,
    ("vertical", "gpbo7_cal"): None, ("vertical", "bofn7"): None, ("vertical", "random_filtered"): 0.55,
    ("vertical", "random_uniform"): 0.24,
    ("conventional", "gpbo7"): 0.40, ("conventional", "gpbo7_score"): None, ("conventional", "gpbo7_ei"): None,
    ("conventional", "gpbo7_cal"): None, ("conventional", "bofn7"): None, ("conventional", "random_filtered"): 0.27,
    ("conventional", "random_uniform"): 0.20, ("conventional", "saasbo7"): None,
}


def jobs(arms=ARMS + CONV_ONLY, seeds=SEEDS):
    """The jobs for these planners and seeds, in both labs; a planner in ``CONV_ONLY`` in the conventional lab only."""
    out = []
    for lab in LABS:
        for pol in arms:
            if pol in CONV_ONLY and lab != "conventional":
                continue
            for s in seeds:
                out.append(dict(name=f"{lab}_{pol}_s{s}", lab=lab, policy=pol, seed=int(s), days=DAYS))
    return out


def _seeds(x):
    if "-" in x:
        a, b = x.split("-")
        return tuple(range(int(a), int(b) + 1))
    return tuple(int(s) for s in x.split(","))


def _args(argv):
    kv = {}
    it = iter(argv)
    for x in it:
        if x.startswith("--"):
            kv[x[2:]] = next(it)
    return kv


def status(d: Path) -> dict:
    """Each run directory's state: done (a row), stopped (a checkpoint and the day it reached), or nothing yet."""
    out = {}
    for sub in sorted(p for p in Path(d).iterdir() if p.is_dir()):
        st = sub / f"{sub.name}.status.json"
        if (sub / f"{sub.name}.row.pkl.xz").exists():
            out[sub.name] = dict(status="done")
        elif st.exists():
            out[sub.name] = json.loads(st.read_text())
        else:
            out[sub.name] = dict(status="none")
    return out


def collect(d: Path) -> list:
    """One record per finished run: each campaign's best true utility, alloys tested, both recommendation rules at
    every date (with true utilities), the confirmations and what became of them, and the CPU."""
    recs = []
    for sub in sorted(p for p in Path(d).iterdir() if p.is_dir()):
        row_p, rec_p = sub / f"{sub.name}.row.pkl.xz", sub / f"{sub.name}.rec.json"
        if not row_p.exists():
            continue
        rec = json.loads(rec_p.read_text()) if rec_p.exists() else {}
        try:                                       # the row unpickles with the run's own environment (torch included)
            with lzma.open(row_p, "rb") as fh:
                row = pickle.load(fh)
        except Exception as e:                     # noqa: BLE001  (record what the JSON files hold, and why)
            row = dict(cfg=rec.get("cfg"), timing=None, unpickle_error=repr(e),
                       campaigns={k: {} for x in rec.get("rec") or [] for k in x})
        r = dict(name=sub.name, cfg=row.get("cfg"), timing=row.get("timing"), campaigns={})
        if row.get("unpickle_error"):
            r["unpickle_error"] = row["unpickle_error"]
        for k, c in row["campaigns"].items():
            r["campaigns"][k] = dict(best_new=c.get("best_new"), n_new_alloys=c.get("n_new_alloys"),
                                     rec=[x.get(k) for x in rec.get("rec") or []],
                                     confirm=[x for x in rec.get("confirm") or [] if x.get("campaign") == k],
                                     outcome=(rec.get("outcome") or {}).get(k))
        r["cpu_run_s"], r["cpu_hook_s"] = rec.get("cpu_run_s"), rec.get("cpu_hook_s")
        recs.append(r)
    return recs


def main(argv):
    cmd = argv[0]
    kv = _args(argv[1:])
    arms = tuple(kv["arms"].split(",")) if kv.get("arms") else ARMS + CONV_ONLY
    seeds = _seeds(kv["seeds"]) if kv.get("seeds") else SEEDS
    J = jobs(arms, seeds)
    if kv.get("only"):
        keep = set(kv["only"].split(","))
        J = [j for j in J if j["name"] in keep]
    if cmd == "list":
        print(json.dumps([j["name"] for j in J]))
    elif cmd == "table":
        print("| Job | Lab | Planner | Seed | CPU-h (year 1) |\n|---|---|---|---|---|")
        for j in J:
            h = CPU_H.get((j["lab"], j["policy"]))
            print(f"| `{j['name']}` | {j['lab']} | `{j['policy']}` | {j['seed']} | {h if h is not None else '?'} |")
    elif cmd == "status":
        print(json.dumps(status(Path(argv[1])), indent=1))
    elif cmd == "collect":
        Path(argv[2]).write_text(json.dumps(collect(Path(argv[1])), indent=1, default=str))
        print("collected", argv[2])
    elif cmd == "spec":                                    # one job's arguments: LAB POLICY SEED DAYS
        name = argv[1]
        lab, rest = name.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        print(lab, pol, int(s), DAYS)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
