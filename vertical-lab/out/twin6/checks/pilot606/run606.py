"""One run of PR 606's checks: round 8's ``run8.py`` (the paired year, every design traced, the recommendation hook)
with ``bofn7`` and the round 8 rerun switches, and the run's memory recorded day by day.

    cd vertical-lab
    python out/twin6/checks/pilot606/run606.py LAB POLICY SEED DAYS OUT_DIR [sw=r8|none] [stop_at=EPOCH] [opt=value ...]

* ``bofn7`` is registered (``bofn7.install()``) and copper's open CALPHAD node carries its own error
  (``calphad7.install()``) for every arm, as in issue 605's paired check.
* ``sw=r8`` (the default) turns on every round 8 switch for the rerun as well as the engine's
  (``a7=edge,lots,targets,ids,keyed,routes``, run8.py's default): ``bo7._BO7.WARM_GENS = 25``,
  ``gpbo_ga._Opt.CU_LIQUIDUS_CAP = True`` and ``REFIT_GROWTH_BY = {"log_por": 0.05}`` (on ``bo7._BO7``, which
  ``gpbo7``, ``saasbo7`` and ``bofn7`` inherit, and on ``bo7.RandomFiltered``, which copies it). ``CU_CENSORED`` stays
  off (round 8 recommends it off and ``bofn7`` refuses it for copper).
* ``OUT_DIR/NAME.mem.jsonl``: at every simulated day, the process's resident memory now and at its peak (``VmRSS``,
  ``VmHWM``), its address space at its peak (``VmPeak``, what ``ulimit -v`` caps), wall and CPU seconds, and each
  campaign's planner counters (``bofn7``: ``reuse`` reprints chosen, ``reuse_retry`` reprints turned away for capacity
  and kept waiting).
* ``stop_at=EPOCH``: a run still going at that wall-clock time ends at the next simulated day (its horizon is set to
  that day, as issue 605's ``TWIN605_STOP_AT`` did), so its row and trace are written for the shorter year and
  ``OUT_DIR/NAME.stopped.json`` says where.

Everything is simulated.
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
R8 = HERE.parent / "acqopt591" / "round8"
argv = sys.argv[1:]
mine = {}
for x in list(argv):
    if "=" in x and x.split("=", 1)[0] in ("sw", "stop_at"):
        k, val = x.split("=", 1)
        mine[k] = val
        argv.remove(x)
sys.argv = [str(R8 / "run8.py")] + argv
pos = [x for x in argv if "=" not in x and not x.startswith("--")]
LAB, POLICY, SEED, OUT = pos[0], pos[1], int(pos[2]), Path(pos[4])
NAME = f"{LAB}_{POLICY}_s{SEED}"
sys.path.insert(0, str(R8))
sys.path.insert(0, ".")
import run8                                             # noqa: E402  (parses sys.argv as run8.py would)
from twin.opt import bo7, bofn7, calphad7, gpbo_ga      # noqa: E402

bofn7.install()
calphad7.install()
SW = mine.get("sw", "r8")
SWITCHES = {}
if SW == "r8":
    bo7._BO7.WARM_GENS = 25
    gpbo_ga._Opt.CU_LIQUIDUS_CAP = True
    bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}
    bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}
    SWITCHES = dict(WARM_GENS=25, CU_LIQUIDUS_CAP=True, REFIT_GROWTH_BY={"log_por": 0.05}, CU_CENSORED=False)
elif SW != "none":
    raise SystemExit(f"sw={SW}: r8 or none")
STOP_AT = float(mine["stop_at"]) if mine.get("stop_at") else None
STOPPED = {}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / f"{NAME}.patches.json").write_text(json.dumps(dict(
    bofn7="registered in bench6.make_policies", calphad7=calphad7.installed(), switches=SWITCHES, a7=run8.A7,
    stop_at=STOP_AT, argv=sys.argv[1:]), indent=1))
MEM = OUT / f"{NAME}.mem.jsonl"
MEM.write_text("")
T0, C0 = time.time(), time.process_time()


def _status():
    out = {}
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            k = line.split(":")[0]
            if k in ("VmRSS", "VmHWM", "VmPeak", "VmSize"):
                out[k + "_MB"] = round(int(line.split()[1]) / 1024.0, 1)
    except OSError:
        pass
    return out


def _counts(tw):
    out = {}
    for k, c in tw.campaigns.items():
        cn = getattr(c.policy, "counts", None)
        if isinstance(cn, dict):
            out[k] = {x: cn[x] for x in ("decisions", "picks", "reuse", "reuse_retry", "reuse_cands", "warm", "fit",
                                         "filt_calls") if x in cn}
    return out


_orig_hook = run8._hook


def hook(g):
    if g % 24.0 == 0.0:
        tw = hook.tw
        rec = dict(day=g / 24.0, wall_s=round(time.time() - T0, 1), cpu_s=round(time.process_time() - C0, 1),
                   **_status(), counts=_counts(tw))
        with MEM.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
        if STOP_AT is not None and time.time() >= STOP_AT and g > 0 and not STOPPED:
            STOPPED.update(day=g / 24.0, wall_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                           why="wall-clock deadline (stop_at)", stop_at_epoch=STOP_AT)
            tw.h = g                                     # this simulated day is the run's last
    return _orig_hook(g)


run8._hook = hook
_simulate = run8.B6.simulate


def simulate(cfg, *aa, **kw):
    out, tw = _simulate(cfg, *aa, **kw)
    if out is not None:
        out["mem606"] = dict(**_status(), switches=SWITCHES)
        if STOPPED:
            out["days_run"] = STOPPED["day"]
            out["stopped"] = dict(STOPPED)
            (OUT / f"{NAME}.stopped.json").write_text(json.dumps(STOPPED, indent=1))
    return out, tw


run8.B6.simulate = simulate
if __name__ == "__main__":
    run8.main()
    st = _status()
    (OUT / f"{NAME}.end.json").write_text(json.dumps(dict(**st, wall_s=round(time.time() - T0, 1),
                                                          cpu_s=round(time.process_time() - C0, 1),
                                                          stopped=STOPPED or None, switches=SWITCHES), indent=1))
    print("memory", st, flush=True)
