"""Round 6 of the benchmark: money tracked instead of limited (twin/round6.py). The grid, and the tools a compute
slice needs to run part of it.

    python -m twin.bench6 status                    # runs and seeds per arm, done and left, estimated hours (left.md)
    python -m twin.bench6 ids FILE|ID ... [--slice K] [--workers N] [--hours H]   # run a list of run ids (a compute
                                                    # slice); with --hours, a run still going H hours in stops at its
                                                    # next simulated day and is saved to checkpoints/, and the next
                                                    # job given its id carries it on to the row an unbroken run gives
    python -m twin.bench6 slices N|0 [GROUP ...]    # split the runs left into N lists of about equal run time (0:
                                                    # as many as keep each under SLICE_CORE_H core-hours)
    python -m twin.bench6 plan GROUP ... --name NAME [--jobs N] [--speed LABEL=F ...]   # a workflow's plan: the
                                                    # runs packed into jobs by LPT, with its waves and wall-clock
                                                    # (out/twin6/slices/NAME.json; vertical-lab/ci/twin-slices.yml)
    python -m twin.bench6 run [experiment ...]      # run whole experiments here (not meant for one job: see status)
    python -m twin.bench6 smoke [DAYS|full] [GROUP|EXPERIMENT ...]   # seed 0 of each group, timed, rows not kept
    python -m twin.bench6 fold                      # append the slices' rows to their experiments, then pack
    python -m twin.bench6 pack | snapshot           # merge appended rows into runs/<experiment>.jsonl.xz
    python -m twin.bench6 one LAB PLAN POLICY STOCK [SEED] [opt=value ...]   # one run, printed (TWIN6_DAYS shortens)

Every row is made under round 6's pin (``PIN``; twin/repro.py), set here if ``TWIN_PIN`` is unset, and records the CPU,
the kernels and package versions (``env``), the commit, the tree hash of ``twin/`` at that commit and whether
``twin/`` differed from it (``code``), the notes applied (``r6.notes``) and the sha256 of its event log.

The arms are round 5's: ``lab`` is ``vertical`` (the automated lab, built from day 0 while experiments run on every
route) or ``conventional`` (existing equipment, core facilities and partners, run by people); ``stock`` is ``reorder``
(the reorder-point heuristic) or ``lean`` (each charge's metal ordered when it is needed). ``fast`` runs the
heuristic on aluminium and the funnel on copper; ``bofn3`` and ``pkgfn3`` run time-aware BOFN or pKGFN on both
campaigns (twin/opt/net6.py). Every sensitivity is run with all three.
"""
from __future__ import annotations

import hashlib
import json
import lzma
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from twin import bench2 as B2
from twin import bench3 as B3

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("TWIN6_OUT", HERE.parent / "out" / "twin6"))
RUNS = OUT / "runs"
EVENTS = OUT / "events"
CHECKS = HERE.parent / "out" / "twin6" / "checks"
SLICES = HERE.parent / "out" / "twin6" / "slices"
DAYS = 730
PIN = "portable"                       # round 6's pin (twin/repro.py); bench5's rows were made under "avx2"
ALIAS = {"fast": "heuristic+tiered"}
POLICIES = ("fast", "bofn3", "pkgfn3")
ARMS = (("vertical", "parallel", "reorder"), ("vertical", "parallel", "lean"),
        ("conventional", "external", "reorder"), ("conventional", "external", "lean"))
N_SEEDS = int(os.environ.get("TWIN6_SEEDS", "16"))
FLOOR = 12                             # an arm is reported from 12 seeds
# The simulated candidates the policies see, as a multiple of round 5's (64 new a day, 128 kept): the main arms'
# scale, chosen from the pilot (out/twin6/checks/hpc_pilot.md; notes/twin_round6.md, section 4): outcomes still change
# at 64x (the conventional lab's copper, which tests about two alloys a year), and a two-year run there takes at most
# about an hour and a half; at 256x the stream alone takes about two hours a run.
HPC_SCALE = 64
HPC_SCALES = (1, 4, 16, 64, 256)
LATE_D = 240.0                         # "late crucibles": the pool arrives 240 days later than its lead time


# Sterling's Dec 4 notes (PR 427, 2026-12-05; twin/round6b.py): failures, seeding, EBSD at 70 degrees, noise and the
# queue rule (found while answering note 5), each a switch. The grid runs with all five on (``opts['dec4'] = True``,
# run ids ``r6b_...``); ``dec4=False`` leaves the key out, which is round 6 exactly as tier 1 ran it (ids ``r6_...``,
# the same config and so the same row); a dict turns single switches off (``dec4=dict(ebsd=False)``, ids
# ``..._no-ebsd``; on the command line ``dec4=no-ebsd,no-noise``).
D4 = ("failures", "seeding", "ebsd", "noise", "queue")   # twin.round6b.D4 (a test holds them equal)
# The lean-stock supply limit (twin/round6b.py ``SUPPLY``) is not a Dec 4 switch: ``dec4=True`` never turns it on. It is
# its own option, ``opts['supply'] = dict(max_d=days)`` (``supply=28`` here and on the command line), off unless given;
# run ids end ``_supply<days>``. No experiment uses it yet.


def _dec4(v):
    """``opts['dec4']`` as the grid writes it: True (all on), a dict naming only the switches that are off, or None
    (all off: the key is left out)."""
    if isinstance(v, str):
        t = v.strip().lower()
        if t in ("1", "true", "yes", "on", "all"):
            v = True
        elif t in ("0", "false", "no", "off", "none", ""):
            v = False
        else:
            off = [w.strip()[3:] if w.strip().startswith("no-") else None for w in t.split(",")]
            bad = [w for w, o in zip(t.split(","), off) if o not in D4]
            if bad:
                raise ValueError(f"dec4: {bad} (give no-{'|no-'.join(D4)}, comma-separated, or true/false)")
            v = {k: False for k in off}
    if isinstance(v, dict):
        bad = sorted(set(v) - set(D4))
        if bad:
            raise ValueError(f"dec4: unknown switches {bad}")
        off = {k: False for k in D4 if not v.get(k, True)}
        return None if len(off) == len(D4) else (off or True)
    return True if v else None


def _supply(v):
    """``opts['supply']`` as the grid writes it: ``dict(max_d=days)``, or None (off: the key is left out). A number
    or a string of one gives the days; 0, false, off or None turn it off (twin/round6b.py ``SUPPLY``)."""
    if v is None or v is False:
        return None
    if isinstance(v, dict):
        v = v.get("max_d")
        if v is None:
            return None
    if isinstance(v, str):
        t = v.strip().lower()
        if t in ("", "0", "false", "no", "off", "none"):
            return None
        if t in ("true", "yes", "on"):
            from twin import round6b as R6B
            v = R6B.SUPPLY["max_d"]
    if v is True:
        from twin import round6b as R6B
        v = R6B.SUPPLY["max_d"]
    d = float(v)
    return dict(max_d=d) if d > 0 else None


# Sterling's answers to round 6's six decisions (PR 427, 2026-12-05; twin/round6c.py): the used-equipment trade-off,
# heteroscedastic noise and metal never waited for, each a switch of ``opts['r6c']`` (True: all on; a dict naming the
# ones off, ``r6c=no-used`` on the command line), with the Dec 4 notes on. Run ids ``r6c_...``. The grid's stock rule is
# ``generous`` (the lean rule leaves the grid), its horizon five years (``DAYS6C``: no stopping rule, read at two, three
# and five), and the decade run ten (``DECADE``). Round 6c draws every run's market and breakdowns over ten years, so
# that a seed's 2-, 3-, 5- and 10-year runs are one run stopped at different days. ``pre0=60`` (decision 6, a
# sensitivity) orders the atomizer's plates and hBN nozzles 60 days before t = 0; run ids end ``_pre60``. Round 6d
# (Sterling, PR 427, 2026-12-09) adds a fourth switch, ``consum``: argon, the plates, the crucibles, the hBN nozzles and
# the BN spray never run out either (``r6c=True`` turns it on with the rest; ``no-consum`` turns it off). With their
# opening stock on the shelf at t = 0, ``pre0`` changes nothing, so the experiment ``pre60`` leaves the grid.
# Round 6e (Sterling, PR 427, 2026-12-09) sizes the consumables' stock from the lab's own use (``consum``'s rule; round
# 6d's rule stays as ``cons_rule=cap``, run ids ending ``_cons_rule-cap``, for pilots only), adds ``nocons`` to tier 2
# (the grid with the consumables allowed to run out, paired by seed) and a fifth switch, ``cold``: the lab learns from
# cold melts (``no-cold`` turns it off).
R6C_KEYS = ("used", "hetero", "stock", "consum", "cold", "uncap", "think")  # twin.round6c.R6C (a test holds them
#                                                                                        equal)
DAYS6C = 1826                          # the grid's horizon from round 6c: five years (Sterling, PR 427, 2026-12-05)
DECADE = 3652                          # the decade run's
ARMS6C = (("vertical", "parallel", "generous"), ("conventional", "external", "generous"))


def _r6c(v):
    """``opts['r6c']`` as the grid writes it: True (all on), a dict naming only the switches that are off, or None
    (round 6b: the key is left out)."""
    if isinstance(v, str):
        t = v.strip().lower()
        if t in ("1", "true", "yes", "on", "all"):
            v = True
        elif t in ("0", "false", "no", "off", "none", ""):
            v = False
        else:
            off = [w.strip()[3:] if w.strip().startswith("no-") else None for w in t.split(",")]
            bad = [w for w, o in zip(t.split(","), off) if o not in R6C_KEYS]
            if bad:
                raise ValueError(f"r6c: {bad} (give no-{'|no-'.join(R6C_KEYS)}, comma-separated, or true/false)")
            v = {k: False for k in off}
    if isinstance(v, dict):
        bad = sorted(set(v) - set(R6C_KEYS))
        if bad:
            raise ValueError(f"r6c: unknown switches {bad}")
        off = {k: False for k in R6C_KEYS if not v.get(k, True)}
        return off or True
    return True if v else None


# Round 6g (Sterling, PR 427, 2026-12-18; twin/round6g.py): the aluminum parity's fixes, each a switch of ``opts['r6g']``
# (True: all on; a dict naming the ones off), on top of round 6c's. Run ids ``r6g_...``.
R6G_KEYS = ("keepsim", "atomstd")     # twin.round6g.R6G (a test holds them equal)


def _r6g(v):
    """``opts['r6g']`` as the grid writes it: True (all on), a dict naming only the switches that are off, or None
    (round 6c: the key is left out)."""
    if isinstance(v, str):
        t = v.strip().lower()
        if t in ("1", "true", "yes", "on", "all"):
            v = True
        elif t in ("0", "false", "no", "off", "none", ""):
            v = False
        else:
            off = [w.strip()[3:] if w.strip().startswith("no-") else None for w in t.split(",")]
            bad = [w for w, o in zip(t.split(","), off) if o not in R6G_KEYS]
            if bad:
                raise ValueError(f"r6g: {bad} (give no-{'|no-'.join(R6G_KEYS)}, comma-separated, or true/false)")
            v = {k: False for k in off}
    if isinstance(v, dict):
        bad = sorted(set(v) - set(R6G_KEYS))
        if bad:
            raise ValueError(f"r6g: unknown switches {bad}")
        off = {k: False for k in R6G_KEYS if not v.get(k, True)}
        return off or True
    return True if v else None


def _pre0(v):
    """``opts['pre0']``: ``dict(days=d)`` (the atomizer's plates and hBN nozzles ordered ``d`` days before t = 0), or
    None."""
    if v is None or v is False:
        return None
    if isinstance(v, dict):
        v = v.get("days")
    if isinstance(v, str) and v.strip().lower() in ("", "0", "false", "no", "off", "none"):
        return None
    d = float(v)
    return dict(days=d) if d > 0 else None


def _cfg(lab, plan, policy, stock, seed, days=None, **opts):
    o = dict(lab=lab, decisions="nominal", atom="derived", used=True, hpc=dict(scale=HPC_SCALE), dec4=True)
    for k, v in opts.items():
        if k == "dec4":
            v = _dec4(v)
            if v is None:
                o.pop("dec4", None)
                continue
        if k == "r6c":                     # round 6c's switches (twin/round6c.py): off unless given
            v = _r6c(v)
            if v is None:
                o.pop("r6c", None)
                continue
        if k == "r6g":                     # round 6g's switches (twin/round6g.py): off unless given
            v = _r6g(v)
            if v is None:
                o.pop("r6g", None)
                continue
        if k == "pre0":                    # decision 6's sensitivity: off unless given
            v = _pre0(v)
            if v is None:
                o.pop("pre0", None)
                continue
        if k == "supply":                  # the lean-stock supply limit (round 6b ``SUPPLY``): off unless given
            v = _supply(v)
            if v is None:
                o.pop("supply", None)
                continue
        if k == "hpc" and not isinstance(v, dict):
            v = dict(scale=int(v) if float(v) == int(float(v)) else float(v))
        if k == "late":
            k, v = "crucibles", dict(late_d=float(v))
        if k == "used" and isinstance(v, str):
            v = v.lower() in ("1", "true", "yes")
        o[k] = v
    if days is None:                       # round 6c's grid runs five years; earlier rounds' two
        days = DAYS6C if o.get("r6c") else DAYS
    return dict(lab=lab, plan=plan, policy=policy, stock=stock, seed=int(seed), days=int(days), opts=o)


def _arms(seeds, arms=ARMS, **opts):
    return [_cfg(lab, plan, p, stock, s, **opts) for s in seeds for p in POLICIES for lab, plan, stock in arms]


def _arms6c(seeds, arms=ARMS6C, policies=POLICIES, days=DAYS6C, **opts):
    """Round 6c's arms: Sterling's answers on (``r6c``), generous stock, five years unless ``days`` says."""
    return [_cfg(lab, plan, p, stock, s, days=days, **dict(dict(r6c=True), **opts))
            for s in seeds for p in policies for lab, plan, stock in arms]


_S = range(N_SEEDS)
_V = ARMS[:2]
_V6 = ARMS6C[:1]
_DS = range(FLOOR)                     # the decade run's seeds: 12 an arm (Sterling: at least 12)
SAAS_POLICIES = ("gpbo", "saasbo")     # the SAAS comparison's pair (twin/opt/saas6.py)
G_POLICIES = ("expert", "pkgfn3", "bofn3")   # round 6g's 2 x 2: the conventional planner and the two networks
G_DECIDE_H = (0, 8)                    # the conventional planner's hours to decide a composition, either side of its 4
# round 6g's experiments: the 2 x 2 (five years) and its sensitivities (two years); their planners are the conventional
# planner and the networks, not round 6's three (tests/test_round6g.py checks them)
G_EXPERIMENTS = ("g_arms", "g_arms_cap", "g_dec_none", "g_dec_slow", "g_batch", "g_decide")
# random search, the baseline every comparison includes (issue 592; twin/opt/random6.py, twin/uniform6.py): uniform
# random designs (``random6``), the same distribution from a scrambled Sobol sequence (``sobol6``) and the old sampler
# (``random6_old``, Space.sample), each with the routine steps after the alloy (``Base2.advance2``)
# They read nothing from the HPC stream (the simulated candidates only the funnel and the networks look at; its own
# random stream, its CALPHAD deterministic), which is 97 % of a run's time, so they run with it at 1x (``hpc=1``, ids
# ``..._hpc1``); ``rand6g_hpc64`` runs seed 0 at the grid's 64x to check the lab's rows do not change, and ``rand6c``
# seeds 0-1 on the SAAS comparison's engine (out/twin6/random/checks/stream_identity.py). They do change at 64x: the
# stream takes ids from the lab's counter and some step draws or orders by them, so seed 0's campaigns part on day 676
# (conventional lab) and day 374 (automated lab) and are another sample (out/twin6/random/checks/stream_divergence.py)
RAND_POLICIES = ("random6", "sobol6")
RAND_OLD = ("random6_old",)
RAND_HPC = 1
RAND_EXPERIMENTS = ("rand6g", "rand6g_old", "rand6c", "rand6g_hpc64")
SAAS_EXPERIMENTS = ("saas", "saas_max", "saas_bofn", "decade_saas")
# round 6f (Sterling, PR 427, 2026-12-09): SAASBO's switch to the default GP, at round6c.SAAS_MAX_H (0.5 h) in the
# grid; its sensitivity runs the automated lab's SAASBO at these thresholds instead (the conventional lab's SAAS GP
# never gets slow enough to switch at any of them: notes 17.4)
SAAS_MAX_SENS = (0.25, 1.0)
SENS_DAYS = 730                        # round 6c's sensitivities: two years, paired with the grid's two-year readout
EXPERIMENTS = {
    # tier 1 as it ran (finished 2026-11-29): round 6 before the Dec 4 notes (ids r6_...), two years, both stock rules
    "arms_pre": _arms(_S, dec4=False),
    # comparison 1 from round 6c (Sterling's answers, 2026-12-05): the same policy in both labs, metal never waited
    # for, five years with no stopping rule (read at two, three and five years); ids r6c_...
    "arms": _arms6c(_S),
    # the decade run: ten years, 12 seeds an arm, read at 2, 3, 5 and 10 years and for the first day within 5, 2 and
    # 1 % of the oracle's best; the cheap arms (both labs' heuristics and funnels, the conventional lab's networks)
    # and each network in the automated lab on its own, so that a plan can take what it can afford
    "decade": [c for c in _arms6c(_DS, days=DECADE) if not (c["lab"] == "vertical" and c["policy"] != "fast")],
    "decade_pkgfn3": _arms6c(_DS, _V6, ("pkgfn3",), days=DECADE),
    "decade_bofn3": _arms6c(_DS, _V6, ("bofn3",), days=DECADE),
    # the SAAS comparison (issue 551; twin/opt/saas6.py): SAASBO at BoTorch's default NUTS settings, a fresh chain at
    # every new result, against GP-BO with BoTorch's default GP (round 2's pair, which round 6 lacked), both labs, 16
    # seeds and five years like the grid's arms (round 6f; 12 before), every GP on all its rows and its suggestions'
    # time charged (round 6f's switches, in r6c=True), SAASBO's GP becoming the default GP past SAAS_MAX_H; the
    # threshold's sensitivity (``saas_max``: the automated lab's SAASBO at SAAS_MAX_SENS, 12 seeds); BOFN with SAAS
    # nodes against the grid's bofn3 (``arms``, the same seeds); and the decade, whose first five years are the
    # five-year runs (round 6c's runs are prefix-identical)
    "saas": _arms6c(_S, policies=SAAS_POLICIES),
    "saas_max": [c for h in SAAS_MAX_SENS for c in _arms6c(_DS, _V6, ("saasbo",), saas_max_h=h)],
    # BOFN-SAAS in the conventional lab only (round 6f): in the automated lab its nodes' NUTS chains, one an output at
    # every decision that brings rows, until each passes SAAS_MAX_H, put one run at about 1,250 CPU-hours by two years
    # and 1,900 by five (notes 17.5, ``think6_cost``), which no plan can carry; the conventional lab's about 105
    "saas_bofn": _arms6c(_DS, ARMS6C[1:], ("bofn3_saas",)),
    "decade_saas": _arms6c(_DS, policies=SAAS_POLICIES, days=DECADE),
    # the sensitivities, two years each (``SENS_DAYS``), against the grid's two-year readout of the same seeds (the
    # same draws: round 6c's runs are prefix-identical)
    # decision 6's sensitivity, ``pre60`` (the plates and hBN nozzles ordered 60 days before t = 0), left the grid in
    # round 6d: with ``consum`` on their opening stock is on the shelf at t = 0 anyway, and a pre60 run is the same
    # run (checks/r6c/pilot.md); ``pre0`` stays an option (with ``r6c=no-consum`` it still moves them)
    # decision 3's cost: the same arms with round 5's reorder rule for metal (every other round 6c switch on, the
    # consumables' stock rule included, so the pair differs in metal's rule alone): the
    # extra stock's cost and what it buys, paired by seed with the grid's two-year readout; stocking as its own effect
    # (standard 3) within round 6c
    "nostock": [_cfg(lab, plan, p, "reorder", s, days=SENS_DAYS, r6c="no-stock")
                for s in _S for p in POLICIES for lab, plan, _ in ARMS6C],
    # round 6e (Sterling, PR 427, 2026-12-09): the consumables' cost, as nostock prices metal's: the grid's settings
    # with argon, the plates, the crucibles, the hBN nozzles and the BN spray on round 5's reorder rule (allowed to run
    # out, as before round 6d; every other switch on, metal still never waited for), paired by seed with the grid's
    # two-year readout
    "nocons": [_cfg(lab, plan, p, "generous", s, days=SENS_DAYS, r6c="no-consum")
               for s in _S for p in POLICIES for lab, plan, _ in ARMS6C],
    # comparison 2: round 4's three plans (parallel is "arms")
    "plans": [_cfg("vertical", pl, p, "generous", s, days=SENS_DAYS, r6c=True)
              for s in _S for p in POLICIES for pl in ("wait", "external")],
    # decision time: no delay and slow windows (nominal is "arms"), both labs
    "dec_none": _arms6c(_S, days=SENS_DAYS, decisions="none"),
    "dec_slow": _arms6c(_S, days=SENS_DAYS, decisions="slow"),
    # the automated atomizer's cycle: 3 h and slow (derived is "arms")
    "atom": [c for a in ("3h", "slow") for c in _arms6c(_S, _V6, days=SENS_DAYS, atom=a)],
    # late crucibles: the pool arrives after the cell is integrated
    "crucibles_late": _arms6c(_S, _V6, days=SENS_DAYS, crucibles=dict(late_d=LATE_D)),
    # what used equipment buys: the automated lab with every station bought new
    "noused": _arms6c(_S, _V6, days=SENS_DAYS, used=False),
    # the HPC stream's scale (the main arms run at HPC_SCALE), both labs; the largest scale on its own, last
    "hpc": [c for sc in HPC_SCALES if sc not in (HPC_SCALE, HPC_SCALES[-1])
            for c in _arms6c(_S, days=SENS_DAYS, hpc=dict(scale=sc))],
    f"hpc{HPC_SCALES[-1]}": _arms6c(_S, days=SENS_DAYS, hpc=dict(scale=HPC_SCALES[-1])),
    # round 6g (Sterling, PR 427, 2026-12-18; twin/round6g.py, twin/opt/expert6.py): the 2 x 2 of lab by planner, both
    # campaigns, 16 seeds, five years, read at two, three and five: BOFN and pKGFN with keepsim (a candidate they chose
    # keeps its open-CALPHAD result), and the conventional planner (``expert``), in both labs. The heuristic and funnel
    # (``fast``) are tier 1b's own rows (``arms``): keepsim leaves them as they were (tests/test_round6g.py)
    "g_arms": _arms6c(_S, policies=G_POLICIES, r6g=True),
    # the automated lab's BOFN and pKGFN with their GPs capped as before round 6f (``no-uncap``: the newest half and a
    # random half of the rest, 600 rows a GP; a suggestion's time still charged): a fallback that Actions can run in
    # days, where the uncapped runs (``g_arms``, on BYU's supercomputer) take weeks each
    "g_arms_cap": _arms6c(_S, _V6, ("pkgfn3", "bofn3"), r6c="no-uncap", r6g=True),
    # the sensitivities, two years: no decision windows and slow ones, for the conventional planner in both labs and
    # for the conventional lab's BOFN and pKGFN with keepsim (round 6c's ``dec_none``/``dec_slow`` rows are before
    # it); 8 compositions a meeting; and no time to decide, or a whole working day, per new composition
    "g_dec_none": _arms6c(_S, policies=("expert",), days=SENS_DAYS, decisions="none", r6g=True)
    + _arms6c(_S, ARMS6C[1:], ("pkgfn3", "bofn3"), days=SENS_DAYS, decisions="none", r6g=True),
    "g_dec_slow": _arms6c(_S, policies=("expert",), days=SENS_DAYS, decisions="slow", r6g=True)
    + _arms6c(_S, ARMS6C[1:], ("pkgfn3", "bofn3"), days=SENS_DAYS, decisions="slow", r6g=True),
    "g_batch": _arms6c(_S, policies=("expert",), days=SENS_DAYS, xbatch=8, r6g=True),
    "g_decide": [c for h in G_DECIDE_H for c in _arms6c(_S, policies=("expert",), days=SENS_DAYS, xdecide=h, r6g=True)],
    # random search on round 6g's engine (issue 592): the 2 x 2's labs, stock, horizon and 16 seeds, every switch as
    # ``g_arms`` (round 6g's own switches touch network planners only, so these rows are round 6c's too); the old
    # sampler's arm for the comparison of the two samplers on campaigns
    "rand6g": _arms6c(_S, policies=RAND_POLICIES, r6g=True, hpc=dict(scale=RAND_HPC)),
    "rand6g_old": _arms6c(_S, policies=RAND_OLD, r6g=True, hpc=dict(scale=RAND_HPC)),
    # the SAAS comparison's engine (``saas``: round 6c's switches, round 6g's off), seeds 0 and 1, both labs: round 6g's
    # switches act on network planners only (twin/round6g.py), so these must be rand6g's rows, which the SAAS
    # comparison's tables then use for all 16 seeds (out/twin6/random/checks/stream_identity.py)
    "rand6c": _arms6c(range(2), policies=("random6",), hpc=dict(scale=RAND_HPC)),
    # the stream at the grid's 64x, seed 0: the lab's rows must be rand6g's
    "rand6g_hpc64": _arms6c(range(1), policies=("random6",), r6g=True),
}
# the order of work: the comparison first, then what it rests on, then the sensitivities, then the decade run
TIERS = {"arms_pre": 0, "arms": 1, "plans": 2, "hpc": 2, "nostock": 2, "nocons": 2, "noused": 3, "crucibles_late": 3,
         "atom": 4, "dec_none": 4, "dec_slow": 4, f"hpc{HPC_SCALES[-1]}": 5, "decade": 6, "decade_pkgfn3": 7,
         "decade_bofn3": 7, "saas": 8, "saas_max": 8, "saas_bofn": 9, "decade_saas": 9, "g_arms": 10,
         "g_arms_cap": 10, "g_dec_none": 11, "g_dec_slow": 11, "g_batch": 11, "g_decide": 11, "rand6g": 12,
         "rand6g_old": 12, "rand6c": 12, "rand6g_hpc64": 12}


def run_id(cfg):
    o = cfg.get("opts") or {}
    d4 = o.get("dec4")
    r6c = o.get("r6c")
    r6g = o.get("r6g")
    parts = ["r6g" if (r6g and r6c) else ("r6c" if r6c else ("r6b" if d4 else "r6")), cfg["lab"], cfg["plan"],
             cfg["policy"], cfg["stock"], f"s{cfg['seed']}"]
    if isinstance(d4, dict) and any(not d4.get(k, True) for k in D4):
        parts.append("no-" + "-".join(k for k in D4 if not d4.get(k, True)))
    if isinstance(r6c, dict) and any(not r6c.get(k, True) for k in R6C_KEYS):
        parts.append("no6c-" + "-".join(k for k in R6C_KEYS if not r6c.get(k, True)))
    if isinstance(r6g, dict) and any(not r6g.get(k, True) for k in R6G_KEYS):
        parts.append("no6g-" + "-".join(k for k in R6G_KEYS if not r6g.get(k, True)))
    pre = (o.get("pre0") or {}).get("days")
    if pre:
        parts.append(f"pre{pre:g}")
    if o.get("decisions", "nominal") != "nominal":
        parts.append(f"dec-{o['decisions']}")
    if o.get("atom", "derived") != "derived":
        parts.append(f"atom-{o['atom']}")
    if not o.get("used", True):
        parts.append("noused")
    sc = (o.get("hpc") or {}).get("scale", 1)
    if sc != HPC_SCALE:
        parts.append(f"hpc{sc:g}")
    late = (o.get("crucibles") or {}).get("late_d")
    if late:
        parts.append(f"late{late:g}")
    sup = (o.get("supply") or {}).get("max_d")
    if sup:
        parts.append(f"supply{sup:g}")
    for k in sorted(o):
        if k in ("lab", "decisions", "atom", "used", "hpc", "crucibles", "dec4", "supply", "r6c", "r6g", "pre0"):
            continue
        parts.append(f"{k}-{o[k]}")
    base = DAYS6C if r6c else DAYS         # the days are named when they differ from the round's horizon
    if cfg.get("days", base) != base:
        parts.append(f"d{cfg['days']}")
    return "_".join(str(p) for p in parts)


def group_key(cfg):
    return run_id(dict(cfg, seed=0)).replace("_s0", "")


def by_id() -> dict:
    out = {}
    for name, cfgs in EXPERIMENTS.items():
        for c in cfgs:
            rid = run_id(c)
            assert rid not in out, rid
            out[rid] = (name, c)
    return out


def pol_names(name):
    name = ALIAS.get(name, name)
    al, cu = (name.split("+") + [name])[:2] if "+" in name else (name, name)
    return {"flaime_al": al, "onr_cu": cu}


def make_policies(name, seed):
    from twin.opt import net6
    from twin.opt import saas6
    from twin.opt import expert6
    from twin.opt import random6
    return {k: (saas6.make(v, k, seed) if v in saas6.POLICIES else
                expert6.make(v, k, seed) if v in expert6.POLICIES else
                random6.make(v, k, seed) if v in random6.POLICIES else net6.make6(v, k, seed))
            for k, v in pol_names(name).items()}


def simulate(cfg: dict, ckpt=None, stop_at=None, stop_day=None):
    """One run. With ``ckpt`` (a file path), a run saved there earlier carries on from where it stopped, and with
    ``stop_at`` (epoch seconds) or ``stop_day`` (a simulated day) the run stops at the first simulated day's boundary
    past it, is saved to ``ckpt`` (twin/ckpt6.py) and ``(None, info)`` is returned. A run that is carried on to its
    end gives the row an unbroken run gives (``python -m twin.gpcheck6 resume`` checks it)."""
    import torch
    torch.set_num_threads(1)
    from twin import ckpt6
    from twin import repro as R
    from twin import campaign as C
    from twin import round6 as R6
    from twin import spaces as SP
    from twin.opt.gp import STATS
    rid = run_id(cfg)
    days = int(os.environ.get("TWIN6_DAYS", cfg.get("days", DAYS)))
    from twin.opt import saas6                    # the SAAS arms' timing rows name the run they came from
    saas6.REC.ctx = dict(run_id=rid, lab=cfg["lab"], plan=cfg["plan"], seed=cfg["seed"], days=days,
                         source=saas6.REC.ctx.get("source", "campaign"))
    if ckpt is not None and Path(ckpt).exists():
        st = ckpt6.load(ckpt)
        if st["run_id"] != rid or st["days"] != days:
            raise ValueError(f"{ckpt} holds {st['run_id']} over {st['days']} days, not {rid} over {days}")
        tw, specs, pols = st["tw"], st["specs"], st["pols"]
        code0, rng0, segments = st["code0"], st["rng0"], st["segments"]
        ckpt6.set_globals_state(st["globals"])
        fits0 = {k: STATS.get(k, 0) - st["gp"].get(k, 0) for k in set(STATS) | set(st["gp"])}
    else:
        code0 = _code()
        R.seed_globals(cfg["seed"])
        rng0 = R.torch_rng_state()
        segments = []
        fits0 = dict(STATS)
        specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], cfg["seed"], 1.0, stock=cfg["stock"])
                 for k in ("flaime_al", "onr_cu")}
        pols = make_policies(cfg["policy"], cfg["seed"])
        from twin import round6b as R6B
        from twin import round6c as R6C
        # Sterling's answers (round 6c's classes), the Dec 4 notes or the supply limit (round 6b's; with every Dec 4
        # switch off they are round 6), or tier 1's engine
        from twin import round6g as R6G
        if R6C.r6c_of(cfg.get("opts")) and R6G.r6g_of(cfg.get("opts")):
            cls = R6G.Twin6g               # round 6g's fixes (on round 6c's)
        elif R6C.r6c_of(cfg.get("opts")):
            cls = R6C.Twin6c
        else:
            cls = R6B.Twin6b if (R6B.d4_of(cfg.get("opts")) or (cfg.get("opts") or {}).get("supply")) else R6.Twin6
        tw = cls(specs, pols, plan=cfg["plan"], seed=cfg["seed"], horizon_days=days, opts=cfg.get("opts"),
                 pol_names=pol_names(cfg["policy"]))
    t0, c0, load0 = time.time(), time.process_time(), os.getloadavg()
    day0 = (tw._loop or {}).get("g", 0.0) / 24.0
    if stop_at is not None or stop_day is not None:
        def _stop(g, _at=stop_at, _day=stop_day):
            if g % 24.0 or g <= day0 * 24.0:                    # at a day's boundary, and not where it started
                return False
            return (_day is not None and g >= _day * 24.0) or (_at is not None and time.time() >= _at)
        tw._stop = _stop
    s = tw.run()
    tw._stop = None
    seg = dict(cpu=R.cpu_model(), from_day=round(day0, 3), cpu_seconds=round(time.process_time() - c0, 1),
               wall_seconds=round(time.time() - t0, 1))
    if s is None:                                               # stopped: saved, to be carried on by a later job
        seg["to_day"] = round(tw._loop["g"] / 24.0, 3)
        segments = segments + [seg]
        n = ckpt6.save(ckpt, dict(run_id=rid, days=days, tw=tw, specs=specs, pols=pols, code0=code0, rng0=rng0,
                                  segments=segments,
                                  globals=ckpt6.globals_state(),
                                  gp={k: STATS[k] - fits0.get(k, 0) for k in STATS}))
        return None, dict(run_id=rid, day=seg["to_day"], bytes=n, segments=segments)
    seg["to_day"] = float(days)
    segments = segments + [seg]
    out = dict(cfg=cfg, days_run=days, seconds=round(sum(x["wall_seconds"] for x in segments), 1),
               gp={k: round(STATS[k] - fits0.get(k, 0), 3) for k in STATS}, campaigns={})
    # the process's own CPU seconds: what a run costs a slice that runs one per vCPU, whatever else this machine was
    # running alongside (``seconds`` is wall time, which stretches when there are more runs than vCPUs); the load
    # averages at its start and end say how busy the machine was; a run carried on from a checkpoint adds up its
    # jobs' shares (``segments``: each job's CPU, CPU seconds and simulated days)
    out["timing"] = dict(wall_seconds=out["seconds"], cpu_seconds=round(sum(x["cpu_seconds"] for x in segments), 1),
                         loadavg_start=[round(x, 2) for x in load0],
                         loadavg_end=[round(x, 2) for x in os.getloadavg()], vcpus=os.cpu_count())
    if len(segments) > 1:
        out["timing"]["segments"] = segments
    T = B2.targets()
    r6 = tw.report6()
    sp = r6["spend"]
    for k in specs:
        c = s[k]
        camp = tw.campaigns[k]
        refs = [{e: w.get(e, 0.0) for e in SP.SPACES[k].elements} for w in SP.REFERENCE[k].values()]
        for d in c["demonstrated"]:
            comp = camp.designs[d["design"]]["composition"]
            d["ref"] = any(all(abs(comp.get(e, 0.0) - r[e]) < 0.06 for e in r) for r in refs)
        new = sorted([d for d in c["demonstrated"] if not d["ref"]], key=lambda d: d["t_h"])
        best, curve_new = 0.0, []
        for d in new:
            best = max(best, d["u"])
            curve_new.append((round(d["t_h"] / 24.0, 3), round(d["spent"], 2), round(best, 4)))
        pol = pols[k]
        n_new = len({d["design"] for d in new})
        # money: to each target, and per new alloy tested, without and with the lab's fixed costs (capital,
        # facility and labour, shared between the campaigns 2 : 1 as round 5's budgets were)
        share = sp["fixed_share"][k]
        direct = sum(sp["totals"]["campaigns"][k][cat] for cat in ("stock", "consumables", "partners_services"))
        fixed = share * sum(sp["totals"]["lab"].values())
        to_t = {}
        for tn in ("T1", "T2"):
            h = B2.hit(curve_new, T[tn][k], 2)
            if h is None:
                to_t[tn] = None
                continue
            at = tw.spend_at(h[0] * 24.0)
            dct = sum(at["campaigns"][k][cat] for cat in ("stock", "consumables", "partners_services"))
            to_t[tn] = dict(day=h[0], direct_usd=round(dct, 2), by=at["campaigns"][k],
                            with_fixed_usd=round(dct + share * sum(at["lab"].values()), 2),
                            lab={kk: round(vv, 2) for kk, vv in at["lab"].items()})
        out["campaigns"][k] = dict(
            spent=round(c["spent"], 2), reference_usd=R6.REFERENCE_USD[k], best=c["best"], best_new=best,
            curve_new=curve_new, n_demonstrated=c["n_demonstrated"], n_new_demonstrated=len(new), n_new_alloys=n_new,
            n_designs=r6["counters"][k]["designed"], n_lots=c["n_lots"], n_builds=c["n_builds"], refused=c["refused"],
            spend_by=c["spend_by"], done=c["done"], stops=c["stops"], status=c["status"],
            n_alloys_made=c["n_alloys_made"], prov_usd=round(camp.prov_usd, 2),
            policy_counts=dict(getattr(pol, "counts", {}) or {}), spend_curve=B3._spend_curve(camp),
            spend_to_target=to_t,
            per_alloy=dict(n_new_alloys=n_new,
                           direct_usd=round(direct / n_new, 2) if n_new else None,
                           with_fixed_usd=round((direct + fixed) / n_new, 2) if n_new else None,
                           direct_total_usd=round(direct, 2), fixed_share_usd=round(fixed, 2),
                           stock_left_usd=sp["stock_left_usd"][k]),
            demonstrated=[{kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in d.items()}
                          for d in sorted(c["demonstrated"], key=lambda d: d["t_h"])])
    out["r4"] = tw.report()
    out["r6"] = r6
    if getattr(tw, "r6c", None) is not None:       # round 6c: the run read at two, three, five and ten years
        from twin import round6c as R6C
        out["readouts"] = R6C.readouts(tw, out)
    out["torch_rng_used"] = R.torch_rng_used(rng0)
    out["env"] = R.fingerprint()
    code1 = _code()
    # twin/ must be the same committed tree from the run's start to its end: a file edited, or a commit that changed
    # twin/, while the run was going marks the row dirty
    code1["twin_tree_start"] = code0.get("twin_tree")
    code1["twin_dirty"] = bool(code0.get("twin_dirty") or code1.get("twin_dirty")
                               or code0.get("twin_tree") != code1.get("twin_tree")) \
        if code1.get("twin_dirty") is not None else None
    out["code"] = code1
    return out, tw


def _code():
    """The commit the row was made from, the tree hash of twin/ at that commit (the same for two commits whose
    twin/ is identical), and whether twin/ differed from it when the row was made."""
    import subprocess
    try:
        g = lambda *a: subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True).stdout
        c = g("rev-parse", "HEAD").strip()
        tree = g("rev-parse", "HEAD:vertical-lab/twin").strip()
        d = g("status", "--porcelain", "--", ".")
        # any file under twin/ that differs from the commit (code or data), apart from documentation
        dirty = [l[3:].strip() for l in d.splitlines() if l.strip() and not l[3:].strip().endswith(".md")]
        return dict(commit=c, twin_tree=tree, twin_dirty=bool(dirty))
    except Exception:
        return dict(commit=None, twin_tree=None, twin_dirty=None)


def events_kept(name, cfg) -> bool:
    """Event logs that go into the repository: the comparison's (``arms``, and tier 1's ``arms_pre``) and seeds 0-1
    of everything else. Every row carries its log's sha256, so a rerun can be checked against a log that was not
    kept."""
    return name in ("arms", "arms_pre") or name in RAND_EXPERIMENTS or cfg["seed"] < 2


def event_log(tw, cfg) -> dict:
    rid = run_id(cfg)
    log = tw.event_log(meta=dict(cfg=cfg, run_id=rid))
    cash = {}
    for k, c in tw.campaigns.items():
        agg = {}
        for t, u, cat, _ in c.cash:
            key = (int(t // 24), cat)
            agg[key] = agg.get(key, 0.0) + u
        cash[k] = sorted((d, cat, round(u, 2)) for (d, cat), u in agg.items())
    log["round6"] = dict(stock={k: dict(use=c.use_log, orders=c.stock_orders, stockouts=c.stockouts)
                                for k, c in tw.campaigns.items()},
                         held=tw.held_log, daily={k: v for k, v in tw.daily.items()}, cash_daily=cash,
                         crucibles={f: p.uses for f, p in tw.fac4.pools.items()})
    return B2._jsonable(log)


CKPTS = OUT / "checkpoints"             # runs stopped at a job's limit, to be carried on (twin/ckpt6.py)


def ckpt_path(rid) -> Path:
    return CKPTS / f"{rid}.ckpt.xz"


def run_one(cfg: dict, name: str | None = None, stop_at=None) -> dict:
    """One run of the grid: its row, and its event log written to ``events/``. A run with a checkpoint carries on
    from it; with ``stop_at`` (epoch seconds) a run still going then is saved at the next simulated day and
    ``dict(cfg=..., checkpointed=...)`` is returned instead of a row. The checkpoint is removed once the row is
    written."""
    rid = run_id(cfg)
    ck = ckpt_path(rid)
    if stop_at is not None and time.time() >= stop_at and not ck.exists():
        return dict(cfg=cfg, not_started=True)               # too late to start: leave it to the next job
    out, tw = simulate(cfg, ckpt=ck, stop_at=stop_at)
    if out is None:
        return dict(cfg=cfg, checkpointed=tw)
    data = json.dumps(event_log(tw, cfg)).encode()
    out["events_sha256"] = hashlib.sha256(data).hexdigest()
    EVENTS.mkdir(parents=True, exist_ok=True)
    (EVENTS / f"{rid}.json.xz").write_bytes(lzma.compress(data, preset=6))
    out["events_file"] = f"out/twin6/events/{rid}.json.xz"
    out["events_kept"] = events_kept(name or by_id().get(rid, ("", None))[0], cfg)
    return json.loads(json.dumps(B2._jsonable(out)))


def _safe(args):
    name, cfg, stop_at = args
    try:
        return run_one(cfg, name, stop_at)
    except Exception:
        import traceback
        return dict(cfg=cfg, error=traceback.format_exc()[-4000:])


def read_events(path) -> dict:
    p = Path(path)
    b = p.read_bytes()
    return json.loads(lzma.decompress(b) if p.suffix == ".xz" else b)


# ------------------------------------------------------------------------------------------------- rows on disk
def _slice_files(name):
    """An experiment's slice files of rows. A slice's errors (``<name>.slice-<K>.errors.jsonl``, which the same
    pattern matches) are not rows: a failed run must stay to do, and must not count as a seed."""
    return sorted(p for p in RUNS.glob(f"{name}.slice-*.jsonl") if not p.name.endswith(".errors.jsonl"))


def _lines(name):
    """An experiment's rows: the packed file, rows appended since, and any slice's rows not yet folded in."""
    out = []
    px = RUNS / f"{name}.jsonl.xz"
    if px.exists():
        out += lzma.decompress(px.read_bytes()).decode().splitlines()
    for p in [RUNS / f"{name}.jsonl"] + _slice_files(name):
        if p.exists():
            out += p.read_text().splitlines()
    return [l for l in out if l.strip()]


def _done(name):
    done = set()
    for line in _lines(name):
        try:
            done.add(run_id(json.loads(line)["cfg"]))
        except Exception:
            pass
    return done


def load(name):
    return [json.loads(l) for l in _lines(name)]


def pack(keep_appended=False):
    for name in EXPERIMENTS:
        p = RUNS / f"{name}.jsonl"
        if not p.exists():
            continue
        seen, keep = set(), []
        for line in _lines(name):
            try:
                rid = run_id(json.loads(line)["cfg"])
            except Exception:
                continue
            if rid not in seen:
                seen.add(rid)
                keep.append(line)
        (RUNS / f"{name}.jsonl.xz").write_bytes(lzma.compress(("\n".join(keep) + "\n").encode(),
                                                              preset=9 | lzma.PRESET_EXTREME))
        if not keep_appended:
            p.unlink()
        print(f"{name}: {len(keep)} rows packed")


def fold():
    """Append every slice's rows to its experiment's appended file (one row per run id, the first kept), remove the
    slice files, and pack. Prints what each slice brought and anything that came twice."""
    for name in EXPERIMENTS:
        have = _done_no_slices(name)
        for p in _slice_files(name):                                   # a slice's errors stay where they are
            new, twice = [], []
            for line in p.read_text().splitlines():
                if not line.strip():
                    continue
                rid = run_id(json.loads(line)["cfg"])
                (twice if rid in have else new).append((rid, line))
                have.add(rid)
            with (RUNS / f"{name}.jsonl").open("a") as fh:
                for _, line in new:
                    fh.write(line + "\n")
            p.unlink()
            print(f"{p.name}: {len(new)} rows folded in" + (f"; already there: {[r for r, _ in twice]}" if twice else ""))
    pack()


def _done_no_slices(name):
    done = set()
    px = RUNS / f"{name}.jsonl.xz"
    lines = lzma.decompress(px.read_bytes()).decode().splitlines() if px.exists() else []
    p = RUNS / f"{name}.jsonl"
    lines += p.read_text().splitlines() if p.exists() else []
    for line in lines:
        if line.strip():
            done.add(run_id(json.loads(line)["cfg"]))
    return done


# ------------------------------------------------------------------------------------------------- timing
# Round 5's own ratios of a plan's seconds to the parallel plan's (out/twin5/runs: the medians of plans/arms for the
# heuristic and the funnel, plans_net/net for BOFN), for a plan group with no two-year run of its own.
R5_PLAN_RATIO = {"fast": {"wait": 56 / 48, "external": 39 / 48}, "gp": {"wait": 648 / 1593, "external": 917 / 1593}}


def base_cfg(cfg):
    """The arms group a group's time is judged against: the same lab and policy, stocked, nominal options, the main
    scale (the automated lab's plans against its parallel plan)."""
    plan = "external" if cfg["lab"] == "conventional" else "parallel"
    return _cfg(cfg["lab"], plan, cfg["policy"], "reorder", cfg["seed"], dec4=False)


def _off(cfg):
    """The same run without the Dec 4 notes or round 6c, over two years and stocked (a ``generous`` arm as its
    ``reorder`` one): the run ``checks/smoke.json`` timed (tier 1's engine)."""
    o = dict(cfg.get("opts") or {})
    o.pop("dec4", None)
    r6c = o.pop("r6c", None)
    o.pop("pre0", None)
    out = dict(cfg, opts=o)
    if r6c:
        out.update(days=DAYS, stock="reorder" if cfg["stock"] == "generous" else cfg["stock"])
    return out


def dec4_factor(rec=None) -> dict:
    """A run's seconds with the Dec 4 notes over the same run's without them, by policy class and lab: measured on the
    GP check's short runs and the Dec 4 pilot (``checks/dec4_pilot.json``, ``time_factor``); missing where it was not
    measured (taken as 1)."""
    if rec is None:
        p = CHECKS / "dec4_pilot.json"
        rec = json.loads(p.read_text()) if p.exists() else {}
    return rec.get("time_factor", {})


def _pclass(policy):
    return "fast" if policy == "fast" else "gp"


def stream_cost(rec=None) -> dict:
    """Seconds of runtime per simulated day per unit of HPC scale, by policy class and lab: the slope of the HPC
    pilot's runs (``checks/hpc_pilot.jsonl``: the same seeds at several scales) over scale, as ``smoke.json`` records
    it (``stream_cost``; ``smoke_merge.py`` writes it)."""
    if rec is None:
        p = CHECKS / "smoke.json"
        rec = json.loads(p.read_text()) if p.exists() else {}
    return rec.get("stream_cost", {})


def _secs(rec) -> float:
    """A timing record's seconds: its CPU seconds where it has them (a run's cost on one vCPU of a busy runner, which
    is how a slice runs them), else its wall seconds."""
    return float(rec.get("cpu_seconds") or rec["seconds"])


def timings(groups=None, k=None, dec4f=None, saas=None, r6f=None, r6g=None) -> dict:
    """Seconds a two-year run of each group takes, with how each was found (``checks/smoke.json``). A run's time is
    its work plus the HPC stream's, which grows with the scale and not with anything else the grid varies: about
    ``k`` seconds a simulated day per unit of scale (``stream_cost``, measured by the pilot). So:

    * ``measured``: a two-year run of the group's own seed 0 on this runner;
    * otherwise its arms group's two-year run (``base_cfg``: the same lab and policy, stocked, the main plan), with
      the stream's cost moved from that run's scale to the group's (``k`` x scale difference x 730 days); for one of
      the automated lab's other plans, the arms group's work times that plan's measured ratio to the parallel plan
      (``variant_ratios``: its own policy's, else its class's), else round 5's ratio (``R5_PLAN_RATIO``); for lean
      stock, times lean's measured ratio to the stocked arm where there is one; anything else (decision windows, the
      atomizer's cycle, late crucibles, all-new equipment) as its arms group, whose work it shares;
    * with no two-year run to go by, the shortened run scaled by days (a lower bound for BOFN and pKGFN);
    * a group with the Dec 4 notes (``r6b_``): its own two-year run, else all of the above for the same group without
      them (what ``smoke.json`` timed), times the notes' measured factor (``dec4_factor``; 1 where not measured);
    * the SAAS comparison's groups (issue 551), which nothing above times: the SAAS cost model's estimate (``saas``;
      by default, when ``groups`` is read from ``smoke.json``, ``saas_costs()``);
    * round 6f (every GP on all its rows): each GP arm's group as round 6f's cost model gives it (``r6f``; by default,
      when ``groups`` is read from ``smoke.json``, ``r6f_costs()``): the above plus the GP work the cap left out, or,
      for GP-BO and SAASBO, the engine plus the GP work uncapped (twin/opt/think6_cost.py).
    """
    if groups is None:
        p = CHECKS / "smoke.json"
        rec = json.loads(p.read_text()) if p.exists() else {}
        groups = rec.get("groups", {})
        k = stream_cost(rec) if k is None else k
        saas = saas_costs() if saas is None else saas
        r6f = r6f_costs() if r6f is None else r6f
        r6g = r6g_costs() if r6g is None else r6g
    k = k or {}
    cfgs, real = {}, {}                           # groups as timed (without the Dec 4 notes); each group's timed key
    for name, cs in EXPERIMENTS.items():
        for c in cs:
            if c["seed"] == 0:
                c0 = _off(c)
                cfgs[group_key(c0)] = (name, c0)
                real[group_key(c)] = (group_key(c0), c)
    full_at = {}                                  # base group key -> (seconds, scale) of a two-year run
    for g, e in groups.items():
        f = e.get("full")
        if f:
            full_at[g] = (_secs(f), f.get("scale", HPC_SCALE))
    ratios = variant_ratios(groups, k, cfgs)
    out = {}
    for g, (name, c) in cfgs.items():
        e = groups.get(g) or {}
        sc = (c["opts"].get("hpc") or {}).get("scale", HPC_SCALE)
        kk = (k.get(_pclass(c["policy"])) or {}).get(c["lab"])
        if e.get("full") and e["full"].get("scale", HPC_SCALE) == sc:
            out[g] = dict(seconds_2y=_secs(e["full"]), how=e["full"].get("how") or "measured (two years, seed 0)")
            continue
        base = base_cfg(c)
        cand = []                                      # the base's two-year runs, at whatever scale they were made
        for s_f in sorted(set(HPC_SCALES) | {HPC_SCALE}):
            bb = dict(base, seed=0, opts=dict(base["opts"], hpc=dict(scale=s_f)))
            if group_key(bb) in full_at:
                cand.append(full_at[group_key(bb)])
        fb = min(cand, key=lambda x: abs(math.log(x[1] / sc))) if cand else None
        if fb is not None and kk is not None:
            secs, s_f = fb
            work = secs - kk * s_f * DAYS
            how = f"its arms group's two years at {s_f:g}x"
            if c["plan"] == "wait" or (c["lab"] == "vertical" and c["plan"] == "external"):
                r, src = _ratio(ratios, c, ("plan", c["plan"]))
                if r is None:
                    r, src = R5_PLAN_RATIO[_pclass(c["policy"])][c["plan"]], "round 5's"
                work *= r
                how += f", its work x {src} {c['plan']} ratio ({r:.2f})"
            if c["stock"] != "reorder":
                r, src = _ratio(ratios, c, ("stock", c["stock"]))
                if r is not None:
                    work *= r
                    how += f", its work x {src} {c['stock']}-stock ratio ({r:.2f})"
            if sc != s_f:
                how += f", the stream's cost moved to {sc:g}x ({kk:.4f} s a day per unit of scale)"
            out[g] = dict(seconds_2y=round(max(work, 0.0) + kk * sc * DAYS, 1), how=how)
            continue
        sh = e.get("short")
        if sh:
            out[g] = dict(seconds_2y=round(_secs(sh) * DAYS / sh["days"], 1),
                          how=f"a {sh['days']}-day run scaled by days (a lower bound)")
    # a group with the Dec 4 notes: its own two-year run where there is one, else the same group without them times
    # the notes' measured factor (``dec4_factor``)
    fac = dec4_factor() if dec4f is None else dec4f
    for g, (g0, c) in real.items():
        if g == g0 or g0 not in out:
            continue
        f = (groups.get(g) or {}).get("full")
        if f and f.get("scale", HPC_SCALE) == ((c["opts"].get("hpc") or {}).get("scale", HPC_SCALE)):
            out[g] = dict(seconds_2y=_secs(f), how=f.get("how") or "measured (two years, seed 0)")
            continue
        r = (fac.get(_pclass(c["policy"])) or {}).get(c["lab"])
        if r is None:
            out[g] = dict(seconds_2y=out[g0]["seconds_2y"],
                          how=out[g0]["how"] + "; the Dec 4 notes' factor not measured (taken as 1)")
            continue
        # the notes change the lab's work, not the HPC stream's: the factor applies to the run's time less the stream
        kk = (k.get(_pclass(c["policy"])) or {}).get(c["lab"]) or 0.0
        stream = kk * ((c["opts"].get("hpc") or {}).get("scale", HPC_SCALE)) * DAYS
        work = max(out[g0]["seconds_2y"] - stream, 0.0)
        out[g] = dict(seconds_2y=round(work * r + stream, 1),
                      how=out[g0]["how"] + f"; its work (less the stream) x {r:.2f} for the Dec 4 notes (measured)")
    # round 6c's runs past two years: the automated lab's networks at their arm's late rate (``late_rates``: tier 1's
    # segments from day 560 on, where their cost a day stops growing), anything else by days
    lr = late_rates()
    for g, (g0, c) in real.items():
        D = int(c.get("days", DAYS))
        if g not in out or D == DAYS:
            continue
        s2 = out[g]["seconds_2y"]
        r = lr.get((c["policy"], c["lab"]))
        if r is not None and D > DAYS:
            out[g]["seconds"] = round(s2 + r[0] * (D - DAYS), 1)
            out[g]["seconds_high"] = round(s2 + r[1] * (D - DAYS), 1)
            out[g]["how"] += (f"; then {D - DAYS} days at {r[0]:g} CPU-s a day (tier 1's median late rate for the "
                              f"arm; its 75th percentile, {r[1]:g}, gives seconds_high)")
        else:
            out[g]["seconds"] = round(s2 * D / DAYS, 1)
            out[g]["how"] += f"; times {D}/{DAYS} days"
    # the SAAS comparison's groups (issue 551), none of which has a timed run yet: the SAAS cost model's estimate
    # (``python -m twin.opt.saas6 estimate``: out/twin6/saas/cost.json, from the runner's NUTS fits and a GP-BO run)
    for g, (g0, c) in real.items():
        if g not in out and g in (saas or {}):
            out[g] = dict(saas[g])
    # round 6f: every GP arm with its GPs uncapped (``python -m twin.opt.think6_cost``: out/twin6/checks/r6f/cost6f.json)
    for g, v in (r6f or {}).items():
        if g in real:
            out[g] = dict(v)
    # round 6g: its groups as its cost estimate gives them (out/twin6/checks/r6g/cost6g.json, made by cost6g.py there)
    for g, v in (r6g or {}).items():
        if g in real:
            out[g] = dict(v)
    # random search (issue 592): its groups as timed on the runner (out/twin6/random/cost.json)
    for g, v in rand_costs().items():
        if g in real and g not in out:
            out[g] = dict(v)
    return out


def rand_costs() -> dict:
    """Seconds of each random-search group's run (issue 592: ``seconds_2y``, ``seconds``, ``how``), from a timed
    five-year run of seed 0 in each lab (out/twin6/random/cost.json, ``groups``)."""
    p = HERE.parent / "out" / "twin6" / "random" / "cost.json"
    return (json.loads(p.read_text()).get("groups") or {}) if p.exists() else {}


def r6g_costs() -> dict:
    """Seconds of each round 6g group's run (``seconds_2y``, ``seconds``, ``seconds_high``, ``how``), as round 6g's
    estimate gives them (out/twin6/checks/r6g/cost6g.json, ``groups``)."""
    p = CHECKS / "r6g" / "cost6g.json"
    return (json.loads(p.read_text()).get("groups") or {}) if p.exists() else {}


def r6f_costs() -> dict:
    """Seconds of each GP arm's group with round 6f's switches on (``seconds_2y``, ``seconds``, ``seconds_high``,
    ``how``), as round 6f's cost model gives them (out/twin6/checks/r6f/cost6f.json, ``groups``)."""
    p = CHECKS / "r6f" / "cost6f.json"
    return (json.loads(p.read_text()).get("groups") or {}) if p.exists() else {}


def saas_costs() -> dict:
    """Seconds of each SAAS-comparison group's run (``seconds_2y``, ``seconds``, ``seconds_high``, ``how``), as the
    SAAS cost model gives them (out/twin6/saas/cost.json, ``groups``)."""
    p = HERE.parent / "out" / "twin6" / "saas" / "cost.json"
    return (json.loads(p.read_text()).get("groups") or {}) if p.exists() else {}


def late_rates() -> dict:
    """CPU seconds a simulated day past day 560 in the automated lab's network arms, by (policy, lab): (median, 75th
    percentile) of tier 1's stocked arm (``checks/r6c/cost.json``, made by ``checks/r6c/cost.py``)."""
    p = CHECKS / "r6c" / "cost.json"
    rec = json.loads(p.read_text()) if p.exists() else {}
    out = {}
    for key, v in (rec.get("arms") or {}).items():
        pol, lab, stock = key.split("/")
        if stock == "reorder" and v.get("late_rate_median"):
            out[(pol, lab)] = (float(v["late_rate_median"]), float(v["late_rate_p75"]))
    return out


def variant_ratios(groups, k, cfgs) -> dict:
    """Measured ratios of a run's work (its CPU seconds less the stream's) between a variant and the stocked arm it
    is otherwise priced from: a lean-stock arm against the stocked one (``("stock", "lean")``) and the automated lab's
    other plans against its parallel plan (``("plan", plan)``), from two-year runs of seed 0 at the same scale, by
    ``(policy, lab, variant)`` and, the mean over the policies measured, ``(class, lab, variant)``."""
    rec = {}
    for g, e in groups.items():
        f = e.get("full")
        if not f or g not in cfgs:
            continue
        c = cfgs[g][1]
        o = c["opts"]
        if o.get("decisions", "nominal") != "nominal" or o.get("atom", "derived") != "derived" \
                or not o.get("used", True) or (o.get("crucibles") or {}).get("late_d"):
            continue
        sc = (o.get("hpc") or {}).get("scale", HPC_SCALE)
        main = "external" if c["lab"] == "conventional" else "parallel"
        if (c["plan"] == main) == (c["stock"] == "reorder"):
            continue                                      # the stocked arm itself, or two changes at once
        ref = group_key(_cfg(c["lab"], main, c["policy"], "reorder", 0, hpc=dict(scale=sc), dec4=False))
        fr = (groups.get(ref) or {}).get("full")
        kk = (k.get(_pclass(c["policy"])) or {}).get(c["lab"])
        if not fr or fr.get("scale", HPC_SCALE) != sc or kk is None:
            continue
        w, w0 = _secs(f) - kk * sc * DAYS, _secs(fr) - kk * sc * DAYS
        if w0 <= 0:
            continue
        var = ("stock", c["stock"]) if c["plan"] == main else ("plan", c["plan"])
        rec[(c["policy"], c["lab"], var)] = w / w0
    out = dict(rec)
    by_cls = {}
    for (pol, lab, var), r in rec.items():
        by_cls.setdefault((_pclass(pol), lab, var), []).append(r)
    for key, v in by_cls.items():
        out[key] = sum(v) / len(v)
    return out


def _ratio(ratios, c, var):
    """A measured variant ratio for config ``c``: its own policy's, else its policy class's (None: not measured)."""
    r = ratios.get((c["policy"], c["lab"], var))
    if r is not None:
        return r, "the measured"
    r = ratios.get((_pclass(c["policy"]), c["lab"], var))
    if r is not None:
        return r, f"{_pclass(c['policy'])}'s measured"
    return None, None


def est_seconds(cfg, tm=None) -> float | None:
    tm = timings() if tm is None else tm
    t = tm.get(group_key(cfg))
    return None if t is None else float(t.get("seconds", t["seconds_2y"]))


def _left():
    out = []
    for name, cfgs in EXPERIMENTS.items():
        done = _done(name)
        out += [(name, c) for c in cfgs if run_id(c) not in done]
    return out


def order(todo):
    """The order of work: by tier, the first 12 seeds of an arm before its last 4, seed by seed across arms."""
    return sorted(todo, key=lambda t: (TIERS.get(t[0], 9), t[1]["seed"] >= FLOOR, t[1]["seed"], t[0], run_id(t[1])))


# ------------------------------------------------------------------------------------------------- running
def _run(todo, workers, suffix="", stop_at=None):
    RUNS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    n_err = 0
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as ex:      # a fresh interpreter for every run
        futs = {ex.submit(_safe, (name, c, stop_at)): (name, c) for name, c in todo}
        for fut in as_completed(futs):
            name, c = futs[fut]
            res = fut.result()
            if res.get("checkpointed"):
                ck = res["checkpointed"]
                print(f"  {name} {run_id(c)}: stopped at day {ck['day']:g} and saved to "
                      f"{os.path.relpath(ckpt_path(run_id(c)), HERE.parent)} ({ck['bytes'] / 1e6:.1f} MB); the next "
                      f"job given this id carries it on", flush=True)
                continue
            if res.get("not_started"):
                print(f"  {name} {run_id(c)}: not started (the job's time is up)", flush=True)
                continue
            if "error" in res:
                n_err += 1
                with (RUNS / f"{name}{suffix}.errors.jsonl").open("a") as fh:
                    fh.write(json.dumps(B2._jsonable(res)) + "\n")
                print(f"  {name} {run_id(c)}: ERROR {res['error'].splitlines()[-1]}", flush=True)
                continue
            with (RUNS / f"{name}{suffix}.jsonl").open("a") as fh:
                fh.write(json.dumps(res) + "\n")
            ckpt_path(run_id(c)).unlink(missing_ok=True)
            print(f"  {name} {run_id(c)}: Al {res['campaigns']['flaime_al']['best_new']:.3f} "
                  f"Cu {res['campaigns']['onr_cu']['best_new']:.3f} ({res['seconds']} s; "
                  f"{time.time() - t0:.0f} s in)", flush=True)
    return n_err


def run(names, workers=4):
    todo = order([(n, c) for n, c in _left() if n in names])
    print(f"{len(todo)} runs to do", flush=True)
    return _run(todo, workers)


def run_ids(ids, workers=4, slice_k=None, hours=None):
    """Run the given run ids (a compute slice's list), skipping those already done. Rows go to
    ``runs/<experiment>.slice-<K>.jsonl`` with ``--slice K`` (so slices never write the same file), else to
    ``runs/<experiment>.jsonl``."""
    table = by_id()
    unknown = [i for i in ids if i not in table]
    if unknown:
        raise SystemExit(f"unknown run ids: {unknown[:5]}{' ...' if len(unknown) > 5 else ''}")
    done = {n: _done(n) for n in EXPERIMENTS}
    todo = [table[i] for i in ids if i not in done[table[i][0]]]
    n_ck = sum(1 for _, c in todo if ckpt_path(run_id(c)).exists())
    print(f"{len(ids)} ids, {len(ids) - len(todo)} already done, {len(todo)} to run ({n_ck} carried on from a "
          f"checkpoint)", flush=True)
    tm = timings()
    # the long ones first, and a run with a checkpoint before any that starts from nothing
    todo.sort(key=lambda t: (not ckpt_path(run_id(t[1])).exists(), -(est_seconds(t[1], tm) or 0.0)))
    stop_at = None if hours is None else time.time() + float(hours) * 3600.0
    return _run(todo, workers, f".slice-{slice_k}" if slice_k is not None else "", stop_at)


SLICE_CORE_H = 16.0                    # a slice's core-hours: 4 h on a 4-core runner, inside a 6-h job with set-up


def slices(n: int, groups=None):
    """Split the runs left (optionally only some experiments or tiers: ``arms``, ``tier1`` ...) into ``n`` lists of
    about equal estimated run time (``n`` = 0: as many as keep each at or under ``SLICE_CORE_H`` core-hours), written
    to ``out/twin6/slices/slice-<k>.txt``, the longest runs first in each."""
    import math as _m
    tm = timings()
    todo = order(_left())
    if groups:
        want = set(groups)
        todo = [t for t in todo if t[0] in want or f"tier{TIERS.get(t[0], 9)}" in want]
    est = [(est_seconds(c, tm) or 600.0, name, c) for name, c in todo]
    if n <= 0:
        n = max(1, _m.ceil(sum(e[0] for e in est) / 3600.0 / SLICE_CORE_H))
    bins = [[0.0, []] for _ in range(n)]
    for sec, name, c in sorted(est, key=lambda x: -x[0]):
        b = min(bins, key=lambda b: b[0])
        b[0] += sec
        b[1].append((sec, run_id(c)))
    SLICES.mkdir(parents=True, exist_ok=True)
    for k, (sec, ids) in enumerate(bins, 1):
        (SLICES / f"slice-{k}.txt").write_text("\n".join(i for _, i in ids) + "\n")
        longest = max((x for x, _ in ids), default=0.0)
        print(f"slice-{k}.txt: {len(ids)} runs, about {sec / 3600:.1f} core-hours, "
              f"{max(sec / 4, longest) / 3600:.1f} h on 4 cores (its longest run {longest / 3600:.1f} h)")


# ------------------------------------------------------------------------------------------------- a plan of jobs
PLAN_HOURS = 5.2                       # a job's time for runs (``ids --hours``): six hours less set-up, the GP check,
                                       # the upload and a margin
PLAN_OVERHEAD_H = 0.25                 # a job's set-up, GP check and upload (out/twin6/slices/README.md)
PLAN_CONCURRENCY = 20                  # jobs GitHub runs at once for a free organization's public repository


def job_waves(durs, workers=4, hours=PLAN_HOURS):
    """How ``ids --hours`` gets through one job's runs in successive jobs ("waves"). ``durs``: the runs' hours. As
    ``ids`` does: in each wave ``workers`` runs at a time, those carried over from a checkpoint first, then the
    longest first; a run still going at ``hours`` stops (at its next simulated day) and carries on first in the next
    wave; a run not started by then waits for the next. Returns each wave's busy hours (its last worker's end)."""
    queue = [[d, d, False] for d in durs]           # [hours left, hours in all, carried over]
    walls = []
    while queue:
        queue.sort(key=lambda q: (not q[2], -q[1]))
        free = [0.0] * workers
        nxt, end = [], 0.0
        for q in queue:
            w = min(range(workers), key=lambda i: free[i])
            s = free[w]
            if s >= hours:
                nxt.append(q)
                continue
            if s + q[0] <= hours:
                free[w] = s + q[0]
            else:
                q[0] -= hours - s
                q[2] = True
                free[w] = hours
                nxt.append(q)
            end = max(end, free[w])
        walls.append(end)
        queue = nxt
        if len(walls) > 20000:             # round 6f: uncapped, a network decade run takes hundreds of 23-hour tasks
            raise RuntimeError("a run that never ends")
    return walls


def _lpt(est, n):
    """Longest processing time first: each run (the longest first) to the job with the least estimated work so far."""
    bins = [[0.0, k, []] for k in range(1, n + 1)]
    for sec, name, c in est:
        b = min(bins, key=lambda b: (b[0], b[1]))
        b[0] += sec
        b[2].append((sec, name, c))
    return bins


def _plan_eval(bins, speed, workers, hours, overhead, concurrency):
    """Waves and wall-clock for jobs ``bins`` on a runner ``speed`` times as slow as the one the seconds are for."""
    walls = [job_waves([s * speed / 3600.0 for s, _, _ in b[2]], workers, hours) for b in bins]
    n_w = max(len(w) for w in walls)
    per_wave = []
    for i in range(n_w):
        lens = sorted((w[i] + overhead for w in walls if len(w) > i), reverse=True)
        slots = [0.0] * min(concurrency, len(lens))
        for x in lens:                              # the jobs of a wave on ``concurrency`` runners, longest first
            j = min(range(len(slots)), key=lambda k: slots[k])
            slots[j] += x
        per_wave.append(dict(jobs=len(lens), wall_h=round(max(slots), 2), runner_h=round(sum(lens), 1)))
    return dict(waves=n_w, wall_h=round(sum(w["wall_h"] for w in per_wave), 2), per_wave=per_wave,
                runner_h=round(sum(w["runner_h"] for w in per_wave), 1),
                job_waves=[len(w) for w in walls])


# Round 6f (every GP on all its rows): the runs too slow for 6-hour waves, or too big for a hosted runner's 16 GB, go
# to BYU's supercomputer: every GP arm of the automated lab, whose GPs grow to thousands of rows (GP-BO about 37
# CPU-hours a five-year run, SAASBO 175, BOFN 726, pKGFN 1,005; a network about 5 GB at two years and 25 at five), and
# every SAAS arm in either lab (SAASBO, BOFN-SAAS: the conventional lab's BOFN-SAAS about 105 CPU-hours a run), whose
# NUTS draws come from JAX, which the GP check doesn't cover, so that each such run stays on one CPU family (an ORC
# plan's CONSTRAINT) instead of crossing whatever runners its Actions waves get; notes 17.10.
# ``plan(..., where="heavy")`` cuts those alone, ``where="light"`` the rest, so that one experiment can be split between
# an ORC plan and an Actions plan.
HEAVY_POLICIES = ("gpbo", "bofn3", "pkgfn3", "saasbo", "bofn3_saas")
SAAS_JAX = ("saasbo", "bofn3_saas")


def heavy(cfg) -> bool:
    """Round 6f: does this run go to ORC (every GP arm of the automated lab, and every SAAS arm in either lab, every
    GP uncapped)?"""
    r6c = (cfg.get("opts") or {}).get("r6c")
    uncap = bool(r6c) and not (isinstance(r6c, dict) and r6c.get("uncap") is False)
    return uncap and cfg["policy"] in HEAVY_POLICIES and (cfg["lab"] == "vertical" or cfg["policy"] in SAAS_JAX)


def plan(groups, name, jobs=None, speeds=None, hours=PLAN_HOURS, workers=4, overhead=PLAN_OVERHEAD_H,
         concurrency=PLAN_CONCURRENCY, out=None, note=None, where=None):
    """A plan of jobs for a workflow (vertical-lab/ci/twin-slices.yml): the runs left in ``groups`` (experiments or
    tiers) packed into jobs by LPT on their estimated seconds (``timings``), each job a list of run ids that one
    runner works through with ``ids --hours``, wave after wave, a run longer than a wave carried over by checkpoint.
    ``speeds``: {label: how many times slower than the runner the seconds were measured on}; the number of jobs, unless
    given, is the one (up to ``concurrency``, so that a wave's jobs all run at once) with the fewest waves at the
    speeds together, then the least wall-clock, then the fewest jobs: a public repository's runners cost nothing, and
    a wave can't be shorter than its longest run's share. Written to ``out/twin6/slices/<name>.json``."""
    tm = timings()
    todo = order(_left())
    want = set(groups)
    todo = [t for t in todo if t[0] in want or f"tier{TIERS.get(t[0], 9)}" in want]
    if where is not None:                  # round 6f: one side of the split (``heavy``)
        if where not in ("heavy", "light"):
            raise SystemExit(f"--where {where}: heavy or light")
        todo = [t for t in todo if heavy(t[1]) == (where == "heavy")]
    if not todo:
        raise SystemExit(f"no runs left in {sorted(want)}" + (f" ({where})" if where else ""))
    missing = [run_id(c) for _, c in todo if est_seconds(c, tm) is None]
    if missing:
        raise SystemExit(f"no time estimate for {missing[:5]}")
    est = sorted([(est_seconds(c, tm), n, c) for n, c in todo], key=lambda x: (-x[0], run_id(x[2])))
    speeds = speeds or {"reference": 1.0}
    total = sum(e[0] for e in est)
    floor = {sp: len(job_waves([est[0][0] * f / 3600.0], workers, hours)) for sp, f in speeds.items()}
    cand = {}
    lo = max(1, math.ceil(total * min(speeds.values()) / 3600.0 / (workers * hours * max(floor.values()))))
    for n in range(lo, max(lo, concurrency) + 1):
        bins = _lpt(est, n)
        ev = {sp: _plan_eval(bins, f, workers, hours, overhead, concurrency) for sp, f in speeds.items()}
        cand[n] = (bins, ev)
    if jobs is None:                       # the fewest waves, then the least wall-clock (to 0.1 h), then fewest jobs
        jobs = min(cand, key=lambda n: (sum(cand[n][1][sp]["waves"] for sp in speeds),
                                        round(sum(cand[n][1][sp]["wall_h"] for sp in speeds), 1), n))
    if jobs not in cand:
        bins = _lpt(est, jobs)
        cand[jobs] = (bins, {sp: _plan_eval(bins, f, workers, hours, overhead, concurrency) for sp, f in speeds.items()})
    bins, ev = cand[jobs]
    code = _code()
    rec = dict(
        name=name,
        what=(f"round 6's compute plan '{name}': the runs of {', '.join(sorted(want))} packed into {jobs} jobs by LPT "
              f"on their estimated CPU seconds (twin/bench6.py plan); each job is one runner working through its "
              f"run ids with `ids --hours {hours:g}`, a wave at a time, a run still going at {hours:g} h carried on "
              f"by the same job of the next wave from its checkpoint. Everything is simulated."),
        made_by=f"python -m twin.bench6 plan {' '.join(groups)} --name {name}" + (f" --jobs {jobs}" if jobs else "")
                + (f" --where {where}" if where else ""), where=where,
        twin_tree=code.get("twin_tree"), commit=code.get("commit"), twin_dirty=code.get("twin_dirty"),
        hours=hours, workers=workers, overhead_h=overhead, concurrency=concurrency, speeds=speeds,
        n_runs=len(est), cpu_hours=round(total / 3600.0, 1),
        expected={sp: dict(waves=e["waves"], wall_h=e["wall_h"], runner_h=e["runner_h"], per_wave=e["per_wave"],
                           least_waves=floor[sp]) for sp, e in ev.items()},
        alternatives={str(n): {sp: dict(waves=e["waves"], wall_h=e["wall_h"], runner_h=e["runner_h"])
                               for sp, e in v[1].items()} for n, v in sorted(cand.items())},
        jobs=[dict(job=b[1], est_cpu_h=round(b[0] / 3600.0, 2), n_runs=len(b[2]),
                   waves={sp: ev[sp]["job_waves"][i] for sp in speeds},
                   runs=[run_id(c) for _, _, c in b[2]]) for i, b in enumerate(bins)],
        runs={run_id(c): dict(experiment=n, est_cpu_s=round(s), how=tm[group_key(c)]["how"]) for s, n, c in est})
    if note:
        rec["note"] = note
    p = Path(out) if out else SLICES / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(f"{p}: {len(est)} runs, {total / 3600:.0f} CPU-hours, {jobs} jobs; " +
          "; ".join(f"{sp} ({f:g}x): {ev[sp]['waves']} waves, {ev[sp]['wall_h']:.1f} h wall, "
                    f"{ev[sp]['runner_h']:.0f} runner-hours" for sp, f in speeds.items()))
    return rec


def smoke(days=None, groups=None, workers=3, seed=0):
    """Seed 0 of each group (or of the groups or experiments named), run for ``days`` simulated days (None: the two
    full years), timed, the rows not kept (outputs under /tmp). Writes ``checks/smoke.json``: each group's
    shortened run (``short``, the latest) and two-year run (``full``), with the CPU, the commit and how many ran at
    once. ``timings`` turns them into each group's seconds for two years."""
    from twin import repro as R
    seen, todo = set(), []
    for name, cfgs in EXPERIMENTS.items():
        for c in cfgs:
            g = group_key(c)
            if c["seed"] == seed and g not in seen and (not groups or g in groups or name in groups):
                seen.add(g)
                todo.append((name, c))
    if days is not None:
        os.environ["TWIN6_DAYS"] = str(int(days))
    else:
        os.environ.pop("TWIN6_DAYS", None)
    os.environ.setdefault("TWIN6_OUT", "/tmp/twin6smoke")
    p = CHECKS / "smoke.json"
    rec = json.loads(p.read_text()) if p.exists() else dict(groups={})
    rec["what"] = ("seed 0 of each group of the grid, timed on the runner that built it (twin/bench6.py smoke); "
                   "'short' is a shortened run (it shows the group runs and what it costs a day), 'full' a two-year "
                   "run; twin/bench6.py timings() turns them into seconds for two years")
    t0 = time.time()
    tm = timings()
    todo.sort(key=lambda t: -(est_seconds(t[1], tm) or 0.0))
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as ex:
        futs = {ex.submit(_smoke_one, c): (name, c) for name, c in todo}
        for fut in as_completed(futs):
            name, c = futs[fut]
            r = fut.result()
            g = group_key(c)
            e = rec["groups"].setdefault(g, dict(experiment=name))
            if "error" in r:
                print(f"  {g}: ERROR {r['error'].splitlines()[-1]}", flush=True)
                e["error"] = r["error"][-1500:]
                continue
            e.pop("error", None)
            full = r["days_run"] >= DAYS
            e["full" if full else "short"] = dict(seconds=r["seconds"], cpu_seconds=r["timing"]["cpu_seconds"],
                                                  loadavg_end=r["timing"]["loadavg_end"], days=r["days_run"],
                                                  gp_fits=r["gp"].get("fits"),
                                                  scale=(c["opts"].get("hpc") or {}).get("scale", HPC_SCALE),
                                                  cpu=R.cpu_model(), concurrent=workers, commit=r["code"]["commit"],
                                                  twin_dirty=r["code"]["twin_dirty"], best_new=r["best_new"],
                                                  targets=r["targets"])
            print(f"  {g}: {r['seconds']} s for {r['days_run']} days ({time.time() - t0:.0f} s in)", flush=True)
            CHECKS.mkdir(parents=True, exist_ok=True)
            rec["groups"] = dict(sorted(rec["groups"].items()))
            p.write_text(json.dumps(rec, indent=1) + "\n")
    return rec


def _smoke_one(cfg):
    try:
        out, tw = simulate(cfg)
        json.dumps(event_log(tw, cfg))                # the event log must serialize too
        T = B2.targets()
        tg = {k: {tn: (lambda h: None if h is None else h[0])(B2.hit(c["curve_new"], T[tn][k], 2))
                  for tn in ("T1", "T2")} for k, c in out["campaigns"].items()}
        return json.loads(json.dumps(B2._jsonable(dict(seconds=out["seconds"], days_run=out["days_run"], gp=out["gp"],
                                                       timing=out["timing"], code=out["code"], targets=tg,
                                                       best_new={k: c["best_new"]
                                                                 for k, c in out["campaigns"].items()}))))
    except Exception:
        import traceback
        return dict(error=traceback.format_exc()[-3000:])


RUNNER_CORES = 4                       # a GitHub-hosted runner: four runs at a time (bench6 ids --workers 4)


def status(write=True):
    tm = timings()
    L = ["# Round 6: runs done and left", "",
         "Made by `python -m twin.bench6 status`. An arm is reported from 12 seeds; the grid has 16 for every arm. "
         "Seconds are a two-year run's CPU seconds on the runner that built the grid (its CPU is in "
         "`checks/smoke.json`), with every vCPU busy, as in a slice; how each was found is in the last column "
         "(twin/bench6.py `timings`). Core-hours are for the runs left; a runner runs four at a time.", "",
         "| Tier | Experiment | Arm | Seeds done | Seeds left | s per run | Core-hours left | How |",
         "|---|---|---|---|---|---|---|---|"]
    tot_left, tot_runs, hours, unknown, exp_h = 0, 0, {}, 0, {}
    for name in sorted(EXPERIMENTS, key=lambda n: (TIERS.get(n, 9), n)):
        cfgs = EXPERIMENTS[name]
        done = _done(name)
        arms = {}
        for c in cfgs:
            a = arms.setdefault(group_key(c), [[], [], c])
            a[0 if run_id(c) in done else 1].append(c["seed"])
        for g, (d, l, c0) in arms.items():
            tot_left += len(l)
            tot_runs += len(d) + len(l)
            t = tm.get(g)
            sec = None if t is None else t.get("seconds", t["seconds_2y"])
            h = None if sec is None else sec * len(l) / 3600.0
            if h is None:
                unknown += len(l)
            else:
                hours[TIERS.get(name, 9)] = hours.get(TIERS.get(name, 9), 0.0) + h
                exp_h[name] = exp_h.get(name, 0.0) + h
            L.append(f"| {TIERS.get(name, 9)} | {name} | `{g}` | {len(d)} | {len(l)} | "
                     + ("?" if sec is None else f"{sec:,.0f}") + " | " + ("?" if h is None else f"{h:.1f}") + " | "
                     + ("" if t is None else t["how"]) + " |")
    L += ["", f"Runs: {tot_runs} in the grid, {tot_left} left."]
    if hours:
        allh = sum(hours.values())
        L.append("Core-hours left by tier: " + "; ".join(f"tier {k}: {v:,.0f}" for k, v in sorted(hours.items()))
                 + f"; all: {allh:,.0f}, about {allh / RUNNER_CORES:,.0f} runner-hours at {RUNNER_CORES} runs a "
                   f"runner" + (f" ({unknown} runs not timed)" if unknown else "") + ".")
        L.append("By experiment: " + "; ".join(f"{k}: {v:,.0f}" for k, v in sorted(exp_h.items(), key=lambda kv: -kv[1]))
                 + " core-hours.")
    txt = "\n".join(L) + "\n"
    if write:
        (HERE.parent / "out" / "twin6").mkdir(parents=True, exist_ok=True)
        (HERE.parent / "out" / "twin6" / "left.md").write_text(txt)
    print(txt)


def main(argv):
    if os.environ.get("TWIN_PIN") is None:
        os.environ["TWIN_PIN"] = PIN
        os.environ["PYTHONHASHSEED"] = "0"
        sys.stdout.flush()
        os.execv(sys.executable, [sys.executable, "-m", "twin.bench6"] + argv)
    from twin import repro as R
    R.reexec_pinned("twin.bench6")
    if argv[:1] and argv[0] in ("ids", "run") and R.STATE["pin"] != PIN and not os.environ.get("TWIN6_ANY_PIN"):
        raise SystemExit(f"rows that will be kept are made under TWIN_PIN={PIN}; this process runs under "
                         f"{R.STATE['pin']!r} (unset TWIN_PIN, or set it to {PIN})")
    workers = int(os.environ.get("TWIN_WORKERS", "4"))
    if "--workers" in argv:
        i = argv.index("--workers")
        workers = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    if not argv or argv[0] == "status":
        status()
        return 0
    if argv[0] in ("pack", "snapshot"):
        pack(keep_appended=argv[0] == "snapshot")
        status()
        return 0
    if argv[0] == "fold":
        fold()
        status()
        return 0
    if argv[0] == "run":
        n = run(argv[1:] or list(EXPERIMENTS), workers)
        status()
        return 1 if n else 0
    if argv[0] == "ids":
        args = argv[1:]
        k, hours = None, None
        if "--slice" in args:
            i = args.index("--slice")
            k = args[i + 1]
            args = args[:i] + args[i + 2:]
        if "--hours" in args:
            i = args.index("--hours")
            hours = float(args[i + 1])
            args = args[:i] + args[i + 2:]
        ids = []
        for a in args:
            ids += [l.strip() for l in Path(a).read_text().splitlines() if l.strip()] if Path(a).exists() else [a]
        return 1 if run_ids(ids, workers, k, hours) else 0
    if argv[0] == "slices":
        slices(int(argv[1]), argv[2:])
        return 0
    if argv[0] == "plan":                  # plan GROUP ... --name NAME [--jobs N] [--speed LABEL=F ...] [--note TEXT]
        #                                    [--hours H] [--where heavy|light]
        args, opt = [], {"speed": []}
        it = iter(argv[1:])
        for a in it:
            if a.startswith("--"):
                v = next(it)
                if a == "--speed":
                    opt["speed"].append(v)
                else:
                    opt[a[2:]] = v
            else:
                args.append(a)
        sp = {kv.split("=")[0]: float(kv.split("=")[1]) for kv in opt["speed"]} or None
        plan(args, opt.get("name", "plan"), int(opt["jobs"]) if "jobs" in opt else None, sp,
             hours=float(opt.get("hours", PLAN_HOURS)), concurrency=int(opt.get("concurrency", PLAN_CONCURRENCY)),
             note=opt.get("note"), where=opt.get("where"))
        return 0
    if argv[0] == "smoke":
        days = None if len(argv) < 2 or argv[1] in ("full", "730") else int(argv[1])
        smoke(days, argv[2:], workers)
        status()
        return 0
    if argv[0] == "one":
        lab, pl, pol, stock = argv[1:5]
        seed = int(argv[5]) if len(argv) > 5 else 0
        extra = dict(a.split("=", 1) for a in argv[6:])
        cfg = _cfg(lab, pl, pol, stock, seed, **extra)
        out, tw = simulate(cfg)
        r6 = out["r6"]
        print(run_id(cfg), out["seconds"], "s for", out["days_run"], "days; GP fits", out["gp"]["fits"])
        for k, c in out["campaigns"].items():
            print(k, "best_new", c["best_new"], "tested", c["n_new_alloys"], "spent", round(c["spent"]),
                  "to target", {t: (v and (v["day"], round(v["direct_usd"]))) for t, v in c["spend_to_target"].items()},
                  "per alloy", c["per_alloy"]["direct_usd"], c["per_alloy"]["with_fixed_usd"])
            print("   status", c["status"], "counts", c["policy_counts"])
        print("spend, campaigns", json.dumps(r6["spend"]["totals"]["campaigns"]))
        print("spend, lab", json.dumps(r6["spend"]["totals"]["lab"]))
        print("crucibles", json.dumps({f: {kk: v[kk] for kk in ("arrive_d", "melts", "runs_waited", "wait_h_total",
                                                               "derived_cycle_start_d")}
                                       for f, v in r6["crucibles"]["families"].items()}))
        print("atom", r6["atom"]["runs"], r6["atom"]["runs_by"], "used", r6["used"]["source"],
              sorted(r6["used"]["items"]))
        print("counters", json.dumps(r6["counters"]))
        print("hpc", json.dumps({k: {kk: v[kk] for kk in ("materialized", "evicted", "designs_in_memory")}
                                 for k, v in r6["hpc"]["campaigns"].items()}))
        print("stock", {k: {kk: v[kk] for kk in ("mode", "n_charges", "n_stockouts", "days_waited", "stock_usd",
                                                    "left_usd")} for k, v in r6["stock"].items()})
        print("idle", json.dumps({k: {g: [(x["start_d"], x["days"], x["cause"], x["flag"]) for x in v[:8]]
                                      for g, v in d.items()} for k, d in r6["idle"]["stretches"].items()}))
        return 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
