#!/usr/bin/env bash
# Prepares a rented GPU computer for the Unreal renders of byu-vcl issue 444. Safe to run again.
#
#   curl -fsSL https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/REF/lpbf-videos/unreal/box/setup.sh | bash -s -- REF
#
# REF is the full commit hash (or a branch) of byu-vcl to use. It installs the packages Unreal's Linux editor needs, makes
# the user ue4 if this is root (the editor will not run as root), fetches lpbf-videos/unreal from the public repo
# at REF, lays out the Unreal project, and prints what the computer has. It signs in to nothing and needs no token.
set -euo pipefail
REF="${1:?usage: setup.sh REF}"
REPO_URL="https://github.com/vertical-cloud-lab/byu-vcl.git"
if [[ -z "${LPBF_WORK:-}" ]]; then
  for d in /workspace /project "$HOME"; do
    if [[ -d "$d" && -w "$d" ]]; then LPBF_WORK="$d"; break; fi
  done
fi
export LPBF_WORK
ROOT="$LPBF_WORK/lpbf"
mkdir -p "$ROOT/logs"
SUDO=""
if [[ "$(id -u)" != "0" ]] && command -v sudo >/dev/null && sudo -n true 2>/dev/null; then SUDO="sudo -n"; fi

if [[ "$(id -u)" == "0" || -n "$SUDO" ]]; then
  export DEBIAN_FRONTEND=noninteractive
  # the list is Epic's for Ubuntu 22.04; on 24.04 some names carry a t64 suffix, so each is tried both ways
  PKGS="ca-certificates curl git unzip zstd pigz procps psmisc xdg-user-dirs shared-mime-info xkb-data xfonts-base
        libvulkan1 vulkan-tools libnss3 libnspr4 libgbm1 libasound2 libatk1.0-0 libatk-bridge2.0-0 libcairo2
        libfontconfig1 libfreetype6 libpango-1.0-0 libpangocairo-1.0-0 libsm6 libxcomposite1 libxcursor1 libxdamage1
        libxi6 libxkbcommon-x11-0 libxrandr2 libxrender1 libxss1 libxtst6 libxv1 libglu1-mesa libegl1 libgl1 libgles2
        ffmpeg python3"
  $SUDO apt-get update -qq >"$ROOT/logs/apt.log" 2>&1 || true
  WANT=""
  for p in $PKGS; do
    if apt-cache show "$p" >/dev/null 2>&1; then WANT="$WANT $p"
    elif apt-cache show "${p}t64" >/dev/null 2>&1; then WANT="$WANT ${p}t64"
    else echo "setup: no package $p here" >>"$ROOT/logs/apt.log"; fi
  done
  # shellcheck disable=SC2086
  $SUDO apt-get install -y -qq --no-install-recommends $WANT >>"$ROOT/logs/apt.log" 2>&1 \
    || echo "setup: apt-get install had errors, see $ROOT/logs/apt.log"
fi
if [[ "$(id -u)" == "0" ]] && ! id ue4 >/dev/null 2>&1; then
  useradd -m -u 1000 -s /bin/bash ue4 2>/dev/null || useradd -m -s /bin/bash ue4
fi

# lpbf-videos/unreal at REF, and nothing else of the repo. REF must be a full commit hash or a branch: GitHub does
# not serve abbreviated hashes to a fetch. The work folder can carry a tree from an earlier rental owned by ue4, which
# git refuses to touch as root ("dubious ownership"), hence safe.directory.
git config --global --add safe.directory '*' 2>/dev/null || true
if [[ ! -d "$ROOT/byu-vcl/.git" ]]; then
  git clone --quiet --filter=blob:none --no-checkout "$REPO_URL" "$ROOT/byu-vcl"
  git -C "$ROOT/byu-vcl" sparse-checkout set --no-cone "/lpbf-videos/unreal/"
fi
git -C "$ROOT/byu-vcl" fetch --quiet --depth=1 origin "$REF"
git -C "$ROOT/byu-vcl" checkout --quiet FETCH_HEAD
echo "setup: byu-vcl at $(git -C "$ROOT/byu-vcl" rev-parse --short=7 HEAD)"

# the Unreal project: config from the repo, content made by build_scene.py
mkdir -p "$ROOT/project"
cp -r "$ROOT/byu-vcl/lpbf-videos/unreal/ue/project/." "$ROOT/project/"
if [[ "$(id -u)" == "0" ]]; then chown -R ue4 "$ROOT"; fi

echo "setup: work folder $LPBF_WORK"
echo "setup: $(nproc) CPUs, $(free -g | awk 'NR==2 {print $2}') GiB RAM, $(df -BG --output=avail "$LPBF_WORK" | tail -1 | tr -d ' ') free on $LPBF_WORK"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null | sed 's/^/setup: GPU /' || echo "setup: no nvidia-smi"
if command -v vulkaninfo >/dev/null; then
  vulkaninfo --summary 2>/dev/null | grep -E "deviceName|deviceType" | sed 's/^ */setup: vulkan /' | head -6 || true
fi
if command -v ffmpeg >/dev/null; then echo "setup: ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')"; else echo "setup: NO ffmpeg"; fi
echo "setup: done"
