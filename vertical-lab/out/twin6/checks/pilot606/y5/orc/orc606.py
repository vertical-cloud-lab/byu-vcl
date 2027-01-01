"""PR 606, five years: the ORC package's helper (standard library and the job list only). Run from vertical-lab.
Everything the runs simulate is simulated.

    python orc606.py runs [--fit-max gate|1000|0] [--exact saasbo7] [--only NAME,...] [--threads threads.json]
                          [--runs-dir DIR] [--mem mem.json] [--prune-hold 1]   # mem.json: {"mem_gb": {"gpbo7_cal": 160}}
    python orc606.py timing-tasks                                   # the timing test's TASKS_FILE lines
    python orc606.py decide TIMING_DIR [--cores C] [--out threads.json]   # threads a method, from the timing test
    python orc606.py status RUNS_DIR [--fit-max ...]                # markdown: each run's state, day, links, CPU model
    python orc606.py pkgfn-tasks [--seeds 0-19] [--kappas 0,0.5,1]  # the authors' pKGFN TASKS_FILE lines

**The runs** (``runs``): ``stage2/jobs_s2.py orc`` (the automated lab's eight model-based planners, seeds 2-31, and
screened ``gpbo7`` seeds 2-15, from day 0) and the first wave's tail (seeds 0 and 1 of the same, which reach the gate
on hosted runners and carry on here from their gate checkpoint, imported by ``orc606.sh import``), and any other hosted
run that stopped for memory (pilot606 ``mem_stop``, 2027-01-01, y5/mem/mem_y5.md) and was imported the same way: with
``--runs-dir``, every run directory ``import`` marked (``.tail``) is a tail too. Each with its spec
(``LAB POLICY SEED 1826 OPTS``, the same names and options as a hosted run, so a seed's runs pair across methods),
threads, address-space cap, and Slurm memory. The gate (``--fit-max``, as the hosted dispatch's ``fit_max``):
``gate`` until approx1 has been read, then ``1000`` or ``0`` for every run.

**Threads** (``decide``): each method's threads come from the timing test, by the rule written before it runs
(README.md section 5): the thread count T in {1, 4, 8, 16} that makes the whole ORC campaign end soonest with C
cores at once, using each method's measured speedup S(T) on its real decisions (the ``segment`` tasks), and among the
choices within 10% of that end, the one with the fewest core-hours; the same T for every run and link of a method.
Until then ``THREADS_DEFAULT``.

**Pruning at full size** (``decide``, 2027-01-01): the timing test's ``prunecmp`` tasks compare prune606 with BoTorch's
dense ``prune_inferior_points`` at 2,500 and 4,500 rows for ``gpbo7_cal`` and ``saasbo7`` (every pruning of one pick).
``decide`` writes the verdict to ``threads.json`` (``prune``): ``"1"`` when every pruning was checked and none kept other
points, ``"0"`` when any did, and then every fully Bayesian run here gets ``prune=0`` (BoTorch's own pruning), and
``"undecided"`` when a record is missing or a check failed or was skipped. ``submit`` (``--prune-hold 1``) holds the
fully Bayesian runs until the verdict is ``"1"`` or ``"0"``; a person may write either into ``threads.json`` after reading
the records. ``prune`` is pinned (pilot606 ``PIN_KEYS``), so under ``"0"`` the first wave's four fully Bayesian tails,
which ran to the gate with prune606, are refused by their pins and held: restart them from day 0, or carry them on with
``P606_REPIN=1`` (recorded in the pin; prune606 matched BoTorch's pruning wherever that fitted in memory, up to about
1,400 rows, so the runs to the gate are the same either way to floating point).

**Exact methods** (``--exact``, 2027-01-01): methods kept at ``fit_max=0`` beside ``--fit-max 1000``, as the hosted
dispatch's ``exact=`` (stage2/jobs_s2.py ``FIT_EXACT``): ``saasbo7`` if its own 32 pairs in approx1 do not pass.

**Memory** (``MEM_GB``, the address-space cap a run, Slurm's memory 4 GB more; raised 2027-01-01 to 256 GB for
``saasbo7``, 128 GB for ``gpbo7_cal`` and 64 GB for the MAP lists on BoTorch's own path, y5/mem/mem_y5.md; runs whose
Slurm memory reaches ``BIGMEM_GB`` go to ``BIGMEM_PARTITION``/``BIGMEM_CONSTRAINT`` if set, orc606.sh): ``--mem mem.json`` (``$Y5/mem.json``,
read by ``orc606.sh submit`` when present) raises a method's cap without a new commit, as ``threads.json`` sets its
threads: from the timing test's ``prof`` tasks, which record each stage's memory at 1,500, 2,500 and 4,500 rows
(y5/prof/prof5y.py), or for a run held after stopping for memory at its cap (pilot606 ``mem_stop``; y5/mem/mem_y5.md).
"""
from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
sys.path.insert(0, str(PILOT / "stage2"))

MODEL_BASED = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
THREADS_DEFAULT = {"gpbo7": 8, "gpbo7_score": 8, "gpbo7_ei": 8, "gpbo7_cal": 16, "saasbo7": 16, "bofn7": 16,
                   "bofn7_noreuse": 16, "pkgfn3_ga": 16}
# 2027-01-01 (Sterling: SAASBO gets as much RAM as it needs; y5/mem/mem_y5.md): saasbo7 256 GB, gpbo7_cal 128 GB, the MAP
# lists on BoTorch's own path (fast_map=0) 64 GB, gpbo7_ei (qLogEI, no baseline) 32 GB; as stage2/jobs_s2.py ORC_MEM_GB
MEM_GB = {"gpbo7": 64, "gpbo7_score": 64, "gpbo7_ei": 32, "gpbo7_cal": 128, "saasbo7": 256, "bofn7": 16,
          "bofn7_noreuse": 16, "pkgfn3_ga": 16}
LINK_H = 70.0           # pilot606's hours a link; Slurm's --time is LINK_H + 2 h (README.md section 3)
MAX_FAILS = 3


def _kv(argv):
    out, i = {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            out[argv[i][2:]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 2
        else:
            i += 1
    return out


def runs(fit_max="gate", only=None, threads=None, runs_dir=None, mem=None, exact="", prune_hold=False):
    os.environ["S2_FIT_MAX"] = fit_max
    os.environ["S2_FIT_EXACT"] = exact or ""
    import jobs_s2                                         # noqa: E402  (reads S2_FIT_MAX at import)
    th = dict(THREADS_DEFAULT)
    tj = json.loads(Path(threads).read_text()) if threads else {}
    if tj:
        th.update(tj["threads"])
    pv = tj.get("prune")                                   # decide's prune verdict (prune_verdict), or a person's
    held = []
    mg = dict(MEM_GB)
    if mem:
        mg.update({k: int(v) for k, v in json.loads(Path(mem).read_text())["mem_gb"].items()})
    J = [dict(j, tail=False) for j in jobs_s2.orc_jobs("full")]
    for j in jobs_s2.all_jobs("full"):
        # the first wave's automated model-based runs (seeds 0-1): hosted to the gate, then here
        if j["group"] == "wave1" and j["lab"] == "vertical" and j["policy"] in MODEL_BASED:
            J.append(dict(name=j["name"], lab=j["lab"], policy=j["policy"], seed=j["seed"], days=j["days"],
                          screen=j["screen"], opts=dict(j["opts"]), tail=True))
    if runs_dir:                                           # hosted runs imported after a memory stop (``.tail``)
        have = {j["name"] for j in J}
        for f in sorted(Path(runs_dir).glob("*/.tail")):
            if f.parent.name not in have:
                j = jobs_s2.by_name(f.parent.name)
                J.append(dict(name=j["name"], lab=j["lab"], policy=j["policy"], seed=j["seed"], days=j["days"],
                              screen=j["screen"], opts=dict(j["opts"]), tail=True))
    # longest first (orc_cost.md's CPU-hours a run, year 5), as the calendars assume: the first wave's tails, then the
    # network planners, SAASBO, gpbo7_cal and the MAP planners, seed by seed
    order = ("pkgfn3_ga", "bofn7", "bofn7_noreuse", "saasbo7", "gpbo7_cal", "gpbo7", "gpbo7_ei", "gpbo7_score")
    J.sort(key=lambda j: (not j["tail"], order.index(j["policy"]) if j["policy"] in order else len(order), j["seed"],
                          str(j["screen"])))
    out = []
    for j in J:
        if only and j["name"] not in only:
            continue
        o = dict(j["opts"])
        if j["policy"] in FB:
            if pv == "0":
                o["prune"] = "0"                           # BoTorch's own pruning: prune606 differed at full size
            elif prune_hold and pv != "1":
                held.append(j["name"])
                continue
        opts = " ".join(f"{k}={v}" for k, v in o.items())
        t = int(th.get(j["policy"], 4))
        mem = mg.get(j["policy"], 8)
        out.append(dict(name=j["name"], policy=j["policy"], seed=j["seed"], screen=j["screen"], tail=j["tail"],
                        spec=f"{j['lab']} {j['policy']} {j['seed']} {j['days']} {opts}", threads=t,
                        mem_kb=mem * 1048576, slurm_mem=f"{mem + 4}G", cpus=t))
    if held:
        print(f"held: {len(held)} fully Bayesian runs until the prune comparison has a verdict (prune in threads.json: "
              f"{pv!r}; run the timing test's prunecmp tasks, then orc606.sh decide)", file=sys.stderr)
    return out


FB = ("gpbo7_cal", "saasbo7")
PRUNECMP = tuple((k, n) for k in FB for n in (2500, 4500))


def prune_verdict(tdir):
    """prune606 against BoTorch's dense pruning at full size (timing606.sbatch ``prunecmp``, 2027-01-01): ``"1"`` when
    all four records checked every lean pruning and none kept other points; ``"0"`` when any pruning differs (the fully
    Bayesian planners then run ``prune=0``); ``"undecided"`` when a record is missing or a check failed, was skipped
    for memory or covered fewer prunings than ran. Returns (verdict, the records' counts, the reasons)."""
    recs, differ, why = {}, [], []
    for k, n in PRUNECMP:
        key = f"{k}_{n}"
        try:
            s = json.loads((Path(tdir) / "prunecmp" / f"{key}.json").read_text()).get("prune606") or {}
        except (OSError, ValueError):
            why.append(f"{key}: no record")
            continue
        recs[key] = {x: s.get(x) for x in ("lean", "checked", "differ", "check_failed", "check_skipped_mem", "max_n")}
        if s.get("differ"):
            differ.append(f"{key}: {s['differ']} of {s.get('checked')} prunings kept other points")
        elif (not s.get("checked") or s.get("check_failed") or s.get("check_skipped_mem")
              or s.get("checked", 0) < s.get("lean", 0)):
            why.append(f"{key}: {s.get('checked')} of {s.get('lean')} prunings checked, {s.get('check_failed')} "
                       f"failed, {s.get('check_skipped_mem')} skipped for memory")
    return ("0" if differ else "undecided" if why else "1"), recs, differ + why


def timing_tasks():
    L = ["kernels-cpu"]
    L += ["kernels-gpu"]                                   # one line; orc606.sh submits it once a GPU type
    L += [f"state {p}" for p in MODEL_BASED]
    L += [f"segment {p} {t}" for p in MODEL_BASED for t in (1, 4, 8, 16)]
    L += [f"prof {k} {n} {t}" for k in ("gpbo7", "gpbo7_cal") for n in (1500, 2500, 4500) for t in (1, 16)]
    # 2027-01-01: prune606 against BoTorch's dense pruning at full size, every pruning of one pick checked, for the fully
    # Bayesian planners on their own day-365 states grown to N rows, with memory for the dense version (README.md
    # section 5; if any pruning keeps other points, the fully Bayesian planners run prune=0, BoTorch's own)
    L += [f"prunecmp {k} {n}" for k in ("gpbo7_cal", "saasbo7") for n in (2500, 4500)]
    return L


def _seg_rows(d):
    f = glob.glob(os.path.join(d, "*.mem.jsonl"))
    if not f:
        return []
    return [r for r in (json.loads(x) for x in open(f[0]) if x.strip()) if r.get("day", 0) >= 365]


def _segment(d, last=None):
    """Wall seconds a simulated day over the segment (NAME.mem.jsonl) up to day ``last`` (the last day every thread
    count of the method reached, so that all are timed over the same days), and decisions made."""
    rows = [r for r in _seg_rows(d) if last is None or r["day"] <= last]
    if len(rows) < 2:
        return None
    dd = rows[-1]["day"] - rows[0]["day"]
    dw = rows[-1]["wall_s"] - rows[0]["wall_s"]
    dec = [sum((v or {}).get("decisions", 0) for v in (r.get("counts") or {}).values()) for r in (rows[0], rows[-1])]
    return dict(days=dd, wall_s_day=dw / dd if dd else None, decisions=dec[1] - dec[0])


def decide(tdir, cores=1024, out=None):
    """Each method's threads, by the rule: the T in {1, 4, 8, 16} that ends ORC's campaign soonest with ``cores``
    cores at once, from each method's measured speedup on its real decisions (segment tasks)."""
    sys.path.insert(0, str(HERE))
    import orc_cost as OC                                  # noqa: E402
    S = {}
    for p in MODEL_BASED:
        ends = [(_seg_rows(os.path.join(tdir, "segment", f"{p}_t{t}")) or [{}])[-1].get("day") for t in (1, 4, 8, 16)]
        ends = [e for e in ends if e is not None]
        last = min(ends) if ends else None
        base = _segment(os.path.join(tdir, "segment", f"{p}_t1"), last)
        if not base or not base["wall_s_day"]:
            continue
        S[p] = {}
        for t in (1, 4, 8, 16):
            r = _segment(os.path.join(tdir, "segment", f"{p}_t{t}"), last)
            if r and r["wall_s_day"]:
                S[p][t] = round(base["wall_s_day"] / r["wall_s_day"], 2)
    missing = [p for p in MODEL_BASED if p not in S or len(S[p]) < 4]
    R = OC.runs(horizon=1826)
    import itertools
    choices = {p: (sorted(S[p]) if p in S else [THREADS_DEFAULT[p]]) for p in MODEL_BASED}
    # one T for the gpbo7 family's four MAP-model planners, one for gpbo7_cal and saasbo7, one for the networks (27
    # combinations of three groups, at most 64 with four thread counts), so that the search is small and the rule simple
    groups = {"map": ("gpbo7", "gpbo7_score", "gpbo7_ei"), "fb": ("gpbo7_cal", "saasbo7"),
              "net": ("bofn7", "bofn7_noreuse", "pkgfn3_ga")}
    opts = {g: sorted(set.intersection(*[set(choices[p]) for p in ps])) or [16] for g, ps in groups.items()}
    timing = {"speedup": {p: {str(t): v for t, v in S[p].items()} for p in S}}
    cands = []
    for combo in itertools.product(*[opts[g] for g in groups]):
        th = {p: combo[i] for i, (g, ps) in enumerate(groups.items()) for p in ps}
        c = OC.calendar(R, th, cores, "mean", timing)
        cands.append((c["hours"], c["core_h"], th))
    # the rule: the soonest end; among choices within 10% of it, the fewest core-hours (written before the test runs)
    soonest = min(h for h, _, _ in cands)
    best_days, core_h, best = min((x for x in cands if x[0] <= 1.1 * soonest), key=lambda x: (x[1], x[0]))
    res = dict(threads=best, calendar_days=round(best_days / 24.0, 1), core_h=core_h, cores=cores, speedup=S,
               missing=missing, rule="README.md section 5: the soonest end of ORC's campaign at C cores from the "
               "measured speedups; among choices within 10% of it, the fewest core-hours")
    res["prune"], res["prune_records"], res["prune_why"] = prune_verdict(tdir)
    if out:
        Path(out).write_text(json.dumps(res, indent=1))
    return res


def status(rdir, fit_max="gate"):
    L = ["| Run | State | Day | Links | Last CPU | Fails |", "|---|---|---|---|---|---|"]
    for r in runs(fit_max):
        d = Path(rdir) / r["name"]
        st, links = {}, []
        try:
            st = json.loads((d / f"{r['name']}.status.json").read_text())
        except (OSError, ValueError):
            pass
        if (d / "links.jsonl").exists():
            links = [json.loads(x) for x in (d / "links.jsonl").read_text().splitlines() if x.strip()]
        ends = [x for x in links if x.get("event") == "end"]
        fails = sum(1 for x in ends if x.get("rc") not in ("0", "3"))
        state = "done" if (d / f"{r['name']}.row.pkl.xz").exists() else (
            ("memory" if st.get("gate_why") == "memory" else "gate") if st.get("gate") is not None else
            (st.get("status") or "none"))
        L.append(f"| `{r['name']}` | {state} | {st.get('day', '')} | {len(ends)} | "
                 f"{(links[-1].get('cpu') if links else '')} | {fails} |")
    return "\n".join(L)


def pkgfn_tasks(seeds="0-19", kappas="0,0.5,1"):
    a, b = (int(x) for x in seeds.split("-")) if "-" in seeds else (int(seeds), int(seeds))
    return [f"{k} {s}" for k in kappas.split(",") for s in range(a, b + 1)]


def main(argv):
    cmd, kv = argv[0], _kv(argv[1:])
    if cmd == "runs":
        only = set(kv["only"].split(",")) if kv.get("only") else None
        for r in runs(kv.get("fit-max", "gate"), only, kv.get("threads"), kv.get("runs-dir"), kv.get("mem"),
                      kv.get("exact", ""), kv.get("prune-hold") == "1"):
            print(json.dumps(r))
    elif cmd == "timing-tasks":
        print("\n".join(timing_tasks()))
    elif cmd == "decide":
        print(json.dumps(decide(argv[1], int(kv.get("cores", 1024)), kv.get("out")), indent=1))
    elif cmd == "status":
        print(status(argv[1], kv.get("fit-max", "gate")))
    elif cmd == "pkgfn-tasks":
        print("\n".join(pkgfn_tasks(kv.get("seeds", "0-19"), kv.get("kappas", "0,0.5,1"))))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
