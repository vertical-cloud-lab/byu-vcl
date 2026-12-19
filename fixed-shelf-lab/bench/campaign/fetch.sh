#!/usr/bin/env bash
# Recreate the pinned inputs under /tmp/fsb (or $1) from this repository's own history; run from inside the repo.
#   model:   PR 410's queue model, twin/worth_it.py at 54f49f8 (origin/claude/retry-issue-407-20261127-0659)
#   events5: round 5's 16 two-year logs, PR 405 at 4bb91b1 (origin/claude/twin-round5-20261127)
#   events3b: round 3b's 24 one-year logs, PR 400 at a2dec04 (origin/claude/twin-round3b-20261126)
#   upkeep_model.json: PR 318's upkeep model at cf85d25 (origin/claude/issue-303-20261103-1736), for the tests
set -euo pipefail
DEST="${1:-/tmp/fsb}"
git fetch --quiet origin 54f49f8 4bb91b1 a2dec04 cf85d25 2>/dev/null || true
mkdir -p "$DEST/model" "$DEST/events5" "$DEST/events3b"
git archive 54f49f8 vertical-lab/twin vertical-lab/out/twin2/oracle.json | tar -x -C "$DEST/model"
for s in $(seq 0 15); do
  f="r5_vertical_parallel_fast_reorder_s$s.json.xz"
  git show "4bb91b1:vertical-lab/out/twin5/events/$f" > "$DEST/events5/$f"
done
for pol in bofn3 tiered; do
  for s in $(seq 0 11); do
    f="r3_vertical_lab_${pol}_s$s.json.xz"
    git show "a2dec04:vertical-lab/out/twin3b/events/$f" > "$DEST/events3b/$f"
  done
done
git show cf85d25:vertical-lab/out/upkeep_model.json > "$DEST/upkeep_model.json"
echo "model in $DEST/model/vertical-lab (WORTH_IT_MODEL), logs in $DEST/events5 and $DEST/events3b"
