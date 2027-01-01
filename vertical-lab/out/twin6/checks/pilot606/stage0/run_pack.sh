#!/bin/bash
# PR 606 stage 0: one hosted job's work, a pack of runs at once, two by default, one per physical core (jobs_s0.py). Run from vertical-lab:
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
# 0 finished, 3 stopped and saved, skip already done, pin-mismatch or restore-error refused, anything else raised).
# Exits 1 if any run raised or was refused.
#
# The pin (TWIN_PIN, the workflow's ``pin`` input) is written to NAME/pin.txt when a run starts, and a run saved under
# one pin is not carried on under another (pin-mismatch): its rows would mix two sets of floating-point kernels. A
# legacy=1 run (the pilot's own, carried on) always gets the pilot's TWIN_PIN=portable, which the pilot imported too
# late to take effect (repro.STATE["late"]).
# Everything it runs is simulated.
set -u
ROOT=$1; HOURS=$2; shift 2
TMO=$(python -c "print(int(float('$HOURS') * 3600 + 3000))")
S0=out/twin6/checks/pilot606/stage0
mkdir -p "$ROOT"
: > "$ROOT/pack_exit.txt"
pids=(); names=()
for NAME in "$@"; do
  [ -n "$NAME" ] || continue
  D="$ROOT/$NAME"
  mkdir -p "$D"
  if [ -n "${RESUME_RUN_ID:-}" ] && [ ! -e "$D/$NAME.row.pkl.xz" ]; then
    # a missing artifact (a run the previous dispatch didn't have) starts fresh; any other failure to download is
    # retried and then refuses the run (restore-error), so that a passing network fault can't restart a run from day 0
    got=""
    for try in 1 2 3; do
      rm -rf "$D.restore"
      if gh run download "$RESUME_RUN_ID" -R "$GITHUB_REPOSITORY" -n "stage0-$NAME" -D "$D.restore" > "$D.restore.err" 2>&1; then
        got=yes; break
      fi
      if grep -qi "no artifact matches\|no valid artifacts\|not found" "$D.restore.err"; then
        got=none; break
      fi
      sleep $((20 * try))
    done
    if [ "$got" = yes ]; then
      cp -r "$D.restore"/. "$D"/ && echo "$NAME: restored from run $RESUME_RUN_ID"
    elif [ "$got" = none ]; then
      echo "$NAME: no artifact stage0-$NAME in run $RESUME_RUN_ID; starting fresh"
    else
      echo "$NAME: could not download stage0-$NAME from run $RESUME_RUN_ID:"; tail -n 3 "$D.restore.err"
      echo "$NAME restore-error" >> "$ROOT/pack_exit.txt"
      rm -rf "$D.restore" "$D.restore.err"
      continue
    fi
    rm -rf "$D.restore" "$D.restore.err"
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
  PIN=${TWIN_PIN:-off}
  case " $OPTS " in *" legacy=1 "*) PIN=portable;; esac
  if [ -e "$D/pin.txt" ] && [ "$(cat "$D/pin.txt")" != "$PIN" ]; then
    echo "$NAME: saved under TWIN_PIN=$(cat "$D/pin.txt"), not carried on under TWIN_PIN=$PIN"
    echo "$NAME pin-mismatch" >> "$ROOT/pack_exit.txt"
    continue
  fi
  echo "$PIN" > "$D/pin.txt"
  log="$D/console_${GITHUB_RUN_ID:-local}_${GITHUB_RUN_ATTEMPT:-1}.log"
  echo "$NAME: pilot606.py $LAB $POL $SEED $DAYS hours=$HOURS $OPTS (cap ${MEMKB} kB, TWIN_PIN=$PIN)"
  # the run stops itself at HOURS (at an hour's step) and saves every hour of wall time (save_every); a step still
  # going at HOURS + 50 minutes is ended (timeout) so that the job can still upload: the run then loses only the time
  # since its last save, and its last checkpoint is carried on (exit 3)
  (
    TWIN_PIN=$PIN timeout -k 60 "$TMO" bash -c "ulimit -v $MEMKB; exec python out/twin6/checks/pilot606/pilot606.py $LAB $POL $SEED $DAYS $D hours=$HOURS $OPTS" \
      > "$log" 2>&1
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
  tail -n 5 "$ROOT/$n"/console_"${GITHUB_RUN_ID:-local}"_"${GITHUB_RUN_ATTEMPT:-1}".log
done
cat "$ROOT/pack_exit.txt"
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  sed 's/^/- /' "$ROOT/pack_exit.txt" >> "$GITHUB_STEP_SUMMARY"
fi
! awk '$2 != "0" && $2 != "3" && $2 != "skip" {bad=1} END {exit !bad}' "$ROOT/pack_exit.txt"
