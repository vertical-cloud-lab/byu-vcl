"""``pkgfn_authors``: the authors' pKGFN deciding in the twin (PR 606, stage 0). Everything is simulated.

**What is the authors'** (frazier-lab/partial_kgfn at 501924b, vendored in ``twin/opt/vendor_pkgfn``; its docstring
lists the files, the two-line patch and the BoTorch 0.18.1 shims): the GP network (``GaussianProcessNetwork``, one
node GP each from ``initialize_GP``, fitted by ``fit_gp_network``), the acquisition (``PartialKnowledgeGradientFN``:
8 fantasies, 64 inner samples, the inner max over 10 Thompson-sample maximizers, 10 local points within 0.2 of the
posterior-mean maximizer and that maximizer), its optimizer (``optimize_discrete_acqf_for_function_network`` with
``impose_assump=True``), the node choice (``get_suggested_node_and_input``, algo ``"pKGFN"``: each group's best
acquisition over its cost, the argmax) and the posterior-mean maximizer (``optimize_posterior_mean``).

**What is bofn7's** (``BOFN7`` is the base class): the old start until three tests, the routine steps every arm
shares (``advance2``: print each new lot, test each sound build), the data routing (``net_data``: each node's rows
from the twin's own records, the nodes of ``bofn7.spec``), the domain (``acqopt.Domain``: exact limits, the 0.001 wt%
grid), the cost line (``AO.CostModel.from_view``), designs in flight (``work_state``), reprints (``reprint``,
``reuse_lots``, ``reuse_state``, ``REUSE_USD``), the open-calculation requests (``sim_requests``, ``DEFER_SIMS``), the
objective and constraints (``objective``: ``gpbo7``'s utility, with the mineral-burden term and cap), the logs and
counters.

**The problem.** bofn7's nodes, in its order, with each node's inputs laid out as the authors' network reads them
(the design columns it reads, then its parents' outputs). Columns other than the composition come first, then the
composition (W), then the parents, so that the parts of an input that come bundled in a physical item form the last
columns, which the authors' optimizer fixes (below). Node groups, each a lab action (``GROUPS``):

* ``C``, the CALPHAD nodes (aluminum: Kou's index, the liquidus; copper: freezing range, beta, kappa, liquidus).
  Inputs: W. Action: the open calculation of a new composition, ``dict(kind="sim_open", design=...)`` (its cost from
  the engine's estimate, $1). A root group: the authors' optimizer searches W over the box.
* ``P``, the powder nodes (log oxygen, satellites). Inputs: atomizer settings, W, CALPHAD. Action: a new lot of a
  composition that has an open calculation, at the chosen atomizer settings (``powder_action``), after which the
  routine chain prints and tests it; cost: bofn7's cost line for a new design (powder plus the chain), one number per
  decision (the authors' costs are constants per node): the line's median over the compositions offered.
* ``R`` (aluminum), the part nodes (log porosity, log crack density). Inputs: print settings, W, CALPHAD, powder.
  Action: a reprint on a lot in stock (bofn7's ``reprint``: the bars at the chosen settings, eight cubes around them,
  then tested if sound), at ``REUSE_USD`` ($900, bofn7's price for it).
* ``T`` (aluminum), the property nodes (yield strength, log elongation). Inputs: the build's print settings, W,
  CALPHAD, its porosity and cracks. Action: testing a build no test is coming for (``dict(kind="test", build=...)``:
  in practice a build the routine skipped as unsound, since it tests every sound one), at the engine's estimate.
  Every input is fixed by the build, so its value is the acquisition at that input.
* Copper has no reprint (bofn7 has none) and its tensile and immersion are routine, so its part and property groups
  have no action: their cost is set above any budget, which the authors' own budget check skips.

**The inventory of parent outputs** (digital-alloy-lab PR 656's change 4, replacing ``retrieve_available_evaluations``,
which combines every observed output of every parent group): the items the lab holds, read from the view. ``P``:
every composition with an open calculation (its W and CALPHAD outputs), less those with a powder in flight. ``R``:
bofn7's ``reuse_lots`` (W, CALPHAD, the lot's powder as first seen). ``T``: untested builds with no test queued,
pending or already asked for (the build's settings, W, CALPHAD, its porosity and cracks, the values its part rows
have). An item's fixed part is W plus the parents' outputs (all of it for ``T``), so the authors' fixed-feature
optimizer (``FixedFeatureAcquisitionFunction`` on the last columns) searches only the group's own settings, and the
box it is given is cut to those columns (``_search``; their code takes the bounds of every active input). The CALPHAD
nodes learn from every open calculation in the view, not only compositions with a lot as in bofn7 (``net_data``), so
an evaluation of ``C`` enters the model.

**The search** (``EFFORT``, ``PKGFN_EFFORT``; PR 656's change 7): ``"reduced"`` by default, 2 restarts and 16 raw
samples for each KG search (the authors: 10 d and 100 d, d the design's dimension), 10 restarts and 100 raw samples for
each Thompson-sample maximizer (the authors: 10 d and 100 d), the posterior-mean maximizer as the authors run it
(20 restarts, 1,024 raw samples); ``"authors"`` is theirs throughout. KG raw samples are scored 8 at a time (PR 656's
change 6, memory only: a candidate's value does not depend on its chunk).

**The box and the domain.** The authors search the unit box. With the twin's objective (0 above the aluminum
mineral-burden cap, and the burden term) almost every box design is worth 0, so on frozen data the posterior-mean
maximizer, and with it every group's KG, came out 0 and the choice fell to the first group. ``CAPS`` (off by default,
untested to completion) holds the searches over the composition to the domain's linear caps.

**Free inputs into the domain.** The authors' optimizer returns a point of the unit box. Settings map by
``Domain.from_unit`` (inside their ranges by construction). A composition from ``C`` is mapped into the domain
(``to_domain``): amounts below the floor to 0 or the floor and at most ``k_max`` elements, the largest kept (acqopt's
GA repair), at least ``k_min`` (the largest absent ones raised to the floor), each linear cap that is exceeded met by
scaling its members down, then ``make_exact`` and ``to_grid`` (the lab's 0.001 wt% grid); if that fails, the nearest
of 512 uniform feasible designs. ``counts["mapped"]``, ``["mapped_changed"]``, ``["mapped_fallback"]`` count it. A new
design's settings the group does not choose (a new composition's atomizer and print settings for its calculation's
design record; a new lot's print settings) are the posterior-mean maximizer's.

**The objective** is bofn7's (``gpbo7``'s utility as a ``GenericMCObjective`` on the outputs ys, log_el, (log_rate,)
log_por, log_crack, with X for the mineral-burden term and the aluminum cap). The authors' acquisition takes no
constraints, so the density bar and the crack-free rule are folded in as BoTorch's ``apply_constraints`` does it (the
utility times a sigmoid of each constraint, ``eta`` = 1e-3, infeasible cost 0 since the utility is at least 0): the
objective of ``ConstrainedMCObjective``. Note the authors' KG averages the inner samples' node values before it applies
the objective, so there the constraints act on the posterior mean of porosity and cracks.

**Noise.** Every node GP is the authors' ``initialize_GP(noisy=True)``: a ``SingleTaskGP`` with a fitted noise level
(the twin's readings are noisy), at BoTorch 0.18.1's defaults (the authors' 0.8.4 had others). bofn7's stage-0 known
per-row crack variances (``NodeFitFixed``) and its bars-scatter constraints are not used: the authors' model has no
per-row variances. A node is refitted only when its rows changed since the last decision (the authors' loop refits the
nodes it evaluated).

**One choice a decision** (the authors' q = 1; their acquisition has no designs in flight): a decision is made when
new work can start, the data changed since the last decision (rows, lots, builds, tests or calculations) or the last
choice was refused; otherwise only the routine steps go out. No P(made) term (the authors have none).

**Thinking time.** Each node refit is charged ``think6.map_fit_s`` as bofn7 charges its fits; the acquisition is
charged ``gpbo_ga.opt_acq_s`` with the decision's counted acquisition evaluations (KG, Thompson and posterior-mean)
and bofn7's ``think_draws``: a size-based stand-in, not a law measured for pKGFN. Measured CPU is logged.
"""
from __future__ import annotations

import math
import os
import time
import warnings

import numpy as np
import torch

from twin.opt import acqopt as AO
from twin.opt import bo7 as B7
from twin.opt import bofn7 as BF
from twin.opt import gpbo_ga as GG
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3
from twin.opt import vendor_pkgfn

POLICIES = ("pkgfn_authors",)
WHY = "pKGFN (the authors' code): the group's partial KG per $, the best of the groups"

V = vendor_pkgfn.load()
dko, rot, dgn = V.dko, V.rot, V.dgn
from botorch.acquisition.fixed_feature import FixedFeatureAcquisitionFunction  # noqa: E402
from botorch.acquisition.objective import GenericMCObjective  # noqa: E402
from botorch.utils.objective import apply_constraints  # noqa: E402

GROUPS = ("C", "P", "R", "T")
UNAVAILABLE = 1e15                 # a group with no action: a cost above any budget (the authors' budget check skips it)
C_FLOOR_USD = 1.0                  # the CALPHAD step's least cost: the engine prices the open node at $0, and the
#                                    authors divide each value by its cost, so $0 would make it win every time
#                                    (review 2, finding 7); $1 is what the frozen check used
EFFORT = os.environ.get("PKGFN_EFFORT", "reduced")
PRESETS = {"authors": {}, "reduced": {"kg": (2, 16), "ts": (10, 100)}}
INIT_CHUNK = int(os.environ.get("PKGFN_INIT_CHUNK", 8))
MAX_ITEMS = int(os.environ.get("PKGFN_MAX_ITEMS", 0)) or None      # tests only: at most this many items a group
STATS = {}                          # this process: {kind: {calls, s, evals}} of every optimize_acqf call
_CAPS = {"cons": None}              # the deciding planner's linear caps on the composition columns (``pk_decide``)


# ================================================================================================== the authors' hooks
def available_parent_outputs(model, node_idx):
    """Replacement for the authors' ``retrieve_available_evaluations`` (PR 656's change 4): the items the lab holds for
    the group whose representative node is ``node_idx`` (``PKGFNAuthors._inventory``). An empty table, not None, when
    there is none: the authors' caller converts it before its None check, and an empty table takes their own "no valid
    input" path, (None, -inf)."""
    inv = getattr(model, "inventory", None) or {}
    rows = inv.get(int(node_idx))
    if rows is None:
        raise KeyError(f"no inventory for node {int(node_idx)}")
    return rows[0]


def _kind(acq):
    a = acq.acq_func if isinstance(acq, FixedFeatureAcquisitionFunction) else acq
    name = type(a).__name__
    if name == "ThompsonSamplingFN":
        return "ts"
    if name == "qSimpleRegret":
        return "pm"
    return "kg"


_optimize_acqf = dko.optimize_acqf


def _search(*args, **kwargs):
    """``optimize_acqf`` as the authors' code calls it, with PR 656's changes 6 and 7 (the search effort, KG raw
    samples scored ``INIT_CHUNK`` at a time) and this adapter's bundled items: a fixed-feature problem's box is cut to
    its free columns (the first ones), and one with none is evaluated at its fixed input."""
    args = list(args)
    acq = kwargs.get("acq_function", args[0] if args else None)
    kind = _kind(acq)
    opts = dict(kwargs.get("options") or {})
    preset = PRESETS[EFFORT].get(kind)
    if preset is not None:
        kwargs["num_restarts"], kwargs["raw_samples"] = preset
        opts["batch_limit"] = preset[0]
    raw = kwargs.get("raw_samples") or INIT_CHUNK
    chunk = INIT_CHUNK if kind == "kg" else 64
    opts["init_batch_limit"] = min(int(opts.get("init_batch_limit", raw)), chunk)
    kwargs["options"] = opts
    t0 = time.process_time()
    st = STATS.setdefault(kind, {"calls": 0, "s": 0.0, "evals": 0})
    if isinstance(acq, FixedFeatureAcquisitionFunction):
        n_free = int(acq.d) - int(acq.values.shape[-1])
        if n_free == 0:
            with torch.no_grad():
                val = acq.acq_func(acq.values.reshape(1, 1, -1)).reshape(1)
            st["calls"] += 1
            st["evals"] += 1
            st["s"] += time.process_time() - t0
            return torch.zeros(1, 1, 0, dtype=torch.double), val
        b = kwargs.get("bounds")
        kwargs["bounds"] = b[:, :n_free]
    elif _CAPS["cons"] is not None:
        # a search over the composition (Thompson-sample and posterior-mean maximizers over the whole design, the
        # CALPHAD group's KG over W; W is the first columns of both): the domain's linear caps as BoTorch inequality
        # constraints, as acqopt's polish passes them (the module docstring)
        kwargs["inequality_constraints"] = _CAPS["cons"]
    n = [0]

    def count(mod, inp):                                   # candidates evaluated (the log, the thinking-time stand-in)
        X = inp[0]
        n[0] += int(np.prod(X.shape[:-2])) if X.dim() > 2 else 1

    h = acq.register_forward_pre_hook(count)
    try:
        out = _optimize_acqf(*args, **kwargs)
    finally:
        h.remove()
        st["calls"] += 1
        st["evals"] += n[0]
        st["s"] += time.process_time() - t0
    return out


dko.retrieve_available_evaluations = available_parent_outputs
dko.optimize_acqf = _search
rot.optimize_acqf = _search


# ================================================================================================== the problem
class TwinProblem:
    """The twin's network in the authors' problem format (the attributes their code reads; compare their
    ``PharmaFunctionNetwork`` and PR 656's ``AlloyNetworkProblem``)."""

    impose_assumption = True

    def __init__(self, d, parent_nodes, active, groups, node_costs):
        self.dim = int(d)
        self.n_nodes = len(parent_nodes)
        self.bounds = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
        self.parent_nodes = [list(p) for p in parent_nodes]
        self.active_input_indices = [list(a) for a in active]
        self.node_groups = [list(g) for g in groups]
        self.node_dims = [len(a) + len(p) for a, p in zip(active, parent_nodes)]
        self.node_costs = list(node_costs)
        self.parent_bounds = None
        self.dag = V.dag.DAG(parent_nodes=self.parent_nodes)


# ================================================================================================== the planner
class PKGFNAuthors(BF.BOFN7):
    """bofn7 with the decision replaced by the authors' pKGFN (the module docstring)."""

    name = "pkgfn_authors"

    def _setup_opt(self):
        first = getattr(self, "pk_groups", None) is None
        super()._setup_opt()
        if not first:
            return
        dom, E = self.dom, self.dom.E
        W = list(range(E))
        names = [nd.name for nd in self.nodes]
        ix = {n: i for i, n in enumerate(names)}
        self.pk_parents = [[ix[p] for p in nd.parents] for nd in self.nodes]
        # each node's design columns: those other than the composition first, then the composition
        self.pk_active = [[c for c in nd.cols if c not in W] + [c for c in nd.cols if c in W] for nd in self.nodes]
        cal = [c for c, _ in (BF.AL_CALPHAD if self.al else BF.CU_CALPHAD)]
        props = ["ys", "log_el"] + ([] if self.al else ["log_rate"])
        self.pk_groups = {"C": [ix[c] for c in cal], "P": [ix[p] for p in BF.POWDER],
                          "R": [ix["log_por"], ix["log_crack"]], "T": [ix[p] for p in props]}
        self.pk_out = [ix[o] for o in self.out]
        self.pk_atom = [E + [v.name for v in dom.proc].index(a) for a in BF.ATOM]
        self.pk_print = [j for j in range(E, dom.d) if j not in self.pk_atom]
        self.pk_gps = {}                 # node -> (X, Y, fitted GP): refitted only when its rows change
        self.pk_last = None              # the data's signature at the last decision
        self.pk_sent = dict(sims=set(), tests=set())
        self.pk_log = []
        self.counts.update(pk_decisions=0, mapped=0, mapped_changed=0, mapped_fallback=0, pk_refits=0,
                           pk_choice_C=0, pk_choice_P=0, pk_choice_R=0, pk_choice_T=0, pk_none=0, pk_wait=0)

    # ------------------------------------------------------------------------------------------ data
    def net_data(self, v):
        """bofn7's rows, with the CALPHAD nodes also learning from open calculations of compositions with no lot (an
        evaluation of group ``C``)."""
        N = super().net_data(v)
        dom, sp = self.dom, self.space
        cal = self.calphad(v)
        started = {BF.comp_key(sp, v["designs"][L["design"]]) for L in v["lots"].values()}
        C = [c for c, _ in (BF.AL_CALPHAD if self.al else BF.CU_CALPHAD)]
        for k in sorted(set(cal) - started):
            u = dom.to_unit(dom.from_design(dict(dict(zip(sp.elements, k)), **self.proc0)))[0]
            for j, c in enumerate(C):
                N.add(c, u, [], cal[k][j])
        return N

    def _xy(self, N, k):
        nd = self.nodes[k]
        U, Pa, Y = N.rows[nd.name]
        if not U:
            return None, None
        U = np.array(U)
        X = np.hstack([U[:, self.pk_active[k]], np.array(Pa).reshape(len(U), -1)])
        return torch.as_tensor(X, dtype=torch.double), torch.as_tensor(np.array(Y), dtype=torch.double).unsqueeze(-1)

    def _network(self, N, problem):
        """The authors' ``GaussianProcessNetwork`` on bofn7's rows; a node is refitted (``initialize_GP`` with
        ``noisy=True``, ``fit_gp_network``) only when its rows changed. None while a node has fewer than two rows."""
        trX, trY, gps, refit = [], [], [], []
        for k in range(len(self.nodes)):
            X, Y = self._xy(N, k)
            if X is None or len(X) < 2:
                return None, None
            old = self.pk_gps.get(k)
            if old is not None and old[0].shape == X.shape and torch.equal(old[0], X) and torch.equal(old[1], Y):
                gp = old[2]
            else:
                gp = None
                refit.append(k)
            trX.append(X)
            trY.append(Y)
            gps.append(gp)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for k in refit:
                gps[k] = dgn.initialize_GP(train_X=trX[k], train_Y=trY[k], modified_prior=False, noisy=True)
            model = dgn.GaussianProcessNetwork(train_X=trX, train_Y=trY, dag=problem.dag,
                                               active_input_indices=problem.active_input_indices,
                                               node_groups=problem.node_groups, node_GPs=gps, problem=problem,
                                               noisy=True)
            for k in refit:
                dgn.fit_gp_network(model, idx=k)
                self.pk_gps[k] = (trX[k], trY[k], model.node_GPs[k])
                self.counts["pk_refits"] += 1
                self._charge_fit("fit", len(trX[k]))
        return model, refit

    def _objective(self, D):
        """bofn7's objective and constraints (``gpbo7``'s), on the network's node values, constraints folded in as
        ``apply_constraints`` does (the module docstring)."""
        ref = getattr(D, "cu_ref", None)                  # copper's reference rate (bofn7's rule); aluminum has none
        obj, cons = self.objective(ref[1] if ref else 9.0)
        out = torch.as_tensor(self.pk_out, dtype=torch.long)

        def f(Y, X=None):
            Z = Y.index_select(-1, out)
            Xb = None if X is None else X.expand(Z.shape[:-1] + X.shape[-1:])
            u = obj(Z, X=Xb)
            if cons:
                u = apply_constraints(obj=u, constraints=cons, samples=Z, infeasible_cost=0.0, eta=1e-3)
            return u

        return GenericMCObjective(f)

    # ------------------------------------------------------------------------------------------ the inventory
    def _inventory(self, v, N, inflight_ids, acts):
        """Each group's items (the module docstring): {representative node: (rows, items)}."""
        dom, sp = self.dom, self.space
        cal = self.calphad(v)
        lots = v["lots"]
        inv = {}
        # P: compositions with an open calculation, less those with a powder in flight
        busy = set()
        for did in inflight_ids:
            if did in v["designs"]:
                busy.add(BF.comp_key(sp, v["designs"][did]))
        for a in list(self.todo) + list(acts):
            if a.get("kind") == "powder":
                busy.add(BF.comp_key(sp, sp.composition(a["design"])))
        rows, items = [], []
        for k in sorted(cal):
            if k in busy:
                continue
            u = dom.to_unit(dom.from_design(dict(dict(zip(sp.elements, k)), **self.proc0)))[0]
            rows.append(list(u[:dom.E]) + list(cal[k]))
            items.append(k)
        inv["P"] = (rows, items)
        # R: lots in stock for a reprint (aluminum)
        rows, items = [], []
        for lid in self.reuse_lots(v):
            L = lots[lid]
            k = BF.comp_key(sp, v["designs"][L["design"]])
            pw = self._lot_snap.get(lid)
            if k not in cal or pw is None:
                continue
            u = dom.to_unit(B7._z(dom, v["design_inputs"][L["design"]], L.get("proc")))[0]
            rows.append(list(u[:dom.E]) + list(cal[k]) + list(pw))
            items.append(lid)
        inv["R"] = (rows, items)
        # T: untested builds no test is coming for (aluminum)
        rows, items = [], []
        if self.al:
            from twin.opt import noisefix606 as NF
            nine = NF.fixed(self)
            tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
            pend = {p["key"][1] for p in v.get("pending", []) if p.get("key") and p["key"][0] == "build"}
            queued = {a.get("build") for a in list(self.todo) + list(acts) if a.get("kind") == "test"}
            for bid, B in sorted(v["builds"].items()):
                if bid in tested or bid in pend or bid in queued or bid in self.pk_sent["tests"]:
                    continue
                if not B.get("_asked") or not B.get("skip"):
                    continue                                      # a sound build: the routine tests it
                k = BF.comp_key(sp, v["designs"][B["design"]])
                if k not in cal:
                    continue
                L = lots.get(B["lot"]) or {}
                m = B["measured"][int(B.get("bars_at", 0))]
                proc = dict(L.get("proc") or {})
                proc.update({kk: x for kk, x in (m.get("params") or {}).items() if kk not in proc})
                u = dom.to_unit(B7._z(dom, v["design_inputs"][B["design"]], proc))[0]
                lp = math.log(max(1.0 - float(m["rel_density"]), B7.LOG_POR_FLOOR))
                lc = NF.nine_cubes(B)["y"] if nine else math.log(max(float(m["crack_density"]), 0.0) + B7.CRACK_OFF)
                rows.append(list(u[self.pk_print]) + list(u[:dom.E]) + list(cal[k]) + [lp, lc])
                items.append(bid)
        inv["T"] = (rows, items)
        if MAX_ITEMS:
            inv = {g: (r[:MAX_ITEMS], it[:MAX_ITEMS]) for g, (r, it) in inv.items()}
        return inv

    # ------------------------------------------------------------------------------------------ the domain
    def to_domain(self, z):
        """A composition (and settings) from the box into the domain (the module docstring). Returns (z, changed,
        fallback)."""
        dom = self.dom
        z0 = np.array(z, float)
        z = z0.copy()
        W = z[:dom.E]
        W[:] = np.clip(W, 0.0, dom.hi)
        low = (W > 0) & (W < dom.floor)
        W[low] = np.where(W[low] >= dom.floor / 2, dom.floor, 0.0)
        kmin, kmax = dom.k_range
        on = np.where(W > 0)[0]
        if len(on) > kmax:                                       # the largest k_max (unit amounts): acqopt's repair
            drop = on[np.argsort(W[on] / dom.hi[on], kind="stable")[:len(on) - kmax]]
            W[drop] = 0.0
        on = np.where(W > 0)[0]
        if len(on) < kmin:
            off = [i for i in np.argsort(-(z0[:dom.E] / dom.hi), kind="stable") if W[i] == 0]
            for i in off[:kmin - len(on)]:
                W[i] = dom.floor
        for _ in range(20):                                      # each exceeded cap: its members scaled down
            bad = False
            for row, cap in zip(dom.A, dom.b):
                s = float(row @ W)
                if s > cap:
                    bad = True
                    m = (row > 0) & (W > 0)
                    W[m] *= (cap / s) * (1 - 1e-9)
            low = (W > 0) & (W < dom.floor)
            if low.any():
                bad = True
                W[low] = np.where(W[low] >= dom.floor / 2, dom.floor, 0.0)
            if not bad:
                break
        z[dom.E:] = np.clip(z[dom.E:], dom.plo, dom.phi)
        ze = dom.make_exact(z)
        zg = dom.to_grid(ze) if ze is not None else None
        fallback = zg is None or bool(dom.check_exact(zg))
        if fallback:
            Zs = dom.sample_uniform(512, np.random.default_rng([int(self.seed), 606, int(self.n_dec)]))
            Zs[:, dom.E:] = z[dom.E:]
            G = [dom.to_grid(x) for x in Zs]
            ok = [g for g in G if g is not None and not dom.check_exact(g)]
            u0 = dom.to_unit(z0[None])[0]
            zg = min(ok, key=lambda g: float(np.sum((dom.to_unit(g[None])[0] - u0) ** 2)))
        changed = bool(np.max(np.abs(dom.to_unit(zg[None])[0] - dom.to_unit(z0[None])[0])) > 1e-9)
        self.counts["mapped"] += 1
        self.counts["mapped_changed"] += int(changed)
        self.counts["mapped_fallback"] += int(fallback)
        return zg, changed, fallback

    # ------------------------------------------------------------------------------------------ deciding
    def rejected(self, a, why):
        if a.get("_pk"):
            self.pk_last = None                 # the choice was refused: decide again at the next call
            if a.get("kind") == "test":
                self.pk_sent["tests"].discard(a.get("build"))
        return super().rejected(a, why)

    def _signature(self, v, N):
        return (tuple(len(N.rows[nd.name][2]) for nd in self.nodes), len(v["lots"]), len(v["builds"]),
                len(v["tests"]), len(v["sims"]), len(v.get("deposits", {})))

    def _propose(self, v, n):
        self._setup_opt()
        if self.OLD_START and not self._informative(v):
            self.counts["old_start"] = self.counts.get("old_start", 0) + 1
            self._old_start = True
            return P3.GPBO3.propose(self, v, n)
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n or not self.can_start_new(v):
            return acts[:n]
        obs = self.observed(v)
        inflight, failed = self.work_state(v, obs, acts)
        self.counts["failed"], self.counts["inflight"] = len(failed), len(inflight)
        self.reuse_state(v)                                      # bofn7's bookkeeping of reprints in flight
        N = self.data(v)
        sig = self._signature(v, N)
        if sig == self.pk_last:
            self.counts["pk_wait"] += 1
            return acts[:n]
        t0, c0 = time.perf_counter(), time.process_time()
        s0 = {k: dict(x) for k, x in STATS.items()}
        dom = self.dom
        D = N.D
        cost = AO.CostModel.from_view(self, v, dom, self.opt_rng)
        inv = self._inventory(v, N, inflight, acts)
        # node costs: the group's cost on its first node, 0 on the others (the authors sum a group's node costs)
        gcost = {"C": max(C_FLOOR_USD, float(v["estimate"](dict(kind="sim_open", design=dict(self.proc0))))
                          if self._est_ok(v) else 1.0)}
        Zp = [dom.from_design(dict(dict(zip(self.space.elements, k)), **self.proc0)) for k in inv["P"][1]]
        gcost["P"] = float(np.median(cost(np.array(Zp)))) if Zp else UNAVAILABLE
        gcost["R"] = BF.REUSE_USD if (self.al and inv["R"][0]) else UNAVAILABLE
        gcost["T"] = float(v["estimate"](dict(kind="test", build=inv["T"][1][0]))) if (self.al and inv["T"][0]) \
            else UNAVAILABLE
        core = self.pk_decide(N, D, inv, gcost, float(v["budget_left"]))
        if core is None:
            self.todo[0:0] = acts
            return P3.GPBO3.propose(self, v, n)
        group, gi, new_x, vals, z_best, rec = core
        rec["day"] = round(v["now_h"] / 24.0, 4)
        a = None
        if group is None or not math.isfinite(vals[gi]) or new_x is None or (isinstance(new_x, list) and not new_x):
            self.counts["pk_none"] += 1
        else:
            x = new_x.detach().reshape(-1).numpy()
            a = self._act(v, group, x, z_best, inv, cost, vals[gi], rec)
        self.pk_last = sig
        c_acq = {k: STATS[k]["evals"] - s0.get(k, {}).get("evals", 0) for k in STATS}
        rec.update(cpu_s=round(time.process_time() - c0, 2), wall_s=round(time.perf_counter() - t0, 2), evals=c_acq,
                   search_s={k: round(STATS[k]["s"] - s0.get(k, {}).get("s", 0.0), 2) for k in STATS})
        self.pk_log.append(rec)
        self.last_decision = rec
        self.counts["pk_decisions"] += 1
        self.counts["decisions"] += 1
        self.counts["picks"] += int(a is not None)
        led = getattr(self, "think", None)
        if led is not None:
            from twin.opt import think6
            nrow = int(np.mean([len(N.rows[nd.name][2]) for nd in self.nodes]))
            think6.charge(led, "acq", GG.opt_acq_s(nrow, int(sum(c_acq.values())), 0, self.think_draws(), 1))
        if self.log.on:
            self.log.write(dict(campaign=self.key, policy=self.name, seed=int(self.seed), **rec,
                                versions=GG._versions(), source=V.source, shims=list(V.shims)), {})
        self.n_dec += 1
        if a is not None:
            acts.append(a)
        return acts[:n]

    def pk_decide(self, N, D, inv, gcost, budget):
        """The decision itself, from the rows ``N`` (bofn7's ``NetData``), the inventory ``inv`` and each group's cost:
        the authors' network, posterior-mean maximizer and node choice. Returns (group, its index, the chosen node
        input, every group's acquisition per $, the posterior-mean maximizer as a design, the log record), or None
        while a node has fewer than two rows."""
        dom = self.dom
        t0 = time.process_time()
        node_costs = [0.0] * len(self.nodes)
        for g in GROUPS:
            node_costs[self.pk_groups[g][0]] = gcost[g]
        problem = TwinProblem(dom.d, self.pk_parents, self.pk_active, [self.pk_groups[g] for g in GROUPS], node_costs)
        model, refit = self._network(N, problem)
        if model is None:
            return None
        t_fit = time.process_time() - t0
        model.inventory = {}
        for g in ("P", "R", "T"):
            rows = inv[g][0]
            ncol = problem.node_dims[self.pk_groups[g][0]] - (len(self.pk_print) if g == "R" else
                                                               len(self.pk_atom) if g == "P" else 0)
            model.inventory[self.pk_groups[g][0]] = (
                torch.as_tensor(rows, dtype=torch.double) if rows else torch.zeros(0, ncol, dtype=torch.double), g)
        objective = self._objective(D)
        seed = int(self.opt_rng.integers(1 << 30))
        torch.manual_seed(seed)
        _CAPS["cons"] = self.caps() if self.CAPS else None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                best_design, best_post_mean = rot.optimize_posterior_mean(model=model, problem=problem,
                                                                          objective=objective)
                t_pm = time.process_time() - t0 - t_fit
                new_x, new_node, vals, cands = rot.get_suggested_node_and_input(
                    algo="pKGFN", remaining_budget=float(budget), problem=problem, model=model,
                    best_obs_val=None, best_post_mean=best_post_mean, best_design=best_design, objective=objective,
                    impose_assump=True)
        finally:
            _CAPS["cons"] = None
        vals = [float(x) for x in vals]
        gi = [self.pk_groups[g] for g in GROUPS].index(list(new_node)) if new_node is not None else None
        group = GROUPS[gi] if gi is not None else None
        bd = best_design.detach().reshape(-1).numpy()
        z_best = dom.from_unit(bd[None])[0]
        rec = dict(group=group, acq_per_usd=dict(zip(GROUPS, vals)), costs=dict(gcost), caps=bool(self.CAPS),
                   n_items={g: len(inv[g][1]) for g in inv}, refit=[self.nodes[k].name for k in refit],
                   best_post_mean=float(best_post_mean), seed=seed, fit_cpu_s=round(t_fit, 2),
                   pm_cpu_s=round(t_pm, 2), n_rows={nd.name: len(N.rows[nd.name][2]) for nd in self.nodes},
                   effort=EFFORT, preset=PRESETS[EFFORT], max_items=MAX_ITEMS)
        model.inventory = None
        return group, gi, new_x, vals, z_best, rec

    # The searches over the composition are held to the domain's linear caps (the alloying total, aluminum's group caps
    # and its mineral-burden cap; ``Domain.A``, ``Domain.b``) as BoTorch inequality constraints. Without them the box's
    # designs are almost all above the mineral-burden cap (any scandium above a few hundredths of a percent is), where
    # the objective is 0, so the posterior-mean maximizer found 0, every group's KG was 0 and the choice fell to the
    # first group by default (the first frozen test, ``out/twin6/checks/pilot606/stage0/arms/pkgfn``). Off (the
    # default, ``PKGFN_CAPS=1`` for on): the authors' box alone. On is untested to completion: one decision on the
    # frozen data did not finish in 14 minutes of wall time on the shared runner (SLSQP and hit-and-run raw samples
    # for the posterior-mean maximizer's 20 restarts and 1,024 raw samples are the likely cost)
    CAPS = os.environ.get("PKGFN_CAPS", "0") == "1"

    def caps(self):
        """The domain's linear caps ``A w <= b`` on the amounts, in unit coordinates (w = u hi) on the first E
        columns, as BoTorch's ``(indices, coefficients, rhs)`` for ``sum coef x >= rhs``."""
        dom = self.dom
        out = []
        for row, cap in zip(dom.A, dom.b):
            idx = np.where(row != 0)[0]
            out.append((torch.as_tensor(idx, dtype=torch.long),
                        torch.as_tensor(-row[idx] * dom.hi[idx], dtype=torch.double), -float(cap)))
        return out

    @staticmethod
    def _est_ok(v):
        try:
            v["estimate"](dict(kind="sim_open", design={}))
            return True
        except Exception:                                        # noqa: BLE001
            return False

    def _act(self, v, group, x, z_best, inv, cost, val, rec):
        """The chosen node input as the lab's action (the module docstring)."""
        dom, sp = self.dom, self.space
        E = dom.E
        self.counts[f"pk_choice_{group}"] += 1
        if group == "C":
            # a new composition's design record (its routine print's settings, if it is made later): the
            # posterior-mean maximizer's settings
            z = z_best.copy()
            z[:E] = np.clip(x[:E], 0.0, 1.0) * dom.hi
            zg, changed, fb = self.to_domain(z)
            d = dom.to_design(zg)
            k = BF.comp_key(sp, sp.composition(d))
            self._sim_req.add(k)
            self.pk_sent["sims"].add(k)
            rec.update(comp={e: round(float(zg[dom.ix[e]]), 3) for e in sp.elements if zg[dom.ix[e]] > 0},
                       mapped_changed=changed, mapped_fallback=fb, box_x=[round(float(t), 5) for t in x[:E]])
            a = P2._ann(dict(kind="sim_open", design=d), WHY, val)
            a["_pk"] = True
            return a
        if group == "P":
            na = len(self.pk_atom)
            fixed = x[na:]
            rows, items = inv["P"]
            i = int(np.argmin([np.abs(np.array(r) - fixed).max() for r in rows]))
            k = items[i]
            z = z_best.copy()
            comp = dict(zip(sp.elements, k))
            z[:E] = [comp.get(e, 0.0) for e in dom.elements]
            z[self.pk_atom] = dom.from_unit(self._unit_with(z_best, self.pk_atom, x[:na])[None])[0][self.pk_atom]
            # the routine print uses the design record's settings: the existing record's for a composition already
            # made, the posterior-mean maximizer's (z_best) for a new one
            d = dom.to_design(z)
            rec.update(comp={e: round(float(z[dom.ix[e]]), 3) for e in sp.elements if z[dom.ix[e]] > 0},
                       atom={dom.names[j]: round(float(z[j]), 4) for j in self.pk_atom},
                       item_gap=float(np.abs(np.array(rows[i]) - fixed).max()), cost=float(cost(z[None])[0]))
            a = P2._ann(self.powder_action(d, v=v), WHY, val, cost=float(cost(z[None])[0]))
            a["_pk"] = True
            return a
        if group == "R":
            npr = len(self.pk_print)
            fixed = x[npr:]
            rows, items = inv["R"]
            i = int(np.argmin([np.abs(np.array(r) - fixed).max() for r in rows]))
            lid = items[i]
            L = v["lots"][lid]
            u = dom.to_unit(B7._z(dom, v["design_inputs"][L["design"]], L.get("proc")))[0]
            u[self.pk_print] = np.clip(x[:npr], 0.0, 1.0)
            rz = dict(lot=lid, x=u, value=float(np.log(max(val, 1e-300))), log_nei=float("nan"))
            a = self.reprint(v, rz, float("nan"))
            a = P2._ann(a, WHY, val, cost=BF.REUSE_USD)
            a["_pk"] = True
            rec.update(lot=lid, item_gap=float(np.abs(np.array(rows[i]) - fixed).max()),
                       print={dom.names[j]: round(float(dom.from_unit(u[None])[0][j]), 4) for j in self.pk_print})
            return a
        # T
        rows, items = inv["T"]
        i = int(np.argmin([np.abs(np.array(r) - x).max() for r in rows]))
        bid = items[i]
        self.pk_sent["tests"].add(bid)
        rec.update(build=bid, item_gap=float(np.abs(np.array(rows[i]) - x).max()))
        a = P2._ann(dict(kind="test", build=bid), WHY, val)
        a["_pk"] = True
        return a

    def _unit_with(self, z, cols, u_cols):
        u = self.dom.to_unit(np.asarray(z, float)[None])[0]
        u[cols] = np.clip(u_cols, 0.0, 1.0)
        return u


def make(name, key, seed, crucible=None):
    if name == "pkgfn_authors":
        return PKGFNAuthors(key, seed, crucible)
    raise ValueError(name)
