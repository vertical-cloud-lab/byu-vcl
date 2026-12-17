#!/bin/bash
# The Dec 18 video's lab picture in Unreal Engine 5.8.4 on one ORC L40S (issue 577), with PR 488's LPBF pipeline
# (lpbf/: box/build.sh, render.sh and encode.sh, ue/build_scene.py; set up and run as hpc/byu_rc/lpbf_render.sbatch
# runs them). The bundle is record_dec18.py's record of the hosted animatic, cooked by lpbf/cook.py.
#
#   MODE=build   build the level and Level Sequence once, with one render queue per part (_s1 .. _s5, LPBF_QUEUES)
#                and a stills queue (_stills, frames STILLS), render and encode the stills, and keep the Unreal user
#                folder it leaves (compiled shaders) for the render jobs
#   MODE=render  render and encode the parts named in TAGS (e.g. "_s1 _s2") from that build, in a copy of the
#                project of its own, so that render jobs can run side by side on different nodes
#   MODE=relight keep the built level and keys, redo the light, the materials' look values and the queues with
#                look_dec18.json as it is now (box/build.sh --relight), the part queues named PFX1 .. PFX5 (e.g.
#                PFX=_v2s: _v2s1 .. _v2s5, so a second pass never overwrites the first's frames), and render the
#                stills again as _stills<PFX>
#
#   sbatch --export=ALL,W=<work dir>,MODE=build,STILLS=150:720:1800:3000:3750 render_dec18.sbatch
#   (frames separated by colons: sbatch's --export splits on commas)
#   sbatch --export=ALL,W=<work dir>,MODE=render,TAGS="_s4" render_dec18.sbatch
#
# W holds work/ (LPBF_WORK: lpbf/byu-vcl/lpbf-videos/unreal, lpbf/project, lpbf/bundles/dec18, frames, out, logs),
# epic_config.tar (the account's ~/.config/Epic, which holds the engine's compiled shaders) and logs/.
# HOME is moved to the node's own disk for the job, with that folder unpacked into it: on 2026-12-17 the ORC home
# was at its file quota (2,000,230 of 2,000,000 files), so Unreal could not have made a file under ~/.config there.

#SBATCH --job-name=vlab577
#SBATCH --time=02:30:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --gpus=l40s:1

set -eo pipefail
: "${W:?W, the work dir}"
MODE="${MODE:-build}"
STILLS="${STILLS//:/,}"
UE_KEEP_ABS="${UE_KEEP_ABS:-/grphome/grp_vertical_cloud_lab/unreal/5.8.4}"
export LPBF_WORK="$W/work"
U="$LPBF_WORK/lpbf/byu-vcl/lpbf-videos/unreal"
B="$U/box"
LOOK="$U/look_dec18.json"
NAME=dec18
T0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "job $SLURM_JOB_ID ($MODE ${TAGS:-}) on $(hostname) from $(date -u +%T) UTC, partition $SLURM_JOB_PARTITION, QOS $SLURM_JOB_QOS"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
ICD="$(ls /usr/share/vulkan/icd.d/nvidia_icd*.json /etc/vulkan/icd.d/nvidia_icd*.json 2>/dev/null | head -1 || true)"
[ -n "$ICD" ] || { echo "no NVIDIA Vulkan ICD on $(hostname)"; exit 1; }
export VK_ICD_FILENAMES="$ICD" VK_DRIVER_FILES="$ICD"
unset DISPLAY WAYLAND_DISPLAY
LOCAL="${TMPDIR:-/tmp}/vlab577-$SLURM_JOB_ID"
mkdir -p "$LOCAL/home" "$LOCAL/xdg" && chmod 700 "$LOCAL/xdg"
export XDG_RUNTIME_DIR="$LOCAL/xdg"
ulimit -c 0
ulimit -n "$(ulimit -Hn)" 2>/dev/null || true
module load "${FFMPEG_MODULE:-ffmpeg/7.0.1-3nxkwho}" 2>/dev/null || true
export LPBF_UE="$UE_KEEP_ABS/UnrealEngine"
# the account's Unreal user folder on the node's disk (see above); the build's copy, once there is one
EPIC="$W/epic_config.tar"
[ -s "$W/epic_config_built.tar" ] && [ "$MODE" != build ] && EPIC="$W/epic_config_built.tar"
tar -xf "$EPIC" -C "$LOCAL/home" && echo "user folder: $(basename "$EPIC") unpacked on the node"
export HOME="$LOCAL/home"
bash "$B/engine.sh" | sed -e "s#$UE_KEEP_ABS#<kept copy>#g" -e "s#$W#<work>#g"

RUN="$LPBF_WORK/lpbf/run"
TIMING="$W/timing.tsv"
stamp() { date -u +%H:%M:%S; }
wait_step() {  # STEP: until run/STEP.exit exists, as box/chain.sh waits; returns the step's exit code
    local f="$RUN/$1.exit"
    while [ ! -f "$f" ]; do
        if [ -f "$RUN/$1.pid" ] && ! kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null && [ ! -f "$f" ]; then
            sleep 5; [ -f "$f" ] || { echo "[$(stamp)] $1 gone without an exit code"; return 99; }
        fi
        sleep 15
    done
    return "$(cat "$f")"
}
step() {  # NAME TAG START RC
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$SLURM_JOB_ID" "$(hostname)" "$1" "$2" "$3" "$(date +%s)" "$4" >> "$TIMING"
}

if [ "$MODE" = build ] || [ "$MODE" = relight ]; then
    export LPBF_MATERIAL_KEYS=1
    P_="${PFX:-_s}"
    export LPBF_QUEUES="{\"${P_}1\":\"0:300\",\"${P_}2\":\"300:1350\",\"${P_}3\":\"1350:2100\",\"${P_}4\":\"2100:3450\",\"${P_}5\":\"3450:4050\"}"
    ST=_stills; RL=()
    if [ "$MODE" = relight ]; then ST="_stills${P_}"; RL=(--relight); fi
    t=$(date +%s); echo "[$(stamp)] $MODE $NAME (stills ${STILLS:-none}, queues $LPBF_QUEUES)"
    bash "$B/build.sh" "$NAME" "${RL[@]}" --look "$LOOK" --tag "$ST" --stills "${STILLS:-150}"
    set +e; wait_step "build_${NAME}$ST"; rc=$?; set -e
    step "$MODE" "$ST" "$t" "$rc"
    python3 -c "import json,sys; r=json.load(open(sys.argv[1])); print('build ok:', r.get('ok'), 'stage', r.get('stage'), 'seconds', r.get('seconds'), 'objects', r.get('objects'), 'light_keys', r.get('light_keys'), 'extra queues', sorted(r.get('extra_queues') or {})); [print('fallback:', x[:200]) for x in r.get('fallbacks', [])[:20]]" \
        "$LPBF_WORK/lpbf/bundles/$NAME/build_result$ST.json" || true
    t=$(date +%s); echo "[$(stamp)] render stills $ST"
    bash "$B/render.sh" "$NAME" --tag "$ST"
    set +e; wait_step "render_${NAME}$ST"; rc=$?; set -e
    step render "$ST" "$t" "$rc"
    bash "$B/encode.sh" "$NAME" --tag "$ST" --stills || true
    # keep the user folder this build leaves (its compiled shaders) for the render jobs
    tar -cf "$W/epic_config_built.tar.tmp" -C "$LOCAL/home" . && mv -f "$W/epic_config_built.tar.tmp" "$W/epic_config_built.tar"
else
    for TAG in ${TAGS:?TAGS, e.g. "_s1 _s2"}; do
        # a copy of the built project for this job, so render jobs on other nodes never share one project's Saved/
        P="$LPBF_WORK/lpbf/project_job$SLURM_JOB_ID"
        if [ ! -d "$P" ]; then
            t=$(date +%s)
            mkdir -p "$P" && cp -a "$LPBF_WORK/lpbf/project/Lpbf.uproject" "$LPBF_WORK/lpbf/project/Config" "$LPBF_WORK/lpbf/project/Content" "$P/"
            [ -d "$LPBF_WORK/lpbf/project/DerivedDataCache" ] && cp -a "$LPBF_WORK/lpbf/project/DerivedDataCache" "$P/" || true
            step copy "$TAG" "$t" 0
        fi
        export LPBF_PROJ="$P"
        t=$(date +%s); echo "[$(stamp)] render $NAME$TAG"
        bash "$B/render.sh" "$NAME" --tag "$TAG"
        set +e; wait_step "render_$NAME$TAG"; rc=$?; set -e
        step render "$TAG" "$t" "$rc"
        echo "[$(stamp)] render $NAME$TAG exit $rc, $(find "$LPBF_WORK/lpbf/frames/$NAME$TAG" -name '*.png' | wc -l) frames"
        t=$(date +%s)
        set +e; bash "$B/encode.sh" "$NAME" --tag "$TAG"; rc=$?; set -e
        step encode "$TAG" "$t" "$rc"
    done
fi

# PROVENANCE.json for this job: what ran, where, from what, and every output with its size and sha256
python3 - "$W" "$SLURM_JOB_ID" "$MODE" "${TAGS:-${ST:-_stills}}" "$T0" <<'PY'
import hashlib, json, os, platform, subprocess, sys, time
w, job, mode, tags, t0 = sys.argv[1:6]
lp = os.path.join(w, "work", "lpbf")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()
def entry(p):
    return dict(path=os.path.relpath(p, w), bytes=os.path.getsize(p), sha256=sha(p))
ins = [os.path.join(lp, "bundles", "dec18", f) for f in ("scene.json", "anim.bin", "meshes.glb")]
ins += [os.path.join(lp, "byu-vcl", "lpbf-videos", "unreal", f) for f in ("look_dec18.json", "ue/build_scene.py", "cook.py")]
outs = []
for tag in tags.split():
    for p in (os.path.join(lp, "out", "dec18%s.mp4" % tag),):
        if os.path.exists(p):
            outs.append(entry(p))
    st = os.path.join(lp, "out", "stills")
    if tag.startswith("_stills") and os.path.isdir(st):
        outs += [entry(os.path.join(st, f)) for f in sorted(os.listdir(st)) if f.startswith("dec18%s_" % tag)]
    fr = os.path.join(lp, "frames", "dec18%s" % tag)
    n = len([f for f in os.listdir(fr) if f.endswith(".png")]) if os.path.isdir(fr) else 0
    outs.append(dict(path=os.path.relpath(fr, w), png_frames=n))
gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
rec = dict(job_id=job, mode=mode, tags=tags, node=platform.node(), partition=os.environ.get("SLURM_JOB_PARTITION"),
           qos=os.environ.get("SLURM_JOB_QOS"), gpu=gpu, utc_start=t0, utc_end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           commit=open(os.path.join(w, "commit")).read().strip() if os.path.exists(os.path.join(w, "commit")) else None,
           engine="Unreal Engine 5.8.4 (the lab's kept copy, MANIFEST.txt in the group directory)",
           command="sbatch render_dec18.sbatch MODE=%s TAGS=%s" % (mode, tags),
           inputs=[entry(p) for p in ins if os.path.exists(p)], outputs=outs)
os.makedirs(os.path.join(w, "provenance"), exist_ok=True)
json.dump(rec, open(os.path.join(w, "provenance", "PROVENANCE_%s.json" % job), "w"), indent=1)
print("provenance: %d inputs, %d outputs" % (len(rec["inputs"]), len(outs)))
PY
rm -rf "$LOCAL"
echo "job $SLURM_JOB_ID done at $(date -u +%T) UTC"
