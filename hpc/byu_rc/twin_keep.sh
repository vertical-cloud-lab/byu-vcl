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
# Round 6g's network saves run to hundreds of MB each (bound_max's first ones: 177-761 MB), and the round makes
# several hundred to a few thousand of them. Kept saves cost nothing in home until superseded (their worktree file
# replaced by a newer save, or deleted when the run finished: a single link left), and then they stay in home, which
# is NFS, backed up, and has room for the round's forecast (hpc/byu_rc/results/twin6/20261212T030740Z/README.md).
# Only once home passes TWIN_KEEP_MOVE_AT_GB (1,400 GB of its 2,199) does the sweep (--all) move superseded saves
# to ORC's archive area (TWIN_KEEP_ARCHIVE, by default /nobackup/archive/usr/$USER/vcl_hpc/twin6: 20 TiB, never
# auto-deleted, not backed up), check each copy against the sha256 in index.tsv, and only then remove it from home,
# with a line in keep/moved.tsv, at most TWIN_KEEP_MOVE_MAX_GB (60) a sweep. The archive area isn't the first
# choice: on 12 December its Lustre filesystem was 97 % full with some of its storage targets at 100 %, and a write
# there failed with "No space left on device" despite the quota. A copy that fails leaves the save in home.
# If home passes TWIN_KEEP_HOME_PAUSE_GB (1,800 GB), the sweep writes ~/vcl_hpc/twin6/.keep-paused and no new save
# is linked (twin_slices.sbatch checks it too) until it drops below again: the round goes on, and keep.log says
# what was skipped.
#
# usage: twin_keep.sh PLAN_DIR [JOB ...]   every job of the plan, or these (twin_slices.sbatch, at a task's start
#                                          and in its exit trap)
#        twin_keep.sh --all [TWIN6_DIR]    every plan under ~/vcl_hpc/twin6 (the login node's cron sweep)
set -uo pipefail
umask 022
ARCHIVE="${TWIN_KEEP_ARCHIVE:-/nobackup/archive/usr/$USER/vcl_hpc/twin6}"
MOVE_MAX_GB="${TWIN_KEEP_MOVE_MAX_GB:-60}"
HOME_PAUSE_GB="${TWIN_KEEP_HOME_PAUSE_GB:-1800}"
MOVE_AT_GB="${TWIN_KEEP_MOVE_AT_GB:-1400}"

stamp() { date -u -d "@$1" +%Y%m%dT%H%M%SZ; }   # epoch seconds -> 20261212T034012Z

keep_ckpts() {  # PLAN_DIR JOB
    local d="$1" k="$2" ck f rid dir tmpl t dest sum n=0
    ck="$d/jobs/job-$k/vertical-lab/out/twin6/checkpoints"
    [ -d "$ck" ] || return 0
    if [ -e "$(dirname "$d")/.keep-paused" ]; then
        echo "twin_keep: paused (home near its quota): $(basename "$d") job $k's new saves not linked"
        return 0
    fi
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

move_superseded() {  # PLAN_DIR: superseded saves to the archive area, checked, then out of home
    local d="$1" name f rel dest want sum moved=0 bytes=0 cap
    name="$(basename "$d")"
    cap=$((MOVE_MAX_GB * 1000000000))
    [ -d "$d/keep/ckpt" ] || return 0
    while IFS= read -r -d '' f; do
        [ "$(stat -c %h "$f" 2>/dev/null || echo 0)" -eq 1 ] || continue   # still the live save (or gone): stays
        rel="${f#"$d"/}"
        dest="$ARCHIVE/$name/$rel"
        want="$(awk -F'\t' -v p="$rel" '$8 == p {print $7; exit}' "$d/keep/index.tsv")"
        [ -n "$want" ] || want="$(sha256sum "$f" | cut -d' ' -f1)"
        mkdir -p "$(dirname "$dest")" || return 1
        if ! cp -p "$f" "$dest.part"; then
            rm -f "$dest.part"
            echo "twin_keep: $name $rel: copy to the archive area failed; stays in home"
            return 1
        fi
        sum="$(sha256sum "$dest.part" | cut -d' ' -f1)"
        if [ "$sum" != "$want" ]; then
            rm -f "$dest.part"
            echo "twin_keep: $name $rel: the archive copy's sha256 differs from index.tsv's; stays in home"
            continue
        fi
        mv -f "$dest.part" "$dest" && rm -f "$f" || continue
        [ -s "$d/keep/moved.tsv" ] || printf 'moved_utc\tpath\tsha256\tbytes\tnow_at\n' > "$d/keep/moved.tsv"
        printf '%s\t%s\t%s\t%s\t%s\n' "$(stamp "$(date +%s)")" "$rel" "$sum" "$(stat -c %s "$dest")" \
            "archive:vcl_hpc/twin6/$name/$rel" >> "$d/keep/moved.tsv"
        moved=$((moved + 1))
        bytes=$((bytes + $(stat -c %s "$dest")))
        [ "$bytes" -lt "$cap" ] || break
    done < <(find "$d/keep/ckpt" -name '*.ckpt.xz' -print0 2>/dev/null)
    [ "$moved" -eq 0 ] || echo "twin_keep: $name: moved $moved superseded save(s), $((bytes / 1000000)) MB, to the archive area"
}

home_gb() {  # the home quota's block usage in GB (orcquota), or nothing
    /usr/local/bin/orcquota 2>/dev/null | awk '/USER HOME/ {h = 1} h && /Your Block Usage/ {
        gsub(/[()]/, ""); printf "%d\n", $(NF - 1) / 1e9; exit}'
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
    ionice -c 3 -p $$ 2>/dev/null || true             # the copies to the archive area at idle I/O priority
    g="$(home_gb)"
    for d in "$top"/*/; do
        [ -f "$d/commit" ] || continue              # a plan's directory (orc.sh submit twin writes commit)
        keep_plan "$d"
        # superseded saves stay in home until it passes MOVE_AT_GB, then go to the archive area
        if [ -z "${TWIN_KEEP_NO_MOVE:-}" ] && [ -n "$g" ] && [ "$g" -ge "$MOVE_AT_GB" ]; then
            move_superseded "${d%/}"
        fi
    done
    # the guard: pause linking new saves while home is near its quota (what's linked costs nothing until superseded,
    # and past MOVE_AT_GB the superseded ones move out, so this is the last resort if the moves can't keep up)
    g="$(home_gb)"
    if [ -n "$g" ] && [ "$g" -ge "$HOME_PAUSE_GB" ]; then
        [ -e "$top/.keep-paused" ] || echo "twin_keep: home at $g GB (pause at $HOME_PAUSE_GB): new saves not linked"
        echo "$g" > "$top/.keep-paused"
    elif [ -n "$g" ] && [ -e "$top/.keep-paused" ]; then
        rm -f "$top/.keep-paused"
        echo "twin_keep: home at $g GB: linking new saves again"
    fi
    exit 0
fi
[ -n "${1:-}" ] || { echo "usage: twin_keep.sh PLAN_DIR [JOB ...] | --all [TWIN6_DIR]" >&2; exit 2; }
keep_plan "$@"
