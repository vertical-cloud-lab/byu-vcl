#!/bin/bash
# twin_keep.sh: keep every save of round 6's twin runs on ORC, and each wave's logs. Sterling's rule (2026-12-11):
# ORC runs keep full provenance and their intermediate data, and for round 6g that means every checkpoint, not just
# the last (CLAUDE.md, "Keep everything an ORC result depends on").
#
# bench6 saves a run still going at its job's --hours to out/twin6/checkpoints/<run id>.ckpt.xz in the job's worktree.
# twin/ckpt6.py writes <file>.tmp and renames it over the last save, and bench6 removes the file once the run's row is
# written. So every save is a new inode, and a hard link to it keeps it through the next save and the removal, at no
# cost in space until then. This links each save, once, to
#     <plan dir>/keep/ckpt/job-<k>/<run id>/<save time, UTC>.ckpt.xz
# and adds a line to <plan dir>/keep/index.tsv: when it was kept, the job, the run, the save's time, its bytes, its
# sha256 and its path under the plan's directory.
# Each wave's ids.log and gpcheck.json are rewritten in place by the job's next task (tee, write_text), so a link
# wouldn't keep them. They're copied instead, to
#     <plan dir>/keep/logs/job-<k>/<gpcheck.json's time, UTC>/
# which names the wave: a task writes gpcheck.json once, before it starts ids.log.
#
# It only reads the worktrees and adds to keep/, so it is safe at any time, as often as wanted, while tasks run.
#
# usage: twin_keep.sh PLAN_DIR [JOB ...]   every job of the plan, or these (twin_slices.sbatch, at a task's start
#                                          and in its exit trap)
#        twin_keep.sh --all [TWIN6_DIR]    every plan under ~/vcl_hpc/twin6 (the login node's cron sweep)
set -uo pipefail
umask 022

stamp() { date -u -d "@$1" +%Y%m%dT%H%M%SZ; }   # epoch seconds -> 20261212T034012Z

keep_ckpts() {  # PLAN_DIR JOB
    local d="$1" k="$2" ck f rid dir tmpl t dest sum n=0
    ck="$d/jobs/job-$k/vertical-lab/out/twin6/checkpoints"
    [ -d "$ck" ] || return 0
    for f in "$ck"/*.ckpt.xz; do
        [ -f "$f" ] || continue
        rid="$(basename "$f" .ckpt.xz)"
        dir="$d/keep/ckpt/job-$k/$rid"
        mkdir -p "$dir" || continue
        # Link first and name the link by its own inode's time: the file can be replaced at any moment, and the link
        # holds whichever save was there, whole (ckpt6 renames a finished file into place)
        tmpl="$dir/.linking.$(hostname -s).$$"
        ln -f "$f" "$tmpl" 2>/dev/null || cp -p "$f" "$tmpl" 2>/dev/null || { rm -f "$tmpl"; continue; }
        t="$(stamp "$(stat -c %Y "$tmpl")")"
        dest="$dir/$t.ckpt.xz"
        if [ -e "$dest" ]; then                     # this save is kept already
            rm -f "$tmpl"
            continue
        fi
        mv -n "$tmpl" "$dest"
        if [ -e "$tmpl" ]; then                     # kept a moment ago by another sweep
            rm -f "$tmpl"
            continue
        fi
        sum="$(sha256sum "$dest" | cut -d' ' -f1)"
        printf '%s\t%s\tckpt\t%s\t%s\t%s\t%s\t%s\n' "$(stamp "$(date +%s)")" "$k" "$rid" "$t" \
            "$(stat -c %s "$dest")" "$sum" "${dest#"$d"/}" >> "$d/keep/index.tsv"
        n=$((n + 1))
    done
    [ "$n" -eq 0 ] || echo "twin_keep: $(basename "$d") job $k: kept $n save(s)"
}

keep_logs() {  # PLAN_DIR JOB
    local d="$1" k="$2" out g t dir f
    out="$d/jobs/job-$k/vertical-lab/out/twin6/slices/$(basename "$d")/job-$k"
    g="$out/gpcheck.json"
    [ -f "$g" ] || return 0
    t="$(stamp "$(stat -c %Y "$g")")"
    dir="$d/keep/logs/job-$k/$t"
    mkdir -p "$dir" || return 0
    [ -e "$dir/gpcheck.json" ] || cp -p "$g" "$dir/gpcheck.json"
    # ids.log belongs to this wave once it is newer than its gpcheck.json; copied again as it grows, the last copy is
    # the wave's whole log (at a task's start, before its tee truncates it, it's the last wave's final one)
    f="$out/ids.log"
    if [ -f "$f" ] && [ "$(stat -c %Y "$f")" -ge "$(stat -c %Y "$g")" ]; then
        cmp -s "$f" "$dir/ids.log" 2>/dev/null || cp -p "$f" "$dir/ids.log"
    fi
}

keep_plan() {  # PLAN_DIR [JOB ...]
    local d="${1%/}" k jobs=("${@:2}")
    [ -d "$d/jobs" ] || return 0
    if [ "${#jobs[@]}" -eq 0 ]; then
        for k in "$d"/jobs/job-*; do [ -d "$k" ] && jobs+=("${k##*/job-}"); done
    fi
    [ -f "$d/keep/index.tsv" ] || { mkdir -p "$d/keep" &&
        printf 'kept_utc\tjob\tkind\trun_id\tsaved_utc\tbytes\tsha256\tpath\n' > "$d/keep/index.tsv"; }
    for k in "${jobs[@]}"; do
        keep_ckpts "$d" "$k"
        keep_logs "$d" "$k"
    done
}

if [ "${1:-}" = "--all" ]; then
    top="${2:-$HOME/vcl_hpc/twin6}"
    lock="$top/.keep.lock"
    # one sweep at a time (mkdir is atomic on NFS); a lock left by a sweep that died is cleared after an hour
    if ! mkdir "$lock" 2>/dev/null; then
        if [ -n "$(find "$lock" -maxdepth 0 -mmin +60 2>/dev/null)" ]; then rmdir "$lock" 2>/dev/null; fi
        mkdir "$lock" 2>/dev/null || exit 0
    fi
    trap 'rmdir "$lock" 2>/dev/null' EXIT
    for d in "$top"/*/; do
        [ -f "$d/commit" ] || continue              # a plan's directory (orc.sh submit twin writes commit)
        keep_plan "$d"
    done
    exit 0
fi
[ -n "${1:-}" ] || { echo "usage: twin_keep.sh PLAN_DIR [JOB ...] | --all [TWIN6_DIR]" >&2; exit 2; }
keep_plan "$@"
