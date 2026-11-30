# Sourced by the other scripts in this folder. Paths on the rented GPU computer, and how Unreal is started there.
#
# LPBF_WORK is the computer's persistent folder (/workspace on Higgsfield's Compute machines, /project on its
# Desktop ones: only what is under it survives a stop). Everything of ours goes under $LPBF_WORK/lpbf, and the
# engine under $LPBF_WORK/ue/UnrealEngine, so a second rental does not download or build anything again.
set -euo pipefail

if [[ -z "${LPBF_WORK:-}" ]]; then
  for d in /workspace /project "$HOME"; do
    if [[ -d "$d" && -w "$d" ]]; then LPBF_WORK="$d"; break; fi
  done
fi
export LPBF_WORK
ROOT="$LPBF_WORK/lpbf"
REPO="$ROOT/byu-vcl"
UNREAL_DIR="$REPO/lpbf-videos/unreal"
UE="${LPBF_UE:-$LPBF_WORK/ue/UnrealEngine}"
EDITOR="$UE/Engine/Binaries/Linux/UnrealEditor-Cmd"
PROJ="$ROOT/project"
BUNDLES="$ROOT/bundles"
FRAMES="$ROOT/frames"
OUT="$ROOT/out"
LOGS="$ROOT/logs"
RUN="$ROOT/run"
mkdir -p "$ROOT" "$BUNDLES" "$FRAMES" "$OUT" "$LOGS" "$RUN"
# shader and mesh caches under the persistent folder too
export UE-LocalDataCachePath="$LPBF_WORK/ue/ddc" 2>/dev/null || true

# UnrealEditor refuses to run as root. If we are root, everything Unreal runs as the user ue4 (made by setup.sh).
UE_USER="${LPBF_UE_USER:-ue4}"
as_ue() {
  if [[ "$(id -u)" == "0" ]]; then
    su "$UE_USER" -s /bin/bash -c "$*"
  else
    bash -c "$*"
  fi
}

# start NAME LOGFILE COMMAND...: run a long command detached, with its exit code left in $RUN/NAME.exit
start() {
  local name="$1" log="$2"; shift 2
  rm -f "$RUN/$name.exit"
  local cmd="$*"
  if [[ "$(id -u)" == "0" ]]; then
    chown -R "$UE_USER" "$ROOT" 2>/dev/null || true
    nohup su "$UE_USER" -s /bin/bash -c "$cmd; echo \$? > '$RUN/$name.exit'" >"$log" 2>&1 &
  else
    nohup bash -c "$cmd; echo \$? > '$RUN/$name.exit'" >"$log" 2>&1 &
  fi
  echo $! >"$RUN/$name.pid"
  echo "started $name (pid $!), log $log"
}
