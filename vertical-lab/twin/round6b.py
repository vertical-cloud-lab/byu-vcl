"""Round 6b of the twin: round 6 with Sterling's Dec 4 notes (PR 427, 2026-12-05).

Sterling and a student watched round 5's video (PR 428) on 2026-12-04; the redacted transcript was staged at
``sgbaird/agent-staging@0f131df`` (``for/vertical-cloud-lab/byu-vcl/2026-12-05-dec4-meeting-twin-video/``). His ping
on PR 427 asked for five things. Four change the model, each behind a switch of ``opts['dec4']`` (``D4``): ``True``
turns all four on, a dict turns single ones off (``dict(ebsd=False)``), and a missing or false ``dec4`` is round 6 as
tier 1 ran it (``Twin6``, tree ``e3d828c``), byte for byte. New random draws come from their own streams, so turning
one switch off leaves the others' draws where they were.

1. **Failures and the robots' routine** (``failures``; digital-alloy-lab issue 274's failed vs. abandoned work):

   * *Every station keeps failing after it has learned.* Round 4 fitted its learning curve as
     ``p = 0.10 + 0.90 P0 exp(-n / N_L)`` (``round4.fit_learning``: a mature run fails 10 % of the time), but its
     engine draws ``P0 exp(-n / N_L)``, which falls to zero, and the partners and BYU's core facilities never fail.
     Round 6b adds the fit's floor back (``FLOOR``): 0.10 for process and fabrication steps, a third of that (0.03)
     for instruments, as round 4 scales them, at every station, in house or not. A failed step is redone at once
     (round 4's routine in ``_route``: rebooked from the end of the failed job, its fee charged again), so a failed
     partner build waits for that partner's next slot.
   * *The atomizer: a cause, a diagnosis, then redo or stop* (``Campaign6b._do_powder``; issue 274's
     ``benchmarks/twin-failures/failures.py`` on DAL branch ``claude/issue-274-20261126-0642`` at ``c368698``, which
     built this on round 3 of this twin). A failed run is ``transient`` (Ax's ``FAILED``: the physics' chance part,
     ``P_CHANCE`` = 0.06, and round 4's learning-curve failures) or ``intrinsic`` (Ax's ``ABANDONED``: its inputs, a
     cold melt from a liquidus error, flooding, copper above 1300 degC, the 400 cm3 crucible's longer pour). The run's
     own camera and the weighed collection cup show the failure as it ends; the lab reads its cause right 80 % of the
     time (``FAIL['diag_acc']``, issue 274's assumption). Read as transient, the run is **redone** once at the same
     settings with a new charge cup (shop, doser, metal and consumables); read as intrinsic, or when the redo fails
     too, the lot is **stopped** ("abandoned at atomize"): its other cups are not poured (scrapped), and what it made
     comes back with a per-run ledger for the policy to start another experiment. The optimizers' atomize node no
     longer trains on runs read as transient (``measured['yield_node']``; ``FAILED``: no data); runs read as
     intrinsic stay in it as measured zeros, the viability data the node's P(in-cut yield > 3 %) already uses
     (issue 274's Nov 26 benchmarks: a failure model matters more than the status). Issue 274's damage rule (one
     transient failure in six stops the atomizer for a median 14 days) is left out: at the automated lab's derived
     24/7 cycle it would keep the atomizer down for most of the two years, which the cycle's own assumptions (rules
     added after Nov 13) rule out; round 4's breakdowns stay.

2. **Seeding** (``seeding``): a campaign starting on a new alloy family first needs a literature search to choose
   its seed set (issue 275's three-way mix: baselines, literature picks, space-filling picks). Each campaign's first
   experiment waits for it: ``SEED['weeks']`` (a 4-week median, lognormal spread 0.35, drawn per seed and campaign,
   the same in both labs), half a graduate student's time, booked as labour (``SEED``). Simulations and the HPC
   stream run meanwhile, and stock is ordered. The initial experiments themselves are the policies' first designs as
   before (the reference alloys, then space-filling picks: ``policies2.BOFN.N_INIT``), paid like any experiment.

3. **EBSD at a 70 deg tilt** (``ebsd``): a polished section is imaged flat first (secondary and backscattered
   electrons, EDS: the pores and cracks), then tilted to 70 deg for EBSD (the grain size and equiaxed share the
   aluminium network's section node uses): a separate set-up (pre-tilted holder, working distance, detector in,
   pattern-centre calibration) with its own time (``EBSD``). The EBSD booking goes to BYU's Microscopy Center until
   the lab's own EBSD detector is online, which arrives about six weeks after its SEM (``round4.BUILD``); round 6
   booked both in one hour on the in-house SEM from the day the SEM was on.

4. **Measurement noise where it was missing** (``noise``): see ``NOISE``.

The fifth request (say plainly why each lab stops, waits or keeps spending) is answered from the rows
(``out/twin6/checks/why6.md``) and ``why6b`` in each row.

Everything is simulated.
"""
from __future__ import annotations

import math

import numpy as np

from twin import campaign as C
from twin import round4 as R4
from twin import round6 as R6
from twin import spaces, supply

H, WEEK = 24.0, 168.0

NOTES6B = dict(t="2026-12-05", pr=427, by="sgbaird",
               text="Notes from my Dec 4 meeting (round 5's video): 1. failures: when a run fails or exceeds a "
                    "threshold the robots need a different routine (redo it, or start another experiment), using "
                    "digital-alloy-lab issue 274's failed vs. abandoned work; 2. seeding: a campaign starting on a new "
                    "alloy family needs initial experiments or a literature search first, add that time and cost; "
                    "3. EBSD is collected at a 70 deg tilt, a separate setup from the other SEM signals; 4. noise: add "
                    "measurement noise where it is missing, and say where the synthetic function hasn't been "
                    "validated; 5. say plainly, for each lab, why it stops, waits or keeps spending",
               transcript="sgbaird/agent-staging@0f131df:for/vertical-cloud-lab/byu-vcl/"
                          "2026-12-05-dec4-meeting-twin-video/transcript.md (sha256 b3f056d3...)")

D4 = ("failures", "seeding", "ebsd", "noise")


def d4_of(opts) -> dict:
    """The Dec 4 switches a run's options ask for: ``{}`` (round 6 as tier 1 ran it) or every switch, on or off."""
    v = (opts or {}).get("dec4")
    if not v:
        return {}
    if v is True:
        return {k: True for k in D4}
    return {k: bool(v.get(k, True)) for k in D4}


# ------------------------------------------------------------------------------------------------- 1: failures
P_CHANCE = 0.06               # twin/physics.py atomize(): the failure chance at good settings (the rest is the inputs)
FLOOR = dict(process=R4.LEARN["P_MATURE"], instrument=R4.LEARN["P_MATURE"] * R4.P0_INSTRUMENT)
FAB_ROLES = {"utah_midi", "lpbf_3dpt", "utah_mxlab", "mines_x2"}          # builds and deposits at a partner or in house
NO_FLOOR = {"atomizer",       # its failures are its runs' own (twin/physics.py and Campaign6b._do_powder)
            "immersion",      # a 30-day coupon test: its readings are the result, nothing to redo
            "nsl", "valimet", "ames",   # a vendor's certificate or lot: delivered as ordered
            "robot", "operator",
            "hpc"}            # the simulation queue: a run that fails is the HPC stream's business, not a lab redo
FAIL = dict(diag_acc=0.8, redo=1,
            source="digital-alloy-lab issue 274, benchmarks/twin-failures (DAL branch claude/issue-274-20261126-0642 "
                   "@ c368698): causes split as twin/physics.py's law (0.06 chance, the rest the inputs); the lab "
                   "reads a failure's cause right 80 % of the time (assumed there); one rerun at the same settings, a "
                   "second failure abandons it ('retry'). The floor: round 4's own fit (fit_learning, p_mature 0.10), "
                   "instruments at a third (round 4's P0_INSTRUMENT)")


def floor_p(station: str, what: str = "") -> float:
    """The mature chance that a job at ``station`` fails and is redone (round 6b's floor under round 4's curve)."""
    role = station.split("@")[0]
    if role in NO_FLOOR or what.startswith("stage"):
        return 0.0
    return FLOOR["process"] if (role in R4.PROCESS or role in FAB_ROLES) else FLOOR["instrument"]


# ------------------------------------------------------------------------------------------------- 2: seeding
SEED = dict(weeks=4.0, sigma=0.35, hours_per_week=20.0, role="grad_student",
            source="stand-in: a literature search and the choice of a seed set for a new alloy family (DAL #275's "
                   "plan took baselines, an agent's literature picks and a space-filling pick) takes 2-8 weeks of half "
                   "a graduate student's time (median 4 weeks; Dec 4 meeting: 'very difficult and expensive'); "
                   "agent runs (Edison) are not priced")

# ------------------------------------------------------------------------------------------------- 3: EBSD
EBSD = dict(flat_h=0.5, setup_h=0.5, map_h=0.75,
            source="flat imaging 0.5 h (the in-house SEM's step, timelapse.STEPS sem 0.5 h); EBSD needs the section "
                   "at 70 deg to the beam (the standard geometry: Schwartz et al., Electron Backscatter Diffraction in "
                   "Materials Science, 2nd ed., 2009), a separate set-up (pre-tilted holder, working distance, "
                   "detector in, pattern-centre calibration; 0.5 h, assumed) and the map (0.75 h, "
                   "twin/instruments/ebsd.py SPEC)")

# ------------------------------------------------------------------------------------------------- 4: noise
NOISE: dict = {}


# ------------------------------------------------------------------------------------------------- facility
class Facility6b(R6.Facility6):
    """Round 6's facility with the failure floor (``FLOOR``) and the EBSD detector's own date."""

    def __init__(self, plan: str, seed: int, horizon_h: float, opts: dict | None = None):
        super().__init__(plan, seed, horizon_h, opts)
        self.d4 = d4_of(opts)
        self.kind = f"r6b_{self.lab}_{plan}"
        self.frng = np.random.default_rng([int(seed), 274, 62])
        self.floor_log = []                        # (t_end, campaign, station, what): jobs redone by the floor
        it = self.sched.get("items", {}).get("ebsd")
        self.ebsd_online_h = it["online_h"] if it else None   # None: no EBSD detector of its own (the core's only)

    def job_done(self, station: str, t_end: float, campaign: str, what: str) -> tuple:
        ok, t_next = super().job_done(station, t_end, campaign, what)
        if not self.d4.get("failures") or not ok:
            return ok, t_next
        p = floor_p(station, what)
        if p > 0 and self.frng.random() < p:
            self.floor_log.append((round(t_end, 2), campaign, station, what))
            return False, t_next
        return ok, t_next


# ------------------------------------------------------------------------------------------------- campaign
class Campaign6b(R6.Campaign6):
    """Round 6's campaign with the atomizer's redo-or-stop routine and EBSD as its own set-up."""

    def __init__(self, spec, policy, market, facility, horizon_h, lab="vertical"):
        super().__init__(spec, policy, market, facility, horizon_h, lab=lab)
        self.d4 = getattr(facility, "d4", {})
        self._frng = np.random.default_rng([int(spec.seed), 274, 61, 1 if spec.key == "flaime_al" else 2])
        self.atom_ledger = []                      # every atomizer run: lot, slot, attempt, ok, cause, diagnosis, then
        self.lots_stopped = []                     # (t_h, lot, why, cups not poured)
        self.ebsd_log = []                         # (t_h, station of the EBSD booking)

    # ---------------------------------------------------------------------------------------- the atomizer's routine
    def _do_powder(self, a, now_h):
        if not self.d4.get("failures"):
            return super()._do_powder(a, now_h)
        did = self.design_id(a["design"])
        comp = self.designs[did]["composition"]
        proc = {v.name: a["design"][v.name] for v in spaces.ATOMIZER}
        n = int(a.get("runs", 1))
        al = self.key == "flaime_al"
        cm3, kg, run_h, extra, p_add = self.charge_plan(a)
        p_plan = float(C.Campaign.charge_plan(self, a)[4])         # the crucible plan's own risk (an input)
        R = self.fac.res.get("atomizer")
        p_learn = float(R.p_fail()) if (isinstance(R, R4.Resource4) and R.curve) else 0.0
        bill = supply.charge_bill(self.key, comp, kg * n)
        cons = dict(C.AL_RUN_CONSUMABLES if al else C.CU_RUN_CONSUMABLES)
        for k, q in extra.items():
            if k in supply.ITEMS:
                cons[k] = q
        one = supply.charge_bill(self.key, comp, kg)               # a redo's new cup
        for k, q in cons.items():
            if k == "bn_spray" and al:
                continue
            if k in supply.ITEMS:
                bill[k] = bill.get(k, 0.0) + q * n
                one[k] = one.get(k, 0.0) + q
        ready = self._materials(bill, now_h)
        lot_id = next(self.ids)
        tag = dict(design=did, node="powder", sample=f"L{lot_id}")
        cup_h = (2.5 if al else 1.0) * (kg / (C.AL_CHARGE_KG if al else C.CU_CHARGE_KG))
        steps = [("shop", cup_h * n), ("doser", 1.0 * n)]
        t = ready
        usd = 0.0
        runs = []
        TL = self.believed_liquidus(did)
        t_r, u = self._route(steps, t, "charge", tag=tag)
        usd += u
        t = t_r
        FR = self._frng
        stopped, scrap = None, 0
        for i in range(n):
            for att in range(1 + FAIL["redo"]):
                t_r, u = self._route([("atomizer", run_h)], t, "atomize", changeover=True,
                                     tag=dict(tag, run=len(runs)))
                usd += u
                t = t_r
                r = self.truth.atomize(comp, proc, TL, self.rng)
                by_add = False
                if p_add > 0 and not r["failed"] and self.rng.random() < p_add:
                    r = dict(r, failed=True, usable_frac=0.0)
                    by_add = True
                r["charge_g"] = kg * 1000.0
                r["crucible_cm3"] = cm3
                rec = dict(t=round(t, 2), lot=lot_id, design=did, slot=i, attempt=att, ok=not r["failed"])
                runs.append(r)
                if not r["failed"]:
                    self.atom_ledger.append(rec)
                    break
                if by_add:                         # round 4's learning curve (transient) or the crucible plan (input)
                    p_any = p_plan + p_learn - p_plan * p_learn
                    cause = "intrinsic" if FR.random() < p_plan / max(p_any, 1e-12) else "transient"
                else:
                    p_tw = min(float(r.get("p_fail", P_CHANCE)), 0.95)
                    cause = "intrinsic" if FR.random() < max(p_tw - P_CHANCE, 0.0) / max(p_tw, 1e-12) else "transient"
                diag = cause if FR.random() < FAIL["diag_acc"] else ("transient" if cause == "intrinsic"
                                                                    else "intrinsic")
                r["cause"], r["diag"] = cause, diag
                rec.update(cause=cause, diag=diag)
                if diag == "transient" and att < FAIL["redo"]:
                    rec["then"] = "redo"
                    self.atom_ledger.append(rec)
                    t1 = self._materials(dict(one), t)
                    t_r, u = self._route([("shop", cup_h), ("doser", 1.0)], max(t, t1), "charge",
                                         tag=dict(tag, redo=True))
                    usd += u
                    t = t_r
                    continue
                stopped = "read as caused by its inputs" if diag == "intrinsic" else "failed again after a redo"
                rec["then"] = "stop"
                self.atom_ledger.append(rec)
                break
            if stopped:
                scrap = n - i - 1
                self.lots_stopped.append((round(t, 2), lot_id, stopped, scrap))
                break
        steps2 = [("sieve", 0.75), ("psd", 0.25), ("byu_sem", 0.5)]
        if a.get("xrd"):
            steps2.append(("xrd", 0.75))
        if a.get("xrf"):
            steps2.append(("xrf", 0.5))
        if a.get("icp"):
            steps2.append(("byu_icpms", 0.1))
        t_r, u = self._route(steps2, t, "powder QC", tag=tag)
        usd += u
        self.charge(now_h, usd, "powder stations")
        good = [r for r in runs if not r["failed"]]
        cut_g = sum(kg * 1000 * r["usable_frac"] * r["cut_frac"] for r in good)
        if good:
            wts = np.array([r["usable_frac"] * r["cut_frac"] for r in good])
            wts = wts / wts.sum()
            true_comp = {e: float(sum(w * r["composition"].get(e, 0.0) for w, r in zip(wts, good)))
                         for e in set().union(*[r["composition"] for r in good])}
            d50 = float(sum(w * r["d50_um"] for w, r in zip(wts, good)))
            ox = float(sum(w * r["oxygen_ppm"] for w, r in zip(wts, good)))
            sat = float(sum(w * r["satellite_frac"] for w, r in zip(wts, good)))
            carbon = float(sum(w * r.get("carbon_ppm", 0) for w, r in zip(wts, good)))
        else:
            true_comp, d50, ox, sat, carbon = dict(comp), float("nan"), float("nan"), float("nan"), 0.0
        self._lot_truth[lot_id] = dict(composition=true_comp, oxygen_ppm=ox, satellite_frac=sat, carbon_ppm=carbon,
                                       runs=runs, reuse=0.0, crucible_cm3=cm3)
        meas = dict(runs=len(runs), failed_runs=len(runs) - len(good), cut_g=cut_g, crucible_cm3=cm3)
        smp = self._lsample(lot_id, did)
        y = self._m("yield", smp)
        meas["yield"] = y
        # the atomize node's data: runs read as transient are FAILED (no data); the rest, failed or not, count
        ch_all = sum(r["charge_g"] for r in runs)
        ch_node = sum(r["charge_g"] for r in runs if not (r["failed"] and r.get("diag") == "transient"))
        cy = (y or {}).get("cut_yield_frac")
        meas["yield_node"] = (dict(y, cut_yield_frac=float(cy) * ch_all / ch_node, runs_counted=ch_node / (kg * 1000))
                              if (ch_node > 0 and cy is not None) else None)
        meas["ledger"] = [dict(slot=x["slot"], attempt=x["attempt"], ok=x["ok"], diag=x.get("diag"),
                               then=x.get("then")) for x in self.atom_ledger if x["lot"] == lot_id]
        meas["redos"] = sum(1 for x in meas["ledger"] if x["then"] == "redo")
        meas["abandoned"] = dict(node="atomize", why=stopped, cups_not_poured=scrap) if stopped else None
        if good:
            meas["cut_g"] = float(max(y.get("cut_g", cut_g), 0.0))
            psd = self._m("psd", smp)
            sem = self._m("sem_powder", smp)
            eds = self._m("eds", smp)
            meas.update(psd=psd, sem=sem, d50_um=psd.get("d50_um"), cut_frac=psd.get("cut_frac"),
                        oxygen_ppm=ox * math.exp(self.rng.normal(0, 0.1)), eds=eds.get("comp"), eds_lod=eds.get("lod"))
            if a.get("xrd"):
                meas["xrd"] = self._m("xrd_powder", smp)
            if a.get("xrf"):
                meas["xrf"] = self._m("xrf", smp).get("comp")
            if a.get("icp"):
                meas["icp"] = self._m("icpms", smp).get("comp")
        else:
            meas.update(d50_um=None, cut_frac=None, oxygen_ppm=None, eds=None)
        self._emit(t_r, dict(type="lot", id=lot_id, design=did, measured=meas, proc=proc, into=a.get("into")))
        return True

    # ---------------------------------------------------------------------------------------- EBSD at 70 deg
    def _ebsd_route(self, t_h) -> str:
        """Where an EBSD map is booked: the lab's own SEM once its EBSD detector is online (the role then routes to
        whichever returns first), else BYU's Microscopy Center."""
        on = getattr(self.fac, "ebsd_online_h", None)
        if on is not None and t_h >= on and "byu_sem@vcl" in self.fac.res:
            return "byu_sem"
        return "=byu_sem"

    def _do_section(self, a, now_h):
        """Round 1's section, with the SEM work as two set-ups: flat imaging (SE, BSE, EDS: pores and cracks), then
        EBSD at a 70 deg tilt (``EBSD``)."""
        if not self.d4.get("ebsd"):
            return super()._do_section(a, now_h)
        al = self.key == "flaime_al"
        if al:
            B = self.builds.get(a.get("build"))
            if B is None or B.get("_sectioned"):
                return False
            B["_sectioned"] = True
            pt = self._part_truth[a["build"]]
            i = int(a.get("cube", pt["bars_at"]))
            part, did = pt["parts"][min(i, len(pt["parts"]) - 1)], B["design"]
            key = ("build", a["build"])
        else:
            D = self.deposits.get(a.get("deposit"))
            if D is None or D.get("_sectioned"):
                return False
            D["_sectioned"] = True
            pt = self._part_truth[a["deposit"]]
            i = int(a.get("block", 0))
            part, did = pt["parts"][min(i, len(pt["parts"]) - 1)], D["design"]
            key = ("deposit", a["deposit"])
        tag = dict(design=did, node="section", sample=("B" if al else "D") + str(key[1]))
        t_r, usd = self._route([("prep", 1.5), ("byu_sem", EBSD["flat_h"])], now_h, "section", tag=tag)
        er = self._ebsd_route(t_r)
        t_r, u = self._route([(er, EBSD["setup_h"] + EBSD["map_h"])], t_r, "section (EBSD, 70 deg)",
                             tag=dict(tag, node="section_ebsd"))
        usd += u
        self.ebsd_log.append((round(t_r, 2), self._last_route[-1][1] if self._last_route else er))
        steps = [("hardness", 0.25)]
        if a.get("xrd") or not al:
            steps.append(("xrd", 0.75))
        t_r, u = self._route(steps, t_r, "section", tag=tag)
        usd += u
        self.charge(now_h, usd + 30.0, "section (mount, polish, SEM, EBSD at 70 deg, HV)")
        smp = self._psample(part, did)
        meas = dict(sem=self._m("sem_section", smp), ebsd=self._m("ebsd", smp), vickers=self._m("vickers", smp),
                    index=i)
        if a.get("xrd") or not al:
            meas["xrd"] = self._m("xrd_part", smp)
        self._emit(t_r, dict(type="section", key=key, design=did, measured=meas))
        return True


# ------------------------------------------------------------------------------------------------- seeding
class SeedGate:
    """A campaign's policy behind its literature search: asked before ``until_h``, it proposes nothing (the day is
    marked ``seeding`` in the twin's daily log); after, it is the policy itself."""

    def __init__(self, inner, until_h: float, tw, key: str):
        self.inner, self.until_h, self.tw, self.key = inner, float(until_h), tw, key

    def propose(self, v, n_free):
        if v["now_h"] + 1e-9 < self.until_h:
            self.tw._day(self.key, v["now_h"])["seeding"] = 1
            return []
        return self.inner.propose(v, n_free)

    def __getattr__(self, name):
        if name in ("inner", "until_h", "tw", "key") or name.startswith("__"):
            raise AttributeError(name)
        return getattr(self.inner, name)


# ------------------------------------------------------------------------------------------------- the twin
class Twin6b(R6.Twin6):
    """Round 6 with the Dec 4 notes (``D4``)."""
    FAC = Facility6b
    CAMP = Campaign6b

    def __init__(self, specs: dict, policies: dict, plan="parallel", seed=0, horizon_days=730,
                 scenario="historical", opts=None, pol_names=None):
        super().__init__(specs, policies, plan=plan, seed=seed, horizon_days=horizon_days, scenario=scenario,
                         opts=opts, pol_names=pol_names)
        self.d4 = d4_of(opts)
        self.seeding = {}
        if self.d4.get("seeding"):
            from twin import econ as E
            for i, (k, c) in enumerate(self.campaigns.items()):
                rs = np.random.default_rng([int(seed), 275, 63, i])
                weeks = SEED["weeks"] * math.exp(rs.normal(0.0, SEED["sigma"]))
                until = weeks * WEEK
                hours = weeks * SEED["hours_per_week"]
                self.seeding[k] = dict(weeks=round(weeks, 3), until_h=round(until, 2), hours=round(hours, 1),
                                       usd=round(hours * E.hourly(SEED["role"]), 2))
                c.policy = SeedGate(c.policy, until, self, k)

    # ------------------------------------------------------------------------------------------ money: the search
    def _spend_events(self):
        if getattr(self, "_spend_ev", None) is not None:
            return self._spend_ev
        camps, lab, basis = super()._spend_events()
        if self.seeding:
            for k, s in self.seeding.items():
                if s["until_h"] <= self.h + 1e-9:
                    lab["labour"].append((s["until_h"], s["usd"]))
            lab["labour"].sort()
            basis["seeding_usd"] = round(sum(s["usd"] for s in self.seeding.values() if s["until_h"] <= self.h), 2)
        return self._spend_ev

    # ------------------------------------------------------------------------------------------ reports
    def report6(self) -> dict:
        r = super().report6()
        if self.seeding:
            _seed_causes(self, r["idle"])
        r["dec4"] = report6b(self)
        return r


def _seed_causes(tw, idle):
    """Days of an idle stretch inside a campaign's literature search are 'seeding', not 'policy waiting'."""
    for k, groups in idle["stretches"].items():
        D = tw.daily[k]
        for items in groups.values():
            for it in items:
                n = sum(1 for d in range(it["start_d"], it["end_d"]) if (D.get(d) or {}).get("seeding"))
                if not n:
                    continue
                cs = dict(it["causes"])
                for c in ("policy waiting", "policy waiting (results in flight)"):
                    m = min(n, cs.get(c, 0))
                    if m:
                        cs[c] -= m
                        n -= m
                        cs["seeding (literature search)"] = cs.get("seeding (literature search)", 0) + m
                cs = {c: v for c, v in cs.items() if v}
                it["causes"] = cs
                it["cause"] = max(cs.items(), key=lambda kv: kv[1])[0] if cs else "?"
                it["flag"] = bool(it["flag"] and it["cause"].startswith("policy waiting"))


def report6b(tw) -> dict:
    """What the Dec 4 switches did in one run: the failures (atomizer runs by cause and diagnosis, redos, lots
    stopped; jobs redone by the floor, by station), the literature searches, and where the EBSD maps were made."""
    F = tw.fac4
    out = dict(switches=tw.d4, note=NOTES6B["t"])
    if tw.d4.get("failures"):
        camps = {}
        for k, c in tw.campaigns.items():
            L = [x for x in c.atom_ledger if x["t"] < tw.h]
            fl = [x for x in L if not x["ok"]]
            camps[k] = dict(runs=len(L), failed=len(fl),
                            transient=sum(1 for x in fl if x.get("cause") == "transient"),
                            intrinsic=sum(1 for x in fl if x.get("cause") == "intrinsic"),
                            read_right=sum(1 for x in fl if x.get("cause") == x.get("diag")),
                            redos=sum(1 for x in fl if x.get("then") == "redo"),
                            redos_ok=sum(1 for x in L if x["attempt"] > 0 and x["ok"]),
                            lots_stopped=sum(1 for x in c.lots_stopped if x[0] < tw.h),
                            stopped_inputs=sum(1 for x in c.lots_stopped if x[0] < tw.h and "inputs" in x[2]),
                            cups_not_poured=sum(x[3] for x in c.lots_stopped if x[0] < tw.h))
        by_st = {}
        for t, k, st, what in F.floor_log:
            if t < tw.h:
                d = by_st.setdefault(st, {})
                d[k] = d.get(k, 0) + 1
        out["failures"] = dict(atomizer=camps, floor_redos=by_st,
                               floor_redos_total=sum(sum(v.values()) for v in by_st.values()),
                               floor=FLOOR, diag_acc=FAIL["diag_acc"], redo=FAIL["redo"])
    if tw.d4.get("seeding"):
        out["seeding"] = {k: dict(v, until_d=round(v["until_h"] / H, 2)) for k, v in tw.seeding.items()}
    if tw.d4.get("ebsd"):
        out["ebsd"] = dict(online_d=None if F.ebsd_online_h is None else round(F.ebsd_online_h / H, 2),
                           maps={k: dict(total=sum(1 for t, _ in c.ebsd_log if t < tw.h),
                                         in_house=sum(1 for t, s in c.ebsd_log if t < tw.h and s.endswith("@vcl")))
                                 for k, c in tw.campaigns.items()}, hours=EBSD)
    if tw.d4.get("noise"):
        out["noise"] = sorted(NOISE)
    return out
