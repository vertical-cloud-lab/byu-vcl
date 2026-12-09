#!/usr/bin/env bash
# Puts Unreal Engine where the other scripts look for it, or finds one that is already installed.
#
#   bash engine.sh /path/Linux_Unreal_Engine_5.x.y.zip    unpack Epic's Linux build (downloaded in the remote
#                                                         desktop's browser after signing in to Epic there)
#   bash engine.sh --find                                 look for an installed engine and remember its path
#   bash engine.sh                                        say which engine is in use, and point the project at it
#
# Unpacking runs detached and logs to logs/engine.log: check with status.sh. Nothing here signs in anywhere.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HERE/common.sh"
case "${1:-}" in
  --find)
    hit="$(find / -xdev -maxdepth 8 -type f -name UnrealEditor-Cmd -path '*Engine/Binaries/Linux*' 2>/dev/null | head -1 || true)"
    if [[ -z "$hit" ]]; then echo "engine: no UnrealEditor-Cmd found"; exit 1; fi
    echo "${hit%/Engine/Binaries/Linux/UnrealEditor-Cmd}" >"$ROOT/ue_path"
    ;;
  "")
    ;;
  *)
    zip="$1"
    [[ -f "$zip" ]] || { echo "engine: no file $zip"; exit 1; }
    mkdir -p "$LPBF_WORK/ue/UnrealEngine"
    # start() unpacks as ue4 when this is root, so the folder has to be ue4's (2026-12-01: left as root's, every one
    # of the zip's 299,956 files was refused and unzip ended with exit 50)
    if [[ "$(id -u)" == "0" ]]; then chown "$UE_USER" "$LPBF_WORK/ue" "$LPBF_WORK/ue/UnrealEngine"; fi
    if [[ -e "$ROOT/ue_path" ]]; then mv -f "$ROOT/ue_path" "$ROOT/ue_path.prev"; fi
    start engine "$LOGS/engine.log" "cd '$LPBF_WORK/ue/UnrealEngine' && unzip -q -o '$zip' && echo unpacked"
    exit 0
    ;;
esac
source "$HERE/common.sh"
if [[ ! -x "$EDITOR" ]]; then
  echo "engine: not installed yet (no $EDITOR)"
  exit 1
fi
echo "engine: $UE"
v="$UE/Engine/Build/Build.version"
if [[ -f "$v" ]]; then
  python3 - "$v" "$PROJ/Lpbf.uproject" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
print("engine: version %s.%s.%s" % (d["MajorVersion"], d["MinorVersion"], d["PatchVersion"]))
p = json.load(open(sys.argv[2]))
p["EngineAssociation"] = "%s.%s" % (d["MajorVersion"], d["MinorVersion"])
json.dump(p, open(sys.argv[2], "w"), indent="\t")
print("engine: project set to engine", p["EngineAssociation"])
PY
fi
