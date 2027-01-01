"""PR 606, five years (2027-01-01): the checks that were too heavy for a Claude session's runner, one check per
GitHub-hosted job (``ci/checks606.yml``). Each check writes everything it makes into one directory (logs, rows,
decision logs, comparisons, ``result.json``), which the workflow uploads as an artifact even when the check fails.
Everything it runs is simulated.

    cd vertical-lab
    C=out/twin6/checks/pilot606/y5/checks/checks606.py
    python $C list [--checks a,b]              # JSON matrix of the checks selected (the workflow's plan step)
    python $C table [--checks a,b]             # markdown: each check, what it runs, expected runner hours
    python $C run CHECK OUT [--state D365.ckpt.xz] [--quick]
    python $C summary DIR                      # markdown table from every DIR/*/result.json

**The checks** (y5/README.md sections 1 to 6):

* ``cut_gpbo7``: automated ``gpbo7`` seed 0, a year, with the rows cut serving MAP lists (``fast_map=1``) and without
  (``fast_map=0``), the campaign's other options in both. The two runs go at once, one per physical core, so they share
  a CPU model; ``stage0/cut/cut_s0.py`` compares them decision by decision (picks bit for bit, within 1e-9, or
  different; planner wall time) and the finished rows.
* ``cut_gpbo7_cal``: the same for automated ``gpbo7_cal`` seed 0 with prune606 (``prune=1``) and BoTorch's own pruning
  (``prune=0``).
* ``horizon_conv_gpbo7_s1``, ``horizon_auto_bofn7_s0``, ``horizon_auto_tiered_s2``: one run made with ``DAYS=365`` and
  one with ``DAYS=1826``, both stopped at the same simulated hour (``stop_h``: 8,700 in the conventional lab, 3,600 in
  the automated), compared state for state by ``y5/horizon/horizon_y5.py``.
* ``state``: automated ``gpbo7_cal`` seed 0 to day 365 with the campaign's options, keeping its day-365 state
  (``NAME.d365.ckpt.xz``), which the profiles grow. (Stage 0's copy is in an artifact this workflow's token can't read
  with ``contents: read`` alone, so the state is made again; the profiles need a realistic state, not that exact one.)
* ``prof2500``, ``prof4500``: ``y5/prof/prof5y.py`` on that state at 2,500 and 4,500 porosity rows, each part in its
  own process under its own address-space cap and time limit, so one that runs out of memory or time still leaves the
  others' results (and says which it was): the MAP refits (``fit``), the calibrated porosity model's NUTS gradient
  (``nuts``; a full NUTS fit only up to 1,600 rows), and one pick's acquisition for the calibrated models (prune606,
  not checked against BoTorch's dense pruning, which runs out of memory past about 1,400 rows) and for MAP models.
* ``gate_gpbo7_cal`` (2027-01-01, y5/mem/mem_y5.md; only when named): the ``state`` check's day-365 state carried
  on toward the gate (900 rows) with the campaign's own options and the first wave's own cap (one run a job, 14 GiB,
  stage2/jobs_s2.py ``SOLO``), for as far as one hosted job gets, memory recorded each hour by y5/mem/memdiag_y5.py.
  It passes if the run stops and saves (hours, the gate, or pilot606's ``mem_stop``), not if it raises.
* ``saasbo7_day0`` (the same; only when named): automated ``saasbo7`` seed 0 from day 0 under the same, the first run
  of its four fully Bayesian models past a few weeks in the automated lab.
* ``oracle``: ``oracle/oracle606.py job SEED KEY big`` for seeds 8 to 31, aluminum and copper (48 searches, three at
  a time), the oracles that y5/analysis/analysis_y5.md needs before any scoring. The ``big`` budget (seed 1's
  aluminum search's), since these seeds have no runs of their own among the starts.
* ``selftest`` (only when named): the horizon check of ``tiered`` seed 2 at hour 480, to try
  the machinery in minutes.

Each process runs under ``ulimit -v`` (``RLIMIT_AS``) and a wall-clock limit; ``result.json`` records each process's
exit, CPU seconds, peak memory and whether it ran out of time. ``--quick`` shortens everything to minutes (this
session's own end-to-end test of the script).
"""
from __future__ import annotations

import concurrent.futures as CF
import json
import os
import resource
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]                                   # .../pilot606
VL = HERE.parents[5]                                      # vertical-lab
PY = sys.executable
PILOT606 = PILOT / "pilot606.py"
CUT = PILOT / "stage0" / "cut" / "cut_s0.py"
HORIZON = PILOT / "y5" / "horizon" / "horizon_y5.py"
PROF = PILOT / "y5" / "prof" / "prof5y.py"
MEMDIAG = PILOT / "y5" / "mem" / "memdiag_y5.py"
ORACLE = PILOT / "oracle" / "oracle606.py"
GB = 1024 * 1024                                          # KB in a GB
MAP_KB, FB_KB = 6 * GB, 8 * GB                            # the campaign's caps (stage2/jobs_s2.py)


def campaign_opts(lab, pol, seed, days, solo=False):
    """The five-year campaign's options for this run (stage2/jobs_s2.py ``spec``), as a dict, without its name, and
    its cap: a SOLO run's own (one run a job) when ``solo``, else the two-run cap."""
    sys.path.insert(0, str(PILOT / "stage2"))
    import jobs_s2                                        # noqa: E402
    j = jobs_s2._job("check", lab, pol, seed, days=1826, where="hosted" if solo else "check")
    o = dict(j["opts"])
    o.pop("name", None)
    o["hours"] = "5.0"
    return o, j["mem_kb"]


def _run_spec(tag, lab, pol, seed, days, extra, name, quick=False, solo=False):
    """A check's run with the campaign's options and cap; two runs share a runner unless ``solo`` (one run a job, as
    stage2/jobs_s2.py's SOLO runs: its cap), so a shared one keeps the two-run cap."""
    o, kb = campaign_opts(lab, pol, seed, days, solo)
    o.pop("keep", None)
    o.update(extra)
    o["name"] = name
    return dict(tag=tag, lab=lab, pol=pol, seed=seed, days=days, opts=o, mem_kb=kb)


def checks(quick=False):
    """Every check: its runs (pilot606.py, at once), then its comparison or its processes (in turn)."""
    D = 40 if quick else 365
    D_CAL = 40 if quick else 240
    # the paired checks reload nowhere but where both arms must (the review of 2027-01-01, finding 7): no hourly save
    # (it reloads, at wall-clock moments that differ between arms, and a fully Bayesian model's reload can change last
    # bits: README.md "A restart keeps the run's rules..."); memory restarts off where a run fits its cap without them
    # (gpbo7_cal to day 240, bofn7 to day 150). The MAP arms keep theirs (automated gpbo7 needs up to 30 a year): a
    # MAP model's reload is exact, and the two arms restart on different days, so a pass shows that too
    NOSAVE = {"save_every": "0"}
    NORESTART = {"save_every": "0", "mem_restart": "0"}
    C = {}
    C["cut_gpbo7"] = dict(
        what="automated gpbo7 s0, a year: fast_map=1 against 0 (decision by decision; no hourly save)", hours=3.0,
        runs=[_run_spec("fm1", "vertical", "gpbo7", 0, D, {"fast_map": "1", **NOSAVE}, "vertical_gpbo7_s0_fm1"),
              _run_spec("fm0", "vertical", "gpbo7", 0, D, {"fast_map": "0", **NOSAVE}, "vertical_gpbo7_s0_fm0")],
        compare="cut")
    C["cut_gpbo7_score"] = dict(
        what="automated gpbo7_score s0, a year: fast_map=1 against 0 (the one-model list, review finding 5; no hourly "
             "save)", hours=1.5,
        runs=[_run_spec("fm1", "vertical", "gpbo7_score", 0, D, {"fast_map": "1", **NOSAVE},
                        "vertical_gpbo7_score_s0_fm1"),
              _run_spec("fm0", "vertical", "gpbo7_score", 0, D, {"fast_map": "0", **NOSAVE},
                        "vertical_gpbo7_score_s0_fm0")],
        compare="cut")
    C["cut_gpbo7_cal"] = dict(
        what=f"automated gpbo7_cal s0 to day {D_CAL}: prune=1 against 0 (decision by decision; no hourly save, no "
             f"memory restart, so neither arm reloads; to day 240, not 365, so that both finish in one hosted job "
             f"unbroken)", hours=4.0,
        runs=[_run_spec("pr1", "vertical", "gpbo7_cal", 0, D_CAL, {"prune": "1", **NORESTART},
                        "vertical_gpbo7_cal_s0_pr1"),
              _run_spec("pr0", "vertical", "gpbo7_cal", 0, D_CAL, {"prune": "0", **NORESTART},
                        "vertical_gpbo7_cal_s0_pr0")],
        compare="cut")
    for key, lab, pol, seed, h in (("horizon_conv_gpbo7_s1", "conventional", "gpbo7", 1, 8700),
                                   ("horizon_auto_bofn7_s0", "vertical", "bofn7", 0, 3600),
                                   ("horizon_auto_tiered_s2", "vertical", "tiered", 2, 3600)):
        hh = 480 if quick else h
        ex = dict(NORESTART if pol == "bofn7" else NOSAVE, stop_h=str(hh))
        C[key] = dict(
            what=f"{'automated' if lab == 'vertical' else 'conventional'} {pol} s{seed}: DAYS=365 against 1826, "
                 f"stopped at hour {hh:,} (no hourly save{', no memory restart' if pol == 'bofn7' else ''})",
            hours=1.5 if pol != "tiered" else 0.5,
            runs=[_run_spec(f"h{d}", lab, pol, seed, d, ex, f"{lab}_{pol}_s{seed}") for d in (365, 1826)],
            compare="horizon")
    # a reload's effect on a fully Bayesian run at day 365 (finding 7): the state check's day-365 state carried on 15
    # days unbroken, and the same with one save and reload at day 372 (``keep``). Informational: it reports the first
    # decision that differs, if any; a difference makes the run a valid run of its arm, not a bit-identical one
    C["reload_gpbo7_cal"] = dict(
        what=f"automated gpbo7_cal s0 from its day-{D} state to day {D + 15}: unbroken against one reload at day "
             f"{D + 7} (informational)", hours=3.0, needs_state=True, informational=True, want_rc=3,
        runs=[_run_spec("unbroken", "vertical", "gpbo7_cal", 0, 1826, {**NORESTART, "stop_h": str((D + 15) * 24)},
                        "vertical_gpbo7_cal_s0"),
              _run_spec("reload", "vertical", "gpbo7_cal", 0, 1826,
                        {**NORESTART, "stop_h": str((D + 15) * 24), "keep": str(D + 7)}, "vertical_gpbo7_cal_s0")],
        compare="cut")
    # a DAYS=1826 run kept at day 365 and stopped there, so that its state carries on at the campaign's horizon
    # (reload_gpbo7_cal; a checkpoint can't move to another horizon) and is a realistic state for the profiles
    C["state"] = dict(
        what="automated gpbo7_cal s0 to day 365 (DAYS=1826), keeping its day-365 state for the profiles and the reload "
             "check", hours=2.5, want_rc=3,
        runs=[_run_spec("state", "vertical", "gpbo7_cal", 0, 1826, {"keep": str(D), "stop_h": str(D * 24)},
                        "vertical_gpbo7_cal_s0")],
        compare=None)
    for n in (2500, 4500):
        lim = (25 if quick else (80 if n == 2500 else 110)) * 60
        kb = 14 * GB
        C[f"prof{n}"] = dict(
            what=f"profiles at {n:,} porosity rows (fit, nuts, acq calibrated, acq MAP), each part capped", hours=5.0,
            needs_state=True,
            procs=[dict(tag="fit", args=[str(n), f"fit_{n}.json", "parts=fit", "kind=gpbo7_cal"], mem_kb=kb, limit_s=lim),
                   dict(tag="nuts", args=[str(n), f"nuts_{n}.json", "parts=nuts", "kind=gpbo7_cal",
                                          "nuts_full_max=1600"], mem_kb=kb, limit_s=lim),
                   dict(tag="acq_cal", args=[str(n), f"acq_cal_{n}.json", "parts=acq", "kind=gpbo7_cal", "lean=1",
                                             "lean_check=0"], mem_kb=kb, limit_s=lim),
                   dict(tag="acq_map", args=[str(n), f"acq_map_{n}.json", "parts=acq", "kind=gpbo7"], mem_kb=kb,
                        limit_s=lim)])
    # memory between day 365 and the gate (2027-01-01, y5/mem/mem_y5.md): the first wave's automated gpbo7_cal and
    # saasbo7 with the campaign's options (gc=1, mem_stop=0.85, memory restarts and hourly saves as the campaign has
    # them) and their own cap, one run a job, as far as one hosted job gets; memdiag_y5.py records each hour's memory
    C["gate_gpbo7_cal"] = dict(
        what=f"automated gpbo7_cal s0 from its day-{D} state toward the gate (900 rows): the campaign's options and "
             f"cap, one run a job, as far as one hosted job gets (stops and saves, or fails by raising)",
        hours=5.5, needs_state=True, want_rc=3, memdiag=True,
        runs=[_run_spec("gate", "vertical", "gpbo7_cal", 0, 1826, {"hours": "0.1"} if quick else {},
                        "vertical_gpbo7_cal_s0", solo=True)],
        compare=None)
    C["saasbo7_day0"] = dict(
        what="automated saasbo7 s0 from day 0: the campaign's options and cap, one run a job, as far as one hosted job "
             "gets (stops and saves, or fails by raising)",
        hours=5.5, want_rc=3, memdiag=True,
        runs=[_run_spec("day0", "vertical", "saasbo7", 0, 1826, {"hours": "0.1"} if quick else {},
                        "vertical_saasbo7_s0", solo=True)],
        compare=None)
    seeds = range(8, 10) if quick else range(8, 32)
    C["oracle"] = dict(
        what=f"oracles for seeds {seeds.start}-{seeds.stop - 1}, aluminum and copper, budget big", hours=1.5,
        oracle=[(s, k) for s in seeds for k in ("flaime_al", "onr_cu")],
        parallel=int(os.environ.get("CHECKS606_PAR", "3")))   # 3 on a hosted runner; 2 on a session's own runner
    C["selftest"] = dict(
        what="the machinery in minutes: a horizon check (automated tiered s2, DAYS=365 against 1826, hour 480)",
        hours=0.3, selftest=True,
        runs=[_run_spec("h365", "vertical", "tiered", 2, 365, {"stop_h": "480"}, "vertical_tiered_s2"),
              _run_spec("h1826", "vertical", "tiered", 2, 1826, {"stop_h": "480"}, "vertical_tiered_s2")],
        compare="horizon")
    return C


# ``oracle`` ran on the Claude session's runner on 2027-01-01 (y5/checks/local/oracle, committed with
# oracle/search/s8-s31), so it runs only when named
DEFAULT = ("cut_gpbo7", "cut_gpbo7_score", "cut_gpbo7_cal", "horizon_conv_gpbo7_s1", "horizon_auto_bofn7_s0",
           "horizon_auto_tiered_s2", "state", "prof2500", "prof4500", "reload_gpbo7_cal")


def select(arg):
    names = [x.strip() for x in (arg or "").split(",") if x.strip()] or list(DEFAULT)
    C = checks()
    bad = [x for x in names if x not in C]
    if bad:
        raise SystemExit(f"unknown checks {bad}; known: {sorted(C)}")
    return names


# --------------------------------------------------------------------------------------------- running
def _limits(kb):
    def f():
        resource.setrlimit(resource.RLIMIT_AS, (kb * 1024, kb * 1024))
        os.setsid()
    return f


def _proc(cmd, log, kb, limit_s, env=None):
    """Run ``cmd`` under an address-space cap and a wall-clock limit; returns its record."""
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    with open(log, "w") as fh:
        fh.write("$ " + " ".join(shlex.quote(str(c)) for c in cmd) + f"\n# cap {kb / GB:.1f} GB, limit {limit_s} s\n")
        fh.flush()
        p = subprocess.Popen([str(c) for c in cmd], stdout=fh, stderr=subprocess.STDOUT, cwd=VL, env=e,
                             preexec_fn=_limits(kb))
        timed_out = False
        try:
            rc = p.wait(timeout=limit_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(p.pid, 15)
                rc = p.wait(timeout=120)
            except Exception:                              # noqa: BLE001
                os.killpg(p.pid, 9)
                rc = p.wait()
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    tail = Path(log).read_text(errors="replace").splitlines()[-15:]
    oom = any(("MemoryError" in x or "Cannot allocate memory" in x or "out of memory" in x.lower()
               or "std::bad_alloc" in x or "DefaultCPUAllocator" in x) for x in tail)
    return dict(cmd=[str(c) for c in cmd], rc=rc, timed_out=timed_out, out_of_memory=oom, wall_s=round(time.time() - t0, 1),
                children_cpu_s_so_far=round(ru.ru_utime + ru.ru_stime, 1), children_maxrss_mb_so_far=round(ru.ru_maxrss / 1024, 1),
                cap_gb=round(kb / GB, 2), limit_s=limit_s, log=Path(log).name, tail=tail[-6:])


def _pilot_cmd(r, d, memdiag=False):
    """pilot606.py's command; ``memdiag``: through y5/mem/memdiag_y5.py, which runs the same pilot606.py and records
    its memory (it changes nothing the run computes)."""
    return [PY, MEMDIAG if memdiag else PILOT606, r["lab"], r["pol"], str(r["seed"]), str(r["days"]), d] + \
        [f"{k}={v}" for k, v in r["opts"].items()]


def _memdiag(d, name):
    """What memdiag_y5.py recorded: the last day, the largest model's rows, the largest address space and the peak of
    any hour's resident memory, and the live tensors at the last day's boundary."""
    f = Path(d) / f"{name}.memdiag.jsonl"
    if not f.exists():
        return None
    L = []
    for line in f.read_text().splitlines():
        try:
            L.append(json.loads(line))
        except ValueError:
            pass
    if not L:
        return None
    days = [x for x in L if x.get("tensor_MB") is not None or x.get("heap_MB") is not None]
    return dict(last_day=L[-1].get("day"), max_rows=max([x.get("max_rows") or 0 for x in L]),
                vmsize_max_mb=max(x.get("VmSize") or 0 for x in L), vmpeak_mb=max(x.get("VmPeak") or 0 for x in L),
                hour_rss_peak_mb=max(x.get("hwm_hour") or 0 for x in L),
                tensor_mb_last=(days[-1].get("tensor_MB") if days else None))


def _status(d, name):
    f = Path(d) / f"{name}.status.json"
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def _mem_peak(d, name):
    f = Path(d) / f"{name}.mem.jsonl"
    if not f.exists():
        return None
    pk, last = {}, None
    for line in f.read_text().splitlines():
        try:
            x = json.loads(line)
        except ValueError:
            continue
        last = x
        for k in ("VmPeak_MB", "VmHWM_MB", "VmRSS_MB", "VmSize_MB"):
            if k in x:
                pk[k] = max(pk.get(k, 0.0), x[k])
    return dict(peak=pk, last_day=(last or {}).get("day"), last_cpu_s=(last or {}).get("cpu_s"))


def run_runs(spec, out: Path, quick, state=None):
    """The check's pilot606.py runs, all at once (one per physical core), each in its own directory (a check that
    ``needs_state`` starts every run from that state: it is copied in as the run's checkpoint)."""
    recs = {}
    limit = int((0.4 if quick else 5.4) * 3600)
    with CF.ThreadPoolExecutor(max_workers=len(spec["runs"])) as ex:
        fut = {}
        for r in spec["runs"]:
            d = out / r["tag"]
            d.mkdir(parents=True, exist_ok=True)
            if spec.get("needs_state"):
                import shutil
                shutil.copyfile(state, d / f"{r['opts']['name']}.ckpt.xz")
            fut[ex.submit(_proc, _pilot_cmd(r, d, spec.get("memdiag")), out / f"console_{r['tag']}.log",
                          r["mem_kb"], limit)] = r
        for f in CF.as_completed(fut):
            r = fut[f]
            rec = f.result()
            d = out / r["tag"]
            rec.update(tag=r["tag"], name=r["opts"]["name"], status=_status(d, r["opts"]["name"]),
                       mem=_mem_peak(d, r["opts"]["name"]),
                       row=(d / f"{r['opts']['name']}.row.pkl.xz").exists())
            if spec.get("memdiag"):
                rec["memdiag"] = _memdiag(d, r["opts"]["name"])
            recs[r["tag"]] = rec
            print(f"[{time.strftime('%H:%M:%S')}] {r['tag']}: rc {rec['rc']}, {rec['wall_s']} s, timed out "
                  f"{rec['timed_out']}", flush=True)
    return recs


def compare(spec, out: Path, recs):
    a, b = spec["runs"]
    da, db = out / a["tag"], out / b["tag"]
    if spec["compare"] == "cut":
        cmd = [PY, CUT, da, db, out / "cmp.json"]
    else:
        name = a["opts"]["name"]
        cmd = [PY, HORIZON, da / f"{name}.ckpt.xz", db / f"{name}.ckpt.xz", out / "cmp.json"]
    rec = _proc(cmd, out / "compare.log", 12 * GB, 3600)
    try:
        rec["result"] = json.loads((out / "cmp.json").read_text())
    except (OSError, ValueError):
        rec["result"] = None
    return rec


def verdict_cut(res):
    if not res:
        return dict(ok=False, why="no comparison")
    cs = res.get("campaigns", {})
    al = cs.get("flaime_al") or {}
    same = [k for k, v in cs.items() if v.get("first_difference") is None and v.get("decisions_a") == v.get("decisions_b")]
    return dict(ok=bool(cs) and len(same) == len(cs),
                campaigns={k: dict(decisions=(v["decisions_a"], v["decisions_b"]),
                                   same=v["same_before_first_difference"],
                                   within_1e9=v["within_1e9_before_first_difference"],
                                   first_difference=v["first_difference"],
                                   planner_wall_s=(v["wall_s_a"], v["wall_s_b"])) for k, v in cs.items()},
                row_same=res.get("row_same"), aluminum_decisions=al.get("decisions_a"))


def run_check(name, out: Path, state=None, quick=False):
    C = checks(quick)
    spec = C[name]
    out.mkdir(parents=True, exist_ok=True)
    env = {k: os.environ.get(k) for k in ("TWIN_PIN", "OMP_NUM_THREADS", "PYTHONHASHSEED", "MALLOC_ARENA_MAX")}
    res = dict(check=name, what=spec["what"], started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               cpu=open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": \t"),
               nproc=os.cpu_count(), env=env, quick=quick, commit=_commit())
    (out / "result.json").write_text(json.dumps(res, indent=1))
    ok = True
    if "runs" in spec and spec.get("needs_state") and (not state or not Path(state).exists()):
        res["runs"] = {}
        res["error"] = f"no state at {state}"
        ok = False
    elif "runs" in spec:
        res["runs"] = run_runs(spec, out, quick, state)
        # a run that stops at stop_h exits 3 (stopped and saved); a finished run exits 0
        want = spec.get("want_rc", 3 if spec.get("compare") == "horizon" else 0)
        ok = all(r["rc"] == want and not r["timed_out"] for r in res["runs"].values())
        if spec.get("compare"):
            res["compare"] = compare(spec, out, res["runs"])
            r = res["compare"]["result"]
            if spec["compare"] == "cut":
                res["verdict"] = verdict_cut(r)
            else:
                res["verdict"] = dict(ok=bool(r and r.get("identical")),
                                      differences=(r or {}).get("differences", [])[:20])
            if not spec.get("informational"):
                ok = ok and res["verdict"]["ok"]
    if "procs" in spec:
        if not state or not Path(state).exists():
            res["procs"] = {}
            res["error"] = f"no state at {state}"
            ok = False
        else:
            res["state"] = str(state)
            res["procs"] = {}
            for p in spec["procs"]:
                args = list(p["args"])
                args[1] = str(out / args[1])
                if quick:
                    args[0] = "520"
                cmd = [PY, PROF, state] + args
                rec = _proc(cmd, out / f"prof_{p['tag']}.log", p["mem_kb"], p["limit_s"])
                try:
                    rec["result"] = json.loads(Path(args[1]).read_text())
                except (OSError, ValueError):
                    rec["result"] = None
                res["procs"][p["tag"]] = rec
                (out / "result.json").write_text(json.dumps(res, indent=1, default=str))
                print(f"[{time.strftime('%H:%M:%S')}] {p['tag']}: rc {rec['rc']}, {rec['wall_s']} s, timed out "
                      f"{rec['timed_out']}, oom {rec['out_of_memory']}", flush=True)
            ok = all(r["rc"] == 0 for r in res["procs"].values())
    if "oracle" in spec:
        sdir = PILOT / "oracle" / "search"
        res["oracle"] = {}
        lim = (15 if quick else 60) * 60

        def one(sk):
            s, k = sk
            return sk, _proc([PY, ORACLE, "job", str(s), k, "lean" if quick else "big"],
                             out / f"oracle_s{s}_{k}.log", 4 * GB, lim)
        with CF.ThreadPoolExecutor(max_workers=spec["parallel"]) as ex:
            for (s, k), rec in ex.map(one, spec["oracle"]):
                f = sdir / f"s{s}_{k}.json"
                if f.exists():
                    (out / "search").mkdir(exist_ok=True)
                    (out / "search" / f.name).write_text(f.read_text())
                    try:
                        rec["oracle"] = json.loads(f.read_text()).get("oracle")
                    except ValueError:
                        rec["oracle"] = None
                res["oracle"][f"s{s}_{k}"] = rec
                (out / "result.json").write_text(json.dumps(res, indent=1, default=str))
                print(f"[{time.strftime('%H:%M:%S')}] oracle s{s} {k}: rc {rec['rc']}, {rec.get('oracle')}", flush=True)
        ok = all(r["rc"] == 0 for r in res["oracle"].values())
    res["ok"] = bool(ok)
    res["ended_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (out / "result.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(dict(check=name, ok=res["ok"], verdict=res.get("verdict")), default=str)[:2000], flush=True)
    return 0 if ok else 1


def _commit():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=VL, capture_output=True, text=True).stdout.strip()
    except OSError:
        return None


def summary(d: Path):
    L = ["| Check | OK | What | Notes |", "|---|---|---|---|"]
    for f in sorted(d.glob("*/result.json")):
        try:
            r = json.loads(f.read_text())
        except ValueError:
            continue
        note = ""
        v = r.get("verdict") or {}
        if "campaigns" in v:
            note = "; ".join(f"{k}: {c['same']} same, {c['within_1e9']} within 1e-9 of {c['decisions']}, first "
                             f"difference {c['first_difference']}" for k, c in v["campaigns"].items())
        elif "differences" in v:
            note = "identical" if v.get("ok") else f"{len(v['differences'])} differences, e.g. {v['differences'][:2]}"
        elif r.get("procs"):
            note = "; ".join(f"{k}: rc {p['rc']}{' timed out' if p['timed_out'] else ''}"
                             f"{' out of memory' if p['out_of_memory'] else ''}" for k, p in r["procs"].items())
        elif r.get("oracle"):
            n_ok = sum(1 for p in r["oracle"].values() if p["rc"] == 0)
            note = f"{n_ok} of {len(r['oracle'])} searches finished"
        for t, x in (r.get("runs") or {}).items():
            note += f" [{t}: rc {x['rc']}, {x['wall_s']:.0f} s]"
            md, st = x.get("memdiag"), x.get("status") or {}
            if md:
                note += (f" (to day {md['last_day']}, {md['max_rows']} rows, address space at most "
                         f"{md['vmpeak_mb']:.0f} MB of {x.get('cap_gb')} GB"
                         + (", stopped for memory" if st.get("gate_why") == "memory" else
                            (", at the gate" if st.get("gate") is not None else "")) + ")")
        L.append(f"| `{r['check']}` | {'yes' if r.get('ok') else '**no**'} | {r['what']} | {note} |")
    return "\n".join(L)


def main(argv):
    cmd = argv[0]
    kv = {}
    rest = []
    i = 1
    while i < len(argv):
        if argv[i].startswith("--") and argv[i] != "--quick":
            kv[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    if cmd == "list":
        C = checks()
        names = select(kv.get("checks"))
        plain = [n for n in names if not C[n].get("needs_state") and n != "state"]
        prof = [n for n in names if C[n].get("needs_state")]
        # the state job runs when named or when a profile needs it; the profiles wait for it alone
        print(json.dumps(dict(plain=[dict(check=n) for n in plain], prof=[dict(check=n) for n in prof],
                              state=bool(prof) or "state" in names)))
    elif cmd == "table":
        C = checks()
        names = select(kv.get("checks"))
        L = ["| Check | What | Expected hours on a hosted runner |", "|---|---|---|"]
        L += [f"| `{n}` | {C[n]['what']} | {C[n]['hours']} |" for n in names]
        print("\n".join(L))
    elif cmd == "run":
        sys.exit(run_check(rest[0], Path(rest[1]).resolve(), kv.get("state"), "--quick" in rest or "--quick" in argv))
    elif cmd == "summary":
        print(summary(Path(rest[0])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
