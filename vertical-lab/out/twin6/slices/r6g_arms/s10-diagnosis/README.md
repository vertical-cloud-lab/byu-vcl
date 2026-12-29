# s10 diagnosis: scripts, logs and stack samples

What `../s10-diagnosis.md` was measured with (PR 427, 2026-12-24). Diagnosis only: nothing here is used by the twin,
the workflow or `ci/twin_slices.py`. The checkpoint is not here; it is the artifact `ckpt-r6g_arms-3` of workflow run
51414486147. Everything is simulated.

The scripts ran from `/tmp/s10` on the job's runner (AMD EPYC 7763, 4 vCPUs), with the repository at
`/home/runner/work/byu-vcl/byu-vcl`, `TWIN_PIN=portable` and `PYTHONHASHSEED=0`, so their paths say so.

| File | What it is |
|---|---|
| `scripts/inspect_ckpt.py`, `scripts/nodes_ckpt.py` | The checkpoint's run, loop state and GP nodes (rows, rows at the last fit, next refit) |
| `scripts/sampler.py` | `py-spy dump` of the worker once a minute, `--locals` every tenth, with its CPU seconds and RSS |
| `scripts/summarize_dumps.py`, `scripts/progress_table.py` | The tables of section 3 and 4 from those dumps |
| `scripts/instrumented.py`, `scripts/instr_hooks.py` | The instrumented copy: the checkpoint through `bench6.simulate` with logging hooks on proposals and GP fits |
| `scripts/extract_print.py` | Aluminum's print node 0 at day 1446 (3,150 rows) as `fitprobe.py` input |
| `scripts/fitprobe.py` | One GP fit offline: evaluation timing, or the whole fit from BoTorch's defaults or warm-started |
| `scripts/which_path.py` | Which solver one marginal-likelihood evaluation uses (cProfile) |
| `scripts/s10_partial.py` | Seed 10's results by day 1446 from the checkpoint, beside pKGFN's 15 finished seeds |
| `scripts/seed_by_arm.py`, `scripts/seed10_table.py` | Seed 10 against each arm's other seeds at two, three and five years |
| `scripts/refits_by_seed.py` | Every finished network row's largest refit, inferred from its longest charged call |
| `scripts/cpu_speeds.py` | Each runner CPU's speed on this engine, from every r6g GP check in git history |
| `scripts/fitpeek.sh` | An extra `--locals` dump of the worker inside the fit, and the fit's node, rows, attempt and iteration from it |
| `scripts/watch_kill.py` | Stopped the instrumented copy once it had saved the 4,095-row refit's data (two copies inside that fit would not fit in 16 GB) |
| `scripts/wave_bounds.py` | What each stuck wave implies about the step (section 6) |
| `scripts/excerpt.py` | A `--locals` dump trimmed to its frames and a few locals, for the write-up |
| `scripts/fill_doc.py`, `scripts/sync_repo.sh` | Filled the write-up's measured tables and copied this folder from `/tmp/s10` |
| `scripts/status.py` | The one-line progress check used while the copies ran |
| `scripts/plot_stall.py`, `stall.png` | The figure at the top of the write-up, from the `--locals` stack samples |
| `scripts/busy.py` | The GP-like load that measured how much sharing the runner slows an evaluation (section 6) |
| `scripts/fits_vs_charge.py`, `scripts/gpcheck_match.py` | The rows' measured fit seconds against the law's charge; whether each GP check matched the reference, by CPU |
| `stacks/` | The raw `py-spy dump` output: `dump_*` once a minute (`_locals` every tenth), `extra_*` by hand inside the fit, `cpu.tsv` the worker's CPU seconds and RSS a minute |
| `data/instr.jsonl.xz` | The instrumented copy's log: every proposal (time, prediction calls, node sizes) and GP fit, days 1446-1806.5 |
| `data/probe_n4095.jsonl`, `data/probe_n3150.jsonl` | Timed marginal-likelihood evaluations at 4,095 and 3,150 rows, gpytorch's defaults against Cholesky forced |
| `data/fit_n3150_print0.jsonl`, `data/fit_n3150_print0_warm.jsonl` | The 3,150-row print-node fit, from BoTorch's defaults and warm-started, every evaluation |
| `data/run.log`, `data/run_start.txt` | Everything the workflow-command copy (`bench6 ids ... --hours 5.2`) printed, and when it started |
| `data/*.json` | The tables of sections 5, 6a and 7c (`refits_by_seed`, `cpu_speeds`, `gpcheck_match`, `fits_vs_charge`, `busy_slowdown`, `s10_partial`, `seed_by_arm`, `paired_s10`) |

## A typical sample before the stuck step

`stacks/dump_030_031826_locals.txt`, trimmed by `scripts/excerpt.py` (aluminum's proposal scoring new designs, day 1564.5):

```
# 2026-12-24T03:18:26Z cpu_s=1847.3 rss_gb=4.46
    DefaultPredictionStrategy._exact_predictive_covar_inv_quad_form_root (gpytorch/models/exact_prediction_strategies.py:132)
    DefaultPredictionStrategy.exact_predictive_covar (gpytorch/models/exact_prediction_strategies.py:465)
    DefaultPredictionStrategy.exact_prediction (gpytorch/models/exact_prediction_strategies.py:368)
    ExactGP.__call__ (gpytorch/models/exact_gp.py:325)
    BatchedMultiOutputGPyTorchModel.posterior (botorch/models/gpytorch.py:585)
    Node._predict (twin/opt/gp.py:149)
    Node.predict (twin/opt/gp.py:142)
    Node.sample (twin/opt/gp.py:161)
    BOFN._samp (twin/opt/policies2.py:655)
    BOFN.utility_samples_al (twin/opt/policies2.py:679)
    Net3.utility_samples_al (twin/opt/net3.py:176)
    Net3._cands_new (twin/opt/net3.py:847)
    _Six._cands_new (twin/opt/net6.py:262)
    Net3._candidates (twin/opt/net3.py:369)
    _Six._candidates (twin/opt/net6.py:90)
    Net3.propose (twin/opt/net3.py:344)
            now: 37549
    SeedGate.propose (twin/round6b.py:801)
    Twin6.run_async (twin/round6.py:874)
            k: "flaime_al"
            step: 37549
    Twin.run (twin/campaign.py:1375)
    simulate (twin/bench6.py:490)
    run_one (twin/bench6.py:637)
    _safe (twin/bench6.py:652)
    _process_worker (concurrent/futures/process.py:254)
    BaseProcess.run (multiprocessing/process.py:108)
    BaseProcess._bootstrap (multiprocessing/process.py:320)
    _main (multiprocessing/spawn.py:135)
    spawn_main (multiprocessing/spawn.py:122)
    <module> (<string>:1)
```
