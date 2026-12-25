"""Round 6c's SAAS arm (issue 551): SAASBO at BoTorch's default NUTS settings, refit at every new result, BOFN with
SAAS nodes, and a record of what every NUTS fit and every acquisition costs.

Round 2 found SAASBO worse than the default GP (notes/twin_round2.md, 5.5), but ran it lighter than BoTorch's defaults:
128 warm-up steps, 128 samples thinned to 16, and a fresh chain only when the data had grown by 4 points and by half.
Round 6 had no SAAS arm. Here:

* ``SaasNode``: a fully Bayesian SAAS GP (``SaasFullyBayesianSingleTaskGP``) given a fresh NUTS chain at every new
  result, at ``fit_fully_bayesian_model_nuts``'s own defaults. ``nuts_defaults`` reads them from BoTorch's signature,
  so they are whatever the installed BoTorch says: in 0.18.1, 512 warm-up steps, 256 samples, thinning 16 (16 draws
  kept) and tree depth 6. No chain is reused and no setting is cut. The data are the default GP's (``gp.Node``'s
  rule, the same cap included), so the two arms differ only in the model and its fit.
* ``fit_nuts`` is BoTorch's function line for line (NumPyro's NUTS with a dense mass matrix, on JAX), with the chain's
  diagnostics kept: the step size it adapted to, each kept draw's tree depth and leapfrog steps, acceptance,
  divergences, effective sample size, and the seconds JAX spent compiling. Two departures, neither of which changes a
  draw: the progress bar is off (the twin has always run it so) and the diagnostics are collected (NumPyro's
  ``extra_fields``). ``test_fit_nuts_is_botorchs`` checks the draws against BoTorch's own function, bit for bit.
* ``SAASBO6`` (policy ``saasbo``): round 3's GP-BO (``policies3.GPBO3``: expected improvement per dollar over a pool,
  the kriging believer for designs in flight) with a ``SaasNode`` for its GP, and ``TinySAAS`` for ``TinyGP``: the
  same algebra over the mixture of the 16 kept hyperparameter draws. ``gpbo`` is the same policy with BoTorch's
  default GP, so the comparison runs both on round 6c's engine (``bench6.EXPERIMENTS['saas']``).
* ``BOFN6SAAS`` (``bofn3_saas``): round 6's BOFN (``net6.Net6``) with ``SaasNode`` on the nodes round 2's BOFN-SAAS
  put the SAAS prior on, the high-dimensional ones (print, section and PIP for aluminum; DED, PIP and screen for
  copper). The atomize, test, tensile, immersion and interim-immersion nodes keep the default GP. Each output of a
  node is its own GP with its own chain.
* **The record.** Every NUTS fit and every acquisition is a row: wall and CPU seconds, n, d, the campaign, the NUTS
  settings and what the chain reached, the hardware and the versions. Each process appends to its own shard
  (``out/twin6/saas/timings.d/``), and ``python -m twin.opt.saas6 fold`` merges the shards into the committed
  ``out/twin6/saas/timings.jsonl`` (one row per id). The schema is in ``out/twin6/saas/README.md``.

JAX: BoTorch 0.18.1 fits the fully Bayesian models with NumPyro on JAX, not with Pyro. ``jax``, ``jaxlib`` and
``numpyro`` come with ``botorch[fully_bayesian]`` (``out/twin6/requirements-saas.txt``); round 6's pinned environment
lacks them, and without them no SAAS fit can run. JAX computes in float32 unless ``jax_enable_x64`` is set, and BoTorch
doesn't set it. That is BoTorch's default and is kept (``TWIN_SAAS_X64=1`` turns float64 on; every row says which).
XLA's flags don't limit JAX's CPU threads; the process's CPU affinity does, so the timing study pins each fit to its
CPUs (``bench --cpus``) and every row records the CPUs it was allowed.

    python -m twin.opt.saas6 bench [--campaign flaime_al onr_cu] [--n 25 50 100 200] [--cpus 0] [--device cpu|gpu]
    python -m twin.opt.saas6 fold                  # the shards into timings.jsonl
    python -m twin.opt.saas6 summary               # timings.md: the record as tables
    python -m twin.opt.saas6 estimate              # cost.json and cost.md: what a full SAASBO arm costs

Everything is simulated.
"""
from __future__ import annotations

import json
import math
import os
import platform
import socket
import subprocess
import sys
import time
import uuid
from pathlib import Path

import numpy as np

from twin.opt import tinygp as TG
from twin.opt.gp import STATS, Node

HERE = Path(__file__).resolve().parent
VL = HERE.parent.parent                                # vertical-lab/
SCHEMA = 1
POLICIES = ("saasbo", "bofn3_saas")
EXTRA = ("num_steps", "accept_prob", "diverging", "adapt_state.step_size")


def out_dir() -> Path:
    """Where the record lives: ``TWIN_SAAS_OUT``, else ``<TWIN6_OUT or out/twin6>/saas``."""
    if os.environ.get("TWIN_SAAS_OUT"):
        return Path(os.environ["TWIN_SAAS_OUT"])
    return Path(os.environ.get("TWIN6_OUT", VL / "out" / "twin6")) / "saas"


def _x64() -> bool:
    return os.environ.get("TWIN_SAAS_X64", "0").lower() in ("1", "true", "yes", "on")


def _jax():
    """JAX, set up once: float64 only if ``TWIN_SAAS_X64`` asks (BoTorch's default is float32)."""
    import jax
    if _x64() and not jax.config.jax_enable_x64:
        jax.config.update("jax_enable_x64", True)
    return jax


def nuts_defaults() -> dict:
    """``fit_fully_bayesian_model_nuts``'s defaults, read from the installed BoTorch's own signature."""
    import inspect
    from botorch.fit import fit_fully_bayesian_model_nuts as f
    p = inspect.signature(f).parameters
    return dict(warmup=p["warmup_steps"].default, samples=p["num_samples"].default, thinning=p["thinning"].default,
                max_tree_depth=p["max_tree_depth"].default)


# ------------------------------------------------------------------------------------------------- hardware, versions
_HW, _SW = {}, {}


def _cpuinfo() -> dict:
    out = dict(model=None, vendor=None, physical_cores=None)
    cores = set()
    try:
        phys = None
        with open("/proc/cpuinfo") as fh:
            for line in fh:
                k, _, v = line.partition(":")
                k, v = k.strip(), v.strip()
                if k == "model name" and out["model"] is None:
                    out["model"] = v
                elif k == "vendor_id" and out["vendor"] is None:
                    out["vendor"] = v
                elif k == "physical id":
                    phys = v
                elif k == "core id":
                    cores.add((phys, v))
    except OSError:
        pass
    out["model"] = out["model"] or platform.processor() or platform.machine()
    out["physical_cores"] = len(cores) or None
    return out


def _gpu() -> dict | None:
    """The GPU JAX computes on, if any, with what nvidia-smi says about it."""
    try:
        jax = _jax()
        devs = [d for d in jax.devices() if d.platform not in ("cpu",)]
    except Exception:
        devs = []
    if not devs:
        return None
    g = dict(jax_device=str(devs[0]), kind=getattr(devs[0], "device_kind", None), count=len(devs))
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                           capture_output=True, text=True, timeout=20)
        parts = [p.strip() for p in r.stdout.strip().splitlines()[0].split(",")]
        g.update(name=parts[0], memory=parts[1], driver=parts[2])
    except Exception:
        pass
    return g


def hardware(refresh: bool = False) -> dict:
    """The machine a fit ran on: CPU model and vendor, physical cores and logical CPUs (threads) on the machine, the
    CPUs this process may use, memory, the GPU if JAX computes on one, and Slurm's job where there is one."""
    if _HW and not refresh:
        return dict(_HW)
    ci = _cpuinfo()
    try:
        allowed = sorted(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        allowed = list(range(os.cpu_count() or 1))
    mem = None
    try:
        with open("/proc/meminfo") as fh:
            for line in fh:
                if line.startswith("MemTotal"):
                    mem = round(int(line.split()[1]) / 2 ** 20, 1)
                    break
    except OSError:
        pass
    sl = {k[6:].lower(): os.environ[k] for k in ("SLURM_JOB_ID", "SLURM_ARRAY_JOB_ID", "SLURM_ARRAY_TASK_ID",
                                                 "SLURM_JOB_PARTITION", "SLURM_JOB_QOS", "SLURM_CPUS_PER_TASK",
                                                 "SLURMD_NODENAME", "SLURM_JOB_GPUS") if os.environ.get(k)}
    _HW.clear()
    _HW.update(cpu=ci["model"], vendor=ci["vendor"], cores=ci["physical_cores"], threads=os.cpu_count(),
               cpus_allowed=len(allowed), cpu_list=_ranges(allowed), mem_gb=mem,
               host=socket.gethostname().split(".")[0], gpu=_gpu(), slurm=sl or None)
    return dict(_HW)


def _ranges(xs) -> str:
    out, xs = [], sorted(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
            j += 1
        out.append(str(xs[i]) if i == j else f"{xs[i]}-{xs[j]}")
        i = j + 1
    return ",".join(out)


def _ver(mod: str):
    try:
        import importlib.metadata as md
        return md.version(mod)
    except Exception:
        return None


def software(refresh: bool = False) -> dict:
    """The versions that set a fit's cost: torch, pyro, BoTorch (and GPyTorch), and NumPyro, JAX and jaxlib, which run
    BoTorch 0.18.1's NUTS; Python and numpy; JAX's backend and precision, and the thread settings."""
    if _SW and not refresh:
        return dict(_SW)
    out = dict(python=platform.python_version())
    for mod, dist in (("torch", "torch"), ("pyro", "pyro-ppl"), ("botorch", "botorch"), ("gpytorch", "gpytorch"),
                      ("numpyro", "numpyro"), ("jax", "jax"), ("jaxlib", "jaxlib"), ("numpy", "numpy"),
                      ("scipy", "scipy")):
        out[mod] = _ver(dist)
    try:
        jax = _jax()
        out["jax_backend"] = jax.default_backend()
        out["jax_x64"] = bool(jax.config.jax_enable_x64)
    except Exception:
        out["jax_backend"], out["jax_x64"] = None, None
    try:
        import torch
        out["torch_threads"] = torch.get_num_threads()
    except Exception:
        out["torch_threads"] = None
    out["xla_flags"] = os.environ.get("XLA_FLAGS") or None
    out["twin_pin"] = os.environ.get("TWIN_PIN") or None
    _SW.clear()
    _SW.update(out)
    return dict(_SW)


def _code() -> dict:
    """The commit and the tree of twin/ the row was made with (as bench6 records them)."""
    try:
        g = lambda *a: subprocess.run(["git", *a], cwd=HERE, capture_output=True, text=True, timeout=20).stdout
        return dict(commit=g("rev-parse", "HEAD").strip() or None,
                    twin_tree=g("rev-parse", "HEAD:vertical-lab/twin").strip() or None)
    except Exception:
        return dict(commit=None, twin_tree=None)


# ------------------------------------------------------------------------------------------------- the record
class Recorder:
    """Appends timing rows to this process's own shard, ``<out>/timings.d/<UTC stamp>-<host>-<pid>.jsonl``: no two
    processes write to one file (NFS homes don't make appends atomic), and ``fold`` merges them."""

    def __init__(self):
        self.path = None
        self.ctx = {}                 # the run's: run_id, lab, plan, policy, seed, days, source
        self.nuts_wall = 0.0          # seconds in NUTS fits so far, so an acquisition row can leave them out
        self.nuts_cpu = 0.0
        self._code = None

    def on(self) -> bool:
        return os.environ.get("TWIN_SAAS_RECORD", "1").lower() not in ("0", "false", "no", "off")

    def write(self, row: dict) -> dict | None:
        if not self.on():
            return None
        if self._code is None:
            self._code = _code()
        r = dict(schema=SCHEMA, id=uuid.uuid4().hex, t_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        r.update(self.ctx)
        r.update(row)
        r.setdefault("hw", hardware())
        r.setdefault("sw", software())
        r.setdefault("code", self._code)
        if self.path is None:
            d = out_dir() / "timings.d"
            d.mkdir(parents=True, exist_ok=True)
            self.path = d / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{socket.gethostname().split('.')[0]}-{os.getpid()}.jsonl"
        with open(self.path, "a") as fh:
            fh.write(json.dumps(r, default=_json) + "\n")
        return r


def _json(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return str(x)


REC = Recorder()


def fold(record: Path | None = None, shards=None, keep: bool = False) -> dict:
    """Append every shard's rows that the record lacks (by ``id``), oldest first, then remove the shards (unless
    ``keep``). ``shards``: files or directories (default ``<out>/timings.d``)."""
    record = Path(record) if record is not None else out_dir() / "timings.jsonl"
    srcs = [Path(s) for s in (shards or [out_dir() / "timings.d"])]
    files, left = [], []                   # left: shards an interrupted fold had moved aside
    for s in srcs:
        files += sorted(s.glob("*.jsonl")) if s.is_dir() else ([s] if s.exists() else [])
        left += sorted(s.glob("*.jsonl.folding")) if s.is_dir() else []
    if not keep:
        # a shard still being written (a run going on): move it aside first, so a row its process appends meanwhile
        # starts a new shard (the writer opens the file by name for each row) instead of landing in one being removed
        moved = []
        for f in files:
            g = f.with_name(f.name + ".folding")
            f.rename(g)
            moved.append(g)
        time.sleep(0.2)
        files = moved
    files += left
    have = set()
    if record.exists():
        for line in record.read_text().splitlines():
            if line.strip():
                have.add(json.loads(line)["id"])
    new = []
    for f in files:
        for line in f.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("schema") != SCHEMA or "id" not in r:
                raise ValueError(f"{f}: a row without schema {SCHEMA} or an id")
            if r["id"] not in have:
                have.add(r["id"])
                new.append(r)
    new.sort(key=lambda r: (r["t_utc"], r["id"]))
    record.parent.mkdir(parents=True, exist_ok=True)
    with open(record, "a") as fh:
        for r in new:
            fh.write(json.dumps(r, default=_json) + "\n")
    if not keep:
        for f in files:
            f.unlink()
    return dict(record=str(record), added=len(new), shards=len(files), total=len(have))


def read_record(path: Path | None = None) -> list:
    p = Path(path) if path is not None else out_dir() / "timings.jsonl"
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


# ------------------------------------------------------------------------------------------------- NUTS
class _CompileTimer:
    """Seconds JAX spends tracing, lowering and compiling while it is open (``jax.monitoring``'s duration events)."""

    def __init__(self):
        self.s = 0.0
        self.n = 0

    def _cb(self, event, duration, **kw):
        if "/jax/core/compile/" in event or "compilation" in event:
            self.s += float(duration)
            self.n += 1

    def __enter__(self):
        import jax.monitoring as jm
        jm.register_event_duration_secs_listener(self._cb)
        return self

    def __exit__(self, *a):
        import jax.monitoring as jm
        try:
            jm.unregister_event_duration_listener(self._cb)
        except Exception:
            pass


def fit_nuts(model, seed: int = 0, warmup=None, samples=None, thinning=None, max_tree_depth=None) -> dict:
    """``botorch.fit.fit_fully_bayesian_model_nuts`` (BoTorch 0.18.1) line for line, at its defaults unless told
    otherwise, with the progress bar off and the chain's diagnostics collected. Returns the diagnostics."""
    jax = _jax()
    from numpyro.infer import MCMC, NUTS
    D = nuts_defaults()
    warmup = D["warmup"] if warmup is None else int(warmup)
    samples = D["samples"] if samples is None else int(samples)
    thinning = D["thinning"] if thinning is None else int(thinning)
    max_tree_depth = D["max_tree_depth"] if max_tree_depth is None else int(max_tree_depth)
    t0, c0 = time.perf_counter(), time.process_time()
    model.train()
    nuts = NUTS(model.pyro_model.sample, dense_mass=True, max_tree_depth=max_tree_depth)
    mcmc = MCMC(nuts, num_warmup=warmup, num_samples=samples, progress_bar=False)
    with _CompileTimer() as ct:
        mcmc.run(jax.random.PRNGKey(seed), extra_fields=EXTRA)
        raw = mcmc.get_samples()
        ex = mcmc.get_extra_fields()
        jax.block_until_ready((raw, ex))
    t_mcmc, c_mcmc = time.perf_counter() - t0, time.process_time() - c0
    diag = _diagnostics(raw, ex, max_tree_depth)
    mcmc_samples = model.pyro_model.postprocess_mcmc_samples(mcmc_samples=raw)
    for k, v in mcmc_samples.items():
        mcmc_samples[k] = v[::thinning]
    model.load_mcmc_samples(mcmc_samples)
    model.eval()
    kept = int(next(iter(mcmc_samples.values())).shape[0])
    del mcmc, nuts, raw, ex
    # round 6f: JAX keeps every program it compiles, and each chain compiles anew (new data, a new model), about 220 MB
    # a chain: a five-year SAASBO run's hundreds of chains would outgrow any machine. Compiling is deterministic, so
    # clearing the caches changes no draw; it costs a few seconds of compiling a chain, which the laws already time
    # (checks/r6f/README.md)
    jax.clear_caches()
    wall, cpu = time.perf_counter() - t0, time.process_time() - c0
    diag.update(warmup=warmup, samples=samples, thinning=thinning, kept=kept, max_tree_depth=max_tree_depth,
                dense_mass=True, progress_bar=False, seed=int(seed), compile_s=round(ct.s, 3),
                compile_events=ct.n, mcmc_wall_s=round(t_mcmc, 3), mcmc_cpu_s=round(c_mcmc, 3))
    return dict(wall_s=round(wall, 3), cpu_s=round(cpu, 3), nuts=diag)


def _diagnostics(raw: dict, ex: dict, max_tree_depth: int) -> dict:
    steps = np.asarray(ex["num_steps"]).astype(np.int64).reshape(-1)
    depth = np.array([int(s).bit_length() for s in steps])          # the tree's doublings: 2^d - 1 steps when whole
    hist = {str(int(k)): int(v) for k, v in zip(*np.unique(depth, return_counts=True))}
    ss = np.asarray(ex["adapt_state.step_size"]).reshape(-1)
    out = dict(step_size=float(ss[-1]) if len(ss) else None,
               tree_depth=dict(mean=round(float(depth.mean()), 3), max=int(depth.max()), hist=hist,
                               at_max=int((depth >= max_tree_depth).sum())),
               leapfrog=dict(total=int(steps.sum()), mean=round(float(steps.mean()), 2), max=int(steps.max())),
               accept_prob=round(float(np.mean(np.asarray(ex["accept_prob"]))), 4),
               divergences=int(np.sum(np.asarray(ex["diverging"]))))
    try:
        from numpyro.diagnostics import effective_sample_size, split_gelman_rubin
        ne, rh = [], []
        for k, v in raw.items():
            a = np.asarray(v, dtype=float)
            if a.ndim == 0 or a.shape[0] < 32:          # too few draws for a meaningful estimate
                continue
            a = a.reshape(1, a.shape[0], -1)
            a = a[:, :, np.std(a[0], axis=0) > 0]         # a site that never moved has no effective size
            if a.shape[2] == 0:
                continue
            e, r = np.asarray(effective_sample_size(a)), np.asarray(split_gelman_rubin(a))
            if np.isfinite(e).any():
                ne.append(float(np.min(e[np.isfinite(e)])))
            if np.isfinite(r).any():
                rh.append(float(np.max(r[np.isfinite(r)])))
        out["n_eff_min"] = round(min(ne), 1) if ne else None   # over the 256 draws before thinning
        out["r_hat_max"] = round(max(rh), 4) if rh else None   # split R-hat of the one chain
    except Exception:
        out["n_eff_min"], out["r_hat_max"] = None, None
    return out


def nuts_setting() -> dict:
    """The NUTS settings a ``SaasNode`` uses: BoTorch's defaults, unless ``TWIN_SAAS_NUTS=warmup,samples,thinning``
    (tests and smoke runs only; a row made so says so)."""
    D = nuts_defaults()
    s = os.environ.get("TWIN_SAAS_NUTS")
    if s:
        w, n, t = (int(x) for x in s.split(","))
        D.update(warmup=w, samples=n, thinning=t)
    return D


def saas_model(X, y):
    """A ``SaasFullyBayesianSingleTaskGP`` on double tensors (BoTorch moves the data into JAX itself)."""
    import torch
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    return SaasFullyBayesianSingleTaskGP(torch.as_tensor(np.asarray(X, float), dtype=torch.double),
                                         torch.as_tensor(np.asarray(y, float).reshape(-1, 1), dtype=torch.double))


class SaasNode(Node):
    """A fully Bayesian SAAS GP, a fresh NUTS chain at BoTorch's default settings at every new result.

    The data are the default GP's (``Node.fit``'s rule, line for line: rows with a non-finite value dropped, at most
    ``max_n`` rows kept, the targets standardized), so a ``SaasNode`` and the ``Node`` it stands in for see the same
    data. In particular ``Node.fit`` leaves a model as it is once the rows passed ``max_n`` (the kept rows then number
    ``max_n`` at every call, so its "nothing new" test holds); this one does the same, and the notes say what that
    means (notes/twin_saas6.md, 2.3). Predictions are the mixture over the kept draws (``Node.predict``)."""

    def __init__(self, refit_every: int = 1, max_n: int = 600, seed: int = 0, ctx: dict | None = None, **_):
        super().__init__("saas_nuts", refit_every=refit_every, max_n=max_n, seed=seed)
        self.ctx = dict(ctx or {})
        self.fits = 0
        self.sim_h = None                 # the simulated hour of the decision that asked for the fit (for the record)
        self.fallback_h = None            # round 6f: switch to the default GP past this many hours a suggestion
        self.switched = None              # round 6f: when, at what n and why it switched (None: still SAAS)
        self.fallback_cfg = dict(refit_every=4, growth=1.0)   # round 6f: the default GP it becomes (GP-BO's)

    def _switch(self, n, d, t_h):
        """Round 6f: from here on this node is the default GP it stands in for (``fallback_cfg``: GP-BO's
        ``gp.Node('gp', refit_every=4)``, or a network node's own refit rule), its first fit a fresh hyperparameter
        fit on every row it has."""
        self.switched = dict(n=int(n), d=int(d), sim_day=None if self.sim_h is None else round(self.sim_h / 24.0, 3),
                             predicted_h=round(t_h, 4), threshold_h=self.fallback_h, nuts_fits=self.fits,
                             reason=f"the next SAAS suggestion would take {t_h:.4g} h on the reference machine "
                                    f"(a NUTS chain at n = {n} and the acquisition), more than {self.fallback_h:g} h")
        keep = dict(ctx=self.ctx, fits=self.fits, sim_h=self.sim_h, fallback_h=self.fallback_h, switched=self.switched,
                    think=getattr(self, "think", None), chunk=getattr(self, "chunk", None),
                    fallback_cfg=self.fallback_cfg)
        cfg = self.fallback_cfg
        Node.__init__(self, "gp", refit_every=int(cfg.get("refit_every", 4)), max_n=self.max_n, seed=self.seed)
        self.growth = float(cfg.get("growth", 1.0))
        self.__dict__.update({k: v for k, v in keep.items() if v is not None or k in ("sim_h", "chunk")})

    def fit(self, X, y, rng=None):
        if self.switched is not None:                 # round 6f: the default GP now
            return Node.fit(self, X, y, rng)
        X = np.asarray(X, float)
        y = np.asarray(y, float).reshape(-1)
        ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        X, y = X[ok], y[ok]
        if len(y) < 3:
            self.model = None
            return
        n_all = len(y)
        if self.max_n is not None and len(y) > self.max_n:   # the newest half and a random half of the rest (Node's)
            keep_new = np.arange(len(y) - self.max_n // 2, len(y))
            r = np.random.default_rng(len(y))
            old = r.choice(len(y) - self.max_n // 2, self.max_n - self.max_n // 2, replace=False)
            idx = np.concatenate([old, keep_new])
            X, y = X[idx], y[idx]
        if self.model is not None and len(y) == self.n:
            return
        if self.fallback_h is not None:               # round 6f: would this suggestion delay the lab too long?
            from twin.opt import think6
            t_h = think6.saas_suggest_s(len(y), X.shape[1]) / 3600.0
            if t_h > self.fallback_h:
                self._switch(len(y), X.shape[1], t_h)
                return Node.fit(self, X, y, rng)
        self.ymean, self.ystd = float(y.mean()), float(y.std() + 1e-6)
        m = saas_model(X, (y - self.ymean) / self.ystd)
        cfg = nuts_setting()
        res = fit_nuts(m, seed=self.seed + len(y), warmup=cfg["warmup"], samples=cfg["samples"],
                       thinning=cfg["thinning"], max_tree_depth=cfg["max_tree_depth"])
        self.model, self.n, self.n_fit, self.state, self.mcmc = m, len(y), len(y), None, None
        self.fits += 1
        led = getattr(self, "think", None)
        if led is not None:                           # round 6f (``think``): the chain's time on the reference machine
            from twin.opt import think6
            think6.charge(led, "nuts", think6.nuts_s(len(y), X.shape[1]))
        STATS["nuts"] += 1
        STATS["nuts_s"] += res["wall_s"]
        REC.nuts_wall += res["wall_s"]
        REC.nuts_cpu += res["cpu_s"]
        REC.write(dict(event="nuts_fit", n=len(y), n_rows=n_all, d=int(X.shape[1]),
                       sim_day=None if self.sim_h is None else round(self.sim_h / 24.0, 3),
                       wall_s=res["wall_s"], cpu_s=res["cpu_s"], nuts=res["nuts"],
                       defaults=os.environ.get("TWIN_SAAS_NUTS") is None, **self.ctx))

    def _predict(self, X):
        """The mixture over the kept draws, for any batch shape. BoTorch puts the draws' dimension third from the end of
        a posterior's shape (``MCMC_DIM = -3``: (..., draws, points, 1)), so it is the first only for (M, d) inputs;
        ``gp.Node._predict`` averages over the first, which mixes up batch and draws for the networks' (S, M, d)
        inputs. Here the average is over the draws' own dimension, which gives ``Node``'s numbers for (M, d)."""
        if self.switched is not None:                 # round 6f: the default GP now
            return Node._predict(self, X)
        import torch
        Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
        with torch.no_grad():
            post = self.model.posterior(Xt)
            mu = post.mean.squeeze(-1)
            var = post.variance.squeeze(-1)
            m = mu.mean(-2)
            v = (var + mu ** 2).mean(-2) - m ** 2
        return m.numpy() * self.ystd + self.ymean, np.sqrt(np.clip(v.numpy(), 1e-12, None)) * self.ystd


# ------------------------------------------------------------------------------------------------- the posterior in numpy
class TinySAAS:
    """A fitted ``SaasNode``'s posterior in numpy, for GP-BO's acquisition (as ``tinygp.TinyGP`` is for the default GP):
    each kept draw a GP with a Matern-5/2 ARD kernel scaled by its outputscale, a constant mean and Gaussian noise;
    predictions the mixture over the draws (mean, and variance by the law of total variance), as ``Node.predict``
    computes them; ``with_rows`` conditions every draw on extra (pseudo-)observations at fixed hyperparameters, the
    kriging believer.

    Issue 557 (2026-12-25): a draw whose matrix ``np.linalg.cholesky`` refuses is built again from direct differences,
    as BoTorch's own kernel is, with jitter only if that fails too (``tinygp.safe_factor``), and that draw keeps the
    direct kernel for the rest of this posterior and its copies (``_exact``). ``_k``'s expanded squared distances keep
    only their rounding once a lengthscale is very short: SAAS leaves the lengthscale of a column the data don't inform
    (one where every row has the same value, for instance) at its half-Cauchy prior, whose tail reaches 1e-5 and less,
    and on such a column a lengthscale of 1e-5 already makes ``_k``'s matrix indefinite. A draw that factors at the
    first attempt is computed exactly as before."""

    def __init__(self, node):
        m = node.model
        self._node = node                # issue 557: where a retry is kept, and named
        self.X = m.train_inputs[0].detach().numpy().astype(float)
        if self.X.ndim == 3:
            self.X = self.X[0]
        self.Yt = m.train_targets.detach().numpy().astype(float)
        self.Yt = self.Yt[0] if self.Yt.ndim == 2 else self.Yt
        ck = m.covar_module
        base = getattr(ck, "base_kernel", ck)
        self.ls = base.lengthscale.detach().numpy().reshape(-1, self.X.shape[1]).astype(float)        # (S, d)
        S = self.ls.shape[0]
        self.os = (ck.outputscale.detach().numpy().reshape(-1).astype(float) if hasattr(ck, "outputscale")
                   else np.ones(S))
        self.noise = m.likelihood.noise.detach().numpy().reshape(S, -1)[:, 0].astype(float)
        self.c = m.mean_module.constant.detach().numpy().reshape(-1).astype(float) * np.ones(S)
        ot = getattr(m, "outcome_transform", None)
        self.m_ot = float(ot.means.detach().numpy().reshape(-1)[0]) if ot is not None else 0.0
        self.s_ot = float(ot.stdvs.detach().numpy().reshape(-1)[0]) if ot is not None else 1.0
        self.ymean, self.ystd = float(node.ymean), float(node.ystd)
        self._factor()

    def _k(self, A, B, s):
        A = np.asarray(A, float) / self.ls[s]
        B = np.asarray(B, float) / self.ls[s]
        d2 = (A * A).sum(-1)[:, None] + (B * B).sum(-1)[None, :] - 2.0 * A @ B.T
        r = np.sqrt(np.maximum(d2, 0.0))
        s5 = math.sqrt(5.0) * r
        return self.os[s] * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)

    def _kd(self, A, B, s):
        """``_k`` with its squared distances from direct differences (``tinygp.sqdist``, as BoTorch's ``compute_dists``),
        for a draw whose ``_k`` matrix would not factor (issue 557)."""
        r = np.sqrt(TG.sqdist(np.asarray(A, float) / self.ls[s], np.asarray(B, float) / self.ls[s]))
        s5 = math.sqrt(5.0) * r
        return self.os[s] * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)

    def _factor(self):
        self.L, self.alpha = [], []
        n = len(self.X)
        exact = set(self.__dict__.get("_exact") or ())       # issue 557: draws on the direct kernel
        nd = self.__dict__.get("_node")
        for s in range(len(self.os)):
            noise = (self.noise[s] + 1e-8) * np.eye(n)
            which = f", draw {s + 1} of {len(self.os)}"
            if s in exact:                                   # a copy of a posterior whose draw s needed it
                try:
                    L, rec = TG.safe_cholesky(self._kd(self.X, self.X, s) + noise)
                except TG.NotPSD as e:
                    raise TG.NotPSD(f"{TG.where(nd, which)}: the kernel matrix from direct differences would not "
                                    f"factor: {e}") from None
                if rec is not None:
                    TG.note_retry(nd, dict(n=int(n), draw=int(s), kernel="direct", **rec))
            else:
                K = self._k(self.X, self.X, s) + noise
                L, rec = TG.safe_factor(K, lambda: self._kd(self.X, self.X, s) + noise, nd, which, draw=int(s))
                if rec is not None:
                    exact.add(s)
            self.L.append(L)
            self.alpha.append(np.linalg.solve(L.T, np.linalg.solve(L, self.Yt - self.c[s])))
        if exact:
            self._exact = frozenset(exact)

    def to_t(self, y):
        return ((np.asarray(y, float) - self.ymean) / self.ystd - self.m_ot) / self.s_ot

    def from_t(self, mu_t, var_t):
        sc = self.s_ot * self.ystd
        return (mu_t * self.s_ot + self.m_ot) * self.ystd + self.ymean, np.sqrt(np.maximum(var_t, 1e-12)) * sc

    def _post_t(self, U):
        U = np.asarray(U, float)
        sh = U.shape[:-1]
        U2 = U.reshape(-1, U.shape[-1])
        mus, vs = [], []
        ex = self.__dict__.get("_exact") or ()               # issue 557: draws on the direct kernel
        for s in range(len(self.os)):
            Ks = self._kd(U2, self.X, s) if s in ex else self._k(U2, self.X, s)
            mus.append(self.c[s] + Ks @ self.alpha[s])
            V = np.linalg.solve(self.L[s], Ks.T)
            vs.append(np.maximum(self.os[s] - (V * V).sum(0), 0.0))
        mu, var = np.array(mus), np.array(vs)                  # (S, M)
        m = mu.mean(0)
        v = (var + mu ** 2).mean(0) - m ** 2
        return m.reshape(sh), v.reshape(sh)

    def predict(self, U):
        """Posterior mean and standard deviation (original units) at U (..., d): the mixture over the draws."""
        mu, var = self._post_t(U)
        return self.from_t(mu, var)

    def sample(self, U, S, rng):
        U = np.asarray(U, float)
        mu, sd = self.predict(U)
        z = rng.standard_normal((S,) + mu.shape[-1:]) if U.ndim == 2 else rng.standard_normal(mu.shape)
        return mu + sd * z

    def with_rows(self, Xn, yn):
        """A copy conditioned on extra observations (original units), every draw's hyperparameters fixed."""
        g = object.__new__(TinySAAS)
        g.__dict__.update(self.__dict__)
        Xn = np.asarray(Xn, float).reshape(-1, self.X.shape[1])
        if len(Xn) == 0:
            return g
        g.X = np.vstack([self.X, Xn])
        g.Yt = np.concatenate([self.Yt, self.to_t(np.asarray(yn, float).reshape(-1))])
        g._factor()
        return g


# ------------------------------------------------------------------------------------------------- the policies
def _acq_row(pol, v, t0, c0, nw0, nc0, **kw):
    wall, cpu = time.perf_counter() - t0, time.process_time() - c0
    fw, fc = REC.nuts_wall - nw0, REC.nuts_cpu - nc0
    REC.write(dict(event="acq_opt", campaign=pol.key, policy=pol.name, sim_day=round(v["now_h"] / 24.0, 3)
                   if isinstance(v, dict) and "now_h" in v else None,
                   wall_s=round(wall - fw, 4), cpu_s=round(cpu - fc, 4), nuts_in_call_s=round(fw, 3), **kw))


def _saasbo_cls():
    from twin.opt import policies3 as P3

    class SAASBO6(P3.GPBO3):
        """Round 3's GP-BO with a fully Bayesian SAAS GP refit at every new result (BoTorch's default NUTS). Round 6f:
        past ``node.fallback_h`` hours a suggestion, its node becomes the default GP (``SaasNode._switch``), and the
        posterior in numpy is ``TinyGP``'s from then on."""
        name = "saasbo"
        kind = "saas_nuts"

        @staticmethod
        def TINY(node):
            from twin.opt.tinygp import TinyGP
            return TinySAAS(node) if node.kind == "saas_nuts" else TinyGP(node)

        def __init__(self, key, seed=0, crucible=None):
            super().__init__(key, seed, crucible)
            self.node = SaasNode(max_n=self.node.max_n, seed=seed,
                                 ctx=dict(campaign=key, policy=self.name, node="utility", output=0))

        def propose(self, v, n):
            t0, c0, nw0, nc0 = time.perf_counter(), time.process_time(), REC.nuts_wall, REC.nuts_cpu
            st0 = getattr(self, "_cache_state", None)
            self.node.sim_h = v.get("now_h") if isinstance(v, dict) else None
            out = super().propose(v, n)
            st1 = getattr(self, "_cache_state", None)
            if st1 is not None and st1 is not st0 and self.node.ready():
                _acq_row(self, v, t0, c0, nw0, nc0, n=int(self.node.n), d=int(self.space.dim),
                         acq=dict(kind="ei_per_usd_kb", pending=len(self.inflight_x), picks=3,
                                  draws=len(getattr(self.node.model.covar_module, "outputscale", [1]))))
            return out

    return SAASBO6


def _bofn_cls():
    from twin.opt import net6

    class BOFN6SAAS(net6.Net6):
        """Round 6's BOFN with fully Bayesian SAAS GPs on its high-dimensional nodes, each refit at every new row."""
        name = "bofn3_saas"
        node_kind = "saas_nuts"

        def __init__(self, key, seed=0, crucible=None):
            super().__init__(key, seed, crucible)
            for k, nodes in self.nodes.items():
                for i, nd in enumerate(nodes):
                    if nd.kind != "saas_nuts":
                        continue
                    s = SaasNode(max_n=nd.max_n, seed=seed, ctx=dict(campaign=key, policy=self.name, node=k,
                                                                      output=i))
                    s.growth, s.chunk = nd.growth, getattr(nd, "chunk", None)
                    s.fallback_cfg = dict(refit_every=nd.refit_every, growth=nd.growth)
                    nodes[i] = s

        def _saas_nodes(self):
            return [nd for nodes in self.nodes.values() for nd in nodes if isinstance(nd, SaasNode)]

        def _timed(self, what, fn, v, *a):
            t0, c0, nw0, nc0 = time.perf_counter(), time.process_time(), REC.nuts_wall, REC.nuts_cpu
            for nd in self._saas_nodes():
                nd.sim_h = v.get("now_h")
            out = fn(v, *a)
            sizes = {f"{k}[{i}]": int(nd.n) for k, nodes in self.nodes.items() for i, nd in enumerate(nodes)
                     if isinstance(nd, SaasNode) and nd.ready()}
            _acq_row(self, v, t0, c0, nw0, nc0, n=max(sizes.values()) if sizes else 0, d=None,
                     acq=dict(kind=f"{self.acq}_per_{self.denom}", what=what, nodes=sizes))
            return out

        def _candidates(self, v, P):
            return self._timed("all", super()._candidates, v, P)

        def _refresh_new(self, v, P):
            return self._timed("new", super()._refresh_new, v, P)

    return BOFN6SAAS


def make(name, key, seed, crucible=None):
    """A SAAS policy by name: ``saasbo`` (GP-BO) or ``bofn3_saas`` (BOFN, time-aware EI, as ``bofn3``)."""
    if name == "saasbo":
        return _saasbo_cls()(key, seed, crucible)
    if name == "bofn3_saas":
        p = _bofn_cls()(key, seed, crucible)
        p.name, p.acq, p.denom = name, "ei", "time"
        return p
    raise ValueError(name)


# ------------------------------------------------------------------------------------------------- the timing study
BENCH_N = (25, 50, 100, 200)
ORC_N = (25, 50, 100, 200, 300, 400, 500, 600)


EVENTS_FOR_DATA = "r6_vertical_parallel_fast_reorder_s{seed}.json.xz"   # tier 1's logs (out/twin6/events/)


def _campaign_comps(key: str, need: int) -> list:
    """The compositions a real campaign tested, in the order it tested them: the automated lab's ``fast`` arm in tier
    1 (seed 0's log, then seed 1's, ...; each alloy once), its ``demonstrated`` results."""
    import lzma
    ev = VL / "out" / "twin6" / "events"
    out, seed = [], 0
    while len(out) < need and (ev / EVENTS_FOR_DATA.format(seed=seed)).exists():
        d = json.loads(lzma.open(ev / EVENTS_FOR_DATA.format(seed=seed), "rt").read())
        seen = set()
        for r in sorted(d["results"], key=lambda r: r["t_h"]):
            if r["type"] == "demonstrated" and r["campaign"] == key and r["design"] not in seen:
                seen.add(r["design"])
                out.append(d["designs"][key][str(r["design"])])
        seed += 1
    return out[:need]


def bench_data(key: str, n: int, seed: int = 0):
    """Data for a timing fit in a campaign's own design space, as a campaign's GP-BO would hold them after ``n``
    results: the first ``n`` compositions a real campaign tested (``_campaign_comps``: tier 1's automated-lab ``fast``
    arm, in its order), each at the best of 8 process settings by its true utility (``oracle.true_utility``: the
    lab's own score of a part made from it, the gates included), plus the measurement's scatter (SD 0.02). Encoded as
    the GP-BO arm encodes designs. Where the logs run short, Sobol designs at their best of 8 settings fill in. The
    same ``(key, n, seed)`` gives the same data on any machine; every row records the data's sha256."""
    import hashlib
    from twin import oracle, spaces
    sp = spaces.SPACES[key]
    camp = oracle._camp(key)
    rng = np.random.default_rng([551, seed, 1 if key == "flaime_al" else 2])
    grid = oracle.proc_grid(key, 8, rng)
    comps = _campaign_comps(key, n)
    if len(comps) < n:
        comps += [sp.composition(d) for d in sp.sample(n - len(comps), seed=551 + seed, kind="sobol")]
    X, y = [], []
    for c in comps:
        base = {e: float(c.get(e, 0.0)) for e in sp.elements}
        best = (-1.0, None)
        for proc in grid:
            d = sp.repair(dict(base, **proc))
            u = oracle.true_utility(camp, d, [dict()], rng)[0]
            if u > best[0]:
                best = (u, d)
        X.append(sp.encode(best[1]))
        y.append(best[0])
    X, y = np.array(X), np.array(y) + rng.normal(0, 0.02, len(y))
    h = hashlib.sha256(np.ascontiguousarray(np.round(np.hstack([X, y[:, None]]), 10)).tobytes()).hexdigest()
    return X, y, h


def bench(keys=("flaime_al", "onr_cu"), ns=BENCH_N, seed=0, source="runner", reps=1, x64=None) -> list:
    """One NUTS fit per (campaign, n) at BoTorch's defaults, each a row (``event: bench_fit``)."""
    if x64 is not None:
        os.environ["TWIN_SAAS_X64"] = "1" if x64 else "0"
    rows = []
    for key in keys:
        for n in ns:
            X, y, h = bench_data(key, n, seed)
            ys = (y - y.mean()) / (y.std() + 1e-6)
            for r in range(reps):
                m = saas_model(X, ys)
                res = fit_nuts(m, seed=seed + n + r)
                row = REC.write(dict(event="bench_fit", source=source, campaign=key, n=int(n), d=int(X.shape[1]),
                                     data=dict(kind="campaign_comps_oracle", seed=seed, sha256=h, n_low=int((y < 0.05).sum())),
                                     rep=r, wall_s=res["wall_s"], cpu_s=res["cpu_s"], nuts=res["nuts"],
                                     defaults=True))
                rows.append(row)
                nz = res["nuts"]
                print(f"{key} n={n} d={X.shape[1]} rep {r}: wall {res['wall_s']:.1f} s, CPU {res['cpu_s']:.1f} s, "
                      f"compile {nz['compile_s']:.1f} s, step {nz['step_size']:.3g}, depth "
                      f"{nz['tree_depth']['mean']:.2f} (max {nz['tree_depth']['max']}), leapfrog "
                      f"{nz['leapfrog']['total']}, div {nz['divergences']}", flush=True)
    return rows


def run(lab: str, policy: str, seed: int, days: int) -> dict:
    """One round 6c run (the grid's options: ``bench6._cfg(..., r6c=True)``, generous stock) of ``policy``, its row
    written to ``<out>/runs/<run id>.json.xz`` with when each campaign's results came back (``results_at``: the days,
    in order, on which the GP-BO arms' GP gained a row). Returns a short summary."""
    import lzma
    from twin import bench6 as B6
    plan = "parallel" if lab == "vertical" else "external"
    cfg = B6._cfg(lab, plan, policy, "generous", seed, days=days, r6c=True)
    rid = B6.run_id(cfg)
    REC.ctx = dict(run_id=rid, lab=lab, plan=plan, seed=seed, days=days, source="campaign")
    t0, c0 = time.time(), time.process_time()
    out, tw = B6.simulate(cfg)
    res = {}
    for k, cr in out["campaigns"].items():
        res[k] = sorted(round(d["t_h"] / 24.0, 3) for d in cr["demonstrated"])
    out["results_at"] = res
    out["saas_fits"] = {k: getattr(getattr(p, "node", None), "fits", None) for k, p in tw.policies.items()} \
        if hasattr(tw, "policies") else None
    d = out_dir() / "runs"
    d.mkdir(parents=True, exist_ok=True)
    with lzma.open(d / f"{rid}.json.xz", "wt") as fh:
        json.dump(out, fh, default=_json)
    return dict(run_id=rid, wall_s=round(time.time() - t0, 1), cpu_s=round(time.process_time() - c0, 1),
                results={k: len(v) for k, v in res.items()}, gp=out["gp"],
                at_year={k: [sum(1 for t in v if t <= 365.25 * y) for y in (1, 2, 3, 4, 5, 10) if y * 365.25 <= days + 1]
                         for k, v in res.items()})


# ------------------------------------------------------------------------------------------------- summaries
def summary(rows=None) -> str:
    """The record as tables: the timing fits (by where they ran), then the arms' fits and acquisitions by n."""
    rows = read_record() if rows is None else rows
    out = ["# The SAAS timing record, summarized", "",
           f"{len(rows)} rows in `timings.jsonl` (schema {SCHEMA}; `README.md` has the fields). Seconds are per fit.",
           ""]
    b = [r for r in rows if r["event"] == "bench_fit" and r.get("model", "saas_nuts") == "saas_nuts" and "nuts" in r]
    if b:
        out += ["## Timing fits (`bench_fit`): one NUTS fit at BoTorch's defaults", "",
                "| where | CPU | CPUs allowed | device | precision | campaign | d | n | wall s | CPU s | compile s "
                "| step size | tree depth mean (max) | leapfrog steps | divergences | n_eff min |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted(b, key=lambda r: (r.get("source", ""), r["hw"]["cpu"], r["campaign"], r["n"], r["t_utc"])):
            nz, hw, sw = r["nuts"], r["hw"], r["sw"]
            dev = (hw.get("gpu") or {}).get("name") or sw.get("jax_backend")
            out.append(f"| {r.get('source')} | {hw['cpu']} | {hw['cpus_allowed']} | {dev} | "
                       f"{'float64' if sw.get('jax_x64') else 'float32'} | {r['campaign']} | {r['d']} | {r['n']} | "
                       f"{r['wall_s']:.1f} | {r['cpu_s']:.1f} | {nz['compile_s']:.1f} | {nz['step_size']:.3g} | "
                       f"{nz['tree_depth']['mean']:.2f} ({nz['tree_depth']['max']}) | {nz['leapfrog']['total']} | "
                       f"{nz['divergences']} | {nz.get('n_eff_min')} |")
        out.append("")
    f = [r for r in rows if r["event"] == "nuts_fit"]
    if f:
        out += ["## The arms' fits (`nuts_fit`)", "", "| lab | policy | campaign | node | fits | n range | wall s (median) "
                "| CPU s (sum) | defaults |", "|---|---|---|---|---|---|---|---|---|"]
        g = {}
        for r in f:
            g.setdefault((r.get("lab"), r.get("policy"), r.get("campaign"), f"{r.get('node')}[{r.get('output')}]",
                          r.get("defaults")), []).append(r)
        for k, rs in sorted(g.items(), key=lambda kv: str(kv[0])):
            ns = [r["n"] for r in rs]
            out.append(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {len(rs)} | {min(ns)}-{max(ns)} | "
                       f"{np.median([r['wall_s'] for r in rs]):.1f} | {sum(r['cpu_s'] for r in rs):.0f} | {k[4]} |")
        out.append("")
    g6 = [r for r in rows if r["event"] in ("bench_fit", "bench_acq", "bench_grad") and r.get("model")
          and not (r["event"] == "bench_fit" and r.get("model") == "saas_nuts")]
    if g6:
        out += ["## Round 6f's timing rows: every GP uncapped (`out/twin6/checks/r6f/timing.py`)", "",
                "One CPU each, seconds of wall time. `map`: a default GP's hyperparameter fit (its optimizer's "
                "evaluations of the marginal likelihood, in full, or stopped and timed per evaluation); `rebuild`: "
                "the GP rebuilt on its rows with the fitted hyperparameters, and its first prediction; `grad`: one "
                "leapfrog step of the SAAS GP's NUTS chain; `acq`: one acquisition (GP-BO's on the default GP or "
                "SAASBO's on the SAAS mixture; a network's whole decision, `all`, or its new designs, `new`).", "",
                "| CPU | model | event | campaign | d | n | wall s | detail |", "|---|---|---|---|---|---|---|---|"]
        for r in sorted(g6, key=lambda r: (r["hw"]["cpu"], r["model"], r["event"], r.get("fit", ""),
                                           r["campaign"], r["n"], r["t_utc"])):
            ev = {"bench_fit": r.get("fit", "fit"), "bench_acq": "acq", "bench_grad": "grad"}[r["event"]]
            det = ""
            if r.get("evals"):
                det = f"{r['evals']} evaluations ({'full' if r.get('full') else 'stopped'}), {r['eval_s']:.3f} s each"
            elif r["event"] == "bench_acq" and (r.get("acq") or {}).get("what"):
                det = f"{r['acq']['what']}"
            elif r["event"] == "bench_grad":
                det = f"median of {r.get('reps')}"
            out.append(f"| {r['hw']['cpu']} | {r['model']} | {ev} | {r['campaign']} | {r['d']} | {r['n']} | "
                       f"{r['wall_s']:.3f} | {det} |")
        out.append("")
    a = [r for r in rows if r["event"] == "acq_opt"]
    if a:
        out += ["## The arms' acquisitions (`acq_opt`), NUTS time left out", "",
                "| lab | policy | campaign | calls | wall s (median) | wall s (max) | CPU s (sum) |",
                "|---|---|---|---|---|---|---|"]
        g = {}
        for r in a:
            g.setdefault((r.get("lab"), r.get("policy"), r.get("campaign")), []).append(r)
        for k, rs in sorted(g.items(), key=lambda kv: str(kv[0])):
            w = [r["wall_s"] for r in rs]
            out.append(f"| {k[0]} | {k[1]} | {k[2]} | {len(rs)} | {np.median(w):.3f} | {max(w):.3f} | "
                       f"{sum(r['cpu_s'] for r in rs):.1f} |")
        out.append("")
    return "\n".join(out)


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python -m twin.opt.saas6")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bench", help="one NUTS fit per (campaign, n), recorded")
    b.add_argument("--campaign", nargs="+", default=["flaime_al", "onr_cu"])
    b.add_argument("--n", nargs="+", type=int, default=list(BENCH_N))
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--reps", type=int, default=1)
    b.add_argument("--source", default=os.environ.get("TWIN_SAAS_SOURCE", "runner"))
    b.add_argument("--cpus", default=None, help="CPU list to pin to before JAX loads, e.g. 0 or 0-3")
    b.add_argument("--device", choices=("cpu", "gpu"), default="cpu")
    b.add_argument("--x64", action="store_true", help="float64 in JAX (BoTorch's default is float32)")
    r = sub.add_parser("run", help="one round 6c run of a policy, its row kept in out/twin6/saas/runs/")
    r.add_argument("lab", choices=("vertical", "conventional"))
    r.add_argument("policy")
    r.add_argument("seed", type=int)
    r.add_argument("days", type=int)
    r.add_argument("--cpus", default=None)
    sub.add_parser("fold", help="merge the shards into timings.jsonl")
    sub.add_parser("summary", help="write timings.md")
    e = sub.add_parser("estimate", help="what a full SAASBO arm costs (cost.json, cost.md)")
    e.add_argument("--source", default="runner")
    a = ap.parse_args(argv)
    if a.cmd == "bench":
        if a.cpus:
            cpus = set()
            for part in a.cpus.split(","):
                lo, _, hi = part.partition("-")
                cpus |= set(range(int(lo), int(hi or lo) + 1))
            os.sched_setaffinity(0, cpus)
        os.environ.setdefault("JAX_PLATFORMS", "cuda" if a.device == "gpu" else "cpu")
        if a.device == "gpu" and _gpu() is None:
            sys.exit("no GPU for JAX: install jax[cuda12] (hpc/byu_rc/saas_orc.sh setup gpu)")
        bench(a.campaign, a.n, a.seed, a.source, a.reps, x64=a.x64 or None)
        print(f"rows in {REC.path}")
    elif a.cmd == "run":
        if a.cpus:
            os.sched_setaffinity(0, {int(c) for c in a.cpus.split(",")})
        os.environ.setdefault("JAX_PLATFORMS", "cpu")
        print(json.dumps(run(a.lab, a.policy, a.seed, a.days)))
    elif a.cmd == "fold":
        print(json.dumps(fold()))
    elif a.cmd == "summary":
        p = out_dir() / "timings.md"
        p.write_text(summary() + "\n")
        print(p)
    elif a.cmd == "estimate":
        from twin.opt import saas6_cost
        print(saas6_cost.main(source=a.source))


if __name__ == "__main__":
    main()
