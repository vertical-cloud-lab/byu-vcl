"""PR 606's five-year campaign (formerly stage 2) on GitHub-hosted runners, and its ORC share: the job list, its
packs, each run's arguments, the ledger that carries the campaign from one dispatch to the next, the summary, and the
stop rules. **Not started**: nothing here has been dispatched (PR 606). Everything it runs is simulated.

    cd vertical-lab
    S2=out/twin6/checks/pilot606/stage2
    python $S2/jobs_s2.py packs   [--version full|cheaper] [--groups a,b] [--only NAME,...] [--ledger L.json]
                                  [--fresh NAME,...|failed]     # runs to restart from day 0 (after a fix)
    python $S2/jobs_s2.py table   [same]                    # markdown: runs, packs, CPU-h at the five-year prices
    python $S2/jobs_s2.py names   [same]                    # JSON list of the runs selected (not done, by the ledger)
    python $S2/jobs_s2.py spec NAME                         # LAB POLICY SEED DAYS MEM_KB OPT=VALUE ...
    python $S2/jobs_s2.py orc     [--version ...]           # JSON: the runs that go to ORC (y5/orc/)
    python $S2/jobs_s2.py status DIR                        # each run directory: done, stopped (day), none
    python $S2/jobs_s2.py collect DIR OUT.json              # one record per finished run (jobs606.collect)
    python $S2/jobs_s2.py checks DIR OUT.json               # the stop rules' inputs, per run directory
    python $S2/jobs_s2.py ledger OLD.json|- REC_DIR RUN_ID PLANNED.json OUT.json [--version ...]
    python $S2/jobs_s2.py summary LEDGER.json               # markdown: finished, stopped, failed, refused, missing, ...
    python $S2/jobs_s2.py verdict LEDGER.json [--tests ok|failed|none] [--ack NAME,...]   # the stop rules; exit 1
                                                            # if any holds for a run a person hasn't acknowledged
    python $S2/jobs_s2.py progress OLD.json|- NEW.json      # exit 0 if the dispatch moved any run on, else 1

**One campaign to day 1,826** (2027-01-01; Sterling: "go beyond a year (ideally closer to 3-5) and don't restrict
budget"). Every run aims for five years from day 0 and is read at years 1, 2, 3 and 5 (days 365, 730, 1,096 and 1,826)
from the same run; this replaces stages 2, 3, 4 and 5. A run is ``pilot606.py LAB POLICY SEED 1826 DIR`` with the
planners' new noise handling and part 2's rule (the defaults), named ``LAB_POLICY_sSEED`` (a screen case
``LAB_POLICY_SCREEN_sSEED``), so a seed's runs share their start, targets and keyed draws across methods (the pairing).
Nothing before day 365 depends on the horizon (y5/horizon/).

**Methods.** ``full``: the twin's 12 (all but the authors' pKGFN); ``cheaper``: the 7 core ones (both random
searches, ``tiered``, ``expert``, ``gpbo7``, ``saasbo7``, ``bofn7``). 32 seeds of every method in both labs. The
screen right and wrong (plan606.md section 4, formerly stage 5): ``tiered``, ``expert``, ``gpbo7`` and
``random_uniform`` under ``screen=right`` and ``screen=wrong``, 16 seeds, both labs, at the same horizons.

**Where.** GitHub-hosted runners: the conventional lab, and the automated lab's methods without a model of their own
to fit at scale (``random_uniform``, ``tiered``, ``expert``) and ``random_filtered``. ORC (``orc`` below; y5/orc/):
the automated lab's model-based planners from seed 2 on, whose decisions cost hours a simulated day by year 3 on one
core (y5/README.md). Seeds 0 and 1 of every method, both labs, are the first wave, on hosted runners.

**Groups.** ``wave1``: seeds 0 and 1 of every method in both labs, and of the screen cases; ``conv``: the conventional
lab's seeds 2-31; ``conv_screen``: its screen cases' seeds 2-15; ``auto``: the automated lab's hosted methods, seeds
2-31; ``auto_screen``: their screen cases' seeds 2-15; ``approx1``: the check of the approximation ``fit_max``
(below), one year, automated lab, 32 pairs each of ``gpbo7``, ``gpbo7_cal``, ``bofn7`` and (since 2027-01-01)
``saasbo7``; ``orc``: ORC's runs (never dispatched here; ``jobs_s2.py orc``); ``selftest``
(only when named): two 20-day runs, to try the machinery. ``all``: every hosted group (all but ``orc`` and
``selftest``). **Blank groups** (2027-01-01, ``groups_for``): on a resume, the groups the campaign's last dispatch
named, which the ledger keeps (``groups``); a ledger without them, written before this rule, is refused, and so is a
first dispatch with blank groups. Until then blank meant every hosted group, so a self-test resumed with blank groups
planned the whole campaign (runs 53117259754 to 53129453063: 532 runs in tiny slices, none past day 31, none used).

**Options every five-year run gets.** ``fast`` from the dispatch (``S2_FAST``, 1 by default: fast606's cut for the
lists with a fully Bayesian model, as stage 0 adopted it); ``fast_map=0`` in every run of the job list, hosted and ORC
(2027-01-01: standard BO and the other MAP planners on BoTorch's own path, no MAP cut; Sterling wants no shortcuts and
has put no limit on budget; the cut stays in ``twin/opt/fast606.py`` but no run uses it); ``prune=1`` (prune606, exact); ``node_cap=0`` (``pkgfn3_ga``'s network nodes keep every
row, as every other planner's models do: at round 3's 300-row cap a node stops learning for good, review finding 3);
``fit_max``: ``0`` while the dispatch says ``gate``,
then the dispatch's choice (fitcap606's ``1000``, the labeled approximation, or ``0``); ``models=30``;
``keep=120,240,365,730,1096`` for seeds 0 and 1 (resumable states for checks on saved states; the finished day 1,826
is kept as the run's end); ``save_every=1``. **The gate** (the dispatch's ``fit_max``, ``S2_FIT_MAX``): while it
is ``gate``, every five-year run gets ``fit_max=0`` and ``gate_rows=900``: it stops and saves at the first day's
boundary at which one of its planners' models, or a quantity of the lab's own rows (what the protocol's
recommendation and repeat fits use), has 900 rows (the planners' models about day 430 to 520: the largest has about
460 to 600 rows at day 365 and gains about 3 to 4.3 a day; the lab's rows about day 585 in the automated lab's
``random_uniform``; the conventional lab never: about 650 rows at most by day 1,826; refits at 10 % growth, 5 % for
porosity, keep every fit before it under 1,000 rows), and waits there (not planned again). Once ``approx1`` has been
read: ``1000`` if it passed (they carry on with the cap, every fit in the process: planners' and protocol's alike),
``0`` if it showed harm (they carry on exact, which they have been from day 0). ``exact=saasbo7`` in the dispatch's
``tuning`` (``S2_FIT_EXACT``, 2027-01-01) keeps ``saasbo7`` exact beside ``1000``, if its own 32 pairs in approx1 do
not pass. Until 2027-01-01 only the automated
model-based runs were gated, with ``fit_max=1000``: fitcap606 caps every fit in a process, so the protocol's fits in
ungated runs (their lab's protocol fits pass 1,000 rows in years 2-5, whatever the planner) would have been capped before
approx1 was read (the review of 2027-01-01, finding 1).

**Packs.** Two runs a job, one per physical core of a hosted runner (4 vCPUs on 2 cores, 16 GB), as in stage 0: the
runs with the most CPU left first, two of the same lab and method together where they can be. At most 256 packs a
dispatch (GitHub's limit on a matrix); the rest wait for the next dispatch. ``SOLO`` runs (2027-01-01, y5/mem/mem_y5.md)
have a job to themselves and a 14 GiB cap (``SOLO_KB``): the first wave's automated ``gpbo7_cal``, whose decisions
between day 365 and the gate need more than half a runner, its automated ``gpbo7`` and ``gpbo7_score``, whose
candidates on BoTorch's own path (``fast_map=0``) need 4.3 GB at 900 rows, and every hosted ``saasbo7`` run, in both labs, five-year
and ``approx1`` alike (``SOLO_POL``; Sterling, 2027-01-01: SAASBO gets as much memory as it needs): automated
``saasbo7`` seed 0 reached 8.0 GB of address space at 395 rows on day 339 (checks606 ``saasbo7_day0``).

**Memory** (pilot606's ``gc`` and ``mem_stop``, both on in every run). A run that has needed more than 85 % of its cap
stops and saves at a day's boundary, at the gate with ``gate_why: memory``, rather than raise on a later, larger day. It
is held here whatever the dispatch's ``fit_max`` (``at_gate``) and carries on at ORC's larger cap (``orc606.sh import``;
y5/orc/), as the first wave's automated model-based runs do from the gate.

**The ledger** (``stage2-ledger``, carried from dispatch to dispatch): each run's state (``done``, ``stopped`` at a day,
``failed``, ``refused``, ``missing``: planned but no record came back, as when GitHub loses a runner, or ``none``: not
yet planned), the dispatch whose artifact ``stage2-NAME`` holds its newest directory (``where``), its CPU so far, and
its history. A dispatch plans every selected run that is not done, failed or refused; ``missing`` runs carry on from
their last good artifact.
"""
import json
import lzma
import os
import pickle
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
sys.path.insert(0, str(PILOT))                       # jobs606 (status, collect)
sys.path.insert(1, str(PILOT.parents[3]))            # vertical-lab, for twin (checks: a finished run's row)
import jobs606 as J6                                 # noqa: E402

LABS = ("vertical", "conventional")
TWIN12 = ("random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei",
          "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
CORE7 = ("random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "saasbo7", "bofn7")
MAIN4 = ("gpbo7", "bofn7", "expert", "random_filtered")
MODEL_BASED = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
# the automated lab's methods that stay on hosted runners for five years; every other automated one goes to ORC
AUTO_HOSTED = ("random_uniform", "random_filtered", "tiered", "expert")
# the methods whose planners fit models (every five-year run is gated since 2027-01-01: the protocol's fits too)
FITS = MODEL_BASED + ("random_filtered",)
SCREEN_ARMS = ("tiered", "expert", "gpbo7", "random_uniform")
SCREENS = ("right", "wrong")
# the arms with no old start: every design they test is their own, inside the mineral-burden cap since fault 2. The
# others first make the old planner's start (``OLD_START``; ``tiered`` and ``pkgfn3_ga`` its eight designs), which is
# not capped and is the same for all of them within a seed: in stage 0 every such arm of a lab and seed tested the same
# over-cap designs (e.g. conventional seed 1: designs 49, 54, 60 and 66), and the planners' own score gives them 0
NO_OLD_START = ("random_uniform", "random_filtered", "expert")
RESTARTS_MAX = 500                                   # stage 0's automated gpbo7 needed up to 30 memory restarts a year
DAYS = 1826
YEAR1 = 365
READOUTS = (365, 730, 1096, 1826)
KEEP5 = "120,240,365,730,1096"
FIT_MAX = 1000
FIT_MAX_CHECK = 100                                  # approx1: the cap scaled down so that each fit sees year 5's share of the
#                                                     rows by day 365 (100 of 464-591, 17-22 %; review finding 2)
GATE_ROWS = 900                                      # the gate: a run stops when a model of its planners has 900 rows
MAP_KB, FB_KB = 6000000, 8000000                     # a run's address-space cap (two runs share a 16 GB runner)
BIG_KB = ("gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
SLOTS = 2
# five years (2027-01-01, y5/mem/mem_y5.md): runs with a hosted job to themselves and SOLO_KB: the first wave's automated
# gpbo7_cal (its decisions at 900 rows need more than FB_KB; the gate is hosted's last day for it), and every hosted
# run of the methods in SOLO_POL, whatever the lab or horizon (saasbo7: 8.0 GB at 395 rows, checks606 saasbo7_day0,
# and a hosted runner has 16 GB; a run that still needs more stops at 85 % of the cap and carries on at ORC)
# and the first wave's automated gpbo7 and gpbo7_score, on BoTorch's own path since fast_map=0: one pick's 256
# candidates at 900 rows peaked at 4.34 GB of address space in a fresh process (y5/mem/runs/map900_botorch), 74 % of
# MAP_KB before the rest of a run's process, against mem_stop's 85 % (gpbo7_ei's qLogEI is unchanged: no baseline)
SOLO = (("vertical", "gpbo7_cal"), ("vertical", "saasbo7"), ("vertical", "gpbo7"), ("vertical", "gpbo7_score"))
SOLO_POL = ("saasbo7",)
SOLO_KB = 14 * 1048576
MAX_PACKS = 256
MODELS_EVERY = 30
GROUPS = ("wave1", "conv", "conv_screen", "auto", "auto_screen", "approx1", "orc", "selftest")
DEFAULT = ("wave1", "conv", "conv_screen", "auto", "auto_screen", "approx1")
FAST = os.environ.get("S2_FAST", "1") != "0"
# the gate (y5/README.md), the dispatch's ``fit_max`` (S2_FIT_MAX): ``gate`` until approx1 has been read (every
# five-year run has fit_max=0 and stops and saves at 900 rows in a planner's model or the lab's own rows, and waits);
# then ``1000`` (approx1 passed: they carry on with the cap) or ``0`` (harm: they carry on exact, as they were from
# day 0). One value for every run of a campaign from then on
FIT_MODE = os.environ.get("S2_FIT_MAX", "gate")
if FIT_MODE not in ("gate", "1000", "0"):
    raise SystemExit(f"S2_FIT_MAX={FIT_MODE}: gate, 1000 or 0")
FITCAP_OK = FIT_MODE == "1000"
# methods kept exact beside fit_max=1000 (the dispatch's ``tuning`` exact=..., S2_FIT_EXACT; 2027-01-01): approx1 tests
# saasbo7 on its own, and if it does not pass it runs with fit_max=0 whatever the others' verdict (y5/approx/approx_y5.py)
FIT_EXACT = tuple(x for x in os.environ.get("S2_FIT_EXACT", "").split(",") if x)
if any(x not in ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga",
                 "random_filtered", "random_uniform", "tiered", "expert") for x in FIT_EXACT):
    raise SystemExit(f"S2_FIT_EXACT={','.join(FIT_EXACT)}: methods of the twin")


def fit_max_of(pol):
    """A five-year run's fit_max: 1000 once approx1 passed (the dispatch's fit_max), unless its method is kept exact."""
    return FIT_MAX if FIT_MODE == "1000" and pol not in FIT_EXACT else 0

# year 1's prices (plan/costs_s0.json, written by plan/reprice_s0.py): a run's year-1 CPU-h, mean and high end
_COSTS = json.loads((PILOT / "plan" / "costs_s0.json").read_text())["year1"]
PRICE = {tuple(k.split("|")): (v["h"], v["run_hi"]) for k, v in _COSTS.items()}
# five years' prices (y5/cost/costs_y5.json, written by y5/cost/project_y5.py): CPU-h by readout day, mean and high
_Y5 = PILOT / "y5" / "cost" / "costs_y5.json"
PRICE5 = {}
if _Y5.exists():
    for k, v in json.loads(_Y5.read_text())["runs"].items():
        PRICE5[tuple(k.split("|"))] = v
# the share of a year's CPU spent by each day, from the full-year check (stage0/results/runs/vertical_*_s0): the slow
# automated planners' curve, to project a stopped run's year (stop rule 7, year 1)
CURVE = {
    "gpbo7_cal": {30: 0.0064, 60: 0.0129, 90: 0.0194, 120: 0.0259, 150: 0.0382, 180: 0.0635, 210: 0.0899,
                  240: 0.1502, 270: 0.2451, 300: 0.3741, 330: 0.6179, 365: 1.0},
    "bofn7": {30: 0.0013, 60: 0.0027, 90: 0.004, 120: 0.0054, 150: 0.0081, 180: 0.0139, 210: 0.0214, 240: 0.0583,
              270: 0.0858, 300: 0.2035, 330: 0.4838, 365: 1.0},
}
DECIDE_BY = {"vertical": 200, "conventional": 365}  # stop rule 2: a model-based planner's first aluminum decision
CURVE_OF = {"gpbo7_cal": "gpbo7_cal", "saasbo7": "gpbo7_cal", "bofn7": "bofn7", "bofn7_noreuse": "bofn7",
            "pkgfn3_ga": "bofn7"}


def arms(version):
    if version not in ("full", "cheaper"):
        raise SystemExit(f"unknown version {version}: full or cheaper")
    return TWIN12 if version == "full" else CORE7


def _branch(p5, key, pol=None):
    """costs_y5.json's prices for the dispatch's branch: every fit exact once approx1 has sent the runs to
    ``fit_max=0`` (``cpu_h_exact``: the planner's fits and the lab's own protocol fits on all rows, review finding 4),
    or for a method kept exact (``FIT_EXACT``), else every fit on at most 1,000 rows (``cpu_h``; while the gate holds
    the runs stop at 900 rows, where the two agree)."""
    return p5.get(key + "_exact") or p5[key] if FIT_MODE == "0" or pol in FIT_EXACT else p5[key]


def price(lab, pol, days=DAYS):
    """A run's CPU-h to ``days`` (mean, high end): five years' projection where there is one, else year 1's price."""
    p5 = PRICE5.get((lab, pol))
    if p5 and days > YEAR1:
        d = str(min(READOUTS, key=lambda r: abs(r - days)))
        return _branch(p5, "cpu_h", pol)[d], _branch(p5, "cpu_h_hi", pol)[d]
    h, hi = PRICE.get((lab, pol), (0.05, 0.1))
    return h, hi


def gated(lab, pol):
    """A five-year run that stops and saves at the gate while the dispatch says ``gate``: every one since 2027-01-01
    (finding 1 of the review: the protocol's fits on the lab's own rows are capped too, whatever the planner; the
    conventional lab never reaches 900 rows, about 650 at most by day 1,826, so its runs never stop there)."""
    return FIT_MODE == "gate"


def _job(group, lab, pol, seed, days=DAYS, extra=None, screen=None, where="hosted"):
    name = f"{lab}_{pol}" + (f"_{screen}" if screen else "") + f"_s{seed}" + (f"_d{days}" if days != DAYS else "")
    # fast_map=0 (2027-01-01): every run, every horizon, hosted and ORC: the MAP lists (gpbo7, gpbo7_score) on
    # BoTorch's own path; fast606's cut serves only the lists with a fully Bayesian model (gpbo7_cal, saasbo7)
    opts = {"name": name, "fast": "1" if FAST else "0", "fast_map": "0",
            "models": str(MODELS_EVERY if days >= 60 else 10)}
    if days == DAYS:
        # node_cap=0: net3's network nodes (pkgfn3_ga) keep every row, as every other planner's models do (review
        # finding 3: at the old 300-row cap a node stops learning for good, about day 300 in the automated lab)
        opts.update(prune="1", fit_max=str(fit_max_of(pol)), node_cap="0")
        if seed <= 1:
            opts["keep"] = KEEP5
        if gated(lab, pol):
            opts["gate_rows"] = str(GATE_ROWS)
    if screen:
        opts["screen"] = screen
    opts.update(extra or {})
    if days == DAYS:
        h, hi = price(lab, pol, days)
    elif days == YEAR1:
        h, hi = PRICE.get((lab, pol), (0.05, 0.1))
    else:
        h, hi = 0.02, 0.05
    solo = where == "hosted" and ((days == DAYS and (lab, pol) in SOLO) or (pol in SOLO_POL and days >= YEAR1))
    return dict(name=name, group=group, lab=lab, policy=pol, seed=int(seed), days=int(days), opts=opts,
                mem_kb=SOLO_KB if solo else (FB_KB if pol in BIG_KB else MAP_KB), solo=solo, cpu_h=h, cpu_h_hi=hi,
                screen=screen, where=where)


def all_jobs(version="full"):
    A = arms(version)
    out = []
    for lab in LABS:                                  # the first wave: seeds 0 and 1 of everything, hosted
        for pol in A:
            for s in (0, 1):
                out.append(_job("wave1", lab, pol, s))
        for pol in SCREEN_ARMS:
            for scr in SCREENS:
                for s in (0, 1):
                    out.append(_job("wave1", lab, pol, s, screen=scr))
    for pol in A:
        for s in range(2, 32):
            out.append(_job("conv", "conventional", pol, s))
    for pol in SCREEN_ARMS:
        for scr in SCREENS:
            for s in range(2, 16):
                out.append(_job("conv_screen", "conventional", pol, s, screen=scr))
    for pol in A:
        for s in range(2, 32):
            if pol in AUTO_HOSTED:
                out.append(_job("auto", "vertical", pol, s))
            else:
                out.append(_job("orc", "vertical", pol, s, where="orc"))
    for pol in SCREEN_ARMS:
        for scr in SCREENS:
            for s in range(2, 16):
                if pol in AUTO_HOSTED:
                    out.append(_job("auto_screen", "vertical", pol, s, screen=scr))
                else:
                    out.append(_job("orc", "vertical", pol, s, screen=scr, where="orc"))
    # the approximation's check (y5/README.md section 4): one automated year with the cap scaled down to 100 rows (the
    # models have 100 rows by about days 200-250 and 464-591 at day 365, so each fit sees year 5's share of the rows),
    # against the same year exact, 32 pairs for each planner: as first drafted (fit_max=150; 16, 16 and 4 pairs, all
    # three to pass) the check passed a harmless cap 3-7 % of the time at a paired sd of 0.025-0.029; now 94 % at 0.03
    # (one-sided non-inferiority, y5/approx/approx_y5.py)
    # saasbo7 added 2027-01-01 (Sterling: fit_max=1000 would also reach its four NUTS fits): 32 pairs under the same
    # rule; if it does not pass, saasbo7 runs with fit_max=0 whatever the others' verdict (y5/approx/approx_y5.py)
    for pol, seeds in (("gpbo7", range(32)), ("gpbo7_cal", range(32)), ("bofn7", range(32)), ("saasbo7", range(32))):
        for s in seeds:
            for m in (FIT_MAX_CHECK, 0):
                j = _job("approx1", "vertical", pol, s, days=YEAR1, extra={"fit_max": str(m), "prune": "1"})
                j["name"] = j["opts"]["name"] = f"vertical_{pol}_s{s}_d365_fm{m}"
                out.append(j)
    for lab, pol in (("conventional", "gpbo7"), ("vertical", "random_filtered")):
        out.append(_job("selftest", lab, pol, 0, days=20))
    return out


def by_name(name, version="full"):
    for v in (version, "full"):
        for j in all_jobs(v):
            if j["name"] == name:
                return j
    raise SystemExit(f"no stage-2 run {name}")


def _load_ledger(path):
    if not path or path == "-" or not Path(path).exists():
        return None
    return json.loads(Path(path).read_text())


# states a dispatch plans: not done, and not held for a person (failed, refused for a pin, missing three times)
PLANNABLE = ("none", "stopped", "missing", "restore-error")


def plannable(j, L, fresh=()):
    if L is None or j["name"] in fresh:
        return True
    r = L["runs"].get(j["name"])
    if r is None:
        return True
    if r["state"] == "missing" and r.get("missing", 0) >= 3:
        return False
    if r.get("lost"):                                # every save it had is gone: day 0 only by a person's fresh=
        return False
    if at_gate(j, r):                                # waits at the gate until the dispatch reads approx1
        return False
    if r["state"] == "refused" and r.get("why") != "seed-missing":
        # refused by a pin (NAME.pin.json, exit 4; or run_pack_s2.sh's TWIN_PIN): its save is untouched, so the next
        # dispatch tries again from it. A corrected dispatch resumes it; a wrong one is refused again, cheaply, and stop
        # rule 1 holds the chain (the second review of 2027-01-01)
        return True
    return r["state"] in PLANNABLE


def orc_tail(j):
    """The first wave's automated model-based runs: hosted to the gate, then ORC (y5/orc/orc606.py ``runs``)."""
    return j["group"] == "wave1" and j["lab"] == "vertical" and j["policy"] in MODEL_BASED


def gate_why(r):
    return (r.get("checks") or {}).get("gate_why") or r.get("gate_why")


def at_gate(j, r):
    """Stopped at the gate (its status says so) and held here: while the dispatch is gated; whatever it says, a run
    stopped for memory (pilot606 ``mem_stop``) and the first wave's automated model-based runs, which carry on at ORC."""
    if r.get("state") != "stopped" or ((r.get("checks") or {}).get("gate") is None and r.get("gate") is None):
        return False
    return gate_why(r) == "memory" or orc_tail(j) or j["opts"].get("gate_rows") is not None


def remaining(j, L):
    r = (L or {}).get("runs", {}).get(j["name"]) or {}
    return max(j["cpu_h"] - (r.get("cpu_h") or 0.0), 0.05)


def fresh_names(fresh, ledger):
    """``--fresh``: names, or ``failed`` for every failed run in the ledger: restarted from day 0 (a fix that changes
    the run makes its saved states stale)."""
    out = set()
    for x in fresh or ():
        if x == "failed":
            out |= {n for n, r in ((ledger or {}).get("runs") or {}).items() if r.get("state") == "failed"}
        else:
            out.add(x)
    return out


def select(version="full", groups=None, only=None, ledger=None, fresh=()):
    if ledger is not None and ledger.get("version") not in (None, version):
        raise SystemExit(f"the ledger is for version {ledger['version']}, not {version}: one version a campaign")
    if "orc" in (groups or ()):
        raise SystemExit("the orc group runs on ORC (jobs_s2.py orc; y5/orc/), not on hosted runners")
    J = [j for j in all_jobs(version) if j["group"] in (groups or DEFAULT)]
    if only:
        keep = set(only)
        J = [j for j in J if j["name"] in keep]
    return [j for j in J if plannable(j, ledger, fresh)]


def packs(J, ledger=None, fresh=()):
    """Runs two a job: the most CPU left first, a lab and method's runs together, at most ``MAX_PACKS`` jobs; each
    member's artifact source (``from``: NAME=RUN_ID, the dispatch holding its newest directory) for run_pack_s2.sh."""
    order = sorted(J, key=lambda j: (j["name"] not in fresh, -(j["cpu_h"] if j["name"] in fresh else
                                                                remaining(j, ledger)), j["lab"], j["policy"], j["seed"]))
    if len([j for j in J if j["name"] in fresh]) > MAX_PACKS * SLOTS:
        raise SystemExit(f"more than {MAX_PACKS * SLOTS} runs to restart (fresh=): split them over dispatches")
    rows, cur = [], []
    for j in order:
        if j.get("solo"):                            # a job to itself (SOLO), in its place in the order
            rows.append([j])
            continue
        cur.append(j)
        if len(cur) == SLOTS:
            rows.append(cur)
            cur = []
    if cur:
        rows.append(cur)
    rows = rows[:MAX_PACKS]
    out = []
    runs = (ledger or {}).get("runs", {})
    for i, members in enumerate(rows):
        src = " ".join(f"{m['name']}={runs[m['name']]['where']}" for m in members
                       if runs.get(m["name"], {}).get("where") and m["name"] not in fresh)
        r = dict(pack=f"p{i + 1:03d}", members=" ".join(m["name"] for m in members), sources=src,
                 cpu_h=round(sum(remaining(m, ledger) for m in members), 2))
        for k in range(SLOTS):
            r[f"m{k + 1}"] = members[k]["name"] if k < len(members) else ""
        out.append(r)
    return out


def _segments_cpu_h(st):
    seg = (st.get("timing") or {}).get("segments") or st.get("segments") or []
    if isinstance(seg, list) and seg and isinstance(seg[0], dict):
        return sum(float(x.get("cpu_seconds") or 0.0) for x in seg) / 3600.0
    t = st.get("timing") or {}
    return (t.get("cpu_seconds") or 0.0) / 3600.0 if t else None


def _mem_records(sub, name):
    for p in (sub / f"{name}.mem.jsonl", sub / f"{name}.mem.jsonl.xz"):
        if p.exists():
            txt = lzma.open(p, "rt").read() if p.suffix == ".xz" else p.read_text()
            return [json.loads(x) for x in txt.splitlines() if x.strip()]
    return []


def checks(d):
    """Per run directory, what the stop rules read: its state and day, CPU so far, peak address space against its cap,
    memory restarts, decisions by campaign, warnings in its console logs, fast606's fallbacks and mismatches, and for a
    finished run its new aluminum alloys, B and the tested alloys over the mineral-burden cap (the planners' own
    rule, ``bo7.AL_MBS_MAX`` plus its tolerance; fault 2)."""
    out = {}
    for sub in sorted(p for p in Path(d).iterdir() if p.is_dir()):
        name = sub.name
        try:
            j = by_name(name)
        except SystemExit:
            continue
        r = dict(lab=j["lab"], policy=j["policy"])
        stp = sub / f"{name}.status.json"
        st = json.loads(stp.read_text()) if stp.exists() else {}
        done = (sub / f"{name}.row.pkl.xz").exists()
        r["state"] = "done" if done else st.get("status", "none")
        r["day"] = float(j["days"] if done else st.get("day") or 0.0)
        r["horizon"] = j["days"]
        if not done and st.get("gate") is not None:
            r["gate"] = st["gate"]                       # stopped at the gate (pilot606 gate_rows)
            if st.get("gate_why"):                       # ``memory``: pilot606 mem_stop (held; carries on at ORC)
                r["gate_why"], r["mem_stop"] = st["gate_why"], st.get("mem_stop")
        r["cpu_h"] = _segments_cpu_h(st) if st else None
        rec = sub / f"{name}.rec.json"
        if done and rec.exists():
            r["cpu_h"] = (json.loads(rec.read_text()).get("cpu_run_s") or 0.0) / 3600.0
        M = _mem_records(sub, name)
        peak = max([x.get("VmPeak_MB") or 0.0 for x in M] + [st.get("VmPeak_MB") or 0.0])
        r["peak_mb"], r["cap_mb"] = peak, round(j["mem_kb"] / 1024.0, 1)
        rs = sub / f"{name}.restarts.jsonl"
        r["restarts"] = len(rs.read_text().splitlines()) if rs.exists() else 0
        dec = {}
        for x in M:
            for k, c in (x.get("counts") or {}).items():
                if "decisions" in c:
                    dec[k] = dict(decisions=c["decisions"], day=x["day"])
        r["decisions"] = dec
        warn = dict(notpsd=0, traceback=0, killed=0)
        for lg in sub.glob("console_*.log"):
            t = lg.read_text(errors="replace")
            warn["notpsd"] += t.count("NotPSDError")
            warn["traceback"] += t.count("Traceback (most recent call last)")
            warn["killed"] += len(re.findall(r"ended at HOURS \+ 50 min", t))
        r["warnings"] = warn
        fj = sub / f"{name}.fast.jsonl"
        if fj.exists():
            F = [json.loads(x) for x in fj.read_text().splitlines() if x.strip()]
            r["fast"] = dict(fallback=sum(x.get("fallback", 0) for x in F), mismatch=sum(x.get("mismatch", 0) for x in F))
            # five years: prune606's checks against BoTorch's own pruning, and fitcap606's capped fits (each line is
            # one process's counters, so a run's total is their sum)
            r["prune"] = dict(differ=sum(x.get("prune_differ", 0) for x in F),
                              botorch=sum(x.get("prune_botorch", 0) for x in F))
            r["fitcap"] = dict(capped=sum(x.get("fitcap_map_capped", 0) + x.get("fitcap_nuts_capped", 0) for x in F),
                               max_rows=max([x.get("fitcap_max_rows", 0) for x in F] or [0]))
        r["models_files"] = len(list(sub.glob(f"{name}.models.d*.pt.xz")))
        if done:
            try:
                from twin.opt import bo7
                lim = bo7.AL_MBS_MAX + bo7.AL_MBS_TOL
                with lzma.open(sub / f"{name}.row.pkl.xz", "rb") as fh:
                    row = pickle.load(fh)
                c = row["campaigns"]["flaime_al"]
                dem = [x for x in c.get("demonstrated") or [] if not x.get("ref")]
                first = {}
                for x in sorted(dem, key=lambda x: x["t_h"]):
                    first.setdefault(int(x["design"]), x)
                r["new_al"] = c.get("n_new_alloys")
                r["B"] = c.get("best_new")
                over = sorted(d_ for d_, x in first.items() if float(x.get("mbs") or 0.0) > lim)
                r["over_cap"], r["over_cap_ids"] = len(over), over
            except Exception as e:                       # noqa: BLE001 (recorded; the verdict counts it)
                r["row_error"] = repr(e)
        out[name] = r
    return out


def _merge_dir(rec_dir):
    """The records a dispatch's packs uploaded (stage2rec-*): status, exits and checks by run."""
    st, ex, ck = {}, {}, {}
    for pat, into in (("status_*.json", st), ("checks_*.json", ck)):
        for f in sorted(Path(rec_dir).glob(pat)):
            try:
                into.update(json.loads(f.read_text()))
            except (ValueError, OSError) as e:          # an empty or cut file: that pack's runs count without it
                print(f"skipped {f.name}: {e!r}", file=sys.stderr)
    for f in sorted(Path(rec_dir).glob("exit_*.txt")):
        for line in f.read_text().splitlines():
            if line.strip():
                n, rc = line.split()[:2]
                ex[n] = rc
    return st, ex, ck


def _older_source(r, bad):
    """The dispatch holding a run's save before ``bad``, for a run whose artifact there is gone: the newest earlier
    history entry that left it stopped or done, skipping every source that has already been found gone, and never
    past a ``fresh`` restart (saves before it belong to the discarded run). None: no save is left."""
    gone = set(r.get("gone") or ()) | {bad}
    for rid, state, _day in reversed(r.get("history") or []):
        if state == "fresh":
            return None
        if state in ("stopped", "done") and rid not in gone:
            return rid
    return None


def ledger(old, rec_dir, run_id, planned, version, fresh=(), commit=None, ack=(), groups=()):
    """The new ledger: the old one, with every run this dispatch planned updated from the records that came back.
    A planned run with no record at all is ``missing`` (GitHub lost its job or runner) and keeps its last good source.
    ``commit``: the code the campaign runs (the first dispatch's, kept; a change is recorded). ``ack``: runs whose
    stop-rule findings a person has read: the rules holding for them now are recorded and left out from then on, while
    a new rule for the same run still stops the chain."""
    L = old or dict(version=version, runs={}, dispatches=[])
    if L.get("version") not in (None, version):
        raise SystemExit(f"ledger version {L['version']} is not {version}")
    L["version"] = version
    L["dispatches"] = list(L.get("dispatches") or []) + [str(run_id)]
    if groups:                                           # what a blank resume falls back to (groups_for)
        if L.get("groups") and list(L["groups"]) != list(groups):
            L.setdefault("groups_history", []).append([str(run_id), list(groups)])
        L["groups"] = list(groups)
    if commit:
        if L.get("commit") not in (None, commit):
            L.setdefault("commits", []).append([str(run_id), commit])
        L["commit"] = commit
    if ack:
        # what the person saw: the rules holding in the previous dispatch's verdict, not what this one adds
        A = L.setdefault("acks", {})
        seen = verdict(L)
        for name in ack:
            A[name] = sorted(set(A.get(name, [])) | {rule for rule, n, _ in seen if n == name})
    st, ex, ck = _merge_dir(rec_dir)
    for name in planned:
        r = L["runs"].setdefault(name, dict(state="none", day=0.0, where=None, cpu_h=0.0, history=[]))
        if name in fresh:                                # restarted from day 0: its old CPU and states don't carry
            r.update(cpu_h=0.0, day=0.0, where=None, missing=0, restore_errors=0, lost=False, gone=[])
            r.pop("checks", None)
            (L.get("acks") or {}).pop(name, None)
            r["history"].append([str(run_id), "fresh", 0.0])
        s, rc, c = st.get(name), ex.get(name), ck.get(name, {})
        if s is None and rc is None:
            r["state"] = "missing"
            r["missing"] = r.get("missing", 0) + 1
        elif rc in ("pin-mismatch", "seed-missing", "4"):
            # 4: pilot606.py refused to resume, the link's options or commit not the run's own (NAME.pin.json, the
            # review of 2027-01-01, finding 8); its save is untouched, so the run stays where it was (stop rule 1), and
            # the next dispatch tries again from that save (``plannable``)
            r["state"] = "refused"
            r["why"] = "options or commit changed (NAME.pin.json)" if rc == "4" else rc
        elif rc == "restore-error":
            # the download kept failing (a passing fault): the next dispatch tries the same save; twice stops (rule 1)
            r["state"] = "restore-error"
            r["restore_errors"] = r.get("restore_errors", 0) + 1
        elif rc == "restore-missing":
            # the artifact is gone (lost or expired): the next dispatch tries the save before it; with none left the
            # run is held for a person (rule 1), never restarted from day 0 unseen
            r["state"] = "restore-error"
            r["restore_errors"] = r.get("restore_errors", 0) + 1
            r["gone"] = sorted(set(r.get("gone") or []) | ({r["where"]} if r.get("where") else set()))
            r["where"] = _older_source(r, r.get("where"))
            r["lost"] = r["where"] is None
        elif rc not in (None, "0", "3", "skip"):
            r["state"] = "failed"
            r["why"] = f"exit {rc}"
            r["where"] = str(run_id)                     # the failed run's directory, for diagnosis
        else:
            state = (s or {}).get("status") or c.get("state") or "none"
            if rc == "3" and state != "done":
                state = "stopped"                        # run_pack_s2.sh says 3 only with a checkpoint on disk
            r["state"] = "done" if state == "done" else ("stopped" if state == "stopped" else "missing")
            if r["state"] == "missing":
                r["missing"] = r.get("missing", 0) + 1
            else:
                r["where"] = str(run_id)
                r["day"] = float((c.get("horizon") or DAYS) if r["state"] == "done" else
                                 (s or {}).get("day") or c.get("day") or 0.0)
                if c.get("cpu_h") is not None:
                    r["cpu_h"] = float(c["cpu_h"])
        if c and (s is not None or rc is not None):     # a lost job's run has no records of this dispatch
            r["checks"] = c
        r["history"].append([str(run_id), r["state"], r.get("day")])
    return L


COUNT_ORDER = ("done", "stopped", "failed", "refused", "restore-error", "missing", "none")
LABEL = {"done": "Finished", "stopped": "Stopped and saved, to carry on", "failed": "Failed (raised)",
         "refused": "Refused (pin mismatch, options or commit changed, or a missing seed artifact)", "restore-error": "Could not restore",
         "missing": "Missing (planned, nothing came back)", "none": "Not started"}


def summary(L, version=None, groups=None):
    """Markdown counts by state over the campaign's selected runs (every run of the version and groups, planned or
    not, so missing and not-started runs show), then each run that is not finished."""
    version = version or L.get("version") or "full"
    runs = {j["name"]: j for j in all_jobs(version) if j["group"] in (groups or DEFAULT)}
    cnt = {k: [] for k in COUNT_ORDER}
    for name in runs:
        r = L["runs"].get(name) or dict(state="none")
        cnt.setdefault(r["state"], []).append(name)
    tot = len(runs)
    out = [f"**Five-year campaign ({version}), {tot} runs, after {len(L.get('dispatches') or [])} dispatch(es)**", "",
           "| State | Runs |", "|---|---|"]
    for k in COUNT_ORDER:
        out.append(f"| {LABEL[k]} | {len(cnt.get(k, []))} |")
    gate = sorted(n for n in cnt.get("stopped", []) if at_gate(runs[n], L["runs"][n]))
    memo = [n for n in gate if gate_why(L["runs"][n]) == "memory"]
    tails = [n for n in gate if n not in memo and orc_tail(runs[n])]
    out.append(f"| of the stopped: held at the gate (dispatch fit_max={FIT_MODE}) | {len(gate)} |")
    out.append(f"| of those: the first wave's automated model-based runs, which carry on at ORC | {len(tails)} |")
    out.append(f"| of those: stopped for memory, which carry on at ORC's larger cap | {len(memo)} |")
    for k in ("failed", "refused", "restore-error", "missing", "stopped"):
        for n in sorted(cnt.get(k, [])):
            r = L["runs"].get(n, {})
            extra = f" at day {r.get('day', 0):g}" if k == "stopped" else (f": {r.get('why')}" if r.get("why") else "")
            if k == "stopped" and at_gate(runs[n], r):
                if gate_why(r) == "memory":
                    ms = (r.get("checks") or {}).get("mem_stop") or r.get("mem_stop") or {}
                    extra += (f" (for memory: needed {ms.get('vmpeak_mb')} MB of {ms.get('cap_mb')} MB; carries on at "
                              "ORC, orc606.sh import)")
                else:
                    extra += f" (the gate: a model at {GATE_ROWS} rows" + ("; carries on at ORC)" if orc_tail(runs[n])
                                                                           else ")")
            if k == "missing":
                extra = f" ({r.get('missing', 1)} time{'s' if r.get('missing', 1) > 1 else ''})"
            if k == "restore-error":
                extra = (": every save is gone, held until restarted with fresh=" if r.get("lost") else
                         f": tried again from dispatch {r.get('where')}")
            out.append(f"- `{n}` {LABEL[k].split(' (')[0].lower()}{extra}")
    return "\n".join(out), {k: len(v) for k, v in cnt.items()}


def verdict(L, tests="none"):
    """The stop rules (README.md, *The first wave*): any that holds stops the chain for a person to look. Returns the
    list of (rule, run, detail), without the findings a person has acknowledged (the ledger's ``acks``: the rules
    holding for a run when it was acknowledged)."""
    bad = []
    acked = L.get("acks") or {}
    for name, r in sorted(L["runs"].items()):
        c = r.get("checks") or {}
        pol, lab = c.get("policy"), c.get("lab")
        year = (c.get("horizon") or DAYS) >= YEAR1         # rules 2, 3 and 7 are for runs of a year or more
        if r["state"] == "failed":
            bad.append(("1 raised", name, r.get("why")))
        if r["state"] == "refused":
            bad.append(("1 refused", name, r.get("why")))
        if r["state"] == "missing" and r.get("missing", 0) >= 2:
            bad.append(("1 missing twice", name, f"{r['missing']} dispatches"))
        if r.get("lost"):
            bad.append(("1 saves lost", name, "every save it had is gone; held until restarted from day 0 (fresh=)"))
        elif r.get("restore_errors", 0) >= 2:
            bad.append(("1 could not restore twice", name, f"{r['restore_errors']} dispatches; next from "
                                                           f"{r.get('where') or 'day 0'}"))
        # stage 0's model-based runs made their first aluminum decision by day 103-141 in the automated lab and
        # 61-239 in the conventional one (after the old start's designs); none by day 200, or by the year's end,
        # means the planner never took over
        late = DECIDE_BY.get(lab)
        if year and pol in MODEL_BASED and pol != "pkgfn3_ga" and late and (c.get("day") or 0) >= late:
            dec = c.get("decisions") or {}
            if (dec.get("flaime_al") or {}).get("decisions", 0) == 0:
                bad.append(("2 no decisions", name, f"no aluminum decision by day {c.get('day'):g}"))
        if c.get("state") == "done" and year:
            if c.get("row_error"):
                bad.append(("3 row unreadable", name, c["row_error"]))
            elif not c.get("new_al"):
                bad.append(("3 no new alloys", name, "no new aluminum alloy tested in the year (fault 1's sign)"))
            if c.get("over_cap") and pol in NO_OLD_START:
                bad.append(("4 over the cap", name, f"{c['over_cap']} tested alloys over the mineral-burden cap"))
            elif c.get("over_cap_ids") and pol not in NO_OLD_START:
                # the old start's over-cap designs are shared by every arm that makes it: flag only designs that no
                # other finished such run of the lab and seed tested, once another can be compared
                seed = _seed(name)
                peers = [p for n2, p in L["runs"].items() if n2 != name and (p.get("checks") or {}).get("state") == "done"
                         and p["checks"].get("lab") == lab and p["checks"].get("policy") not in (None,) + NO_OLD_START
                         and _seed(n2) == seed]
                if peers:                                # stage 2c has one other such arm a seed
                    shared = set().union(*[set(p["checks"].get("over_cap_ids") or []) for p in peers])
                    own = sorted(set(c["over_cap_ids"]) - shared)
                    if own:
                        bad.append(("4 over the cap", name, f"tested {len(own)} alloys over the mineral-burden cap "
                                                            f"that no other planner of seed {seed} tested (designs "
                                                            f"{', '.join(map(str, own[:8]))}): not the shared old start"))
        if c.get("peak_mb") and c.get("cap_mb") and c["peak_mb"] > 0.9 * c["cap_mb"]:
            bad.append(("5 memory", name, f"peak {c['peak_mb']:.0f} of {c['cap_mb']:.0f} MB"))
        if (c.get("restarts") or 0) > RESTARTS_MAX:
            bad.append(("5 memory", name, f"{c['restarts']} memory restarts"))
        w = c.get("warnings") or {}
        if w.get("notpsd") or w.get("traceback"):
            bad.append(("6 errors in the log", name, f"NotPSDError {w.get('notpsd', 0)}, tracebacks {w.get('traceback', 0)}"))
        if year and pol and lab and c.get("cpu_h") is not None:
            day = c.get("day") or 0.0
            hi = price_hi_at(lab, pol, day, c.get("horizon") or DAYS)
            if hi:
                if c["cpu_h"] > 2 * hi:
                    bad.append(("7 cost", name, f"{c['cpu_h']:.1f} CPU-h by day {day:g}, against twice the high end "
                                                f"of its price to that day ({hi:.1f})"))
        fc = c.get("fitcap") or {}
        if fc.get("capped") and "_fm" not in name and FIT_MODE != "1000":
            bad.append(("9 approximation", name, f"{fc['capped']} hyperparameter fits on a subset (fit_max) with the "
                                                 f"dispatch's fit_max={FIT_MODE} (only 1000, after approx1 passed)"))
    if tests == "failed":
        bad.append(("8 tests", "tests job", "failed"))
    return [b for b in bad if b[0] not in acked.get(b[1], ())]


def _seed(name):
    """A run's seed from its name (``LAB_POLICY_sSEED``, with ``_dDAYS`` for a shorter run and ``_fmM`` for
    approx1's)."""
    m = re.search(r"_s(\d+)(?:_d\d+)?(?:_fm\d+)?$", name)
    return int(m.group(1)) if m else None


def price_hi_at(lab, pol, day, horizon=DAYS):
    """The high end of a run's price to ``day``: year 1's price along its CPU curve (the slow planners' full-year
    share, linear otherwise), then the five-year projection's high end by readout, linear between them."""
    _, hi1 = PRICE.get((lab, pol), (None, None))
    if not hi1:
        return None
    if day <= YEAR1 or horizon <= YEAR1:
        share = curve_at(CURVE[CURVE_OF[pol]], day) if pol in CURVE_OF else min(1.0, max(day, 30.0) / YEAR1)
        return hi1 * max(share, 0.05)
    p5 = PRICE5.get((lab, pol))
    if not p5:
        return hi1 * day / YEAR1
    pts = [(YEAR1, hi1)] + [(r, _branch(p5, "cpu_h_hi", pol)[str(r)]) for r in READOUTS if r > YEAR1]
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if day <= d1:
            return v0 + (v1 - v0) * (day - d0) / (d1 - d0)
    return pts[-1][1]


def curve_at(cur, day):
    """The share of a year's CPU spent by ``day``, interpolated linearly between the curve's days."""
    pts = sorted(cur.items())
    if day <= pts[0][0]:
        return pts[0][1] * day / pts[0][0] if day > 0 else pts[0][1]
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        if day <= d1:
            return v0 + (v1 - v0) * (day - d0) / (d1 - d0)
    return 1.0


def notes(L):
    """What the summary lists without stopping the chain: the speed cut's mismatches (each sent that acquisition back
    to BoTorch's own path for good, so no pick changed; stage 0's conventional saasbo7 seeds 1 and 6 had 15 and 2) and
    the old start's over-cap designs, by run."""
    out = []
    for name, r in sorted(L["runs"].items()):
        c = r.get("checks") or {}
        m = (c.get("fast") or {}).get("mismatch")
        if m:
            out.append(f"- `{name}`: {m} acquisitions went back to BoTorch's own path (a speed-cut check disagreed)")
        dp = (c.get("prune") or {}).get("differ")
        if dp:
            out.append(f"- `{name}`: prune606 kept other points than BoTorch's pruning in {dp} check(s); every later "
                       "pruning of that process went BoTorch's way")
        if c.get("over_cap_ids") and c.get("policy") not in NO_OLD_START:
            out.append(f"- `{name}`: {len(c['over_cap_ids'])} old-start designs over the mineral-burden cap tested "
                       f"(designs {', '.join(map(str, c['over_cap_ids'][:8]))})")
    return out


def progress(old, new):
    """Did this dispatch move any run on (a run finished, or a stopped run reached a later day)?"""
    o = (old or {}).get("runs", {})
    for name, r in new["runs"].items():
        p = o.get(name, {})
        if r["state"] == "done" and p.get("state") != "done":
            return True
        if r["state"] == "stopped" and r.get("day", 0) > (p.get("day") or 0) + 1e-9:
            return True
    return False


# ORC's resources a run, by planner (y5/cost/costs_y5.json has the basis): address space at about 4,800 aluminum rows,
# and threads (BLAS and JAX) for the n^3 work, which threads well at these sizes. Memory raised 2027-01-01
# (y5/mem/mem_y5.md; Sterling: SAASBO gets as much RAM as it needs): saasbo7 256 GB, gpbo7_cal 128 GB, the MAP lists on
# BoTorch's own path (fast_map=0) 64 GB; the timing test's profiles and prune comparison measure them at 2,500 and
# 4,500 rows before any run depends on them, and $Y5/mem.json raises a cap without a commit (y5/orc/orc606.py)
ORC_MEM_GB = {"gpbo7": 64, "gpbo7_score": 64, "gpbo7_ei": 32, "gpbo7_cal": 128, "saasbo7": 256, "bofn7": 16,
              "bofn7_noreuse": 16, "pkgfn3_ga": 16}
ORC_CPUS = {"gpbo7": 8, "gpbo7_score": 8, "gpbo7_ei": 8, "gpbo7_cal": 16, "saasbo7": 16, "bofn7": 16,
            "bofn7_noreuse": 16, "pkgfn3_ga": 16}


def orc_jobs(version="full"):
    """The runs that go to ORC (group ``orc``), one dict each, for y5/orc/: the same names, arguments and gate as a
    hosted run, the address space and threads ORC gives it, and its price by readout."""
    out = []
    for j in all_jobs(version):
        if j["where"] != "orc":
            continue
        p5 = PRICE5.get((j["lab"], j["policy"])) or {}
        out.append(dict(name=j["name"], lab=j["lab"], policy=j["policy"], seed=j["seed"], days=j["days"],
                        screen=j["screen"], opts=dict(j["opts"]), mem_gb=ORC_MEM_GB.get(j["policy"], 8),
                        cpus=ORC_CPUS.get(j["policy"], 4), gpu=False, est_cpu_h=round(j["cpu_h"], 1),
                        est_cpu_h_hi=round(j["cpu_h_hi"], 1),
                        est_cpu_h_by_day={d: round(v, 1) for d, v in ((_branch(p5, "cpu_h", j["policy"]) if p5
                                                                       else None) or {}).items()}))
    return out


def _args(argv):
    kv, it, pos = {}, iter(argv), []
    for x in it:
        if x.startswith("--"):
            kv[x[2:]] = next(it)
        else:
            pos.append(x)
    return kv, pos


def parse_groups(text):
    """Named groups, comma-separated; ``all`` is every hosted group (``DEFAULT``)."""
    out = []
    for g in (x.strip() for x in (text or "").split(",")):
        if not g:
            continue
        if g == "all":
            out += [x for x in DEFAULT if x not in out]
        elif g not in GROUPS:
            raise SystemExit(f"unknown group {g}: {GROUPS} or all")
        elif g not in out:
            out.append(g)
    return tuple(out)


def groups_for(groups, L, planning=True):
    """The groups a command works on (2027-01-01). Named: as named. Blank: the groups the campaign's last dispatch named,
    kept in its ledger (``L["groups"]``); refused when the ledger has none (written before this rule) and, for the
    planning commands, when there is no ledger (a first dispatch must name its groups, ``all`` for every hosted one).
    Blank used to mean every hosted group, so a self-test resumed with blank groups planned the whole campaign."""
    if groups:
        return groups
    if L is not None:
        kept = tuple(L.get("groups") or ())
        if kept:
            return kept
        raise SystemExit("groups is blank and the previous dispatch's ledger keeps no groups (written before "
                         "2027-01-01): name the groups (all for every hosted group)")
    if planning:
        raise SystemExit("groups is blank on a first dispatch: name the groups (all for every hosted group)")
    return ()


def main(argv):
    cmd = argv[0] if argv else ""
    kv, pos = _args(argv[1:])
    version = kv.get("version") or "full"
    groups = parse_groups(kv.get("groups"))
    only = tuple(x for x in (kv.get("only") or "").split(",") if x)
    L = _load_ledger(kv.get("ledger"))
    if cmd in ("packs", "names"):
        groups = groups_for(groups, L)
    elif cmd == "table":
        groups = groups_for(groups, L, planning=False)
    fresh = fresh_names(tuple(x for x in (kv.get("fresh") or "").split(",") if x), L)
    if cmd == "packs":
        print(json.dumps(packs(select(version, groups, only, L, fresh), L, fresh)))
    elif cmd == "names":
        P = packs(select(version, groups, only, L, fresh), L, fresh)
        print(json.dumps([m for p in P for m in p["members"].split()]))
    elif cmd == "table":
        J = select(version, groups, only, L, fresh)
        P = packs(J, L, fresh)
        planned = {m for p in P for m in p["members"].split()}
        print(f"Five-year campaign, version `{version}`" + (f", groups {', '.join(groups)}" if groups else "") + ": "
              f"{len(J)} runs to run, {len(P)} packs (hosted jobs) this dispatch, {len(planned)} runs in them.\n")
        print("| Group | Lab | Runs | CPU-h at the prices (to each run's horizon) | Runs over one 4.5-hour link at "
              "a run's high end |")
        print("|---|---|---|---|---|")
        tot = [0, 0.0]
        for g in GROUPS:
            for lab in LABS:
                gj = [j for j in J if j["group"] == g and j["lab"] == lab]
                if gj:
                    a = sum(remaining(j, L) for j in gj)
                    long_ = sum(1 for j in gj if j["cpu_h_hi"] > 4.5)
                    tot = [tot[0] + len(gj), tot[1] + a]
                    print(f"| `{g}` | {lab} | {len(gj)} | {a:.1f} | {long_} |")
        print(f"| **all** | | **{tot[0]}** | **{tot[1]:.1f}** | |")
        if len(planned) < len(J):
            print(f"\n{len(J) - len(planned)} runs wait for the next dispatch (at most {MAX_PACKS} packs a dispatch).")
    elif cmd == "orc":
        print(json.dumps(orc_jobs(version), indent=1))
    elif cmd == "spec":
        j = by_name(pos[0], version)
        o = " ".join(f"{k}={v}" for k, v in j["opts"].items())
        print(j["lab"], j["policy"], j["seed"], j["days"], j["mem_kb"], o)
    elif cmd == "status":
        print(json.dumps(J6.status(Path(pos[0])), indent=1))
    elif cmd == "collect":
        Path(pos[1]).write_text(json.dumps(J6.collect(Path(pos[0])), indent=1, default=str))
        print("collected", pos[1])
    elif cmd == "checks":
        Path(pos[1]).write_text(json.dumps(checks(Path(pos[0])), indent=1, default=str))
        print("checked", pos[1])
    elif cmd == "ledger":
        old = _load_ledger(pos[0])
        planned = json.loads(Path(pos[3]).read_text())
        # the groups this dispatch planned, kept for the next one (groups_for): --groups, else the workflow's
        # RUN_GROUPS (the ledger step's environment), else the previous ledger's; the plan step refused a blank one
        # that had none
        g = groups or parse_groups(os.environ.get("RUN_GROUPS", "")) or tuple((old or {}).get("groups") or ())
        new = ledger(old, pos[1], pos[2], planned, version, fresh_names(
            tuple(x for x in (kv.get("fresh") or "").split(",") if x), old), commit=kv.get("commit") or None,
            ack=tuple(x for x in (kv.get("ack") or "").split(",") if x), groups=g)
        Path(pos[4]).write_text(json.dumps(new, indent=1, default=str))
        print("ledger", pos[4], len(new["runs"]), "runs")
    elif cmd == "summary":
        L2 = json.loads(Path(pos[0]).read_text())
        text, _ = summary(L2, kv.get("version"), groups or tuple(L2.get("groups") or ()))
        print(text)
    elif cmd == "verdict":
        L2 = json.loads(Path(pos[0]).read_text())
        bad = verdict(L2, kv.get("tests") or "none")
        if bad:
            print(f"**Stop rules: {len(bad)} hold** (the chain stops; a person reads them before anything else runs)\n")
            for rule, n, why in bad:
                print(f"- rule {rule}: `{n}`: {why}")
        else:
            print("**Stop rules: none holds.**")
        nt = notes(L2)
        if nt:
            print("\n**Noted, not a stop:**\n")
            print("\n".join(nt))
        sys.exit(1 if bad else 0)
    elif cmd == "progress":
        sys.exit(0 if progress(_load_ledger(pos[0]), json.loads(Path(pos[1]).read_text())) else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
