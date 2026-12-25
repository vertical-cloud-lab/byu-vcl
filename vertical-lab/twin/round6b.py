"""Round 6b of the twin: round 6 with Sterling's Dec 4 notes (PR 427, 2026-12-05).

Sterling and a student watched round 5's video (PR 428) on 2026-12-04; the redacted transcript was staged at
``sgbaird/agent-staging@0f131df`` (``for/vertical-cloud-lab/byu-vcl/2026-12-05-dec4-meeting-twin-video/``). His ping
on PR 427 asked for five things. Four change the model, and answering the fifth found a fifth change (``queue``, below);
each is a switch of ``opts['dec4']`` (``D4``): ``True`` turns all five on, a dict turns single ones off
(``dict(ebsd=False)``), and a missing or false ``dec4`` is round 6 as tier 1 ran it (``Twin6``, tree ``e3d828c``), byte
for byte. New random draws come from their own streams, so turning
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
   the same in both labs), half a graduate student's time, booked as labour (``SEED``). Until it ends the policy
   proposes nothing, not even a simulation; the HPC stream, the build-out and the stock rules carry on as before. The
   initial experiments themselves are the policies' first designs as before (the reference alloys, then
   space-filling picks: ``policies2.BOFN.N_INIT``), paid like any experiment.

3. **EBSD at a 70 deg tilt** (``ebsd``): a polished section is imaged flat first (secondary and backscattered
   electrons, EDS: the pores and cracks), then tilted to 70 deg for EBSD (the grain size and equiaxed share the
   aluminium network's section node uses): a separate set-up (pre-tilted holder, working distance, detector in,
   pattern-centre calibration) with its own time (``EBSD``). The EBSD booking goes to BYU's Microscopy Center until
   the lab's own EBSD detector is online, which arrives about six weeks after its SEM (``round4.BUILD``); round 6
   booked both in one hour on the in-house SEM from the day the SEM was on.

4. **Noise where it was missing** (``noise``; the audit: ``out/twin6/checks/noise6.md``): the same powder made the same
   part every time, the in-house instruments never drifted, a poured run's usable powder was fixed by its superheat,
   and a purchased gas-atomized lot was read exactly. Round 6b adds build-to-build and deposit-to-deposit scatter
   (drawn once per part, so repeat readings of one part agree but two builds of one design don't), a weekly offset
   per instrument shared by everything it reads that week, a beta scatter on a run's usable fraction, and a gas lot's
   reading errors and lot-to-lot scatter (``NOISE``, sizes and sources). The simulators' errors are still redrawn at
   every call (``NOISE['not_done']``).

5. **The fifth request** (say plainly why each lab stops, waits or keeps spending) is answered from tier 1's rows
   (``out/twin6/checks/why6.md``, made by ``why6.py`` beside it) and, for round 6b's runs, ``r6['dec4']`` in each row.
   It found that tier 1's labs never stop, and that their queues ran on without limit (``queue``): an action is no
   longer admitted while a station its kind uses is booked more than four weeks ahead (``QUEUE``).

**The supply limit** (``SUPPLY``; not a Dec 4 switch: ``opts['supply']``, off unless given) is the queue rule's twin
for stock: a lot or a blend screen is not admitted while metal it needs is to come from an order already open that
arrives more than four weeks out (or the item's quoted lead, if longer). The Dec 4 pilot's lean run waited ten months
for metal.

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

NOTES6B = dict(t="2026-12-05", pr=427, by="sgbaird", comment=7441825191,
               text="Notes from my Dec 4 meeting (round 5's video): 1. failures: when a run fails or exceeds a "
                    "threshold the robots need a different routine (redo it, or start another experiment), using "
                    "digital-alloy-lab issue 274's failed vs. abandoned work; 2. seeding: a campaign starting on a new "
                    "alloy family needs initial experiments or a literature search first, add that time and cost; "
                    "3. EBSD is collected at a 70 deg tilt, a separate setup from the other SEM signals; 4. noise: add "
                    "measurement noise where it is missing, and say where the synthetic function hasn't been "
                    "validated; 5. say plainly, for each lab, why it stops, waits or keeps spending",
               transcript="sgbaird/agent-staging@0f131df:for/vertical-cloud-lab/byu-vcl/"
                          "2026-12-05-dec4-meeting-twin-video/transcript.md (sha256 b3f056d3...)")

D4 = ("failures", "seeding", "ebsd", "noise", "queue")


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
# What round 6 left without scatter (the audit: out/twin6/checks/noise6.md). The same powder always made the same part
# (``AlTruth.build`` and ``CuTruth.deposit`` take ``rng`` and never draw from it), the in-house instruments never
# drifted, a run's usable powder was fixed by its superheat, and a purchased gas-atomized lot was read exactly. Each
# addition draws from its own stream (``Campaign6b._nrng``, or a stateless one per instrument and week), so the other
# switches' draws stay where they were. The sizes are assumptions unless a source is given; none has been fitted to
# the lab's own parts or instruments.
NOISE = {
    "part": dict(porosity=0.25, crack=0.20, grain=0.10, strength=0.025, elongation=0.12, corrosion_rate=0.15,
                 attack=0.25, eb_mV=20.0,
                 what="build-to-build and deposit-to-deposit scatter, drawn once per part (lognormal factors on its "
                      "porosity, crack density and grain size, which strength and corrosion then follow; residual "
                      "factors on yield and tensile strength, elongation, corrosion rate and attack; Eb in mV)",
                 source="assumed; the size of LPBF build-to-build scatter is backed qualitatively by the AlSi10Mg "
                        "round robin (Schneider et al. 2022) and Sandia's multi-plate study (OSTI 1477942)"),
    "drift": dict(per="instrument and calendar week",
                  rel={"tensile": ("ys_MPa", "uts_MPa", 0.015), "tensile_hot": ("ys_MPa", "uts_MPa", 0.015),
                       "pip": ("ys_MPa", "uts_MPa", 0.015), "vickers": ("hv", None, 0.02),
                       "nanoindent": ("H_GPa", "E_GPa", 0.02), "psd": ("d50_um", "d10_um", 0.015),
                       "immersion": ("rate30_um_yr", None, 0.07)},
                  add={"density": ("rel_density", 0.0003), "corrosion_screen": ("ocp_mV", 7.0)},
                  what="a session offset shared by every reading an instrument makes in a calendar week (relative "
                       "SD on the named outputs, d90 with d50 and Eb, Erp with OCP; absolute for density and "
                       "potentials)",
                  source="assumed, of the order of the reproducibility in ASTM E8 (tensile, unconfirmed), ASTM E384 "
                         "(Vickers) and ISO 13320 (laser diffraction: CV under 3 % at x50); density and potentials "
                         "assumed"),
    "usable": dict(sd=0.10, what="a poured atomizer run's usable fraction scatters about the superheat's value "
                                 "(beta distribution, SD 0.10 absolute)",
                   source="the lab's own runs (DAL PR 286 runs.csv): 91 %, 75 % and about half among runs that "
                          "poured; SD assumed"),
    "gas_lot": dict(d50=0.03, cut=0.02, recovery=0.05, oxygen=0.20, satellites=0.20,
                    what="a purchased gas-atomized lot: its d50 and in-cut fraction read with error (CV 3 %, "
                         "SD 0.02), its recovery (0.95) and its oxygen and satellites scatter lot to lot, and its "
                         "d50 is kept as the lot's truth (round 6 dropped it, so its parts used 35 or 60 um)",
                    source="ISO 13320 (d50 repeatability); the rest assumed"),
    "not_done": "the simulators' errors (TC-Python, AM Module, heat flow) are still drawn afresh at every call, so "
                "averaging repeated calls on one composition recovers the truth; a fixed error field over "
                "composition is left for later (noise6.md)",
}


# ------------------------------------------------------------------------------------------------- 5: the queue
# Item 5's answer found this (out/twin6/checks/why6.md, section 8): in tier 1, 380 of 384 campaign runs booked steps
# that start after day 730, 1.17 million bookings in all, the latest on day 77,218, nearly all copper's blend screens
# in the automated lab. Round 5's admission rule (``Campaign5.gate_ok``) checks only the gating station (the MX-Lab's
# slot); the steps after it (the in-house SEM, prep, hardness, the robot and the operator) queue without limit, and
# with money no longer limiting them (round 6) nothing stopped the queue. Each step is paid when it is booked, at the
# partner's price for its date, so one run spent $60.6M on copper. A lab doesn't book years of work ahead: it starts
# something else. So an action is not admitted while a role its kind's routes have used (the atomizer, a printer, the
# SEM ...) has no station that, with its helpers (the robot cell's transfer, an operator), is booked less than
# ``QUEUE['max_d']`` days ahead by other work (the policy is told "capacity" and proposes again later; a partner's own
# lead time doesn't count). Sterling's note 1 asks for this routine too, read as a time threshold: "when a run fails or
# exceeds a threshold, the robots need a different routine (redo it, or start another experiment)".
QUEUE = dict(max_d=28.0,
             source="assumed: about a month of booked work ahead of any station, a lab's planning horizon; tier 1 "
                    "booked up to 211 years ahead. Each role is probed with its step's own hours (a shorter probe "
                    "slips into the gaps between booked jobs; at most a working day's 8 h on a day calendar, as "
                    "_route books it) at every station that could take it now (a station that came online since, "
                    "such as the lab's own MX-Lab, counts), with that station's helpers (the robot cell's transfer, "
                    "an operator), which must be free at the same start")

# ------------------------------------------------------------------------------------------------- the supply limit
# The queue rule's twin for supply (not a Dec 4 switch: ``opts['supply'] = dict(max_d=...)``, off unless given; see
# twin/bench6.py). A lab doesn't start a lot whose metal is months away: in the Dec 4 pilot's lean run of the automated
# lab (seed 0) a charge admitted on day 351 got its metal on day 664, because round 5's lean rule (``Stores.ensure``)
# queues every charge behind the open order it draws on, however late that order runs. With the limit on, a lot
# (``powder``, a new one or a top-up) or a copper blend screen (``blend_ded``) is not admitted while an item its bill
# needs is short on hand and is to come from an order already open that arrives more than ``max_d`` days from now, or
# more than the item's quoted lead (``supply.Item.lead_days``) if that is longer; the policy is told "capacity" and
# proposes again later. An item that needs a new order is never refused: the lab orders at its quoted lead as round 5's
# lean rule does (refusing it would leave it never ordered, since lean stock orders only for a charge, and several
# items are quoted at more than four weeks: the atomizer's plates 56 days, nozzles and crucibles 49). The probe reads
# the stores only: it places no order, consumes nothing and draws no random number, and its readiness is the engine's
# own (``Stores.ensure``: the earliest open order's arrival when the stock on hand is short but open orders cover the
# bill).
SUPPLY = dict(max_d=28.0, kinds=("powder", "blend_ded"),
              source="assumed: the queue rule's four weeks (``QUEUE``), or an item's quoted lead if longer; the "
                     "Dec 4 pilot's lean run (out/twin6/checks/dec4_pilot) waited up to 313 days for aluminium's "
                     "metal and 346 for copper's")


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
        self._nrng = np.random.default_rng([int(spec.seed), 276, 64, 1 if spec.key == "flaime_al" else 2])
        self._drift = {}                           # (instrument, week) -> offsets
        self._t_route = 0.0                        # when the latest route ended: a measurement's session
        self.noise_n = dict(parts=0, sessions=0, runs=0, gas_lots=0)
        self._gate_kind = None                     # the action the admission rule was last asked about
        self._kind_st = {}                         # action kind -> {role: (stations its routes used, step hours)}
        self._qcache = (None, None, None)          # (now_h, kind, admitted)
        self.queue_refused = {}                    # action kind -> times not admitted for a long queue
        self.supply_opt = (getattr(facility, "opts", None) or {}).get("supply") or None   # the supply limit, or None
        self.supply_refused = {}                   # action kind -> times not admitted for metal on a late order

    # ---------------------------------------------------------------------------------------- noise (switch 4)
    def _route(self, steps, ready_h, what, changeover=False, tag=None, handles=None):
        t, usd = super()._route(steps, ready_h, what, changeover=changeover, tag=tag, handles=handles)
        self._t_route = t
        self._qcache = (None, None, None)          # a booking changes the queues
        if self._gate_kind is not None and self._last_route and not what.startswith("stage"):
            # (the scale-up stages book from the twin's own tick, not from an admitted action)
            d = self._kind_st.setdefault(self._gate_kind, {})
            hrs = {}
            for role, h in steps:
                hrs[role.lstrip("=")] = max(hrs.get(role.lstrip("="), 0.0), float(h))
            for role, st in self._last_route:
                sts, h0 = d.get(role, (set(), 0.0))
                sts.add(st)
                d[role] = (sts, max(h0, hrs.get(role, 0.0)))
        return t, usd

    # ---------------------------------------------------------------------------------------- the queue (switch 5)
    def _queue_key(self, a, now_h):
        """What the queue rule files the roles of an action's routes under (``_kind_st``): its kind. Round 8's
        ``a7.routes`` (``Campaign6c._queue_key``) adds the action's gating role."""
        return a.get("kind")

    def gate_ok(self, a, now_h) -> bool:
        """Round 5's admission rule, and (``queue``) no action while a role its kind's routes used has no station
        that, with its helpers, is booked less than ``QUEUE['max_d']`` days ahead (other bookings only: a partner's
        own lead time doesn't count)."""
        kind = a.get("kind")
        qk = self._queue_key(a, now_h)
        self._gate_kind = qk
        ok = super().gate_ok(a, now_h)
        if ok and self.d4.get("queue"):
            if self._qcache[0] == now_h and self._qcache[1] == qk:
                ok = self._qcache[2]
            else:
                lim, F = QUEUE["max_d"] * H, self.fac
                ok = True
                for role, (sts, h) in sorted(self._kind_st.get(qk, {}).items()):
                    ks = [k for k in F.cands(role, now_h) if k in F.res] or sorted(k for k in sts if k in F.res)
                    if ks and not any(_joint_wait(F, k, now_h, _probe_h(F.res[k], h), self.key) <= lim for k in ks):
                        ok = False
                        break
                self._qcache = (now_h, qk, ok)
            if not ok:
                self.queue_refused[kind] = self.queue_refused.get(kind, 0) + 1
        if ok and getattr(self, "supply_opt", None) and kind in SUPPLY["kinds"] and not self._supply_ok(a, now_h):
            self.supply_refused[kind] = self.supply_refused.get(kind, 0) + 1
            ok = False
        return ok

    # ---------------------------------------------------------------------------------------- the supply limit
    def _supply_bill(self, a) -> dict:
        """The stock items the action's ``_materials`` call would draw, built as ``_do_powder`` and ``_do_blend_ded``
        build the bill, without registering the design (``design_id`` would take a new id for an unseen one)."""
        kind = a.get("kind")
        d = a.get("design")
        if not isinstance(d, dict):
            return {}
        comp0 = {e: round(d.get(e, 0.0), 3) for e in self.space.elements}
        i = getattr(self, "_dindex", {}).get(tuple(sorted(comp0.items())))
        rec = self.designs.get(i) if i is not None else None
        comp = rec["composition"] if rec is not None else self.space.composition(comp0)
        if kind == "blend_ded":
            if self.key != "onr_cu":
                return {}
            bill = {}
            for el, w in comp.items():
                it = self.BLEND_ITEMS.get(el)
                if it and w > 0:
                    bill[it] = bill.get(it, 0.0) + 0.3 * w / 100.0
            bill["ded_substrate"] = 0.25
            return bill
        n = int(a.get("runs", 1))
        al = self.key == "flaime_al"
        _, kg, _, extra, _ = self.charge_plan(a)          # pure: the crucible's charge, no random number
        bill = supply.charge_bill(self.key, comp, kg * n)
        cons = dict(C.AL_RUN_CONSUMABLES if al else C.CU_RUN_CONSUMABLES)
        for k, q in extra.items():
            if k in supply.ITEMS:
                cons[k] = q
        for k, q in cons.items():
            if k == "bn_spray" and al:
                continue
            if k in supply.ITEMS:
                bill[k] = bill.get(k, 0.0) + q * n
        if "graphite_crucible" in bill:            # round 6: wear is on the coated crucible (Campaign6._materials)
            bill[R6.ITEM.key] = bill.pop("graphite_crucible")
        return bill

    def _supply_ok(self, a, now_h) -> bool:
        """The supply limit (``SUPPLY``): False if an item of the action's bill is short on hand and is to come from
        an order already open that arrives more than ``max_d`` days from now (or the item's quoted lead, if longer).
        Reads the stores only: no order, no consumption, no random number."""
        bill = self._supply_bill(a)
        if not bill:
            return True
        day = now_h / H
        lim = float(self.supply_opt.get("max_d", SUPPLY["max_d"]))
        S = self.stores
        arr = {}
        for o in S.orders:
            if o.item in bill:
                arr.setdefault(o.item, []).append(o)
        for key, q in bill.items():
            os_ = arr.get(key, [])
            oh = sum(o.qty for o in os_ if o.arrival_day <= day) - S.stock.get(("used", key), 0.0)   # Stores.on_hand
            if oh >= q - 1e-12:
                continue
            pend = [o for o in os_ if o.arrival_day > day]
            if oh + sum(o.qty for o in pend) < q - 1e-12:
                continue                            # a new order at the quoted lead: never refused
            it = supply.ITEMS.get(key)
            if min(o.arrival_day for o in pend) - day > max(lim, it.lead_days if it is not None else 0.0) + 1e-9:
                return False
        return True

    def _m(self, name, sample, **kw):
        out = super()._m(name, sample, **kw)
        if not self.d4.get("noise") or not isinstance(out, dict):
            return out
        D = NOISE["drift"]
        if name not in D["rel"] and name not in D["add"]:
            return out
        wk = int(max(self._t_route, 0.0) // WEEK)
        off = self._drift.get((name, wk))
        if off is None:
            names = sorted(set(D["rel"]) | set(D["add"]))
            rs = np.random.default_rng([int(self.spec.seed), 277, 1 if self.key == "flaime_al" else 2,
                                        names.index(name), wk])
            off = float(rs.normal())
            self._drift[(name, wk)] = off
            self.noise_n["sessions"] += 1
        out = dict(out)
        if name in D["rel"]:
            a, b, sd = D["rel"][name]
            f = math.exp(sd * off)
            keys = [a] + ([b] if b else []) + (["d90_um"] if name == "psd" else [])
            for k in keys:
                if isinstance(out.get(k), (int, float)):
                    out[k] = float(out[k]) * f
        else:
            k, sd = D["add"][name]
            keys = [k] + (["Eb_mV", "Erp_mV"] if name == "corrosion_screen" else [])
            for kk in keys:
                if isinstance(out.get(kk), (int, float)):
                    out[kk] = float(out[kk]) + sd * off
            if name == "density" and isinstance(out.get(k), float):
                out[k] = min(out[k], 1.0)
        return out

    def _part_noise(self, part) -> dict:
        """The part's own scatter, drawn once (stored with the part, so every reading of it sees the same part)."""
        nz = part.get("_n6b")
        if nz is None:
            P, R = NOISE["part"], self._nrng
            nz = dict(por=math.exp(R.normal(0.0, P["porosity"])), crack=math.exp(R.normal(0.0, P["crack"])),
                      grain=math.exp(R.normal(0.0, P["grain"])), ys=math.exp(R.normal(0.0, P["strength"])),
                      el=math.exp(R.normal(0.0, P["elongation"])), rate=math.exp(R.normal(0.0, P["corrosion_rate"])),
                      attack=math.exp(R.normal(0.0, P["attack"])), eb=float(R.normal(0.0, P["eb_mV"])))
            part["_n6b"] = nz
            self.noise_n["parts"] += 1
        return nz

    def _psample(self, part, did, hot=False):
        if not self.d4.get("noise"):
            return super()._psample(part, did, hot=hot)
        nz = self._part_noise(part)
        p2 = dict(part)
        if isinstance(p2.get("porosity"), (int, float)):
            cap = 0.5 if self.key == "flaime_al" else 0.4
            p2["porosity"] = min(float(p2["porosity"]) * nz["por"], cap)
            p2["rel_density"] = 1.0 - p2["porosity"]
        if isinstance(p2.get("pores"), dict):
            p2["pores"] = {k: (v * nz["por"] if isinstance(v, (int, float)) else v) for k, v in p2["pores"].items()}
        if isinstance(p2.get("crack_density"), (int, float)):
            p2["crack_density"] = float(p2["crack_density"]) * nz["crack"]
        if isinstance(p2.get("grain_um"), (int, float)):
            p2["grain_um"] = float(p2["grain_um"]) * nz["grain"]
        smp = dict(p2, campaign=self.key, design=self.designs[did]["composition"])

        def _str(d):
            d = dict(d)
            for k in ("ys_MPa", "uts_MPa"):
                if isinstance(d.get(k), (int, float)):
                    d[k] = float(d[k]) * nz["ys"]
            if isinstance(d.get("el_pct"), (int, float)):
                d["el_pct"] = float(d["el_pct"]) * nz["el"]
            return d
        smp["strength"] = _str(self.truth.strength(p2))
        if self.key == "flaime_al":
            if hot:
                smp["strength_hot"] = _str(self.truth.strength(p2, 250.0))
        else:
            c = dict(self.truth.corrosion(p2))
            for k in ("rate_um_yr", "early_rate_um_yr"):
                if isinstance(c.get(k), (int, float)):
                    c[k] = float(c[k]) * nz["rate"]
            if isinstance(c.get("attack_um"), (int, float)):
                c["attack_um"] = float(c["attack_um"]) * nz["attack"]
            if isinstance(c.get("Eb_mV"), (int, float)):
                c["Eb_mV"] = float(c["Eb_mV"]) + nz["eb"]
            smp["corrosion"] = c
        return smp

    def _usable(self, r):
        """A poured run's usable fraction, scattered about the superheat's value (``NOISE['usable']``)."""
        m = float(r.get("usable_frac", 0.0))
        sd = NOISE["usable"]["sd"]
        if r.get("failed") or not (0.0 < m < 1.0) or m * (1.0 - m) <= sd * sd * 1.05:
            return r
        k = m * (1.0 - m) / (sd * sd) - 1.0
        self.noise_n["runs"] += 1
        return dict(r, usable_frac=float(self._nrng.beta(m * k, (1.0 - m) * k)), usable_frac_mean=m)

    def _do_gas_atomize(self, a, now_h):
        """Round 6's purchased gas-atomized lot (``campaign._do_gas_atomize``), read with error (``NOISE``)."""
        if not self.d4.get("noise"):
            return super()._do_gas_atomize(a, now_h)
        did = self.design_id(a["design"])
        comp = self.designs[did]["composition"]
        al = self.key == "flaime_al"
        st = "valimet" if al else "ames"
        t_r, usd = self._route([(st, 8.0)], now_h, "gas_atomize")
        self.charge(now_h, usd + self._gas_feed(a), "gas_atomize (fee and melting stock)")
        true = dict(comp)
        for el, f in (("Mg", 0.03), ("Zn", 0.05), ("Li", 0.08), ("Mn", 0.02)):
            if true.get(el, 0) > 0:
                true[el] *= 1 - f
        bal = self.space.balance
        true[bal] = 100.0 - sum(v for k, v in true.items() if k != bal)
        from twin.physics import lognorm_frac
        G, R = NOISE["gas_lot"], self._nrng
        d50 = (35.0 if al else 60.0) * math.exp(self.rng.normal(0, 0.05))
        cut = lognorm_frac(d50, 1.8, *((20.0, 63.0) if al else (45.0, 150.0)))
        kg = self.GAS_KG[self.key]
        lot_id = next(self.ids)
        ox_t = (900.0 if al else 300.0) * math.exp(R.normal(0.0, G["oxygen"]))
        sat_t = 0.03 * math.exp(R.normal(0.0, G["satellites"]))
        rec = min(0.95 * math.exp(R.normal(0.0, G["recovery"])), 0.99)
        self._lot_truth[lot_id] = dict(composition=true, oxygen_ppm=ox_t, satellite_frac=sat_t, carbon_ppm=20.0,
                                       runs=[], d50_um=d50, cut_frac=cut)
        d50_m = d50 * math.exp(R.normal(0.0, G["d50"]))
        cut_m = min(max(cut + R.normal(0.0, G["cut"]), 0.0), 1.0)
        meas = dict(runs=1, failed_runs=0, cut_g=kg * 1000 * rec * cut, d50_um=d50_m, cut_frac=cut_m,
                    oxygen_ppm=ox_t * math.exp(self.rng.normal(0, 0.1)),
                    eds={e: v * math.exp(self.rng.normal(0, 0.03)) for e, v in true.items() if e != bal})
        proc = {v.name: a["design"].get(v.name) for v in spaces.ATOMIZER}
        self.noise_n["gas_lots"] += 1
        self._emit(t_r, dict(type="lot", id=lot_id, design=did, measured=meas, proc=proc, gas=True))
        return True

    # ---------------------------------------------------------------------------------------- the atomizer's routine
    def _cold_read(self, r, did, cause, diag, t) -> bool:
        """Whether the lab reads a failed run (ended at ``t``) as a cold melt and learns from it (round 6e, round6c's
        ``cold``); round 6b never does, and draws nothing."""
        return False

    def _melt_tl(self, did, TL, t_pour) -> float:
        """The liquidus a run poured at ``t_pour`` is melted by: the lot's (``believed_liquidus``); round 6e raises it
        by what the lab has learned from cold melts by then."""
        return TL

    def _do_powder(self, a, now_h):
        fon, non = bool(self.d4.get("failures")), bool(self.d4.get("noise"))
        if not (fon or non):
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
            for att in range(1 + (FAIL["redo"] if fon else 0)):
                t_r, u = self._route([("atomizer", run_h)], t, "atomize", changeover=True,
                                     tag=dict(tag, run=len(runs)))
                usd += u
                t = t_r
                r = self.truth.atomize(comp, proc, self._melt_tl(did, TL, t - run_h), self.rng)
                by_add = False
                if p_add > 0 and not r["failed"] and self.rng.random() < p_add:
                    r = dict(r, failed=True, usable_frac=0.0)
                    by_add = True
                if non:
                    r = self._usable(r)
                r["charge_g"] = kg * 1000.0
                r["crucible_cm3"] = cm3
                rec = dict(t=round(t, 2), lot=lot_id, design=did, slot=i, attempt=att, ok=not r["failed"])
                runs.append(r)
                if not fon:                        # round 6's routine: a failed run is simply lost
                    break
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
                if not by_add and self._cold_read(r, did, cause, diag, t):
                    # round 6e (round6c ``cold``): a freeze read as a cold melt is data: the lab raises the melt for
                    # this alloy and alloys like it (``_melt_tl``), and pours the next cup hotter instead of stopping
                    diag = r["diag"] = "cold"
                    rec.update(diag="cold", T_melt_C=round(float(r.get("T_melt_C", 0.0)), 1))
                if diag in ("transient", "cold") and att < FAIL["redo"]:
                    rec["then"] = "redo"
                    self.atom_ledger.append(rec)
                    t1 = self._materials(dict(one), t)
                    t_r, u = self._route([("shop", cup_h), ("doser", 1.0)], max(t, t1), "charge",
                                         tag=dict(tag, redo=True))
                    usd += u
                    t = t_r
                    continue
                stopped = {"intrinsic": "read as caused by its inputs",
                           "cold": "froze again after a hotter redo"}.get(diag, "failed again after a redo")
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
        if fon:
            # the atomize node's data: runs read as transient are FAILED (no data); the rest, failed or not, count
            ch_all = sum(r["charge_g"] for r in runs)
            ch_node = sum(r["charge_g"] for r in runs if not (r["failed"] and r.get("diag") == "transient"))
            cy = (y or {}).get("cut_yield_frac")
            meas["yield_node"] = (dict(y, cut_yield_frac=float(cy) * ch_all / ch_node,
                                       runs_counted=ch_node / (kg * 1000))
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


def _speed(r) -> float:
    """A station's time factor (round 4's ``Resource4.factor``; 1 for a plain resource)."""
    f = getattr(r, "factor", None)
    return float(f()) if callable(f) else 1.0


def _probe_h(r, h) -> float:
    """The queue rule's probe for a step of ``h`` hours on station ``r``: the first booking round 4's ``_route``
    would make. Attended work on a day calendar goes in days of at most 8 h there, so a longer probe never fits a
    working day (8:00-17:00) and the search gives up ("could not book shop")."""
    d = max(h * _speed(r), 0.25)
    cal = getattr(r, "st", None)
    if cal is not None and cal.hours != "24/7" and cal.attended_h is None:
        d = min(d, 8.0)
    return d


def _joint_start(F, k, t, dur, key, empty=False) -> float:
    """When station ``k`` and its helpers (the robot cell's transfer, an operator's hands-on time) can all start a
    job of ``dur`` hours, searched from ``t`` as round 4's ``run_step_joint`` books it, without booking anything or
    drawing a random number; ``empty=True``: on idle calendars."""
    r = F.res[k]
    for _ in range(400):
        s, _, _ = r.find(t, dur, key, empty=empty)
        later = None
        for hk, hh in F.helpers(k, dur, s):
            if hk in F.res:
                s2, _, _ = F.res[hk].find(s, hh, key, empty=empty)
                if s2 > s + 1e-6:
                    later = s2
                    break
        if later is None:
            return s
        t = later
    return t                                     # (run_step_joint books without its helpers here)


def _joint_wait(F, k, ready, dur, key) -> float:
    """``Facility4.queue_wait`` with the station's helpers: the start a job would get less an idle lab's, so other
    bookings' delay only (shipping and a partner's own lead time don't count). Without the helpers the robot cell's
    queue went unseen: in a one-year run of the automated lab its bookings ran 163 days past the end."""
    st = F.res[k].st
    t = ready + F.ship.get(k, (0.0, 0.0))[0]
    if st.external and st.booking_days:
        t += st.booking_days * H
    return _joint_start(F, k, t, dur, key) - _joint_start(F, k, t, dur, key, empty=True)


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
        out["noise"] = dict(added=sorted(k for k in NOISE if k != "not_done"),
                            counts={k: dict(c.noise_n) for k, c in tw.campaigns.items()})
    last, past = {}, {}
    for f in {id(F): F, **{id(c.fac): c.fac for c in tw.campaigns.values()}}.values():
        for r in f.res.values():
            for j in r.jobs:
                last[j[2]] = max(last.get(j[2], 0.0), j[0])
                if j[0] >= tw.h:
                    past[j[2]] = past.get(j[2], 0) + 1
    out["queue"] = dict(on=bool(tw.d4.get("queue")), max_d=QUEUE["max_d"],
                        refused={k: dict(sorted(c.queue_refused.items())) for k, c in tw.campaigns.items()},
                        latest_start_d={k: round(v / H, 1) for k, v in sorted(last.items())},
                        bookings_past_horizon=dict(sorted(past.items())))
    sup = (getattr(tw, "opts", None) or {}).get("supply")
    if sup:                                        # only when on: a row without the limit stays byte for byte
        out["supply"] = dict(on=True, max_d=float(sup.get("max_d", SUPPLY["max_d"])), kinds=list(SUPPLY["kinds"]),
                             refused={k: dict(sorted(getattr(c, "supply_refused", {}).items()))
                                      for k, c in tw.campaigns.items()})
    return out
