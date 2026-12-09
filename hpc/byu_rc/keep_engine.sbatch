#!/bin/bash
# A lasting copy of Unreal Engine for the LPBF renders (README, section 3), so that no later run has to fetch it from
# Epic again: Epic's zip and the unpacked engine, copied from $LPBF_WORK/ue into the lab's ORC group directory
# (UE_KEEP, by default <group dir>/unreal/5.8.4), where the whole group can read them and nothing deletes them for
# disuse (~/nobackup/autodelete would, after 12 weeks). orc.sh keep lpbf submits it.
#   - engine.zip: copied, then checked with sha256sum against the source.
#   - UnrealEngine/: every file and link copied with 8 streams (one stream unzipping to NFS took 65 min), then checked
#     by its file count and by a listing of every file's path, size and type, against the source and against the
#     zip's own list of files.
#   - then chmod -R g+rX, and MANIFEST.txt beside them.
# Files are made in the group directory's group (it is setgid): cp does not carry over the source's group, which is
# the user's own and would leave the copy unreadable to the rest of the group. Safe to repeat: it copies again and
# checks again; a copy already whole is only checked.

#SBATCH --job-name=lpbf-keep
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --output=logs/%x_%j.out

set -eo pipefail
: "${KEEP_SRC:?orc.sh keep lpbf sets KEEP_SRC}" "${KEEP_DEST:?orc.sh keep lpbf sets KEEP_DEST}"
umask 022
P="${SLURM_CPUS_PER_TASK:-8}"
GDIR="${KEEP_GROUP_DIR:-$(dirname "$(dirname "$KEEP_DEST")")}"
GREAL="$(readlink -f "$GDIR")"
# paths as the public thread may see them: the group directory as <group dir>, home as ~
show() { sed -e "s#$GREAL#<group dir>#g" -e "s#$GDIR#<group dir>#g" -e "s#$HOME#~#g"; }
say() { echo "[$(date -u +%T)] $*" | show; }

SZ="$KEEP_SRC/engine.zip"
SE="$KEEP_SRC/UnrealEngine"
DZ="$KEEP_DEST/engine.zip"
DE="$KEEP_DEST/UnrealEngine"
T="$(mktemp -d "${TMPDIR:-/tmp}/keep.XXXXXX")"
trap 'rm -rf "$T"' EXIT
[ -s "$SZ" ] || { say "no $SZ"; exit 1; }
[ -x "$SE/Engine/Binaries/Linux/UnrealEditor-Cmd" ] || { say "no unpacked engine in $SE"; exit 1; }
mkdir -p "$DE"
say "job ${SLURM_JOB_ID:-?} on $(hostname -s), $P CPUs: $KEEP_SRC -> $KEEP_DEST"

# 1. the zip, in the background while the engine is copied
zip_copy() {
    local a b
    if [ -s "$DZ" ] && [ "$(stat -c %s "$DZ")" = "$(stat -c %s "$SZ")" ]; then
        say "engine.zip: already there, the same size; checking it"
    else
        rm -f "$DZ.part"
        cp --preserve=timestamps "$SZ" "$DZ.part"
        mv -f "$DZ.part" "$DZ"
        say "engine.zip: copied"
    fi
    sha256sum "$SZ" | cut -c1-64 > "$T/zip.src" &
    sha256sum "$DZ" | cut -c1-64 > "$T/zip.dst" &
    wait
    a="$(cat "$T/zip.src")"
    b="$(cat "$T/zip.dst")"
    if [ -n "$a" ] && [ "$a" = "$b" ]; then
        echo "$a  engine.zip" > "$DZ.sha256"
        say "engine.zip: sha256 $a, the same as the source's ($(stat -c %s "$DZ") bytes)"
    else
        say "engine.zip: sha256 DIFFERS from the source's ($b against $a)"
        return 1
    fi
}
zip_copy > "$T/zip.log" 2>&1 &
ZPID=$!

# 2. the engine: folders first (one process, so parallel copies never race to make one), then files and links
cd "$SE"
find . -mindepth 1 -type d -printf '%P\n' > "$T/dirs"
find . ! -type d -printf '%P\n' > "$T/files"
say "engine: $(wc -l < "$T/files") files and links in $(wc -l < "$T/dirs") folders; copying with $P streams"
(cd "$DE" && xargs -d '\n' -a "$T/dirs" mkdir -p)
rc=0
xargs -d '\n' -a "$T/files" -P "$P" -n 500 cp -d --preserve=mode,timestamps,links --parents -t "$DE" || rc=$?
say "engine: copy done (xargs exit $rc)"

zrc=0
wait "$ZPID" || zrc=$?
cat "$T/zip.log"

# 3. the checks: the same files, sizes and types as the source; and every file the zip lists
listing() { (cd "$1" && find . ! -type d -printf '%P\t%s\t%y\n' | LC_ALL=C sort); }
listing "$SE" > "$T/src.lst" &
listing "$DE" > "$T/dst.lst" &
wait
NS="$(wc -l < "$T/src.lst")"
ND="$(wc -l < "$T/dst.lst")"
HS="$(sha256sum < "$T/src.lst" | cut -c1-64)"
HD="$(sha256sum < "$T/dst.lst" | cut -c1-64)"
BYTES="$(awk -F'\t' '{s += $2} END {printf "%.0f", s}' "$T/dst.lst")"
same=no
[ "$NS" = "$ND" ] && [ "$HS" = "$HD" ] && same=yes
say "engine: $NS files and links in the source, $ND in the copy ($BYTES bytes); listing of path, size and type: $([ "$same" = yes ] && echo "identical, sha256 $HD" || echo DIFFERENT)"
[ "$same" = yes ] || LC_ALL=C diff "$T/src.lst" "$T/dst.lst" | head -n 20 | show || true
unzip -Z1 "$DZ" | grep -v '/$' | LC_ALL=C sort > "$T/zip.lst"
cut -f1 "$T/dst.lst" > "$T/dst.names"
NZ="$(wc -l < "$T/zip.lst")"
MISSING="$(LC_ALL=C comm -23 "$T/zip.lst" "$T/dst.names" | wc -l)"
EXTRA="$(LC_ALL=C comm -13 "$T/zip.lst" "$T/dst.names" | wc -l)"
say "against the zip: it lists $NZ files; $MISSING of them missing from the copy; $EXTRA files in the copy it doesn't list"
LC_ALL=C comm -13 "$T/zip.lst" "$T/dst.names" | sed -E 's#/[^/]+$##' | sort | uniq -c | sort -rn | head -n 5 \
    | sed 's/^/    the editor wrote: /' | show || true

# 4. the group can read it all
chmod -R g+rX "$KEEP_DEST"
say "chmod -R g+rX done; group $(stat -c %G "$DE"), mode $(stat -c %A "$DE")"

V="$DE/Engine/Build/Build.version"
VER="$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("%s.%s.%s, changelist %s, %s" % (d["MajorVersion"], d["MinorVersion"], d["PatchVersion"], d.get("Changelist"), d.get("BranchName")))' "$V" 2>/dev/null || echo "?")"
ZS="$(cat "$T/zip.dst" 2>/dev/null || echo "?")"
{
    echo "Unreal Engine for Linux, $VER: kept for byu-vcl's LPBF renders (hpc/byu_rc/README.md, section 3)."
    echo "engine.zip     sha256 $ZS, $(stat -c %s "$DZ") bytes: Epic's Linux_Unreal_Engine_5.8.4.zip, downloaded 2026-12-06"
    echo "UnrealEngine/  $ND files and links, $BYTES bytes; listing sha256 $HD"
    echo "               (find UnrealEngine ! -type d -printf '%P\\t%s\\t%y\\n' | LC_ALL=C sort | sha256sum)"
    echo "               $NZ files from the zip, all present: $([ "$MISSING" = 0 ] && echo yes || echo "no, $MISSING missing"); $EXTRA more written by the editor (Python's __pycache__)"
    echo "copied         $(date -u +%Y-%m-%dT%H:%MZ) by Slurm job ${SLURM_JOB_ID:-?}, from ~/vcl_hpc/lpbf_work/ue"
    echo "use            the render takes UnrealEngine/ in place when ~/vcl_hpc/lpbf_work/ue has no engine;"
    echo "               orc.sh setup lpbf unpacks engine.zip from here if UnrealEngine/ is gone"
} > "$KEEP_DEST/MANIFEST.txt"
chmod g+r "$KEEP_DEST/MANIFEST.txt" "$DZ.sha256" 2>/dev/null || true
show < "$KEEP_DEST/MANIFEST.txt"
if [ "$rc" != 0 ] || [ "$zrc" != 0 ] || [ "$same" != yes ] || [ "$MISSING" != 0 ]; then
    say "NOT a good copy: see above"
    exit 1
fi
say "kept in $KEEP_DEST: engine.zip and UnrealEngine/ ($ND files, $BYTES bytes)"
