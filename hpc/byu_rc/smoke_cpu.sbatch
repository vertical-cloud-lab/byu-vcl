#!/bin/bash
# Smoke test, CPU half: a job array of 4 small tasks. Each reports its node, CPU model and CPU count and times a
# fixed amount of arithmetic, into $SMOKE_DIR/cpu_task_<i>.json. orc.sh smoke submits it (with --qos=test unless
# QOS_SMOKE says otherwise) together with smoke_gpu.sbatch.

#SBATCH --job-name=vcl-smoke-cpu
#SBATCH --array=0-3
#SBATCH --time=00:10:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --output=logs/%x_%A_%a.out

set -eo pipefail
: "${SMOKE_DIR:?orc.sh smoke sets SMOKE_DIR}"
echo "array task $SLURM_ARRAY_TASK_ID of job $SLURM_ARRAY_JOB_ID on $(hostname)"

python3 - "$SMOKE_DIR/cpu_task_$SLURM_ARRAY_TASK_ID.json" <<'PY'
import json, os, platform, socket, sys, time

cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
t = time.time()
s = 0
for i in range(5_000_000):      # the same work in every task, so the seconds compare nodes
    s += i * i % 7
rec = dict(task=int(os.environ["SLURM_ARRAY_TASK_ID"]), job=os.environ.get("SLURM_ARRAY_JOB_ID"),
           node=socket.gethostname().split(".")[0], cpu=cpu, cpus=len(os.sched_getaffinity(0)),
           slurm_cpus=os.environ.get("SLURM_CPUS_ON_NODE"), partition=os.environ.get("SLURM_JOB_PARTITION"),
           qos=os.environ.get("SLURM_JOB_QOS"),
           python=platform.python_version(), checksum=s, seconds=round(time.time() - t, 2))
open(sys.argv[1], "w").write(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
PY
