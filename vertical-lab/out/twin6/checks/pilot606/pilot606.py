"""One job of PR 606's pilot: one run (lab, planner, seed), resumable from a checkpoint, with every round 8 switch on,
the confirmation step and both recommendation rules, and full logs.

    cd vertical-lab
    python out/twin6/checks/pilot606/pilot606.py LAB POLICY SEED DAYS OUT_DIR [hours=H] [confirm=on|off] [opt=value ...]

**The run.** ``bench6.simulate`` as round 8's ``run8.py`` runs it: round 6c, generous stock, the HPC stream at 64x,
the automated lab (``vertical``) on the parallel plan and the conventional lab on the external one, and every switch:

* the engine's ``a7=edge,lots,targets,ids,keyed,routes`` (round 7 and 8: scatter from the part's own settings, a
  design keyed by composition and settings, each seed's own targets, the stream's own ids, every draw keyed to its
  object, the queue rule by the route an action takes);
* round 8's rerun switches: ``bo7._BO7.WARM_GENS = 25``, ``gpbo_ga._Opt.CU_LIQUIDUS_CAP = True`` and porosity refits
  at 5 % growth (``REFIT_GROWTH_BY``, on ``bo7._BO7`` and ``bo7.RandomFiltered``); ``CU_CENSORED`` off;
* ``bofn7`` and PR 606's arms registered (``bofn7.install``, ``arms606.install``), copper's open CALPHAD node with its
  own error for every arm (``calphad7.install``).

**The planners** (``POLICY``): ``gpbo7``, ``gpbo7_score``, ``gpbo7_ei``, ``gpbo7_cal``, ``bofn7``,
``random_filtered``, ``random_uniform``, ``saasbo7``.

**The lab's protocol, the same for every arm** (``twin/confirm606.py``): on days 300 and 330 the three new aluminum
alloys with the largest posterior mean utility under the common models are built and tested again
(``confirm=off`` skips it); on ``confirm606.REC_DAYS`` both recommendation rules are recorded (the largest posterior
mean, and the largest 10th percentile), with the true utility of each for the report. The hooks run at the day's
boundary and save and restore every random state.

**Checkpoints.** ``hours=H`` (default 5.4): a run still going H hours after this job started stops at its next
simulated day's boundary and is saved to ``OUT_DIR/NAME.ckpt.xz`` (``twin/ckpt6.py``, cloudpickle of the twin, its
planners, the hooks' state and every random state); the next job given the same arguments and that file carries on
from that day (to the row an unbroken run gives in step 1's ``gpbo7`` test; up to round-off in general, see Memory). A
stopped job writes ``NAME.status.json`` (``stopped``, the day) and exits 3; a finished one writes the row and exits 0.

**Memory.** ``mem_restart=F`` (default 0.6): at a simulated day's boundary where the process's address space is past
F of its cap (``ulimit -v``, which the workflow sets), the run is saved the same way and the job carries it on in a
fresh process (``os.execv``, same arguments, the job's clock kept in ``P606_T_JOB``). The fully Bayesian arms
(``saasbo7``, ``gpbo7_cal``) gain about 100-200 MB a decision that no Python object holds (step 1's census: no tensor
and no Python allocation grows; torch's own memory does), and a fresh process starts clean. A resumed run keeps its
rules and keyed random draws, but not always every last bit: step 1's ``gpbo7_cal`` test (``step1/memstop606.py``)
matched the unbroken run's picks through decision 21, and then last-bit differences in two simulated measurements
changed 3 of the 8 proposals at decision 22. ``mem_restart=0`` turns it off. Five years (2027-01-01,
y5/mem/mem_y5.md) found what that growth was: garbage in reference cycles (every GPyTorch module is one, through its
own ``load_state_dict`` pre-hook), which only Python's cycle collector frees, and JAX's compilation caches (one
compiled NUTS sampler per row count). ``gc=1`` (default) clears JAX's caches and collects after each planner decision
or refit and each day's hooks, with no decision changed (checked from a day-365 state to day 378); ``mem_stop=F``
(default 0.85) stops and saves a run whose process has needed more than F of its cap, at the gate with ``gate_why:
memory``, rather than let a later day raise.

**Files** (``OUT_DIR``): ``NAME.row.pkl.xz`` (the row), ``NAME.trace.json.xz`` (every design: lots, runs, builds, tests
and the truth beside them; round 7's trace), ``NAME.rec.json`` (both rules at every date, the confirmations sent and
what became of them), ``NAME.mem.jsonl`` (every simulated day: memory, CPU, the planners' counters), ``NAME.status.json``,
``logs_NAME/`` (the planners' decision logs, ``TWIN_ACQOPT_LOG``). The console log is the job's. Everything is
simulated.
"""
import json
import lzma
import os
import pickle
import sys
import time
from pathlib import Path

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x and not x.startswith("--"))
LAB, POLICY, SEED, DAYS, OUT = a[0], a[1], int(a[2]), int(a[3]), Path(a[4])
OUT.mkdir(parents=True, exist_ok=True)
# stage 0 (2026-12-31; README "Stage 0"): ``legacy=1`` runs exactly as the pilot did (its import order, its noise
# handling and recommendation rule), to finish a pilot run; otherwise the planners' noise is ``noise=fixed`` (V1 + V2 +
# V3 inside every model-based planner, ``twin/opt/noisefix606.py``) or ``noise=pilot`` (the pilot's, the labeled
# ablation, whose run name gains ``_pn``), and the lab's recommendation is part 2's rule (``rule=part2``) or the
# pilot's (``rule=pilot``)
LEGACY = kv.pop("legacy", "0") == "1"
NOISE = kv.pop("noise", "pilot" if LEGACY else "fixed")
RULE = kv.pop("rule", "pilot" if LEGACY else "part2")
NAME = kv.pop("name", None) or (f"{LAB}_{POLICY}_s{SEED}" if (NOISE == "fixed" or LEGACY) else
                                f"{LAB}_{POLICY}_pn_s{SEED}")
HOURS = float(kv.pop("hours", "5.4"))
# stage 0: a run past its hours may stop at any hour's step of a simulated day, not only at a day's boundary (``inday``;
# the pilot's ``vertical_gpbo7_cal_s6`` lost six 5.4-hour jobs inside day 359), and ``keep=120,240,365`` keeps the
# run's state at those days (``NAME.dDAY.ckpt.xz``: resumable checkpoints, the last one the year's end)
INDAY = kv.pop("inday", "0" if LEGACY else "1") == "1"
KEEP = tuple(int(x) for x in kv.pop("keep", "").split(",") if x.strip())
# stage 0 (review, 2026-12-31): save the resumable checkpoint every ``save_every`` hours of wall time and carry on in
# this process, so that a run ended at the job's limit inside one long simulated day (run_pack.sh's timeout) loses
# at most that much. 0: off. A save and its reload change nothing (twin/ckpt6.py; stage0/cmp_inday_s0.txt)
SAVE_EVERY = float(kv.pop("save_every", "1.0"))
STOP_H = float(kv.pop("stop_h", "nan"))                # tests only: stop (and save) at the first step at this hour
# five years (2027-01-01): ``gate_rows=G`` stops and saves the run at the first day's boundary at which a model its
# planners hold, or a quantity of the lab's own rows (what the protocol's recommendation and repeat fits use,
# confirm606), has G rows or more, and records ``gate`` in NAME.status.json (the gate of y5/README.md: no fit passes
# ``fit_max`` before the approximation's check has been read; with G = 900, at most about 5 new rows a day and
# refits at 10 % growth, 5 % for porosity, every fit before the stop has under 1,000 rows). Counting the lab's rows
# too (the review of 2027-01-01, finding 1): fitcap606 caps every fit in the process, the protocol's included, and a
# run whose planner fits nothing still fits its lab's protocol models, on rows that may pass 1,000 in years 2-5. 0 (the
# default): off
GATE_ROWS = int(kv.pop("gate_rows", "0"))
# stage 2 (2026-12-31): ``models=K`` saves the planners' fitted models every K simulated days and at the run's end
# (``NAME.models.dDDD.pt.xz``: each model's class, state_dict and training data, found by walking the planner; see
# ``_save_models``). It reads the models and changes nothing in the run. 0: off
MODELS_EVERY = int(kv.pop("models", "0"))
CONFIRM = kv.pop("confirm", "on") == "on"
CONF_DAYS = kv.pop("confirm_days", None)               # tests only: e.g. confirm_days=150,160 (aluminum)
REC_DAYS = kv.pop("rec_days", None)                    # tests only: e.g. rec_days=150,175
A7 = kv.pop("a7", "edge,lots,targets,ids,keyed,routes")
os.environ["TWIN6_DAYS"] = str(DAYS)
os.environ.setdefault("TWIN_ACQOPT_LOG", str(OUT / f"logs_{NAME}"))
T_JOB = float(os.environ.get("P606_T_JOB") or time.time())     # kept across a memory restart (main)
MEM_RESTART = float(kv.pop("mem_restart", "0.6"))
RESTARTS = int(os.environ.get("P606_RESTARTS", "0"))
# five years (2027-01-01; y5/mem/mem_y5.md): every GPyTorch module is in a reference cycle from the moment it is made
# (gpytorch.Module.__init__ registers its own bound method as a load_state_dict pre-hook: module ->
# _load_state_dict_pre_hooks -> _WrappedHook -> bound method -> module). So a model a planner replaces, and every
# acquisition, cache and sample that holds one, is freed only by Python's cycle collector, which runs on counts of
# objects, not bytes: from the automated lab's gpbo7_cal day-365 state, 0.60 GB of tensors were such garbage after one
# day and 0.91 GB after two, and the memory restarts came ever sooner (what step 1 took for torch's own growth).
# ``gc=1`` (the default): a full collection at the hour's step after any planner decision or refit, and after each
# day's protocol hooks. It frees only what nothing can reach and draws no random number, so it changes nothing a run
# computes (checked decision by decision, y5/mem/). It also empties JAX's compilation caches first (``jax.clear_caches``):
# every NUTS fit at a new row count traces and compiles its sampler again, and JAX keeps every version (about 0.4 GB on
# a day of the copper campaign's refits in the same state); a later fit compiles again, to the same program.
# ``gc=0``: off, as every run before it
GC_DEC = kv.pop("gc", "1") == "1"
# ``mem_stop=F`` (default 0.85): at a day's boundary, a run whose process has needed more than F of its address-space cap
# (VmPeak) stops and saves, recorded as at the gate with ``gate_why: memory`` in NAME.status.json, rather than raise on a
# later, larger day. A hosted run stopped so waits for ORC's larger cap (stage2/jobs_s2.py), as the gate's runs do. It
# follows a memory restart (which comes first, at ``mem_restart``), so it acts only on a fresh process's own need. 0: off
MEM_STOP = float(kv.pop("mem_stop", "0.85"))
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "acqopt591" / "round8"))
sys.path.insert(0, ".")
# stage 0 (2026-12-31): the portable pin before numpy loads. Importing the ``twin`` package sets it (twin/repro.py:
# numpy's CPU dispatch, MKL's branch, one thread), which takes effect only if numpy and torch are not yet imported. The
# pilot imported them first (``repro.STATE["late"]`` was True), so its rows depend on the CPU model (plan606.md,
# section 5)
if not LEGACY:
    import twin                                         # noqa: E402,F401
import numpy as np                                      # noqa: E402
import torch                                            # noqa: E402

# five years (2027-01-01; y5/orc/): ``threads=T`` gives torch's algebra T threads (the job sets OMP_NUM_THREADS and the
# BLAS's to T as well); 1, the default, is how every hosted run runs. On ORC each method's T is fixed for all its runs
# and links (y5/orc/README.md): with the pin off, a thread count can move the last bits, as a CPU model does
THREADS = int(kv.pop("threads", "1"))
torch.set_num_threads(THREADS)
from twin import bench6 as B6                          # noqa: E402
from twin import confirm606 as CF                      # noqa: E402
from twin import round6 as R6                          # noqa: E402
from twin.opt import arms606, bo7, bofn7, calphad7, gpbo_ga   # noqa: E402
from twin.opt import noisefix606                       # noqa: E402
import trace8                                          # noqa: E402

noisefix606.set_mode(NOISE)
CF.RULE = RULE

bofn7.install()
arms606.install()
calphad7.install()
CF.install()
# stage 0's new arms and the screen switch (twin/opt/arms_s0.py), when present
SCREEN = kv.pop("screen", "pilot")
try:
    from twin.opt import arms_s0                         # noqa: E402
except ImportError:                                      # pragma: no cover (before stage 0's arms exist)
    arms_s0 = None
if arms_s0 is not None and not LEGACY:                   # legacy=1: the pilot's engine as it ran, without stage 0's arms
    arms_s0.install(screen=SCREEN)
elif SCREEN != "pilot":
    raise SystemExit(f"screen={SCREEN} needs twin/opt/arms_s0.py and no legacy=1")
if CONF_DAYS:
    CF.DAYS = {"flaime_al": tuple(int(x) for x in CONF_DAYS.split(","))}
elif LAB == "conventional":
    # the conventional lab's repeats need longer: a print waits for the weekly shipment to the Utah printer and the
    # bars go out to be tested. Of gpbo7_score's three repeats sent on day 330 (measure/), none was tested by day 365
    # (one built, two never built), and both rules then named an alloy tested once whose true utility is 0. Days 270
    # and 300 there, for every arm; 300 and 330 in the automated lab
    CF.DAYS = {"flaime_al": (270, 300)}
if REC_DAYS:
    CF.REC_DAYS = tuple(int(x) for x in REC_DAYS.split(","))
# five years (2027-01-01; y5/analysis/analysis_y5.md): one campaign to day 1,826 read at years 1, 2, 3 and 5 (days 365,
# 730, 1,096 and 1,826). Past day 365 the lab's protocol repeats itself before each later readout: the repeats on the
# same offsets before it as year 1's (the automated lab 65 and 35 days before, the conventional lab 95 and 65), and both
# recommendation rules every 30 days and on each readout day. Days up to 365 are year 1's exactly, so a five-year run
# is a one-year run until day 365 (y5/horizon/). The engine's own readouts (round 6c's, in the row) gain day 365
READOUTS_Y5 = (365, 730, 1096, 1826)
if DAYS > 365:
    if not CONF_DAYS:
        _off = (65, 35) if LAB == "vertical" else (95, 65)
        CF.DAYS = {k: tuple(sorted(set(v) | {r - o for r in READOUTS_Y5[1:] if r <= DAYS for o in _off}))
                   for k, v in CF.DAYS.items()}
    if not REC_DAYS:
        CF.REC_DAYS = tuple(sorted(set(CF.REC_DAYS) | set(range(395, DAYS + 1, 30)) |
                                   {r for r in READOUTS_Y5 if r <= DAYS}))
    from twin import round6c as _R6C                  # noqa: E402
    _R6C.READOUT_DAYS = tuple(sorted(set(_R6C.READOUT_DAYS) | {365}))
bo7._BO7.WARM_GENS = 25
gpbo_ga._Opt.CU_LIQUIDUS_CAP = True
bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}
bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}
# stage 0 (2026-12-31; stage0/slow/slow606.md): ``fast=1`` installs fast606's cuts to the cost of a gpbo7-family
# decision (twin/opt/fast606.py: the candidate rows of the posterior only, 64 candidates a call). Exact in algebra,
# different in round-off: on the pilot's vertical_gpbo7_cal_s6 at day 359 all 15 picks were the same designs bit for
# bit, at 27x less CPU a decision. Off by default; each acquisition checks itself against BoTorch's own path
FAST = kv.pop("fast", "0") == "1"
# five years (2027-01-01; y5/): ``fast_map=1`` (the default) lets the rows cut serve lists of MAP models too (gpbo7,
# gpbo7_score: fast606.MAP_LISTS); ``fast_map=0`` leaves them on BoTorch's path, as stage 0 ran them
FAST_MAP = kv.pop("fast_map", "1") == "1"
if FAST:
    from twin.opt import fast606                       # noqa: E402
    fast606.MAP_LISTS = FAST_MAP
    fast606.install()
# five years (2027-01-01; y5/): ``prune=1`` (the default) computes ``bo7.Acq``'s pruning for lists with a fully Bayesian
# model one model and one draw at a time (twin/opt/prune606.py: the same points kept, without BoTorch's dense joint
# matrix, which ran out of memory at 1,378 rows); ``prune=0`` leaves it to BoTorch's own function, as stage 0 ran
PRUNE = kv.pop("prune", "1") == "1"
if PRUNE:
    from twin.opt import prune606                      # noqa: E402
    prune606.install()
# five years (2027-01-01; y5/): ``fit_max=M`` is an approximation, labeled: every hyperparameter fit (MAP or NUTS) of
# every model-based planner sees at most M of its model's rows (a keyed uniform subset), and the model is conditioned on
# all its rows (twin/opt/fitcap606.py). Inert while no model has more than M rows. 0 (the default): off, exact
FIT_MAX = int(kv.pop("fit_max", "0"))
if FIT_MAX:
    from twin.opt import fitcap606                     # noqa: E402
    fitcap606.install(FIT_MAX)
# five years (the review of 2027-01-01, finding 3): ``node_cap=K`` caps the network nodes of ``net3``'s planners
# (``pkgfn3_ga``) at K rows, 300 by default (round 3, as stage 0 and round 6 ran). Past its cap a node never rebuilds
# its model (notes/twin_saas6.md section 2.3), so in the automated lab ``pkgfn3_ga`` stopped learning at about day
# 300 for four years. ``node_cap=0``, every five-year run's: no cap, every node keeps every row, as the gpbo7 family's
# GP has since issue 591's audit, with ``fit_max`` capping the fits as for every other planner
from twin.opt import net3 as _net3                      # noqa: E402
NODE_CAP = int(kv.pop("node_cap", "300"))
_net3.NODE_MAX = NODE_CAP
# bofn7 asks for calculations only once its network decides, so that its old start is gpbo7's call for call (step 1:
# one extra planner call on day 52 changed the conventional lab's whole start; bofn7.BOFN7.DEFER_SIMS)
DEFER_SIMS = kv.pop("defer_sims", "1") == "1"
bofn7.BOFN7.DEFER_SIMS = DEFER_SIMS
# and frees each decision's acquisition and network caches when it ends (step 1: they piled up between decisions and
# the automated lab's seed 0 died at the 3.5 GB cap after day 329; bofn7.BOFN7.RELEASE)
bofn7.BOFN7.RELEASE = True
SWITCHES = dict(a7=A7, WARM_GENS=25, CU_LIQUIDUS_CAP=True, REFIT_GROWTH_BY={"log_por": 0.05}, CU_CENSORED=False,
                confirm=dict(on=CONFIRM, days=CF.DAYS, top_k=CF.TOP_K, quant=CF.QUANT), calphad7=calphad7.installed(),
                DEFER_SIMS=DEFER_SIMS, BOFN7_RELEASE=True, noise=NOISE, rule=RULE, legacy=LEGACY, inday=INDAY,
                keep=list(KEEP), save_every=SAVE_EVERY, rec_days=list(CF.REC_DAYS), models=MODELS_EVERY, screen=SCREEN, pin_late=__import__("twin").repro.STATE.get("late"), fast=FAST,
                fast_map=FAST_MAP if FAST else None, prune=PRUNE, fit_max=FIT_MAX, gate_rows=GATE_ROWS,
                pin=os.environ.get("TWIN_PIN", ""), threads=THREADS, node_cap=NODE_CAP, gc=GC_DEC, mem_stop=MEM_STOP)
if POLICY == "gpbo7_cal":
    from twin.opt import calib606                       # step 3's fix (see arms606.GPBO7Cal)
    calib606.use_in_arms606()
    SWITCHES["cal"] = arms606.CAL_NOTE
MEM = OUT / f"{NAME}.mem.jsonl"
CKPT = OUT / f"{NAME}.ckpt.xz"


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
            out[k] = {x: cn[x] for x in ("decisions", "picks", "reuse", "reuse_retry", "warm", "fit", "cond",
                                         "filt_calls", "old_start", "score_rows") if x in cn}
        cr = getattr(c.policy, "confirm_rejected", None)
        if cr:
            out.setdefault(k, {})["confirm_rejected"] = dict(cr)
    return out


def _save_models(tw, day):
    """Stage 2: the planners' fitted models at a day's boundary (``models=K``; ``models606.py``)."""
    import models606
    return models606.save_models(tw.campaigns, OUT / f"{NAME}.models.d{int(day):03d}.pt.xz", NAME, day)


def hooks(tw, g):
    """The lab's protocol at hour ``g`` (a day's boundary): the memory record, the confirmations, the
    recommendations. State lives on the twin (``tw._p606``), so a resumed run carries it on."""
    S = tw.__dict__.setdefault("_p606", dict(rec=[], conf=[], done={}, seen=[], hook_cpu=0.0))
    if g % 24.0 or g in S["seen"]:
        return
    S["seen"].append(g)
    t0 = time.process_time()
    day = g / 24.0
    with MEM.open("a") as fh:
        fh.write(json.dumps(dict(day=day, wall_s=round(time.time() - T_JOB, 1), cpu_s=round(time.process_time(), 1),
                                 **_status(), counts=_counts(tw), gc=_GC["n"], gc_s=round(_GC["s"], 1))) + "\n")
    st = CF._rng_state()
    try:
        if MODELS_EVERY and day > 0 and float(day) == int(day) and int(day) % MODELS_EVERY == 0:
            try:
                _save_models(tw, day)
            except Exception as e:                               # noqa: BLE001 (a record; never stops the run)
                print(f"{NAME}: models at day {day:g} not saved: {e!r}", flush=True)
        if CONFIRM:
            for k, days in CF.DAYS.items():
                if k in tw.campaigns and int(day) in days and float(day) == int(day):
                    done = set(S["done"].get(k, []))
                    try:
                        r = CF.confirm_now(tw.campaigns[k], g, done)
                    except Exception as e:                       # noqa: BLE001 (reported, never stops the run)
                        r = dict(day=day, campaign=k, error=repr(e))
                    S["done"][k] = sorted(int(x) for x in done)
                    S["conf"].append(r)
                    print(f"confirm day {day:g} {k}: " + ", ".join(
                        f"{s['design']} ({s.get('how') or s.get('skipped')})" for s in r.get("sent", [])), flush=True)
        if int(day) in CF.REC_DAYS and float(day) == int(day):
            out = {}
            for k, c in tw.campaigns.items():
                try:
                    out[k] = CF.recommend(c, g)
                except Exception as e:                           # noqa: BLE001
                    out[k] = dict(day=day, error=repr(e))
            S["rec"].append(out)
    finally:
        CF._set_rng_state(st)
    S["hook_cpu"] += time.process_time() - t0


_MEM = dict(stop=False, base_kb=None)
_RUN = dict(stop_at=None, snap=None, kept=set())     # stage 0: the job's deadline, a ``keep`` stop due, the days kept
_GC = dict(key=None, n=0, s=0.0)                     # GC_DEC: the planners' counters at the last collection, count, CPU s


def _dec_key(tw):
    """The campaigns' planner counters that move when a planner decides or refits (GC_DEC)."""
    out = []
    for k, c in sorted(getattr(tw, "campaigns", {}).items()):
        cn = getattr(getattr(c, "policy", None), "counts", None)
        if isinstance(cn, dict):
            out.append(tuple(int(cn.get(x) or 0) for x in ("decisions", "picks", "fit", "cond", "rebuild", "made_fit",
                                                            "reuse", "old_start")))
    return tuple(out)


def _gc_step(tw, g):
    """A full collection of cyclic garbage at this hour's step if a planner decided or refitted since the last one, or
    at a day's boundary (after the protocol's hooks): see GC_DEC. Nothing reachable is touched and no random number is
    drawn."""
    key = _dec_key(tw)
    if key == _GC["key"] and g % 24.0:
        return
    _GC["key"] = key
    import gc
    t0 = time.process_time()
    jx = sys.modules.get("jax")
    if jx is not None:                                   # JAX's compiled NUTS samplers, one per row count (GC_DEC)
        jx.clear_caches()
    gc.collect()
    _GC["n"] += 1
    _GC["s"] += time.process_time() - t0


def _max_rows(tw):
    """The most rows any model held by the campaigns' planners has (their torch modules, found as models606 finds
    them: the planner's own objects, never the lab's)."""
    import models606
    n = 0
    for c in getattr(tw, "campaigns", {}).values():
        for m in models606.module_paths(getattr(c, "policy", None), "policy", {}).values():
            for sub in m.modules():
                ti = getattr(sub, "train_inputs", None)
                if ti is not None and len(ti) and hasattr(ti[0], "shape") and ti[0].dim() >= 2:
                    n = max(n, int(ti[0].shape[-2]))
    return n


def _lab_rows(tw, g):
    """The most rows of any quantity in the lab's own data at hour ``g`` (each campaign's view), as the protocol's fits
    (confirm606's recommendation and repeat models) use them: ``confirm606.rows_with_designs``. If that fails, it
    warns once and counts nothing (the runs are exact, ``fit_max=0``, until approx1 is read, so a missed count holds a
    run later, never caps a fit). Checked: automated ``random_uniform`` s0 has 4 rows at day 120 and 16 at day 190."""
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    n = 0
    for c in getattr(tw, "campaigns", {}).values():
        now = getattr(c, "now_h", None)
        try:
            v = c.view(g)                                  # sets the campaign's clock: put back below (second review)
        finally:
            if now is not None:
                c.now_h = now
        try:
            D, _ = CF.rows_with_designs(c.key, v, AO.Domain(SP.SPACES[c.key]))
            n = max([n] + [len(D.q[q][1]) for q in D.q])
        except Exception as e:                                   # noqa: BLE001 (a count; never stops the run)
            if not _RUN.get("lab_rows_warned"):
                print(f"{NAME}: the lab's rows by quantity not counted ({e!r}); the gate counts the planners' models "
                      f"only", flush=True)
                _RUN["lab_rows_warned"] = True
    return n


def _gate_rows(tw, g):
    st = CF._rng_state()
    try:
        return max(_max_rows(tw), _lab_rows(tw, g))
    finally:
        CF._set_rng_state(st)


def _cap_kb():
    import resource
    soft = resource.getrlimit(resource.RLIMIT_AS)[0]
    return None if soft == resource.RLIM_INFINITY else soft / 1024.0


def _vmsize_kb():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmSize:"):
            return float(line.split()[1])
    return 0.0


def _vmpeak_kb():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmPeak:"):
            return float(line.split()[1])
    return 0.0


def _mem_peak_high():
    """At a day's boundary: has this process needed more than ``MEM_STOP`` of its cap (see MEM_STOP)?"""
    cap = _cap_kb()
    return bool(cap) and _vmpeak_kb() > MEM_STOP * cap


def _mem_high(g):
    """At a day's boundary: is the address space past ``MEM_RESTART`` of the cap, and grown since this process
    started (so that a process whose own start is already that large is not restarted again and again)?"""
    cap = _cap_kb()
    if not MEM_RESTART or cap is None or g % 24.0:
        return False
    v = _vmsize_kb()
    if _MEM["base_kb"] is None:                                   # this process's first boundary
        _MEM["base_kb"] = v
        return False
    return v > MEM_RESTART * cap and v > _MEM["base_kb"] + 0.25 * MEM_RESTART * cap


_run_async = R6.Twin6.run_async


def run_async(self, *aa, **kw):
    orig = self._stop
    g0 = float((self._loop or {}).get("g", 0.0))

    def stop(g):
        hooks(self, g)
        if GC_DEC:
            _gc_step(self, g)                                    # five years: free the cyclic garbage (GC_DEC)
        if orig is not None and KEEP and g > g0 and not g % 24.0 and int(g // 24) in KEEP and \
                int(g // 24) not in _RUN["kept"] and int(g // 24) < DAYS:
            _RUN["snap"] = int(g // 24)                          # stop here, keep a copy, carry on (main); the
            return True                                          # horizon's is the finished twin, kept after the run
        if orig is not None and SAVE_EVERY > 0 and g > g0 and (INDAY or not g % 24.0) and \
                time.time() - _RUN.get("saved_t", T_JOB) >= SAVE_EVERY * 3600.0 and \
                (_RUN["stop_at"] is None or time.time() < _RUN["stop_at"]):
            _RUN["snap"] = "save"                                # save, reload and carry on (main)
            return True
        if orig is not None and orig(g):
            return True
        if orig is not None and INDAY and g > g0 and _RUN["stop_at"] is not None and time.time() >= _RUN["stop_at"]:
            return True                                          # inside a simulated day: saved at this hour's step
        if orig is not None and g > g0 and g >= STOP_H:          # tests: a stop at a given hour (NaN: never)
            return True
        if orig is not None and GATE_ROWS and g > g0 and not g % 24.0 and _gate_rows(self, g) >= GATE_ROWS:
            _RUN["gate"] = round(g / 24.0, 3)                    # five years: the gate (see GATE_ROWS)
            return True
        if orig is not None and RESTARTS < 200 and _mem_high(g):
            _MEM.update(stop=True, day=g / 24.0, vmsize_mb=round(_vmsize_kb() / 1024.0, 1),
                        cap_mb=round(_cap_kb() / 1024.0, 1))
            return True
        if orig is not None and MEM_STOP and g > g0 and not g % 24.0 and _mem_peak_high():
            _RUN["gate"], _RUN["gate_why"] = round(g / 24.0, 3), "memory"   # five years: see MEM_STOP
            _RUN["mem_stop"] = dict(vmpeak_mb=round(_vmpeak_kb() / 1024.0, 1), cap_mb=round(_cap_kb() / 1024.0, 1))
            return True
        return False

    self._stop = stop
    try:
        return _run_async(self, *aa, **kw)
    finally:
        self._stop = orig


R6.Twin6.run_async = run_async


def _r6f(tw):
    try:
        from twin import round6c as R6C
        return R6C.report6f(tw) if (tw.r6c.get("uncap") or tw.r6c.get("think")) else None
    except Exception as e:                                       # noqa: BLE001
        return dict(error=repr(e))


def _fast_log(stopped):
    """Stage 0: fast606's counters for this process (fast and BoTorch-path calls, fallbacks, checks, mismatches,
    the largest differences seen), one line a process in NAME.fast.jsonl, so a hosted run shows whether its cut ever
    fell back or disagreed with BoTorch's own path."""
    if not FAST and not PRUNE and not FIT_MAX and not GC_DEC:
        return
    try:
        rec = dict(stopped=bool(stopped), t=round(time.time(), 1), **(fast606.STATS if FAST else {}))
        if PRUNE:                                    # five years: prune606's counters beside them (``prune_*``)
            rec.update({f"prune_{k}": v for k, v in prune606.STATS.items()})
        if FIT_MAX:                                  # and fitcap606's (``fitcap_*``: capped fits, largest model)
            rec.update({f"fitcap_{k}": v for k, v in fitcap606.STATS.items()})
        rec.update(gc_n=_GC["n"], gc_cpu_s=round(_GC["s"], 2))     # five years: GC_DEC's collections in this process
        with (OUT / f"{NAME}.fast.jsonl").open("a") as fh:
            fh.write(json.dumps(rec, default=float) + "\n")
    except Exception as e:                                       # noqa: BLE001 (a record; never stops the run)
        print(f"{NAME}: fast606 counters not written: {e!r}", flush=True)


def _write_status(state, info, wall, cpu):
    """``NAME.status.json``, written whole or not at all (a temporary file, then a rename): ``stopped`` with the day of
    the newest save. Written at every save, not only when the job stops the run itself, so a run its job ends from
    outside (stage 2's step limit, ``run_pack_s2.sh``) is still recorded at its last save, not as never started or at
    an older link's day (stage 2's review, 2026-12-31)."""
    p = OUT / f"{NAME}.status.json"
    tmp = p.with_name(p.name + ".tmp")
    extra = dict(gate=_RUN["gate"]) if _RUN.get("gate") is not None and state == "stopped" else {}
    if extra and _RUN.get("gate_why"):                     # five years: ``memory`` for a MEM_STOP stop
        extra.update(gate_why=_RUN["gate_why"], mem_stop=_RUN.get("mem_stop"))
    tmp.write_text(json.dumps(dict(status=state, day=info["day"], bytes=info.get("bytes"),
                                   segments=info.get("segments"), job_wall_s=round(wall, 1), job_cpu_s=round(cpu, 1),
                                   **extra, **_status()), indent=1))
    os.replace(tmp, p)


# five years (the review of 2027-01-01, finding 8): a run's options and code are pinned at its first start
# (``NAME.pin.json``) and checked at every resume, so that a later dispatch (``fast=0``, ``commit=SHA``) cannot switch a
# run under way. The options that shape its rows must match, and so must the commit (and twin/'s tree, clean). The one
# change allowed is the gate's release: a run started gated and exact (``gate_rows=G fit_max=0``) resumes without the
# gate, with ``fit_max`` 1000 (approx1 passed) or 0. Anything else exits 4 with the differences, before the run moves;
# ``P606_REPIN=1`` accepts a deliberate change and records it in the pin's ``changes``. A resume with no pin file (a
# state copied in by a check or ORC's timing test) pins what it runs with. Threads, hours, saves, memory restarts and
# ``keep`` are how a run is carried, not what it computes, and are recorded, not pinned (so are ``gc`` and ``mem_stop``)
PIN = OUT / f"{NAME}.pin.json"
PIN_KEYS = ("a7", "noise", "rule", "legacy", "screen", "fast", "fast_map", "prune", "node_cap", "DEFER_SIMS",
            "BOFN7_RELEASE", "WARM_GENS", "CU_LIQUIDUS_CAP", "REFIT_GROWTH_BY", "CU_CENSORED", "confirm", "rec_days",
            "calphad7", "cal", "pin", "pin_late")
PIN_EXIT = 4


def _pin_now():
    j = json.loads(json.dumps(SWITCHES, default=str))
    return dict(name=NAME, lab=LAB, policy=POLICY, seed=SEED, days=DAYS, opts=j, code=B6._code(),
                carried=dict(threads=THREADS, hours=HOURS, save_every=SAVE_EVERY, mem_restart=MEM_RESTART, gc=GC_DEC,
                             mem_stop=MEM_STOP),
                t_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


def _pin_diff(old, new):
    """The differences between a run's pin and what this link would run with (empty: the same run)."""
    bad = []
    js = lambda x: json.dumps(x, sort_keys=True)
    for k in ("lab", "policy", "seed", "days"):
        if old.get(k) != new.get(k):
            bad.append(f"{k}: {old.get(k)!r} -> {new.get(k)!r}")
    o, n = old.get("opts") or {}, new["opts"]
    for k in PIN_KEYS:
        if js(o.get(k)) != js(n.get(k)):
            bad.append(f"{k}: {o.get(k)!r} -> {n.get(k)!r}")
    fo, go, fn, gn = o.get("fit_max", 0), o.get("gate_rows", 0), n.get("fit_max", 0), n.get("gate_rows", 0)
    if (fo, go) != (fn, gn) and not (go and not fo and not gn):
        bad.append(f"fit_max/gate_rows: {fo}/{go} -> {fn}/{gn} (only a run started gated and exact may be released "
                   f"from the gate, to fit_max 1000 or 0)")
    co, cn = old.get("code") or {}, new["code"]
    for k in ("commit", "twin_tree"):
        if co.get(k) and cn.get(k) and co[k] != cn[k]:
            bad.append(f"{k}: {co[k][:12]} -> {cn[k][:12]}")
    # a run started on a clean twin/ may not resume on a changed one (a run started on a changed tree, only ever a
    # local one, is recorded as such and not refused: nothing pins what it ran)
    if cn.get("twin_dirty") and co.get("twin_dirty") is False:
        bad.append("twin/ differs from its commit")
    return bad


def _pin(resumed):
    """Writes the pin at a fresh start, checks it at a resume (see ``PIN``); returns an exit code or None."""
    new = _pin_now()
    if not resumed or not PIN.exists():
        new["changes"] = [] if not resumed else [dict(t_utc=new["t_utc"], what="pinned at a resume: no pin file")]
        _write_json(PIN, new)
        return None
    old = json.loads(PIN.read_text())
    bad = _pin_diff(old, new)
    if bad and os.environ.get("P606_REPIN") != "1":
        print(f"{NAME}: REFUSED: this link would change the run under way ({'; '.join(bad)}). Resume it with the "
              f"options and commit it started with (NAME.pin.json), restart it from day 0, or set P606_REPIN=1 to "
              f"accept the change on the record", flush=True)
        return PIN_EXIT
    ch = list(old.get("changes") or [])
    o, n = old.get("opts") or {}, new["opts"]
    if (o.get("fit_max"), o.get("gate_rows")) != (n.get("fit_max"), n.get("gate_rows")) or bad:
        ch.append(dict(t_utc=new["t_utc"], what="released from the gate" if not bad else "P606_REPIN=1",
                       diff=bad, fit_max=n.get("fit_max"), gate_rows=n.get("gate_rows"),
                       commit=new["code"].get("commit")))
    if old.get("carried") != new["carried"]:
        ch.append(dict(t_utc=new["t_utc"], what="carried differently", carried=new["carried"]))
    if (old.get("code") or {}).get("commit") and not new["code"].get("commit"):
        ch.append(dict(t_utc=new["t_utc"], what="commit unknown at this resume (no git?): not checked"))
    if bad or ch != list(old.get("changes") or []):
        keep = dict(old) if not bad else dict(new)
        keep["opts"] = dict(old.get("opts") or {}, fit_max=n.get("fit_max"), gate_rows=n.get("gate_rows")) \
            if not bad else n
        keep["carried"] = new["carried"]
        keep["changes"] = ch
        _write_json(PIN, keep)
    return None


def _write_json(p, obj):
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, default=str))
    os.replace(tmp, p)


def main():
    cfg = B6._cfg(LAB, "parallel" if LAB == "vertical" else "external", POLICY, "generous", SEED, r6c=True,
                  **(dict(a7=A7) if A7 not in ("", "none") else {}), **kv)
    stop_at = T_JOB + HOURS * 3600.0
    _RUN["stop_at"] = stop_at
    _RUN["kept"] = {int(p.name.split(".d")[-1].split(".")[0]) for p in OUT.glob(f"{NAME}.d*.ckpt.xz")}
    resumed = CKPT.exists()
    rc = _pin(resumed)
    if rc is not None:
        return rc
    print(f"{NAME}: {'resuming from ' + str(CKPT) if resumed else 'fresh'}; stop at {HOURS} h; memory restart at "
          f"{MEM_RESTART:g} of the cap ({_cap_kb() and round(_cap_kb() / 1024.0)} MB; restarts so far {RESTARTS}); "
          f"switches {SWITCHES}", flush=True)
    t0, c0 = time.time(), time.process_time()
    _RUN["saved_t"] = time.time()
    while True:
        _RUN["snap"] = None
        out, tw = B6.simulate(cfg, ckpt=str(CKPT), stop_at=stop_at)
        if out is None and _RUN["snap"] == "save":
            _RUN["saved_t"] = time.time()
            _write_status("stopped", tw, time.time() - t0, time.process_time() - c0)
            print(f"{NAME}: saved at day {tw['day']} ({tw['bytes']} bytes) and carried on", flush=True)
            continue
        if out is None and _RUN["snap"] is not None:
            _RUN["saved_t"] = time.time()
            # a day in ``keep``: the saved state is copied and the run carries on from it in this process (a resumed
            # run is the same run: twin/ckpt6.py)
            import shutil
            day = _RUN["snap"]
            shutil.copyfile(CKPT, OUT / f"{NAME}.d{day}.ckpt.xz")
            _RUN["kept"].add(day)
            _write_status("stopped", tw, time.time() - t0, time.process_time() - c0)
            print(f"{NAME}: kept the state at day {day} ({tw['bytes']} bytes)", flush=True)
            continue
        break
    wall, cpu = time.time() - t0, time.process_time() - c0
    _fast_log(out is None)
    if out is None and _MEM["stop"] and time.time() < stop_at - 600.0:
        # saved for memory, with time left: carry on in a fresh process within this job (see Memory above)
        info = tw
        print(f"{NAME}: day {info['day']:g}: address space {_MEM['vmsize_mb']} MB of the {_MEM['cap_mb']} MB cap "
              f"(over {MEM_RESTART:g}); saved ({info['bytes']} bytes, {wall:.0f} s in this process) and carried on in "
              f"a fresh one (restart {RESTARTS + 1})", flush=True)
        with (OUT / f"{NAME}.restarts.jsonl").open("a") as fh:
            fh.write(json.dumps(dict(restart=RESTARTS + 1, day=info["day"], vmsize_mb=_MEM["vmsize_mb"],
                                     cap_mb=_MEM["cap_mb"], bytes=info["bytes"], wall_s=round(wall, 1),
                                     cpu_s=round(cpu, 1), job_wall_s=round(time.time() - T_JOB, 1),
                                     **_status())) + "\n")
        _write_status("stopped", info, wall, cpu)
        os.environ["P606_T_JOB"] = repr(T_JOB)
        os.environ["P606_RESTARTS"] = str(RESTARTS + 1)
        sys.stdout.flush()
        sys.stderr.flush()
        os.execv(sys.executable, list(getattr(sys, "orig_argv", [sys.executable] + sys.argv)))
    if out is None:                                             # stopped and saved
        info = tw
        _write_status("stopped", info, wall, cpu)
        why = f" at the gate ({GATE_ROWS} rows in a model or the lab's own rows)" if _RUN.get("gate") is not None else ""
        if _RUN.get("gate_why") == "memory":
            why = (f" at the gate for memory: this process needed {_RUN['mem_stop']['vmpeak_mb']} MB of its "
                   f"{_RUN['mem_stop']['cap_mb']} MB cap (over {MEM_STOP:g}; it carries on with a larger cap)")
        print(f"{NAME}: stopped at day {info['day']}{why} and saved ({info['bytes']} bytes)", flush=True)
        return 3
    S = tw.__dict__.get("_p606", {})
    for k, c in out["campaigns"].items():
        print(k, "best_new", c["best_new"], "tested", c["n_new_alloys"], flush=True)
    row_tmp = OUT / f"{NAME}.row.pkl.xz.part"
    with lzma.open(row_tmp, "wb") as fh:
        pickle.dump(out, fh)
    tr = dict(cfg=cfg, run_id=B6.run_id(cfg), timing=out.get("timing"), cpu_hook_s=round(S.get("hook_cpu", 0.0), 1),
              keyed7=tw.keyed_report() if hasattr(tw, "keyed_report") else None, r6f=_r6f(tw), switches=SWITCHES,
              campaigns={k: trace8.trace_campaign(c) for k, c in tw.campaigns.items()})
    with lzma.open(OUT / f"{NAME}.trace.json.xz", "wt") as fh:
        json.dump(tr, fh, default=str)
    g_end = float(DAYS) * 24.0
    outcome = {}
    for k, c in tw.campaigns.items():
        recs = [r for r in S.get("conf", []) if r.get("campaign") == k]
        if recs:
            try:
                outcome[k] = CF.outcome(c, recs, g_end)
            except Exception as e:                               # noqa: BLE001
                outcome[k] = dict(error=repr(e))
    cpu_run = sum(x["cpu_seconds"] for x in out["timing"].get("segments", [])) or out["timing"]["cpu_seconds"]
    (OUT / f"{NAME}.rec.json").write_text(json.dumps(dict(name=NAME, cfg=cfg, switches=SWITCHES, rec=S.get("rec"),
                                                          confirm=S.get("conf"), outcome=outcome,
                                                          cpu_hook_s=round(S.get("hook_cpu", 0.0), 1),
                                                          cpu_run_s=round(cpu_run, 1)), indent=1, default=str))
    # the row is the mark of a finished run (jobs606.status, run_pack_s2.sh): renamed into place last, whole, after
    # the files that describe it (stage 2's review, 2026-12-31)
    os.replace(row_tmp, OUT / f"{NAME}.row.pkl.xz")
    st_tmp = OUT / f"{NAME}.status.json.tmp"
    st_tmp.write_text(json.dumps(dict(status="done", day=DAYS, timing=out.get("timing"), **_status()), indent=1))
    os.replace(st_tmp, OUT / f"{NAME}.status.json")
    print("written", NAME, "cpu_run_s", round(cpu_run, 1), "hook", round(S.get("hook_cpu", 0.0), 1), _status(),
          flush=True)
    if MODELS_EVERY and not (OUT / f"{NAME}.models.d{DAYS:03d}.pt.xz").exists():
        try:
            _save_models(tw, DAYS)
        except Exception as e:                                   # noqa: BLE001
            print(f"{NAME}: models at the end not saved: {e!r}", flush=True)
    if DAYS in KEEP and DAYS not in _RUN["kept"]:
        # the year's end: the finished twin, for the checks on saved states (not resumable: the run is over)
        from twin import ckpt6
        n = ckpt6.save(str(OUT / f"{NAME}.d{DAYS}.ckpt.xz"), dict(run_id=B6.run_id(cfg), days=DAYS, tw=tw, final=True))
        print(f"{NAME}: kept the finished state at day {DAYS} ({n} bytes)", flush=True)
    if CKPT.exists():
        CKPT.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main())
