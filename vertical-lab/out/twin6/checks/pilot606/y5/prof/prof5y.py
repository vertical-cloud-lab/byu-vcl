"""Five years (PR 606, 2027-01-01): where a ``gpbo7``-family decision's time goes at N rows.

    python out/twin6/checks/pilot606/y5/prof/prof5y.py STATE N OUT.json [parts=fit,nuts,acq] [kind=gpbo7_cal]

``STATE`` is a run's finished day-365 state (``NAME.d365.ckpt.xz``, stage 0's full-year runs). The aluminum planner's
fitted models there (410 rows for strength and elongation, 463 for porosity and cracks in ``vertical_gpbo7_cal_s0``)
are grown to ``N`` porosity rows with made-up rows: inputs are real rows jittered in unit coordinates (sd 0.03,
clipped to [0, 1]), outputs the model's own posterior mean plus its noise, and the crack rows' known variances are
drawn from the real ones. The made-up rows are added with ``condition_on_observations``, as the planner adds rows
between refits, so the hyperparameters are the run's own. Strength and elongation get N x 410 / 463 rows and the
baseline (the designs tested) as many; 50 designs are in flight, as at the pilot's day 359.

Parts (each timed in process CPU seconds, one thread):

* ``fit``: a MAP refit of strength (``bo7.Fit``, BoTorch's ``fit_gpytorch_mll``) and of the crack model
  (``noisefix606.FixedNoiseFit``) at N rows;
* ``nuts``: the fully Bayesian porosity model's NUTS (``calib606.FitFB``: 128 warmup, 128 samples) at N rows, or at large
  N its potential's gradient alone (one leapfrog step), with the step count taken from a fit at small N;
* ``acq``: building one pick's ``bo7.Acq`` (both prunings timed apart) and scoring candidates on BoTorch's path, then
  on fast606's rows (when it applies), per candidate (``ncand=K`` candidates, ``nbot=K`` of them on BoTorch's path:
  by default all below 2,000 rows and 16 above; ``fast=0`` skips fast606's);
* ``kind``: ``gpbo7_cal`` (the run's own models: porosity fully Bayesian) or ``gpbo7`` (the porosity model a MAP
  ``SingleTaskGP`` fitted by ``bo7.Fit`` on the run's real porosity rows, then grown like the others).
* ``gc=1`` (default; 2027-01-01, y5/mem/mem_y5.md): a full collection of cyclic garbage after the models are grown and
  after each part, as pilot606's ``gc=1`` does after each decision, and after each chunk of the growing. Growing
  conditions a new model on every chunk, and
  every GPyTorch module is in a reference cycle, so without it the old models and their caches stay until Python's own
  collector happens to run (the hosted profiles at 2,500 and 4,500 rows before this). ``gc=0``: as before.
  Memory is recorded after each stage (``mem``: address space, its peak, resident set and its peak since the stage
  before, in MB).

Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[5]
sys.path.insert(0, str(VL / "out" / "twin6" / "checks" / "pilot606" / "stage0" / "slow"))
import common606s as CS                                        # noqa: E402

a = [x for x in sys.argv[1:] if "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
STATE, N, OUT = Path(a[0]).resolve(), int(a[1]), Path(a[2]).resolve()
PARTS = kv.get("parts", "fit,nuts,acq").split(",")
KIND = kv.get("kind", "gpbo7_cal")
NCAND = int(kv.get("ncand", "64"))
NUTS_FULL_MAX = int(kv.get("nuts_full_max", "1600"))
FAST = kv.get("fast", "1") == "1"
PPROF = kv.get("pprof", "0") == "1"
LEAN = kv.get("lean", "0") == "1"
GC = kv.get("gc", "1") == "1"
OUT.parent.mkdir(parents=True, exist_ok=True)
pin = CS.setup(str(OUT.parent / "acqlog"))
import numpy as np                                              # noqa: E402
import torch                                                    # noqa: E402

# ``threads=T`` (ORC's timing test, y5/orc/): torch's algebra on T threads; CS.setup set 1
THREADS = int(kv.get("threads", "1"))
torch.set_num_threads(THREADS)

from twin import ckpt6                                          # noqa: E402
from twin.opt import acqopt as AO                               # noqa: E402
from twin.opt import bo7                                        # noqa: E402

R = dict(state=STATE.name, N=N, kind=KIND, pin=pin, parts=PARTS, threads=THREADS, cpu=open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": \t"))


# ``clock=wall`` (ORC's timing test): every part timed in wall seconds instead of process CPU seconds, since CPU seconds
# add up over threads and so can't show what more threads save
CLOCK = kv.get("clock", "cpu")
R["clock"] = CLOCK


def cpu():
    return time.perf_counter() if CLOCK == "wall" else time.process_time()


def save():
    OUT.write_text(json.dumps(R, indent=1, default=float))


def mem(tag):
    """Memory after a stage (``gc=1``: after collecting): VmSize, VmPeak, VmRSS and VmHWM in MB, VmHWM since the
    stage before (reset through /proc/self/clear_refs), recorded in R["mem"][tag]."""
    if GC:
        import gc
        gc.collect()
    v = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        k = line.split(":")[0]
        if k in ("VmSize", "VmPeak", "VmRSS", "VmHWM"):
            v[k] = round(float(line.split()[1]) / 1024.0, 1)
    R.setdefault("mem", {})[tag] = v
    try:
        Path("/proc/self/clear_refs").write_text("5")
    except OSError:
        pass
    print("mem", tag, v, flush=True)


t0 = cpu()
st = ckpt6.load(str(STATE))
if "globals" in st:
    ckpt6.set_globals_state(st["globals"])
tw = st["tw"]
pol = tw.campaigns["flaime_al"].policy
pol = getattr(pol, "inner", pol)
dom = pol.dom
R["load_s"] = round(cpu() - t0, 2)
fits = pol.fits
rng = np.random.default_rng(12345 + N)


def _mean(m, X, chunk=256):
    """The model's posterior mean at X, a chunk of rows at a time (a fully Bayesian model: its draws' average)."""
    out = []
    with torch.no_grad():
        for i in range(0, len(X), chunk):
            mu = m.posterior(X[i:i + chunk]).mean
            if mu.dim() == 3:
                mu = mu.mean(0)
            out.append(mu.reshape(-1))
    return torch.cat(out)


def grow_model(m, X0, Y0, V0, n_to, chunk=400):
    """``m`` (fitted on X0, Y0[, V0]) grown to ``n_to`` rows with made-up rows (see the docstring), conditioned on a
    chunk of rows at a time; returns (model, X, Y, V, CPU seconds of the conditioning)."""
    k = n_to - len(X0)
    if k <= 0:
        return m, X0, Y0, V0, 0.0
    idx = rng.integers(0, len(X0), k)
    Xn = torch.as_tensor(np.clip(X0.numpy()[idx] + rng.normal(0.0, 0.03, (k, X0.shape[1])), 0.0, 1.0),
                         dtype=torch.double)
    mu = _mean(m, Xn)
    nz = float(m.likelihood.noise.detach().reshape(-1).median())
    sd_y = float(m.outcome_transform.stdvs.reshape(-1)[0]) if hasattr(m, "outcome_transform") else 1.0
    Vn = None
    if V0 is not None:
        Vn = torch.as_tensor(rng.choice(V0.numpy(), k), dtype=torch.double)
        yn = mu + Vn.sqrt() * torch.as_tensor(rng.normal(size=k))
    else:
        yn = mu + (nz ** 0.5) * sd_y * torch.as_tensor(rng.normal(size=k))
    Yn = yn.reshape(-1, 1)
    c0 = cpu()
    with torch.no_grad():
        for i in range(0, k, chunk):
            m.posterior(Xn[i:i + 1])
            if Vn is not None:
                sd2 = m.outcome_transform.stdvs.reshape(-1)[0] ** 2
                m = m.condition_on_observations(Xn[i:i + chunk], Yn[i:i + chunk],
                                                noise=(Vn[i:i + chunk] / sd2).reshape(-1, 1))
            else:
                m = m.condition_on_observations(Xn[i:i + chunk], Yn[i:i + chunk])
            if GC:                                       # the chunk's old model (a reference cycle) and its caches
                import gc
                gc.collect()
    m.eval()
    cond_s = cpu() - c0
    return m, torch.cat([X0, Xn]), torch.cat([Y0, Yn]), (torch.cat([V0, Vn]) if Vn is not None else None), cond_s


def grow(f, n_to):
    return grow_model(f.model, f.X, f.Y, getattr(f, "V", None), n_to)


n_ys = int(round(N * 410 / 463))
models, data = {}, {}
R["cond_s"] = {}
for k in bo7.AL_OUT:
    n_to = n_ys if k in ("ys", "log_el") else N
    if KIND == "gpbo7" and k == "log_por":
        f = bo7.Fit("log_por", "gp", 0.05, 8, seed=7)
        f.update(fits[k].X, fits[k].Y)
        m, X, Y, V, cs = grow_model(f.model, f.X, f.Y, None, n_to)
    else:
        m, X, Y, V, cs = grow(fits[k], n_to)
    models[k], data[k] = m, (X, Y, V)
    R["cond_s"][k] = round(cs, 2)
    R.setdefault("rows", {})[k] = int(len(X))
R["kinds"] = {k: type(m).__name__ for k, m in models.items()}
R["gc"] = GC
mem("grown")
save()
print("grown", R["rows"], R["cond_s"], flush=True)

# --------------------------------------------------------------------------------------------- fit
if "fit" in PARTS:
    from twin.opt import noisefix606 as NF
    X, Y, _ = data["ys"]
    f = bo7.Fit("ys", "gp", 0.10, 8, seed=3)
    c0 = cpu()
    f.update(X, Y)
    R["fit_map_ys_s"] = round(cpu() - c0, 2)
    X, Y, V = data["log_crack"]
    f = NF.FixedNoiseFit("log_crack", "gp", 0.10, 8, seed=5)
    c0 = cpu()
    f.update(X, Y, V)
    R["fit_fixed_crack_s"] = round(cpu() - c0, 2)
    X, Y, _ = data["log_por"]
    f = bo7.Fit("log_por", "gp", 0.05, 8, seed=7)
    c0 = cpu()
    f.update(X, Y)
    R["fit_map_por_s"] = round(cpu() - c0, 2)
    mem("fit")
    save()
    print("fits", {k: v for k, v in R.items() if k.startswith("fit_")}, flush=True)

# --------------------------------------------------------------------------------------------- nuts
if "nuts" in PARTS:
    import jax
    import numpyro
    from numpyro.infer import MCMC
    from twin.opt import calib606
    X, Y, _ = data["log_por"]
    rec = {}
    _run = MCMC.run

    def run(self, *aa, **kw):
        kw.setdefault("extra_fields", ("num_steps",))
        out = _run(self, *aa, **kw)
        rec["steps"] = np.asarray(self.get_extra_fields()["num_steps"]).tolist()
        rec["warm_steps"] = None
        return out

    if N <= NUTS_FULL_MAX:
        MCMC.run = run
        f = calib606.FitFB("log_por", "saas", 0.05, 8, seed=7)
        c0, w0 = cpu(), time.time()
        f.update(X, Y)
        R["nuts_fit_s"] = round(cpu() - c0, 2)
        R["nuts_fit_wall_s"] = round(time.time() - w0, 2)
        R["nuts_sample_steps"] = int(np.sum(rec.get("steps", [])))
        MCMC.run = _run
    # one gradient of the potential at N rows (JAX, as NumPyro runs it), timed after compiling
    from numpyro.infer.util import initialize_model
    m = calib606.FitFB("log_por", "saas", 0.05, 8, seed=7)._new(X, Y)
    m.train()
    info = initialize_model(jax.random.PRNGKey(0), m.pyro_model.sample, model_args=(), dynamic_args=False)
    pe = jax.jit(jax.value_and_grad(info.potential_fn))
    z = info.param_info.z
    c0 = cpu()
    v, g = pe(z)
    jax.block_until_ready(g)
    R["nuts_grad_compile_s"] = round(cpu() - c0, 2)
    reps = 3 if N >= 3000 else 10
    c0, w0 = cpu(), time.time()
    for _ in range(reps):
        v, g = pe(z)
        jax.block_until_ready(g)
    R["nuts_grad_s"] = round((cpu() - c0) / reps, 4)
    R["nuts_grad_wall_s"] = round((time.time() - w0) / reps, 4)
    R["jax_x64"] = bool(jax.config.read("jax_enable_x64"))
    mem("nuts")
    save()
    print("nuts", {k: v for k, v in R.items() if k.startswith("nuts")}, flush=True)

# --------------------------------------------------------------------------------------------- acq
if "acq" in PARTS:
    from botorch.acquisition import utils as BU
    import botorch.acquisition.logei as LE
    T = []
    _prune = BU.prune_inferior_points

    def prune(*aa, **kw):
        c0 = cpu()
        if PPROF and not T:                              # ``pprof=1``: where the first pruning's time goes
            import cProfile
            import io
            import pstats
            pr = cProfile.Profile()
            out = pr.runcall(_prune, *aa, **kw)
            buf = io.StringIO()
            pstats.Stats(pr, stream=buf).sort_stats("tottime").print_stats(30)
            Path(OUT).with_suffix(".prune_prof.txt").write_text(buf.getvalue())
        else:
            out = _prune(*aa, **kw)
        T.append(dict(n_in=int(kw.get("X", aa[1] if len(aa) > 1 else None).shape[-2]), n_out=int(out.shape[-2]),
                      s=round(cpu() - c0, 3)))
        return out

    BU.prune_inferior_points = prune
    LE.prune_inferior_points = prune
    if LEAN:                                             # ``lean=1``: prune606 over the timed pruning, every prune
        from twin.opt import prune606                    # checked against BoTorch's own (``lean_check=1``)
        prune606.install()
        if kv.get("lean_check", "1") == "1":
            prune606.CHECK_FIRST, prune606.CHECK_MAX_N = 10 ** 6, 10 ** 9
    Xb = data["ys"][0].numpy()
    idx = rng.integers(0, len(Xb), 50)
    Xp = np.clip(Xb[idx] + rng.normal(0.0, 0.03, (50, Xb.shape[1])), 0.0, 1.0)
    cost = AO.CostModel(1000.0, np.zeros(dom.E))
    c0 = cpu()
    acq = bo7.Acq("flaime_al", models, Xb, Xp, pol.made_m, cost, dom, seed=11, mc=pol.MC, scatter=True)
    R["acq_build_s"] = round(cpu() - c0, 2)
    R["prunes"] = T
    if LEAN:
        R["prune606"] = dict(prune606.STATS)
    R["n_base_kept"] = acq.n_base_kept
    R["n_pend"] = acq.n_pend
    R["chunk"] = acq.chunk
    mem("acq_built")
    save()
    print("acq built", R["acq_build_s"], T, acq.n_base_kept, flush=True)
    U = rng.uniform(0.0, 1.0, (NCAND, dom.d))
    X = torch.as_tensor(U, dtype=torch.double)
    # BoTorch's path, a few candidates (``Acq.chunk`` at a time, as the planner scores them); ``nbot=K`` (2027-01-01,
    # ORC's timing test): K of them at any size, e.g. 256, one full call of a MAP list on BoTorch's own path
    # (fast_map=0), so that a real call's memory is measured
    nb = min(NCAND, int(kv["nbot"])) if "nbot" in kv else min(NCAND, 16 if N >= 2000 else NCAND)
    c0 = cpu()
    with torch.no_grad():
        vs = []
        for i in range(0, nb, acq.chunk):
            vs.append(acq.torch_unit(X[i:min(nb, i + acq.chunk)]))
        v_slow = torch.cat(vs)
    R["acq_botorch_per_cand_s"] = round((cpu() - c0) / nb, 5)
    R["acq_botorch_n"] = nb
    mem("acq_botorch")
    save()
    print("botorch path per candidate", R["acq_botorch_per_cand_s"], flush=True)
    if FAST:
        from twin.opt import fast606
        fast606.install()
        acq2 = bo7.Acq("flaime_al", models, Xb, Xp, pol.made_m, cost, dom, seed=11, mc=pol.MC, scatter=True)
        R["fast_engaged"] = bool(getattr(acq2.acqf, "_fast606", False))
        R["fast_chunk"] = acq2.chunk
        c0 = cpu()
        with torch.no_grad():
            vs = []
            for i in range(0, NCAND, acq2.chunk):
                vs.append(acq2.torch_unit(X[i:i + acq2.chunk]))
            v_fast = torch.cat(vs)
        R["acq_fast_per_cand_s"] = round((cpu() - c0 - fast606.STATS["slow_cpu_s"]) / NCAND, 5)
        R["fast_stats"] = dict(fast606.STATS)
        R["acq_fast_vs_botorch_max_abs"] = float((v_fast[:nb] - v_slow).abs().max())
        mem("acq_fast")
        save()
        print("fast per candidate", R.get("acq_fast_per_cand_s"), R["fast_engaged"], R["acq_fast_vs_botorch_max_abs"],
              flush=True)
R["total_cpu_s"] = round(cpu(), 1)
save()
print("done", R["total_cpu_s"], flush=True)
