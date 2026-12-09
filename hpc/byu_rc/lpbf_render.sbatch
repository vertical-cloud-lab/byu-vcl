#!/bin/bash
# The LPBF videos (PR 488, issue 444) rendered in Unreal Engine on one ORC GPU. First run 2026-12-06: video2_install
# built, rendered (0.123 s a frame) and encoded on an L40S, headless (README, section 3). It runs the GPU computer's
# half of lpbf-videos/unreal from PR 488's branch (box/chain.sh: build, render and encode, scene after scene, in two
# lanes), set up without root by orc.sh setup lpbf. What it needs:
#   - a GPU that Unreal can render on through Vulkan with no display: NVIDIA's Vulkan ICD on the node and a card with
#     graphics hardware. The L40S is (48 GB, with RT cores); the A100, H100, H200 and B200 are compute cards without
#     RT cores, so stay on GPUS=l40s:1.
#   - Unreal Engine 5.8.4 for Linux in $LPBF_WORK/ue/UnrealEngine (a 37 GiB zip, 72 GB and about 300,000 files
#     unpacked), or else its lasting copy in the group directory (UE_KEEP, orc.sh keep lpbf), used in place. Only
#     with neither does it take Epic's pre-signed link, handed over encrypted (orc.sh handoff, setup lpbf, unpack lpbf);
#   - the eleven bundles (setup lpbf fetches them), ffmpeg with libx264 (FFMPEG_MODULE), and room for the frames
#     (29,953 PNGs at 1080p for all eleven, about 2.5 MB each).
# With no scenes named, the lanes of PR 488's README: lane a builds video 1's seven chapters and joins them, then
# 4b and video 3; lane b 4a and video 2. That took about 1 h to 1 h 55 min on an RTX PRO 6000; the L40S rendered
# video 2 alone faster (0.123 s a frame against 0.14 to 0.2), and TIME defaults to 4 h. chain.sh detaches its
# steps, so this script stays until no process of this job is a chain, an editor or an encode (Slurm ends whatever is
# left when the script ends).
#   orc.sh submit lpbf                         the two lanes, less the scenes whose video is already in out/
#   REDO=1 orc.sh submit lpbf                  the two lanes, every scene
#   orc.sh submit lpbf video2_install          one scene, in lane a, whether or not its video is there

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
# grep -c, not -q: under pipefail, -q's early exit kills ffmpeg with SIGPIPE, and the check failed on 2026-12-09
# although the module had libx264 (the encodes worked)
ffmpeg -hide_banner -encoders 2>/dev/null | grep -c libx264 > /dev/null \
    || echo "no ffmpeg with libx264 (FFMPEG_MODULE=${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}): encode.sh will fail"
# The engine: ~/vcl_hpc/lpbf_work/ue/UnrealEngine, else the lasting copy in the group directory, used in place
# (UE_KEEP, made by orc.sh keep lpbf; README, section 3)
if [ -z "${LPBF_UE:-}" ] && [ ! -x "$LPBF_WORK/ue/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd" ] &&
    [ -x "${UE_KEEP:-/nonexistent}/UnrealEngine/Engine/Binaries/Linux/UnrealEditor-Cmd" ]; then
    export LPBF_UE="$UE_KEEP/UnrealEngine"
    echo "engine: the kept copy in the group directory, in place"
fi
# which engine; points the project at it. The kept copy's path first: it is under $HOME, so scrubbing $HOME first left
# it unmatched
bash "$B/engine.sh" | sed -e "s#${UE_KEEP:-/nonexistent}#<kept copy>#g" -e "s#$HOME#~#g"

# With no scenes named, a scene whose video is already in out/ is left out (REDO=1 renders it again), so that
# submit lpbf finishes whatever is left, as submit twin does: chain.sh renders everything it is given, and stops a
# lane at its first failure. Scenes named on the command line are always rendered.
OUTDIR="$LPBF_WORK/lpbf/out"
left() {
    local s
    for s in "$@"; do
        if [ -z "${REDO:-}" ] && [ -s "$OUTDIR/$s.mp4" ]; then
            echo "skipping $s: out/$s.mp4 is there (REDO=1 renders it again)" >&2
        else
            printf '%s ' "$s"
        fi
    done
}
if [ "$#" -gt 0 ]; then
    bash "$B/chain.sh" --matkeys --look "$LOOK" "$@"
else
    V1="$(left video1_intro video1_kit video1_chamber video1_parts video1_module video1_process video1_tray)"
    A2="$(left video4b_print video3_robots)"
    LB="$(left video4a_powder video2_install)"
    # Each chain detaches at once; the pause lets the first take lane a's lock before the second looks for it.
    # shellcheck disable=SC2086  # the scene lists are meant to split
    if [ -n "$V1" ] || [ -n "${REDO:-}" ] || [ ! -s "$OUTDIR/video1_build.mp4" ]; then
        bash "$B/chain.sh" --matkeys --look "$LOOK" --join1 $V1
        sleep 5
    fi
    # shellcheck disable=SC2086
    if [ -n "$A2" ]; then bash "$B/chain.sh" --matkeys --look "$LOOK" $A2; sleep 5; fi
    # shellcheck disable=SC2086
    if [ -n "$LB" ]; then bash "$B/chain.sh" --lane b --matkeys --look "$LOOK" $LB; fi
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
