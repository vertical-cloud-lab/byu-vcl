# WARNING: weak acquisition search
# The BO planners in this file do not optimize their acquisition function. They score a random
# list of about 250 to 640 designs and take the best.
# Treat results from these planners as provisional, and do not copy this search into new work.
# Replacement: https://github.com/vertical-cloud-lab/byu-vcl/issues/591

"""The four arms: pKGFN, BOFN, a standard GP, and the conventional lab's metallurgist.

* ``StdGP``: one GP from the eight design inputs to the measured coupon margin (the network's output); expected
  improvement; every evaluation is a full one (a new powder lot, then a bars plate, heat treatment and every test).
* ``BOFN``: a GP per node of the part's network (powder: usable fraction, D50, oxygen; print: density, defects;
  heat: hardness; properties: each one the part needs), with CALPHAD's node run on the HPC for every candidate
  (round 6's stream); expected improvement of the network's output by Monte Carlo through the network; full
  evaluations, as standard BOFN (Astudillo and Frazier 2021).
* ``PKGFN``: the same network, with partial evaluations (Buathong et al. 2024, FLAIME's pKGFN): at each decision it
  chooses, per dollar and hour, between a new powder lot, a plate of nine coupons on a lot it already has (the print
  node alone), or a bars plate on a lot it already has (the whole chain from print on), and it stops a bars set after
  its tensile result when the remaining tests can no longer make it pass. This is a cost-aware one-step value per
  cost on the network's posterior, not the full knowledge gradient (stated in the README).
* ``Conventional``: a metallurgist's plan in the conventional lab: the specification's midpoint and a textbook
  process, a 3 x 3 window around the machine's starting set, then bars at the handbook heat treatment, and one
  correction at a time by rule. One thing in flight at a time, decided at the working-day reviews.

None of them sees the truth: they read lots, coupons and bars as measured (``Run.lots``, ``Run.coupons``,
``Run.bars``), and the requirements, which are public.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm, qmc

from twin.parts6 import gp as G
from twin.parts6 import network as N

H = 24.0
OXS = {"TI64": 0.30, "IN625": 0.08, "COCR": 0.08, "ALSI": 0.20}
HVS = {"IN625": (200.0, 150.0), "TI64": (280.0, 160.0), "COCR": (330.0, 160.0), "ALSI": (50.0, 120.0)}
PROPS = ("ys", "el", "fatigue", "cryo", "thermal")


def margin_of(part, o):
    """The network's output from node outputs ``o`` (arrays): the smallest requirement margin (public numbers)."""
    req = part.req
    parts = [(o["dens"] - part.density_min) * 0.5, (0.12 - o["defects"]) / 0.12,
             (o["ys"] - req["tensile_ys"][0]) / req["tensile_ys"][0],
             (o["el"] - req["tensile_el"][0]) / req["tensile_el"][0]]
    for k in N.checks(part):
        parts.append((o[k] - req[k][0]) / req[k][0])
    return np.min(np.stack(parts, axis=0), axis=0)


class NetModel:
    """GPs on the part network's nodes, fed from what the run has measured, and Monte Carlo through them."""

    def __init__(self, run):
        self.run = run
        self.fam = run.fam
        self.part = run.part
        self.props = ["ys", "el"] + N.checks(self.part)
        self.g = {"usable": G.GP(4, "usable"), "d50": G.GP(4, "d50"), "oxy": G.GP(4, "oxy"),
                  "dens": G.GP(6, "dens"), "defects": G.GP(6, "defects"), "hv": G.GP(5, "hv")}
        for k in self.props:
            self.g[k] = G.GP(5, k)
        self.seen = dict(lots=set(), oxy=set(), coupons=0, bars=set(), bars_full=set())
        self.crng = np.random.default_rng(1)

    # ------------------------------------------------------------------------------------------ scales
    def s_d50(self, d):
        return (np.asarray(d) - 30.0) / 120.0

    def s_oxy(self, o):
        return np.asarray(o) / OXS[self.fam]

    def s_hv(self, h):
        a, b = HVS[self.fam]
        return (np.asarray(h) - a) / b

    def s_dens(self, d):
        return (np.asarray(d) - 90.0) / 10.0

    def calphad(self, U):
        """CALPHAD on the HPC for every candidate (round 6's stream): the truth's node with a 2 K model error."""
        c = self.run.truth.calphad(U)
        crack = c[:, 1] + 0.01 * self.crng.normal(size=len(c))
        return np.clip(crack, 0.0, 1.0)

    # ------------------------------------------------------------------------------------------ data
    def lot_oxy(self, L):
        if L.get("oxy") is not None:
            return L["oxy"]
        m, _ = self.g["oxy"].predict(L["u4"][None, :])
        return float(m[0]) if self.g["oxy"].ready else 0.5 * OXS[self.fam]

    def update(self):
        run = self.run
        add = {}
        for lid, L in run.lots.items():
            if L.get("meas") is not None and lid not in self.seen["lots"]:
                self.seen["lots"].add(lid)
                add.setdefault("usable", []).append((L["u4"], L["meas"]["usable"]))
                add.setdefault("d50", []).append((L["u4"], L["meas"]["d50"]))
            if L.get("oxy") is not None and lid not in self.seen["oxy"]:
                self.seen["oxy"].add(lid)
                add.setdefault("oxy", []).append((L["u4"], L["oxy"]))
        cps = run.coupons[self.seen["coupons"]:]
        self.seen["coupons"] = len(run.coupons)
        for c in cps:
            L = run.lots[c["lot"]]
            if L.get("meas") is None:
                continue
            u = c["u"]
            crack = self.calphad(u[None, :])[0]
            x = np.r_[crack, self.s_d50(L["meas"]["d50"]), self.s_oxy(self.lot_oxy(L)), u[4:7]]
            add.setdefault("dens", []).append((x, c["dens"]))
            add.setdefault("defects", []).append((x, c["defects"]))
        for i, b in enumerate(run.bars):
            L = run.lots[b["lot"]]
            ox = self.s_oxy(self.lot_oxy(L))
            u = b["u"]
            m = b["meas"]
            if i not in self.seen["bars"]:
                self.seen["bars"].add(i)
                add.setdefault("hv", []).append((np.r_[u[:3], ox, u[7]], m["hv"]))
                xp = np.r_[self.s_hv(m["hv"]), self.s_dens(m["dens"]), m["defects"], ox, u[7]]
                add.setdefault("ys", []).append((xp, m["ys"]))
                add.setdefault("el", []).append((xp, m["el"]))
            if b.get("full") and i not in self.seen["bars_full"]:
                self.seen["bars_full"].add(i)
                xp = np.r_[self.s_hv(m["hv"]), self.s_dens(m["dens"]), m["defects"], ox, u[7]]
                for k in self.props[2:]:
                    add.setdefault(k, []).append((xp, m[k]))
        for k, rows in add.items():
            X = np.array([r[0] for r in rows], float)
            y = np.array([r[1] for r in rows], float)
            if k == "oxy":
                y = np.log(np.maximum(y, 1e-4))
            self.g[k].add(X, y)
        for k in add:
            self.g[k].fit()

    # ------------------------------------------------------------------------------------------ Monte Carlo
    def _draw(self, k, X, S, rng):
        m, v = self.g[k].predict(X)
        return m[None, :] + np.sqrt(v)[None, :] * rng.normal(size=(S, len(m)))

    def sample(self, U, S=12, rng=None, powder=None, crack=None):
        """Samples (S x M) of every node output and the network's output at designs U (M x 8). ``powder``:
        known (usable, d50, oxy) of a lot already made, else drawn from the powder GPs. With the powder known, the
        print and hardness nodes' inputs are the same in every sample, so they are predicted once per candidate."""
        rng = rng or np.random.default_rng(0)
        M = len(U)
        if crack is None:
            crack = self.calphad(U)
        rep = lambda a, k: np.broadcast_to(a, (k,) + np.shape(a)).reshape(k * len(a), -1)  # noqa: E731
        if powder is None:
            d50 = self._draw("d50", U[:, :4], S, rng)
            oxy = np.exp(self._draw("oxy", U[:, :4], S, rng)) if self.g["oxy"].ready else \
                np.full((S, M), 0.5 * OXS[self.fam])
            usable = self._draw("usable", U[:, :4], S, rng)
            n = S * M
            Xp = np.hstack([rep(crack[:, None], S), self.s_d50(d50).reshape(n, 1), self.s_oxy(oxy).reshape(n, 1),
                            rep(U[:, 4:7], S)])
            dens = self._draw1("dens", Xp, rng).reshape(S, M)
            defects = np.clip(self._draw1("defects", Xp, rng).reshape(S, M), 0.0, 1.0)
            Xh = np.hstack([rep(U[:, :3], S), self.s_oxy(oxy).reshape(n, 1), rep(U[:, 7:8], S)])
            hv = self._draw1("hv", Xh, rng).reshape(S, M)
        else:
            usable = np.full((S, M), powder[0])
            d50 = np.full((S, M), powder[1])
            oxy = np.full((S, M), powder[2])
            Xp = np.hstack([crack[:, None], np.full((M, 1), self.s_d50(powder[1])),
                            np.full((M, 1), self.s_oxy(powder[2])), U[:, 4:7]])
            dens = self._draw("dens", Xp, S, rng)
            defects = np.clip(self._draw("defects", Xp, S, rng), 0.0, 1.0)
            Xh = np.hstack([U[:, :3], np.full((M, 1), self.s_oxy(powder[2])), U[:, 7:8]])
            hv = self._draw("hv", Xh, S, rng)
            n = S * M
        Xq = np.hstack([self.s_hv(hv).reshape(n, 1), self.s_dens(dens).reshape(n, 1), defects.reshape(n, 1),
                        self.s_oxy(oxy).reshape(n, 1), rep(U[:, 7:8], S)])
        o = dict(usable=usable, d50=d50, oxy=oxy, dens=dens, defects=defects, hv=hv)
        for k in self.props:
            o[k] = self._draw1(k, Xq, rng).reshape(S, M)
        o["margin"] = margin_of(self.part, o)
        return o

    def _draw1(self, k, X, rng):
        m, v = self.g[k].predict(X)
        return m + np.sqrt(v) * rng.normal(size=len(m))


def best_measured(run):
    ms = [b["margin"] for b in run.bars if b.get("full") and b.get("margin") is not None]
    return max(ms) if ms else -1.0


def pool(rng, n, run, around=(), n_local=96, scale=0.08, d=8):
    P = rng.random((n, d))
    loc = []
    for u in around:
        loc.append(np.clip(u[None, :] + rng.normal(0, scale, size=(max(n_local // max(len(around), 1), 1), d)), 0,
                           1))
    return np.vstack([P] + loc) if loc else P


def top_designs(run, k=5):
    rows = [(b["margin"], b["u"]) for b in run.bars if b.get("full") and b.get("margin") is not None]
    rows.sort(key=lambda r: -r[0])
    return [r[1] for r in rows[:k]]


def greedy_batch(U, score, q, min_dist=0.12, taken=()):
    """Pick ``q`` candidates by score, keeping them (and what's already in flight) apart (local penalization)."""
    order = np.argsort(-score)
    out = []
    keep = [np.asarray(t) for t in taken]
    for i in order:
        if len(out) >= q:
            break
        if score[i] <= 0 and out:
            break
        u = U[i]
        if all(np.linalg.norm(u - k) >= min_dist for k in keep):
            out.append(u)
            keep.append(u)
    return out


def in_flight_designs(run):
    us = [L["then"] for L in run.lots.values() if L.get("then") is not None and L.get("meas") is None]
    us += [b["u"] for b in run.bars if not b.get("full")]
    return us


# --------------------------------------------------------------------------------------------- standard GP
class StdGP:
    name = "gp"
    N_INIT = 6

    def __init__(self, run, seed):
        self.rng = np.random.default_rng(800 + seed)
        self.sob = qmc.Sobol(8, scramble=True, seed=900 + seed).random(32)
        self.k = 0
        self.gp = G.GP(8, "margin")
        self.n_seen = 0

    def _data(self, run):
        X, y = [], []
        for b in run.bars:
            if b.get("full") and b.get("margin") is not None:
                X.append(b["u"])
                y.append(b["margin"])
        for f in run.failed:
            X.append(f["u"])
            y.append(-1.0)
        return np.array(X), np.array(y)

    def decide(self, run, t, free):
        out = []
        X, y = self._data(run)
        n_done = len(y)
        while free > 0 and self.k < self.N_INIT:
            u = self.sob[self.k]
            self.k += 1
            out.append(dict(kind="lot", u4=u[:4], then=u))
            free -= 1
        if free <= 0 or n_done < 3:
            return out
        if n_done > self.n_seen:
            self.gp = G.GP(8, "margin")
            self.gp.add(X, y)
            self.gp.fit(force=n_done - self.n_seen >= 8 or n_done < 20)
            self.n_seen = n_done
        U = pool(self.rng, 512, run, around=top_designs(run), n_local=128)
        m, v = self.gp.predict(U)
        best = float(np.max(y))
        sc = G.ei(m, np.sqrt(v), best)
        for u in greedy_batch(U, sc, free, taken=in_flight_designs(run)):
            out.append(dict(kind="lot", u4=u[:4], then=u))
        return out


# --------------------------------------------------------------------------------------------- BOFN
class BOFN:
    name = "bofn"
    N_INIT = 6
    S = 12

    def __init__(self, run, seed):
        self.rng = np.random.default_rng(810 + seed)
        self.sob = qmc.Sobol(8, scramble=True, seed=910 + seed).random(32)
        self.k = 0
        self.net = NetModel(run)

    def decide(self, run, t, free):
        out = []
        while free > 0 and self.k < self.N_INIT:
            u = self.sob[self.k]
            self.k += 1
            out.append(dict(kind="lot", u4=u[:4], then=u))
            free -= 1
        if free > 0 and len(run.bars) < 3 and self.k < len(self.sob):   # too little to model: more of the design
            while free > 0 and self.k < len(self.sob):
                u = self.sob[self.k]
                self.k += 1
                out.append(dict(kind="lot", u4=u[:4], then=u))
                free -= 1
        if free <= 0 or len(run.bars) < 3:
            return out
        self.net.update()
        U = pool(self.rng, 256, run, around=top_designs(run), n_local=96)
        o = self.net.sample(U, S=self.S, rng=self.rng)
        best = best_measured(run)
        sc = np.mean(np.maximum(o["margin"] - best, 0.0), axis=0)
        for u in greedy_batch(U, sc, free, taken=in_flight_designs(run)):
            out.append(dict(kind="lot", u4=u[:4], then=u))
        return out


# --------------------------------------------------------------------------------------------- pKGFN
class PKGFN:
    name = "pkgfn"
    N_INIT = 6
    S = 12
    USD_PER_H = 25.0          # an hour of the chain counted as dollars in the value per cost
    MIN_DOWN = 15             # full sets before the downstream nodes' GPs may stop a set
    WIN_PER_LOT = 1           # coupon plates per lot (the print node on that powder)
    LOTS_AT_ONCE = 3
    XI = 0.02                 # improvement counted from 2 % below the best (keeps the ranking alive when EI is 0)

    def __init__(self, run, seed):
        self.rng = np.random.default_rng(820 + seed)
        self.sob = qmc.Sobol(8, scramble=True, seed=920 + seed).random(32)
        self.k = 0
        self.net = NetModel(run)
        self.busy_lots = set()

    def _costs(self, run):
        part = run.part
        lot_usd = 6 * run.charge_g / 1000.0 * 70.0 + 300.0
        lot_h = 6 * (1.25 + run.run_h) + 30.0
        bars_usd = 900.0 + (2700.0 if "fatigue" in part.needs else 0) + (1800.0 if "cryo" in part.needs else 0) \
            + (350.0 if "thermal" in part.needs else 0) + (350.0 if "thermal2" in N.checks(part) else 0)
        bars_h = 4.6 + 1 + 6 + 4 + (60.0 if "fatigue" in part.needs else 0.0) + 24.0 * 10
        win_usd, win_h = 150.0, 4.5 + 24.0
        c = lambda usd, h: usd + self.USD_PER_H * h  # noqa: E731
        return c(lot_usd, lot_h), c(bars_usd, bars_h), c(win_usd, win_h)

    def go_on(self, run, rec):
        """After a bars set's tensile: run fatigue, cryo and thermal only if the set can still pass."""
        m = rec["meas"]
        part = run.part
        req = part.req
        early = min((m["dens"] - part.density_min) * 0.5, (0.12 - m["defects"]) / 0.12,
                    (m["ys"] - req["tensile_ys"][0]) / req["tensile_ys"][0],
                    (m["el"] - req["tensile_el"][0]) / req["tensile_el"][0])
        rest = N.checks(part)
        if not rest:
            return True
        self.net.update()
        if early < -0.10:                       # the tensile-level result already fails clearly
            return False
        if min(len(self.net.g[k].y) for k in rest) < self.MIN_DOWN:   # the downstream nodes need data first
            return True
        L = run.lots[rec["lot"]]
        ox = self.net.s_oxy(self.net.lot_oxy(L))
        xp = np.r_[self.net.s_hv(m["hv"]), self.net.s_dens(m["dens"]), m["defects"], ox, rec["u"][7]][None, :]
        p = 1.0
        for k in rest:
            mu, v = self.net.g[k].predict(xp)
            p *= float(norm.cdf((mu[0] - req[k][0]) / np.sqrt(v[0] + (0.05 * req[k][0]) ** 2)))
        return p > 0.01

    def decide(self, run, t, free):
        out = []
        while free > 0 and self.k < self.N_INIT:
            u = self.sob[self.k]
            self.k += 1
            out.append(dict(kind="lot", u4=u[:4], then=u))
            free -= 1
        if free > 0 and len(run.bars) < 3 and self.k < len(self.sob):   # too little to model: more of the design
            while free > 0 and self.k < len(self.sob):
                u = self.sob[self.k]
                self.k += 1
                out.append(dict(kind="lot", u4=u[:4], then=u))
                free -= 1
        if free <= 0 or len(run.bars) < 3:
            return out
        self.net.update()
        c_lot, c_bars, c_win = self._costs(run)
        best = best_measured(run)
        menu = []                                   # (value per cost, action)
        # 1. lots on hand: the whole chain from print on (bars), or the print node alone (a coupon plate)
        lots = [L for L in run.lots.values() if L.get("meas") is not None and L["mass"] >= run.need_g["bars"]]
        lots.sort(key=lambda L: -(L.get("score") or 0.0))
        for L in lots[:4]:
            ox = self.net.lot_oxy(L)
            powder = (L["meas"]["usable"], L["meas"]["d50"], ox)
            V = self.rng.random((128, 4))
            if L.get("plan") is not None:
                V = np.vstack([V, L["plan"][None, 4:]])
            for u in top_designs(run, 3):
                V = np.vstack([V, np.clip(u[None, 4:] + self.rng.normal(0, 0.07, size=(24, 4)), 0, 1)])
            U = np.hstack([np.broadcast_to(L["u4"], (len(V), 4)), V])
            o = self.net.sample(U, S=self.S, rng=self.rng, powder=powder)
            sc = np.mean(np.maximum(o["margin"] - best + self.XI, 0.0), axis=0)
            i = int(np.argmax(sc))
            L["score"] = float(sc[i])
            menu.append((sc[i] / c_bars, dict(kind="bars", lot=L["id"], u=U[i], full=True)))
            if L.get("windows", 0) < self.WIN_PER_LOT and L["mass"] >= run.need_g["bars"] + run.need_g["coupons"]:
                pd = (o["dens"] >= run.part.density_min) & (o["defects"] < 0.12)
                pp = pd.mean(axis=0)
                top = np.argsort(-sc)[:24]
                if np.any((pp[top] > 0.15) & (pp[top] < 0.85)):
                    info = pp * (1 - pp) * (1e-3 + sc)
                    idx = np.argsort(-info)[:9]
                    menu.append((0.25 * float(np.max(sc[idx])) / c_win, dict(kind="window", lot=L["id"], U=U[idx])))
        # 2. new designs: a powder lot first (the powder node alone); its bars only if the powder still earns them
        making = sum(1 for L in run.lots.values() if L.get("meas") is None)
        n_new = max(0, self.LOTS_AT_ONCE - making)
        if n_new:
            U = pool(self.rng, 192, run, around=top_designs(run), n_local=64)
            o = self.net.sample(U, S=self.S, rng=self.rng)
            sc = np.mean(np.maximum(o["margin"] - best + self.XI, 0.0), axis=0)
            sc = sc * np.mean(o["usable"] * run.charge_g * 12 >= run.need_g["bars"], axis=0)
            for u in greedy_batch(U, sc, n_new, taken=in_flight_designs(run)):
                i = int(np.argmin(np.linalg.norm(U - u, axis=1)))
                menu.append((sc[i] / (c_lot + c_bars), dict(kind="lot", u4=u[:4], plan=u,
                                                             target_g=run.need_g["coupons"] + 2 * run.need_g["bars"])))
        menu.sort(key=lambda r: -r[0])
        used_lots = set()
        for v, a in menu:
            if len(out) >= free:
                break
            if a["kind"] in ("bars", "window"):
                if a["lot"] in used_lots:
                    continue
                used_lots.add(a["lot"])
                if a["kind"] == "window":
                    run.lots[a["lot"]]["windows"] = run.lots[a["lot"]].get("windows", 0) + 1
            out.append(a)
        if not out and free > 0 and self.k < len(self.sob):        # nothing worth its cost: explore
            u = self.sob[self.k]
            self.k += 1
            out.append(dict(kind="lot", u4=u[:4], then=u))
        return out


# --------------------------------------------------------------------------------------------- conventional
HANDBOOK = {   # starting points from the literature, as a metallurgist would take them
    "IN625": dict(E=80.0, T=980.0, note="stress relief 980 C (AMS 5662-style), 300 W, 100 um hatch"),
    "TI64": dict(E=65.0, T=920.0, note="HIP 920 C (ASTM F2924/F3001 practice), 300 W, 100 um hatch"),
    "COCR": dict(E=85.0, T=1150.0, note="solution 1150 C, 300 W, 100 um hatch"),
    "ALSI": dict(E=68.0, T=300.0, note="FT-1's AlSi10Mg starting set (255 W, 1.25 m/s, 0.10 mm, 30 um: 68 J/mm3, "
                                       "PR 294) and a 300 C stress relief"),
}


class Conventional:
    name = "conventional"

    def __init__(self, run, seed):
        self.run = run
        p = run.part
        lo = np.array([b[0] for b in p.x_bounds])
        hi = np.array([b[1] for b in p.x_bounds])
        self.lo, self.hi = lo, hi
        hb = HANDBOOK[run.fam]
        u = np.full(8, 0.5)
        if run.fam == "TI64":
            u[2] = (0.13 - lo[2]) / (hi[2] - lo[2])      # grade 5 oxygen, 0.13 wt%
        P = 255.0 if run.fam == "ALSI" else 300.0
        h = 100.0
        v = P / (hb["E"] * h / 1000.0 * 0.030)
        u[4] = (P - lo[4]) / (hi[4] - lo[4])
        u[5] = np.clip((v - lo[5]) / (hi[5] - lo[5]), 0, 1)
        u[6] = (h - lo[6]) / (hi[6] - lo[6])
        u[7] = (hb["T"] - lo[7]) / (hi[7] - lo[7])
        self.u = u
        self.step = 0.12
        self.state = "lot"
        self.lot = None
        self.n_win = 0
        self.last_bars = None
        self.rng = np.random.default_rng(830 + seed)

    def decide(self, run, t, free):
        if run.inflight > 0:
            return []
        L = run.lots.get(self.lot) if self.lot is not None else None
        if self.state == "lot":
            self.state = "window"
            self.n_win = 0
            self.lot = None
            return [dict(kind="lot", u4=self.u[:4].copy(), target_g=run.need_g["coupons"] * 2 + run.need_g["bars"]
                         * 2)]
        if self.lot is None:
            self.lot = max(run.lots) if run.lots else None
            L = run.lots.get(self.lot) if self.lot is not None else None
        if L is None or L.get("meas") is None:
            return []
        if self.state == "window":
            if L["meas"]["usable"] < 0.08 and self.u[3] < 0.95:      # poor powder: a hotter melt, a new lot
                self.u[3] = min(1.0, self.u[3] + 0.2)
                self.state = "lot"
                return self.decide(run, t, free)
            if L["mass"] < run.need_g["coupons"]:
                self.state = "lot"
                return self.decide(run, t, free)
            g = np.array([-1.0, 0.0, 1.0]) * self.step
            U = []
            for a in g:
                for b in g:
                    u = self.u.copy()
                    u[4] = np.clip(u[4] + a, 0, 1)
                    u[5] = np.clip(u[5] + b, 0, 1)
                    U.append(u)
            self.state = "pick"
            self.n_win += 1
            self.win_t = t
            return [dict(kind="window", lot=self.lot, U=np.array(U))]
        if self.state == "pick":
            cps = [c for c in run.coupons if c["lot"] == self.lot and c["t"] >= self.win_t - 1e-6]
            if not cps:
                return []
            best = max(cps, key=lambda c: c["dens"] - 30.0 * max(0.0, c["defects"] - 0.12))
            self.u[4:7] = best["u"][4:7]
            if best["dens"] >= run.part.density_min and best["defects"] < 0.12:
                self.state = "bars"
            else:
                if best["defects"] >= 0.12:           # cracks: less energy (faster scan)
                    self.u[5] = min(1.0, self.u[5] + 0.08)
                self.step *= 0.7
                self.state = "window" if self.n_win < 6 else "bars"
            return self.decide(run, t, free)
        if self.state == "bars":
            if L["mass"] < run.need_g["bars"]:
                self.state = "lot_then_bars"
                self.lot = None
                return [dict(kind="lot", u4=self.u[:4].copy(), target_g=run.need_g["bars"] * 2)]
            self.state = "judge"
            self.n_bars0 = len(run.bars)
            return [dict(kind="bars", lot=self.lot, u=self.u.copy(), full=True)]
        if self.state == "lot_then_bars":
            self.state = "bars"
            return self.decide(run, t, free)
        if self.state == "judge":
            done = [b for b in run.bars[self.n_bars0:] if b.get("full")]
            if not done:
                return []
            b = done[-1]
            m = b["meas"]
            p = run.part
            margins = {"density": (m["dens"] - p.density_min) * 0.5, "defects": (0.12 - m["defects"]) / 0.12}
            for k in ["ys", "el"] + N.checks(p):
                margins[k] = N.allow(p, k, m[k], m[k + "_sd"])
            worst = min(margins, key=margins.get)
            if margins[worst] > 0.03:                     # passing with room: repeat to confirm, nudge for margin
                self.u[7] = np.clip(self.u[7] + self.rng.choice([-0.03, 0.03]), 0, 1)
                self.state = "bars"
                return self.decide(run, t, free)
            fam = run.fam
            new_lot = False
            if worst in ("density", "defects"):
                self.step = 0.08
                self.state = "window"
                return self.decide(run, t, free)
            if worst == "ys":
                if fam == "TI64" and self.u[2] < 0.9:
                    self.u[2] += 0.12
                    new_lot = True
                else:
                    self.u[7] = max(0.0, self.u[7] - 0.08)
            elif worst in ("el", "cryo"):
                if fam == "TI64" and self.u[2] > 0.2:
                    self.u[2] -= 0.12
                    new_lot = True
                elif fam == "IN625" and self.u[1] > 0.3:
                    self.u[1] -= 0.15
                    new_lot = True
                elif fam == "COCR" and self.u[2] > 0.4:
                    self.u[2] -= 0.12
                    new_lot = True
                elif fam == "ALSI" and self.u[2] > 0.1:
                    self.u[2] = max(0.0, self.u[2] - 0.2)
                    new_lot = True
                else:
                    self.u[7] = min(1.0, self.u[7] + 0.08)
            elif worst == "fatigue":
                if fam in ("TI64", "IN625") and self.u[7] < 0.85:
                    self.u[7] = min(1.0, self.u[7] + 0.12)    # toward HIP
                else:
                    self.step = 0.06
                    self.state = "window"
                    return self.decide(run, t, free)
            elif worst in ("thermal", "thermal2"):
                if fam == "ALSI":
                    self.u[7] = min(1.0, self.u[7] + 0.06)
                    if self.u[2] > 0.1:
                        self.u[2] = max(0.0, self.u[2] - 0.2)
                        new_lot = True
                elif fam == "COCR":
                    self.u[2] = min(1.0, self.u[2] + 0.12)
                    new_lot = True
                else:
                    self.u[7] = max(0.0, self.u[7] - 0.06)
            if new_lot:
                self.state = "lot"
                return self.decide(run, t, free)
            self.state = "bars"
            return self.decide(run, t, free)
        return []


ARMS = {"pkgfn": PKGFN, "bofn": BOFN, "gp": StdGP, "conventional": Conventional}
ARM_LABEL = {"pkgfn": "pKGFN (vertical lab)", "bofn": "BOFN (vertical lab)", "gp": "standard GP (vertical lab)",
             "conventional": "conventional lab"}
