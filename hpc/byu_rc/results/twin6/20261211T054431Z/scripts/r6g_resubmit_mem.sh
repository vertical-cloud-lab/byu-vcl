#!/bin/bash
# Round 6g's network plans again with more memory (issue 557, 2026-12-11): within their first hour their tasks reached
# the README's MEM (OOM at 24G and 32G; about 6-9 GB a run against the model's 4.6-6). The SAAS plans keep 16G.
set -u
ORC=~/vcl_hpc/orc-sif/hpc/byu_rc/orc.sh
export TWIN_SIF=~/vcl_hpc/apps/twin6-ubuntu26.04-amd64v3.sif
B=claude/issue-557-20261209-2227
sub() {  # MEM HOURS PLAN
    echo "=== $(date -u +%FT%TZ) $3 (CONSTRAINT=zen3 MEM=$1 HOURS=$2, image $(basename "$TWIN_SIF"))"
    CONSTRAINT=zen3 MEM="$1" HOURS="$2" bash "$ORC" submit twin "out/twin6/slices/$3.json" "$B"
    echo "=== exit $? at $(date -u +%FT%TZ)"
}
sub 96G 21 decade_pkgfn3
sub 96G 21 decade_bofn3
sub 64G 21 tier1b_orc
sub 96G 20 bound_max
sub 64G 22 tier2_orc
sub 64G 22 tier4_orc
sub 64G 22 tier5_orc
sub 64G 22 tier3_orc
echo "=== all submitted at $(date -u +%FT%TZ)"
