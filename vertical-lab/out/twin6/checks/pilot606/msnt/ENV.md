# The MS&T level's Python environment

A separate virtual environment, so the byu-vcl twin's system-wide packages (`/usr/bin/python` 3.14.4, torch 2.15.0+cpu,
BoTorch 0.18.1, GPyTorch 1.15.2) stay untouched:

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python -m venv /tmp/msnt-venv                      # Python 3.14.4, the system interpreter
/tmp/msnt-venv/bin/pip install -r out/twin6/checks/pilot606/msnt/requirements.txt \
    --extra-index-url https://download.pytorch.org/whl/cpu
```

(This session installed PR 656's `libref-requirements.txt` first, then `jax`, `jaxlib` and `numpyro`; the result is
`requirements.txt`. The workflow installs `torch==2.16.0+cpu` from the CPU index first, then `requirements.txt`.)

| Package | Version | Why |
|---|---|---|
| Python | 3.14.4 | PR 656's library planners ran on 3.14.4 |
| torch | 2.16.0+cpu | PR 656's pin |
| botorch | 0.19.0 | PR 656's pin |
| gpytorch | 1.15.2 | PR 656's pin |
| linear_operator | 0.6.2 | PR 656's pin |
| ax-platform | 1.4.0 | PR 656's pin (standard BO) |
| numpy | 2.5.5 | PR 656's pin |
| scipy | 1.18.1 | PR 656's pin |
| pandas | 3.1.2 | PR 656's pin |
| matplotlib | 3.11.2 | PR 656's pin (figures) |
| jax, jaxlib | 0.9.2 | **added**: BoTorch 0.19's fully Bayesian GPs (SAASBO) run NUTS in NumPyro on JAX; the versions are the byu-vcl twin's |
| numpyro | 0.22.0 | **added**, as above |
| ml_dtypes 0.7.0, opt_einsum 3.4.0, tqdm 4.70.2 | | **added**: dependencies of the three above |

Everything else is exactly PR 656's `library-reference/requirements/libref-requirements.txt` (digital-alloy-lab
`b9c08a0`). PR 652's planners (`rerun-651/`) ran under torch 2.16.0+cpu and BoTorch 0.19.0 as well
(`rerun-651/repro/pip-freeze.txt`), so one environment serves every method here.

**Two things that cost time, for whoever builds this again:**

- **pyro-ppl breaks this environment.** BoTorch 0.19 no longer uses Pyro for SAASBO (it raises "fully Bayesian models
  require JAX, jaxlib, and NumPyro"). Installing `pyro-ppl` 1.9.2 anyway makes GPyTorch fail at import: GPyTorch
  imports Pyro when it is present, and Pyro 1.9.2 evaluates `torch.jit.script`, which torch 2.16 no longer has on
  Python 3.14 (`AttributeError`, not the `ImportError` GPyTorch catches). Don't install it.
- **SAASBO needs more address space than the 4 GB cap.** JAX reserves about 4.4 GB of address space (about 30
  threads) while its resident peak is about 1.9 GB, so under `ulimit -v 4000000` the second NUTS fit segfaults.
  Under 6 GB the first full run got to its 10th step and died there: the acquisition couldn't allocate 8 MB, because
  glibc gives each of JAX's threads its own malloc arena of address space. From then on SAASBO ran with
  `MALLOC_ARENA_MAX=2` under an 8 GB cap (`ulimit -v 8000000`), as the workflow does, and all three of its runs
  finished: address space about 4.3 GB at the 10th step, resident peak 4.5 GB by the end (it grows with the data).
  Every other method ran under 4,000,000 (resident peak under 1 GB).

Runs are single-threaded: `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1`,
`torch.set_num_threads(1)`, and `XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"` for
JAX. CPU seconds are measured with `time.process_time()` (all of a process's threads).

This session's runner: AMD EPYC 7763, 4 vCPUs, 16 GB, shared with three other workers, at most two of this session's
run processes at a time. Until about 02:10 UTC the load average was 12-13 and wall time 2-2.5 times CPU time; after
that the load fell to about 4 and wall time equaled CPU time. CPU time under contention is probably a little higher
than on an idle runner (Ax's runs took 25-31 CPU-s at seed 0 under load and 13-29 after it fell).
