"""Why each lab stops, waits or keeps spending: tier 1 (round 6 before the Dec 4 notes), with round 5 for contrast.

    cd vertical-lab && /tmp/venv6/bin/python out/twin6/checks/why6.py     # writes why6.json.xz and why6.md beside it

The 4 December meeting watched the round-5 video and asked: "Say plainly, for each lab, why it stops, waits or keeps
spending." This script answers from the committed outputs alone. It runs no simulation and imports nothing from
twin/. It reads:

* tier 1 (round 6 before the Dec 4 notes; 2 labs x 3 policies x 2 stock rules x 16 seeds, run ids ``r6_...``): the
  rows ``out/twin6/runs/arms_pre.slice-*.jsonl`` (``arms.slice-*`` before the 2026-12-05 rename) and each row's event log
  ``out/twin6/events/<run id>.json.xz``: ``round6.daily`` (each day's asks, proposals, outcomes, results waiting on a
  person, actions in flight), ``round6.cash_daily`` (each day's spending by category) and ``events`` (every booking
  at every station);
* round 5, for contrast: ``out/twin5/runs/{arms,net,net_more}.jsonl.xz`` (the heuristic and the funnel, BOFN and
  pKGFN; 16 seeds an arm) and their event logs (``round5.daily``: the money left each day);
* the targets: ``out/twin2/oracle.json``, read as ``twin/bench2.py`` ``targets()`` reads it.

Python's standard library and numpy only, in one process; about a minute. The same files give the same why6.json and
why6.md, byte for byte. Everything is simulated.
"""
from __future__ import annotations

import glob
import hashlib
import json
import lzma
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[2]                                          # vertical-lab/
OUT_JSON = HERE / "why6.json.xz"                             # xz: about 2 MB of JSON
OUT_MD = HERE / "why6.md"

CAMPS = ("flaime_al", "onr_cu")
CNAME = {"flaime_al": "aluminium", "onr_cu": "copper"}
REF_USD = {"flaime_al": 240_000.0, "onr_cu": 120_000.0}       # round 5's budgets (round 6's reference line)
OWN = ("stock", "consumables", "partners_services")           # a campaign's own money (stages: a line of its own)
LAB_CATS = ("capital_new", "capital_used", "facility", "labour")
LABS = ("vertical", "conventional")
LNAME = {"vertical": "automated", "conventional": "conventional"}
POLS = ("fast", "bofn3", "pkgfn3")
PNAME = {"fast": "heuristic (Al) + funnel (Cu)", "bofn3": "BOFN", "pkgfn3": "pKGFN"}
PSHORT = {"fast": "heuristic/funnel", "bofn3": "BOFN", "pkgfn3": "pKGFN"}
STOCKS = ("reorder", "lean")
SNAME = {"reorder": "stocked", "lean": "lean"}
H = 24.0
END = 730                                                     # the horizon, days
# phases on the spend report's weekly grid (days 0, 7, 14, ...): building, installing, in house, year 2
PHASES = ((0, 98), (98, 196), (196, 364), (364, 730))
PLABEL = ("days 0-98", "days 98-196", "days 196-364", "days 364-730")
FLAT_FRAC = 0.2           # spending "flattens" on day D: from D to day 730 it runs below a fifth of its two-year pace
FLAT_LEFT_D = 91          # ... with at least 13 weeks left
CURVE_TOL = 0.01          # the best-alloy curve is "flat" once within 0.01 of its two-year best
STATIONS = ("atomizer", "fab")
SNAME_ST = {"atomizer": "atomizer", "fab": "first fabrication step"}
FAB = {"flaime_al": "printing (Utah's MIDI, 3D Powder Tech; the in-house MIDI)",
       "onr_cu": "small deposits (Utah's MX-Lab, Mines' X2; the in-house MX-Lab)"}
CAUSES6 = ("capacity", "WIP limit", "sign-off", "decision time", "policy waiting (results in flight)",
           "policy waiting", "not asked (before start)")
CAUSES5 = ("money", "spending plan") + CAUSES6
CAUSE_PLAIN = {
    "capacity": "a busy station, person or crucible",
    "WIP limit": "the WIP limit (lots already waiting to be printed or deposited)",
    "sign-off": "a person's sign-off on a step of $2,000 or more",
    "decision time": "results waiting for a person's review or meeting",
    "policy waiting (results in flight)": "the policy waiting for results in flight",
    "policy waiting": "the policy waiting with nothing in flight",
    "not asked (before start)": "not started yet",
    "money": "money (less than $500 left, or refused for money)",
    "spending plan": "money held back for the partners' standing slots",
}
OUTCOME_PLAIN = {"ok": "started", "capacity": "busy station", "kanban": "WIP limit", "signoff": "sign-off"}


# ------------------------------------------------------------------------------------------------- small helpers
def load_jsonl(path: Path) -> list:
    op = lzma.open if path.suffix == ".xz" else open
    with op(path, "rt") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_xz_json(path: Path, want_sha=False):
    """An event log; with ``want_sha``, also the sha256 of its JSON (what a row's ``events_sha256`` records)."""
    data = lzma.decompress(path.read_bytes())
    ev = json.loads(data)
    return (ev, hashlib.sha256(data).hexdigest()) if want_sha else ev


def r1(x, nd=1):
    return None if x is None else round(float(x), nd)


def pct(a, p):
    return float(np.percentile(np.asarray(a, float), p))


def stats(vals, nd=1):
    """Median and interquartile range over seeds of a quantity every seed has."""
    a = [float(v) for v in vals if v is not None]
    if not a:
        return dict(n=0, med=None, q25=None, q75=None)
    return dict(n=len(a), med=r1(pct(a, 50), nd), q25=r1(pct(a, 25), nd), q75=r1(pct(a, 75), nd))


CENS = 1e9


def stats_days(vals):
    """Median and IQR of a day that some seeds never reach (None): a seed that never got there counts as later than
    day 730, so a median or quartile past the seeds that got there is reported as None ('>730')."""
    a = [CENS if v is None else float(v) for v in vals]
    out = dict(n=len(a), reached=sum(v is not None for v in vals))
    for k, p in (("med", 50), ("q25", 25), ("q75", 75)):
        x = pct(a, p)
        out[k] = None if x > END + 0.5 else round(x, 1)
    return out


def fd(x):
    """A day for the tables: '>730' when never."""
    return ">730" if x is None else f"{x:.0f}"


def fstat_days(s):
    if s["med"] is None and s["q25"] is None:
        return f">730 ({s['reached']}/{s['n']})"
    return f"{fd(s['med'])} ({fd(s['q25'])}-{fd(s['q75'])}; {s['reached']}/{s['n']})"


def fusd(x):
    if x is None:
        return "-"
    a = abs(x)
    if a >= 1e6:
        return f"${x / 1e6:.1f}M"
    if a >= 1e4:
        return f"${x / 1e3:.0f}k"
    if a >= 1e3:
        return f"${x / 1e3:.1f}k"
    return f"${x:.0f}"


def fstat_usd(s):
    if s["med"] is None:
        return "-"
    return f"{fusd(s['med'])} ({fusd(s['q25'])}-{fusd(s['q75'])})"


def fstat(s, nd=0, unit=""):
    if s["med"] is None:
        return "-"
    f = f"{{:.{nd}f}}"
    return f"{f.format(s['med'])}{unit} ({f.format(s['q25'])}-{f.format(s['q75'])})"


def frange(vals, fmt):
    """'a-b' over the arms (or 'a' when they agree)."""
    v = [x for x in vals if x is not None]
    if not v:
        return "-"
    lo, hi = fmt(min(v)), fmt(max(v))
    return lo if lo == hi else f"{lo}-{hi}"


def longest_run(mask) -> int:
    best = cur = 0
    for m in mask:
        cur = cur + 1 if m else 0
        best = max(best, cur)
    return best


def first_day(C, thr):
    i = int(np.searchsorted(C, thr - 1e-9))
    return i if i < len(C) else None


def flat_day(C):
    """Spending flattens on day D (weekly grid, at least FLAT_LEFT_D days left) if from D to day 730 the campaign spends
    at less than FLAT_FRAC of its two-year average pace. C[d]: cumulative spend through day d, d = 0..730."""
    tot = C[END]
    if tot <= 0:
        return None
    pace = tot / END
    for D in range(7, END - FLAT_LEFT_D + 1, 7):
        if (tot - C[D]) / (END - D) < FLAT_FRAC * pace:
            return D
    return None


def hit(curve, target):
    for d, _usd, u in curve:
        if u >= target - 1e-12:
            return d
    return None


def targets() -> dict:
    o = json.loads((VL / "out" / "twin2" / "oracle.json").read_text())
    t1 = {k: o[k]["sota_utility"] for k in CAMPS}
    t2 = {k: round(o[k]["sota_utility"] + 0.5 * (o[k]["best_found"]["utility"] - o[k]["sota_utility"]), 4) for k in CAMPS}
    return {"T1": t1, "T2": t2}


def cause6(x):
    """twin/round6.py idle_report6's cause of one day (read off the daily log)."""
    if x is None:
        return "not asked (before start)"
    st = x["st"]
    if st.get("signoff"):
        return "sign-off"
    if st.get("capacity") or st.get("kanban"):
        return "capacity" if st.get("capacity", 0) >= st.get("kanban", 0) else "WIP limit"
    if x["held"] > 0:
        return "decision time"
    if x["pending"] > 0:
        return "policy waiting (results in flight)"
    return "policy waiting"


def cause5(x):
    """twin/round5.py idle_report's cause of one day."""
    if x is None:
        return "not asked (before start)"
    st = x["st"]
    if x["budget_left"] < 500.0:
        return "money"
    if st.get("signoff"):
        return "sign-off"
    if st.get("capacity") or st.get("kanban"):
        return "capacity" if st.get("capacity", 0) >= st.get("kanban", 0) else "WIP limit"
    if st.get("plan") or st.get("plan_wait"):
        return "spending plan"
    if st.get("money"):
        return "money"
    if x["held"] > 0:
        return "decision time"
    if x["pending"] > 0:
        return "policy waiting (results in flight)"
    return "policy waiting"


def phase_of(d):
    for i, (a, b) in enumerate(PHASES):
        if a <= d < b or (i == len(PHASES) - 1 and d == b):
            return i
    return None


# ------------------------------------------------------------------------------------------------- round 6
TIER1_OPTS = dict(decisions="nominal", atom="derived", used=True, hpc=dict(scale=64))


def is_tier1(r) -> bool:
    """A row of round 6's tier 1 as it ran (2026-11-29): the arms' settings, without the Dec 4 notes (``opts['dec4']``,
    run ids ``r6b_...``, which twin/bench6.py added on 2026-12-05 and which rename tier 1's experiment ``arms_pre``)."""
    c = r["cfg"]
    o = c.get("opts") or {}
    return (c["lab"], c["plan"]) in (("vertical", "parallel"), ("conventional", "external")) and \
        c["policy"] in POLS and c["stock"] in STOCKS and c.get("days") == END and not o.get("dec4") and \
        all(o.get(k) == v for k, v in TIER1_OPTS.items()) and set(o) <= set(TIER1_OPTS) | {"lab"} and \
        Path(r.get("events_file", "")).name.startswith("r6_")


def load_rows6() -> tuple:
    """Tier 1's rows: ``arms_pre.slice-<k>.jsonl`` (or the folded ``arms_pre.jsonl.xz``); only if there are none, the
    names before the rename (``arms.slice-<k>.jsonl``, ``arms.jsonl.xz``). Run ids ``r6_...``; one row per run."""
    runs = VL / "out" / "twin6" / "runs"
    paths = sorted(glob.glob(str(runs / "arms_pre.jsonl.xz"))) + sorted(glob.glob(str(runs / "arms_pre.slice-*.jsonl")))
    if not paths:                                            # before the rename of 2026-12-05
        paths = sorted(glob.glob(str(runs / "arms.jsonl.xz"))) + sorted(glob.glob(str(runs / "arms.slice-*.jsonl")))
    seen, rows, used = set(), [], set()
    for p in paths:
        for r in load_jsonl(Path(p)):
            if not is_tier1(r):
                continue
            c = r["cfg"]
            key = (c["lab"], c["plan"], c["policy"], c["stock"], int(c["seed"]))
            if key in seen:
                continue
            seen.add(key)
            rows.append(r)
            used.add(str(Path(p).relative_to(VL)))
    rows.sort(key=lambda r: (LABS.index(r["cfg"]["lab"]), POLS.index(r["cfg"]["policy"]),
                             STOCKS.index(r["cfg"]["stock"]), r["cfg"]["seed"]))
    return rows, sorted(used)


def run6(row, ev, T, checks) -> dict:
    """Everything this report needs from one round-6 run (its row and its event log)."""
    cfg = row["cfg"]
    r6 = row["r6"]
    sp = r6["spend"]
    days = sp["days"]
    idx = {d: i for i, d in enumerate(days)}
    D6 = ev["round6"]["daily"]
    out = dict(seed=cfg["seed"], camps={}, lab={})
    # ---- milestones (the automated lab's build-out; None in the conventional lab)
    so = row["r4"].get("station_online") or {}
    pays = [p for p in row["r4"].get("payments", []) if p[0] <= END * H]
    out["milestones"] = dict(
        room_d=r1((r6.get("room_h") or 0.0) / H) if cfg["lab"] == "vertical" else None,
        midi_inhouse_d=r1(so["utah_midi@vcl"] / H) if "utah_midi@vcl" in so else None,
        cell_d=r1(r6["crucibles"].get("cell_d")) if r6["crucibles"].get("cell_d") is not None else None,
        mxlab_inhouse_d=r1(so["utah_mxlab@vcl"] / H) if "utah_mxlab@vcl" in so else None,
        last_capital_d=r1(max(p[0] for p in pays) / H) if pays else None,
        atom_runs=r6["atom"]["runs_by"])
    # ---- the lab's fixed costs, by phase ($ a week) and in all
    lab = {cat: sp["lab"][cat] for cat in LAB_CATS}
    end_i = len(days) - 1                                    # the last grid point (day 735) holds the horizon's total

    def rate(cum, a, b):
        ia, ib = idx[a], (end_i if b == END else idx[b])
        return (cum[ib] - cum[ia]) / ((b - a) / 7.0)

    capital = np.array(lab["capital_new"]) + np.array(lab["capital_used"])
    running = np.array(lab["facility"]) + np.array(lab["labour"])
    out["lab"] = dict(
        capital_wk=[rate(capital, a, b) for a, b in PHASES],
        facility_wk=[rate(lab["facility"], a, b) for a, b in PHASES],
        labour_wk=[rate(lab["labour"], a, b) for a, b in PHASES],
        running_wk=[rate(running, a, b) for a, b in PHASES],
        total_wk=[rate(capital + running, a, b) for a, b in PHASES],
        totals={cat: sp["totals"]["lab"][cat] for cat in LAB_CATS})
    # ---- design starts: a design's first booking at any station but the HPC (its first step begins); bookings past
    # the horizon
    first, late_n, late_max = {}, defaultdict(int), {}
    for e in ev["events"]:
        if e["station"] == "hpc" or str(e.get("what", "")).startswith("stage"):
            continue
        k = e["campaign"]
        if e["t0_h"] > END * H:
            late_n[k] += 1
            late_max[k] = max(late_max.get(k, 0.0), e["t0_h"] / H)
        d = e.get("design")
        if d is None:
            continue
        t = e["t0_h"]
        if (k, d) not in first or t < first[(k, d)]:
            first[(k, d)] = t
    starts = defaultdict(list)
    for (k, d), t in first.items():
        starts[k].append(t / H)
    for k in CAMPS:
        c = row["campaigns"][k]
        res = {}
        # ---- spending: phases from the weekly report; days from the daily ledger
        cum_own = np.sum([sp["campaigns"][k][cat] for cat in OWN], axis=0)
        cum_stages = np.array(sp["campaigns"][k]["stages"])
        tot = {cat: sp["totals"]["campaigns"][k][cat] for cat in OWN + ("stages",)}
        own_total = sum(tot[cat] for cat in OWN)
        res["own_wk"] = [rate(cum_own, a, b) for a, b in PHASES]
        res["cat_wk"] = {cat: [rate(sp["campaigns"][k][cat], a, b) for a, b in PHASES] for cat in OWN + ("stages",)}
        res["own_total"] = own_total
        res["stages_total"] = tot["stages"]
        res["cat_total"] = {cat: float(tot[cat]) for cat in OWN + ("stages",)}
        res["own_x_ref"] = own_total / REF_USD[k]
        checks["own_vs_rows_direct_max_abs"] = max(checks.get("own_vs_rows_direct_max_abs", 0.0),
                                                   abs(c["per_alloy"]["direct_total_usd"] - own_total))
        x = np.zeros(END + 1)
        for d, cat, u in ev["round6"]["cash_daily"][k]:
            if cat in OWN and d < END:
                x[d] += u
        x[END] = own_total - x[:END].sum()                    # day 730 itself, up to the horizon
        checks["cash_daily_day730_min"] = min(checks.get("cash_daily_day730_min", 0.0), float(x[END]))
        C = np.cumsum(x)
        res["t90_d"] = first_day(C, 0.9 * own_total) if own_total > 0 else None
        res["flat_spend_d"] = flat_day(C)
        res["ref90_d"] = first_day(C, 0.9 * REF_USD[k])
        res["ref100_d"] = first_day(C, REF_USD[k])
        out.setdefault("_C", {})[k] = C
        res["atom_runs"] = int((r6["atom"].get("runs_by") or {}).get(k, 0))
        res["no_spend_longest_d"] = longest_run(x[:END] <= 0.0)
        nz = np.nonzero(x[:END] > 0)[0]
        res["last_spend_d"] = int(nz[-1]) if len(nz) else None
        res["share_year2"] = (C[END] - C[364]) / own_total if own_total > 0 else None
        # ---- targets and the best-alloy curve
        cv = c["curve_new"]
        res["T1_d"], res["T2_d"] = hit(cv, T["T1"][k]), hit(cv, T["T2"][k])
        for tn in ("T1", "T2"):
            s = (c.get("spend_to_target") or {}).get(tn)
            ok = (s is None and res[tn + "_d"] is None) or (s is not None and res[tn + "_d"] is not None
                                                             and abs(s["day"] - res[tn + "_d"]) < 1e-6)
            checks["target_days_match_rows"] = checks.get("target_days_match_rows", True) and ok
        best = cv[-1][2] if cv else None
        res["best_new"] = best
        res["curve_flat_d"] = next((d for d, _u, b in cv if b >= best - CURVE_TOL), None) if cv else None
        last, prev = None, -1.0
        for d, _u, b in cv:
            if b > prev + 1e-12:
                last, prev = d, b
        res["last_gain_d"] = last
        # ---- new designs started, and after the curve goes flat
        s = np.sort(np.array(starts.get(k, []), float))
        res["designs_started"] = int(np.sum(s <= END))
        res["designs_phase"] = [int(np.sum((s >= a) & ((s < b) if b < END else (s <= b)))) for a, b in PHASES]
        res["designs_after_end"] = int(np.sum(s > END))
        f = res["curve_flat_d"]
        if f is not None:
            a = max(0.0, f - 182.0)
            res["designs_after_flat"] = int(np.sum((s > f) & (s <= END)))
            res["designs_wk_before_flat"] = float(np.sum((s > a) & (s <= f)) / max((f - a) / 7.0, 1e-9))
            res["designs_wk_after_flat"] = float(res["designs_after_flat"] / max((END - f) / 7.0, 1e-9)) \
                if END - f >= 7 else None
            fi = int(math.floor(f))
            ai = int(math.floor(a))
            res["own_wk_before_flat"] = float((C[fi] - C[ai]) / max((fi - ai) / 7.0, 1e-9)) if fi > ai else None
            res["own_wk_after_flat"] = float((C[END] - C[fi]) / ((END - fi) / 7.0)) if END - fi >= 7 else None
        else:
            for kk in ("designs_after_flat", "designs_wk_before_flat", "designs_wk_after_flat", "own_wk_before_flat",
                       "own_wk_after_flat"):
                res[kk] = None
        sd = set(int(v) for v in s if v < END)
        res["no_start_longest_d"] = longest_run([d not in sd for d in range(END)])
        res["no_start_longest_after98_d"] = longest_run([d not in sd for d in range(98, END)])
        res["last_start_d"] = r1(float(s[s <= END].max())) if np.any(s <= END) else None
        res["late_bookings"] = int(late_n.get(k, 0))
        res["latest_booking_d"] = r1(late_max.get(k)) if k in late_max else None
        # ---- idle stretches at the pacing stations: the row's causes, split by phase with the daily log
        D = D6[k]
        st_rows = r6["idle"]["stretches"][k]
        idle = {}
        for grp in STATIONS:
            by_phase = [defaultdict(int) for _ in PHASES]
            tot_c = defaultdict(int)
            n_flag, longest = 0, None
            for it in st_rows[grp]:
                cnt = defaultdict(int)
                for d in range(it["start_d"], it["end_d"]):
                    cz = cause6(D.get(str(d)))
                    cnt[cz] += 1
                    by_phase[phase_of(d)][cz] += 1
                    tot_c[cz] += 1
                if dict(cnt) != it["causes"]:
                    checks["idle6_reclassified_mismatch"] = checks.get("idle6_reclassified_mismatch", 0) + 1
                checks["idle6_stretches"] = checks.get("idle6_stretches", 0) + 1
                n_flag += bool(it["flag"])
                if longest is None or it["days"] > longest["days"]:
                    longest = dict(days=it["days"], start_d=it["start_d"], cause=it["cause"])
            idle[grp] = dict(days=sum(tot_c.values()), causes=dict(tot_c), phase=[dict(p) for p in by_phase],
                             stretches=len(st_rows[grp]), flagged=n_flag, longest=longest)
        res["idle"] = idle
        # ---- what the policy proposed, by phase (the daily log)
        prop = []
        for a, b in PHASES:
            dd = [D.get(str(d)) for d in range(a, b if b < END else b + 1)]
            dd = [v for v in dd if v is not None]
            outc = defaultdict(int)
            for v in dd:
                for s_, n_ in v["st"].items():
                    outc[s_] += n_
            prop.append(dict(days=len(dd), asked=sum(1 for v in dd if v["asked"]),
                             nothing=sum(1 for v in dd if v["asked"] and not v["proposed"]),
                             not_asked=sum(1 for v in dd if not v["asked"]),
                             proposed=sum(v["proposed"] for v in dd), outcomes=dict(outc),
                             held_days=sum(1 for v in dd if v["held"] > 0)))
        res["proposals"] = prop
        res["policy_counts"] = dict(c.get("policy_counts") or {})
        # ---- stock and people
        stk = r6["stock"][k]
        res["stock"] = dict(charges=stk["n_charges"], short_frac=stk["charges_short_frac"],
                            wait_mean_d=stk["wait_mean_d"], wait_p90_d=stk["wait_p90_d"],
                            bought_usd=stk["bought_usd"], left_usd=stk["left_usd"])
        held = (r6["decisions"].get("held") or {}).get(k) or {}
        res["decisions"] = dict(mode=r6["decisions"]["modes"].get(k),
                                held={cls: dict(n=v["n"], median_days=v["median_days"]) for cls, v in held.items()})
        res["n_lots"], res["n_builds"], res["n_new_alloys"] = c["n_lots"], c["n_builds"], c["n_new_alloys"]
        out["camps"][k] = res
    Cl = out.pop("_C")
    both = Cl["flaime_al"] + Cl["onr_cu"]
    ref = sum(REF_USD.values())
    out["lab"]["own_ref90_d"] = first_day(both, 0.9 * ref)
    out["lab"]["own_ref100_d"] = first_day(both, ref)
    out["lab"]["own_total"] = float(both[END])
    return out


# ------------------------------------------------------------------------------------------------- round 5
def run5(row, ev, T, checks) -> dict:
    cfg = row["cfg"]
    out = dict(seed=cfg["seed"], camps={})
    both = np.zeros(END + 1)
    for k in CAMPS:
        c = row["campaigns"][k]
        B = c["budget"]
        D = ev["round5"]["daily"][k]
        res = {}
        spent_at = []
        last = 0.0
        for d in range(END + 1):
            v = D.get(str(d))
            last = (B - v["budget_left"]) if v is not None else last
            spent_at.append(last)
        res["day90"] = next((d for d in range(END + 1) if spent_at[d] >= 0.9 * B - 1e-9), None)
        res["day100"] = next((d for d in range(END + 1) if D.get(str(d)) is not None
                              and D[str(d)]["budget_left"] < 500.0), None)
        res["left_end"] = B - c["spent"]
        res["spent_frac_end"] = c["spent"] / B
        C = np.array(spent_at, float)
        C[END] = c["spent"]
        both += C
        res["flat_spend_d"] = flat_day(np.maximum.accumulate(C))
        cv = c["curve_new"]
        res["T1_d"], res["T2_d"] = hit(cv, T["T1"][k]), hit(cv, T["T2"][k])
        res["best_new"] = cv[-1][2] if cv else None
        st_rows = row["r5"]["idle"]["stretches"][k]
        idle = {}
        d90 = res["day90"]
        for grp in STATIONS:
            tot_c, before, after = defaultdict(int), defaultdict(int), defaultdict(int)
            for it in st_rows[grp]:
                cnt = defaultdict(int)
                for d in range(it["start_d"], it["end_d"]):
                    cz = cause5(D.get(str(d)))
                    cnt[cz] += 1
                    tot_c[cz] += 1
                    (after if (d90 is not None and d >= d90) else before)[cz] += 1
                if dict(cnt) != it["causes"]:
                    checks["idle5_reclassified_mismatch"] = checks.get("idle5_reclassified_mismatch", 0) + 1
                checks["idle5_stretches"] = checks.get("idle5_stretches", 0) + 1
            idle[grp] = dict(days=sum(tot_c.values()), causes=dict(tot_c), before90=dict(before), after90=dict(after),
                             days_after90=(END + 1 - d90) if d90 is not None else 0)
        res["idle"] = idle
        out["camps"][k] = res
    Bt = sum(row["campaigns"][k]["budget"] for k in CAMPS)
    out["both"] = dict(day90=next((d for d in range(END + 1) if both[d] >= 0.9 * Bt - 1e-9), None),
                       left_end=float(Bt - both[END]))
    return out


# ------------------------------------------------------------------------------------------------- aggregation
def gkey(lab, pol, stock):
    return f"{lab}/{pol}/{stock}"


def agg6(runs: list) -> dict:
    """Medians and IQRs over a group's seeds."""
    A = dict(n_seeds=len(runs), camps={}, lab={}, milestones={})
    for f in ("room_d", "midi_inhouse_d", "cell_d", "mxlab_inhouse_d", "last_capital_d"):
        vals = [r["milestones"][f] for r in runs]
        A["milestones"][f] = stats(vals) if any(v is not None for v in vals) else None
    for f in ("capital_wk", "facility_wk", "labour_wk", "running_wk", "total_wk"):
        A["lab"][f] = [stats([r["lab"][f][i] for r in runs], 0) for i in range(len(PHASES))]
    A["lab"]["totals"] = {cat: stats([r["lab"]["totals"][cat] for r in runs], 0) for cat in LAB_CATS}
    A["lab"]["own_ref90_d"] = stats_days([r["lab"]["own_ref90_d"] for r in runs])
    A["lab"]["own_ref100_d"] = stats_days([r["lab"]["own_ref100_d"] for r in runs])
    A["lab"]["own_total"] = stats([r["lab"]["own_total"] for r in runs], 0)
    for k in CAMPS:
        R = [r["camps"][k] for r in runs]
        a = {}
        a["own_wk"] = [stats([x["own_wk"][i] for x in R], 0) for i in range(len(PHASES))]
        a["cat_wk"] = {cat: [stats([x["cat_wk"][cat][i] for x in R], 0) for i in range(len(PHASES))]
                       for cat in OWN + ("stages",)}
        for f in ("own_total", "stages_total"):
            a[f] = stats([x[f] for x in R], 0)
        a["own_x_ref"] = stats([x["own_x_ref"] for x in R], 2)
        a["share_year2"] = stats([x["share_year2"] for x in R], 3)
        for f in ("t90_d", "flat_spend_d", "ref90_d", "ref100_d", "T1_d", "T2_d", "curve_flat_d", "last_gain_d"):
            a[f] = stats_days([x[f] for x in R])
        a["best_new"] = stats([x["best_new"] for x in R], 3)
        for f in ("designs_started", "designs_after_end", "designs_after_flat", "no_start_longest_d",
                  "no_start_longest_after98_d", "no_spend_longest_d", "late_bookings"):
            a[f] = stats([x[f] for x in R], 0)
        for f in ("designs_wk_before_flat", "designs_wk_after_flat"):
            a[f] = stats([x[f] for x in R], 2)
        for f in ("own_wk_before_flat", "own_wk_after_flat"):
            a[f] = stats([x[f] for x in R], 0)
        a["designs_phase"] = [stats([x["designs_phase"][i] for x in R], 0) for i in range(len(PHASES))]
        a["last_start_d"] = stats([x["last_start_d"] for x in R], 0)
        a["last_spend_d"] = stats([x["last_spend_d"] for x in R], 0)
        a["latest_booking_d"] = stats([x["latest_booking_d"] for x in R], 0)
        a["latest_booking_max_d"] = r1(max((x["latest_booking_d"] or 0.0) for x in R), 0)
        a["seeds_starting_last8w"] = sum(1 for x in R if x["last_start_d"] is not None and x["last_start_d"] >= END - 56)
        a["seeds_spending_last8w"] = sum(1 for x in R if x["last_spend_d"] is not None and x["last_spend_d"] >= END - 56)
        a["seeds_spend_flat"] = sum(1 for x in R if x["flat_spend_d"] is not None)
        # idle: mean days a seed by cause (as round 5's notes give them), and the median of the total; by phase
        idle = {}
        for grp in STATIONS:
            causes = sorted({cz for x in R for cz in x["idle"][grp]["causes"]}, key=lambda c_: CAUSES6.index(c_))
            idle[grp] = dict(
                days=stats([x["idle"][grp]["days"] for x in R], 0),
                mean_by_cause={cz: r1(np.mean([x["idle"][grp]["causes"].get(cz, 0) for x in R])) for cz in causes},
                phase_mean_by_cause=[{cz: r1(np.mean([x["idle"][grp]["phase"][i].get(cz, 0) for x in R]))
                                      for cz in causes if any(x["idle"][grp]["phase"][i].get(cz, 0) for x in R)}
                                     for i in range(len(PHASES))],
                stretches=int(sum(x["idle"][grp]["stretches"] for x in R)),
                flagged=int(sum(x["idle"][grp]["flagged"] for x in R)),
                seeds_flagged=int(sum(1 for x in R if x["idle"][grp]["flagged"])),
                longest=max((x["idle"][grp]["longest"] for x in R if x["idle"][grp]["longest"]),
                            key=lambda L: (L["days"], -L["start_d"]), default=None))
        a["idle"] = idle
        # proposals, by phase: days asked and proposing nothing, and the outcomes' shares (all seeds pooled)
        props = []
        for i in range(len(PHASES)):
            P = [x["proposals"][i] for x in R]
            outc = defaultdict(int)
            for p in P:
                for s_, n_ in p["outcomes"].items():
                    outc[s_] += n_
            tot_o = sum(outc.values())
            props.append(dict(days=int(sum(p["days"] for p in P)), asked=int(sum(p["asked"] for p in P)),
                              nothing=int(sum(p["nothing"] for p in P)),
                              not_asked=int(sum(p["not_asked"] for p in P)),
                              held_days=int(sum(p["held_days"] for p in P)),
                              proposed_per_day=r1(sum(p["proposed"] for p in P) / max(sum(p["days"] for p in P), 1)),
                              outcomes=dict(sorted(outc.items())),
                              share={s_: round(n_ / tot_o, 4) for s_, n_ in sorted(outc.items())} if tot_o else {}))
        a["proposals"] = props
        a["nothing_days_total"] = int(sum(p["nothing"] for p in props))
        a["nothing_days_max_seed"] = int(max(sum(p["nothing"] for p in x["proposals"]) for x in R))
        keys = sorted({kk for x in R for kk in x["policy_counts"]})
        a["policy_counts"] = {kk: dict(stats([x["policy_counts"].get(kk, 0) for x in R], 0),
                                       total=int(sum(x["policy_counts"].get(kk, 0) for x in R))) for kk in keys}
        a["stock"] = {f: stats([x["stock"][f] for x in R], 2 if f == "short_frac" else 1)
                      for f in ("charges", "short_frac", "wait_mean_d", "wait_p90_d", "bought_usd", "left_usd")}
        modes = sorted({x["decisions"]["mode"] for x in R if x["decisions"]["mode"]})
        held = {}
        for cls in ("review", "meeting"):
            v = [x["decisions"]["held"].get(cls) for x in R]
            if any(v):
                held[cls] = dict(n=stats([(y or {}).get("n", 0) for y in v], 0),
                                 median_days=stats([y["median_days"] for y in v if y], 2))
        a["decisions"] = dict(modes=modes, held=held)
        for f in ("n_lots", "n_builds", "n_new_alloys", "atom_runs"):
            a[f] = stats([x[f] for x in R], 0)
        A["camps"][k] = a
    return A


def agg5(runs: list) -> dict:
    A = dict(n_seeds=len(runs), camps={},
             both=dict(day90=stats_days([r["both"]["day90"] for r in runs]),
                       left_end=stats([r["both"]["left_end"] for r in runs], 0)))
    for k in CAMPS:
        R = [r["camps"][k] for r in runs]
        a = {}
        for f in ("day90", "day100", "flat_spend_d", "T1_d", "T2_d"):
            a[f] = stats_days([x[f] for x in R])
        a["left_end"] = stats([x["left_end"] for x in R], 0)
        a["left_end_max"] = r1(max(x["left_end"] for x in R), 0)
        a["spent_frac_end"] = stats([x["spent_frac_end"] for x in R], 3)
        a["best_new"] = stats([x["best_new"] for x in R], 3)
        a["seeds_T2_before_day90"] = sum(1 for x in R if x["T2_d"] is not None and x["day90"] is not None
                                         and x["T2_d"] <= x["day90"])
        a["seeds_T2_after_day90"] = sum(1 for x in R if x["T2_d"] is not None and x["day90"] is not None
                                        and x["T2_d"] > x["day90"])
        idle = {}
        for grp in STATIONS:
            causes = sorted({cz for x in R for cz in x["idle"][grp]["causes"]}, key=lambda c_: CAUSES5.index(c_))
            aft = [x["idle"][grp]["after90"] for x in R]
            n_aft = sum(sum(v.values()) for v in aft)
            money_aft = sum(v.get("money", 0) + v.get("spending plan", 0) for v in aft)
            idle[grp] = dict(
                days=stats([x["idle"][grp]["days"] for x in R], 0),
                mean_by_cause={cz: r1(np.mean([x["idle"][grp]["causes"].get(cz, 0) for x in R])) for cz in causes},
                mean_after90_by_cause={cz: r1(np.mean([x["idle"][grp]["after90"].get(cz, 0) for x in R]))
                                       for cz in causes if any(x["idle"][grp]["after90"].get(cz, 0) for x in R)},
                mean_days_after90=r1(np.mean([x["idle"][grp]["days_after90"] for x in R])),
                money_share_after90=round(money_aft / n_aft, 3) if n_aft else None,
                idle_share_after90=round(n_aft / max(sum(x["idle"][grp]["days_after90"] for x in R), 1), 3))
        a["idle"] = idle
        A["camps"][k] = a
    return A


# ------------------------------------------------------------------------------------------------- main
def main():
    T = targets()
    checks = {}
    # ---- round 6
    rows6, files6 = load_rows6()
    groups6 = defaultdict(list)
    trees = set()
    dirty = 0
    sha_ok = sha_n = 0
    for row in rows6:
        c = row["cfg"]
        ev, sha = load_xz_json(VL / row["events_file"], want_sha=True)
        sha_n += 1
        sha_ok += sha == row.get("events_sha256")
        trees.add(row["code"]["twin_tree"])
        dirty += bool(row["code"].get("twin_dirty"))
        groups6[gkey(c["lab"], c["policy"], c["stock"])].append(run6(row, ev, T, checks))
        del ev
    checks["rows6"] = len(rows6)
    checks["row_files6"] = files6
    checks["events6_sha256_ok"] = f"{sha_ok}/{sha_n}"
    checks["twin_trees6"] = sorted(trees)
    checks["twin_dirty_rows6"] = dirty
    checks["seeds_per_group6"] = {g: sorted(r["seed"] for r in v) == list(range(16)) for g, v in groups6.items()}
    # ---- round 5
    rows5 = []
    files5 = []
    for name in ("arms", "net", "net_more"):
        p = VL / "out" / "twin5" / "runs" / f"{name}.jsonl.xz"
        files5.append(str(p.relative_to(VL)))
        rows5 += [r for r in load_jsonl(p) if r["cfg"]["plan"] in ("parallel", "external")
                  and not (r["cfg"]["lab"] == "vertical" and r["cfg"]["plan"] == "external")]
    groups5 = defaultdict(list)
    for row in rows5:
        c = row["cfg"]
        ev = load_xz_json(VL / row["events_file"])
        groups5[gkey(c["lab"], c["policy"], c["stock"])].append(run5(row, ev, T, checks))
        del ev
    checks["rows5"] = len(rows5)
    checks["row_files5"] = files5
    checks["seeds_per_group5"] = {g: sorted(r["seed"] for r in v) == list(range(16)) for g, v in groups5.items()}
    G6 = {g: agg6(v) for g, v in sorted(groups6.items())}
    G5 = {g: agg5(v) for g, v in sorted(groups5.items())}
    data = dict(targets=T, phases=[list(p) for p in PHASES], reference_usd=REF_USD, checks=checks,
                round6=G6, round5=G5,
                runs6={g: v for g, v in sorted(groups6.items())}, runs5={g: v for g, v in sorted(groups5.items())})
    return data


# ------------------------------------------------------------------------------------------------- the report
TIER1 = "tier 1 (round 6 before the Dec 4 notes)"
CAUSE_SHORT = {"capacity": "busy stations, people or crucibles", "WIP limit": "the WIP limit",
               "sign-off": "people's sign-offs", "decision time": "results waiting for people",
               "policy waiting (results in flight)": "results still in flight", "policy waiting": "the policy",
               "not asked (before start)": "not started", "money": "money",
               "spending plan": "money held for partners' slots"}


def arms(lab):
    return [gkey(lab, p_, s_) for p_ in POLS for s_ in STOCKS]


def glabel(g):
    lab, pol, st = g.split("/")
    return f"{LNAME[lab]}, {PSHORT[pol]}, {SNAME[st]}"


def rr(G, lab, get, fmt):
    """Range over a lab's six arms (3 policies x 2 stock rules) of a per-arm number (usually a median of 16 seeds)."""
    return frange([get(G[g]) for g in arms(lab) if g in G], fmt)


def fwk(x):
    return fusd(x)


def f0(x):
    return f"{x:.0f}"


def fdn(x):
    return fd(x)


def rdays(G, lab, get):
    """Range of a day over the arms; '>730' for an arm whose median seed never got there."""
    v = [get(G[g]) for g in arms(lab) if g in G]
    lo_none = any(x is None for x in v)
    w = [x for x in v if x is not None]
    if not w:
        return ">730"
    txt = frange(w, f0)
    return txt + (" or >730" if lo_none else "")


def phase_causes(G, lab, i, camps=CAMPS, stations=STATIONS):
    """Each cause's share (%) of the idle days at the pacing stations in phase i (both campaigns, both stations);
    range over the six arms; largest first."""
    per = defaultdict(list)
    for g in arms(lab):
        tot = defaultdict(float)
        for k in camps:
            for st in stations:
                for cz, v in G[g]["camps"][k]["idle"][st]["phase_mean_by_cause"][i].items():
                    tot[cz] += v
        n = sum(tot.values())
        for cz in CAUSES6:
            per[cz].append(100.0 * tot.get(cz, 0.0) / n if n else 0.0)
    order = sorted((cz for cz in per if max(per[cz]) >= 1.0), key=lambda cz: (-sum(per[cz]), CAUSES6.index(cz)))
    return [(cz, min(per[cz]), max(per[cz])) for cz in order]


def causes_txt(lst, n=3):
    out = []
    for cz, lo, hi in lst[:n]:
        a, b = f"{lo:.0f}", f"{hi:.0f}"
        out.append(f"{CAUSE_SHORT[cz]} ({a if a == b else a + '-' + b}% of idle days)")
    if not out:
        return "nothing"
    return out[0] if len(out) == 1 else ", ".join(out[:-1]) + " and " + out[-1]


def statements(G6, G5, checks):
    S = {}
    m = lambda f: (lambda a: a["milestones"][f]["med"] if a["milestones"][f] else None)
    labwk = lambda f, i: (lambda a: a["lab"][f][i]["med"])
    own = lambda k, i: (lambda a: a["camps"][k]["own_wk"][i]["med"])
    fixed = lambda i: (lambda a: a["lab"]["running_wk"][i]["med"])
    T2 = lambda k: (lambda a: a["camps"][k]["T2_d"]["med"])
    T2n = lambda k: (lambda a: a["camps"][k]["T2_d"]["reached"])
    flat = lambda k: (lambda a: a["camps"][k]["curve_flat_d"]["med"])
    dwa = lambda k: (lambda a: a["camps"][k]["designs_wk_after_flat"]["med"])
    dwb = lambda k: (lambda a: a["camps"][k]["designs_wk_before_flat"]["med"])
    f1 = lambda x: f"{x:.1f}"
    al, cu = "flaime_al", "onr_cu"
    v = "vertical"
    S["automated"] = [
        dict(phase=PLABEL[0], text=(
            f"Building. The lab pays {rr(G6, v, labwk('capital_wk', 0), fwk)} a week for the building and robots. "
            f"Its campaigns spend only {rr(G6, v, own(al, 0), fwk)} (aluminium) and {rr(G6, v, own(cu, 0), fwk)} "
            f"(copper) a week of their own money. They wait on {causes_txt(phase_causes(G6, v, 0), 2)}.")),
        dict(phase=PLABEL[1], text=(
            f"Installing. Capital still runs at {rr(G6, v, labwk('capital_wk', 1), fwk)} a week; the in-house "
            f"printer arrives on day {rdays(G6, v, m('midi_inhouse_d'))} and the last capital payment is on day "
            f"{rdays(G6, v, m('last_capital_d'))}. The campaigns still spend little: "
            f"{rr(G6, v, own(al, 1), fwk)} and {rr(G6, v, own(cu, 1), fwk)} a week.")),
        dict(phase=PLABEL[2], text=(
            f"In house. The robot cell runs around the clock from day {rdays(G6, v, m('cell_d'))}. Fixed costs drop "
            f"to {rr(G6, v, fixed(2), fwk)} a week and the campaigns' own spending jumps to "
            f"{rr(G6, v, own(al, 2), fwk)} (aluminium) and {rr(G6, v, own(cu, 2), fwk)} (copper) a week. "
            f"It reaches the higher target by day {rdays(G6, v, T2(al))} (aluminium) and {rdays(G6, v, T2(cu))} "
            f"(copper).")),
        dict(phase=PLABEL[3], text=(
            f"Year 2: it never stops. Its best-alloy curves go flat around day {rdays(G6, v, flat(al))} "
            f"(aluminium) and {rdays(G6, v, flat(cu))} (copper), but it keeps starting new designs "
            f"({rr(G6, v, dwa(al), f1)} a week in aluminium, {rr(G6, v, dwa(cu), f1)} in copper) and keeps spending "
            f"{rr(G6, v, own(al, 3), fwk)} and {rr(G6, v, own(cu, 3), fwk)} a week. It waits only on "
            f"{causes_txt(phase_causes(G6, v, 3), 3)}, never on money.")),
    ]
    c = "conventional"
    cufab = lambda a: a["camps"][cu]["idle"]["fab"]["days"]["med"]
    S["conventional"] = [
        dict(phase=PLABEL[0], text=(
            f"No building to pay for: its fixed costs are {rr(G6, c, labwk('total_wk', 0), fwk)} a week. "
            f"Its campaigns spend {rr(G6, c, own(al, 0), fwk)} (aluminium) and {rr(G6, c, own(cu, 0), fwk)} "
            f"(copper) a week. They wait on {causes_txt(phase_causes(G6, c, 0), 2)}.")),
        dict(phase=PLABEL[1], text=(
            f"People and partners set the pace. Spending stays low: {rr(G6, c, own(al, 1), fwk)} and "
            f"{rr(G6, c, own(cu, 1), fwk)} a week. Its stations wait on {causes_txt(phase_causes(G6, c, 1), 2)}.")),
        dict(phase=PLABEL[2], text=(
            f"Still paced by people and partners: {rr(G6, c, own(al, 2), fwk)} and {rr(G6, c, own(cu, 2), fwk)} "
            f"a week. Copper's first fabrication step (partners' deposition sessions) goes without a start on "
            f"{rr(G6, c, cufab, f0)} of the 730 days, almost all waiting for a free session.")),
        dict(phase=PLABEL[3], text=(
            f"Year 2: it keeps spending because it is not finished. It reaches the higher target in only "
            f"{rr(G6, c, T2n(al), f0)} (aluminium) and {rr(G6, c, T2n(cu), f0)} (copper) of 16 seeds, and spends "
            f"{rr(G6, c, own(al, 3), fwk)} and {rr(G6, c, own(cu, 3), fwk)} a week. It never stops; it waits on "
            f"{causes_txt(phase_causes(G6, c, 3), 3)}.")),
    ]
    # does either lab stop?
    nothing = sum(G6[g]["camps"][k]["nothing_days_total"] for g in G6 for k in CAMPS)
    camp_days = sum(sum(p["days"] for p in G6[g]["camps"][k]["proposals"]) for g in G6 for k in CAMPS)
    spend8 = sum(G6[g]["camps"][k]["seeds_spending_last8w"] for g in G6 for k in CAMPS)
    nruns = sum(G6[g]["n_seeds"] for g in G6)
    start8 = {lab: sum(G6[g]["camps"][k]["seeds_starting_last8w"] for g in arms(lab) for k in CAMPS) for lab in LABS}
    nl = {lab: sum(G6[g]["n_seeds"] for g in arms(lab)) * len(CAMPS) for lab in LABS}
    S["stops"] = (
        f"Neither lab stops in {TIER1}. No idle day at a pacing station in {nruns} runs is for money. The policies "
        f"proposed nothing on {nothing} of {camp_days:,} campaign-days. Campaigns still spend in the last 8 weeks in "
        f"{spend8} of {nruns * len(CAMPS)} campaign runs, and still start new designs there in "
        f"{start8['vertical']} of {nl['vertical']} (automated) and {start8['conventional']} of {nl['conventional']} "
        f"(conventional).")
    # round 5
    d90 = lambda a: a["both"]["day90"]["med"]
    left = lambda a: a["both"]["left_end"]["med"]
    msh = []
    for g in arms(v):
        for k in CAMPS:
            for st in STATIONS:
                x = G5[g]["camps"][k]["idle"][st]["money_share_after90"]
                if x is not None:
                    msh.append(x)
    al_t2_fast = [G5[gkey(v, "fast", s_)]["camps"][al]["T2_d"]["reached"] for s_ in STOCKS]
    G5c_fast = {s_: G5[gkey(c, "fast", s_)]["both"]["day90"] for s_ in STOCKS}
    copt = [G5[gkey(c, p_, s_)] for p_ in ("bofn3", "pkgfn3") for s_ in STOCKS]
    S["round5"] = (
        f"In round 5 the automated lab ran out of money; it had not met its aims under budget. It had spent 90% of "
        f"its two campaigns' money by day {rdays(G5, v, d90)} (medians of the six arms, 16 seeds each), and after "
        f"that {min(msh) * 100:.0f}-{max(msh) * 100:.0f}% of its idle days at the pacing stations were waits for money. "
        f"With the heuristic it reached the higher aluminium target in only {min(al_t2_fast)}-{max(al_t2_fast)} of "
        f"16 seeds. The conventional lab was still spending because it spends slowly: with the heuristic and funnel "
        f"it reached 90% by day {frange([G5c_fast[s_]['med'] for s_ in STOCKS], f0)} "
        f"(in {' and '.join(str(G5c_fast[s_]['reached']) for s_ in STOCKS)} of 16 seeds, stocked and lean); with BOFN and pKGFN "
        f"it reached 90% in {sum(a['both']['day90']['reached'] for a in copt)} of {sum(a['n_seeds'] for a in copt)} "
        f"runs and ended with {frange([left(a) for a in copt], fusd)} left (medians).")
    return S


def trim6(r):
    """A run's numbers for why6.json (the scalars and idle totals; not the daily detail)."""
    out = dict(seed=r["seed"], milestones=r["milestones"],
               lab={k: v for k, v in r["lab"].items()}, camps={})
    for k, x in r["camps"].items():
        y = {f: x[f] for f in x if f not in ("idle", "proposals", "decisions")}
        y["idle"] = {st: dict(days=x["idle"][st]["days"], causes=x["idle"][st]["causes"],
                              longest=x["idle"][st]["longest"]) for st in STATIONS}
        y["nothing_days"] = int(sum(p["nothing"] for p in x["proposals"]))
        out["camps"][k] = y
    return out


def table(head, rows):
    L = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    L += ["| " + " | ".join(str(c_) for c_ in r) + " |" for r in rows]
    return "\n".join(L)


def write_md(data, S):
    G6, G5, C = data["round6"], data["round5"], data["checks"]
    T = data["targets"]
    L = []
    A = L.append
    A("# Why each lab stops, waits or keeps spending")
    A("")
    A(f"Written by `out/twin6/checks/why6.py` from committed outputs only: {TIER1}, {C['rows6']} runs "
      f"(2 labs x 3 policies x 2 stock rules x 16 seeds, money unlimited), and round 5, {C['rows5']} runs "
      f"(money limited), for contrast. Everything is simulated. Numbers are medians over 16 seeds, with the "
      f"interquartile range in brackets; a range like \"$6.1k-13.9k\" in the statements runs over the six arms of "
      f"a lab (3 policies x 2 stock rules). The automated lab is `lab=vertical, plan=parallel`; the conventional lab "
      f"is `lab=conventional, plan=external`. Targets: T1 Al {T['T1']['flaime_al']:.4f}, Cu {T['T1']['onr_cu']:.4f}; "
      f"T2 (\"the higher target\") Al {T['T2']['flaime_al']:.4f}, Cu {T['T2']['onr_cu']:.4f}.")
    A("")
    A("## 1. Plain statements (for the video)")
    A("")
    for lab in ("automated", "conventional"):
        A(f"**The {lab} lab**")
        A("")
        for x in S[lab]:
            A(f"- *{x['phase']}.* {x['text']}")
        A("")
    A(f"**Does either lab stop?** {S['stops']}")
    A("")
    A(f"**Round 5, settled.** {S['round5']}")
    A("")
    # round 5
    A("## 2. Round 5 (money limited): when the money ran out")
    A("")
    A("Day each campaign had spent 90% of its budget, and the day it had less than $500 left "
      f"(reference budgets {fusd(REF_USD['flaime_al'])} aluminium, {fusd(REF_USD['onr_cu'])} copper). "
      "\"Money share\" is the share of idle days at the pacing stations after the 90% day that were waits for money "
      "(including money held back for the partners' standing slots).")
    A("")
    rows = []
    for g, a in G5.items():
        rows.append([glabel(g), "both", fstat_days(a["both"]["day90"]), "", fstat_usd(a["both"]["left_end"]), "", "", ""])
        for k in CAMPS:
            x = a["camps"][k]
            ms = [x["idle"][st]["money_share_after90"] for st in STATIONS]
            rows.append(["", CNAME[k], fstat_days(x["day90"]), fstat_days(x["day100"]), fstat_usd(x["left_end"]),
                         fstat_days(x["T2_d"]),
                         f"{x['seeds_T2_before_day90']}/{x['seeds_T2_after_day90']}",
                         " / ".join("-" if m_ is None else f"{m_ * 100:.0f}%" for m_ in ms)])
    A(table(["arm", "campaign", "90% spent (day)", "<$500 left (day)", "left at day 730", "T2 (day)",
             "T2 before/after 90% (seeds)", "money share after 90%: atomizer / fab"], rows))
    A("")
    # round 6 spending
    A(f"## 3. {TIER1[0].upper() + TIER1[1:]}: spending over time")
    A("")
    A("A campaign's own money is stock, consumables, partners and services (scale-up stages are a line of their "
      "own, not included). Dollars a week by phase; total over two years; times the round-5 budget; the day it "
      f"passes its round-5 budget; and the day its spending flattens (from then to day 730 it runs below "
      f"{FLAT_FRAC:.0%} of its two-year pace, with at least {FLAT_LEFT_D} days left), with the number of seeds "
      "where it does.")
    A("")
    rows = []
    for g, a in G6.items():
        for k in CAMPS:
            x = a["camps"][k]
            rows.append([glabel(g), CNAME[k]] + [fstat_usd(s_) for s_ in x["own_wk"]] +
                        [fstat_usd(x["own_total"]), fstat(x["own_x_ref"], 1, "x"), fstat_days(x["ref100_d"]),
                         fstat_days(x["t90_d"]), f"{fstat_days(x['flat_spend_d'])}"])
    A(table(["arm", "campaign"] + [f"$/wk {p_}" for p_ in PLABEL] +
            ["two-year total", "x budget", "passes budget (day)", "90% of own total (day)", "flattens (day)"], rows))
    A("")
    A("The lab's fixed costs, dollars a week by phase (capital: building, robots, used equipment; running: facility "
      "and labour), and the milestones (median day).")
    A("")
    rows = []
    for g, a in G6.items():
        ms = a["milestones"]
        rows.append([glabel(g)] + [f"{fusd(a['lab']['capital_wk'][i]['med'])} + {fusd(a['lab']['running_wk'][i]['med'])}"
                                   for i in range(len(PHASES))] +
                    [" / ".join(fd(ms[f]["med"]) if ms[f] else "-" for f in
                                ("room_d", "midi_inhouse_d", "last_capital_d", "cell_d", "mxlab_inhouse_d"))])
    A(table(["arm"] + [f"capital + running {p_}" for p_ in PLABEL] +
            ["room / in-house MIDI / last capital / robot cell / in-house MX-Lab (day)"], rows))
    A("")
    # idle
    A("## 4. Why the pacing stations sit idle")
    A("")
    A("Days in stretches of 7 or more days with no start at the station (the atomizer; the first fabrication step: "
      "printing for aluminium, small deposits for copper), each day put down to its cause from the daily log. Mean "
      "days a seed by cause; total days as a median (IQR). Money is never a cause in round 6.")
    A("")
    rows = []
    for g, a in G6.items():
        for k in CAMPS:
            for st in STATIONS:
                x = a["camps"][k]["idle"][st]
                rows.append([glabel(g), CNAME[k], SNAME_ST[st], fstat(x["days"]),
                             "; ".join(f"{cz} {v_:.0f}" for cz, v_ in x["mean_by_cause"].items() if v_ >= 0.5) or "-"])
    A(table(["arm", "campaign", "station", "idle days", "mean days by cause"], rows))
    A("")
    A("Causes: " + "; ".join(f"*{cz}*: {CAUSE_PLAIN[cz]}" for cz in CAUSES6) + ".")
    A("")
    # proposals
    A("## 5. Does the policy ever find nothing worth doing?")
    A("")
    A("Campaign-days the policy was asked and proposed nothing (all 16 seeds pooled), actions proposed a day in year "
      "2, the share of those that started, and the policy's own counters (totals over 16 seeds). The heuristic and "
      "the funnel keep no counters.")
    A("")
    rows = []
    for g, a in G6.items():
        for k in CAMPS:
            x = a["camps"][k]
            p4 = x["proposals"][3]
            pc = x["policy_counts"]
            rows.append([glabel(g), CNAME[k], f"{x['nothing_days_total']} of {sum(p_['days'] for p_ in x['proposals'])}",
                         f"{p4['proposed_per_day']:,.0f}", f"{p4['share'].get('ok', 0) * 100:.1f}%",
                         "; ".join(f"{kk} {vv['total']}" for kk, vv in pc.items() if vv["total"]) or "-"])
    A(table(["arm", "campaign", "days proposing nothing", "proposed a day, year 2", "started", "policy counters"],
            rows))
    A("")
    # targets and after-flat
    A("## 6. Targets, and what happens after the curve goes flat")
    A("")
    A(f"The curve is \"flat\" from the first day it is within {CURVE_TOL} of its two-year best. A design starts at its "
      "first booking at any station other than the HPC. Designs a week and own dollars a week are for the 26 weeks "
      "before the flat day and for the rest of the two years after it.")
    A("")
    rows = []
    for g, a in G6.items():
        for k in CAMPS:
            x = a["camps"][k]
            rows.append([glabel(g), CNAME[k], fstat_days(x["T1_d"]), fstat_days(x["T2_d"]), fstat(x["best_new"], 3),
                         fstat_days(x["curve_flat_d"]),
                         f"{fstat(x['designs_wk_before_flat'], 1)} / {fstat(x['designs_wk_after_flat'], 1)}",
                         f"{fstat_usd(x['own_wk_before_flat'])} / {fstat_usd(x['own_wk_after_flat'])}",
                         fstat(x["designs_started"]), f"{x['seeds_starting_last8w']}/{a['n_seeds']}",
                         fstat(x["no_start_longest_after98_d"])])
    A(table(["arm", "campaign", "T1 (day)", "T2 (day)", "best new alloy", "curve flat (day)",
             "designs/wk before / after flat", "own $/wk before / after flat", "designs started",
             "seeds starting in last 8 weeks", "longest gap without a new design after day 98 (days)"], rows))
    A("")
    # stock and decisions
    A("## 7. Stock and people's decisions")
    A("")
    rows = []
    for g, a in G6.items():
        for k in CAMPS:
            x = a["camps"][k]["stock"]
            rows.append([glabel(g), CNAME[k], fstat(x["charges"]), f"{fstat(x['short_frac'], 2)}",
                         fstat(x["wait_mean_d"], 1), fstat_usd(x["bought_usd"]), fstat_usd(x["left_usd"])])
    A(table(["arm", "campaign", "stock draws", "share that waited", "mean wait (days)", "bought", "left at day 730"],
            rows))
    A("")
    # surprises
    A("## 8. Things that look odd")
    A("")
    for line in data["odd"]:
        A(f"- {line}")
    A("")
    A("## 9. Checks")
    A("")
    for k_, v_ in sorted(C.items()):
        if isinstance(v_, dict) and all(isinstance(z, bool) for z in v_.values()):
            v_ = f"{sum(v_.values())}/{len(v_)} groups true"
        A(f"- `{k_}`: {v_}")
    A("")
    return "\n".join(L)


def odd(data):
    """Things worth a second look, from the runs themselves."""
    out = []
    late = []
    big = []
    for g, runs in data["runs6"].items():
        for r in runs:
            for k in CAMPS:
                x = r["camps"][k]
                if x["late_bookings"]:
                    late.append((g, r["seed"], k, x["late_bookings"], x["latest_booking_d"]))
                if x["cat_total"]["partners_services"] > 1e6:
                    big.append((x["cat_total"]["partners_services"], g, r["seed"], k, x["own_total"]))
    nr = sum(len(v) for v in data["runs6"].values())
    if late:
        mx = max(late, key=lambda t: t[4])
        out.append(f"Bookings past the horizon: {len(late)} campaign runs of {nr * 2} book steps that start after "
                   f"day 730 ({sum(t[3] for t in late):,} bookings in all); the latest starts on day {mx[4]:,.0f} "
                   f"({glabel(mx[0])}, seed {mx[1]}, {CNAME[mx[2]]}). Their cost is charged when the step is decided, "
                   f"inside the two years, at the partner's price for the booking date.")
    for amt, g, sd, k, tot in sorted(big, reverse=True)[:5]:
        out.append(f"{glabel(g)}, seed {sd}, {CNAME[k]}: {fusd(amt)} on partners and services "
                   f"({fusd(tot)} own money in all).")
    return out


if __name__ == "__main__":
    data = main()
    data["odd"] = odd(data)
    S = statements(data["round6"], data["round5"], data["checks"])
    md = write_md(data, S)
    js = dict(what=f"Why each lab stops, waits or keeps spending: {TIER1}, with round 5 for contrast. Simulated.",
              targets=data["targets"], phases=data["phases"], reference_usd=data["reference_usd"],
              checks=data["checks"], statements=S, odd=data["odd"], round6=data["round6"], round5=data["round5"],
              runs6={g: [trim6(r) for r in v] for g, v in data["runs6"].items()}, runs5=data["runs5"])
    OUT_JSON.write_bytes(lzma.compress((json.dumps(js, indent=1, sort_keys=True, default=float) + "\n").encode(),
                                       preset=9))
    OUT_MD.write_text(md)
    print(md[:md.index("## 2.")])
