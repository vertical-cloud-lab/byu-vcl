# Where the MS&T level's code comes from

Everything under `src/bofn-prelim/` is copied from the public repository
[vertical-cloud-lab/digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab), folder
`benchmarks/bofn-prelim/` (the MS&T talk's benchmark), as it stands on the branches of two open pull requests:

| PR | Branch | Head commit | What it adds |
|---|---|---|---|
| [652](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/652) | `claude/issue-651-20261225-0644` | `a14314c19af6b5d2d675c6d784e35d03ca1d2d91` | `rerun-651/`: the planners with optimized acquisition searches (`policies_opt.py`, `netacq.py`) |
| [656](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/656) | `claude/issue-655-20261225-0902` | `b9c08a0cb2cc4e597c4da85353f501b16c6bec5e` | `library-reference/`: Ax, BoTorch and the authors' pKGFN as reference planners |

PR 656's branch was cut from PR 652's branch at `63785eed361dd874638bcf9c0f4bd285f65dce36`; PR 652 then gained 5
commits that touch only its analysis, plots, checks and results (`rerun-651/analysis.py`, `plot_opt.py`,
`check/tiered_cap.py`, `k0_check.py`), none of the files copied here. Every file copied from `rerun-651/` and the
benchmark's root is byte-identical at both heads (same git blob), so the copies stand for both PRs.

Only code was copied: no results, checkpoints, logs or figures. The files were taken with
`git show <commit>:benchmarks/bofn-prelim/<path>` from a `--filter=blob:none` clone in `/tmp`.

| Copied to `src/bofn-prelim/` | Taken from (commit) | Git blob | Changed here? |
|---|---|---|---|
| `bofn_alloy.py` | `b9c08a0` (same blob at `a14314c`) | `eed9af8483457c232ac1169ae3611ff17f81df96` | no |
| `policies.py` | `b9c08a0` (same blob at `a14314c`) | `b9195c978b3ad9fe23046cf0e5a164fa78379265` | no |
| `analyze.py` | `b9c08a0` (same blob at `a14314c`) | `85a34ae0fe15b0d43f306a4a3186a45a93f1ef5a` | no (used only for `optimum()`, which wrote `optimum606.json`) |
| `rerun-651/policies_opt.py` | `b9c08a0` (same blob at `a14314c`) | `ae733232e14110c8d8b094aa4503f7c556ef63cb` | no |
| `rerun-651/netacq.py` | `b9c08a0` (same blob at `a14314c`) | `8211897ab51765c98df7d9112e197a197a161c18` | no |
| `library-reference/common.py` | `b9c08a0` | `da12ba6027de5346dcc21850e753694a3e54bd7a` | no |
| `library-reference/ax_standard_bo.py` | `b9c08a0` | `b6bac379b1fce368fd7532a13bfe660ba73c1c0f` | no |
| `library-reference/tiered_lib.py` | `b9c08a0` | `eb8c6bed0cc6d3b6b4e5b37c917242689af999ef` | no |
| `library-reference/bofn_reuse.py` | `b9c08a0` | `41a622e4bdc8528e71a1db18e514adf90f8fb69c` | **yes**: a `reuse=True` argument on `choose()` and `run()` (7 lines, each marked `msnt606`). With `reuse=False` the reprint option is never offered, the loop runs while a new alloy ($4,210) still fits, and the result is labeled `eifn_lib`. With the default, the code does exactly what PR 656's does |
| `library-reference/network.py` | `b9c08a0` | `066d1c584f3ed8f71a2f9b8cc938581441b05cbe` | no |
| `library-reference/random_stored.py` | `b9c08a0` | `57f096581dbd85322a58429a2edf9cf5a82e7c28` | no (it looks for the stored runs to compare against; they are not copied, so it records "no stored run") |
| `library-reference/pkgfn_authors.py` | `b9c08a0` | `77ea3da8e54cd566bbc25af0f06e1a1d9bb9965d` | no (copied 2027-01-01 for the ORC package, `y5/orc/pkgfn_msnt.sbatch`; not run here) |
| `library-reference/upstream.patch` | `b9c08a0` | `a9f6195009b47198c48cb6fa26cb419f0356d45f` | no (PR 656's two-line patch to the authors' code, so their objective receives the design `X`; applied by `y5/orc/orc606.sh setup` to `frazier-lab/partial_kgfn` at `501924b9568f834920e9e5502135107d3be85a02`) |
| `library-reference/requirements/pkgfn-requirements.txt` | `b9c08a0` | `265fe0d0de419f88df34c8f2851059ddcf7d8174` | no (the Python 3.9 environment's pins: BoTorch 0.8.4, GPyTorch 1.10, NumPy 1.23.5, SciPy 1.10.1, torch 2.0.1+cpu) |

The exact `bofn_reuse.py` change (`diff` against PR 656's file):

```diff
-def choose(net, d, left, it, seed):
+def choose(net, d, left, it, seed, reuse=True):  # msnt606: `reuse` added; reuse=False is full-pipeline BOFN (eifn)
-    if COST_REUSE <= left and d.lots:
+    if reuse and COST_REUSE <= left and d.lots:
-def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
+def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print, reuse=True):  # msnt606: `reuse` added
-    while d.spent + COST_REUSE <= budget:
+    while d.spent + (COST_REUSE if reuse else COST_NEW) <= budget:
-        opts = choose(net, d, budget - d.spent, it, seed)
+        opts = choose(net, d, budget - d.spent, it, seed, reuse=reuse)
-    out = rec.result("bofn_reuse_lib", kappa, seed, budget)
+    out = rec.result("bofn_reuse_lib" if reuse else "eifn_lib", kappa, seed, budget)
-                       "init_batch_limit": CHUNK}
+                       "init_batch_limit": CHUNK, "reuse": reuse}
```

## Which copied code each method runs

| Method (`run_msnt.py` name) | Code | Notes |
|---|---|---|
| Uniform random (`random`) | `library-reference/random_stored.py` → `policies.run("random")` | the stored code, as PR 656 re-ran it |
| Tiered CALPHAD screening (`tiered`) | `library-reference/tiered_lib.py` | PR 656 |
| Standard BO (`ax_bo`) | `library-reference/ax_standard_bo.py` | PR 656: Ax 1.4.0 `Client` with every default |
| Plain EI (`ei`) | `rerun-651/policies_opt.py`, kind `ei_nofloor` | PR 652's optimized search (log EI, 70 restarts from 700 raw samples) on its GP **without** the 0.25 output-scale floor, the version PRs 652 and 656 found unbiased (the floor sends an optimized EI to the corners). Not PR 652's main `ei` run, which kept the floor |
| BOFN with powder reuse (`bofn_reuse`) | `library-reference/bofn_reuse.py` + `network.py` | PR 656 |
| BOFN without reuse (`eifn`) | `library-reference/bofn_reuse.py` with `reuse=False` | the library version PR 656's README names for `eifn`; an exact ablation of reuse (same model, acquisition and search) |
| pKGFN, the twin's own stand-in (`pkgfn_twin`) | `rerun-651/policies_opt.py`, kind `pkgfn` | PR 652's optimized one-shot KG search on the hand-written `bofn_alloy.Network`. **Not the authors' method**: PR 656 found the two compute the value of a step differently |
| Feasible-only random (`random_feasible`) | new, `src/msnt606/planners_new.py` | |
| Researcher-led (`researcher`) | new, `src/msnt606/planners_new.py` | rules from byu-vcl `twin/opt/expert6.py` (round 6g), without time, inside what the screen passes. A first version, replaced after its results were seen, is described in msnt606.md |
| SAASBO (`saasbo`) | new, `src/msnt606/planners_new.py` | BoTorch's `SaasFullyBayesianSingleTaskGP`, NUTS, `qLogNoisyExpectedImprovement`, `optimize_acqf` |

The authors' pKGFN (`library-reference/pkgfn_authors.py` and `upstream.patch`, with `frazier-lab/partial_kgfn` at
`501924b9568f834920e9e5502135107d3be85a02`) was copied on 2027-01-01 but is **not run here**: it goes to ORC
(`y5/orc/README.md`, `orc606.sh submit-pkgfn`). It needs its own Python 3.9 environment (BoTorch 0.8.4) and, by PR
656's measurement, about 326 CPU-s a step with its search cut to 2 restarts from 16 raw samples
(`PKGFN_EFFORT=reduced`), so 14-44 CPU-hours a run and about 850-2,700 CPU-hours for the 60 runs (3 kappas x seeds
0-19, $100k each); at the authors' own search (`PKGFN_EFFORT=authors`, the code's default) at least 310 CPU-hours
a run. The script saves `latest.pt` after every step and resumes from it, so it runs in links like the twin's runs.

## New code (not copied)

| File | What it is |
|---|---|
| `src/msnt606/planners_new.py` | feasible-only random, researcher-led, SAASBO |
| `src/msnt606/run_msnt.py` | the runner: one process runs a list of (method, kappa, seed) cells, skips finished ones, writes one JSON per run with its CPU seconds |
| `src/msnt606/run_here.sh` | what this session ran first on its own runner (two slots): the cheap methods' 60 runs each, then the first timing runs |
| `src/msnt606/run_queue_here.sh`, `src/msnt606/queue_here.txt` | what the two slots ran after that: one shared queue, cells claimed so neither ran one the other had |
| `src/msnt606/test_workflow_local.py` | the workflow's local test: each step's own script on a copy of this directory, two dispatches (logs in `logs/workflow_test/`) |
| `jobs_msnt606.py` | the workflow's job list, a job's spec, status and collection |
| `analyze_msnt606.py` | the figures and tables (rules fixed in its docstring) |
| `check_repro_msnt606.py`, `fetch_ref_msnt606.py` | whether this session's runs repeat the runs PRs 652 and 656 committed with the same code and seeds; the second gathers those runs from a digital-alloy-lab clone (not copied here) |
| `optimum606.json` | each kappa's optimum, from the copied `analyze.optimum()` (the normalizer PRs 652 and 656 use) |
| [`vertical-lab/ci/msnt606.yml`](../../../../../ci/msnt606.yml) | the workflow, to be copied to `.github/workflows/` by a person |
