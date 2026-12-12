#!/bin/bash
# Round 6g's eleven ORC plans at full width (no THROTTLE), in the image (TWIN_SIF; orc.sh from claude/orc-twin-sif,
# 0821146), with the MEM and HOURS of vertical-lab/out/twin6/slices/README.md ("Round 6g"), longest chain first.
# Five plans were first submitted natively earlier today and their GP checks failed (ORC's glibc); they only
# resubmit. Six are first submits. Each plan's cron line goes in after its own submit, so cron can't race a first
# submit. Issue 557, 2026-12-11. Everything is simulated.
set -u
ORC=~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh
export TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif
B=claude/issue-557-20261209-2227
sub() {  # MEM HOURS PLAN
    echo "=== $(date -u +%FT%TZ) $3 (CONSTRAINT=zen3 MEM=$1 HOURS=$2, image $(basename "$TWIN_SIF"))"
    CONSTRAINT=zen3 MEM="$1" HOURS="$2" bash "$ORC" submit twin "out/twin6/slices/$3.json" "$B"
    local rc=$?
    echo "=== exit $rc at $(date -u +%FT%TZ)"
    if [ "$rc" -eq 0 ]; then bash ~/vcl_hpc/r6g_cron_add_sif.sh "$3"; fi
}
sub 32G 21 decade_pkgfn3
sub 32G 21 decade_bofn3
sub 16G 21 saas_max
sub 24G 21 tier1b_orc
sub 48G 20 bound_max
sub 16G 22 saas_orc
sub 24G 22 tier2_orc
sub 16G 22 saas_bofn
sub 24G 22 tier4_orc
sub 24G 22 tier5_orc
sub 24G 22 tier3_orc
echo "=== all submitted at $(date -u +%FT%TZ)"
