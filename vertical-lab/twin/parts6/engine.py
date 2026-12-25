"""A part campaign on round 6's facility: every step of the part's network booked on ``twin.round6.Facility6``.

What comes from round 6 unchanged (``Facility6``): its stations, the routes for each role (BYU's and DAL's own
equipment and the partners from day 0, the vertical lab's in-house stations from their build-out dates), the facility
window (ready between day 60 and day 100, drawn per seed: ``build_schedule6``), used equipment from the market survey,
the atomizer (at most 8 runs a week by people; 24/7 at the derived cycle once the robots' cell is integrated), the
crucible pools, equipment faults and the ramp-up learning curve (``job_done``), and its booking of a step with its
helpers (robots, people). Steps are routed the way round 4's campaigns route them (``Campaign4._route``: pick the
route that returns first, the station's own hours, long jobs on a day calendar in pieces of 8 h, a failed job redone).

What is added for the parts (stand-ins, listed in ``STATIONS``): FT-1 (DAL PR 294), and the outside services the
vertical lab model has no station for (HIP, fatigue, cryogenic tensile, laser flash, CT, the part's acceptance rig and
its qualification tests). The two crucible families are the twin's: AlSi10Mg uses aluminum's, and Ni, Co and Ti melts
use the second family (copper's in round 6).

Never wait for metal: the campaign starts on day 0 with the equipment that exists (round 6's ``parallel`` plan for the
vertical lab, ``external`` for the conventional lab), and an atomizer lot is run until it holds the powder asked for
(up to ``MAX_RUNS`` runs), so no step waits for a metal delivery.
"""
from __future__ import annotations

import heapq
import math

import numpy as np

from twin import facility as fac
from twin import round4 as R4
from twin import round5 as R5
from twin import round6 as R6
from twin.parts6 import beyond as B
from twin.parts6 import network as N
from twin.parts6 import truth as T

H = 24.0
DAYS = 1095
FT1_READY_D = 40.0          # PR 294's plan: coupons about Jan 26-27 2027, about 40 days after this thread (stand-in)
MAX_RUNS = 12
# Al-equivalent powder per build (FT-1: D40 coupons 45 g, a T3 plate of three bars 151 g; DAL PR 562), scaled by the
# alloy's density; a charge is the 225 cm3 crucible's usual load (250-300 g of aluminum by DAL's SOP: 103 cm3)
CHARGE_CM3 = 103.0
FEED_USD_KG = {"IN625": 70.0, "TI64": 60.0, "COCR": 80.0, "ALSI": 12.0,    # bar and master alloy, stand-ins
               "IN718": 60.0, "GPNI": 120.0, "SS316": 20.0}
G_AL = {"coupons": 45.0, "bars": 151.0, "piece_D40": 45.0, "piece_T3": 151.0}
FT1_H = {"coupons": 2.0, "bars": 4.6, "piece_D40": 3.0, "piece_T3": 4.6}   # PR 294 / PR 562 build times
WIP = {"vertical": 8, "conventional": 3}
CONVENTIONAL_ARMS = ("conventional", "random_conv")    # the arms run in the conventional lab (random_conv: issue 592)
# Breakdowns are drawn up to a horizon from streams the stations share, so a longer horizon would redraw them from day
# 0. Runs longer than DRAW_D (the grids' five years) draw them to DRAW_D + 500 days exactly as a five-year run does,
# then go on from there on a stream of each station's own (``Run._extend_down``): a ten-year campaign is then the
# five-year one, bit for bit, until day DRAW_D (issue 588's ten-year variant), and every run of DRAW_D days or less
# is unchanged. A longer run also keeps its own report as of day DRAW_D (``snap``)
DRAW_D = 1826
# the gates a run reports. Without thread 3's file: the four placeholder gates. With it: the three discovery
# milestones (D1-D3) and thread 3's five qualification gates (DAL qualification/test_matrix.csv, column ``gate``)
GATE_LABEL = {"G1": "print window", "G2": "coupon allowables", "G3": "first article", "G4": "qualified"}
GATE_LABEL_T3 = {"D1": "print window", "D2": "coupon screen", "D3": "first article (FT-1)",
                 "G1": "feedstock accepted", "G2": "process locked", "G3": "design values in hand",
                 "G4": "part qualified", "G5": "approved for flight or service"}


def _interp(lo, hi, th, log=True):
    """A value between a row's low and high at pace ``th`` (0 = low, 1 = high); geometric for durations."""
    lo, hi = float(lo or 0.0), float(hi or 0.0)
    if hi < lo:
        lo, hi = hi, lo
    if log and lo > 0 and hi > 0:
        return float(math.exp(math.log(lo) + th * (math.log(hi) - math.log(lo))))
    return lo + th * (hi - lo)


def _topo(rows):
    """Rows of the test matrix in an order where every row comes after the rows it depends on."""
    ids = {r["id"] for r in rows}
    done, out, left = set(), [], list(rows)
    while left:
        nxt = [r for r in left if all(d in done or d not in ids for d in r["deps"])]
        if not nxt:                       # a cycle: keep the file's order for what is left
            nxt = left[:1]
        for r in nxt:
            out.append(r)
            done.add(r["id"])
            left.remove(r)
    return out

STATIONS = {
    # FT-1 is DAL's own desktop LPBF in both labs: one machine, a person starts each build on a working day and it
    # runs on (PR 294); online from FT1_READY_D
    "ft1": dict(name="FT-1 desktop LPBF (DAL PR 294)", units=1, hours="day", attended_h=0.5, fee=60.0,
                source="DAL PR 294 (claude/desktop-lpbf-fast-track @ 169c14b): argon and plate per build, stand-in"),
    "hip": dict(name="HIP service (outside; no station in PR 318)", units=4, hours="24/7", fee=1800.0, ext=True,
                booking=7.0, turn=14.0, source="stand-in"),
    "fatigue": dict(name="Fatigue lab, servo-hydraulic (outside; no station in PR 318)", units=4, hours="24/7",
                    fee=2700.0, ext=True, booking=7.0, turn=10.0, source="stand-in: 6 specimens at $450"),
    "cryo": dict(name="Cryogenic tensile, 77 K (outside; DAL issue 254)", units=2, hours="24/7", fee=1800.0,
                 ext=True, booking=14.0, turn=10.0, source="stand-in: 3 bars at $600"),
    "lfa": dict(name="Laser flash conductivity (outside)", units=2, hours="24/7", fee=350.0, ext=True, booking=5.0,
                turn=10.0, source="stand-in"),
    "ct": dict(name="X-ray CT (outside; Utah's Xradia or a service)", units=2, hours="24/7", fee=600.0, ext=True,
               booking=5.0, turn=5.0, source="stand-in"),
    "accept_rig": dict(name="The part's acceptance tests (proof, leak, flow or RF)", units=2, hours="24/7", fee=0.0,
                       ext=True, booking=7.0, turn=None, source="placeholder until thread 3"),
    "qual_ext": dict(name="Qualification tests (outside test house)", units=2, hours="24/7", fee=0.0, ext=True,
                     booking=21.0, turn=None, source="placeholder until thread 3"),
}
STATIONS_X = {
    # the next wave's outside tests (issue 588; stand-ins), added only for its parts (so #568's six draw the same
    # station streams as before). A rupture test's hours are its own: until the last specimen breaks or the 1,000 h cap
    "creep": dict(name="Stress-rupture lab (outside; no station in PR 318)", units=6, hours="24/7", fee=4500.0,
                  ext=True, booking=14.0, turn=3.0, source="stand-in: 3 specimens at $1,500"),
    "oxid": dict(name="Oxidation exposure, 950 C (a lab furnace; PR 318's tray F furnace is for heat treatment)",
                 units=2, hours="24/7", fee=600.0, ext=True, booking=3.0, turn=3.0, source="stand-in"),
    "lat_fat": dict(name="Lattice fatigue, compression to 5 x 10^6 cycles (outside)", units=4, hours="24/7",
                    fee=3600.0, ext=True, booking=7.0, turn=10.0, source="stand-in: 6 lattice coupons at $600"),
    "burst": dict(name="Hydrostatic burst (outside)", units=2, hours="24/7", fee=1200.0, ext=True, booking=7.0,
                  turn=5.0, source="stand-in: 2 housings"),
}


def working_day_at(t_h: float, hour: float, days=(0, 1, 2, 3, 4), min_gap_h: float = 2.0) -> float:
    """The next time at ``hour`` on one of ``days`` (0 = Monday, day 0 is a Monday) at least ``min_gap_h`` after t."""
    d = int(t_h // H)
    for k in range(0, 30):
        g = (d + k) * H + hour
        if (d + k) % 7 in days and g >= t_h + min_gap_h - 1e-9:
            return g
    return t_h + 7 * H


class Run:
    """One part, one arm, one seed: the campaign from day 0 to the horizon, no stopping rule."""

    def __init__(self, part_id: str, arm: str, seed: int, days: int = DAYS, opts: dict | None = None,
                 values: dict | None = None, gates: dict | None = None):
        self.opts = dict(opts or {})
        self.part = N.PARTS[part_id]
        self.pid, self.arm, self.seed = part_id, arm, int(seed)
        self.truth = T.Truth(self.part, seed)
        self.beyond = self.part.wave != "aerospace"
        self.patient = None          # I3: the per-part envelope check's yield after the first G4 (issue 588)
        self.fam = T.FAMILY_OF[part_id]
        self.lab = "conventional" if arm in CONVENTIONAL_ARMS else "vertical"
        self.plan = "external" if self.lab == "conventional" else "parallel"
        self.days = int(days)
        self.h_end = days * H
        self.h_draw = (min(self.days, DRAW_D) + 500) * H     # breakdowns as a run of at most DRAW_D days draws them
        self.F = R6.Facility6(self.plan, seed, self.h_draw, dict(lab=self.lab, atom="derived", used=True))
        self.key = "flaime_al" if self.part.family == "al" else "onr_cu"
        self.values = values or {}
        self.gates_src = gates or {}
        self.qrows = (self.part.extra or {}).get("qual_rows")
        if self.qrows:
            self.GK = dict(print="D1", screen="D2", fa="D3", done="G5")
            self.glabel = dict(GATE_LABEL_T3)
            self.dv_n = int(self.part.extra.get("dv_specimens") or 12)
        else:
            self.GK = dict(print="G1", screen="G2", fa="G3", done="G4")
            self.glabel = dict(GATE_LABEL)
        # thread 3's rows run between their low and high days and dollars at one pace per seed (0 = every row at its
        # low, 1 = at its high), the same for every arm and part of a seed
        self.q_theta = float(np.random.default_rng(579_700 + int(seed)).uniform())
        self.prog_id = None
        self.cands_done: list = []   # per process that passed its first article: {gate: day, gate_usd: $}
        self.cand = None
        self._add_stations()
        if self.h_end + 500 * H > self.h_draw:
            self._extend_down(self.h_end + 500 * H)
        self.snap = None             # a longer run's report as of day DRAW_D
        rho = T.FAM[self.fam]["rho"]
        self.charge_g = CHARGE_CM3 * rho
        bed = self.part.bed
        self.need_g = {k: v * rho / 2.67 for k, v in G_AL.items()}
        self.piece = "piece_" + ("T3" if bed == "T3" else "D40")
        self.run_h = R5.ATOM_RUN_H[self.key]
        self.rng = np.random.default_rng(579_900 + seed)
        # state
        self.lots: dict = {}
        self.coupons: list = []      # dict(t, lot, u, dens, defects)
        self.bars: list = []         # dict(t, lot, u, meas, margin, full)
        self.heap: list = []
        self.seq = 0
        self.inflight = 0
        self.promo_busy = False
        self.g2_cands: list = []     # (margin, t, u, lot)
        self.tried: set = set()
        self.frozen = None           # (u, lot) that passed the first article
        self.failed: list = []       # full evaluations that never got their bars (the lot came up short)
        self.gate_t = {k: None for k in self.glabel}
        self.gate_usd = {k: None for k in self.glabel}
        self.gate_counts: dict = {}
        self.spend = {"stations": 0.0, "metal": 0.0, "tests": 0.0, "qual": 0.0}
        self.counts = dict(lots=0, runs=0, coupons=0, bars=0, bars_full=0, fa=0, qual=0, fa_fail=0, qual_fail=0,
                           stopped=0, programs=0, q_lots=0, dv_fail=0)
        self.best = []               # (day, best measured margin)
        self.best_m = -np.inf
        self.log: list = []          # (start h, end h, station, what, action id) for the animation
        self.t = 0.0
        self.decisions = 0

    # ------------------------------------------------------------------------------------------ the stations
    def _add_stations(self):
        F = self.F
        rng = np.random.default_rng(579_100 + self.seed)
        for k, s in list(STATIONS.items()) + (list(STATIONS_X.items()) if self.part.wave != "aerospace" else []):
            turn = s.get("turn")
            if k == "accept_rig":
                turn = self.part.accept_days
            if k == "qual_ext":
                turn = self.part.qual_days
            fee = s["fee"]
            if k == "accept_rig":
                fee = self.part.accept_usd
            if k == "qual_ext":
                fee = self.part.qual_usd
            st = fac.Station(k, s["name"], s["units"], s["hours"], attended_h=s.get("attended_h"), fee_usd=fee,
                             external=bool(s.get("ext")), booking_days=float(s.get("booking", 0.0)),
                             turnaround_days=float(turn or 0.0), source=s["source"])
            online = FT1_READY_D * H if k == "ft1" else 0.0
            F.res[k] = R4.Resource4(st, rng, self.h_draw, online)
            F.routes[k] = [k]

    def _extend_down(self, end_h):
        """Breakdowns from ``h_draw`` to ``end_h`` for every station, each on its own stream (seed, station's name),
        so the draws before ``h_draw`` stay those of a run of DRAW_D days. A renewal starts afresh at ``h_draw``
        (the time to the next breakdown is exponential, so that is the same process)."""
        import zlib
        seen = set()
        for k in sorted(self.F.res):
            R = self.F.res[k]
            st = getattr(R, "st", None)
            if st is None or not getattr(st, "mtbf_h", None) or not hasattr(R, "down") or id(R.down) in seen:
                continue
            seen.add(id(R.down))
            rng = np.random.default_rng([588_950, self.seed, zlib.crc32(k.encode())])
            t = self.h_draw + rng.exponential(st.mtbf_h * 2.0)
            while t < end_h:
                d = st.mttr_h * math.exp(rng.normal(0, 0.5))
                R.down.append((t, t + d))
                t += d + rng.exponential(st.mtbf_h * 2.0)

    # ------------------------------------------------------------------------------------------ booking
    def _route(self, steps, ready_h, what, aid):
        """Book ``steps`` [(role, hours)] in order from ``ready_h``, as Campaign4._route does. Returns (result h,
        $)."""
        F = self.F
        t, usd, res_t = ready_h, 0.0, ready_h
        for role, hours in steps:
            F.now = t
            st = F.pick(role, t, hours, self.key, what)
            hours = F.adjust(st, hours, what, self.key)
            if hours <= 0:
                continue
            R = F.res[st]
            cal = R.st
            for attempt in range(4):
                h_all = max(hours * R.factor(), 0.01)
                chunk = 8.0 if (cal.hours != "24/7" and cal.attended_h is None) else h_all
                left, first = h_all, True
                e = t
                while left > 1e-9:
                    h = min(left, chunk)
                    s, e, r, c, hd = F.run_step_joint(st, t, h, self.key, what, 0.0, dict(what=what, aid=aid))
                    usd += c if first else c - cal.fee_usd
                    self.log.append((round(s, 2), round(e, 2), st, what, aid))
                    first = False
                    left -= h
                    t, res_t = e, r
                ok, t_next = F.job_done(st, e, self.key, what)
                if ok:
                    break
                t = max(t_next, res_t)
            t = max(t, res_t)
        return max(res_t, t), usd

    def _push(self, t, kind, data):
        self.seq += 1
        heapq.heappush(self.heap, (t, self.seq, kind, data))

    def charge(self, usd, cat="stations"):
        self.spend[cat] += float(usd)

    # ------------------------------------------------------------------------------------------ actions
    def lot_steps(self, u4, target_g, t, aid):
        """Atomizer runs until the lot holds ``target_g`` of usable powder (at most MAX_RUNS), then sieve and PSD;
        oxygen goes out to NSL. Returns (time the lot is measured, time oxygen is back, lot record)."""
        u = np.r_[u4, np.full(self.part.d - 4, 0.5)]
        true = self.truth.chain(u[None, :])
        usable = float(true["usable"][0])
        per_run = self.charge_g * max(usable, 1e-3)
        n = int(min(MAX_RUNS, max(1, math.ceil(target_g / per_run))))
        tt = t
        usd = 0.0
        for _ in range(n):
            tt, c = self._route([("doser", 1.25), ("atomizer", self.run_h)], tt, "atomize", aid)
            usd += c
        mass = n * per_run * float(np.exp(self.rng.normal(0, 0.15)))
        t1, c1 = self._route([("sieve", 1.0), ("psd", 0.5)], tt, "powder QC", aid)
        t2, c2 = self._route([("nsl", 0.25)], t1, "oxygen", aid)
        metal = n * self.charge_g / 1000.0 * FEED_USD_KG[self.fam]
        self.charge(usd + c1 + c2)
        self.charge(metal, "metal")
        self.counts["runs"] += n
        return t1, t2, dict(u4=np.asarray(u4, float), mass=mass, runs=n, t_made=t1)

    def heat_steps(self, u):
        hip = bool(self.truth.hip_on(np.asarray(u)[None, :])[0])
        return [("hip", 4.0)] if hip else [("furnace", 6.0)]

    def start(self, a: dict, t: float):
        """Book action ``a`` (from a policy) at time ``t``."""
        self.seq += 1
        aid = self.seq
        kind = a["kind"]
        if kind == "lot":
            t1, t2, rec = self.lot_steps(a["u4"], a.get("target_g", self.need_g["coupons"] + self.need_g["bars"]),
                                         t, aid)
            lid = len(self.lots)
            rec.update(id=lid, meas=None, oxy=None, reserved=0.0, then=a.get("then"), plan=a.get("plan"))
            self.lots[lid] = rec
            self.counts["lots"] += 1
            self.inflight += 1
            self._push(t1, "lot", dict(lot=lid, aid=aid))
            self._push(t2, "oxy", dict(lot=lid))
            return lid
        if kind == "window":
            L = self.lots[a["lot"]]
            L["mass"] -= self.need_g["coupons"]
            L["uses"] = L.get("uses", 0) + 1
            tr, c = self._route([("ft1", FT1_H["coupons"]), ("edm", 0.75), ("density", 0.5), ("prep", 1.0)], t,
                                "coupons", aid)
            self.charge(c)
            self.inflight += 1
            self.counts["coupons"] += len(a["U"])
            self._push(tr, "window", dict(lot=a["lot"], U=np.asarray(a["U"], float)))
            return aid
        if kind == "bars":
            L = self.lots[a["lot"]]
            L["mass"] -= self.need_g["bars"]
            u = np.asarray(a["u"], float)
            steps = [("ft1", FT1_H["bars"]), ("edm", 1.0)] + self.heat_steps(u) + \
                [("hardness", 0.5), ("shop", 2.0), ("tensile", 1.5)]
            tr, c = self._route(steps, t, "bars", aid)
            self.charge(c)
            self.inflight += 1
            self.counts["bars"] += 1
            if self.beyond:                    # the build's lot (E2's lot effect) and its powder's reuses (I1)
                meas = self.truth.measure_bars(u[None, :], lot=a["lot"], reuse=L.get("uses", 0))
            else:
                meas = self.truth.measure_bars(u[None, :])
            L["uses"] = L.get("uses", 0) + 1
            self._push(tr, "tensile", dict(lot=a["lot"], u=u, meas=meas, full=bool(a.get("full", True)),
                                           aid=aid))
            return aid
        raise ValueError(kind)

    def more_tests_x(self, d, t):
        """The next wave's tests on a bars set whose tensile is back, each on its own station in parallel (the
        artifacts printed with the bars: a hole tip, lattice or filter coupons, wall rings, the worst-case plate);
        E2's rupture specimens run until the last breaks or the cap. Returns the time all are back."""
        ends, usd, seen = [t], 0.0, set()
        meas = d["meas"]
        for k in B.GP_OUTS[self.pid]:
            role, hours = B.MEASURE[k]
            if k == "creep":
                hours = float(meas.get("creep_h", B.CREEP_CAP_H)) + 2.0
            if role in seen:                     # one CT session reads every artifact of the build
                continue
            seen.add(role)
            steps = ([("shop", 2.0)] if role in ("fatigue", "lat_fat", "creep") else []) + [(role, hours)]
            e, c = self._route(steps, t, k, d["aid"])
            ends.append(e)
            usd += c
            if k == "creep":                     # when the rupture frames start and stop (the specimens break
                d["creep_end"] = e - STATIONS_X["creep"]["turn"] * H     # as they go; the lab sees each one)
                d["creep_start"] = d["creep_end"] - hours
        if self.pid == "I1-interbody-cage":      # the build's oxygen (inert-gas fusion, outside)
            e, c = self._route([("nsl", 0.25)], t, "oxygen", d["aid"])
            ends.append(e)
            usd += c
        self.charge(usd, "tests")
        return max(ends)

    def pick_est(self):
        """I1: the lab's estimate of oxygen picked up per reuse, from every build's oxygen against its lot's and
        its reuse count, shrunk toward the literature's value (PICK_PRIOR) with the weight of three reuses."""
        num, den, k0 = 0.0, 0.0, 3.0
        for b in self.bars:
            L = self.lots.get(b["lot"])
            m = b["meas"]
            k = m.get("reuse", 0)
            if L is None or L.get("oxy") is None or "o_build" not in m or k <= 0:
                continue
            num += (m["o_build"] - L["oxy"]) * k
            den += k * k
        return float((num + B.PICK_PRIOR * k0 * k0) / (den + k0 * k0))

    def more_tests(self, d, t):
        """Fatigue, cryo and thermal on a bars set whose tensile is back. Returns the time all are back."""
        if self.beyond:
            return self.more_tests_x(d, t)
        steps = []
        needs = self.part.needs
        ends = [t]
        usd = 0.0
        if "fatigue" in needs:
            e, c = self._route([("shop", 2.0), ("fatigue", 60.0)], t, "fatigue", d["aid"])
            ends.append(e)
            usd += c
        if "cryo" in needs:
            e, c = self._route([("cryo", 3.0)], t, "cryo", d["aid"])
            ends.append(e)
            usd += c
        if "thermal" in needs:
            role = "lfa" if self.part.family == "al" else "tensile_hot"
            n_t = 2 if "thermal2" in N.checks(self.part) else 1          # P3: two temperatures (thread 3's P3-M03)
            e, c = self._route([(role, 2.0)] * n_t, t, "thermal", d["aid"])
            ends.append(e)
            usd += c
        self.charge(usd, "tests")
        del steps
        return max(ends)

    # ------------------------------------------------------------------------------------------ promotion
    def signoff(self, t):
        if self.lab == "conventional":
            return working_day_at(t, 13.0, days=(4,))           # the Friday decision meeting (round 5)
        return working_day_at(t, 10.0)                           # a person's sign-off, next working day 10:00

    def promote(self, t):
        """Common to every arm: the best untried process that passed G2 goes to a first article; a process that
        passed its first article goes to qualification. One part-level campaign at a time."""
        if self.promo_busy or self.gate_t[self.GK["done"]] is not None:
            return
        if self.frozen is not None:
            u, lid = self.frozen
            if self.qrows:
                self._qual_program(t, u, lid)
            else:
                self._part_level(t, u, lid, "qual")
            return
        cands = [c for c in self.g2_cands if c[3] not in self.tried]
        if not cands:
            return
        cands.sort(key=lambda c: -c[0])
        m, t0, u, key = cands[0]
        self.tried.add(key)
        self._part_level(t, u, key[0], "fa")

    def _part_level(self, t, u, lid, what):
        t0 = self.signoff(t)
        self.seq += 1
        aid = self.seq
        n_pieces = 1 if what == "fa" else 3
        need = n_pieces * self.need_g[self.piece]
        L = self.lots.get(lid)
        tt = t0
        if L is None or L["mass"] < need:                         # a fresh lot of the same alloy and superheat
            u4 = L["u4"] if L is not None else np.asarray(u[:4])
            _, _, rec = self.lot_steps(u4, need, t0, aid)
            tt = rec["t_made"]
        else:
            L["mass"] -= need
        steps = [("ft1", FT1_H[self.piece])] * n_pieces + [("edm", 1.0)] + self.heat_steps(u) + [("ct", 1.0)]
        steps += [("accept_rig", 4.0)] if what == "fa" else [("qual_ext", 8.0)]
        tr, c = self._route(steps, tt, "first article" if what == "fa" else "qualification", aid)
        self.charge(c, "tests")
        self.promo_busy = True
        self.counts[what] += 1
        self._push(tr, what, dict(u=np.asarray(u, float), lot=lid, aid=aid))

    def _qual_program(self, t, u, lid):
        """Thread 3's qualification of the frozen process (DAL ``qualification/test_matrix.csv``). From the sign-off,
        the powder lots its G1 row asks for are made on the twin's atomizer (at FT-1 scale), then every row runs by a
        forward pass over ``depends_on``; a row's days and dollars sit between its low and high at this seed's pace.
        A gate fires when the last of its rows ends; G3 checks the design values and G4 the qualification unit
        against the truth, and a failure sends the next screened candidate to its first article."""
        t0 = self.signoff(t)
        self.seq += 1
        aid = self.seq
        self.counts["programs"] += 1
        u = np.asarray(u, float)
        rows = self.qrows
        th = self.q_theta
        n_lots = int(self.part.extra.get("q_lots") or 1)
        target = 2 * self.need_g["bars"] + 3 * self.need_g[self.piece]
        made = t0
        for _ in range(n_lots):
            _, _, rec = self.lot_steps(u[:4], target, t0, aid)
            made = max(made, rec["t_made"])
            self.counts["q_lots"] += 1
        end, usd_g = {}, {}
        for r in _topo(rows):
            s = made if (r["gate"] == "G1" and not r["deps"]) else t0
            for dep in r["deps"]:
                if dep in end:
                    s = max(s, end[dep])
            end[r["id"]] = s + _interp(r["dlo"], r["dhi"], th) * H
            usd_g[r["gate"]] = usd_g.get(r["gate"], 0.0) + _interp(r["clo"], r["chi"], th, log=False)
            self.log.append((round(s, 2), round(end[r["id"]], 2), "q:" + r["where"], f"{r['gate']} {r['id']}", aid))
        self.prog_id = aid
        self.promo_busy = True
        tg = t0
        for g in ("G1", "G2", "G3", "G4", "G5"):
            ends = [end[r["id"]] for r in rows if r["gate"] == g]
            if not ends:
                continue
            tg = max(tg, max(ends))
            self._push(tg, "qgate", dict(g=g, u=u, prog=aid, usd=usd_g.get(g, 0.0), last=(g == "G5")))

    # ------------------------------------------------------------------------------------------ results
    def _gate(self, g, t):
        if g not in (self.GK["print"], self.GK["screen"]):           # a gate of the process now in qualification
            if g == self.GK["fa"]:
                self.cand = {}
                self.cands_done.append(self.cand)
            if self.cand is not None:
                self.cand[g] = t
                self.cand[g + "_usd"] = round(sum(self.spend.values()), 2)
        if self.gate_t[g] is None:
            self.gate_t[g] = t
            self.gate_usd[g] = round(sum(self.spend.values()), 2)
            self.gate_counts[g] = dict(self.counts)

    def _on_coupons(self, t, lot, U, dens, defects):
        for i in range(len(U)):
            self.coupons.append(dict(t=t, lot=lot, u=U[i], dens=float(dens[i]), defects=float(defects[i])))
            if dens[i] >= self.part.density_min and defects[i] < 0.12:
                self._gate(self.GK["print"], t)

    def handle(self, t, kind, d):
        if kind == "lot":
            L = self.lots[d["lot"]]
            m = self.truth.measure_lot(np.r_[L["u4"], np.full(self.part.d - 4, 0.5)][None, :])
            L["meas"] = dict(yield_=float(m["yield_"][0]), d50=float(m["d50"][0]), usable=float(m["usable"][0]))
            self.inflight -= 1
            nxt = L.get("then")
            if nxt is not None:                                    # a full evaluation: bars straight after the lot
                if L["mass"] >= 0.6 * self.need_g["bars"]:
                    self.start(dict(kind="bars", lot=d["lot"], u=nxt, full=True), t)
                else:                                              # not enough powder for a bars plate
                    self.failed.append(dict(t=t, lot=d["lot"], u=np.asarray(nxt, float)))
        elif kind == "oxy":
            L = self.lots[d["lot"]]
            m = self.truth.measure_lot(np.r_[L["u4"], np.full(self.part.d - 4, 0.5)][None, :])
            L["oxy"] = float(m["oxy"][0])
        elif kind == "window":
            U = d["U"]
            m = self.truth.measure_coupons(U, None)
            self._on_coupons(t, d["lot"], U, m["dens"], m["defects"])
            self.inflight -= 1
        elif kind == "tensile":
            meas = d["meas"]
            self._on_coupons(t, d["lot"], d["u"][None, :], meas["dens"], meas["defects"])
            rec = dict(t=t, lot=d["lot"], u=d["u"], meas={k: (v if isinstance(v, (list, bool, int)) else
                                                               float(np.asarray(v).reshape(-1)[0]))
                                                           for k, v in meas.items()}, margin=None, full=False)
            self.bars.append(rec)
            go = d["full"]
            if go and hasattr(self.policy, "go_on"):                # pKGFN may stop a set after its tensile
                go = bool(self.policy.go_on(self, rec))
            if go and (self.beyond or len([n for n in self.part.needs if n != "tensile"])):
                tb = self.more_tests(d, t)
                if self.beyond and "creep_start" in d:
                    rec["creep_start"], rec["creep_end"] = d["creep_start"], d["creep_end"]
                self._push(tb, "bars_full", dict(i=len(self.bars) - 1))
            elif go:
                self._push(t, "bars_full", dict(i=len(self.bars) - 1))
            else:
                self.counts["stopped"] += 1
                self.inflight -= 1
        elif kind == "bars_full":
            rec = self.bars[d["i"]]
            rec["full"] = True
            rec["t_full"] = t
            if self.beyond:                      # the derived checks, as the lab computes them
                mm = self.truth.derive_meas(rec["meas"], rec["u"], self.pick_est())
            else:
                mm = {k: np.array([v]) for k, v in rec["meas"].items()}
            rec["margin"] = float(self.truth.coupon_margin(mm)[0])
            self.counts["bars_full"] += 1
            self.inflight -= 1
            if rec["margin"] > self.best_m:
                self.best_m = rec["margin"]
                self.best.append((round(t / H, 2), round(self.best_m, 4)))
            if rec["margin"] > 0:
                self._gate(self.GK["screen"], t)
                key = (rec["lot"], tuple(np.round(rec["u"], 4)))
                self.g2_cands.append((rec["margin"], t, rec["u"], key))
        elif kind == "fa":
            meas, true = self.truth.first_article(d["u"][None, :])
            self.promo_busy = False
            if meas > 0:
                self._gate(self.GK["fa"], t)
                self.frozen = (d["u"], d["lot"])
            else:
                self.counts["fa_fail"] += 1
        elif kind == "qual":
            meas, true = self.truth.qualification(d["u"][None, :])
            self.promo_busy = False
            if meas > 0:
                self._gate(self.GK["done"], t)
            else:
                self.counts["qual_fail"] += 1
                self.frozen = None
        elif kind == "qgate":
            if d["prog"] != self.prog_id:                          # the program already stopped at a failed gate
                return
            g = d["g"]
            self.charge(d["usd"], "qual")
            ok = True
            if g == "G3":                                          # design values from the matrix's specimen count
                if self.beyond:
                    meas, _ = self.truth.design_values(d["u"][None, :], self.dv_n, prog=d["prog"],
                                                       n_lots=int(self.part.extra.get("q_lots") or 1))
                else:
                    meas, _ = self.truth.design_values(d["u"][None, :], self.dv_n)
                ok = meas > 0
                self.counts["dv_fail"] += int(not ok)
            elif g == "G4":                                        # the qualification unit's tests
                meas, _ = self.truth.qualification(d["u"][None, :])
                ok = meas > 0
                self.counts["qual_fail"] += int(not ok)
            if ok:
                self._gate(g, t)
                if g == "G4" and self.pid == "I3-patient-specific" and self.patient is None:
                    y, ey = self.truth.patient_yield(d["u"])
                    self.patient = dict(day=round(t / H, 2), yield_=y, expected=round(ey, 4), parts=B.ENV_PARTS)
            if not ok or d["last"]:
                self.prog_id = None
                self.promo_busy = False
                if not ok:
                    self.frozen = None
                self.promote(t)
        if kind in ("bars_full", "fa", "qual"):
            self.promote(t)

    # ------------------------------------------------------------------------------------------ the loop
    def next_decision(self, t):
        if self.lab == "conventional":
            return working_day_at(t, 13.0, min_gap_h=0.01)        # the daily review, working days (round 5)
        return (math.floor(t / H) + 1) * H + 8.0                  # a daily tick; results also trigger decisions

    def run(self, policy):
        self.policy = policy
        t = 0.0
        t_dec = 8.0 if self.lab == "vertical" else working_day_at(0.0, 13.0, min_gap_h=0.0)
        pending = True
        snap_h = DRAW_D * H if self.days > DRAW_D else None
        while True:
            t_ev = self.heap[0][0] if self.heap else math.inf
            if snap_h is not None and min(t_ev, t_dec) > snap_h:
                self.snap = self._snapshot()
                snap_h = None
            if min(t_ev, t_dec) > self.h_end:
                break
            if t_ev <= t_dec:
                t, _, kind, d = heapq.heappop(self.heap)
                self.t = t
                self.handle(t, kind, d)
                pending = True
                if self.lab == "vertical" and (not self.heap or self.heap[0][0] > t + 1e-6):
                    self._decide(t)
                    pending = False
                continue
            t = t_dec
            self.t = t
            if pending or self.lab == "conventional" or self.inflight < WIP[self.lab]:
                self._decide(t)
                pending = False
            t_dec = self.next_decision(t + 0.01)
        return self.report()

    def _decide(self, t):
        free = WIP[self.lab] - self.inflight
        if free <= 0 or t > self.h_end:
            return
        self.decisions += 1
        for a in self.policy.decide(self, t, free) or []:
            if self.inflight >= WIP[self.lab]:
                break
            self.start(a, t)

    # ------------------------------------------------------------------------------------------ report
    def gates_of_furthest(self):
        """Gate times as reported: the discovery gates the first time they are reached; the first article and every
        later gate from the one process that got furthest (the earliest of those that got equally far), so the
        ladder never mixes a process that failed with the one that replaced it."""
        keys = list(self.glabel)
        late = keys[keys.index(self.GK["fa"]):]
        best, best_key = None, None
        for c in self.cands_done:
            n = sum(1 for k in late if k in c)
            last = max(c[k] for k in late if k in c) if n else math.inf
            key = (-n, last)
            if best_key is None or key < best_key:
                best, best_key = c, key
        t = {k: self.gate_t[k] for k in keys if k not in late}
        u = {k: self.gate_usd[k] for k in keys if k not in late}
        for k in late:
            t[k] = best.get(k) if best else None
            u[k] = best.get(k + "_usd") if best else None
        return t, u

    def _snapshot(self) -> dict:
        """The report a run of DRAW_D days would give: taken when the next event or decision is past day DRAW_D,
        which is where such a run stops (the report reads the state and draws nothing)."""
        import json
        r = self.report(snap=False)
        r["days"] = DRAW_D
        return json.loads(json.dumps(r, default=float))

    def report(self, snap=True) -> dict:
        g_t, g_u = self.gates_of_furthest()
        g = {k: (round(v / H, 2) if v is not None else None) for k, v in g_t.items()}
        g_first = {k: (round(v / H, 2) if v is not None else None) for k, v in self.gate_t.items()}
        sched = self.F.sched
        true_best = None
        if self.bars:
            us = np.array([b["u"] for b in self.bars if b.get("full")]) if any(b.get("full") for b in self.bars) \
                else None
            if us is not None:
                true_best = float(np.max(self.truth.chain(us)["margin"]))
        return dict(part=self.pid, arm=self.arm, seed=self.seed, lab=self.lab, plan=self.plan, days=self.days,
                    gate_keys=list(self.glabel), gate_labels=self.glabel, q_theta=round(self.q_theta, 4),
                    gates_d=g, gates_usd=g_u, gates_first_d=g_first, gates_first_usd=self.gate_usd,
                    processes=[{k: (round(v / H, 2) if not k.endswith("_usd") else v) for k, v in c.items()}
                               for c in self.cands_done], gates_counts=self.gate_counts, room_d=round(sched["room_h"] / H, 2) if sched.get("room_h") else None,
                    cell_d=round(sched["cell_h"] / H, 2) if sched.get("cell_h") else None,
                    spend_usd={k: round(v, 2) for k, v in self.spend.items()},
                    spend_total=round(sum(self.spend.values()), 2), counts=self.counts, best=self.best,
                    best_measured=None if not np.isfinite(self.best_m) else round(self.best_m, 4),
                    best_true_tested=None if true_best is None else round(true_best, 4),
                    decisions=self.decisions, ft1_delta=round(self.truth.delta, 4),
                    **(dict(wave=self.part.wave, patient=self.patient,
                            creep_censored=sum(1 for b in self.bars if b["meas"].get("creep_cens")),
                            pick_true=round(self.truth.pick, 5) if self.pid == "I1-interbody-cage" else None,
                            pick_est=round(self.pick_est(), 5) if self.pid == "I1-interbody-cage" else None)
                       if self.beyond else {}),
                    **(dict(at_draw_d=self.snap) if snap and self.snap is not None else {}))
