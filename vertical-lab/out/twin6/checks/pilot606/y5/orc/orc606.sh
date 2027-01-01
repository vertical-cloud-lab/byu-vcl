#!/bin/bash
# PR 606, five years: the ORC package's entry point (y5/orc/README.md). Everything it runs is simulated.
# Runs on ORC's login node over a claude-orc session's connection (ssh orc 'bash -lc "..."') or by hand, except
# `import` and `fetch`, which run on a runner in this repo's checkout. Nothing here runs without Sterling's approval.
#
#   bash orc606.sh limits                         # read-only: QOS and partition time limits, node types, quota
#   bash orc606.sh setup COMMIT                   # worktree at COMMIT, the twin's env, the authors' pKGFN env
#   bash orc606.sh timing [1|2]                   # the timing test: 1 = kernels and day-365 states, 2 = segments, profiles
#   bash orc606.sh decide [CORES]                 # threads a method from the timing test, and the prune comparison's
#                                                 # verdict (writes Y5/threads.json; submit holds the fully Bayesian
#                                                 # runs until it is "1" or "0")
#   bash orc606.sh submit [FIT_MAX] [NAMES]       # the campaign's runs: FIT_MAX gate (default), 1000 or 0 (FIT_EXACT=
#                                                 # saasbo7 keeps saasbo7 exact beside 1000, if approx1 says so)
#   bash orc606.sh submit-pkgfn [EFFORT] [SEEDS] [KAPPAS]     # the authors' pKGFN at the MS&T level (reduced, 0-19, 0,0.5,1)
#   bash orc606.sh status                         # runs, links, held at the gate, queue, quota
#   bash orc606.sh pack                           # tarball of everything the runs made, home paths and user scrubbed
#   bash orc606.sh import RUN_ID NAME...          # runner: a hosted run's gate checkpoint (artifact stage2-NAME) to ORC
#   bash orc606.sh fetch                          # runner: pack on ORC, copy back, unpack into y5/orc/results/<stamp>/
#
# Settings (environment): Y5 (default ~/vcl_hpc/y5/<first 7 of COMMIT>), QOS (normal), CONSTRAINT (zen3), GPUS
# (l40s:1 and a100:1 for the kernels), LINK_H (70: a link's hours; --time is LINK_H + 2), TWIN_PIN (off, as the
# hosted runs), SELF_RESUBMIT (1), BIGMEM_GB (128), BIGMEM_PARTITION and BIGMEM_CONSTRAINT (unset: the runs and tasks
# that need BIGMEM_GB of memory or more, saasbo7's 260G, gpbo7_cal's 132G and the prune comparison's PRUNECMP_MEM, 300G,
# go where the others go; set them if `limits` shows the default nodes smaller), PRUNECMP_MEM (300G). ORC's limits as
# last recorded here (2026-12-25): QOS normal 7 days, partition m12 3 days; `limits` reads them again and `submit`
# refuses a LINK_H that doesn't fit.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cmd="${1:-}"; shift || true
LINK_H="${LINK_H:-70}"
QOS="${QOS-normal}"
CONSTRAINT="${CONSTRAINT-zen3}"
BIGMEM_GB="${BIGMEM_GB:-128}"
bigmem_args() {   # bigmem_args SLURM_MEM: the partition and constraint for a job needing that much memory
    local g="${1%G}"
    if [ "${g%%.*}" -ge "$BIGMEM_GB" ] 2>/dev/null; then
        echo "${BIGMEM_PARTITION:+--partition=$BIGMEM_PARTITION} --constraint=${BIGMEM_CONSTRAINT-$CONSTRAINT}"
    else
        echo "${CONSTRAINT:+--constraint=$CONSTRAINT}"
    fi
}
y5_dir() {
    if [ -n "${Y5:-}" ]; then echo "$Y5"; return; fi
    local c; c="$(ls -1dt ~/vcl_hpc/y5/*/ 2>/dev/null | head -n 1 || true)"
    [ -n "$c" ] || { echo "no ~/vcl_hpc/y5/<commit>; run setup first" >&2; exit 1; }
    echo "${c%/}"
}
conda_on() { module purge; module load miniforge3; eval "$(conda shell.bash hook)"; }
PY=python3
nlines() { if [ -f "$1" ]; then echo $(( $(wc -l < "$1") )); else echo 0; fi; }   # safe under set -e and pipefail
twin_env() {   # ORC side: the twin's own Python (3.14.4), not the login node's system python3
    set +u; conda_on; conda activate "${TWIN_ENV:-twin6}"; set -u; PY=python
}
case "$cmd" in
limits)
    sacctmgr -n -P show qos format=Name,MaxWall,MaxTRESPU,MaxJobsPU,MaxSubmitPU,Preempt | grep -Ei '^(normal|standby|gpu|test)' || true
    sinfo -h -o '%P %l %D %c %m %G %f' | sort -u | head -40
    command -v orcquota > /dev/null && orcquota || true
    ;;
setup)
    COMMIT="${1:?usage: setup COMMIT}"
    Y5="${Y5:-$HOME/vcl_hpc/y5/${COMMIT:0:7}}"
    mkdir -p "$Y5"/{runs,logs,timing,pkgfn}
    git -C ~/byu-vcl fetch -q origin "$COMMIT" 2>/dev/null || git -C ~/byu-vcl fetch -q origin
    if [ ! -d "$Y5/tree" ]; then git -C ~/byu-vcl worktree add -q --detach "$Y5/tree" "$COMMIT"; fi
    [ "$(git -C "$Y5/tree" rev-parse HEAD)" = "$(git -C ~/byu-vcl rev-parse "$COMMIT")" ] || { echo "worktree not at $COMMIT"; exit 1; }
    git -C "$Y5/tree" rev-parse HEAD > "$Y5/commit"
    conda_on
    export PIP_TIMEOUT=600 PIP_RETRIES=2 PIP_DISABLE_PIP_VERSION_CHECK=1
    if ! conda env list | grep -q '^twin6 '; then      # the twin's pinned environment (as main's orc.sh setup twin)
        conda create -y -q -n twin6 python=3.14.4
        conda run -n twin6 python -m pip install -q --index-url https://download.pytorch.org/whl/cpu torch==2.15.0
        conda run -n twin6 python -m pip install -q -r "$Y5/tree/vertical-lab/out/twin6/requirements.txt"
    fi
    if ! conda env list | grep -q '^pkgfn39 '; then    # the authors' pKGFN: their pins (PR 656)
        conda create -y -q -n pkgfn39 python=3.9
        conda run -n pkgfn39 python -m pip install -q --extra-index-url https://download.pytorch.org/whl/cpu \
            -r "$Y5/tree/vertical-lab/out/twin6/checks/pilot606/msnt/src/bofn-prelim/library-reference/requirements/pkgfn-requirements.txt"
    fi
    if [ ! -d "$Y5/pkgfn/partial_kgfn" ]; then
        git clone -q https://github.com/frazier-lab/partial_kgfn.git "$Y5/pkgfn/partial_kgfn"
        git -C "$Y5/pkgfn/partial_kgfn" checkout -q 501924b9568f834920e9e5502135107d3be85a02
        git -C "$Y5/pkgfn/partial_kgfn" apply "$Y5/tree/vertical-lab/out/twin6/checks/pilot606/msnt/src/bofn-prelim/library-reference/upstream.patch"
    fi
    conda env list | grep -q '^vcl-gpu ' || echo "note: no vcl-gpu env (main's orc.sh setup smoke makes it); the GPU kernels need it"
    echo "setup done: $Y5 at $(cat "$Y5/commit")"
    ;;
timing)
    Y5="$(y5_dir)"; phase="${1:-1}"
    twin_env
    cd "$Y5"
    $PY "$Y5/tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/orc606.py" timing-tasks > "$Y5/timing/tasks.txt"
    S="$Y5/tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/timing606.sbatch"
    sub() {   # sub ARRAY_IDS TIME CPUS MEM [extra sbatch args]
        sbatch --parsable --job-name=y5-timing --array="$1" --time="$2" --cpus-per-task="$3" --mem="$4" \
            --output="$Y5/logs/%x_%A_%a.out" ${@:5} --export="ALL,Y5=$Y5,TASKS_FILE=$Y5/timing/tasks.txt" "$S"
    }
    idx() { grep -n -E "$1" "$Y5/timing/tasks.txt" | cut -d: -f1 | awk '{print $1 - 1}' | paste -sd, -; }
    if [ "$phase" = 1 ]; then
        echo "kernels, CPU: $(sub "$(idx '^kernels-cpu')" 02:00:00 16 32G ${QOS:+--qos=$QOS} ${CONSTRAINT:+--constraint=$CONSTRAINT})"
        for g in ${GPUS:-l40s:1 a100:1}; do
            echo "kernels, GPU $g: $(sub "$(idx '^kernels-gpu')" 01:00:00 4 32G --gpus="$g" || echo 'not available')"
        done
        echo "day-365 states, 16 threads: $(sub "$(idx '^state ')" 24:00:00 16 56G ${QOS:+--qos=$QOS} ${CONSTRAINT:+--constraint=$CONSTRAINT})"
    else
        missing="$(for p in gpbo7 gpbo7_cal gpbo7_score gpbo7_ei saasbo7 bofn7 bofn7_noreuse pkgfn3_ga; do
            [ -f "$Y5/timing/state/$p/vertical_${p}_s0.d365.ckpt.xz" ] || echo "$p"; done | paste -sd' ' -)"
        [ -z "$missing" ] || { echo "day-365 states missing for: $missing (submit phase 1 again for them; they resume)"; exit 1; }
        echo "segments: $(sub "$(idx '^segment ')" 24:00:00 16 56G ${QOS:+--qos=$QOS} ${CONSTRAINT:+--constraint=$CONSTRAINT})"
        echo "profiles: $(sub "$(idx '^prof ')" 24:00:00 16 36G ${QOS:+--qos=$QOS} ${CONSTRAINT:+--constraint=$CONSTRAINT})"
        pm="${PRUNECMP_MEM:-300G}"
        echo "prune606 against BoTorch's dense pruning: $(sub "$(idx '^prunecmp ')" 48:00:00 16 "$pm" ${QOS:+--qos=$QOS} $(bigmem_args "$pm"))"
    fi
    ;;
decide)
    Y5="$(y5_dir)"
    twin_env
    cd "$Y5/tree/vertical-lab"
    $PY out/twin6/checks/pilot606/y5/orc/orc606.py decide "$Y5/timing" --cores "${1:-1024}" --out "$Y5/threads.json"
    ;;
submit)
    Y5="$(y5_dir)"; FIT_MAX="${1:-gate}"; ONLY="${2:-}"
    twin_env
    [ "$(git -C "$Y5/tree" rev-parse HEAD)" = "$(cat "$Y5/commit")" ] || { echo "worktree moved"; exit 1; }
    max_h="$(sinfo -h -p m12 -o '%l' 2>/dev/null | head -n 1 || true)"
    echo "link: ${LINK_H} h of running, --time $((${LINK_H%.*} + 2)):00:00 (partition m12's limit reads: ${max_h:-unknown})"
    th=""; [ -f "$Y5/threads.json" ] && th="--threads $Y5/threads.json" || echo "no threads.json yet: default threads (run timing and decide first)"
    [ -f "$Y5/mem.json" ] && th="$th --mem $Y5/mem.json" && echo "memory caps raised by $Y5/mem.json"
    queued="$(squeue --me -h -o '%j %k' | awk '$1 == "y5-606" {print $2}' | sort -u)"
    cd "$Y5/tree/vertical-lab"
    n=0
    while read -r line; do
        name="$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["name"])' "$line")"
        D="$Y5/runs/$name"
        [ -e "$D/$name.row.pkl.xz" ] && continue
        grep -qx "$name" <<< "$queued" && continue
        tail="$($PY -c 'import json,sys; print(json.loads(sys.argv[1])["tail"])' "$line")"
        if [ "$tail" = True ] && [ ! -e "$D/$name.ckpt.xz" ]; then echo "$name: its gate checkpoint isn't imported yet"; continue; fi
        # at the gate (900 rows) waits while fit_max=gate; stopped for memory (pilot606 mem_stop) carries on, unless it
        # stopped at this cap or a larger one, when it waits for a person to raise MEM_GB (orc606.py; y5/mem/mem_y5.md)
        gate="$($PY -c '
import json, sys
s, r = json.load(open(sys.argv[1])), json.loads(sys.argv[2])
m = s.get("mem_stop") or {}
print("memory" if s.get("gate_why") == "memory" and float(m.get("cap_mb") or 0) >= r["mem_kb"] / 1024.0 - 1
      else ("gate" if s.get("gate") is not None and s.get("gate_why") != "memory" else "go"))' "$D/$name.status.json" "$line" 2>/dev/null || echo go)"
        if [ "$gate" = gate ] && [ "$FIT_MAX" = gate ]; then continue; fi
        if [ "$gate" = memory ]; then echo "$name: stopped for memory at this cap or a larger one; held until MEM_GB is raised"; continue; fi
        if [ -e "$D/.refused" ]; then echo "$name: refused by its pin (options or commit not its own); held until $D/.refused is removed"; continue; fi
        bad="$($PY - "$D/links.jsonl" <<'PY' 2>/dev/null || echo 0
import json, sys
print(sum(1 for l in open(sys.argv[1]) if l.strip() and json.loads(l).get("event") == "end" and json.loads(l).get("rc") not in ("0", "3")))
PY
)"
        if [ "${bad:-0}" -ge "${MAX_FAILS:-3}" ]; then echo "$name: $bad failed links; not resubmitted (read its console logs)"; continue; fi
        eval "$($PY -c '
import json, shlex, sys
r = json.loads(sys.argv[1])
for k in ("spec", "threads", "mem_kb", "slurm_mem", "cpus"):
    print(f"R_{k.upper()}={shlex.quote(str(r[k]))}")' "$line")"
        mkdir -p "$D"
        SB_TIME="$((${LINK_H%.*} + 2)):00:00"
        BM="$(bigmem_args "$R_SLURM_MEM")"
        NAME="$name" SPEC="$R_SPEC" THREADS="$R_THREADS" MEM_KB="$R_MEM_KB" Y5="$Y5" LINK_H="$LINK_H" \
        SB_TIME="$SB_TIME" SB_CPUS="$R_CPUS" SB_MEM="$R_SLURM_MEM" SB_QOS="$QOS" SB_PLACE="$BM" \
        SELF_RESUBMIT="${SELF_RESUBMIT:-1}" TWIN_PIN="${TWIN_PIN:-off}" \
            sbatch --job-name=y5-606 --comment="$name" --time="$SB_TIME" --cpus-per-task="$R_CPUS" --mem="$R_SLURM_MEM" \
            ${QOS:+--qos=$QOS} $BM --output="$Y5/logs/%x_%j.out" --export=ALL \
            "$HERE/run606.sbatch" > /dev/null && n=$((n + 1))
    done < <($PY out/twin6/checks/pilot606/y5/orc/orc606.py runs --fit-max "$FIT_MAX" ${FIT_EXACT:+--exact "$FIT_EXACT"} \
                 ${ONLY:+--only "$ONLY"} $th --runs-dir "$Y5/runs" --prune-hold 1)
    echo "submitted $n link(s) (fit_max=$FIT_MAX${FIT_EXACT:+, exact: $FIT_EXACT})"
    ;;
submit-pkgfn)
    Y5="$(y5_dir)"; EFFORT="${1:-reduced}"; SEEDS="${2:-0-19}"; KAPPAS="${3:-0,0.5,1}"
    twin_env
    cd "$Y5/tree/vertical-lab"
    F="$Y5/pkgfn/tasks_${EFFORT}.txt"
    mkdir -p "$Y5/pkgfn/results/$EFFORT" "$Y5/pkgfn/logs" "$Y5/logs"
    $PY out/twin6/checks/pilot606/y5/orc/orc606.py pkgfn-tasks --seeds "$SEEDS" --kappas "$KAPPAS" > "$F"
    todo=()
    i=0
    while read -r k s; do
        kt="$($PY -c "print(f'k{float(\"$k\"):g}')")"
        nf="$(nlines "$Y5/pkgfn/logs/${kt}_s${s}_${EFFORT}.fails")"
        if [ "$nf" -ge "${MAX_FAILS:-3}" ]; then echo "k=$k s=$s: $nf failures; not resubmitted"
        elif [ ! -f "$Y5/pkgfn/results/$EFFORT/$kt/pkgfn_ref_s$s.json" ]; then todo+=("$i"); fi
        i=$((i + 1))
    done < "$F"
    [ "${#todo[@]}" -gt 0 ] || { echo "every run has a result"; exit 0; }
    queued="$(squeue --me -h -r -o '%j %K' | awk -v e="y5-pkgfn-$EFFORT" '$1 == e {print $2}' | sort -u)"
    ids="$(for t in "${todo[@]}"; do grep -qx "$t" <<< "$queued" || echo "$t"; done | paste -sd, -)"
    [ -n "$ids" ] || { echo "all remaining runs are queued or running"; exit 0; }
    SB_TIME="$((${LINK_H%.*} + 2)):00:00"
    Y5="$Y5" TASKS_FILE="$F" EFFORT="$EFFORT" LINK_H="$LINK_H" SB_TIME="$SB_TIME" SB_MEM=8G SB_QOS="$QOS" \
    SB_CONSTRAINT="$CONSTRAINT" SELF_RESUBMIT="${SELF_RESUBMIT:-1}" \
        sbatch --parsable --job-name="y5-pkgfn-$EFFORT" --array="$ids" --time="$SB_TIME" --cpus-per-task=1 --mem=8G \
        ${QOS:+--qos=$QOS} ${CONSTRAINT:+--constraint=$CONSTRAINT} --output="$Y5/logs/%x_%A_%a.out" --export=ALL \
        "$HERE/pkgfn_msnt.sbatch"
    ;;
status)
    Y5="$(y5_dir)"
    twin_env
    echo "campaign: $Y5 at $(cat "$Y5/commit")"
    cd "$Y5/tree/vertical-lab"
    $PY out/twin6/checks/pilot606/y5/orc/orc606.py status "$Y5/runs"
    squeue --me -o '%.12i %.14j %.10T %.10M %.6C %R %k' | head -60
    ls "$Y5"/pkgfn/results/*/k*/*.json 2>/dev/null | wc -l | xargs echo "pKGFN results:"
    command -v orcquota > /dev/null && orcquota || true
    ;;
pack)
    Y5="$(y5_dir)"
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    out="$HOME/vcl_hpc/fetch/y5-606-$stamp.tar"
    mkdir -p "$HOME/vcl_hpc/fetch"
    # every text file: home paths and the user name out (a file that still names either stops the pack)
    u="$(id -un)"
    while IFS= read -r -d '' f; do
        sed -i -e "s#$HOME#~#g" -e "s#/home/$u#~#g" -e "s#\b$u\b#<user>#g" "$f"
    done < <(find "$Y5/runs" "$Y5/timing" "$Y5/pkgfn/results" "$Y5/pkgfn/logs" "$Y5/logs" -type f \
             \( -name '*.log' -o -name '*.out' -o -name '*.json' -o -name '*.jsonl' -o -name '*.txt' \) -print0 2>/dev/null)
    if grep -rIl -e "$HOME" -e "/home/$u" "$Y5/runs" "$Y5/timing" "$Y5/pkgfn/results" "$Y5/pkgfn/logs" "$Y5/logs" 2>/dev/null | head -n 1 | grep -q .; then
        echo "a file still names the home path; not packed"; exit 1
    fi
    sacct -X -n -P --starttime=2027-01-01 --name=y5-606,y5-timing,y5-pkgfn-reduced,y5-pkgfn-authors \
        --format=JobID,JobName,Partition,QOS,State,ExitCode,Submit,Start,End,Elapsed,NodeList,AllocTRES,Comment \
        > "$Y5/sacct.txt" 2>/dev/null || true
    sed -i "s#\b$u\b#<user>#g" "$Y5/sacct.txt"
    tar -C "$Y5" -cf "$out" commit sacct.txt runs timing logs $( [ -f "$Y5/threads.json" ] && echo threads.json ) \
        pkgfn/results pkgfn/logs pkgfn/ckpt 2>/dev/null || tar -C "$Y5" -cf "$out" commit runs
    echo "$out $(du -h "$out" | cut -f1)"
    ;;
import)
    # on a runner with gh and the ORC connection: bring a first-wave run's gate checkpoint (the hosted dispatch's
    # artifact stage2-NAME) into its ORC run directory, whole, so the run carries on there from the gate; the same for
    # any hosted run stopped for memory (gate_why memory). Each is marked .tail, so submit lists it (orc606.py runs)
    RUN_ID="${1:?usage: import RUN_ID NAME...}"; shift
    Y5R="$(ssh orc 'bash -lc "ls -1dt ~/vcl_hpc/y5/*/ | head -n 1"' | tr -d '\r')"
    for name in "$@"; do
        tmp="$(mktemp -d)"
        gh run download "$RUN_ID" -R vertical-cloud-lab/byu-vcl -n "stage2-$name" -D "$tmp"
        $PY -c 'import json,sys; s=json.load(open(sys.argv[1])); assert s.get("gate") is not None, "not at the gate"; print(sys.argv[2], "at the gate" + (" for memory" if s.get("gate_why") == "memory" else "") + ", day", s.get("day"))' "$tmp/$name.status.json" "$name"
        ssh orc "mkdir -p ${Y5R%/}/runs/$name"
        touch "$tmp/.tail"
        rsync -a "$tmp"/ "orc:${Y5R%/}/runs/$name/"
        rm -rf "$tmp"
    done
    ;;
fetch)
    tarball="$(ssh orc 'bash -lc "bash $(ls -1dt ~/vcl_hpc/y5/*/ | head -n 1)tree/vertical-lab/out/twin6/checks/pilot606/y5/orc/orc606.sh pack"' | tail -n 1 | cut -d' ' -f1)"
    stamp="$(basename "$tarball" .tar | sed 's/^y5-606-//')"
    dest="$HERE/results/$stamp"
    mkdir -p "$dest"
    scp -q "orc:$tarball" "$dest/"
    tar -C "$dest" -xf "$dest/$(basename "$tarball")"
    echo "unpacked into $dest; large files (checkpoints, models) go to the release, the rest is committed (README.md section 8)"
    ;;
*)
    sed -n '2,20p' "$0"; exit 2 ;;
esac
