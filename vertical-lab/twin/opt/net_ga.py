"""Issue 591: BOFN and pKGFN (round 6's ``net6``) with their searches optimized instead of sampled.

``bofn3_ga`` and ``pkgfn3_ga`` are ``net6.Net6`` and ``net6.PKGFN6`` with three searches replaced. Round 6g's keepsim
and atomstd apply as the run's switches say. Everything else is theirs, and ``bofn3``/``pkgfn3`` are unchanged.

* **Atomizer settings** (``atomizer_settings``). Old: the best of 64, the composition's own settings and 63 random.
  New: the same 64 as starting points, then BoTorch's ``optimize_acqf`` on the atomize node's own criterion over the
  three settings, from the best ``SET_TOP``. Without ``atomstd`` the criterion is the old one, mean in-cut yield plus
  half a standard deviation. With ``atomstd`` (round 6g: the node can't predict yield, and the optimistic pick wasted
  runs), the rule is as before: the standard settings stay unless a setting's pessimistic yield (mean less one
  standard deviation, the quantity maximized) beats their expected yield. A polished setting is kept only if its
  exact value is better than the best of the 64.
* **Print and DED settings** (``_settings``, ``_settings_design``). Old: the best of 128 (or 64) perturbations of the
  best settings so far, by the print or DED node's chance of a sound part. New: the same trials as starting points,
  then gradient ascent on the log of that chance from the best ``SET_TOP``. A polished setting replaces the best trial
  only if its exact chance, recomputed by ``p_sound``, is higher.
* **New designs** (``_sim_requests``). Old: with round 6's HPC stream the free pool never drops below 48, so the
  planner's own requests never fire. Every new design is a random stream composition, and at most ``N_NET`` = 384 of
  them are valued per decision.
  New: once the network can value designs, and at most every ``GA_EVERY_H`` hours when its nodes have new data, a GA
  (``acqopt``) searches the whole space: one variable per element plus the atomizer's settings, with the element limit
  and every rule exact. It maximizes the value ``_cands_new`` ranks a new design by: the network's EI (normal form,
  from ``S`` draws per node, the same draws for every design, so the value is a smooth function of the design) times
  the atomize node's chance of usable powder, per bottleneck-hour (``_denom``: the chain's station hours plus a
  thousandth of its dollars, the powder's feedstock included). The print or DED settings are valued at the best so
  far, as ``_cands_new`` values them, because they are chosen later, at print time, by the polished search above, with
  the lot's own powder measured. With ``atomstd`` the atomizer's settings are the standard ones, as the planner will
  run them.
  The CALPHAD features the network needs (``sim_of``) come from an emulator inside the GA: a GP per feature, fitted
  on the open-CALPHAD results the lab has. A planner can't run CALPHAD itself; it asks the engine. So the ``K_FINAL``
  best designs, on the lab's 0.001 wt% grid, go to the real calculation (``sim_open``, charged by the engine like
  every simulation: $1 and the HPC's time). They keep net3's distances in composition features: the GA keeps
  ``D_TAKEN`` (0.03) from every design started, pending or already calculated (a constraint), and the finalists,
  taken best first from every generation's designs, keep ``D_BATCH`` (0.08) from each other. Without that the 16 were
  near copies of one design (median distance to the nearest 0.002-0.04), and net3's batch rule lets only one such
  design through. When the results are back, the finalists compete in ``_cands_new``
  with the stream's candidates on their real features, so the final choice is each planner's own: for ``pkgfn3_ga``
  that is pKGFN's, while its GA searches by the EI value above (the criterion its shortlist uses), not by knowledge
  gradient. The stream's prescreen never cuts them. The GA's computing
  (and the emulator's fits) are charged as thinking time (``think``): round 6f's law for valuing new designs, scaled
  by the number of designs valued.

* **Atomize rows at the settings used** (``datasets``): each atomize row is built from its lot's own atomizer
  settings (``L["proc"]``), not the design's, so the node learns yield at the settings a lot was really run with
  (issue 593's audit).

Everything is simulated.
"""
from __future__ import annotations

import math
import time

import numpy as np

from twin.opt import acqopt as AO
from twin.opt import net3 as N3
from twin.opt import net6 as N6
from twin.opt.policies2 import _ann, _feat_comp, logit

POLICIES = ("bofn3_ga", "pkgfn3_ga")
ATOM = ("superheat_K", "pour_mbar", "amplitude")


def _node_torch(node, X):
    """A fitted ``gp.Node``'s posterior mean and standard deviation at X (torch, differentiable), in its units."""
    import torch
    post = node.model.posterior(X)
    mu = post.mean.squeeze(-1)
    var = post.variance.squeeze(-1)
    if getattr(node, "kind", "gp") == "saas_nuts":
        m = mu.mean(0)
        var = (var + mu ** 2).mean(0) - m ** 2
        mu = m
    return mu * node.ystd + node.ymean, torch.sqrt(var.clamp_min(1e-12)) * node.ystd


def _box_max(f, U0, maxiter=80):
    """Maximize f (torch, (N, k) -> (N,)) over [0, 1]^k with BoTorch's ``optimize_acqf`` from the rows of U0."""
    import torch
    from botorch.acquisition import AcquisitionFunction
    from botorch.optim import optimize_acqf

    class _A(AcquisitionFunction):
        def __init__(self):
            torch.nn.Module.__init__(self)
            self.model = torch.nn.Module()

        def forward(self, X):
            return f(X.reshape(-1, X.shape[-1])).reshape(X.shape[:-2])

    k = U0.shape[1]
    B = torch.stack([torch.zeros(k, dtype=torch.double), torch.ones(k, dtype=torch.double)])
    ic = torch.as_tensor(np.clip(U0, 0.0, 1.0), dtype=torch.double).unsqueeze(1)
    try:
        cand, _ = optimize_acqf(_A(), bounds=B, q=1, num_restarts=len(U0), batch_initial_conditions=ic,
                                options=dict(maxiter=int(maxiter)), retry_on_optimization_warning=False)
    except Exception:                                      # a failed polish keeps the best trial
        return None
    return cand.detach().numpy().reshape(-1)


class _Linear:
    """``_denom`` for a new design (or any money-linear function of the composition) as ``c0 + s . w``, probed at the
    design with no alloying and at 1 wt% of each element, as ``acqopt.CostModel`` probes ``cost_new``."""

    def __init__(self, f, dom, proc0):
        base = {e: 0.0 for e in dom.space.elements}
        base.update(proc0)
        self.c0 = float(f(base))
        self.s = np.zeros(dom.E)
        for i, e in enumerate(dom.elements):
            d = dict(base)
            d[e] = 1.0
            self.s[i] = float(f(d)) - self.c0

    def __call__(self, Z):
        return self.c0 + np.atleast_2d(Z)[:, :len(self.s)] @ self.s


class _NetGA:
    SET_TOP = 4
    GA_NET = dict(pop=64, gens=25, n_seed=12, polish_top=0, keep_log=True)   # every generation: the finalists' pool
    K_FINAL = 16
    GA_EVERY_H = 168.0             # a GA at most weekly (when the nodes have new data): 16 finalists a week
    EMU_N = 256                    # the emulator's rows (a 500-row fit took about 100 s on a loaded runner)

    def _ga_setup(self):
        if getattr(self, "_ga_ready", False):
            return
        self._ga_ready = True
        self.dom = AO.Domain(self.space)
        self._ga_rng = np.random.default_rng([int(self.seed), 591, 7 if self.al else 9])
        self._ga_keys, self._ga_t, self._ga_key, self._n_ga = set(), -1e9, None, 0
        self._emu, self._emu_n = None, 0
        for k in ("ga_runs", "ga_skipped", "ga_finalists", "ga_evals", "ga_finalists_kept", "set_tried",
                  "set_polished", "atom_tried", "atom_polished"):
            self.counts[k] = 0
        self.ga_log = []
        from twin.opt.gpbo_ga import _Logger
        self._ga_logger = _Logger(self)              # TWIN_ACQOPT_LOG: ga_runs.jsonl, and each run's population

    # ------------------------------------------------------------------------------------------ settings, gradients
    def atomizer_settings(self, v, did, design):
        self._ga_setup()
        std = self.atom_std and self.al
        if std:
            design = self._std_settings(design)
        if not self.ready("atomize") or self.sim_of(v, did) is None:
            return design
        import torch
        trial, U = self._trials(design)
        rows = self._atom_rows(v, did, U)
        node = self.nodes["atomize"][0]
        mu, sd = node.predict(rows)
        crit = (mu - sd) if std else (mu + 0.5 * sd)
        j0 = self._std_pick(mu, sd) if std else int(np.argmax(crit))
        top = np.argsort(-crit)[:self.SET_TOP]
        bt = torch.as_tensor(rows[0, :-3], dtype=torch.double)

        def f(Ut):
            m, s = _node_torch(node, torch.cat([bt.expand(len(Ut), -1), Ut], dim=1))
            return (m - s) if std else (m + 0.5 * s)
        self.counts["atom_tried"] += 1
        u = _box_max(f, U[top])
        if u is None:
            return trial[j0]
        pv = self.space.process[:3]
        cand = dict(design)
        cand.update({var.name: float(var.from_unit(float(x))) for var, x in zip(pv, u)})
        uc = np.clip([var.to_unit(cand[var.name]) for var in pv], 0.0, 1.0)
        mc, sc = node.predict(np.concatenate([rows[0, :-3], uc])[None])
        mc, sc = float(mc[0]), float(sc[0])
        if std:
            better = mc - sc > mu[0] and mc - sc > (mu[j0] - sd[j0] if j0 else -np.inf)
        else:
            better = mc + 0.5 * sc > crit[j0]
        if better:
            self.counts["atom_polished"] += 1
            return cand
        return trial[j0]

    def _log_psound_torch(self, v, did, lot):
        """log ``p_sound`` as a function of the encoded print or DED settings (torch, differentiable)."""
        import torch
        from torch.special import log_ndtr
        node = "print" if self.al else "ded"
        comp = _feat_comp(self.space, v["designs"][did])
        extra = [] if self.al else [np.array([getattr(self, "_fid", 0.0)])]
        pre = torch.as_tensor(np.concatenate([comp, self.sim_of(v, did)]), dtype=torch.double)
        suf = torch.as_tensor(np.concatenate([self.powder_feat(v, lot)] + extra), dtype=torch.double)
        dens_t = float(logit(0.995 if self.al else 0.99))
        nds = self.nodes[node]

        def f(Ut):
            X = torch.cat([pre.expand(len(Ut), -1), Ut, suf.expand(len(Ut), -1)], dim=1)
            (m1, s1), (m2, s2) = _node_torch(nds[0], X), _node_torch(nds[1], X)
            out = log_ndtr((m1 - dens_t) / s1) + log_ndtr((math.log10(0.06) - m2) / s2)
            if not self.al:
                m3, s3 = _node_torch(nds[2], X)
                out = out + log_ndtr((0.3 - m3) / s3)
            return out
        return f

    def _polish_settings(self, v, did, trial, ps, lot):
        """The best of ``trial`` by ``p_sound`` (``ps``), or a polished setting if its exact chance is higher."""
        j = int(np.argmax(ps))
        best = trial[j]
        pv = self.space.process[3:]
        top = np.argsort(-ps)[:self.SET_TOP]
        di = v["design_inputs"][did]
        U0 = np.array([[var.to_unit(dict(di, **trial[i])[var.name]) for var in pv] for i in top])
        self.counts["set_tried"] += 1
        u = _box_max(self._log_psound_torch(v, did, lot), U0)
        if u is None:
            return best
        cand = dict(best)
        cand.update({var.name: float(var.from_unit(float(x))) for var, x in zip(pv, u)})
        pc = self.p_sound(v, did, [cand], lot)
        if pc is not None and float(pc[0]) > float(ps[j]):
            self.counts["set_polished"] += 1
            return cand
        return best

    def _settings(self, v, lid, n_out, scale):
        """``BOFN._settings`` (the same trials, drawn in the same order) with the polish."""
        from twin import policies as P1
        self._ga_setup()
        did = v["lots"][lid]["design"]
        base = self.best_proc_design(v)
        base.update({k: v["design_inputs"][did].get(k, base[k]) for k in ATOM})
        trial = [base, {k: v["design_inputs"][did].get(k, base[k]) for k in base}] + \
            [P1.perturb(self.space, base, self.gen, 0.25) for _ in range(126)]
        ps = self.p_sound(v, did, trial, lid)
        if ps is not None:
            base = self._polish_settings(v, did, trial, ps, lid)
        return [base] + [P1.perturb(self.space, base, self.gen, scale) for _ in range(n_out - 1)]

    def _settings_design(self, v, did, n_out, scale):
        """``BOFNBlend._settings_design`` with the polish."""
        from twin import policies as P1
        self._ga_setup()
        base = self.best_proc_design(v)
        trial = [base] + [P1.perturb(self.space, base, self.gen, 0.25) for _ in range(63)]
        ps = self.p_sound(v, did, trial, None)
        if ps is not None:
            base = self._polish_settings(v, did, trial, ps, None)
        return [base] + [P1.perturb(self.space, base, self.gen, scale) for _ in range(n_out - 1)]

    # ------------------------------------------------------------------------------------------ new designs, GA
    def _ckey(self, comp):
        """A composition as the engine keys it (``Campaign.design_id``: three decimals)."""
        return tuple(round(float(comp.get(e, 0.0)), 3) for e in self.space.elements)

    def _emulator(self, v):
        """A GP per CALPHAD feature (``sim_of``'s numbers) on the composition features of up to ``EMU_N`` simulated
        designs (the newest half and a random half of the rest), refit when the results have grown by a quarter."""
        from twin.opt.gp import Node
        sims = [s for s in v["sims"] if s["kind"] == self.sim_kind and s["design"] in v["designs"]]
        if len(sims) < 30:
            return None
        if self._emu is not None and len(sims) < 2 * self._emu_n:
            return self._emu
        n = len(sims)
        idx = np.arange(n)
        if n > self.EMU_N:
            h = self.EMU_N // 2
            idx = np.concatenate([self._ga_rng.choice(n - h, self.EMU_N - h, replace=False), np.arange(n - h, n)])
        F = np.array([_feat_comp(self.space, v["designs"][sims[i]["design"]]) for i in idx])
        Y = np.array([self.sim_of(v, sims[i]["design"]) for i in idx])
        if self._emu is None:
            self._emu = [Node("gp", refit_every=self.EMU_N // 2, max_n=None, seed=int(self.seed))
                         for _ in range(Y.shape[1])]
        led = getattr(self, "think", None)
        for j, nd in enumerate(self._emu):
            nd.growth = 2.0
            if led is not None:
                nd.think = led                       # the emulator's fits are charged like the nodes' (round 6f)
            nd.fit(F, Y[:, j])
        self._emu_n = n
        return self._emu

    def _value_fn(self, v, emu, best, S):
        """The value ``_cands_new`` ranks a new design by, for designs Z (N, d) in their own units, in logs:
        log(network EI x chance of usable powder) - log(bottleneck-hours to completion)."""
        from scipy.special import log_ndtr
        dom, E = self.dom, self.dom.E
        std = self.atom_std and self.al
        bp = self.best_proc_design(v)
        base = dom.to_design(np.concatenate([np.zeros(E), [self.proc0[p.name] for p in dom.proc]]))
        pv_bp = self.proc_vec(dict(base, **{k: bp[k] for k in bp if k not in ATOM}))
        u_std = np.array([var.to_unit(self.proc0[var.name]) for var in self.space.process[:3]])
        pf = self.powder_feat(v)
        need = self._powder_need(v)
        pi = self._pi(v) if self.denom == "time" else {}
        den = _Linear(lambda d: self._denom(v, N3.TO_DONE[self.key]["new"], pi, design=d)[0], dom, self.proc0)
        rng = np.random.default_rng([int(self.seed), 591, 11, self._n_ga])
        crn = {(k, i): rng.standard_normal((S, 1)) for k, nodes in self.nodes.items() for i in range(len(nodes))}
        ready_atom = self.ready("atomize")

        def samp(k, Xk, S_):
            out = []
            for i, nd in enumerate(self.nodes[k]):
                m, s = nd.predict(Xk)
                out.append(m + s * crn[(k, i)])
            return out

        def value(Z):
            Z = np.atleast_2d(Z)
            Fs = dom.features(Z)                     # the Space's order: _feat_comp's numbers, then the settings
            comp_f = Fs[:, :E]
            simf = np.stack([nd.predict(comp_f)[0] for nd in emu], axis=1)
            X = [comp_f, simf, np.broadcast_to(pv_bp, (len(Z), len(pv_bp))), np.broadcast_to(pf, (len(Z), len(pf)))]
            if not self.al:
                X.append(np.ones((len(Z), 1)))       # copper's new designs are blend screens (fidelity 1, blend
            X = np.hstack(X)                         # powder's oxygen 0.9), as _cands_new values them
            if not self.al:
                X[:, -2] = 0.9
            comps = [self.space.composition(dom.to_design(z)) for z in Z]
            orig = self.__dict__.get("_samp")
            self._samp = samp
            try:
                u = self.utility_samples_al(comps, X, S) if self.al else self._ucu(comps, S, X_ded=X, fid=1.0)
            finally:
                if orig is None:
                    del self._samp
                else:
                    self._samp = orig
            if u is None:
                return np.full(len(Z), -np.inf)
            u = np.asarray(u, float)
            m, s = u.mean(axis=0), np.maximum(u.std(axis=0), 1e-9)
            out = AO.log_ei(m, s, best)
            if ready_atom:
                ua = np.broadcast_to(u_std, (len(Z), 3)) if std else Fs[:, E:E + 3]
                ma, sa = self.nodes["atomize"][0].predict(np.hstack([comp_f, simf, ua]))
                out = out + log_ndtr((ma - need) / np.maximum(sa, 1e-6))
            return out - np.log(np.maximum(den(Z), 1e-9))
        return value, bp

    def _sim_requests(self, v, P):
        self._ga_setup()
        node = "print" if self.al else "ded"
        if not self.ready(node) or not self.can_start_new(v):
            return super()._sim_requests(v, P)
        if any(p["kind"] == self.sim_kind for p in v["pending"]):
            return []
        key = tuple(nd.n for nodes in self.nodes.values() for nd in nodes if nd.ready())
        now = v["now_h"]
        if key == self._ga_key or now - self._ga_t < self.GA_EVERY_H:
            return []
        self._ga_key, self._ga_t = key, now
        emu = self._emulator(v)
        if emu is None:
            return []
        t0 = time.perf_counter()
        best = max(self.best_obs(v), self._best_kb)
        value, bp = self._value_fn(v, emu, best, self.S)
        dom = self.dom
        n_eval = [0]

        def acq(Z):
            n_eval[0] += len(Z)
            return value(Z)
        obs = sorted(self.observed(v), key=lambda r: -r[1])[:8]
        seeds = np.array([dom.from_design(v["design_inputs"][did]) for did, _ in obs]) if obs else \
            np.zeros((0, dom.d))
        probe = dom.sample_uniform(8, self._ga_rng)
        if not np.isfinite(acq(probe)).any():          # the network can't value a design yet
            self.counts["ga_skipped"] += 1
            return []
        cfg = AO.GAConfig(**self.GA_NET)
        gseed = int(self._ga_rng.integers(1 << 30))
        self._n_ga += 1
        # keep D_TAKEN from every design started, pending or calculated (net3's _cands_new skips a calculated design
        # that close to one started; one that close to one calculated adds nothing)
        simmed = [s["design"] for s in v["sims"] if s["kind"] == self.sim_kind and s["design"] in v["designs"]]
        used = {L["design"] for L in v["lots"].values()} | {D["design"] for D in v["deposits"].values()}
        pend_d = {k[1] for k, kinds in P.items() if k[0] == "design" and kinds & {"powder", "blend_ded"}}
        near = sorted((set(simmed) | self.started | used | pend_d) & set(v["designs"]))
        T = dom.comp_u_from_features(np.array([_feat_comp(self.space, v["designs"][d]) for d in near])) if near \
            else np.zeros((0, dom.E))
        taboo = [(T, self.D_TAKEN)]
        r = AO.run_ga(acq, dom, seeds, gseed, cfg, taboo=taboo)
        # the finalists' pool: every generation's designs (the last population alone sits in one basin)
        lo, hi = np.concatenate([np.zeros(dom.E), dom.plo]), np.concatenate([dom.hi, dom.phi])
        X = np.clip(np.vstack([r["X"]] + [np.asarray(g["X"], float) for g in r["log"]]), lo, hi)   # the log is float32
        F = np.concatenate([r["F"]] + [np.asarray(g["F"], float) for g in r["log"]])
        CV = np.concatenate([r["CV"]] + [np.asarray(g["CV"], float) for g in r["log"]])
        ok = np.isfinite(F) & (CV <= 0)
        order = [i for i in np.argsort(-F, kind="stable") if ok[i]]
        done = {self._ckey(v["designs"][d]) for d in simmed}
        std = self.atom_std and self.al
        out, keys, top, U = [], [], [], []
        for i in order:
            rule = taboo + [(np.array(U).reshape(-1, dom.E), self.D_BATCH)]
            if np.any(dom.taboo_g(X[i][None], rule) > 0):
                continue
            z = dom.to_grid(X[i])
            if z is None or np.any(dom.taboo_g(z[None], rule) > 0):
                continue
            d = dom.to_design(z)
            d.update({k: bp[k] for k in bp if k not in ATOM})          # printed at the best settings so far
            if std:
                d.update({k: self.proc0[k] for k in ATOM})
            kd = self._ckey(self.space.composition(d))
            if kd in done or kd in self._ga_keys or kd in keys:
                continue
            val = float(acq(z[None])[0])
            keys.append(kd)
            top.append(val)
            U.append(dom.comp_u(z[None])[0])
            out.append(_ann(dict(kind=self.sim_kind, design=d), "GA finalist: the network's EI x p(powder) per "
                            "bottleneck-hour, CALPHAD emulated; to the real calculation ($1)", float(np.exp(val))))
            if len(out) >= self.K_FINAL:
                break
        self._ga_keys |= set(keys)
        self.counts["ga_runs"] += 1
        self.counts["ga_finalists"] += len(out)
        self.counts["ga_evals"] += n_eval[0]
        wall = time.perf_counter() - t0
        rec = dict(day=round(now / 24.0, 3), seed=gseed, n_eval=n_eval[0], wall_s=round(wall, 3), best=float(best),
                   finalists=len(out), values=[round(x, 4) for x in top], emu_n=int(self._emu_n), nodes=list(key),
                   atom_std=bool(std), print_settings={k: bp[k] for k in bp if k not in ATOM},
                   gens=[(g["gen"], float(np.max(np.where(g["CV"] <= 0, g["F"], -np.inf))), int(np.sum(g["CV"] <= 0)))
                         for g in r["log"]],
                   designs=[a["design"] for a in out])
        self.ga_log.append(rec)
        self._ga_logger.write(rec, dict(X=r["X"].astype(np.float32), F=r["F"].astype(np.float32),
                                        CV=r["CV"].astype(np.float32), taken=T.astype(np.float32)))
        led = getattr(self, "think", None)
        if led is not None:
            from twin.opt import think6
            sizes = [nd.n for nodes in self.nodes.values() for nd in nodes if nd.ready()]
            fam = "pkgfn3" if self.acq == "kg" else "bofn3"
            think6.charge(led, "acq", think6.net_acq_s(fam, self.key, sizes, "new") * n_eval[0] / self.N_NET)
        return out

    def datasets(self, v):
        """The old networks' training rows, with one fix (issue 591's audit): the atomize node learns each lot's yield
        at the settings that lot was atomized with (``L["proc"]``), not the design's first registered settings
        (``design_inputs``), which ``Base2.datasets`` used, so a lot made at polished settings taught the node
        about settings never run."""
        D = super().datasets(v)
        if "atomize" not in D:
            return D
        X = []
        for lid, L in v["lots"].items():                     # Base2.datasets' loop and filters, in its order
            m = L["measured"]
            if L.get("gas") or "yield" not in m or self.sim_of(v, L["design"]) is None:
                continue
            if ((m["yield_node"] if "yield_node" in m else m["yield"]) or {}).get("cut_yield_frac") is None:
                continue
            d = dict(v["design_inputs"][L["design"]])
            d.update({k: L["proc"][k] for k in ATOM if isinstance(L.get("proc"), dict) and k in L["proc"]})
            X.append(self.atom_x(v, L["design"], d))
        if len(X) == len(D["atomize"][0]):
            self.counts["atom_rows_lot_settings"] = len(X)
            D["atomize"] = (X, D["atomize"][1])
        return D

    def _prescreen(self, v, free):
        keep = super()._prescreen(v, free)
        if not getattr(self, "_ga_keys", None):
            return keep
        ga = {s["design"] for s in free if self._ckey(v["designs"][s["design"]]) in self._ga_keys}
        self.counts["ga_finalists_kept"] += len(ga - keep)
        return keep | ga


class Net6GA(_NetGA, N6.Net6):
    name = "bofn3_ga"


class PKGFN6GA(_NetGA, N6.PKGFN6):
    name = "pkgfn3_ga"
    acq = "kg"


def make(name, key, seed, crucible=None):
    cls, acq = {"bofn3_ga": (Net6GA, "ei"), "pkgfn3_ga": (PKGFN6GA, "kg")}[name]
    p = cls(key, seed, crucible)
    p.name, p.acq, p.denom = name, acq, "time"
    return p
