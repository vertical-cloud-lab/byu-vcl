#!/bin/bash
# The LPBF videos (PR 488, issue 444) rendered in Unreal Engine on one ORC GPU. A DRAFT: not run anywhere yet. It
# runs the GPU computer's half of lpbf-videos/unreal from PR 488's branch (box/chain.sh: build, render and encode,
# scene after scene, in two lanes), set up without root by orc.sh setup lpbf. What it needs:
#   - a GPU that Unreal can render on through Vulkan with no display: NVIDIA's Vulkan ICD on the node (the smoke
#     test's graphics.json says whether it is there) and a card with graphics hardware. The L40S is (48 GB, with
#     RT cores); the A100, H100, H200 and B200 are compute cards without RT cores, so stay on GPUS=l40s:1.
#   - Unreal Engine 5.8.4 for Linux in $LPBF_WORK/ue/UnrealEngine (a 37 GiB zip, 72 GB and about 300,000 files
#     unpacked), from Epic's pre-signed download link (orc.sh setup lpbf; unpack in a CPU job);
#   - the eleven bundles, fetched on a login node with box/fetch.sh (their public URLs are in lpbf-videos/README.md);
#   - ffmpeg on the PATH for encode.sh, and zstd for fetch.sh;
#   - room for the engine, its shader cache, and the frames (29,953 PNGs at 1080p, roughly 100 GB; point LPBF_WORK
#     somewhere under ~/nobackup/autodelete if home is short).
# With no scenes named, the lanes of PR 488's README: lane a builds video 1's seven chapters and joins them, then
# 4b and video 3; lane b 4a and video 2. That took about 1 h to 1 h 55 min on an RTX PRO 6000; an L40S is likely
# slower (unmeasured), so TIME defaults to 4 h. chain.sh detaches its steps, so this script stays until no process of
# this job is a chain, an editor or an encode (Slurm ends whatever is left when the script ends).
#   orc.sh submit lpbf                         the two lanes
#   orc.sh submit lpbf video2_install          one scene, in lane a

#SBATCH --job-name=lpbf-render
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --gpus=l40s:1
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
: "${LPBF_WORK:?orc.sh submit lpbf sets LPBF_WORK}"
export LPBF_WORK
U="$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal"
B="$U/box"
LOOK="$U/look.json"
echo "job $SLURM_JOB_ID on $(hostname) from $(date -u +%T) UTC, partition $SLURM_JOB_PARTITION, QOS $SLURM_JOB_QOS"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
ICD="$(ls /usr/share/vulkan/icd.d/nvidia_icd*.json /etc/vulkan/icd.d/nvidia_icd*.json 2>/dev/null | head -1 || true)"
if [ -z "$ICD" ]; then
    echo "no NVIDIA Vulkan ICD on $(hostname): Unreal can't render here (see the smoke test's graphics.json)"
    exit 1
fi
# Only NVIDIA's Vulkan driver: the nodes also have Mesa's llvmpipe (a CPU renderer), which vulkaninfo lists beside
# the L40S and which Unreal could otherwise fall back to without saying so.
export VK_ICD_FILENAMES="$ICD" VK_DRIVER_FILES="$ICD"
# No display: the login session's DISPLAY (if any) means nothing on a compute node, and -RenderOffscreen needs none.
# XDG_RUNTIME_DIR comes from the login session too, and /run/user/<uid> may not exist on the compute node (the smoke
# test's Blender couldn't make its PulseAudio folder there).
unset DISPLAY WAYLAND_DISPLAY
if [ ! -d "${XDG_RUNTIME_DIR:-/nonexistent}" ] || [ ! -w "$XDG_RUNTIME_DIR" ]; then
    export XDG_RUNTIME_DIR="${TMPDIR:-/tmp}/xdg-$SLURM_JOB_ID"
    mkdir -p "$XDG_RUNTIME_DIR" && chmod 700 "$XDG_RUNTIME_DIR"
fi
vulkaninfo --summary 2>/dev/null | grep -E "deviceName|driverInfo|apiVersion" | sed 's/^ */vulkan: /' | head -6 || true
# An editor that crashes would dump tens of GB of core into the project folder, in a home that is backed up; and the
# shader cache opens many files at once
ulimit -c 0
ulimit -n "$(ulimit -Hn)" 2>/dev/null || true
# ffmpeg with libx264 for encode.sh. ORC has two builds of ffmpeg 7.0.1, and the unversioned "module load ffmpeg"
# gives 7.0.1-pzg5pll, which has no libx264: the 2026-12-06 encode failed with "Unrecognized option 'preset'".
module load "${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}" 2>/dev/null || true
ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libx264 \
    || echo "no ffmpeg with libx264 (FFMPEG_MODULE=${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}): encode.sh will fail"
bash "$B/engine.sh"                     # which engine is in use; points the project at it

if [ "$#" -gt 0 ]; then
    bash "$B/chain.sh" --matkeys --look "$LOOK" "$@"
else
    bash "$B/chain.sh" --matkeys --look "$LOOK" --join1 \
        video1_intro video1_kit video1_chamber video1_parts video1_module video1_process video1_tray
    bash "$B/chain.sh" --matkeys --look "$LOOK" video4b_print video3_robots
    bash "$B/chain.sh" --lane b --matkeys --look "$LOOK" video4a_powder video2_install
fi

busy() {  # a chain, an editor or an encode of ours is still running
    pgrep -u "$USER" -f "UnrealEditor|$B/|ffmpeg" | grep -vx "$$" >/dev/null
}
sleep 120
while busy; do
    sleep 300
    bash "$B/status.sh" 2 | tail -n 15 || true
done
bash "$B/status.sh" 8 || true
ls -la "$LPBF_WORK/lpbf/out" 2>/dev/null || true
echo "job $SLURM_JOB_ID done at $(date -u +%T) UTC"
