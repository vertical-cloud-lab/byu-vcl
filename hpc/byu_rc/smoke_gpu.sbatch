#!/bin/bash
# Smoke test, GPU half: one job on one GPU (GPUS, default l40s:1) that runs
#   1. nvidia-smi: the GPU, its memory and the driver;
#   2. torch_check.py in the vcl-gpu environment: a short PyTorch CUDA check;
#   3. blender_smoke.py in headless Blender: one frame of a small scene in Cycles on the GPU (OptiX, else CUDA);
#   4. a look at the graphics stack that Unreal (Vulkan) and Blender's EEVEE (EGL) need with no display: NVIDIA's
#      Vulkan ICD and EGL library. Cycles needs neither, so step 3 can pass where Unreal would not start.
# Results go to $SMOKE_DIR: gpu.json, torch.json, blender.json, blender_frame.png and graphics.json. Every step runs
# even if one before it failed, and the job fails if any did. orc.sh smoke submits it.

#SBATCH --job-name=vcl-smoke-gpu
#SBATCH --time=00:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --gpus=l40s:1
#SBATCH --output=logs/%x_%j.out

set -o pipefail
: "${SMOKE_DIR:?orc.sh smoke sets SMOKE_DIR}" "${ORC_HERE:?}" "${BLENDER:?}"
fail=0
echo "job $SLURM_JOB_ID on $(hostname)"

echo "== 1. nvidia-smi"
nvidia-smi || fail=1
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1 >"$SMOKE_DIR/nvidia_smi.csv" || fail=1
python3 - "$SMOKE_DIR" <<'PY'
import json, os, socket, sys
from pathlib import Path

d = Path(sys.argv[1])
f = d / "nvidia_smi.csv"
parts = [p.strip() for p in (f.read_text().strip() if f.exists() else "").split(",")] + ["", "", ""]
rec = dict(node=socket.gethostname().split(".")[0], gpu=f"{parts[0]} ({parts[1]})" if parts[0] else None,
           driver=parts[2] or None, partition=os.environ.get("SLURM_JOB_PARTITION"),
           qos=os.environ.get("SLURM_JOB_QOS"))
(d / "gpu.json").write_text(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
PY

echo "== 2. PyTorch"
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
if conda activate "${GPU_ENV:-vcl-gpu}"; then
    python "$ORC_HERE/torch_check.py" "$SMOKE_DIR/torch.json" || fail=1
    conda deactivate
else
    echo "no environment ${GPU_ENV:-vcl-gpu}: bash orc.sh setup smoke"
    fail=1
fi

echo "== 3. Blender"
"$BLENDER" -b --factory-startup -noaudio --python-exit-code 1 --python "$ORC_HERE/blender_smoke.py" -- "$SMOKE_DIR" \
    || fail=1

echo "== 4. Vulkan and EGL"
python3 - "$SMOKE_DIR/graphics.json" <<'PY'
import glob, json, shutil, subprocess, sys

icds = [p for d in ("/usr/share/vulkan/icd.d", "/etc/vulkan/icd.d") for p in sorted(glob.glob(d + "/*.json"))]
nv = [p for p in icds if "nvidia" in p.lower()]
ldconfig = shutil.which("ldconfig") or "/sbin/ldconfig"
ld = subprocess.run([ldconfig, "-p"], capture_output=True, text=True).stdout
rec = dict(nvidia_vulkan_icd=", ".join(nv) or None, other_vulkan_icds=[p for p in icds if p not in nv],
           libvulkan="libvulkan.so.1" in ld, nvidia_egl="libEGL_nvidia.so" in ld, nvidia_glx="libGLX_nvidia.so" in ld,
           vulkaninfo=None)
vi = shutil.which("vulkaninfo")
if vi:
    try:
        p = subprocess.run([vi, "--summary"], capture_output=True, text=True, timeout=60)
        names = [l.split("=", 1)[1].strip() for l in p.stdout.splitlines() if "deviceName" in l]
        rec["vulkaninfo"] = ", ".join(names) or f"exit {p.returncode}, no devices"
    except Exception as exc:
        rec["vulkaninfo"] = f"{type(exc).__name__}"
open(sys.argv[1], "w").write(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
PY

echo "smoke GPU job: $([ "$fail" -eq 0 ] && echo all steps passed || echo a step failed)"
exit "$fail"
