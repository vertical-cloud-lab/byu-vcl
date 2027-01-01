"""Run ci/msnt606.yml's own step scripts locally on a tiny grid: plan, one run job, collect; then a second dispatch
that resumes from the first one's artifact (its run step should find nothing left to do).

    python3 test_workflow_local.py JOB_NAME ["--budget 9000"] [SEEDS]
    # PR 606's session ran: python3 test_workflow_local.py saasbo_k0_s0-19 "--budget 9000" 1   (logs: ../../logs/workflow_test/)

Extracts each step's `run:` script from the YAML (needs PyYAML) and runs it with bash, with the workflow's env and
the session's venv (/tmp/msnt-venv) as `python`; the actions (checkout, setup-python, artifacts) are mimicked by
copying directories. Works on a copy of the msnt directory under /tmp/msnt-jobtest/vl (the workflow's restore step
writes into the checkout's results directory, which must not be the real one here). Paths are this session's."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REAL = Path("/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
WF = yaml.safe_load(open(REAL / "ci/msnt606.yml"))
T = Path("/tmp/msnt-jobtest")
shutil.rmtree(T, ignore_errors=True)
VL = T / "vl"
MS = "out/twin6/checks/pilot606/msnt"
shutil.copytree(REAL / MS, VL / MS, ignore=shutil.ignore_patterns("logs", "__pycache__", "analysis"))
env0 = dict(os.environ)
env0.update({k: str(v) for k, v in WF["env"].items()})
env0["PATH"] = "/tmp/msnt-venv/bin:" + env0["PATH"]  # `python` is the venv's
env0["MSNT_EXTRA_ARGS"] = sys.argv[2] if len(sys.argv) > 2 else "--budget 9000"
job_name = sys.argv[1]
SEEDS = sys.argv[3] if len(sys.argv) > 3 else "0-1"


def step(job, name_start):
    for s in WF["jobs"][job]["steps"]:
        if s.get("name", "").startswith(name_start):
            return s
    raise KeyError(name_start)


def run(script, env, label, rt):
    out = rt / f"{label}.out"
    env = dict(env)
    env["RUNNER_TEMP"] = str(rt)
    env["GITHUB_RUN_ID"], env["GITHUB_RUN_ATTEMPT"] = rt.name, "1"
    env["GITHUB_OUTPUT"] = str(rt / f"{label}.ghout")
    env["GITHUB_STEP_SUMMARY"] = str(rt / f"{label}.summary")
    r = subprocess.run(["bash", "-e", "-c", script], cwd=VL, env=env, capture_output=True, text=True)
    out.write_text(r.stdout + "\n--- stderr ---\n" + r.stderr)
    print(f"== {rt.name} {label}: exit {r.returncode}")
    print(r.stdout[-1500:])
    if r.returncode:
        print(r.stderr[-3000:])
    return r


def dispatch(rt, previous=None):
    rt.mkdir(parents=True)
    env = dict(env0, METHODS="", KAPPAS="0", SEEDS=SEEDS, ONLY=job_name)
    run(step("plan", "The jobs")["run"], env, "plan", rt)
    print("plan output:", (rt / "plan.ghout").read_text().strip())
    env = dict(env0, JOB=job_name, SEEDS_IN=SEEDS)
    if previous is not None:  # what actions/download-artifact puts in RUNNER_TEMP/previous
        shutil.copytree(previous, rt / "previous" / f"msnt606-{job_name}")
        run(step("run", "Put the restored runs")["run"], env, "restore", rt)
    run(step("run", "The runs")["run"], env, "run", rt)
    print("run output:", (rt / "run.ghout").read_text().strip())
    art = rt / "art" / job_name
    print("artifact files:", sorted(str(p.relative_to(art)) for p in art.rglob("*") if p.is_file()))
    shutil.copytree(art, rt / "jobs" / f"msnt606-{job_name}")  # what the collect job's download step lays out
    run(step("collect", "Gather every finished run")["run"], dict(env0), "collect", rt)
    print((rt / "collected" / "analysis.txt").read_text()[-600:])
    st = json.loads((rt / "collected" / "status.json").read_text())
    print("status: done", sum(1 for v in st.values() if v["status"] == "done"), "of", len(st))
    print("collected files:", sorted(str(p.relative_to(rt / "collected")) for p in (rt / "collected").rglob("*") if p.is_file()))
    return art


art1 = dispatch(T / "d1")
dispatch(T / "d2", previous=art1)
