"""PR 606 stage 0 on hosted runners: the job list, its packs, each run's arguments, status and collection.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/jobs_s0.py packs [--groups a,b] [--only NAME,...]   # JSON matrix of packs
    python out/twin6/checks/pilot606/stage0/jobs_s0.py table [--groups a,b] [--only NAME,...]   # markdown, CPU-h
    python out/twin6/checks/pilot606/stage0/jobs_s0.py spec NAME     # LAB POLICY SEED DAYS MEM_KB [OPT=VALUE ...]
    python out/twin6/checks/pilot606/stage0/jobs_s0.py seed NAME     # RUN_ID ARTIFACT to start from, or nothing
    python out/twin6/checks/pilot606/stage0/jobs_s0.py status DIR    # each run directory: done, stopped (day), none
    python out/twin6/checks/pilot606/stage0/jobs_s0.py collect DIR OUT.json

Sterling approved stage 0 on 2026-12-30 (PR 606), about 200 CPU-h on GitHub-hosted runners. Everything is simulated.
One run is ``pilot606.py LAB POLICY SEED DAYS DIR hours=5.0 OPTS`` (stage 0's job script: the portable pin before
numpy, saving inside a simulated day, the kept checkpoints). The groups:

* ``paired_conv``: the paired check of the noise fixes inside the planners, conventional lab. Every model-based
  planner, seeds 0-7, a year, twice: ``noise=fixed`` (V1 + V2 + V3 inside the planner, the new default) and
  ``noise=pilot`` (the pilot's, the labeled ablation, ``_pn``). Both use part 2's recommendation rule, so they differ
  only in the planner's noise handling. A test for faults, not a verdict on the methods.
* ``paired_auto``: the same in the automated lab for the planners a year of which fits a hosted job (``gpbo7``,
  ``gpbo7_score``, ``gpbo7_ei``, ``random_filtered``), seeds 0-3.
* ``paired_auto_slow``: the same for ``gpbo7_cal`` and ``bofn7`` to day 240 (``_d240``; a year of either is 24-33
  CPU-h, and most of it is the last 65 days), seeds 0-3.
* ``new_arms``: a one-seed smoke run of each of stage 0's new arms: a year in the conventional lab; in the automated
  lab a year for ``tiered`` and ``expert`` and day 240 for ``bofn7_noreuse`` and ``pkgfn3_ga``.
* ``screen``: the screen switch's right, half and wrong cases and the extreme one
  (``screen=right|half|wrong|wrong_extreme``) for ``tiered``, one seed, both labs (the pilot's node is ``new_arms``'
  ``tiered`` run). Decision 10 (2026-12-31): ``wrong`` is now the milder one, failing about half of the truly best
  designs (``arms_s0.WRONG``, stage0/arms/wrong_s0.md), and the old ``wrong`` runs as ``wrong_extreme``; ``tiered``
  ranks by the proxy fitted to the start data (stage0/proxy/proxy_s0.md).
* ``cutcheck``: fast606's cuts against BoTorch's own path over a long run, in the automated lab where they matter:
  ``vertical_gpbo7_s0`` and ``vertical_gpbo7_cal_s0_d240`` with the cuts (``_cf``, ``fast=1``) and without (``_nf``,
  ``fast=0``), each pair in one job so that both run on one CPU model, to compare decision by decision and to measure
  the saving on the late days.
* ``fullyear`` (only when named; 2026-12-31): one automated ``gpbo7_cal`` and one ``bofn7`` over a whole year, seed 0,
  from day 0 (a day-240 checkpoint can't be carried to another horizon), to measure the days 241-365 that most of
  stage 2's price is extrapolated from.
* ``finish`` (only when named; not needed: the session finished it on its own runner on 2026-12-31, stage0/finish/):
  the pilot's last run, ``vertical_gpbo7_cal_s6``, carried on from its day-358 checkpoint (the pilot's artifact
  ``pilot606-vertical_gpbo7_cal_s6`` in run 52771220842) exactly as the pilot ran it (``legacy=1``), with stage 0's
  saving inside a day and fast606's cuts (``inday=1 fast=1``, slow606.md: about 1 CPU-h instead of 12 to 30). It
  reached day 365 in about 0.95 CPU-h of new work (its status, last two segments).
* ``selftest`` (only when named): two 30-day runs, to try the workflow (restore, stop, carry on, skip) for pennies.

**Switches every run gets from the dispatch.** ``fast=1`` (fast606's cuts: exact in algebra, picks kept, slow606.md)
unless ``S0_FAST=0``; the ``cutcheck`` runs are always ``fast=0``. The pin comes from the environment (``TWIN_PIN``:
the workflow's ``pin`` input, ``off`` by default, slow606.md section 6); run_pack.sh records it with each run and
won't carry a run on under another.

**Packs.** A hosted runner has 4 vCPUs on 2 physical cores (hyper-threading) and 16 GB, and the pilot ran one
single-threaded run on each. A job here runs a pack of two runs, one per physical core: one pair (a seed's two noise
variants, or the cut check's two), so that both runs of a pair share a CPU model (changed on 2026-12-31 from four runs
a job: two runs sharing a core through hyper-threading each run at about 60 % of the speed, so each run's own CPU
clock reads about 1.6 times the pilot's for the same work, the unit of this plan's CPU-hours; resident peaks in the
pilot 5.3 GB for a fully Bayesian run, so two fit in 16 GB). Each run keeps its own artifact (``stage0-NAME``), so a
later dispatch restores, skips or carries on each run whatever pack it lands in.

**CPU-hours.** Each job's estimate is the pilot's measured CPU to that day for the same (lab, planner), mean and largest
of 8 seeds (``PILOT_CPU_H``, from ``results/runs/*/NAME.mem.jsonl.xz``), with the noise fixes assumed to cost the same;
the new arms' are the plan's estimates (``plan/costs606.md``). The pilot's runs were unpinned in effect and uncut, so
these are the estimates for ``pin=off``; fast606's cuts should lower the slow planners' late days a lot, though a short
run can cost a little more with them (review 2; by how much over a year, the ``cutcheck`` runs measure).
With ``pin=portable``, multiply by ``PIN_FACTOR`` (the conventional lab measured on this session's runner, stage0/pin/;
the automated lab's from slow606.md's matrix products).
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))                 # jobs606 (status, collect)
import jobs606 as J6                                 # noqa: E402

# the pilot's CPU-hours to day D, per (lab, planner): (mean, largest) over its 8 seeds (7 for vertical gpbo7_cal),
# summed over every process of the run (jobs and memory restarts)
PILOT_CPU_H = {
    ("conventional", "bofn7"): {120: (0.06, 0.1), 160: (0.11, 0.18), 240: (0.25, 0.4), 300: (0.4, 0.61), 365: (0.6, 0.85)},
    ("conventional", "gpbo7"): {120: (0.06, 0.09), 160: (0.09, 0.13), 240: (0.15, 0.22), 300: (0.2, 0.3), 365: (0.27, 0.38)},
    ("conventional", "gpbo7_cal"): {120: (0.08, 0.12), 160: (0.16, 0.23), 240: (0.33, 0.51), 300: (0.49, 0.74), 365: (0.71, 1.0)},
    ("conventional", "gpbo7_ei"): {120: (0.07, 0.1), 160: (0.1, 0.15), 240: (0.16, 0.24), 300: (0.22, 0.31), 365: (0.29, 0.39)},
    ("conventional", "gpbo7_score"): {120: (0.05, 0.08), 160: (0.08, 0.12), 240: (0.12, 0.19), 300: (0.16, 0.25), 365: (0.21, 0.32)},
    ("conventional", "random_filtered"): {120: (0.07, 0.09), 160: (0.1, 0.13), 240: (0.16, 0.21), 300: (0.2, 0.27), 365: (0.25, 0.33)},
    ("conventional", "random_uniform"): {120: (0.05, 0.07), 160: (0.06, 0.09), 240: (0.1, 0.14), 300: (0.12, 0.18), 365: (0.15, 0.22)},
    ("conventional", "saasbo7"): {120: (0.08, 0.15), 160: (0.18, 0.31), 240: (0.45, 0.63), 300: (0.75, 1.0), 365: (1.2, 1.61)},
    ("vertical", "bofn7"): {120: (1.27, 4.96), 160: (1.32, 5.01), 240: (2.04, 6.91), 300: (6.21, 14.85), 365: (24.09, 44.1)},
    ("vertical", "gpbo7"): {120: (0.04, 0.08), 160: (0.06, 0.12), 240: (0.17, 0.27), 300: (0.73, 1.4), 365: (3.49, 5.45)},
    ("vertical", "gpbo7_cal"): {120: (0.08, 0.11), 160: (0.18, 0.23), 240: (0.93, 2.24), 300: (6.58, 13.91), 365: (31.8, 47.55)},
    ("vertical", "gpbo7_ei"): {120: (0.05, 0.06), 160: (0.07, 0.1), 240: (0.2, 0.27), 300: (0.42, 0.62), 365: (0.9, 1.24)},
    ("vertical", "gpbo7_score"): {120: (0.06, 0.09), 160: (0.09, 0.12), 240: (0.18, 0.23), 300: (0.4, 0.58), 365: (1.09, 1.98)},
    ("vertical", "random_filtered"): {120: (0.06, 0.1), 160: (0.09, 0.13), 240: (0.2, 0.29), 300: (0.35, 0.56), 365: (0.58, 0.84)},
    ("vertical", "random_uniform"): {120: (0.05, 0.08), 160: (0.07, 0.1), 240: (0.1, 0.16), 300: (0.13, 0.21), 365: (0.17, 0.27)},
}
# stage 0's new arms, estimated (plan/costs606.md: year 1, mean): (lab, planner) -> {day: (estimate, upper)}
NEW_CPU_H = {
    ("conventional", "tiered"): {365: (0.2, 0.3)}, ("vertical", "tiered"): {365: (0.3, 0.5)},
    ("conventional", "expert"): {365: (0.2, 0.3)}, ("vertical", "expert"): {365: (0.2, 0.3)},
    ("conventional", "bofn7_noreuse"): {365: (0.6, 0.85)}, ("vertical", "bofn7_noreuse"): {240: (2.04, 6.91)},
    ("conventional", "pkgfn3_ga"): {365: (0.7, 1.3)}, ("vertical", "pkgfn3_ga"): {240: (3.1, 10.4)},
}
# the pilot's last run, carried on from day 358: days 359-365 of an automated gpbo7_cal year. Day 359 alone held 9+
# re-plans of 2,300-4,000 CPU s; the pilot's other automated gpbo7_cal runs spent 2-6 CPU-h on their last 7 days
FINISH_CPU_H = (1.0, 2.0)        # with fast606's cuts (slow606.md section 5: 0.7 CPU-h of searches); 12 to 30 without
# pin=portable against pin=off: a whole conventional run costs the same (stage0/pin/: 625 against 630 CPU s, side by
# side); the automated lab's late decisions, which are large matrix products, up to 2-5 times (slow606.md section 6).
# Priced as 1x for the conventional lab and 3x for the automated lab
PIN_FACTOR = {"conventional": 1.0, "vertical": 3.0}
FAST = os.environ.get("S0_FAST", "1") != "0"

MAP_KB, FB_KB = 3500000, 8000000                  # jobs606.MEM_KB: the address-space cap of one run
FB = ("gpbo7_cal", "saasbo7")                       # fully Bayesian: 5.3 GB resident at the pilot's peak
BIG_KB = ("gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
PILOT_RUN, PILOT_ART = "52771220842", "pilot606-vertical_gpbo7_cal_s6"
SLOTS = 2                                           # runs a job: one per physical core (2 on a hosted runner)


def _keep(seed, days, variant):
    """Kept checkpoints: days 120, 240 and the run's end for seeds 0-1 (section 8's checks on saved states), the end
    for the new variant's other seeds, none for the ablation's other seeds. Days 120 and 240 are resumable to this
    run's horizon; the end is the finished twin (``final``), for checks on saved states only. A later stage that runs
    past the horizon can't carry any of them on as they are: bench6.simulate refuses a checkpoint saved for another
    number of days (review of 2026-12-31)."""
    if seed <= 1:
        return ",".join(str(d) for d in (120, 240, days) if d <= days)
    return str(days) if variant == "fixed" else ""


def _job(group, lab, pol, seed, days, variant="fixed", screen="pilot", extra=None, cpu=None, cut=None):
    name = f"{lab}_{pol}" + ("_pn" if variant == "pilot" else "") + f"_s{seed}"
    if days != 365:
        name += f"_d{days}"
    if screen != "pilot":
        name += f"_scr{screen}"
    if cut is not None:                                 # the cut check: fast606's cuts on (_cf) or off (_nf)
        name += "_cf" if cut else "_nf"
    fast = FAST if cut is None else cut
    opts = {"name": name, "fast": "1" if fast else "0"}
    if variant == "pilot":
        opts["noise"] = "pilot"
    if screen != "pilot":
        opts["screen"] = screen
    k = _keep(seed, days, variant)
    if k:
        opts["keep"] = k
    opts.update(extra or {})
    if cpu is None:
        tab = PILOT_CPU_H.get((lab, pol)) or NEW_CPU_H.get((lab, pol)) or {}
        cpu = tab.get(days) or (None, None)
    return dict(name=name, group=group, lab=lab, policy=pol, seed=int(seed), days=int(days), variant=variant,
                screen=screen, opts=opts, mem_kb=FB_KB if pol in BIG_KB else MAP_KB, slots=1,
                cpu_h=cpu[0], cpu_h_max=cpu[1])


def all_jobs():
    out = []
    conv = ("gpbo7", "gpbo7_score", "gpbo7_ei", "gpbo7_cal", "bofn7", "random_filtered", "saasbo7")
    for pol in conv:
        for s in range(8):
            for v in ("fixed", "pilot"):
                out.append(_job("paired_conv", "conventional", pol, s, 365, v))
    for pol in ("gpbo7", "gpbo7_score", "gpbo7_ei", "random_filtered"):
        for s in range(4):
            for v in ("fixed", "pilot"):
                out.append(_job("paired_auto", "vertical", pol, s, 365, v))
    for pol in ("gpbo7_cal", "bofn7"):
        for s in range(4):
            for v in ("fixed", "pilot"):
                out.append(_job("paired_auto_slow", "vertical", pol, s, 240, v))
    for lab in ("conventional", "vertical"):
        for pol in ("tiered", "expert", "bofn7_noreuse", "pkgfn3_ga"):
            days = 240 if (lab == "vertical" and pol in ("bofn7_noreuse", "pkgfn3_ga")) else 365
            out.append(_job("new_arms", lab, pol, 0, days))
    for lab in ("conventional", "vertical"):
        for scr in ("right", "half", "wrong", "wrong_extreme"):
            out.append(_job("screen", lab, "tiered", 0, 365, screen=scr,
                            cpu=NEW_CPU_H[(lab, "tiered")][365]))
    for pol, days in (("gpbo7", 365), ("gpbo7_cal", 240)):
        for cut in (True, False):
            j = _job("cutcheck", "vertical", pol, 0, days, cut=cut)
            j["opts"].pop("keep", None)
            out.append(j)
    for lab, pol in (("conventional", "gpbo7"), ("vertical", "random_filtered")):
        j = _job("selftest", lab, pol, 0, 30, cpu=(0.02, 0.05))
        j["opts"].pop("keep", None)
        out.append(j)
    for pol in ("gpbo7_cal", "bofn7"):
        out.append(_job("fullyear", "vertical", pol, 0, 365))
    fin = _job("finish", "vertical", "gpbo7_cal", 6, 365, extra={"legacy": "1", "inday": "1", "fast": "1"},
               cpu=FINISH_CPU_H)
    fin["opts"].pop("keep", None)
    fin["opts"]["name"] = fin["name"] = "vertical_gpbo7_cal_s6"
    fin["seed_from"] = (PILOT_RUN, PILOT_ART)
    out.append(fin)
    return out


GROUPS = ("paired_conv", "paired_auto", "paired_auto_slow", "new_arms", "screen", "cutcheck", "fullyear", "finish", "selftest")
DEFAULT = GROUPS[:-3]                    # ``fullyear``, ``finish`` and ``selftest`` run only when named


def select(groups=None, only=None):
    J = [j for j in all_jobs() if j["group"] in (groups or DEFAULT)]
    if only:
        keep = set(only)
        J = [j for j in J if j["name"] in keep]
    return J


def packs(J):
    """Runs packed ``SLOTS`` to a job, within a group: the costliest planner first, so a pack's runs end near
    together, and the runs of one pair (a seed's two noise variants, or the cut check's with and without the cuts)
    always in one pack, so that they share a CPU model."""
    out = []
    cost = {}
    for j in J:
        cost[(j["lab"], j["policy"])] = max(cost.get((j["lab"], j["policy"]), 0.0), j["cpu_h"] or 0.0)
    for g in GROUPS:
        units = {}
        for j in (j for j in J if j["group"] == g):
            units.setdefault((j["lab"], j["policy"], j["seed"], j["days"], j["screen"]), []).append(j)
        order = sorted(units, key=lambda k: (-cost[(k[0], k[1])], k))
        cur, used = [], 0
        for k in order:
            members = sorted(units[k], key=lambda j: (j["variant"], j["name"]))
            need = sum(j["slots"] for j in members)
            if used + need > SLOTS and cur:
                out.append((g, cur))
                cur, used = [], 0
            cur.extend(members)
            used += need
        if cur:
            out.append((g, cur))
    rows = []
    count = {}
    for g, members in out:
        count[g] = count.get(g, 0) + 1
        r = dict(pack=f"{g}-{count[g]:02d}", members=" ".join(m["name"] for m in members))
        for i in range(4):                              # the workflow's upload steps m1-m4
            r[f"m{i + 1}"] = members[i]["name"] if i < len(members) else ""
        rows.append(r)
    return rows


def by_name(name):
    for j in all_jobs():
        if j["name"] == name:
            return j
    raise SystemExit(f"no stage-0 job {name}")


def _args(argv):
    kv, it = {}, iter(argv)
    for x in it:
        if x.startswith("--"):
            kv[x[2:]] = next(it)
    return kv


def main(argv):
    cmd = argv[0] if argv else ""
    kv = _args(argv[1:])
    groups = tuple(g for g in kv.get("groups", "").split(",") if g)
    for g in groups:
        if g not in GROUPS:
            raise SystemExit(f"unknown group {g}: {GROUPS}")
    only = tuple(x for x in kv.get("only", "").split(",") if x)
    if cmd == "packs":
        print(json.dumps(packs(select(groups, only))))
    elif cmd == "list":
        print(json.dumps([j["name"] for j in select(groups, only)]))
    elif cmd == "table":
        J = select(groups, only)
        P = packs(J)
        print("| Group | Runs | Packs (hosted jobs) | CPU-h, from the pilot's mean | CPU-h, from its largest seed |")
        print("|---|---|---|---|---|")
        # pin=off; with pin=portable about PIN_FACTOR times these (the table's footnote)
        tot = [0, 0, 0.0, 0.0]
        for g in GROUPS:
            gj = [j for j in J if j["group"] == g]
            if not gj:
                continue
            a = sum(j["cpu_h"] or 0.0 for j in gj)
            b = sum(j["cpu_h_max"] or 0.0 for j in gj)
            n_p = sum(1 for p in P if p["pack"].startswith(g + "-"))
            tot = [tot[0] + len(gj), tot[1] + n_p, tot[2] + a, tot[3] + b]
            print(f"| `{g}` | {len(gj)} | {n_p} | {a:.1f} | {b:.1f} |")
        print(f"| **all** | **{tot[0]}** | **{tot[1]}** | **{tot[2]:.1f}** | **{tot[3]:.1f}** |")
        pa = sum((j["cpu_h"] or 0.0) * PIN_FACTOR[j["lab"]] for j in J)
        pb = sum((j["cpu_h_max"] or 0.0) * PIN_FACTOR[j["lab"]] for j in J)
        print(f"\nFor ``pin=off`` (the default), at the pilot's speed of one run a core; fast606's cuts should lower "
              f"these (the slow planners' late days most). With ``pin=portable``, about {pa:.0f} to {pb:.0f} CPU-h (the automated lab's runs about "
              f"{PIN_FACTOR['vertical']:g} times as costly, the conventional lab's the same).")
        if kv.get("runs"):
            print("\n| Run | Group | Lab | Planner | Seed | Days | Options | CPU-h (mean / largest) |\n|---|---|---|---|---|---|---|---|")
            for j in J:
                o = " ".join(f"{k}={v}" for k, v in j["opts"].items() if k != "name")
                print(f"| `{j['name']}` | {j['group']} | {j['lab']} | `{j['policy']}` | {j['seed']} | {j['days']} | "
                      f"{o} | {j['cpu_h']} / {j['cpu_h_max']} |")
    elif cmd == "spec":
        j = by_name(argv[1])
        o = " ".join(f"{k}={v}" for k, v in j["opts"].items())
        print(j["lab"], j["policy"], j["seed"], j["days"], j["mem_kb"], o)
    elif cmd == "seed":
        j = by_name(argv[1])
        if j.get("seed_from"):
            print(*j["seed_from"])
    elif cmd == "status":
        print(json.dumps(J6.status(Path(argv[1])), indent=1))
    elif cmd == "collect":
        Path(argv[2]).write_text(json.dumps(J6.collect(Path(argv[1])), indent=1, default=str))
        print("collected", argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
