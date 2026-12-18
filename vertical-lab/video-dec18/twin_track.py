#!/usr/bin/env python3
"""twin_track.json: the digital twin's state, day by day for three years, for the Dec 18 video (issue 577).

    git fetch origin claude/twin-round6        # PR 427's branch: the rows and event logs are read from it
    python3 twin_track.py                      # -> twin_track.json (about 1 MB)

Everything here is simulated. The rows are round 6c's `arms` experiment (tier 1b, five-year runs, twin tree
619127a) on `claude/twin-round6`: the automated (vertical) lab and the conventional lab, both on policy `fast` (the
heuristic for aluminum, the funnel for copper) with stock rule `generous`, 16 seeds each, read to day 1095. The replay
seed is picked by the twin's own rule (twin/like6.py `median_seed`), with days censored at 1095.

What comes from where (every field also records its source in the JSON's `sources`):
* best so far, alloys tested, spend: each row (`campaigns.<c>.curve_new`, `campaigns.<c>.demonstrated`,
  `r6.spend`), so every seed has them and the bands are over all 16;
* queues, busy-%, the designs' station visits, milestones: the replay seed's event logs (`out/twin6/events/`) and
  rows (`r6.room_h`, `r4.cell_h`, `r4.full_h`);
* prediction +/- uncertainty: a display model, not the twin's. The heuristic and the funnel keep no model of their own,
  so a Gaussian process (RBF kernel on wt% of each element, hyperparameters fixed below) is fitted to the run's own
  results measured before each design starts, and predicts that design's utility. Labeled as such in every panel.
"""
from __future__ import annotations

import hashlib
import io
import json
import lzma
import math
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
BRANCH = "origin/claude/twin-round6"
RUNS = "vertical-lab/out/twin6/runs"
EVENTS = "vertical-lab/out/twin6/events"
H = 1095                                   # three years
DAYS = np.arange(H + 1)                    # day 0 .. 1095, state at the end of each day
CAMPS = ("flaime_al", "onr_cu")
CNAME = {"flaime_al": "aluminum", "onr_cu": "copper"}
LABS = {"vertical": "parallel", "conventional": "external"}
LNAME = {"vertical": "automated (vertical) lab", "conventional": "conventional lab"}
POLICY, STOCK = "fast", "generous"
T = {"T1": {"flaime_al": 0.4232, "onr_cu": 0.5559}, "T2": {"flaime_al": 0.6393, "onr_cu": 0.6565},
     "T3": {"flaime_al": 0.7474, "onr_cu": 0.7069}}           # notes/twin_round6.md 13.5; twin/like6.py targets()
QS = (10, 25, 50, 75, 90)
# station roles, named generically (the twin's own station names include outside facilities; the video names none)
GROUPS = {
    "dose": ("Dose", ["doser"]),
    "atomize": ("Atomize", ["atomizer"]),
    "sieve": ("Sieve and powder QC", ["sieve", "psd"]),
    "print": ("Print (LPBF)", ["utah_midi", "lpbf_3dpt"]),
    "deposit": ("Deposit (DED)", ["utah_mxlab", "mines_x2", "ames", "valimet"]),
    "prep": ("Prep, density, heat treat", ["prep", "density", "furnace", "hardness", "pip"]),
    "edm": ("EDM", ["edm"]),
    "tensile": ("Tensile", ["tensile"]),
    "sem": ("SEM", ["byu_sem"]),
    "corrosion": ("Corrosion and chemistry", ["immersion", "cubxl", "byu_icpms"]),
    "shop": ("Shop (cups, specimens)", ["shop"]),
    "robot": ("Robot cell", ["robot"]),
    "operators": ("Operators", ["operator"]),
}
STATION_GROUP = {s: g for g, (_, ss) in GROUPS.items() for s in ss}
RESOURCES = {"robot", "operator"}          # move or tend items; not a place an item queues for
# the display model's fixed hyperparameters: the best log marginal likelihood on a grid (length scale 0.5-8 wt%,
# prior sd 0.15-0.35, noise 0.03-0.2) over 500 of the replay's aluminum results; fitted as it goes (on results before
# each design starts), 68 % of results fall within 1 sd and 84 % within 2 sd of the prediction
GP_LS_WT = 0.5                             # RBF length scale, wt%
GP_SIG_F = 0.35                            # prior sd of utility
GP_SIG_N = 0.10                            # noise sd (15 % of aluminum results are 0: infeasible)
GP_MAX_N = 600                             # most recent unique designs kept in the fit


def git(*a) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, check=True).stdout


def head() -> str:
    return git("rev-parse", BRANCH).decode().strip()


def read(path: str, commit: str):
    b = git("show", f"{commit}:{path}")
    meta = dict(file=path, commit=git("log", "-1", "--format=%H", commit, "--", path).decode().strip(),
                sha256=hashlib.sha256(b).hexdigest())
    if path.endswith(".xz"):
        b = lzma.decompress(b)
    return b, meta


def load_rows(commit: str):
    names = [n for n in git("ls-tree", "--name-only", commit, RUNS + "/").decode().split() if
             Path(n).name.startswith("arms.slice-") and n.endswith(".jsonl")]
    A, files = defaultdict(dict), []
    for n in sorted(names):
        b, meta = read(n, commit)
        used = 0
        for line in io.StringIO(b.decode()):
            if not line.strip():
                continue
            r = json.loads(line)
            c = r["cfg"]
            if c["policy"] == POLICY and c["stock"] == STOCK and c["lab"] in LABS and c["days"] >= H:
                A[c["lab"]][c["seed"]] = r
                used += 1
        if used:
            files.append(dict(meta, rows=used))
    return A, files


def hit(curve, tv):
    for d, _, b in curve:
        if b >= tv - 1e-12:
            return float(d)
    return None


def median_seed(A):
    """twin/like6.py median_seed, censored at day H: both labs, both campaigns, T1 and T2."""
    seeds = sorted(set(A["vertical"]) & set(A["conventional"]))
    D = {}
    for lab in ("vertical", "conventional"):
        for c in CAMPS:
            for tn in ("T1", "T2"):
                v = []
                for s in seeds:
                    h = hit(A[lab][s]["campaigns"][c]["curve_new"], T[tn][c])
                    v.append(h if h is not None and h <= H else float(H))
                D[(lab, c, tn)] = np.array(v)
    score, dist = {}, {}
    for i, s in enumerate(seeds):
        dd = {}
        for k, v in D.items():
            q1, q3 = np.percentile(v, [25, 75])
            dd["|".join(k)] = round(float(abs(v[i] - np.median(v)) / max(q3 - q1, 7.0)), 3)
        dist[s], score[s] = dd, max(dd.values())
    best = min(seeds, key=lambda s: (score[s], s))
    return dict(seed=best, score=score[best], rule="twin/like6.py median_seed, days censored at 1095",
                table=[dict(seed=s, score=score[s]) for s in sorted(seeds, key=lambda s: (score[s], s))],
                distances=dist[best],
                medians={"|".join(k): float(np.median(v)) for k, v in D.items()})


def step_best(curve) -> np.ndarray:
    """best new alloy's utility at the end of each day (0 before the first)."""
    out, j, b = np.zeros(len(DAYS)), 0, 0.0
    pts = sorted(curve)
    for i, d in enumerate(DAYS):
        while j < len(pts) and pts[j][0] <= d + 1:
            b = max(b, pts[j][2])
            j += 1
        out[i] = b
    return out


def tested(dem) -> np.ndarray:
    """new alloys (not reference alloys) with a first result by the end of each day."""
    first = {}
    for x in dem:
        if x.get("ref"):
            continue
        first[x["design"]] = min(first.get(x["design"], 1e18), x["t_h"])
    t = np.sort(np.array(list(first.values())) / 24.0)
    return np.searchsorted(t, DAYS + 1, side="right").astype(int)


def spend(row) -> dict:
    """cumulative money (USD) at the end of each day: the lab's own (capital, facility, labour) and the campaigns'."""
    sp = row["r6"]["spend"]
    d = np.array(sp["days"], float)
    lab = sum(np.array(v, float) for v in sp["lab"].values())
    camp = {c: sum(np.array(v, float) for v in sp["campaigns"][c].values()) for c in CAMPS}
    f = lambda v: np.interp(DAYS + 1, d, v)
    out = {"lab": f(lab), **{c: f(camp[c]) for c in CAMPS}}
    out["total"] = out["lab"] + sum(out[c] for c in CAMPS)
    return out


def band(arrs) -> dict:
    m = np.vstack(arrs)
    return {f"p{q}": np.round(np.percentile(m, q, axis=0), 4).tolist() for q in QS}


def union_hours(iv, d0, d1):
    """hours of [d0, d1) (days) covered by the union of intervals iv (sorted (a, b) in days)."""
    tot, cur_a, cur_b = 0.0, None, None
    for a, b in iv:
        a, b = max(a, d0), min(b, d1)
        if b <= a:
            continue
        if cur_b is None or a > cur_b:
            if cur_b is not None:
                tot += cur_b - cur_a
            cur_a, cur_b = a, b
        else:
            cur_b = max(cur_b, b)
    if cur_b is not None:
        tot += cur_b - cur_a
    return tot * 24.0


def from_events(ev) -> dict:
    """busy-% and queues per station group, each day, from one event log."""
    by_group = defaultdict(list)
    for e in ev["events"]:
        g = STATION_GROUP.get(e["station"].split("@")[0])
        if g:
            by_group[g].append((e["t0_h"] / 24.0, e["t1_h"] / 24.0))
    busy = {}
    for g in GROUPS:
        iv = sorted(by_group.get(g, []))
        # per day, by a sweep: share of the 24 h with at least one unit of the group in use
        frac, k = np.zeros(len(DAYS)), 0
        starts = [a for a, _ in iv]
        for i, d in enumerate(DAYS):
            j0 = np.searchsorted(starts, d - 30)        # no booking in the logs runs longer than 30 days
            j1 = np.searchsorted(starts, d + 1)
            frac[i] = union_hours(iv[j0:j1], d, d + 1) / 24.0
        busy[g] = frac
    # queues: an item (sample) waits for the next station between its stations' visits
    chains = defaultdict(list)
    for e in ev["events"]:
        st = e["station"].split("@")[0]
        if st in RESOURCES or not e.get("sample"):
            continue
        chains[(e["campaign"], e["sample"])].append((e["t0_h"] / 24.0, e["t1_h"] / 24.0, st))
    waits = defaultdict(list)
    for ch in chains.values():
        ch.sort()
        for (a0, a1, _), (b0, _, bst) in zip(ch, ch[1:]):
            g = STATION_GROUP.get(bst)
            if g and b0 > a1 + 1e-6:
                waits[g].append((a1, b0))
    queue = {}
    for g in GROUPS:
        if g in ("robot", "operators"):
            continue
        w = waits.get(g, [])
        a = np.sort([x for x, _ in w]) if w else np.array([])
        b = np.sort([y for _, y in w]) if w else np.array([])
        noon = DAYS + 0.5
        queue[g] = (np.searchsorted(a, noon, side="right") - np.searchsorted(b, noon, side="right")).astype(int)
    return busy, queue


def roll7(x):
    k = np.ones(7) / 7.0
    p = np.pad(x, (3, 3), mode="edge")
    return np.convolve(p, k, mode="valid")


# ------------------------------------------------------------------------------------------------ display model
ELEMS = None


def feats(comp: dict, elems) -> np.ndarray:
    return np.array([comp.get(e, 0.0) for e in elems], float)


class GP:
    def __init__(self, X, y):
        self.X, self.mu0 = X, float(np.mean(y)) if len(y) else 0.0
        K = self.k(X, X) + GP_SIG_N ** 2 * np.eye(len(X))
        self.L = np.linalg.cholesky(K)
        self.a = np.linalg.solve(self.L.T, np.linalg.solve(self.L, y - self.mu0))

    @staticmethod
    def k(A, B):
        d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
        return GP_SIG_F ** 2 * np.exp(-0.5 * d2 / GP_LS_WT ** 2)

    def predict(self, x):
        ks = self.k(x[None, :], self.X)[0]
        m = self.mu0 + ks @ self.a
        v = np.linalg.solve(self.L, ks)
        var = max(GP_SIG_F ** 2 - v @ v, 1e-8)
        return float(m), float(math.sqrt(var))


def designs_and_predictions(row, ev, camp):
    """every new design the run started on this campaign by day H: when it started (its first booking), when its
    first result came, the measured utility, and the display model's prediction +/- 1 sd from results before it
    started."""
    comps = ev["designs"][camp]
    start = {}
    for e in ev["events"]:
        if e["campaign"] == camp and e.get("design") is not None:
            start[e["design"]] = min(start.get(e["design"], 1e18), e["t0_h"] / 24.0)
    res = {}
    for x in row["campaigns"][camp]["demonstrated"]:
        if x.get("ref"):
            continue
        d = x["design"]
        if d not in res:
            res[d] = (x["t_h"] / 24.0, float(x["u"]))
    elems = sorted({k for c in comps.values() for k in c if k not in ("Al", "Cu")})
    measured = sorted(((t, d, u) for d, (t, u) in res.items()), key=lambda z: z[0])
    out = []
    fit_day, gp = None, None
    for d, s in sorted(start.items(), key=lambda z: z[1]):
        if s > H or str(d) not in comps:
            continue
        known = [(t, dd, u) for t, dd, u in measured if t < s]
        if known and fit_day != len(known):
            seen = {}
            for t, dd, u in known:
                seen[dd] = u                      # one point per design (its first result)
            pts = list(seen.items())[-GP_MAX_N:]
            X = np.array([feats(comps[str(dd)], elems) for dd, _ in pts])
            y = np.array([u for _, u in pts])
            gp, fit_day = GP(X, y), len(known)
        pm, ps = gp.predict(feats(comps[str(d)], elems)) if gp is not None else (None, None)
        r = res.get(d)
        out.append(dict(design=d, start_day=round(s, 3), composition_wt_pct=comps[str(d)],
                        pred=None if pm is None else round(pm, 4), pred_sd=None if ps is None else round(ps, 4),
                        n_fit=len({dd for _, dd, _ in known}),
                        result_day=None if not r or r[0] > H else round(r[0], 3),
                        u=None if not r or r[0] > H else round(r[1], 4)))
    return out


def per_day_latest(designs):
    """for each day: the last design started by then and the last one measured by then (indices into designs)."""
    st = sorted(range(len(designs)), key=lambda i: designs[i]["start_day"])
    me = sorted((i for i in range(len(designs)) if designs[i]["result_day"] is not None),
                key=lambda i: designs[i]["result_day"])
    s_days = [designs[i]["start_day"] for i in st]
    m_days = [designs[i]["result_day"] for i in me]
    last_s, last_m = [], []
    for d in DAYS:
        j = np.searchsorted(s_days, d + 1, side="right") - 1
        k = np.searchsorted(m_days, d + 1, side="right") - 1
        last_s.append(int(st[j]) if j >= 0 else None)
        last_m.append(int(me[k]) if k >= 0 else None)
    return last_s, last_m


def visits(ev, design):
    out = []
    for e in sorted(ev["events"], key=lambda e: e["t0_h"]):
        if e.get("design") == design:
            st = e["station"].split("@")[0]
            g = STATION_GROUP.get(st)
            if g and st not in RESOURCES:
                out.append(dict(group=g, label=GROUPS[g][0], t0_day=round(e["t0_h"] / 24, 3),
                                t1_day=round(e["t1_h"] / 24, 3), what=e["what"], sample=e.get("sample")))
    return out


S3_WINDOW = (194.0, 223.0)
S3_DESIGNS = (804994, 804996)              # proposed together, first booked on day 196.46; results 213.46, 219.40


def s3_block(row, ev, camp="flaime_al"):
    """S3's close-up: the two designs, their station visits, and the display model before and after each result."""
    comps = ev["designs"][camp]
    elems = sorted({k for c in comps.values() for k in c if k not in ("Al", "Cu")})
    res = {}
    for x in row["campaigns"][camp]["demonstrated"]:
        if not x.get("ref") and x["design"] not in res:
            res[x["design"]] = (x["t_h"] / 24.0, float(x["u"]))
    start = {}
    for e in ev["events"]:
        if e["campaign"] == camp and e.get("design") in S3_DESIGNS:
            start[e["design"]] = min(start.get(e["design"], 1e18), e["t0_h"] / 24.0)
    t_fit = [min(start.values()) - 1e-6] + sorted(res[d][0] + 1e-6 for d in S3_DESIGNS)
    fits = []
    for tf in t_fit:
        seen = {}
        for d, (t, u) in sorted(res.items(), key=lambda z: z[1][0]):
            if t < tf:
                seen[d] = u
        pts = list(seen.items())[-GP_MAX_N:]
        gp = GP(np.array([feats(comps[str(d)], elems) for d, _ in pts]), np.array([u for _, u in pts]))
        fits.append(dict(day=round(tf, 3), n_results=len(pts),
                         pred={str(d): dict(zip(("mean", "sd"), map(lambda v: round(v, 4),
                                                                   gp.predict(feats(comps[str(d)], elems)))))
                               for d in S3_DESIGNS}))
    best = step_best(row["campaigns"][camp]["curve_new"])
    return dict(window_days=list(S3_WINDOW), campaign=CNAME[camp],
                designs=[dict(design=d, composition_wt_pct=comps[str(d)], start_day=round(start[d], 3),
                              result_day=round(res[d][0], 3), u=round(res[d][1], 4), visits=visits(ev, d))
                         for d in S3_DESIGNS],
                model_fits=fits,
                best_before=float(best[int(S3_WINDOW[0])]), best_after=float(best[int(S3_WINDOW[1])]),
                target_T3=T["T3"][camp],
                note="model_fits: the display model fitted to results before the designs start, then after each "
                     "design's first result; pred is each design's predicted utility (mean, sd)")


def main():
    commit = head()
    A, row_files = load_rows(commit)
    seeds = sorted(set(A["vertical"]) & set(A["conventional"]))
    pick = median_seed(A)
    seed = pick["seed"]
    out = dict(
        what="The digital twin's state for the Dec 18 video, day by day for three years. All simulated.",
        made_by="vertical-lab/video-dec18/twin_track.py",
        rows=dict(branch="claude/twin-round6 (PR 427)", commit=commit, experiment="arms (tier 1b, five-year runs)",
                  twin_tree=sorted({A[l][s]["code"].get("twin_tree", "")[:7] for l in LABS for s in A[l]}),
                  policy="fast (heuristic for aluminum, funnel for copper)", stock="generous",
                  seeds=seeds, seeds_per_lab={l: len(A[l]) for l in LABS}, read_to_day=H,
                  not_used="tier 1's arms_pre (two-year, superseded); PR 566 and PR 558 have no finished rows for "
                           "these arms"),
        replay=pick,
        targets={tn: {CNAME[c]: v for c, v in T[tn].items()} for tn in T},
        target_names={"T1": "the best existing alloy on this synthetic benchmark",
                      "T2": "halfway from it to the best alloy", "T3": "three quarters of the way"},
        days=dict(first=0, last=H, note="index i is the state at the end of day i"),
        station_groups={g: dict(label=lab, twin_stations=ss) for g, (lab, ss) in GROUPS.items()},
        display_model=dict(kind="Gaussian process, RBF kernel on each element's wt%",
                           length_scale_wt_pct=GP_LS_WT, prior_sd=GP_SIG_F, noise_sd=GP_SIG_N, max_points=GP_MAX_N,
                           fitted_to="the run's own first results per design, measured before the design started",
                           note="a display model: the heuristic and the funnel keep no model of their own"),
        sources=dict(rows=row_files),
        labs={},
        band={},
    )
    ev_files = []
    for lab in LABS:
        r = A[lab][seed]
        rid = Path(r["events_file"]).name
        b, meta = read(f"{EVENTS}/{rid}", commit)
        ev = json.loads(b)
        ev_files.append(meta)
        busy, queue = from_events(ev)
        sp = spend(r)
        L = dict(name=LNAME[lab], run_id=ev["meta"]["run_id"], seed=seed)
        L["best_so_far"] = {CNAME[c]: np.round(step_best(r["campaigns"][c]["curve_new"]), 4).tolist() for c in CAMPS}
        L["alloys_tested"] = {CNAME[c]: tested(r["campaigns"][c]["demonstrated"]).tolist() for c in CAMPS}
        L["alloys_tested"]["total"] = (np.array(L["alloys_tested"]["aluminum"]) +
                                       np.array(L["alloys_tested"]["copper"])).tolist()
        L["spend_usd"] = {k: np.round(v, 0).tolist() for k, v in sp.items()}
        L["busy_pct_7d"] = {g: np.round(100 * roll7(v), 1).tolist() for g, v in busy.items()}
        L["queue"] = {g: v.tolist() for g, v in queue.items()}
        des = {}
        for c in CAMPS:
            dl = designs_and_predictions(r, ev, c)
            ls, lm = per_day_latest(dl)
            des[CNAME[c]] = dict(designs=dl, last_started=ls, last_measured=lm)
        L["designs"] = des
        m = dict(year_1=365, year_2=730, year_3=1095)
        if r["r6"].get("room_h"):
            m["facility_ready"] = round(r["r6"]["room_h"] / 24, 2)
        if r.get("r4", {}).get("cell_h"):
            m["robot_cell_online"] = round(r["r4"]["cell_h"] / 24, 2)
        if r.get("r4", {}).get("full_h"):
            m["fully_built"] = round(r["r4"]["full_h"] / 24, 2)
        for c in CAMPS:
            for tn in T:
                h = hit(r["campaigns"][c]["curve_new"], T[tn][c])
                m[f"{CNAME[c]}_{tn}"] = round(h, 2) if h is not None and h <= H else None
        L["milestones"] = m
        L["at_day_1096"] = r["readouts"]["at"]["1096"]
        if lab == "vertical":
            out["s3"] = s3_block(r, ev)
        out["labs"][lab] = L
        # the band over every seed
        Bd = {}
        rs = [A[lab][s] for s in seeds]
        Bd["best_so_far"] = {CNAME[c]: band([step_best(x["campaigns"][c]["curve_new"]) for x in rs]) for c in CAMPS}
        Bd["alloys_tested_total"] = band([sum(tested(x["campaigns"][c]["demonstrated"]) for c in CAMPS) for x in rs])
        Bd["spend_total_usd"] = band([spend(x)["total"] for x in rs])
        fr = [x["r6"]["room_h"] / 24 for x in rs if x["r6"].get("room_h")]
        cl = [x["r4"]["cell_h"] / 24 for x in rs if x.get("r4", {}).get("cell_h")]
        Bd["milestones"] = dict(facility_ready=dict(median=float(np.median(fr)), min=min(fr), max=max(fr)) if fr else None,
                                robot_cell_online=dict(median=float(np.median(cl)), min=min(cl), max=max(cl)) if cl else None)
        hits = {}
        for c in CAMPS:
            for tn in T:
                v = [hit(x["campaigns"][c]["curve_new"], T[tn][c]) for x in rs]
                got = [h for h in v if h is not None and h <= H]
                hits[f"{CNAME[c]}_{tn}"] = dict(seeds_reached=len(got), of=len(v),
                                                 median_day=float(np.median([h if h is not None and h <= H else H + 1
                                                                             for h in v])) if v else None)
        Bd["targets_by_day_1095"] = hits
        at = [x["readouts"]["at"]["1096"] for x in rs]
        Bd["at_day_1096"] = dict(
            alloys_tested_median=float(np.median([sum(a["campaigns"][c]["n_new_alloys"] for c in CAMPS) for a in at])),
            best_median={CNAME[c]: float(np.median([a["campaigns"][c]["best_new"] for a in at])) for c in CAMPS},
            money_median_usd=float(np.median([sum(a["lab"].values()) + sum(sum(a["campaigns"][c]["spend"].values())
                                                                         for c in CAMPS) for a in at])))
        out["band"][lab] = Bd
    out["sources"]["event_logs"] = ev_files
    out["sources"]["fields"] = {
        "best_so_far": "row campaigns.<c>.curve_new (day, spend, best new alloy's utility), stepped to days",
        "alloys_tested": "row campaigns.<c>.demonstrated: new designs (not ref) by their first result's day; matches "
                         "readouts.at.1096.campaigns.<c>.n_new_alloys",
        "spend_usd": "row r6.spend (weekly cumulative: lab = capital new and used, facility, labour; campaigns = "
                     "stock, consumables, services, stages), interpolated to days",
        "busy_pct_7d": "event log events: share of each day at least one unit of the group is in use, 7-day mean",
        "queue": "event log events: items (samples) between one station's visit and the next, counted at noon",
        "designs": "event log designs (composition) and events (first booking = start); row demonstrated (first "
                   "result, utility); pred/pred_sd: the display model",
        "milestones": "row r6.room_h (facility ready), r4.cell_h (robot cell online), r4.full_h (fully built); "
                      "targets from curve_new",
        "band": "the same fields over all 16 seeds of each arm (10th, 25th, 50th, 75th, 90th percentiles)",
    }
    (HERE / "twin_track.json").write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False))
    print(f"seed {seed} (score {pick['score']}); wrote twin_track.json "
          f"({(HERE / 'twin_track.json').stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
