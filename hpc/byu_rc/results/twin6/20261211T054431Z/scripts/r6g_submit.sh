#!/bin/bash
# Round 6g's eleven ORC plans, first-submitted from claude/issue-557-20261209-2227 at full width (no THROTTLE),
# with the MEM and HOURS of vertical-lab/out/twin6/slices/README.md ("Round 6g"), longest chain first.
# Issue 557, 2026-12-11. Everything is simulated.
set -u
ORC=~/byu-vcl/hpc/byu_rc/orc.sh
B=claude/issue-557-20261209-2227
sub() {  # MEM HOURS PLAN
    echo "=== $(date -u +%FT%TZ) $3 (CONSTRAINT=zen3 MEM=$1 HOURS=$2)"
    CONSTRAINT=zen3 MEM="$1" HOURS="$2" bash "$ORC" submit twin "out/twin6/slices/$3.json" "$B"
    echo "=== exit $? at $(date -u +%FT%TZ)"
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
