#!/bin/bash
# PR 606 stage 2: one hosted job's work, a pack of runs at once (two, one per physical core; jobs_s2.py). Not started:
# stage 2 waits for Sterling's approval. Run from vertical-lab:
#
#   SOURCES="NAME=RUN_ID ..." bash out/twin6/checks/pilot606/stage2/run_pack_s2.sh ROOT HOURS NAME [NAME ...]
#
# For each run NAME, in ROOT/NAME:
#   1. restore: if SOURCES names a dispatch for it (the ledger's ``where``: the dispatch whose artifact stage2-NAME holds
#      its newest directory), that artifact, with gh api (found by name, downloaded by id), GH_TOKEN and
#      GITHUB_REPOSITORY. A download that fails is retried and then refuses the run (restore-error; tried from the same
#      save next time), so that a passing network fault can't restart a run from day 0; a missing artifact refuses it
#      too (restore-missing), since the ledger said it was there, and the ledger then points the run at its save before
#      that one, or holds it for a person if none is left;
#   2. skip it if the directory holds the run's row (finished);
#   3. otherwise run pilot606.py LAB POLICY SEED DAYS ROOT/NAME hours=HOURS OPTS (jobs_s2.py spec NAME) under its
#      address-space cap (ulimit -v), one thread, its console log in the directory (one file a job, so every link's log
#      stays with the run). A run still going at HOURS stops at its next hour's step and is saved to NAME.ckpt.xz, to be
#      carried on by the next dispatch; it also saves every hour (save_every), and a step still going at HOURS + 50
#      minutes is ended, so a job always reaches its uploads.
# ROOT/pack_exit.txt gets one line a run (NAME and its exit: 0 finished, 3 stopped and saved, skip already done,
# pin-mismatch, restore-error or restore-missing refused, anything else raised). Exits 1 if any run raised or was refused.
# The pin (TWIN_PIN, the workflow's ``pin`` input) is written to NAME/pin.txt when a run starts, and a run saved under
# one pin is not carried on under another (pin-mismatch). Everything it runs is simulated.
set -u
ROOT=$1; HOURS=$2; shift 2
TMO=$(python -c "print(int(float('$HOURS') * 3600 + 3000))")
S2=out/twin6/checks/pilot606/stage2
mkdir -p "$ROOT"
: > "$ROOT/pack_exit.txt"
declare -A SRC
for kv in ${SOURCES:-}; do SRC["${kv%%=*}"]="${kv#*=}"; done
pids=(); names=()
for NAME in "$@"; do
  [ -n "$NAME" ] || continue
  D="$ROOT/$NAME"
  mkdir -p "$D"
  RID="${SRC[$NAME]:-}"
  if [ -n "$RID" ] && [ ! -e "$D/$NAME.row.pkl.xz" ] && [ ! -e "$D/$NAME.ckpt.xz" ]; then
    got=""
    for try in 1 2 3; do
      rm -rf "$D.restore" "$D.restore.zip"; mkdir -p "$D.restore"; : > "$D.restore.err"
      # one call finds the artifact by name in that dispatch and one downloads it (`gh run download` lists all of a
      # dispatch's artifacts first, several calls each time, against GITHUB_TOKEN's 1,000 an hour: stage 2's review)
      if aid=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$RID/artifacts?name=stage2-$NAME" \
                 -q '[.artifacts[] | select(.expired | not)][0].id // ""' 2>> "$D.restore.err"); then
        if [ -z "$aid" ]; then got=none; break; fi
        if gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" > "$D.restore.zip" 2>> "$D.restore.err" &&
           unzip -q -o "$D.restore.zip" -d "$D.restore" >> "$D.restore.err" 2>&1; then
          got=yes; break
        fi
      fi
      sleep $((20 * try))
    done
    rm -f "$D.restore.zip"
    if [ "$got" = yes ]; then
      cp -r "$D.restore"/. "$D"/ && echo "$NAME: restored from run $RID"
    else
      echo "$NAME: could not restore stage2-$NAME from run $RID ($got):"; tail -n 3 "$D.restore.err"
      # no such artifact (lost or expired): restore-missing, and the ledger points the run at its save before; a
      # download that kept failing: restore-error, and the run is tried from the same save next time
      if [ "$got" = none ]; then echo "$NAME restore-missing"; else echo "$NAME restore-error"; fi >> "$ROOT/pack_exit.txt"
      rm -rf "$D.restore" "$D.restore.err"
      continue
    fi
    rm -rf "$D.restore" "$D.restore.err"
  fi
  if [ -e "$D/$NAME.row.pkl.xz" ]; then
    echo "$NAME: already done"
    echo "$NAME skip" >> "$ROOT/pack_exit.txt"
    continue
  fi
  read -r LAB POL SEED DAYS MEMKB OPTS < <(python $S2/jobs_s2.py spec "$NAME")
  PIN=${TWIN_PIN:-off}
  if [ -e "$D/pin.txt" ] && [ "$(cat "$D/pin.txt")" != "$PIN" ]; then
    echo "$NAME: saved under TWIN_PIN=$(cat "$D/pin.txt"), not carried on under TWIN_PIN=$PIN"
    echo "$NAME pin-mismatch" >> "$ROOT/pack_exit.txt"
    continue
  fi
  echo "$PIN" > "$D/pin.txt"
  grep -m1 "model name" /proc/cpuinfo | sed 's/.*: //' >> "$D/cpus.txt"
  log="$D/console_${GITHUB_RUN_ID:-local}_${GITHUB_RUN_ATTEMPT:-1}.log"
  echo "$NAME: pilot606.py $LAB $POL $SEED $DAYS hours=$HOURS $OPTS (cap ${MEMKB} kB, TWIN_PIN=$PIN)"
  (
    TWIN_PIN=$PIN timeout -k 60 "$TMO" bash -c "ulimit -v $MEMKB; exec python out/twin6/checks/pilot606/pilot606.py $LAB $POL $SEED $DAYS $D hours=$HOURS $OPTS" \
      >> "$log" 2>&1
    rc=$?
    if [ $rc -eq 124 ] || [ $rc -eq 137 ]; then
      echo "$NAME: ended at HOURS + 50 min inside a long step; its last save stands" >> "$log"
      [ -e "$D/$NAME.ckpt.xz" ] && rc=3
    fi
    echo $rc > "$D/.exit"
  ) &
  pids+=($!); names+=("$NAME")
done
for i in "${!pids[@]}"; do
  wait "${pids[$i]}"
  n=${names[$i]}
  rc=$(cat "$ROOT/$n/.exit" 2>/dev/null || echo 99)
  rm -f "$ROOT/$n/.exit"
  echo "$n $rc" >> "$ROOT/pack_exit.txt"
  echo "== $n: exit $rc"
  tail -n 5 "$ROOT/$n/console_${GITHUB_RUN_ID:-local}_${GITHUB_RUN_ATTEMPT:-1}.log"
done
cat "$ROOT/pack_exit.txt"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  sed 's/^/- /' "$ROOT/pack_exit.txt" >> "$GITHUB_STEP_SUMMARY"
fi
! awk '$2 != "0" && $2 != "3" && $2 != "skip" {bad=1} END {exit !bad}' "$ROOT/pack_exit.txt"
