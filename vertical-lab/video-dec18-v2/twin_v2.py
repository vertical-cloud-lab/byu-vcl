#!/usr/bin/env python3
"""twin_v2.json: the digital twin's numbers for the Dec 18 video, v2 (issue 577). Everything here is simulated.

    git fetch origin claude/twin-round6        # PR 427's branch: rows and event logs are read from it (git show)
    python3 twin_v2.py                         # -> twin_v2.json (about 0.2 MB)

All of it is round 6c's tier 1b (twin tree 619127a, five-year runs read to day 1095, stock rule `generous`, 16 seeds an
arm) on `claude/twin-round6`. Formats and conventions are v1's: this imports ../video-dec18/twin_track.py and reuses its
`read`, `hit`, `step_best`, `tested` and `median_seed`, so a day index i is the state at the end of day i, and a seed
that never reaches a target counts at day 1096 in a median.

* `policy_compare`: the conventional lab's four policies on the same seeds: the heuristic (`fast`: the heuristic for
  aluminum, the funnel for copper), time-aware pKGFN (`pkgfn3`) and BOFN (`bofn3`), the networks (`arms` slices, commit
  a3037bf), and GP-BO with BoTorch's default GP (`gpbo`, the `saas` slices, commit 95bc361). Days to each campaign's
  T1, alloys tested, money, aluminum's best-so-far band (p10, p50, p90 a day) and each arm's median seed.
* `cost_per_alloy`: v1's two arms (the automated lab and the conventional lab, both `fast`): each seed's money by day
  1095 (v1's `money_median_usd` total, build-out included) over its new alloys tested by then; and copper's T3.
* `node_counts`: the replay seed's event logs (seed 11, both labs), evaluations by day 1095 of each twin step, mapped
  onto the video network's node ids (network_v2.py); null where the twin has no such step.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True                       # import v1 without writing into its folder
sys.path.insert(0, str(HERE.parent / "video-dec18"))
import twin_track as TT                              # noqa: E402  (v1: vertical-lab/video-dec18/twin_track.py)

H = TT.H                                             # 1095
CUT_H = (H + 1) * 24.0                               # the end of day 1095, in hours from t = 0
CAMPS, CNAME, T = TT.CAMPS, TT.CNAME, TT.T
SLICES = ("arms.slice-tier1b-", "saas.slice-saas-")
CONV = ("conventional", "external")
STOCK = "generous"
ARMS = (("heuristic", "fast", "arms"), ("pKGFN", "pkgfn3", "arms"), ("BOFN", "bofn3", "arms"),
        ("GP-BO", "gpbo", "saas"))
POLICY_WORDS = {
    "fast": "the heuristic for aluminum and the tiered funnel for copper (bench6 ALIAS 'heuristic+tiered'); v1's policy",
    "pkgfn3": "time-aware pKGFN on both campaigns (twin/opt/net6.py: round 3's network policy without money rules)",
    "bofn3": "time-aware BOFN on both campaigns (twin/opt/net6.py: round 3's network policy without money rules)",
    "gpbo": "GP-BO with BoTorch's default GP (twin/opt/saas6.py: round 3's GPBO3, expected improvement per dollar "
            "over a pool, kriging believer for designs in flight); the SAAS comparison's baseline",
}
V1 = {"automated": ("vertical", "parallel", "fast", STOCK), "conventional": ("conventional", "external", "fast", STOCK)}
WANT = {(*CONV, p, STOCK) for _, p, _ in ARMS} | set(V1.values())
CODE = ("bench6.py", "like6.py", "campaign.py", "round4.py", "round5.py", "round6.py", "round6b.py", "policies.py",
        "thermo.py", "truth_al.py", "opt/saas6.py", "opt/net6.py")
CUBES_PER_BUILD = 9                                  # policies.py print_action: a base and 8 perturbed settings;
                                                     # campaign.py _do_print keeps params[:9]


def r4(x):
    return None if x is None else round(float(x), 4)


def natural(name: str):
    stem = Path(name).name.split(".jsonl")[0]
    head, _, k = stem.rpartition("-")
    return (head, int(k)) if k.isdigit() else (stem, 0)


# ------------------------------------------------------------------------------------------------------- rows
def slim(r: dict) -> dict:
    """What this script needs of a row (a row is about 0.75 MB)."""
    hp = r["r6"]["hpc"]
    return dict(
        cfg=r["cfg"], code=r.get("code") or {}, events_file=r.get("events_file"), events_sha256=r.get("events_sha256"),
        campaigns={c: dict(curve_new=r["campaigns"][c]["curve_new"],
                           demonstrated=[dict(design=x["design"], t_h=x["t_h"], ref=bool(x.get("ref")),
                                              t_seen_h=x.get("t_seen_h", x["t_h"]))
                                         for x in r["campaigns"][c]["demonstrated"]]) for c in CAMPS},
        at=r["readouts"]["at"]["1096"],
        hpc=dict({k: v for k, v in hp.items() if k != "campaigns"},
                 campaigns={c: {k: v for k, v in x.items() if k != "pool_weekly"} for c, x in hp["campaigns"].items()}),
    )


def load_rows(commit: str):
    names = [n for n in TT.git("ls-tree", "--name-only", commit, TT.RUNS + "/").decode().split()
             if Path(n).name.startswith(SLICES) and n.endswith(".jsonl")]
    A, files, dup = defaultdict(dict), [], []
    for n in sorted(names, key=natural):
        b, meta = TT.read(n, commit)
        used = Counter()
        for line in b.decode().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            c = r["cfg"]
            key = (c["lab"], c["plan"], c["policy"], c["stock"])
            if key not in WANT or c["days"] < H:
                continue
            if c["seed"] in A[key]:
                dup.append(dict(arm="/".join(key), seed=c["seed"], file=n))
            A[key][c["seed"]] = slim(r)
            used["/".join(key)] += 1
        files.append(dict(meta, rows=sum(used.values()), arms=dict(sorted(used.items()))))
    return A, files, dup


def money(r) -> float:
    """v1's money_median_usd total for one seed: the lab's own (capital new and used, facility, labor) and both
    campaigns' (stock, consumables, partners and services, scale-up stages), at readouts.at.1096."""
    a = r["at"]
    return float(sum(a["lab"].values()) + sum(sum(a["campaigns"][c]["spend"].values()) for c in CAMPS))


def alloys(r, camp=None) -> int:
    a = r["at"]["campaigns"]
    return int(a[camp]["n_new_alloys"]) if camp else int(sum(a[c]["n_new_alloys"] for c in CAMPS))


def quart(v) -> dict:
    q25, q50, q75 = np.percentile(np.asarray(v, float), [25, 50, 75])
    return dict(median=r4(q50), q25=r4(q25), q75=r4(q75))


def reach(rows: dict, camp: str, tn: str) -> dict:
    """Days to a target: v1's convention (reached if the day is <= 1095; a seed that never reaches it counts at 1096
    in the median and quartiles)."""
    seeds = sorted(rows)
    raw = [TT.hit(rows[s]["campaigns"][camp]["curve_new"], T[tn][camp]) for s in seeds]
    ok = [h is not None and h <= H for h in raw]
    cens = [h if g else H + 1.0 for h, g in zip(raw, ok)]
    q = quart(cens)
    return dict(target=T[tn][camp], median_day=q["median"], q25_day=q["q25"], q75_day=q["q75"],
                seeds_reached=int(sum(ok)), of=len(seeds),
                per_seed={str(s): (r4(h) if g else None) for s, h, g in zip(seeds, raw, ok)})


def median_seed_arm(rows: dict) -> dict:
    """twin/like6.py median_seed (twin_track.py's port, days censored at 1095) on one arm alone: for each campaign and
    targets T1 and T2, a seed's distance is |its day - the median| over the interquartile range (at least 7 days);
    the seed whose largest distance is smallest, ties to the lower seed. (like6 adds the other lab's arm with the
    same policy when there is one; tier 1b has no automated pKGFN, BOFN or GP-BO arm, so for those it is this rule.)"""
    seeds = sorted(rows)
    D = {}
    for c in CAMPS:
        for tn in ("T1", "T2"):
            v = []
            for s in seeds:
                h = TT.hit(rows[s]["campaigns"][c]["curve_new"], T[tn][c])
                v.append(h if h is not None and h <= H else float(H))
            D[f"{CNAME[c]}|{tn}"] = np.array(v)
    dist = {}
    for i, s in enumerate(seeds):
        dd = {}
        for k, v in D.items():
            q1, q3 = np.percentile(v, [25, 75])
            dd[k] = round(float(abs(v[i] - np.median(v)) / max(q3 - q1, 7.0)), 3)
        dist[s] = dd
    score = {s: max(d.values()) for s, d in dist.items()}
    best = min(seeds, key=lambda s: (score[s], s))
    i = seeds.index(best)
    ef = rows[best].get("events_file")
    return dict(seed=best, score=score[best], distances=dist[best],
                days={k: r4(v[i]) for k, v in D.items()}, medians={k: r4(np.median(v)) for k, v in D.items()},
                events_file=Path(ef).name if ef else None, events_on_branch=bool(ef) and Path(ef).name in EV_NAMES,
                rule="twin/like6.py median_seed on this arm alone (both campaigns, T1 and T2, days censored at 1095)")


def nearest_al_t1(rows: dict) -> dict:
    seeds = sorted(rows)
    v = []
    for s in seeds:
        h = TT.hit(rows[s]["campaigns"]["flaime_al"]["curve_new"], T["T1"]["flaime_al"])
        v.append(h if h is not None and h <= H else H + 1.0)
    m = float(np.median(v))
    best = min(range(len(seeds)), key=lambda i: (abs(v[i] - m), seeds[i]))
    return dict(seed=seeds[best], day=r4(v[best]), median_day=r4(m),
                rule="the seed whose day to aluminum T1 is nearest the arm's median (ties to the lower seed)")


def al_band(rows: dict) -> dict:
    M = np.vstack([TT.step_best(rows[s]["campaigns"]["flaime_al"]["curve_new"]) for s in sorted(rows)])
    return {f"p{q}": np.round(np.percentile(M, q, axis=0), 4).tolist() for q in (10, 50, 90)}


def policy_compare(A, replay: dict) -> dict:
    out = dict(
        what="The conventional lab (existing equipment, core facilities and partners, run by people) under four "
             "policies, on the same 16 seeds, read at day 1095. All simulated.",
        lab="conventional", plan="external", stock=STOCK, read_to_day=H,
        targets=dict(aluminum_T1=T["T1"]["flaime_al"], copper_T1=T["T1"]["onr_cu"]),
        aluminum_best_so_far_note="each seed's row campaigns.flaime_al.curve_new stepped to days (twin_track.py "
                                  "step_best: the best new alloy's utility at the end of each day, 0 before the "
                                  "first), then the 10th, 50th and 90th percentiles over the arm's seeds; index i is "
                                  "day i, 0..1095",
        arms={})
    for label, pol, exp in ARMS:
        rows = A[(*CONV, pol, STOCK)]
        seeds = sorted(rows)
        m = [money(rows[s]) for s in seeds]
        n = [alloys(rows[s]) for s in seeds]
        out["arms"][label] = dict(
            policy=pol, policy_words=POLICY_WORDS[pol], experiment=exp, seeds=len(seeds), seed_list=seeds,
            days_to_aluminum_T1=reach(rows, "flaime_al", "T1"),
            days_to_copper_T1=reach(rows, "onr_cu", "T1"),
            new_alloys_by_day_1095=dict(quart(n), aluminum_median=r4(np.median([alloys(rows[s], "flaime_al")
                                                                               for s in seeds])),
                                        copper_median=r4(np.median([alloys(rows[s], "onr_cu") for s in seeds]))),
            money_by_day_1095_usd={k: (None if v is None else round(v, 2)) for k, v in quart(m).items()},
            median_seed=median_seed_arm(rows),
            nearest_aluminum_T1_seed=nearest_al_t1(rows),
            aluminum_best_so_far=al_band(rows),
        )
        if pol == "fast":
            out["arms"][label]["v1_replay_seed"] = dict(
                seed=replay["seed"], rule="like6's own rule for this arm: paired with the automated lab's fast arm "
                                          "(twin_track.py median_seed), v1's replay seed; median_seed above is the "
                                          "rule on this arm alone, as for the other three")
    return out


def cost_per_alloy(A) -> dict:
    out = dict(what="Each seed's money by day 1095 (v1's money_median_usd total: the lab's capital new and used, "
                    "facility and labor, so the automated lab's build-out is in it, plus both campaigns' stock, "
                    "consumables, partners and services and scale-up stages; readouts.at.1096) divided by its new "
                    "alloys tested by day 1095 (both campaigns, readouts.at.1096 n_new_alloys); median and quartiles "
                    "over the arm's seeds. All simulated.", labs={})
    for name, key in V1.items():
        rows = A[key]
        seeds = sorted(rows)
        per = [dict(seed=s, money_usd=round(money(rows[s]), 2), new_alloys=alloys(rows[s]),
                    usd_per_alloy=round(money(rows[s]) / alloys(rows[s]), 2)) for s in seeds]
        q = quart([p["usd_per_alloy"] for p in per])
        out["labs"][name] = dict(
            arm="/".join(key), seeds=len(seeds),
            usd_per_alloy=dict(median=round(q["median"], 2), q25=round(q["q25"], 2), q75=round(q["q75"], 2)),
            money_median_usd=round(float(np.median([p["money_usd"] for p in per])), 2),
            new_alloys_median=r4(np.median([p["new_alloys"] for p in per])),
            days_to_copper_T3=reach(rows, "onr_cu", "T3"),
            per_seed=per)
    a, c = (out["labs"][k]["usd_per_alloy"]["median"] for k in ("automated", "conventional"))
    out["ratio_of_medians"] = dict(conventional_over_automated=r4(c / a), automated_over_conventional=r4(a / c))
    return out


# ------------------------------------------------------------------------------------------------- event logs
FAB = {"utah_midi": "lpbf", "lpbf_3dpt": "lpbf", "utah_mxlab": "ded", "mines_x2": "ded", "tensile_hot": "tensile",
       "tensile_ext": "tensile"}             # stations that stand in for each other on one step (redos may move)
LPBF_HERE, LPBF_OUT = {"utah_midi@vcl"}, {"utah_midi", "lpbf_3dpt"}
DED_HERE, DED_OUT = {"utah_mxlab@vcl"}, {"utah_mxlab", "mines_x2"}
DED_WHAT = {"blown_small", "blown_large", "preplaced", "blend_ded"}
SMALL_DED = {"blown_small", "preplaced", "blend_ded"}


def role(st: str) -> str:
    return st.split("@")[0]


def index(ev: dict):
    """Unique items per step: (campaign, what, item, run, station group) -> bookings, the last booking's end and its
    station. A long attended step is booked in chunks of at most 8 h, and a failed job is redone (round 4's learning
    curve, round 6b's floor); both merge here into the one item. Stage bookings name no sample (a design's sites share
    every key), so they are kept one by one; so are the HPC's simulations (no sample either)."""
    I, stage, sims = {}, [], []
    for e in ev["events"]:
        st = e["station"]
        if role(st) in TT.RESOURCES:
            continue
        if e["what"].startswith("stage"):
            stage.append(e)
            continue
        if role(st) == "hpc":
            sims.append(e)
            continue
        k = (e["campaign"], e["what"], e.get("sample") or f"design {e['design']}", e.get("run"),
             FAB.get(role(st), role(st)))
        x = I.get(k)
        if x is None:
            I[k] = dict(n=1, t1=e["t1_h"], station=st)
        else:
            x["n"] += 1
            if e["t1_h"] >= x["t1"]:
                x["t1"], x["station"] = e["t1_h"], st
    return I, stage, sims


def done(t1: float) -> bool:
    return t1 <= CUT_H + 1e-9


def items(I, what=None, grp=None, stations=None, camp=None, exclude_what=()):
    return [(k, x) for k, x in I.items()
            if (what is None or k[1] in what) and (grp is None or k[4] in grp) and k[1] not in exclude_what
            and (stations is None or x["station"] in stations) and (camp is None or k[0] == camp) and done(x["t1"])]


def per_item(I, what, grp, camp=None):
    """Items made of several bookings over stations of one step (a lot's atomizer runs, its QC stations): done when
    every booking has ended by the cut. Returns {(campaign, item): last end}."""
    t = defaultdict(float)
    for k, x in I.items():
        if k[1] in what and k[4] in grp and (camp is None or k[0] == camp):
            t[(k[0], k[2])] = max(t[(k[0], k[2])], x["t1"])
    return {k: v for k, v in t.items() if done(v)}


def stage_n(stage, what, stations=None, camp=None) -> int:
    return sum(1 for e in stage if e["what"] in what and done(e["t1_h"])
               and (stations is None or e["station"] in stations) and (camp is None or e["campaign"] == camp))


def node_counts_one(ev: dict, row: dict) -> dict:
    I, stage, sims = index(ev)
    by_c = lambda pairs: {CNAME[c]: sum(1 for k, _ in pairs if k[0] == c) for c in CAMPS}
    out = {}
    # ---- CALPHAD: the HPC stream (row r6.hpc) and booked simulations (event log, station hpc)
    hp = row["hpc"]
    per_day = hp["capacity_per_day"] * hp.get("utilization", 1.0)
    stream = int(round(per_day * (H + 1)))
    booked = Counter((e["campaign"], e["what"]) for e in sims if done(e["t1_h"]))
    out["scheil"] = dict(
        count=stream + booked[("flaime_al", "sim_open")] + booked[("flaime_al", "sim_tc")],
        unit="simulations (aluminum's open-database Scheil: twin/thermo.py's dilute multicomponent Scheil, kind 'open')",
        breakdown=dict(aluminum_hpc_stream=stream, aluminum_booked_sim_open=booked[("flaime_al", "sim_open")],
                       aluminum_booked_sim_tc=booked[("flaime_al", "sim_tc")],
                       aluminum_shown_to_policy_about=int(round(hp["add_per_day"] * (H + 1)))),
        also=dict(copper_hpc_stream=stream, copper_booked_sim_open=booked[("onr_cu", "sim_open")],
                  copper_booked_sim_tc=booked[("onr_cu", "sim_tc")],
                  note="copper's sim_open is an equilibrium calculation (the pycalphad mc_ni emulator), not Scheil, "
                       "so it is not in count"),
        source="row r6.hpc of this run: the HPC stream simulates every candidate with sim_open at cores / core_h = "
               f"{hp['cores']} / {hp['core_h']} = {per_day:,.0f} a day per campaign (utilization "
               f"{hp.get('utilization', 1.0)}), so {per_day:,.0f} x 1,096 days by the end of day 1095 (the row's "
               f"five-year total: {hp['campaigns']['flaime_al']['evaluated']:,}); about add_per_day = "
               f"{hp['add_per_day']:,.0f} a day of them are shown to the policy. Booked: event-log bookings at station "
               "hpc (what sim_open or sim_tc)")
    out["am_module"] = dict(
        count=booked[("flaime_al", "sim_am")] + booked[("onr_cu", "sim_am")], unit="simulations",
        source="event-log bookings at station hpc with what sim_am",
        note="modeled (campaign.py ACTIONS flaime_al sim_am: the Thermo-Calc AM Module, $25 and 2 CPU-h a call) but "
             "never bought by this policy; the HPC stream runs sim_open only")
    # ---- powder
    lots = per_item(I, {"atomize"}, {"atomizer"})
    runs = items(I, what={"atomize"}, grp={"atomizer"})
    lot_res = Counter(x["campaign"] for x in ev["results"] if x["type"] == "lot" and done(x["t_h"]))
    out["ultrasonic"] = dict(
        count=len(lots), unit="lots (one charge cup set, atomized in one or more runs)",
        breakdown=dict(lots={CNAME[c]: sum(1 for k in lots if k[0] == c) for c in CAMPS},
                       atomizer_runs=by_c(runs),
                       lot_results_after_qc={CNAME[c]: lot_res[c] for c in CAMPS}),
        source="event log: unique lots (sample L...) with what 'atomize' at station atomizer (the lab's ultrasonic "
               "atomizer), every run's booking ended by day 1095; atomizer_runs counts (lot, run); results type 'lot' "
               "come after powder QC")
    gas = {CNAME[c]: stage_n(stage, {"stage gas"}, camp=c) for c in CAMPS}
    gas_act = items(I, what={"gas_atomize"})
    out["gas"] = dict(
        count=sum(gas.values()) + len(gas_act), unit="gas-atomized lots (aluminum >= 50 kg at Valimet, copper 25 kg "
                                                     "at Ames)",
        breakdown=dict(scale_up_stage=gas, gas_atomize_action=by_c(gas_act)),
        source="event log: bookings with what 'stage gas' (stations valimet and ames) ended by day 1095: scale-up "
               "stage A (twin/round4.py STAGES), one lot for each alloy that reached T2, taken one at a time; and "
               "bookings with what 'gas_atomize' (campaign.py's own action)")
    qc = per_item(I, {"powder QC"}, {"sieve", "psd", "byu_sem", "xrd", "xrf", "byu_icpms"})
    out["powder_qc"] = dict(
        count=len(qc), unit="lots",
        breakdown={CNAME[c]: sum(1 for k in qc if k[0] == c) for c in CAMPS},
        source="event log: unique lots with what 'powder QC' (sieve, laser-diffraction PSD, SEM/EDS; XRD, XRF or "
               "ICP-MS when asked), every booking ended by day 1095")
    # ---- builds and deposits
    kit = items(I, what={"print"}, grp={"lpbf"})
    promote = items(I, what={"promote"}, grp={"lpbf"})
    kit_here = sum(1 for _, x in kit if x["station"] in LPBF_HERE)
    kit_out = {s: sum(1 for _, x in kit if x["station"] == s) for s in sorted(LPBF_OUT)}
    net = lambda sts, c: stage_n(stage, {"stage network"}, sts, c)
    part = lambda sts, c: stage_n(stage, {"stage full part"}, sts, c)
    here = dict(kit_builds=kit_here, validation_network_plates=net(LPBF_HERE, "flaime_al"),
                full_parts=part(LPBF_HERE, "flaime_al"),
                promote_e8_plates=sum(1 for _, x in promote if x["station"] in LPBF_HERE))
    out["lpbf_here"] = dict(
        count=sum(here.values()), unit="builds", breakdown=here,
        source="event log, station utah_midi@vcl (the lab's own LPBF printer): unique kit builds (what 'print', "
               "sample B...: a 55 mm kit of 9 cubes and miniature tensile blanks) whose last booking ended by day "
               "1095; bookings with what 'stage network' (a validation plate from the gas lot) and 'stage full part' "
               "(an application part); 'promote' (an E8 plate, campaign.py)",
        note="0 in the conventional lab, which has no printer of its own" if not kit_here else None)
    outside = {s: dict(kit_builds=kit_out[s], validation_network_plates=net({s}, "flaime_al"),
                       full_parts=part({s}, "flaime_al"),
                       promote_e8_plates=sum(1 for _, x in promote if x["station"] == s)) for s in sorted(LPBF_OUT)}
    out["lpbf_out"] = dict(
        count=sum(sum(v.values()) for v in outside.values()), unit="builds", breakdown=outside,
        source="event log, stations utah_midi (the University of Utah's Aconity MIDI core facility) and lpbf_3dpt "
               "(3D Powder Tech, a hypothetical LPBF service in the twin, round4.py): the same kinds as lpbf_here")
    dep = items(I, what=DED_WHAT, grp={"ded"})
    ded = dict(
        in_house_small=sum(1 for k, x in dep if x["station"] in DED_HERE and k[1] in SMALL_DED),
        in_house_large=sum(1 for k, x in dep if x["station"] in DED_HERE and k[1] == "blown_large"),
        outside_small_utah=sum(1 for k, x in dep if x["station"] == "utah_mxlab" and k[1] in SMALL_DED),
        outside_large_utah=sum(1 for k, x in dep if x["station"] == "utah_mxlab" and k[1] == "blown_large"),
        outside_large_mines=sum(1 for k, x in dep if x["station"] == "mines_x2" and k[1] == "blown_large"),
        validation_network=net(DED_HERE | DED_OUT, "onr_cu"), full_part_repairs=part(DED_HERE | DED_OUT, "onr_cu"))
    dep_res = sum(1 for x in ev["results"] if x["type"] == "deposit" and done(x["t_h"]))
    out["ded"] = dict(
        count=sum(ded.values()), unit="deposits", breakdown=ded, deposit_results_by_day_1095=dep_res,
        source="event log: unique copper deposits (sample D...; what blown_small: tracks, walls and small blocks at up "
               "to 4 settings from a 0.5 kg lot; blown_large: a block for bars and coupons; preplaced and blend_ded, "
               "none here) whose last booking at a DED station ended by day 1095: utah_mxlab@vcl (the lab's own "
               "MX-Lab), utah_mxlab (Utah's), mines_x2 (Mines' FormAlloy X2); plus 'stage network' and 'stage full "
               "part' bookings at those stations")
    small = sum(1 for k, _ in dep if k[1] in SMALL_DED)
    for nid in ("single_tracks", "thin_walls"):
        out[nid] = dict(count=None,
                        why="the twin's LPBF route has no single-track or thin-wall coupons (each build is a kit of "
                            "cubes and miniature tensile blanks)",
                        nearest=dict(count=small, what="copper's small DED deposits (blown_small: blown-powder tracks, "
                                                       "walls and small blocks at up to 4 settings, Utah MX-Lab or "
                                                       "the lab's own); the same deposits for both nodes"))
    n_kit = len(kit)
    out["cubes"] = dict(
        count=CUBES_PER_BUILD * n_kit, unit="5 mm cubes", breakdown=dict(kit_builds=n_kit,
                                                                         cubes_per_build=CUBES_PER_BUILD),
        source="every LPBF kit build (what 'print', in house or outside, ended by day 1095) holds 9 cubes at different "
               "settings: twin/policies.py print_action (a base setting and 8 perturbed) and campaign.py _do_print "
               "(params[:9])")
    plates = net(LPBF_HERE | LPBF_OUT, "flaime_al")
    out["e8_bars"] = dict(
        count=len(promote) + plates, unit="plates of tensile bars",
        breakdown=dict(promote_e8_plates=len(promote), validation_network_plates=plates),
        source="event log: 'promote' bookings (campaign.py: a full plate of ASTM E8 sub-size bars) and aluminum "
               "'stage network' bookings at the LPBF stations ended by day 1095",
        note="inferred: the policy never bought 'promote'; the validation network's plates (scale-up stage B, one at "
             "each site from the gas lot) follow promote's route (an 8 h build, EDM, heat treatment, machining, "
             "tensile), but the code calls them parts, not E8 bars. Each kit build's miniature bars are under tensile.")
    den = items(I, grp={"density"})
    out["density"] = dict(
        count=len(den), unit="builds measured (each booking measures the build's 9 cubes)",
        breakdown=dict(by_what=dict(Counter(k[1] for k, _ in den)),
                       automated_station=sum(1 for _, x in den if x["station"].endswith("@vcl")),
                       existing_station_by_hand=sum(1 for _, x in den if not x["station"].endswith("@vcl"))),
        source="event log: unique items with a booking at density@vcl (the automated lab's own) or density (the "
               "existing Archimedes and optical crack check, by hand) ended by day 1095 (what 'print')")
    sem = items(I, grp={"byu_sem"}, exclude_what={"powder QC"})
    sem_kind = Counter(k[1] for k, _ in sem)
    sem_stage = stage_n(stage, {"stage network"}, {"byu_sem", "byu_sem@vcl"})
    out["microscopy"] = dict(
        count=len(sem) + sem_stage, unit="SEM sessions on sectioned parts",
        breakdown=dict(kit_builds=sem_kind.get("print", 0),
                       copper_small_deposits=sum(sem_kind.get(w, 0) for w in SMALL_DED),
                       copper_large_deposits=sem_kind.get("blown_large", 0),
                       copper_immersion_coupons=sem_kind.get("immersion", 0),
                       sections=sem_kind.get("section", 0), validation_network=sem_stage,
                       other={k: v for k, v in sem_kind.items()
                              if k not in DED_WHAT | {"print", "immersion", "section"}}),
        source="event log: unique items with a booking at byu_sem or byu_sem@vcl ended by day 1095, powder QC's "
               "SEM/EDS left out (it is under powder_qc); each part is sectioned, mounted and polished first (prep). "
               "Kit builds: crack and density check; deposits: density, cracks, dilution, beta prime, grain size; "
               "immersion coupons: selective attack after 30 days; plus 'stage network' bookings at those stations")
    hv = items(I, grp={"hardness"})
    out["hardness"] = dict(
        count=len(hv), unit="Vickers rows on sections",
        breakdown=dict(Counter(k[1] for k, _ in hv)),
        source="event log: unique items with a booking at hardness or hardness@vcl ended by day 1095 (side steps of "
               "copper's deposits, what 'blown_small (side)' and 'blown_large (side)'; aluminum's 'section' action, "
               "which carries a Vickers row, was never bought)")
    ten = items(I, grp={"tensile"})
    ten_kind = Counter(k[1] for k, _ in ten)
    ten_stage = {CNAME[c]: stage_n(stage, {"stage network"}, {"tensile", "tensile@vcl", "tensile_hot"}, c)
                 for c in CAMPS}
    out["tensile"] = dict(
        count=len(ten) + sum(ten_stage.values()), unit="tensile tests (3 bars each)",
        breakdown=dict(aluminum_miniature_bars_from_kit_builds=ten_kind.get("test", 0),
                       aluminum_promote_e8=ten_kind.get("promote", 0),
                       copper_subsize_bars_from_large_deposits=ten_kind.get("tensile", 0),
                       validation_network=ten_stage),
        source="event log: unique items with a booking at tensile or tensile@vcl ended by day 1095 (aluminum 'test': "
               "EDM, heat treatment, 3 miniature bars machined and pulled; copper 'tensile': 3 sub-size bars from a "
               "large deposit), plus 'stage network' bookings at those stations (one a site)")
    for nid, why in (("binder_jet", "the twin has no binder-jet route"),
                     ("artifact", "the twin has no ISO 52902 artifact")):
        out[nid] = dict(count=None, why=why)
    # ---- the twin's steps with no node in the video
    other = dict(
        corrosion_screen_cubxl=len(items(I, what={"screen"}, grp={"cubxl"})),
        immersion_30_day=len(items(I, what={"immersion"}, grp={"immersion"})),
        nsl_lot_certification=len(items(I, grp={"nsl"})),
        pip_indentation_plastometry=len(items(I, grp={"pip"})),
        icp_ms=len(items(I, grp={"byu_icpms"})),
        application_tests_started=sum(1 for e in stage if e["what"] == "stage full part" and done(e["t1_h"])),
        note="the application tests' parts are also counted as full parts under lpbf_here, lpbf_out or ded")
    order = ("scheil", "am_module", "ultrasonic", "gas", "powder_qc", "lpbf_here", "lpbf_out", "ded", "binder_jet",
             "single_tracks", "thin_walls", "cubes", "artifact", "e8_bars", "density", "microscopy", "hardness",
             "tensile")
    nodes = {k: {kk: vv for kk, vv in out[k].items() if vv is not None or kk == "count"} for k in order}
    return dict(nodes=nodes, twin_steps_with_no_node=other,
                bookings_seen=dict(events=len(ev["events"]), unique_items=len(I), stage_bookings=len(stage),
                                   hpc_bookings=len(sims)))


# ------------------------------------------------------------------------------------------------------- main
EV_NAMES: set = set()                                # the event logs on the branch (filled in main)


def main():
    commit = TT.head()
    EV_NAMES.update(Path(n).name for n in TT.git("ls-tree", "--name-only", commit, TT.EVENTS + "/").decode().split())
    A, row_files, dup = load_rows(commit)
    missing = [("/".join(k), len(A.get(k, {}))) for k in sorted(WANT) if len(A.get(k, {})) != 16]
    if missing:
        raise SystemExit(f"arms without 16 seeds: {missing}")
    rows_all = [r for k in WANT for r in A[k].values()]
    trees = sorted({r["code"].get("twin_tree", "")[:7] for r in rows_all})
    dirty = sum(1 for r in rows_all if r["code"].get("twin_dirty"))
    # new alloys by day 1095: the readout counts a result when the lab knew it (round6c.py at_day: t_seen_h, after a
    # person's review or meeting window), v1's tested() when it was measured (t_h); check the first reproduces it
    known_ok, by_t_h = 0, []
    for k in sorted(WANT):
        for s, r in sorted(A[k].items()):
            for c in CAMPS:
                dem = [x for x in r["campaigns"][c]["demonstrated"] if not x["ref"]]
                kn = len({x["design"] for x in dem if x["t_seen_h"] <= CUT_H + 1e-6})
                known_ok += kn == alloys(r, c)
                d = int(TT.tested(r["campaigns"][c]["demonstrated"])[H]) - alloys(r, c)
                if d:
                    by_t_h.append(d)
    n_checks = 16 * len(WANT) * len(CAMPS)
    # the replay seed, by v1's rule (twin_track.py median_seed: both labs' fast arms, both campaigns, T1 and T2)
    pick = TT.median_seed({"vertical": A[V1["automated"]], "conventional": A[V1["conventional"]]})
    alloy_check = dict(
        readout_rule="readouts.at.1096 n_new_alloys counts new designs whose result the lab knew by day 1096 "
                     "(t_seen_h, else t_h); this script uses it, as v1's alloys_tested_median did",
        reproduced_from_demonstrated=f"{known_ok} of {n_checks} (arm, seed, campaign)",
        v1_tested_by_measurement_time=f"higher by 1-{max(by_t_h) if by_t_h else 0} in {len(by_t_h)} of {n_checks} "
                                      "(results measured by day 1095 but not yet seen)")
    out = dict(
        what="The digital twin's numbers for the Dec 18 video, v2: four policies in the conventional lab, cost per "
             "alloy in both labs, and how often the replay run evaluated each node. All simulated.",
        made_by="vertical-lab/video-dec18-v2/twin_v2.py",
        reuses="vertical-lab/video-dec18/twin_track.py (read, hit, step_best, tested, median_seed)",
        rows=dict(branch="claude/twin-round6 (PR 427)", commit=commit, experiments=["arms (tier 1b)", "saas"],
                  twin_tree=trees, rows_with_twin_dirty=dirty, stock=STOCK, seeds_per_arm=16, read_to_day=H,
                  horizon_days=sorted({r["cfg"]["days"] for r in rows_all})),
        conventions=dict(
            days="index i is the state at the end of day i; 'by day 1095' is by t = 1096 days (26,304 h), "
                 "readouts.at.1096 in each row",
            targets="a target's day is the first point of the row's curve_new at or above it (twin_track.py hit); "
                    "reached if <= 1095; medians and quartiles count a seed that never reaches it at 1096 (v1)",
            quartiles="numpy percentile, linear interpolation, over the arm's 16 seeds",
            node_counts="each step's unique items (a lot, build, deposit, test) whose bookings at the step's stations "
                        "had all ended by day 1095; 8 h chunks and redone jobs merged; robot and operator bookings "
                        "left out; stage bookings (no sample) counted one by one"),
        targets={tn: {CNAME[c]: v for c, v in T[tn].items()} for tn in T},
        policy_compare=policy_compare(A, pick),
        cost_per_alloy=cost_per_alloy(A),
        node_counts=dict(what="Evaluations by the end of day 1095 in the replay seed's event logs, mapped onto "
                              "network_v2.py's node ids (null: no such step in the twin). Both campaigns together "
                              "unless a breakdown says otherwise. All simulated.", runs={}),
        checks=dict(duplicate_seeds=dup, new_alloys=alloy_check),
        sources=dict(rows=row_files, event_logs=[], code=[]),
    )
    # the replay seed's event logs
    seed = pick["seed"]
    out["node_counts"]["replay_seed"] = dict(seed=seed, score=pick["score"], rule=pick["rule"])
    for name, key in V1.items():
        r = A[key][seed]
        path = f"{TT.EVENTS}/{Path(r['events_file']).name}"
        b, meta = TT.read(path, commit)
        sha_json = hashlib.sha256(b).hexdigest()
        meta = dict(meta, sha256_json=sha_json, matches_row_events_sha256=sha_json == r["events_sha256"])
        out["sources"]["event_logs"].append(meta)
        ev = json.loads(b)
        out["node_counts"]["runs"][name] = dict(run_id=ev["meta"]["run_id"], arm="/".join(key), seed=seed,
                                                events_file=path, **node_counts_one(ev, r))
    for p in CODE:
        _, meta = TT.read(f"vertical-lab/twin/{p}", commit)
        out["sources"]["code"].append(meta)
    tree = TT.git("rev-parse", f"{commit}:vertical-lab/twin").decode().strip()
    out["sources"]["code_note"] = ("read at the branch head, whose twin/ is tree " + tree[:7]
                                   + (", the rows' own" if tree[:7] in trees else f", not the rows' tree {trees}")
                                   + ": the step names, routes and rules the node mapping rests on")
    # v1's own numbers, where the two overlap (read only)
    v1p = HERE.parent / "video-dec18" / "twin_track.json"
    if v1p.exists():
        v1 = json.loads(v1p.read_text())
        cmp = {}
        for name, lab in (("automated", "vertical"), ("conventional", "conventional")):
            L, B = out["cost_per_alloy"]["labs"][name], v1["band"][lab]
            cmp[name] = dict(
                money_median_usd=[L["money_median_usd"], B["at_day_1096"]["money_median_usd"]],
                new_alloys_median=[L["new_alloys_median"], B["at_day_1096"]["alloys_tested_median"]],
                copper_T3_median_day=[L["days_to_copper_T3"]["median_day"],
                                      r4(B["targets_by_day_1095"]["copper_T3"]["median_day"])],
                copper_T3_seeds_reached=[L["days_to_copper_T3"]["seeds_reached"],
                                         B["targets_by_day_1095"]["copper_T3"]["seeds_reached"]])
        h = out["policy_compare"]["arms"]["heuristic"]
        Bc = v1["band"]["conventional"]["targets_by_day_1095"]
        cmp["heuristic_arm"] = dict(
            aluminum_T1_median_day=[h["days_to_aluminum_T1"]["median_day"], r4(Bc["aluminum_T1"]["median_day"])],
            copper_T1_median_day=[h["days_to_copper_T1"]["median_day"], r4(Bc["copper_T1"]["median_day"])])
        cmp["replay_seed"] = [seed, v1["replay"]["seed"]]
        close = lambda a, b: abs(float(a) - float(b)) <= 0.01 + 1e-9 * abs(float(b))
        agree = all(close(a, b) for d in cmp.values() for a, b in (d.values() if isinstance(d, dict) else [d]))
        out["checks"]["v1_twin_track_json"] = dict(pairs_this_then_v1=cmp, all_agree=agree)
    dest = HERE / "twin_v2.json"
    dest.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
    print(f"replay seed {seed}; rows {sum(f['rows'] for f in row_files)} from {len(row_files)} files; "
          f"wrote {dest.name} ({dest.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
