"""Round 6f: a suggestion's computing time is simulated time (Sterling, PR 427, 2026-12-09).

"Take each fit's and acquisition's measured wall time, scaled to a stated reference machine. Count it as simulated
time before the next experiment can start, the way human decisions already take time in the twin." Two parts:

* **What a suggestion costs** (this module). Every GP fit and every acquisition a GP policy makes is charged the time
  it takes on the reference machine (``REF``), from laws fitted to the timing record (``out/twin6/saas/
  timings.jsonl``: the runs of ``out/twin6/checks/r6f/timing.py`` and PR 552's fits). The laws take only the sizes
  of the work (rows, inputs, the network's nodes), never the clock of the machine running the twin, so a run is
  charged the same seconds on any CPU and its rows still reproduce bit for bit (round 6's standard). What the twin
  charges is what the lab's own computer would take, not what the runner happened to take.
* **What it delays** (``round6.Twin6.run_async`` with ``think`` on, twin/round6c.py). The actions a policy proposes
  when it is asked at hour g are submitted at g + s, where s is what that call charged: the next experiment can't
  start before its suggestion exists. While a policy is still computing it is not asked again; results that come
  back meanwhile wait for its next call, as they wait for a person's review in the conventional lab. Each run
  records every campaign's charged hours and the delays they caused (``report6f``).

The charges, each a law in the sizes (``n`` rows, ``d`` inputs), seconds on ``REF``:

* ``map_fit_s(n, d)``: a default GP's hyperparameter fit (BoTorch's ``fit_gpytorch_mll``, L-BFGS on the marginal
  likelihood), at every refit of GP-BO's GP and of each network node's outputs;
* ``rebuild_s(n, d)``: a GP rebuilt on new rows with the hyperparameters it has (the kernel matrix and its Cholesky
  factor), between refits;
* ``nuts_s(n, d)``: a SAAS GP's NUTS chain at BoTorch's defaults (compiling, then the chain's leapfrog steps, each a
  gradient of the marginal likelihood at n rows);
* ``gpbo_acq_s(n)`` and ``saas_acq_s(n)``: GP-BO's acquisition (the posterior in numpy, the kriging believer for the
  designs in flight, three picks of EI per dollar over its pool of 384), on one GP or on the SAAS mixture's 16 draws;
* ``net_acq_s(policy, key, sizes, what)``: a network decision (``all``: every part's next step and the new designs;
  ``new``: the new designs only), from the sizes of its nodes' data.

Everything is simulated.
"""
from __future__ import annotations

import math

# The reference machine: the one the laws were measured on, and so the lab's computer in the twin.
REF = dict(machine="one core of an AMD EPYC 9V74 (a GitHub-hosted runner, 4 vCPUs), round 6's pin (TWIN_PIN=portable: "
                   "one thread for OpenMP, OpenBLAS and MKL); torch 2.15.0 (CPU), BoTorch 0.18.1, gpytorch 1.15.2; "
                   "JAX 0.9.2 in float32 (BoTorch's default) for the SAAS GP's NUTS, pinned to one CPU",
           source="out/twin6/saas/timings.jsonl: the bench_fit, bench_grad and bench_acq rows made on 2026-12-09 by "
                  "out/twin6/checks/r6f/timing.py (code 57fb8e6) at n = 600, 1,000, 1,500 and 2,000 in both campaigns, "
                  "and the full NUTS chains at n = 100-600; fitted by out/twin6/checks/r6f/laws.py (laws.json)")

# ------------------------------------------------------------------------------------------------- the laws
# Each law is c0 + c1 x + c2 x^2 + c2d x^2 d + c3 x^3 in x = n / 1000 (n rows, d inputs: the kernel's cost goes with
# n^2 d, a Cholesky factor's with n^3), its coefficients fitted by least squares on relative error, non-negative, to
# the record's rows (out/twin6/checks/r6f/laws.py, laws.json, with each law's errors). Seconds on ``REF``. A MAP fit
# is ``evals`` evaluations (the median of the timed full fits: 34, 199 and 305) times the per-evaluation law; a NUTS
# chain is its compile plus ``leapfrog`` gradient-equivalents (warm-up and samples) at ``nuts_grad``; a network's
# decision is its law at the root mean square of its outputs' rows. Past n = 2,000 every law is extrapolated.
LAWS = {
    "map_fit": {"c0": 0.0, "c2d": 0.0, "c3": 0.644431, "evals": 199.0},
    "rebuild": {"c0": 0.0151256, "c2d": 0.000475133, "c3": 0.254683},
    "gpbo_acq": {"c0": 0.524491, "c1": 0.0, "c2": 0.0, "c3": 0.598312},
    "saas_acq": {"c0": 0.0, "c1": 0.0, "c2": 13.6099, "c3": 5.58426},
    "nuts_grad": {"c0": 0.000183143, "c2": 0.0, "c2d": 0.0017507, "c3": 0.114083},
    "nuts": {"compile_s": 15.682, "leapfrog": 15374.6, "per_step_s": 0.0},
    "net_acq": {
        "bofn3:flaime_al:all": {"c0": 5.68837, "c1": 0.0, "c2": 22.9406, "c3": 2.06242},
        "bofn3:flaime_al:new": {"c0": 4.33894, "c1": 0.0, "c2": 25.1478, "c3": 1.01686},
        "bofn3:onr_cu:all": {"c0": 0.0, "c1": 6.94112, "c2": 8.4314, "c3": 0.0},
        "bofn3:onr_cu:new": {"c0": 0.0, "c1": 1.97292, "c2": 11.9703, "c3": 0.0},
        "pkgfn3:flaime_al:all": {"c0": 0.0, "c1": 4.02142, "c2": 26.4225, "c3": 0.0},
        "pkgfn3:flaime_al:new": {"c0": 0.0, "c1": 10.6821, "c2": 21.9551, "c3": 0.0},
        "pkgfn3:onr_cu:all": {"c0": 0.0, "c1": 12.0364, "c2": 16.1673, "c3": 0.0},
        "pkgfn3:onr_cu:new": {"c0": 0.0, "c1": 10.7681, "c2": 17.1808, "c3": 0.0},
    },
}


def _poly(c: dict, n: float, d: float = 0.0) -> float:
    x = max(float(n), 0.0) / 1000.0
    return max(c.get("c0", 0.0) + c.get("c1", 0.0) * x + c.get("c2", 0.0) * x * x + c.get("c2d", 0.0) * x * x * d
               + c.get("c3", 0.0) * x ** 3, 0.0)


def map_fit_s(n: int, d: int) -> float:
    """A MAP fit: the optimizer's evaluations (the median of the timed full fits) times one evaluation's seconds."""
    L = LAWS["map_fit"]
    return L["evals"] * _poly(L, n, d)


def rebuild_s(n: int, d: int) -> float:
    return _poly(LAWS["rebuild"], n, d)


def gpbo_acq_s(n: int, d: int = 0) -> float:
    return _poly(LAWS["gpbo_acq"], n, d)


def saas_acq_s(n: int, d: int = 0) -> float:
    return _poly(LAWS["saas_acq"], n, d)


def nuts_grad_s(n: int, d: int) -> float:
    """One leapfrog step of a SAAS GP's NUTS chain: the marginal likelihood and its gradient at n rows."""
    return _poly(LAWS["nuts_grad"], n, d)


def nuts_s(n: int, d: int) -> float:
    """A NUTS chain at BoTorch's defaults: JAX's compile at every new n, then the chain's leapfrog steps (warm-up and
    samples), each a gradient plus NumPyro's own work per step."""
    L = LAWS["nuts"]
    return L["compile_s"] + L["leapfrog"] * (L["per_step_s"] + nuts_grad_s(n, d))


def net_acq_s(policy: str, key: str, sizes, what: str = "all") -> float:
    """A network decision from its nodes' sizes: the law at the root mean square of the outputs' rows (the
    predictions' cost goes with each output's rows squared, and the laws were fitted with every node at one size)."""
    A = LAWS["net_acq"]
    c = None
    for pol in (policy, "bofn3", "pkgfn3"):      # the policy's own law, else the other network's (same engine)
        c = A.get(f"{pol}:{key}:{what}") or A.get(f"{pol}:{key}:all")
        if c is not None:
            break
    ns = [float(s) for s in sizes if s]
    n = math.sqrt(sum(s * s for s in ns) / len(ns)) if ns else 0.0
    return _poly(c, n)


def saas_suggest_s(n: int, d: int) -> float:
    """What SAASBO's next suggestion costs at n results: a chain at n, then the acquisition."""
    return nuts_s(n, d) + saas_acq_s(n, d)


# ------------------------------------------------------------------------------------------------- round 6g: the bound
# Sterling, issue 557 (2026-12-09): "A suggestion-time switch for every GP, like SAASBO's. Once a GP's predicted
# fit-plus-acquisition time passes a threshold, it fits on a fixed-size subset of its rows that keeps refreshing,
# instead of all of them." A default GP (GP-BO's, SAASBO's after its own switch, each node of BOFN, pKGFN and
# BOFN-SAAS) predicts, before each fit, what a suggestion that refits it would take on ``REF``; past the threshold it
# fits from then on on ``bound_rows`` of its rows, chosen afresh at every fit (a utility GP's ``gp.subset_rows``, a
# network node's ``gp.recent_rows``).
def gp_suggest_s(n: int, d: int) -> float:
    """A suggestion that refits a default GP of one campaign (GP-BO's, or SAASBO's after its switch) at n rows: the
    MAP fit, then GP-BO's acquisition."""
    return map_fit_s(n, d) + gpbo_acq_s(n, d)


def node_suggest_s(fam: str, key: str, n: int, d: int, outs: int = 1) -> float:
    """A network decision that refits a node of ``outs`` outputs at n rows: each output's MAP fit, then the whole
    decision with every output at n (the network's law as it was fitted: every node at one size)."""
    return outs * map_fit_s(n, d) + net_acq_s(fam, key, [n], "all")


def suggest_s(bound: dict, n: int, d: int) -> float:
    """The suggestion a bounded GP predicts before a fit (``bound``: the node's settings, ``attach_bound``)."""
    if bound.get("law") == "net":
        return node_suggest_s(bound["fam"], bound["key"], n, d, int(bound.get("outs", 1)))
    return gp_suggest_s(n, d)


def bound_rows(fn, h: float, n_max: int = 10 ** 7) -> int:
    """The most rows a GP may fit on while ``fn(n)`` (seconds on ``REF``) stays within ``h`` hours: the largest n with
    fn(n) <= 3600 h. Every law rises with n, so a bisection finds it; at least 3 (a GP's fewest rows)."""
    lim = 3600.0 * float(h)
    lo, hi = 3, int(n_max)
    if fn(lo) > lim:
        return lo
    if fn(hi) <= lim:
        return hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if fn(mid) <= lim:
            lo = mid
        else:
            hi = mid
    return lo


def attach_bound(policy, h: float, m: int | None = None) -> list:
    """Round 6g (``bound``): give every default GP a policy holds its threshold, ``h`` hours a suggestion, and the law
    its suggestions follow (a network's nodes: ``node_suggest_s`` with the node's outputs; GP-BO's and SAASBO's GP:
    ``gp_suggest_s``). A SAAS node keeps its own rule (``SaasNode.fallback_h``) until it becomes the default GP, then
    follows this one. Past it, a utility GP keeps the newest quarter of its rows, the best quarter of the rest and a
    space-filling half of what is left (``gp.subset_rows``); a network node, whose outputs have no good direction,
    keeps its newest half and a random half of the rest (``gp.recent_rows``): each rule ranked first where it applies
    (out/twin6/checks/r6g/subset.md and subset_net_*.md). With ``m``, every GP's row bound is fixed at ``m`` instead of
    found from ``h`` (the GP check's runs, twin/gpcheck6.py, whose short runs never reach the grid's bounds). Returns
    the nodes."""
    nets = getattr(policy, "nodes", None)
    fixed = dict(m=None) if m is None else dict(m=int(m), fixed=True)
    out = []
    if isinstance(nets, dict):
        fam = "pkgfn3" if getattr(policy, "acq", "ei") == "kg" else "bofn3"
        for name, nodes in nets.items():
            for i, nd in enumerate(nodes):
                nd.bound = dict(h=float(h), law="net", fam=fam, key=policy.key, outs=len(nodes), node=f"{name}[{i}]",
                                rule="recent", **fixed)
                out.append(nd)
    else:
        for nd in nodes_of(policy):
            nd.bound = dict(h=float(h), law="gp", node="utility", rule="subset", tail="top", **fixed)
            out.append(nd)
    return out


# ------------------------------------------------------------------------------------------------- the ledger
def ledger() -> dict:
    """A policy's charges: seconds on ``REF`` in all (``s``) and by kind, with counts. One dict per policy, shared by
    its GP nodes (``Node.think``), so a call's charge is ``s`` after it less ``s`` before."""
    return dict(s=0.0, fit_s=0.0, rebuild_s=0.0, nuts_s=0.0, acq_s=0.0, n_fit=0, n_rebuild=0, n_nuts=0, n_acq=0,
                max_s=0.0)


def charge(led: dict, what: str, s: float) -> None:
    s = float(s)
    led["s"] += s
    led[f"{what}_s"] = led.get(f"{what}_s", 0.0) + s
    led[f"n_{what}"] = led.get(f"n_{what}", 0) + 1
    if s > led.get("max_s", 0.0):
        led["max_s"] = s


def attach(policy, led: dict | None = None) -> dict:
    """Give a policy and every GP node it holds one ledger (``think`` on). Returns it."""
    from twin.opt.gp import Node
    led = led if led is not None else ledger()
    policy.think = led
    for nd in nodes_of(policy):
        nd.think = led
    return led


def nodes_of(policy) -> list:
    """Every ``gp.Node`` a policy holds: GP-BO's ``node``, a network's ``nodes`` (a dict of lists), or none."""
    from twin.opt.gp import Node
    out = []
    for v in list(vars(policy).values()):
        if isinstance(v, Node):
            out.append(v)
        elif isinstance(v, dict):
            for x in v.values():
                if isinstance(x, Node):
                    out.append(x)
                elif isinstance(x, (list, tuple)):
                    out += [y for y in x if isinstance(y, Node)]
        elif isinstance(v, (list, tuple)):
            out += [y for y in v if isinstance(y, Node)]
    inner = getattr(policy, "inner", None)
    if inner is not None and inner is not policy:
        out += nodes_of(inner)
    return out
