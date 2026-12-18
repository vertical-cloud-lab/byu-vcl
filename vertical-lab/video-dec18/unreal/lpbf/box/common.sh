# Sourced by the other scripts in this folder. Paths on the rented GPU computer, and how Unreal is started there.
#
# LPBF_WORK is the computer's working folder: /workspace on the rented GPU machines PR 488 used (382 GB free on
# 2026-11-30). Everything of ours goes under $LPBF_WORK/lpbf and the engine under $LPBF_WORK/ue/UnrealEngine.
# Nothing under it was promised to survive a stop, but it has (2026-11-30, 2026-12-01): the next rental of the same
# kind of computer found it as it was left, engine included. encode.sh copies results to /outputs all the same.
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
# an engine that something else installed (a rented machine's own Unreal set-up): engine.sh --find records where it is
if [[ -z "${LPBF_UE:-}" && -s "$ROOT/ue_path" ]]; then
  UE="$(<"$ROOT/ue_path")"
fi
EDITOR="$UE/Engine/Binaries/Linux/UnrealEditor-Cmd"
# LPBF_PROJ: another copy of the project, for a chain that runs beside the first (chain.sh --lane)
PROJ="${LPBF_PROJ:-$ROOT/project}"
BUNDLES="$ROOT/bundles"
FRAMES="$ROOT/frames"
OUT="$ROOT/out"
LOGS="$ROOT/logs"
RUN="$ROOT/run"
mkdir -p "$ROOT" "$BUNDLES" "$FRAMES" "$OUT" "$LOGS" "$RUN"
# Unreal's shader and mesh cache under the persistent folder too. The variable's name has a hyphen in it, which
# a shell cannot export, so it is passed with env(1) on each Unreal command line.
DDC="$LPBF_WORK/ue/ddc"
mkdir -p "$DDC" 2>/dev/null || true
UE_ENV="env UE-LocalDataCachePath=$DDC"
UE_FLAGS="-RenderOffscreen -unattended -nosplash -nosound -nopause -stdout -FullStdOutLogOutput ${UE_EXTRA_FLAGS:-}"

# UnrealEditor refuses to run as root. If we are root, everything Unreal runs as the user ue4 (made by setup.sh).
UE_USER="${LPBF_UE_USER:-ue4}"

# start NAME LOGFILE COMMAND: run a long command detached, with its exit code left in $RUN/NAME.exit
start() {
  local name="$1" log="$2"; shift 2
  local cmd="$*"
  local done_file="${RUN:?}/${name:?}.exit"
  : >"$log"
  if [[ -e "$done_file" ]]; then mv -f "$done_file" "$done_file.prev"; fi
  if [[ "$(id -u)" == "0" ]]; then
    chown -R "$UE_USER" "$ROOT" "$DDC" 2>/dev/null || true
    nohup su "$UE_USER" -s /bin/bash -c "$cmd; echo \$? > '$done_file'" >>"$log" 2>&1 &
  else
    nohup bash -c "$cmd; echo \$? > '$done_file'" >>"$log" 2>&1 &
  fi
  echo $! >"$RUN/$name.pid"
  echo "started $name (pid $!), log $log"
}
