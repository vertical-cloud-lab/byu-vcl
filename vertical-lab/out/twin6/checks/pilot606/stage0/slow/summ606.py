"""Stage 0, slow day 359: the measurements in one file, and the estimates for days 359 to 365.

    python out/twin6/checks/pilot606/stage0/slow/summ606.py ART_DIR

Reads the stuck run's artifacts (``ART_DIR``: status, decision log) and this folder's outputs (``bursts606.json``,
``fw_calls.jsonl``, ``replay_*.json``, ``check606.json``, ``pinmm606.json``, ``admit606.json``, ``log_cands606.txt``,
``prof_base_pyspy.txt``) and writes ``slow606.json``: what was measured (``measured``) and what is estimated from it
(``estimated``, with the arithmetic spelled out). Everything is simulated.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = Path(sys.argv[1])


def J(n):
    p = HERE / n
    return json.loads(p.read_text()) if p.exists() else None


def L(n):
    p = HERE / n
    return [json.loads(x) for x in p.open()] if p.exists() else []


status = json.loads((ART / "vertical_gpbo7_cal_s6.status.json").read_text())
recs = [json.loads(x) for x in (ART / "logs_vertical_gpbo7_cal_s6" / "flaime_al_gpbo7_cal_s6" /
                                "decisions.jsonl").open()]
d359 = [dict(record=i, idx=r["idx"], hour=round((r["day"] - 359) * 24, 2), pending=r["pending"],
             wall_s=round(r["wall_s"], 1)) for i, r in enumerate(recs) if r["day"] >= 359]
att2 = [r for r in d359 if r["record"] >= 260]                  # the last job's five (records 260-264)
att1 = [r for r in d359 if r["record"] < 260]
bursts = J("bursts606.json")

# ------------------------------------------------------------------ the forward run (fast606, from the checkpoint)
calls = L("fw_calls.jsonl")
full = [c for c in calls if c.get("what") == "full search"]
fw = dict(calls=[dict(hour=c["hour"], what=c.get("what"), cpu_s=c.get("cpu_s"),
                      cpu_s_without_checks=c.get("cpu_s_without_checks"),
                      pending=(c.get("decision") or {}).get("pending"), lab=c.get("st_delta"), wip=c.get("wip"),
                      powders=[x.get("status") for x in c.get("submitted", []) if x.get("kind") == "powder"])
                 for c in calls],
          full_searches=len(full),
          search_cpu_s_without_checks=[c.get("cpu_s_without_checks") for c in full],
          search_cpu_s_with_checks=[c.get("cpu_s") for c in full])
cut_cpu = [x for x in fw["search_cpu_s_without_checks"] if x]
fw["mean_search_cpu_s_without_checks"] = round(sum(cut_cpu) / len(cut_cpu), 1) if cut_cpu else None

# ------------------------------------------------------------------ one acquisition both ways (cands606)
cands = {}
txt = (HERE / "log_cands606.txt").read_text() if (HERE / "log_cands606.txt").exists() else ""
for key, pat in dict(botorch_s_per_design=r"16 designs, 8 a call: [\d.]+ s cpu \(([\d.]+) s a design\)",
                     rows_s_per_design_8=r"again: [\d.]+ s cpu \(([\d.]+) s a design\)",
                     rows_s_per_design_64=r"at 64 a call: [\d.]+ s \(([\d.]+) s a design\)",
                     rows_vs_botorch_max_abs=r"rows \(8 a call\) vs BoTorch: max \|diff\| ([\d.e+-]+)",
                     rows_vs_botorch_max_rel=r"max relative ([\d.e+-]+)",
                     rows_8_vs_64_max_abs=r"rows 8 vs 64 a call: bit-identical \w+, max \|diff\| ([\d.e+-]+)",
                     build_cpu_s=r"Acq with pruning\) cpu ([\d.]+) s").items():
    m = re.search(pat, txt)
    cands[key] = float(m.group(1)) if m else None
cands["botorch_chunks_bit_identical"] = "bit-identical to 8 a call: True" in txt
cands["same_order"] = "same order of the 16 designs both ways: True" in txt
if cands.get("botorch_s_per_design") and cands.get("rows_s_per_design_64"):
    cands["speedup_per_design"] = round(cands["botorch_s_per_design"] / cands["rows_s_per_design_64"], 1)

# ------------------------------------------------------------------ the baseline profile (py-spy, partial decision)
spy = {}
ptxt = (HERE / "prof_base_pyspy.txt").read_text() if (HERE / "prof_base_pyspy.txt").exists() else ""
for name, key in [("run_ga", "genetic search"), ("qLogNoisyExpectedImprovement._get_samples_and_objectives",
                                                 "qLogNEI samples and objectives"),
                  ("ModelListGPyTorchModel.posterior", "joint posterior, all models"),
                  ("AbstractFullyBayesianSingleTaskGP.posterior", "joint posterior, fully Bayesian porosity model"),
                  ("DefaultPredictionStrategy.exact_predictive_covar", "predictive covariance (GPyTorch)"),
                  ("DefaultPredictionStrategy._exact_predictive_covar_inv_quad_form_root",
                   "K(X_full, X_train) S product"),
                  ("Kernel.__call__", "kernel evaluations"), ("sample_cached_cholesky", "cached-Cholesky sampling")]:
    m = re.search(r"^\s*\d+\s+[\d.]+\s+([\d.]+)%\s+" + re.escape(name) + r" \(", ptxt, re.M)
    spy[key] = float(m.group(1)) if m else None
m = re.search(r"samples (\d+) at ([\d.]+) Hz", ptxt)
spy_meta = dict(samples=int(m.group(1)), rate_hz=float(m.group(2))) if m else None

# ------------------------------------------------------------------ the replays (prof606) and the checks
replays = {p.stem: json.loads(p.read_text()) for p in sorted(HERE.glob("replay_snap*.json"))}
rep = {k: dict(snap=v["snap"], cuts=v["cuts"], prof=v["prof"], cpu_s=v["cpu_s"], process_cpu_s=v["process_cpu_s"],
               acq_init_s=[x["cpu_s"] for x in v["timing"]["acq_init"]], prune_s=v["timing"]["prune"],
               optimize_s=[x["cpu_s"] for x in v["timing"]["optimize"]],
               acq_evals=v["timing"]["acq_call_n"], acq_s=v["timing"]["acq_call_s"],
               update_s=v["timing"]["update_s"], made_s=v["timing"]["made_s"], mem=v["mem"], fast606=v["fast606"])
       for k, v in replays.items()}
check = J("check606.json")
pin = J("pinmm606.json")
admit = J("admit606.json")

# ------------------------------------------------------------------ estimates
est = {}
base_s = [r["wall_s"] for r in att2]
est["baseline_search_s_pilot_runner"] = dict(
    mean=round(sum(base_s) / len(base_s)), low=round(min(r["wall_s"] for r in att1)), high=round(max(base_s)),
    note="the stuck run's own day-359 searches without cuts (its CPU and its late pin: no MKL_CBWR); "
         "a search's wall time there equals its CPU time (job cpu 8200 s of 8205 s wall)")
if rep.get("replay_snap1") and cands.get("botorch_s_per_design"):
    r1 = rep["replay_snap1"]
    n_eval = r1["acq_evals"]
    other = r1["cpu_s"] - r1["acq_s"]
    est["baseline_search_cpu_s_here"] = dict(
        value=round(n_eval * cands["botorch_s_per_design"] + other),
        formula=f"{n_eval} acquisition evaluations x {cands['botorch_s_per_design']} s (BoTorch's path, measured on "
                f"16 designs) + {other:.0f} s of the rest of the decision (measured with the cuts, which leave it as "
                f"it is)")
    est["cut_search_cpu_s_here"] = dict(value=fw["mean_search_cpu_s_without_checks"] or r1["cpu_s"],
                                        note="measured, this machine (AMD EPYC 7763, the portable pin in effect)")
    est["speedup_per_decision_here"] = round(est["baseline_search_cpu_s_here"]["value"] /
                                             est["cut_search_cpu_s_here"]["value"], 1)
# searches left: day 359 and days 360-364
if admit:
    days = {int(k): v for k, v in admit["days"].items()}
    n359 = days.get(359, {}).get("full")
    n_rest = sum(v["full"] for d, v in days.items() if 360 <= d <= 364)
    src = "stand-in run (admit606.py)"
else:
    n359, n_rest, src = None, None, None
mean_day = bursts["summary"]["mean_searches_per_day"]
est["searches_left"] = dict(day359=n359, days360_364=n_rest, source=src,
                            history_mean_per_day=mean_day, history_days360_364=round(5 * mean_day, 1))
if n359 is not None:
    n_tot = n359 + n_rest
    b = est["baseline_search_s_pilot_runner"]
    cut = est["cut_search_cpu_s_here"]["value"]
    est["cpu_hours_359_365"] = dict(
        searches=n_tot,
        without_cuts=dict(mean=round(n_tot * b["mean"] / 3600, 1), low=round(n_tot * b["low"] / 3600, 1),
                          high=round(n_tot * b["high"] / 3600, 1),
                          formula=f"{n_tot} searches x {b['low']}-{b['high']} s (mean {b['mean']} s), the pilot's runners"),
        with_cuts=dict(value=round(n_tot * cut / 3600, 2), formula=f"{n_tot} searches x {cut} s (this machine)"),
        engine_and_saves_h=0.1)
    timeout_h, save_h = 335 / 60.0, 0.05
    stop_h = round(timeout_h - b["high"] / 3600 - save_h, 1)   # the last search must end before the step's timeout
    tot_mean = n_tot * b["mean"] / 3600 + 0.1
    tot_high = n_tot * b["high"] / 3600 + 0.1
    est["jobs"] = dict(
        step_timeout_h=round(timeout_h, 2), safe_hours=stop_h,
        without_cuts_with_inday_saves=dict(mean=int(-(-tot_mean // stop_h)), high=int(-(-tot_high // stop_h)),
                                           formula=f"ceil(({n_tot} searches x {b['mean']} s, or {b['high']} s) / "
                                                   f"{stop_h} h a job): a job with hours={stop_h} does at least "
                                                   f"{stop_h} h of searches and its last ends before the timeout"),
        without_cuts_without_inday_saves="never: day 359 alone needs %.1f h (%d searches x %d s)" % (
            n359 * b["mean"] / 3600, n359, b["mean"]),
        with_cuts=1,
        note="a job stops at the first hour's step after its hours and then saves, so it runs up to one search past "
             "them; with hours=5.0 the step's timeout (335 min) leaves 35 min, less than one uncut search at day 359")
out = dict(
    about="PR 606 stage 0: why vertical_gpbo7_cal_s6 can't get past day 359, and fast606's cuts. Everything is "
          "simulated.",
    measured=dict(stuck_run=dict(last_segment=status["segments"][-1], day359_searches=d359,
                                 burst_days=bursts["burst_days"], summary_days_300_359=bursts["summary"]),
                  forward_run_with_cuts=fw, one_acquisition_both_ways=cands,
                  baseline_profile_pyspy_share_pct=dict(spy, meta=spy_meta), replays=rep, checks=check,
                  pin_gflops=pin, standin_admissions=admit),
    estimated=est)
(HERE / "slow606.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(est, indent=1, default=str))
