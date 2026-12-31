#!/bin/bash
# PR 606 stage 0: one hosted job's work, a pack of up to four runs at once (jobs_s0.py). Run from vertical-lab:
#
#   bash out/twin6/checks/pilot606/stage0/run_pack.sh ROOT HOURS NAME [NAME ...]
#
# For each run NAME, in ROOT/NAME:
#   1. restore: if RESUME_RUN_ID is set, the directory from that dispatch's artifact stage0-NAME; then, if the
#      directory holds neither the run's row nor a checkpoint and the run has a seed artifact (jobs_s0.py seed NAME:
#      the pilot's run to carry on), that artifact. Downloads use gh with GH_TOKEN and GITHUB_REPOSITORY;
#   2. skip it if the directory holds the run's row (finished);
#   3. otherwise run pilot606.py LAB POLICY SEED DAYS ROOT/NAME hours=HOURS OPTS (jobs_s0.py spec NAME) under its
#      address-space cap (ulimit -v), one thread, its console log in the directory. A run still going at HOURS stops at
#      its next hour's step (stage 0's saving inside a day) and is saved to NAME.ckpt.xz, to be carried on by the
#      next dispatch.
# The runs go at once and the job waits for all of them. ROOT/pack_exit.txt gets one line a run (NAME and its exit:
# 0 finished, 3 stopped and saved, skip already done, anything else raised). Exits 1 if any run raised.
# Everything it runs is simulated.
set -u
ROOT=$1; HOURS=$2; shift 2
S0=out/twin6/checks/pilot606/stage0
mkdir -p "$ROOT"
: > "$ROOT/pack_exit.txt"
pids=(); names=()
for NAME in "$@"; do
  [ -n "$NAME" ] || continue
  D="$ROOT/$NAME"
  mkdir -p "$D"
  if [ -n "${RESUME_RUN_ID:-}" ] && [ ! -e "$D/$NAME.row.pkl.xz" ]; then
    rm -rf "$D.restore"
    if gh run download "$RESUME_RUN_ID" -R "$GITHUB_REPOSITORY" -n "stage0-$NAME" -D "$D.restore" >/dev/null 2>&1; then
      cp -r "$D.restore"/. "$D"/ && echo "$NAME: restored from run $RESUME_RUN_ID"
    else
      echo "$NAME: nothing to restore from run $RESUME_RUN_ID"
    fi
    rm -rf "$D.restore"
  fi
  if [ ! -e "$D/$NAME.row.pkl.xz" ] && [ ! -e "$D/$NAME.ckpt.xz" ]; then
    read -r SEED_RUN SEED_ART < <(python $S0/jobs_s0.py seed "$NAME"; echo)
    if [ -n "${SEED_RUN:-}" ]; then
      rm -rf "$D.restore"
      if gh run download "$SEED_RUN" -R "$GITHUB_REPOSITORY" -n "$SEED_ART" -D "$D.restore" >/dev/null 2>&1; then
        cp -r "$D.restore"/. "$D"/ && echo "$NAME: started from $SEED_ART (run $SEED_RUN)"
      else
        echo "$NAME: could not fetch its seed artifact $SEED_ART from run $SEED_RUN"
        echo "$NAME seed-missing" >> "$ROOT/pack_exit.txt"
        rm -rf "$D.restore"
        continue
      fi
      rm -rf "$D.restore"
    fi
  fi
  if [ -e "$D/$NAME.row.pkl.xz" ]; then
    echo "$NAME: already done"
    echo "$NAME skip" >> "$ROOT/pack_exit.txt"
    continue
  fi
  read -r LAB POL SEED DAYS MEMKB OPTS < <(python $S0/jobs_s0.py spec "$NAME")
  log="$D/console_${GITHUB_RUN_ID:-local}_${GITHUB_RUN_ATTEMPT:-1}.log"
  echo "$NAME: pilot606.py $LAB $POL $SEED $DAYS hours=$HOURS $OPTS (cap ${MEMKB} kB)"
  (
    bash -c "ulimit -v $MEMKB; exec python out/twin6/checks/pilot606/pilot606.py $LAB $POL $SEED $DAYS $D hours=$HOURS $OPTS" \
      > "$log" 2>&1
    echo $? > "$D/.exit"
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
  tail -n 5 "$ROOT/$n"/console_"${GITHUB_RUN_ID:-local}"_"${GITHUB_RUN_ATTEMPT:-1}".log
done
cat "$ROOT/pack_exit.txt"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  sed 's/^/- /' "$ROOT/pack_exit.txt" >> "$GITHUB_STEP_SUMMARY"
fi
! awk '$2 != "0" && $2 != "3" && $2 != "skip" {bad=1} END {exit !bad}' "$ROOT/pack_exit.txt"
