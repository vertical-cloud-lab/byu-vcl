"""out/twin6/tables6.md from like6.json's summary (twin/like6.py ``run``). Everything is simulated."""
from __future__ import annotations

import math

CAMPS = {"flaime_al": "Aluminium", "onr_cu": "Copper"}
TNS = ("T1", "T2", "T3")
LNAME = {"vertical": "automated", "conventional": "conventional"}
PNAME = {"fast": "heuristic / funnel", "bofn3": "BOFN", "pkgfn3": "pKGFN"}
SNAME = {"reorder": "stocked", "lean": "lean"}
OWN = ("stock", "consumables", "partners_services", "stages")
ONAME = {"stock": "stock", "consumables": "consumables", "partners_services": "partners and services",
         "stages": "scale-up stages"}
LAB_CATS = ("capital_new", "capital_used", "facility", "labour")


def _usd(x):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    a = abs(x)
    if a >= 1e6:
        return f"${x / 1e6:.2f}M"
    if a >= 1e4:
        return f"${x / 1e3:.0f}k"
    if a >= 1e3:
        return f"${x / 1e3:.1f}k"
    return f"${x:.0f}"


def _d(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    if not math.isfinite(v):
        return "never"
    return f"{v:.0f}"


def _fac(r, money=False):
    if r is None:
        return "-"
    f, b = r["factor"], r["bound"]
    if b is not None:
        s = (">= " if b[0] == "lower" else "<= ") + f"{b[1]:.1f}x"
    elif isinstance(f, float) and math.isnan(f):
        s = "neither"
    else:
        s = f"{f:.1f}x"
        lo, hi = r["lo"], r["hi"]
        if not (isinstance(lo, float) and math.isnan(lo)):
            hs = "∞" if not math.isfinite(hi) else f"{hi:.1f}"
            ls = "∞" if not math.isfinite(lo) else f"{lo:.1f}"
            s += f" ({ls}-{hs})"
    return s + f"; {r['hit_vert']}/{r['n']} vs {r['hit_conv']}/{r['n']}"


def _pd(r):
    if r is None or r.get("n_both") is None:
        return "-"
    first = f"first {r['v_first']}-{r['c_first']}"
    if not r["n_both"]:
        return f"none both; {first}"
    se = f" ± {r['diff_se']:.0f}" if r.get("diff_se") is not None else ""
    return f"{r['diff_mean']:+.0f}{se} d (n={r['n_both']}); {first}"


def _arm_name(a):
    return f"{LNAME[a['lab']]}, {PNAME[a['policy']]}, {SNAME[a['stock']]}"


def _arms(S, lab=None):
    return [(k, a) for k, a in S["arms"].items() if lab is None or a["lab"] == lab]


def tables(S) -> str:
    B = S["basis"]
    T = S["targets"]
    tier = B["tier"]
    tag = f"tier {tier}'s"
    L = [f"# Round 6: {tag} numbers (simulated)", "",
         f"Every number on this page is **{B['words']}**. Rows: the experiment `{B['experiment']}` "
         f"(twin tree {', '.join(B['twin_trees'])}), {S['min_seeds']}+ seeds an arm, two years each. Written by "
         "`python -m twin.like6`, which reads tier 1b's rows instead, unchanged, once all twelve arms have them.", "",
         "Money is tracked, not limited. **A campaign's own money** is its stock, consumables, partners and services "
         "and scale-up stages; **the lab's money** is its capital (new and used), facility and labour, shared between "
         "the campaigns 2 : 1 (aluminium : copper) where a campaign's share is needed. "
         + ("Tier 1's queues had no end and " if tier == "1" else "")
         + "a step is paid when it is booked, so money **to day 730** here is the money booked less the fees of "
         "bookings that start after day 730 (`out/twin6/checks/late6.md`); the stock those bookings draw, and the "
         "supplies each action is charged when admitted ($25-$120), are still in, since they were paid before day "
         "730.", "",
         "## Targets", "",
         "| Target | Aluminium | Copper |", "|---|---|---|"]
    names = {"T1": "T1: the best existing alloy on this synthetic benchmark",
             "T2": "T2: halfway from it to the best alloy", "T3": "T3: three quarters of the way (new; to confirm)"}
    for tn in TNS:
        L.append(f"| {names[tn]} | {T[tn]['flaime_al']:.4f} | {T[tn]['onr_cu']:.4f} |")
    L += ["", S["targets_why"], ""]

    # ------------------------------------------------------------------ 1. like with like
    L += ["## 1. Like with like, four ways (days to the target)", "",
          "The conventional lab's Kaplan-Meier median day over the automated lab's, the same policy in both labs, "
          "with a paired bootstrap interval and the seeds that got there (automated vs conventional). `>=` is a lower "
          "bound (the conventional lab missed in some seeds). Stocking is not the lab's factor: the mixed pairs show "
          "it separately.", ""]
    for camp, cn in CAMPS.items():
        L += [f"### {cn}", "", "| Target | Policy | both lean | both stocked | automated stocked, conventional lean | "
                              "automated lean, conventional stocked |", "|---|---|---|---|---|---|"]
        for r in S["four_way"]:
            if r["camp"] != camp:
                continue
            c = r["cells"]
            L.append(f"| {r['target']} | {r['vert_name']} | {_fac(c.get('lean|lean'))} | "
                     f"{_fac(c.get('reorder|reorder'))} | {_fac(c.get('reorder|lean'))} | "
                     f"{_fac(c.get('lean|reorder'))} |")
        L.append("")
    L += ["### Paired differences", "",
          "Conventional minus automated, in days, over the seeds where both got there (mean ± standard error, and how "
          "many seeds), and in how many seeds each lab got there first (automated-conventional; a seed where only one "
          "got there counts for it).", "",
          "| Campaign | Target | Policy | both lean | both stocked |", "|---|---|---|---|---|"]
    for r in S["four_way"]:
        c = r["cells"]
        L.append(f"| {CAMPS[r['camp']]} | {r['target']} | {r['vert_name']} | {_pd(c.get('lean|lean'))} | "
                 f"{_pd(c.get('reorder|reorder'))} |")
    L.append("")
    L += ["### Own money to the target, like with like", "",
          "The conventional lab's median own money (stock, consumables, partners and services) on the day it first "
          "got there, over the automated lab's; the lab's money left out on this basis (section 5 adds it).", "",
          "| Campaign | Target | Policy | both lean | both stocked |", "|---|---|---|---|---|"]
    for r in S["four_way"]:
        m = r["money"]
        L.append(f"| {CAMPS[r['camp']]} | {r['target']} | {r['vert_name']} | {_fac(m.get('lean|lean'), True)} | "
                 f"{_fac(m.get('reorder|reorder'), True)} |")
    L.append("")

    # ------------------------------------------------------------------ 2. the arms
    L += ["## 2. The arms: days to each target, best new alloy, counters", "",
          "Kaplan-Meier median day (seeds that got there of all), and the mean best new alloy's true utility ± its "
          "standard error.", "",
          "| Arm | Al T1 | Al T2 | Al T3 | Al best | Cu T1 | Cu T2 | Cu T3 | Cu best |", "|---|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        st = a["stats"]
        cells = []
        for camp in CAMPS:
            for tn in TNS:
                x = st[f"{camp}|{tn}"]
                cells.append(f"{_d(x['median'])} ({x['hit']}/{x['n']})")
            x = st[f"{camp}|T1"]
            cells.append(f"{x['best_mean']:.3f} ± {x['best_se']:.3f}")
        L.append(f"| {_arm_name(a)} | " + " | ".join(cells) + " |")
    L += ["", "Counters, mean over seeds (round 5's definitions: designed = candidates the HPC stream computed; "
              "lots made = powder lots; tested = designs through the full chain, re-made references included, so a "
              "little above the new alloys section 5 divides by):", "",
          "| Arm | Al designed | Al lots | Al alloys made | Al printed | Al tested | Cu designed | Cu lots | "
          "Cu alloys made | Cu printed | Cu tested |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        c = a["counters"]
        cells = []
        for camp in CAMPS:
            x = c.get(camp) or {}
            cells += [f"{x.get('designed', 0) / 1e6:.2f}M", f"{x.get('lots_made', 0):.0f}",
                      f"{x.get('alloys_made', 0):.0f}", f"{x.get('alloys_printed', 0):.0f}",
                      f"{x.get('alloys_tested', 0):.0f}"]
        L.append(f"| {_arm_name(a)} | " + " | ".join(cells) + " |")
    L.append("")

    # ------------------------------------------------------------------ 3. policy and stock effects
    L += ["## 3. Within one lab: the policy and the stock rule", "",
          "Policy: the cheap policy's median day over BOFN's or pKGFN's, same lab, stock rule and seeds (above 1: the "
          "optimizer is faster); the seeds that got there are the optimizer's vs the cheap policy's. Stock: lean over "
          "stocked, same lab and policy; the seeds are stocked vs lean.", "",
          "| Lab | Stock | Optimizer | Campaign | T1 | T2 | T3 |", "|---|---|---|---|---|---|---|"]
    pe = {}
    for r in S["policy_effect"]:
        pe.setdefault((r["lab"], r["stock"], r["policy"], r["camp"]), {})[r["target"]] = r["r"]
    for (lab, st, pol, camp), d in pe.items():
        L.append(f"| {LNAME[lab]} | {SNAME[st]} | {PNAME[pol]} | {CAMPS[camp]} | "
                 + " | ".join(_fac(d.get(tn)) for tn in TNS) + " |")
    L += ["", "| Lab | Policy | Campaign | T1 | T2 | T3 |", "|---|---|---|---|---|---|"]
    se = {}
    for r in S["stock_effect"]:
        se.setdefault((r["lab"], r["policy"], r["camp"]), {})[r["target"]] = r["r"]
    for (lab, pol, camp), d in se.items():
        L.append(f"| {LNAME[lab]} | {PNAME[pol]} | {CAMPS[camp]} | " + " | ".join(_fac(d.get(tn)) for tn in TNS) + " |")
    L.append("")

    # ------------------------------------------------------------------ 4. money by category and over time
    L += ["## 4. Money by category, to day 730", "",
          "Each campaign's own money to day 730 (median over seeds; late fees out), by category, and the money booked "
          "for comparison (late fees in).", "",
          "| Arm | Campaign | stock | consumables | partners and services | scale-up stages | to day 730 | booked | "
          "late fees |", "|---|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        sp = a["spend"]
        for camp in CAMPS:
            c = sp["campaigns"][camp]
            t = c["to730_median"]
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | " + " | ".join(_usd(t[x]) for x in OWN)
                     + f" | **{_usd(t['total'])}** | {_usd(c['booked_median']['total'])} | "
                       f"{_usd(c['late_fees_median'])} |")
    L += ["", "The lab's money by day 730 (median over seeds):", "",
          "| Arm | capital, new | capital, used | facility | labour | total |", "|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        lab = a["spend"]["lab"]
        v = [lab[x][-1] for x in LAB_CATS]
        tot = lab["total"][-1] if "total" in lab else sum(v)          # the median of each seed's total
        L.append(f"| {_arm_name(a)} | " + " | ".join(_usd(x) for x in v) + f" | {_usd(tot)} |")
    L += ["", "### Over time", "",
          "Cumulative own money at each quarter's end and at the end of the run (median over seeds of each seed's "
          "total, as booked: a quarter's figure includes bookings made by then for later work"
          + (", so tier 1's figures run ahead of the work, most in the automated lab's copper with BOFN and pKGFN"
             if tier == "1" else "")
          + "; the end column is as booked too, so it is above section 4's money to day 730 by the late fees).", ""]
    days = None
    for k, a in _arms(S):
        days = a["spend"]["days"]
        break
    if days:
        lab_d = [f"day {d}" for d in days[:-1]] + ["end"]
        L += ["| Arm | Campaign | " + " | ".join(lab_d) + " |",
              "|---|---|" + "---|" * len(days)]
        for k, a in _arms(S):
            for camp in CAMPS:
                tot = a["spend"]["campaigns"][camp]["total"]
                L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | " + " | ".join(_usd(x) for x in tot) + " |")
        L += ["", "The lab's money (capital, facility, labour) at each quarter's end:", "",
              "| Arm | " + " | ".join(lab_d) + " |", "|---|" + "---|" * len(days)]
        for k, a in _arms(S):
            tot = a["spend"]["lab"]["total"]
            L.append(f"| {_arm_name(a)} | " + " | ".join(_usd(x) for x in tot) + " |")
    L.append("")

    # ------------------------------------------------------------------ 5. money to each target, per alloy
    L += ["## 5. Money to each target, and per alloy", "",
          "Own money on the day the campaign first got there (median over the seeds that did): its stock, "
          "consumables, partners and services, as the row's `spend_to_target` counts it (the scale-up stages left "
          "out); and with its share of the lab's money paid by then (2 : 1, capital at purchase). T1 and T2 are the "
          "engine's own figures on the day; T3, which the engine doesn't price, is read off the weekly spend curve "
          "(within about 2 % of the daily cash log). A seed that never got there is counted at its money as booked "
          "by the end of the run.", "",
          "| Arm | Campaign | T1 own | T1 with the lab's | T2 own | T2 with the lab's | T3 own | T3 with the lab's |",
          "|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        for camp in CAMPS:
            cells = []
            for tn in TNS:
                x = a["to_target"][f"{camp}|{tn}"]
                n = f" ({x['n']}/{x['of']})" if x["n"] < x["of"] else ""
                cells += [_usd(x["direct_median"]) + n, _usd(x["with_paid_lab_median"])]
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | " + " | ".join(cells) + " |")
    E = S["economics"]
    L += ["", "### Per new alloy tested, with fixed costs from the day each item is online", "",
          E["basis"], "",
          "Fixed costs a year if everything ran all year: automated "
          + _usd(E["fixed_per_year"]["vertical"]["total"]) + ", conventional "
          + _usd(E["fixed_per_year"]["conventional"]["total"]) + ". The conventional lab's equipment is all there on "
          "day 0, so its two bases agree.", "",
          "| Arm | Lab's fixed, 2 y (online / day 0) | Campaign | new alloys tested | own per alloy | with fixed, from "
          "online | with fixed, from day 0 (round 5) | to T1 with fixed | to T2 with fixed | to T3 with fixed |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        e = E["arms"].get(k)
        if not e:
            continue
        fx = e["fixed_2y_median"]
        for camp in CAMPS:
            c = e[camp]
            tt = [(_usd(c[tn]["median"]) + (f" ({c[tn]['n']}/{c[tn]['of']})" if c[tn]["n"] < c[tn]["of"] else ""))
                  for tn in TNS]
            L.append(f"| {_arm_name(a)} | {_usd(fx['from_online'])} / {_usd(fx['from_day0'])} | {CAMPS[camp]} | "
                     f"{c['new_alloys_mean']:.0f} | {_usd(c['per_alloy_campaign_only_median'])} | "
                     f"{_usd(c['per_alloy_median'])} | {_usd(c['per_alloy_day0_median'])} | " + " | ".join(tt) + " |")
    L.append("")

    # ------------------------------------------------------------------ 6. shared stations
    L += ["## 6. The shared station roles", "",
          "Each role's busiest quarter: its unit-hours used by both campaigns over the hours it offered (the lab's own "
          "stations and the outside routes of a role together), mean over seeds; in brackets, its busiest station "
          "where that differs and is over 70 % (pooling an in-house station with an idle outside route can hide a "
          "full one). **Bold** binds: the role or one of its stations over 70 % in some quarter. A partner capped at "
          "so many sessions in so many days (Utah's MIDI and MX-Lab, Mines, Valimet, Ames, 3D Powder Tech) offers "
          "those sessions at its hours a session, not its calendar; Ames, one session in 300 days, is taken over the "
          "whole run. The conventional lab has 26 roles; the automated lab has the same 26 and its robot cell.", ""]
    for lab in ("vertical", "conventional"):
        arms = _arms(S, lab)
        if not arms:
            continue
        roles = sorted({r for k, a in arms for r in a["shared"]})
        L += [f"### The {LNAME[lab]} lab", "",
              "| Role | " + " | ".join(f"{PNAME[a['policy']]}, {SNAME[a['stock']]}" for k, a in arms)
              + " | Al share (BOFN, stocked) |", "|---|" + "---|" * (len(arms) + 1)]
        ref = next((a for k, a in arms if a["policy"] == "bofn3" and a["stock"] == "reorder"), arms[0][1])
        for role in roles:
            cells = []
            for k, a in arms:
                x = a["shared"].get(role)
                if not x or x["peak"] is None:
                    cells.append("-")
                    continue
                v = f"{100 * x['peak']:.0f} %"
                bs, bp = x.get("busiest_station"), x.get("busiest_station_peak")
                if bp is not None and bp > 0.7 and abs(bp - x["peak"]) > 0.005:
                    nm = "in house" if bs.endswith("@vcl") else ("the partner's sessions" if bs == role else bs)
                    v += f" ({nm} {100 * bp:.0f} %)"
                cells.append(f"**{v}**" if x["binds"] else v)
            shd = (ref["shared"].get(role) or {}).get("share") or {}
            sh = shd.get("flaime_al", 0.0) if shd else None
            L.append(f"| {role} | " + " | ".join(cells) + f" | {'-' if sh is None else f'{100 * sh:.0f} %'} |")
        L.append("")

    # ------------------------------------------------------------------ 7. idle time
    L += ["## 7. Idle time by cause", "",
          "Stretches of a week or more with no start at the pacing stations (the atomizer; the first fabrication "
          "step), days a seed, by cause (mean over seeds).", "",
          "| Arm | Campaign | Station | stretches | idle days | by cause |", "|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        for key, x in a["idle"].items():
            camp, grp = key.split("|")
            causes = "; ".join(f"{c} {v:.0f}" for c, v in x["by_cause"].items() if v >= 0.5)
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | {'atomizer' if grp == 'atomizer' else 'first fabrication step'} | "
                     f"{x['stretches_per_seed']:.1f} | {x['idle_days_per_seed']:.0f} | {causes} |")
    L.append("")

    # ------------------------------------------------------------------ 8. decisions
    L += ["## 8. Decisions", "",
          "Who decides each campaign (round 5's nominal windows: people batch decisions into reviews and meetings; "
          "the automated lab decides by itself hourly except where a person signs off), and the decisions held, "
          "medians over seeds.", "",
          "| Arm | Campaign | decided by | held for a review: n, median days, max | held for a meeting: n, median "
          "days, max |", "|---|---|---|---|---|"]
    for k, a in _arms(S):
        d = a["decisions"]
        for camp in CAMPS:
            c = d["camps"][camp]
            h = c["held"]
            cell = []
            for cl in ("review", "meeting"):
                x = h.get(cl)
                cell.append(f"{x['n_median']:.0f}, {x['median_days']:.1f} d, {x['max_days']:.1f} d" if x else "none")
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | {', '.join(c['modes'])} | " + " | ".join(cell) + " |")
    L.append("")

    # ------------------------------------------------------------------ 9. crucibles, HPC, atomizer weeks
    L += ["## 9. Crucibles", "",
          "The pre-coated crucible pools (medians over seeds): pool size, the day the pool arrives, the day the derived "
          "cycle can start (the automated lab: its cell integrated and the pool in), melts, and runs that waited for "
          "a crucible.", "",
          "| Arm | Campaign | pool | pool arrives (day) | derived cycle from (day) | melts | runs waited | longest "
          "wait (h, any seed) |", "|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        for camp in CAMPS:
            c = a["crucibles"].get(camp)
            if not c:
                continue
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | {c['n_pool']:.0f} | {c['arrive_d']:.0f} | "
                     f"{_d(c['derived_cycle_start_d'])} | {c['melts']:.0f} | {c['runs_waited']:.0f} | "
                     f"{c['wait_h_max']:.0f} |")
    L += ["", "## 10. HPC", "",
          "The candidate stream runs at full capacity for both years, outside the money and the acquisition's cost "
          "(means over seeds).", "",
          "| Arm | scale | cores | utilization | Al evaluated | Al seen | Cu evaluated | Cu seen | Al / Cu own "
          "simulations |", "|---|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        h = a["hpc"]
        if not h:
            continue
        L.append(f"| {_arm_name(a)} | {h['scale']}x | {h['cores']} | {100 * h['utilization']:.0f} % | "
                 f"{h['flaime_al']['evaluated'] / 1e6:.1f}M | {h['flaime_al']['materialized'] / 1e6:.2f}M | "
                 f"{h['onr_cu']['evaluated'] / 1e6:.1f}M | {h['onr_cu']['materialized'] / 1e6:.2f}M | "
                 f"{h['flaime_al']['own_sims']:.0f} / {h['onr_cu']['own_sims']:.0f} |")
    L += ["", "## 11. The atomizer's busiest week against the limit of 8", "",
          "Atomizer runs started each week (the event logs). People run the conventional lab's atomizer always and "
          "the automated lab's until its cell is integrated, at most 8 runs a week (`round5.ATOM_MANUAL`); after "
          "that the automated cell runs 24/7.", "",
          "| Arm | busiest week, people (max over seeds) | weeks at 8 (median a seed) | weeks over 8 (all seeds) | "
          "busiest week overall (max) | runs in two years (median) |", "|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        w = a["atom_weeks"]
        if not w:
            continue
        L.append(f"| {_arm_name(a)} | {w['manual_busiest_max']} | {w['weeks_at_limit_median']:.0f} | "
                 f"{w['weeks_over_limit_total']} | {w['busiest_max']} | {w['runs_median']:.0f} |")
    L.append("")

    # ------------------------------------------------------------------ 12. stock and the look-back
    L += ["## 12. Stock and the purchasing look-back", "",
          "As run (medians over seeds): charges, the share that waited for stock, the days they waited in all, and "
          "the money on stock. The look-back (twin/like6.py ``lookback``) is what should have been bought, from what "
          "the seeds actually used: an order every 8 weeks, placed a 90 % lead time ahead (never before day 0; the "
          "engine's own lead, with the ordering office's delay and a failed channel, though not a commodity shock), for "
          "the use until the next order arrives, net of what is on hand. **For every seed** covers the heaviest "
          "seed's use, so it avoids every stockout that can be avoided; **90 %** covers nine seeds in ten. "
          "Item-weeks short add up, over the items that ran short in any seed, the weeks a seed was short (mean over "
          "seeds); the **unavoidable** ones fall before an order placed on day 0 can arrive, and only stock bought "
          "before the money arrives, or a faster channel, avoids them.", "",
          "| Arm | Campaign | charges | waited | days waited | stock bought | for every seed: stock (day-0 prices), "
          "left over, item-weeks short (all unavoidable) | 90 %: stock, item-weeks short |",
          "|---|---|---|---|---|---|---|---|"]
    for k, a in _arms(S):
        lb = S["lookback"].get(k) or {}
        for camp in CAMPS:
            x = lb.get(camp)
            if not x:
                continue
            ar, s1, s9 = x["as_run"], x["schedules"]["1"], x["schedules"]["0.9"]
            L.append(f"| {_arm_name(a)} | {CAMPS[camp]} | {ar['charges']:.0f} | {100 * ar['charges_short_frac']:.0f} % | "
                     f"{ar['days_waited']:.0f} | {_usd(ar['bought_usd'])} | {_usd(s1['usd_day0'])}, "
                     f"{_usd(s1['left_usd_day0'])}, {s1['item_weeks_short']:.0f} ({s1['item_weeks_unavoidable']:.0f}) | "
                     f"{_usd(s9['usd_day0'])}, {s9['item_weeks_short']:.0f} |")
    L += ["", "### What should have been bought, and when (the stocked arms, BOFN; the schedule for every seed)", ""]
    for k, a in _arms(S):
        if a["policy"] != "bofn3" or a["stock"] != "reorder":
            continue
        lb = S["lookback"].get(k) or {}
        for camp in CAMPS:
            x = lb.get(camp)
            if not x:
                continue
            L += [f"**{_arm_name(a)}, {CAMPS[camp]}.**", "",
                  "| Item | seeds short | 90 % lead (d) | on hand day 0 | first use beyond it (day, median) | first "
                  "orders (day: qty) | total | at day-0 prices | weeks short, all unavoidable |",
                  "|---|---|---|---|---|---|---|---|---|"]
            for it, v in list(x["schedules"]["1"]["items"].items())[:14]:
                fo = ", ".join(f"{d}: {q:.3g}" for d, q in v["orders"][:4]) + (" ..." if len(v["orders"]) > 4 else "")
                L.append(f"| {v['name']} ({v['unit']}) | {v['seeds_short']} | {v['lead90_d']:.0f} | {v['prestock']:g} | "
                         f"{_d(v['first_use_after_prestock_d'])} | {fo} | {v['total_qty']:.4g} | {_usd(v['usd_day0'])} | "
                         f"{v['weeks_short_mean']:.1f} ({v['weeks_short_unavoidable_mean']:.1f}) |")
            L.append("")

    # ------------------------------------------------------------------ 13. used equipment
    U = S["used"]
    L += ["## 13. Used equipment", "",
          f"From the market survey (`{U.get('source')}`, issue 424): what the automated lab bought used, over its arms' "
          "seeds. The rule decides before the campaigns start, so arms with the same seeds buy the same.", "",
          "| Arms | Item | seeds | faulty | paid | saved | days saved, median (min) | later than new | expected days "
          "saved |", "|---|---|---|---|---|---|---|---|---|"]
    rows = {}
    for k, items in U["arms"].items():
        a = S["arms"].get(k)
        for it, v in items.items():
            cells = (f"{v['name']} | {v['n']} | {v['faulty']} | {_usd(v['usd_paid'])} | {_usd(v['usd_saved'])} | "
                     f"{v['days_bought_median']:.0f} ({v['days_bought_min']:.0f}) | {v['later_than_new']} | "
                     f"{v['expected_days_saved']:.1f}")
            rows.setdefault(cells, []).append(f"{PNAME[a['policy']]}, {SNAME[a['stock']]}" if a else k)
    for cells, names in rows.items():
        L.append(f"| {'all six' if len(names) == 6 else '; '.join(names)} | {cells} |")
    L += ["", "The survey's verdict on every station the automated lab buys:", "",
          "| Station | used market | used allowed | lead (weeks) | expected days saved | bought used |",
          "|---|---|---|---|---|---|"]
    for st, v in sorted(U.get("stations", {}).items()):
        L.append(f"| {st} | {v.get('market')} | {v.get('used_ok')} | {v.get('lead_w')} | "
                 f"{v.get('expected_days_saved')} | {v.get('bought_used')} |")
    L.append("")

    # ------------------------------------------------------------------ 14. the replay seed
    R = S["replay"]
    p = R.get("pick")
    L += ["## 14. The replay seed", "", R["rule"], ""]
    if p:
        L += [f"For the replayed arm (`{R['arm']}` beside `{R['conv_arm']}`), the pick is **seed {p['seed']}** "
              f"(largest distance {p['score']:.2f} interquartile ranges). Every seed's eight distances (automated / "
              "conventional, aluminium / copper, T1 / T2), smallest largest-distance first:", "",
              "| Seed | largest | " + " | ".join(k.replace("auto", "A").replace("conv", "C").replace("flaime_al", "Al")
                                               .replace("onr_cu", "Cu").replace("|", " ")
                                               for k in p["table"][0]["dist"]) + " |",
              "|---|---|" + "---|" * len(p["table"][0]["dist"])]
        for row in p["table"]:
            L.append(f"| {row['seed']} | {row['score']:.2f} | " + " | ".join(f"{v:.2f}" for v in row["dist"].values())
                     + " |")
        L += ["", "Each arm's own pick by the same rule (both labs, both campaigns):", "",
              "| Arm | seed | largest distance |", "|---|---|---|"]
        for k, a in _arms(S, "vertical"):
            m = a.get("median_seed")
            if m:
                L.append(f"| {_arm_name(a)} | {m['seed']} | {m['score']:.2f} |")
    L.append("")
    return "\n".join(L) + "\n"
