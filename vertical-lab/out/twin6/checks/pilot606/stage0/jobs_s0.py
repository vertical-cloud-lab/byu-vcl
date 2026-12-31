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
* ``screen``: the screen switch's right and wrong cases (``screen=right|wrong``) for ``tiered``, one seed, both labs.
* ``finish``: the pilot's last run, ``vertical_gpbo7_cal_s6``, carried on from its day-358 checkpoint (the pilot's
  artifact ``pilot606-vertical_gpbo7_cal_s6`` in run 52771220842) exactly as the pilot ran it (``legacy=1``), with
  stage 0's saving inside a day so that a long day can't lose a job.
* ``selftest`` (only when named): two 30-day runs, to try the workflow (restore, stop, carry on, skip) for pennies.

**Packs.** A hosted runner has 4 CPUs and 16 GB and the pilot ran one single-threaded run on each, so a job here runs a
pack: up to four runs at once, a fully Bayesian run (``gpbo7_cal``, ``saasbo7``) counting as two for memory (resident
peaks in the pilot: 5.3 GB against 2.2 for the others). This cuts the jobs and the wall time, not the CPU-hours. Each
run keeps its own artifact (``stage0-NAME``), so a later dispatch restores, skips or carries on each run whatever pack
it lands in.

**CPU-hours.** Each job's estimate is the pilot's measured CPU to that day for the same (lab, planner), mean and largest
of 8 seeds (``PILOT_CPU_H``, from ``results/runs/*/NAME.mem.jsonl.xz``), with the noise fixes assumed to cost the same;
the new arms' are the plan's estimates (``plan/costs606.md``).
"""
import json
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
FINISH_CPU_H = (12.0, 30.0)

MAP_KB, FB_KB = 3500000, 8000000                  # jobs606.MEM_KB: the address-space cap of one run
FB = ("gpbo7_cal", "saasbo7")                       # two slots of a pack (memory)
BIG_KB = ("gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
PILOT_RUN, PILOT_ART = "52771220842", "pilot606-vertical_gpbo7_cal_s6"
SLOTS = 4


def _keep(seed, days, variant):
    """Kept checkpoints: days 120, 240 and the run's end for seeds 0-1 (section 8's checks on saved states), the end
    for the new variant's other seeds (a later stage carries them on), none for the ablation's other seeds."""
    if seed <= 1:
        return ",".join(str(d) for d in (120, 240, days) if d <= days)
    return str(days) if variant == "fixed" else ""


def _job(group, lab, pol, seed, days, variant="fixed", screen="pilot", extra=None, cpu=None):
    name = f"{lab}_{pol}" + ("_pn" if variant == "pilot" else "") + f"_s{seed}"
    if days != 365:
        name += f"_d{days}"
    if screen != "pilot":
        name += f"_scr{screen}"
    opts = {"name": name}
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
                screen=screen, opts=opts, mem_kb=FB_KB if pol in BIG_KB else MAP_KB, slots=2 if pol in FB else 1,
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
        for scr in ("right", "wrong"):
            out.append(_job("screen", lab, "tiered", 0, 365, screen=scr,
                            cpu=NEW_CPU_H[(lab, "tiered")][365]))
    for lab, pol in (("conventional", "gpbo7"), ("vertical", "random_filtered")):
        j = _job("selftest", lab, pol, 0, 30, cpu=(0.02, 0.05))
        j["opts"].pop("keep", None)
        out.append(j)
    fin = _job("finish", "vertical", "gpbo7_cal", 6, 365, extra={"legacy": "1", "inday": "1"}, cpu=FINISH_CPU_H)
    fin["opts"].pop("keep", None)
    fin["opts"]["name"] = fin["name"] = "vertical_gpbo7_cal_s6"
    fin["seed_from"] = (PILOT_RUN, PILOT_ART)
    out.append(fin)
    return out


GROUPS = ("paired_conv", "paired_auto", "paired_auto_slow", "new_arms", "screen", "finish", "selftest")
DEFAULT = GROUPS[:-1]                                   # ``selftest`` runs only when named


def select(groups=None, only=None):
    J = [j for j in all_jobs() if j["group"] in (groups or DEFAULT)]
    if only:
        keep = set(only)
        J = [j for j in J if j["name"] in keep]
    return J


def packs(J):
    """Runs packed four slots to a job, within a group: the costliest planner first, so a pack's runs end near
    together, and a seed's two variants side by side, so they share a CPU model."""
    out = []
    cost = {}
    for j in J:
        cost[(j["lab"], j["policy"])] = max(cost.get((j["lab"], j["policy"]), 0.0), j["cpu_h"] or 0.0)
    for g in GROUPS:
        gj = sorted((j for j in J if j["group"] == g),
                    key=lambda j: (-cost[(j["lab"], j["policy"])], j["lab"], j["policy"], j["seed"], j["days"],
                                   j["variant"], j["name"]))
        cur, used = [], 0
        for j in gj:
            if used + j["slots"] > SLOTS and cur:
                out.append((g, cur))
                cur, used = [], 0
            cur.append(j)
            used += j["slots"]
        if cur:
            out.append((g, cur))
    rows = []
    count = {}
    for g, members in out:
        count[g] = count.get(g, 0) + 1
        r = dict(pack=f"{g}-{count[g]:02d}", members=" ".join(m["name"] for m in members))
        for i in range(SLOTS):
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
