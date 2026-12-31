"""Issue 591: GP-BO and SAASBO that optimize their acquisition over the whole design space (``twin/opt/acqopt.py``).

``gpbo_ga`` is round 3's GP-BO (``policies3.GPBO3``: one GP from the design to the measured utility, expected
improvement per dollar of finding out, three designs a decision with the kriging believer for designs in flight and
between picks) and ``saasbo_ga`` round 6c's SAASBO (``saas6``: the same with a fully Bayesian SAAS GP), with one
change: each pick is the design that maximizes the acquisition over the whole continuous space, found by the GA and
the gradient polish of ``acqopt.optimize``, instead of the best of the 384 designs of ``pool``. Everything else is
the old planners': the GP and its fit, the seeds, the data, the batch, the cache, the downstream steps. ``gpbo`` and
``saasbo`` are unchanged, so finished rows reproduce.

What changes with it:

* **The believed means are in the incumbent** (``KB_BEST``, ``kb_incumbent``): under the kriging believer a design in
  flight, or an earlier pick, is treated as a result at the GP's mean, so the bar EI improves on is the best of the
  results and those means, as in Ginsbourger et al. (2010) and as BoTorch's qNEI treats pending points. The old
  planners kept the best result alone. Then a design the GP rates above it keeps an EI of about mean - best after it
  is believed, and an exact search returns copies of it. In seed 0's automated run the first eight decisions each
  picked one design three times over (the same settings, compositions about 0.08 apart, kernel correlation at least
  0.995); 19 of the year's 648 decisions had two picks closer than 0.15 in the GP's inputs, all in the GA's first 45
  days. The old list's picks did at 0.6% of 314 saved decisions, because the list was random.
* **Picks keep their distance** (net3's rule, ``D_TAKEN`` and ``D_BATCH``): a pick's composition features (amount
  over bound) sit at least 0.03 from every design tested or in flight and 0.08 from the decision's earlier picks, a
  constraint in the GA and a check on the polish and the grid. Seed 0's first run, with neither rule, picked one
  composition three times a decision, with settings apart in the third decimal. The distances alone don't stop
  copies: 0.08 in composition features is nothing to a GP whose lengthscales there are 4 to 7, and the settings are
  not spaced at all. The incumbent above is what spreads a batch.

* **Pending work comes from the engine** (``work_state``), by design id: a design is in flight while the engine
  has work pending on it (``v["pending"]``: an action on the design, or on one of its lots, builds or deposits) or
  this planner has a step queued for it. A design that was started and has no work left and no final result has
  failed: it is never pending, it is recorded in the decision log, and it enters the GP as a result of ``FAILED_U``
  (0, the utility of an alloy the lab can't use), so the model learns where designs fail. GP-BO's own
  ``inflight_x`` dropped a design only when a result for its recipe came back, so a design that failed on the way
  stayed pending forever (issue 591: 1,399 of the 1,863 designs SAASBO started in one automated run).
* **The GP keeps every row** (``max_n = None``): ``Node.fit`` otherwise stops refitting past 600 rows.
* **SAASBO's EI is averaged over its NUTS draws** (``LogEIPerCost.AVERAGE``: the log of the mean of each draw's EI),
  as BoTorch's fully Bayesian models average an acquisition over their samples, not EI of one normal with the
  mixture's mean and variance.
* **The acquisition is in log form**: log EI - log cost, EI from BoTorch's ``_log_ei_helper``. The old planners clamp
  EI at 1e-12, so once the GP is sure no design beats the best, every candidate scores 1e-12 per dollar and the pick
  is the cheapest; the log form still ranks them by their chance of improving.
* **Every limit holds exactly**, the element count (``k_range``) included, which ``Space.check`` doesn't check and
  ``perturb_design`` could break, and every pick is on the lab's 0.001 wt% grid (``Domain.to_grid``). The GA starts
  from ``Domain.sample_uniform`` (uniform on the constrained region), not from ``Space.sample``'s scaled repairs.
* **The start is the old planner's** (``OLD_START``): until the acquisition can rank designs (four results, not all
  the same, the initial designs made), ``propose`` is the old planner's, so a paired run against it differs only in
  the search. With every result 0, as in the automated lab's first months, the GP's EI carries no information; the
  old planner's clamp then picks the cheapest, leanest design of its list, and uniform space-filling designs (the
  other choice, ``OLD_START = False``) scored 0 for more than 280 days in seed 0, where the old start had a result to
  learn from at day 154.
* **The posterior** is ``acqopt.Post``, from the node's fitted numbers, with direct squared distances and jittered
  retries: issue 557's crash (``TinySAAS._factor``) can't happen here. PR 590's fix of the old SAASBO had not landed
  on ``claude/twin-round6`` when this was written; this planner doesn't need it.
* **Thinking time** (round 6f's ``think``): a decision is charged ``opt_acq_s`` seconds on the reference machine, a
  law in the work it did (the posterior's rows and draws, the GA's and the polish's evaluations of the acquisition),
  never the clock of the machine running the twin, so runs still reproduce bit for bit. The GP's fit is charged as
  the old planners' is.
* **Logs** (``TWIN_ACQOPT_LOG=<dir>``): every decision's data, the fitted posterior, the cost model, the GA's seeds,
  each generation's best, median and feasible count (and its whole population with ``TWIN_ACQOPT_LOG_FULL=1``), the
  polish restarts, the picks and the timings, under ``<dir>/<campaign>_<policy>_s<seed>/``.

``random_uniform`` is random search, the baseline every comparison shows (Sterling, issue 591): each new design
uniform on the same constrained region (``Domain.sample_uniform``), no model.

Everything is simulated.
"""
from __future__ import annotations

import json
import os
import platform
import time
from pathlib import Path

import numpy as np

from twin.opt import acqopt as AO
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3

POLICIES = ("gpbo_ga", "saasbo_ga", "random_uniform")
WHY = "log EI per $, optimized over the whole space (GA + gradient polish; kriging believer, believed means in the incumbent)"

# A decision's computing time on the reference machine (twin/opt/think6.py ``REF``), from the work it did, in two
# parts: the GA's evaluations of the acquisition (a vectorized population at a time) and the polish's (torch, with
# gradients, a few designs at a time), each a fixed part plus a part in draws x rows^2 (a kernel row against N rows and
# a product with the N x N inverse factor, per draw), plus a fixed part per pick. Fitted to the timed searches of
# out/twin6/checks/acqopt591/ (``study.py laws``, laws.json: CPU seconds on a shared AMD EPYC 7763, divided by 2.1).
OPT_LAW = dict(c0=0.3253, ga_eval=2.965e-06, ga_eval_sn2=2.038e-10, pol_eval=4.948e-04, pol_eval_sn2=1.844e-09)


def opt_acq_s(n: int, n_ga: int, n_pol: int, draws: int = 1, picks: int = 1) -> float:
    """Seconds on the reference machine for a decision's searches: ``picks`` searches, ``n_ga`` GA and ``n_pol``
    polish evaluations of an acquisition on ``n`` posterior rows with ``draws`` hyperparameter draws."""
    L = OPT_LAW
    sn2 = draws * n * n
    return float(picks * L["c0"] + n_ga * (L["ga_eval"] + L["ga_eval_sn2"] * sn2)
                 + n_pol * (L["pol_eval"] + L["pol_eval_sn2"] * sn2))


def kb_incumbent(best_obs: float, mu_believed) -> float:
    """The incumbent EI improves on under the kriging believer (Ginsbourger et al. 2010): the best of the measured
    results and of the means believed for designs in flight and earlier picks, since a believed design is treated as a
    result. BoTorch's qNEI does the same with pending points (they enter the improvement's max). The old planners kept
    the best measured result: then a design the GP rates above it keeps an EI of about mean - best after it is believed,
    and an exact search returns copies of it (seed 0's automated run: two picks closer than 0.15 in the GP's inputs at
    19 of 648 decisions, all in the first 45 days and every one of the first eight; the old list's picks, 0.6% of 314)."""
    mu = np.asarray(mu_believed, float).reshape(-1)
    return float(max(float(best_obs), float(mu.max()))) if mu.size else float(best_obs)


def stack_ragged(arrs) -> np.ndarray:
    """Stack per-generation arrays whose first axis may differ, padded with NaN to the longest. pymoo can return a
    smaller population in a generation (duplicates eliminated), and a plain ``np.stack`` then stopped a logged run at
    day 362 (issue 591's paired run)."""
    arrs = [np.asarray(a, np.float64) for a in arrs]
    n = max(a.shape[0] for a in arrs)
    out = np.full((len(arrs), n) + arrs[0].shape[1:], np.nan)
    for i, a in enumerate(arrs):
        out[i, :a.shape[0]] = a
    return out


def _versions() -> dict:
    out = dict(python=platform.python_version())
    for m in ("numpy", "scipy", "torch", "botorch", "gpytorch", "pymoo"):
        try:
            out[m] = __import__(m).__version__
        except Exception:
            out[m] = None
    return out


class _Logger:
    """One planner's decision log (``TWIN_ACQOPT_LOG``)."""

    def __init__(self, pol):
        root = os.environ.get("TWIN_ACQOPT_LOG")
        self.on = bool(root)
        self.full = os.environ.get("TWIN_ACQOPT_LOG_FULL", "0").lower() in ("1", "true", "yes", "on")
        if self.on:
            self.dir = Path(root) / f"{pol.key}_{pol.name}_s{pol.seed}"
            self.dir.mkdir(parents=True, exist_ok=True)
            self.i = 0

    def write(self, rec: dict, arrays: dict):
        if not self.on:
            return
        # PR 606 stage 0: a run carried on from a checkpoint in another directory (the pilot's last run, finished
        # elsewhere) keeps its log under the current TWIN_ACQOPT_LOG, not the path it was saved with (the same
        # directory when nothing moved); and the folder is made if missing, since an artifact drops empty folders
        root = os.environ.get("TWIN_ACQOPT_LOG")
        if root and self.dir.parent != Path(root):
            self.dir = Path(root) / self.dir.name
        self.dir.mkdir(parents=True, exist_ok=True)
        rec = dict(rec, idx=self.i)
        with open(self.dir / "decisions.jsonl", "a") as fh:
            fh.write(json.dumps(rec, default=_json) + "\n")
        np.savez_compressed(self.dir / f"d{self.i:05d}.npz", **arrays)
        self.i += 1


def _json(x):
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


class _Opt:
    """The search that replaces ``GPBO3``'s pool (see the module docstring)."""
    GA = dict(pop=96, gens=60, n_seed=12, polish_top=4, polish_rand=3, polish_iter=150)
    N_PICK = 3
    N_SEED_OBS = 8
    FLAT = 1e-9                   # results whose range is at most this carry no ranking (all equal)
    D_TAKEN, D_BATCH = 0.03, 0.08  # net3's distances (composition features) to designs made or in flight, and in a batch
    # The kriging believer's incumbent (``kb_incumbent``): a design in flight, or an earlier pick, counts as a result at
    # the GP's mean, so the bar is the best of the results and those means (True), or the best result alone (False: the
    # old planners, under which an exact search returns copies of the design it rates best)
    KB_BEST = True
    # A design started whose work has ended without a final result (a bad powder, an unsound part, a deposit dropped
    # at its screen) enters the GP at this utility, the score a part that fails gets (None: left out, as before)
    FAILED_U = 0.0
    # Before the first results that differ, the old planner's own designs (True), or uniform space-filling ones (False:
    # in the automated lab, seed 0, those scored 0 for more than 280 days, where the old planner, whose clamped EI per
    # dollar picks the cheapest, leanest designs of its list, had a result to learn from at day 154)
    OLD_START = True
    # Round 8 (issue 594's B12): copper's calculated-liquidus cap (1,250 degC on the open CALPHAD node, which the
    # funnel's screen applies) as a limit of the search (``acqopt.add_cu_liquidus_cap``), so no copper design above it
    # is proposed or drawn. Off: round 7's space. On a subclass it applies to that planner alone
    CU_LIQUIDUS_CAP = False

    def _setup_opt(self):
        if getattr(self, "dom", None) is None:
            self.dom = AO.Domain(self.space)
            if self.CU_LIQUIDUS_CAP and self.dom.key == "onr_cu":
                AO.add_cu_liquidus_cap(self.dom)
            self.cfg = AO.GAConfig(**self.GA)
            self.log = _Logger(self)
            self.opt_rng = np.random.default_rng([int(self.seed), 591, 3 if self.al else 5])
            self.n_dec = 0
            self.counts = dict(decisions=0, picks=0, polished=0, ga_only=0, none=0, off_grid=0, evals=0, failed=0,
                               inflight=0, stale_private=0)
        if getattr(self, "node", None) is not None:
            self.node.max_n = None          # no silent cap: past max_n rows Node.fit stops learning (issue 591's audit)

    def _uniform(self, n, seed):
        self._setup_opt()
        Z = self.dom.sample_uniform(n, np.random.default_rng([int(seed), 591]))
        G = [self.dom.to_grid(z) for z in Z]                      # on the lab's 0.001 wt% grid
        return [self.dom.to_design(z if g is None else g) for z, g in zip(Z, G)]

    def _seeds(self, v, obs):
        """The GA's seeds: the best designs so far (by measured utility), then the soundest strong parts."""
        dom = self.dom
        ranked = [d for d, _ in sorted(obs, key=lambda r: -r[1])[:self.N_SEED_OBS]]
        ranked += [d for d in self.sound_parents(v) if d not in ranked]
        Z = [dom.from_design(v["design_inputs"][d]) for d in ranked]
        return np.array(Z) if Z else np.zeros((0, dom.d))

    @staticmethod
    def _design_of(v, f, ident):
        """The design id an action's target belongs to (``Campaign.akey``'s (artifact type, id))."""
        if f == "design":
            return ident
        rec = {"lot": v["lots"], "into": v["lots"], "build": v["builds"], "deposit": v["deposits"]}.get(f, {}).get(ident)
        return rec.get("design") if rec else None

    def work_state(self, v, obs, acts=()):
        """Which designs are in flight and which have failed, by design id, from the engine's own list of pending work
        (``v["pending"]``: an action on the design, or on one of its lots, builds or deposits) and the steps this
        planner has queued (``todo``, after ``advance2``) or is returning now. In flight: work left and no final
        result. Failed: started (a lot made, or its powder seen pending) with no work left and no final result. GP-BO's own
        ``inflight_x`` drops a design only when a result for its recipe comes back, so a design that fails on the way
        stays pending forever (issue 591); this replaces it."""
        live = set()
        for p in v.get("pending", []):
            k = p.get("key")
            if k is not None:
                live.add(self._design_of(v, k[0], k[1]))
        for a in list(self.todo) + list(acts):
            for f in ("into", "lot", "build", "deposit"):
                if a.get(f) is not None:
                    live.add(self._design_of(v, f, a[f]))
                    break
        live.discard(None)
        ever = self.__dict__.setdefault("_started_ids", set())           # a powder that ends without a lot is failed too
        ever |= {L["design"] for L in v["lots"].values()} | \
            {p["key"][1] for p in v.get("pending", []) if p.get("key") is not None and p["key"][0] == "design"}
        started = ever
        done = {d for d, _ in obs}
        inflight = sorted(live - done, key=str)
        failed = sorted(started - live - done, key=str)
        return inflight, failed

    def _informative(self, v):
        """Whether the acquisition can rank designs: at least four results, not all the same, initial designs made."""
        obs = self.observed(v)
        return self.init is not None and not self.init and len(obs) >= 4 and \
            np.ptp([u for _, u in obs]) > self.FLAT

    def propose(self, v, n):
        self._setup_opt()
        if self.OLD_START and not self._informative(v):
            # before the acquisition carries information, exactly the old planner (its Sobol initial designs; while
            # every result is the same, its list, where the clamped EI per dollar picks the cheapest), so that a
            # paired run against it measures the search alone
            self.counts["old_start"] = self.counts.get("old_start", 0) + 1
            return super().propose(v, n)
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n:
            return acts[:n]
        if self.init is None:
            seeds = self.reference_seeds()
            more = [] if self.common_seeds is not None else \
                self._uniform(self.N_INIT - len(P2.REF_ALLOYS[self.key]), 2000 + self.seed)
            self.init = seeds + more
            self._init_kinds = [self.seed_label()] * len(seeds) + ["initial design (uniform on the feasible region)"] * \
                len(more)
        if not self.can_start_new(v):
            return acts[:n]
        obs = self.observed(v)
        done = {self._dkey(v["design_inputs"][d]) for d, _ in obs}
        for k in list(self.inflight_x):
            if k in done:
                del self.inflight_x[k]
        while len(acts) < n and self.init:
            a = P2._ann(self.powder_action(self.init.pop(0), v=v), self._init_kinds.pop(0))
            a["_init"] = True
            acts.append(a)
        if len(acts) >= n:
            return acts[:n]
        if len(obs) < 4 or np.ptp([u for _, u in obs]) <= self.FLAT:
            # nothing to learn from yet, or every result the same (in the automated lab's first months every part
            # scores 0): the GP's EI is flat, and its maximum is wherever rounding puts it (the box's corners, as the
            # smoke run showed). The old planners' clamp made such a pick the cheapest of a random list; here the
            # designs are space-filling (uniform on the feasible region), a few at a time, as before any results
            more = self._uniform(min(n - len(acts), 2), int(self.gen.integers(1 << 30)))
            why = "space-filling while the first results come back" if len(obs) < 4 else \
                "space-filling: every result so far is the same, so the GP can't rank designs"
            self.counts["flat"] = self.counts.get("flat", 0) + (len(obs) >= 4)
            return acts + [P2._ann(self.powder_action(d, v=v), why + " (uniform on the feasible region)")
                           for d in more]
        # designs in flight and designs failed, by id, from the engine's pending work (not GP-BO's inflight_x, which
        # keeps a failed design forever); a failed design is a result at FAILED_U
        inflight, failed = self.work_state(v, obs, acts)
        self.counts["failed"], self.counts["inflight"] = len(failed), len(inflight)
        self.counts["stale_private"] = max(len(self.inflight_x) - len(inflight), 0)
        self._work_rec = dict(n_obs=len(obs), n_failed=len(failed), n_inflight=len(inflight),
                              n_inflight_private=len(self.inflight_x), failed=[str(d) for d in failed],
                              failed_u=self.FAILED_U)
        state = (len(obs), tuple(inflight), tuple(failed))
        if getattr(self, "_cache_state", None) == state and self._cache:
            return acts + [dict(a) for a in self._cache[:n - len(acts)]]
        t0 = time.perf_counter()
        dom = self.dom
        rows = [(d, u) for d, u in obs] + ([(d, self.FAILED_U) for d in failed] if self.FAILED_U is not None else [])
        X = np.array([self.space.encode(v["design_inputs"][d]) for d, _ in rows])
        y = np.array([u for _, u in rows], float)
        self.node.fit(X, y)
        t_fit = time.perf_counter() - t0
        post = AO.Post.from_node(self.node)
        Xp = np.array([self.space.encode(v["design_inputs"][d]) for d in inflight]) if inflight else \
            np.zeros((0, X.shape[1]))
        mu_p = post.predict(Xp)[0] if len(Xp) else np.zeros(0)
        if len(Xp):
            post = post.with_rows(Xp, mu_p)                          # the kriging believer
        post0 = post
        cost = AO.CostModel.from_view(self, v, dom, self.opt_rng)
        best_obs = float(max(u for _, u in obs))
        best = kb_incumbent(best_obs, mu_p) if self.KB_BEST else best_obs
        seedZ = self._seeds(v, obs)
        n0 = len(acts)
        U_made = dom.comp_u_from_features(np.vstack([X, Xp]))
        batch, post, n_eval, n_ga, n_pol, n_search = self._batch(post, best, cost, seedZ, U_made)
        picks, logs = [], []
        for b in batch:
            z, res, parts = b["z"], b["res"], b["parts"]
            design = dom.to_design(z)
            mu, sd, le, c = (float(parts[k][0]) for k in ("mu", "sd", "log_ei", "cost"))
            a = P2._ann(self.powder_action(design, v=v), WHY, float(np.exp(res["value"])), ei=float(np.exp(le)), mu=mu,
                        sd=sd, cost=c, best_obs=best_obs, best=b["best"], log_acq=float(res["value"]))
            acts.append(a)
            picks.append(dict(z=z.tolist(), value=res["value"], source=res["source"], ga_value=res.get("ga_value"),
                              mu=mu, sd=sd, log_ei=le, cost=c, best=b["best"], seed=b["gseed"], n_eval=b["n_eval"],
                              ga_s=res.get("ga_s"), polish_s=res.get("polish_s"), polish=res.get("polish"),
                              k=int(dom.counts(z)[0])))
            logs.append(res["log"])
        self.counts["decisions"] += 1
        self.counts["picks"] += len(picks)
        self.counts["evals"] += n_eval
        self._cache_state, self._cache = state, [dict(a) for a in acts[n0:]]
        led = getattr(self, "think", None)
        draws = len(post0.os)
        if led is not None:
            from twin.opt import think6
            think6.charge(led, "acq", opt_acq_s(len(post0.X), n_ga, n_pol, draws, n_search))
        wall = time.perf_counter() - t0
        self._log_decision(v, X, y, Xp, post0, cost, seedZ, picks, logs, t_fit, wall, n_eval)
        self.n_dec += 1
        return acts[:n]

    def _batch(self, post, best, cost, seedZ, U_made):
        """A decision's ``N_PICK`` picks, one at a time: each the design that maximizes log EI per dollar over the whole
        space (``acqopt.optimize``), on the lab's grid, kept ``D_TAKEN`` from the designs made or in flight (``U_made``)
        and ``D_BATCH`` from the earlier picks, then believed (a row at the GP's mean) before the next. With ``KB_BEST``
        the incumbent rises to each believed mean as well (``kb_incumbent``). Returns the picks, the posterior with
        them believed, and the work done (acquisition evaluations: all, the GA's, the polish's; searches)."""
        dom = self.dom
        out, picked = [], []
        n_eval = n_ga = n_pol = n_search = 0
        for i in range(self.N_PICK):
            acq = AO.LogEIPerCost(post, best, cost, dom)
            gseed = int(self.opt_rng.integers(1 << 30))
            taboo = [(U_made, self.D_TAKEN), (dom.comp_u(np.array(picked)) if picked else np.zeros((0, dom.E)),
                                              self.D_BATCH)]
            res = AO.optimize(acq, dom, seedZ, seed=gseed, cfg=self.cfg, exclude=np.array(picked) if picked else None,
                              taboo=taboo)
            n_eval += acq.n_eval
            n_search += 1
            n_ga += res.get("ga_acq_evals", 0)
            n_pol += acq.n_eval - res.get("ga_acq_evals", 0)
            z = res["z"]
            if z is None:
                self.counts["none"] += 1
                break
            self.counts["polished" if res["source"] == "ga+polish" else "ga_only"] += 1
            zg = dom.to_grid(z)                       # the lab's 0.001 wt% grid, every limit still exact
            if zg is not None and np.any(dom.taboo_g(zg[None], taboo) > 0):
                zg = None
            if zg is None:
                self.counts["off_grid"] += 1
            else:
                z = zg
                res["value"] = float(acq(z[None])[0])
            parts = acq.parts(z[None])
            mu = float(parts["mu"][0])
            out.append(dict(z=z, res=res, parts=parts, gseed=gseed, n_eval=acq.n_eval, best=best))
            picked.append(z)
            post = post.with_rows(dom.features(z), np.array([mu]))
            if self.KB_BEST:
                best = kb_incumbent(best, np.array([mu]))
        return out, post, n_eval, n_ga, n_pol, n_search

    def _log_decision(self, v, X, y, Xp, post0, cost, seedZ, picks, logs, t_fit, wall, n_eval):
        if not self.log.on:
            return
        rec = dict(campaign=self.key, policy=self.name, seed=int(self.seed), day=round(v["now_h"] / 24.0, 4),
                   n=int(len(y)), d=int(X.shape[1]), pending=int(len(Xp)), best=float(y.max()),
                   node_kind=getattr(self.node, "kind", "gp"), kernel=post0.kernel, draws=len(post0.os),
                   hyper=dict(ls=post0.ls.tolist(), os=post0.os.tolist(), noise=post0.noise.tolist(), c=post0.c.tolist(),
                              m_ot=post0.m_ot, s_ot=post0.s_ot, ymean=post0.ymean, ystd=post0.ystd),
                   cost=cost.state(), cfg=self.cfg.state(), picks=picks, n_eval=int(n_eval), fit_s=round(t_fit, 4),
                   wall_s=round(wall, 4), retries=post0.retries, versions=_versions(),
                   elements=self.dom.elements, process=[p.name for p in self.dom.proc],
                   **getattr(self, "_work_rec", {}))
        arr = dict(X=X.astype(np.float64), y=y.astype(np.float64), Xp=np.asarray(Xp, np.float64),
                   post_X=post0.X, post_Yt=post0.Yt, seeds=np.asarray(seedZ, np.float64))
        for i, lg in enumerate(logs):
            if not lg:
                continue
            if "X" in lg[0]:
                if self.log.full:
                    arr[f"pick{i}_pop_X"] = stack_ragged([g["X"] for g in lg])
                arr[f"pick{i}_pop_F"] = stack_ragged([g["F"] for g in lg])
                arr[f"pick{i}_pop_CV"] = stack_ragged([g["CV"] for g in lg])
                arr[f"pick{i}_elite_X"] = stack_ragged([g["X"][np.argsort(-np.where(g["CV"] <= 0, g["F"], -np.inf))[:8]]
                                                        for g in lg])
        self.log.write(rec, arr)


class GPBOGA(_Opt, P3.GPBO3):
    name = "gpbo_ga"


class RandomUniform(_Opt, P3.GPBO3):
    """Random search, the baseline every comparison shows (Sterling, issue 591): each new design drawn uniformly from
    the same constrained region the new planners search (``Domain.sample_uniform``: the element count, the floor, the
    caps, copper's rules, every process setting), on the lab's 0.001 wt% grid, up to ``N_PICK`` a call as the planners
    propose, while the money allows. No model and no reference seeds; every step after the powder is GP-BO's.

    **Aluminum's mineral-burden cap** (``MBS_CAP``, stage 0 of PR 606, 2026-12-31): the region now has it, as the
    ``bo7`` planners' has since round 8 (``bo7._BO7.MBS_CAP``, ``arms_s0.planner_domain``; ``pkgfn3_ga``'s GA region
    has no cap but its screen turns over-cap alloys away; plan606.md section 5, the same search limits for every
    method). ``_Opt``'s domain had copper's liquidus cap but not aluminum's limit, so
    both random arms drew designs that score 0 by a rule computed from the composition alone; in stage 0 that was 31 %
    of ``random_filtered``'s tested new alloys in the conventional lab with the pilot's noise handling and 46 % with the
    new (stage0/faults/faults_s0.md, fault 2). Added at a planner's first setup only, so a run carried on from an older
    checkpoint keeps the region it began with. ``MBS_CAP = False`` reproduces the earlier rows."""
    name = "random_uniform"
    MBS_CAP = True

    def _setup_opt(self):
        first = getattr(self, "dom", None) is None
        super()._setup_opt()
        if first and self.al and self.MBS_CAP:
            from twin.opt import bo7 as B7
            B7.add_cap(self.dom, B7.mbs_row(self.dom), B7.AL_MBS_MAX, f"MBS <= {B7.AL_MBS_MAX}")

    def propose(self, v, n):
        self._setup_opt()
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n or not self.can_start_new(v):
            return acts[:n]
        more = self._uniform(min(n - len(acts), self.N_PICK), int(self.opt_rng.integers(1 << 30)))
        self.counts["picks"] += len(more)
        return acts + [P2._ann(self.powder_action(d, v=v), "random search (uniform on the feasible region)")
                       for d in more]


def _saas_cls():
    from twin.opt import saas6

    class SAASBOGA(_Opt, saas6._saasbo_cls()):
        """SAASBO (round 6c: BoTorch's default NUTS, a fresh chain at every new result, the default GP past
        ``fallback_h``) with the acquisition optimized (``_Opt``)."""
        name = "saasbo_ga"
        kind = "saas_nuts"

        def propose(self, v, n):
            t0, c0 = time.perf_counter(), time.process_time()
            nw0, nc0 = saas6.REC.nuts_wall, saas6.REC.nuts_cpu
            st0 = getattr(self, "_cache_state", None)
            self.node.sim_h = v.get("now_h") if isinstance(v, dict) else None
            self._setup_opt()
            os0 = self.counts.get("old_start", 0)
            out = _Opt.propose(self, v, n)
            st1 = getattr(self, "_cache_state", None)
            if self.counts.get("old_start", 0) != os0:
                return out                          # the old planner's decision, recorded by it
            if st1 is not None and st1 is not st0 and self.node.ready():
                saas6._acq_row(self, v, t0, c0, nw0, nc0, n=int(self.node.n), d=int(self.space.dim),
                               acq=dict(kind="log_ei_per_usd_opt", picks=self.N_PICK,
                                        pending=getattr(self, "_work_rec", {}).get("n_inflight",
                                                                                   len(self.inflight_x))))
            return out

    return SAASBOGA


def make(name, key, seed, crucible=None):
    if name == "gpbo_ga":
        return GPBOGA(key, seed, crucible)
    if name == "random_uniform":
        return RandomUniform(key, seed, crucible)
    if name == "saasbo_ga":
        return _saas_cls()(key, seed, crucible)
    raise ValueError(name)
