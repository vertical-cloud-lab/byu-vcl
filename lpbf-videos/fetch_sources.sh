#!/usr/bin/env bash
# Fetches the three trees these videos are built from, at pinned commits, into .sources/ (git-ignored).
# Nothing from them is copied into this folder: the scripts import them where they are.
#
#   ./fetch_sources.sh
#
#   .sources/vertical-lab   byu-vcl PR 318 (claude/issue-303-20261103-1736): the PyVista pipeline, UR12e + MiR250
#   .sources/lab-tour       byu-vcl PR 441 (claude/issue-434-20261129-0336): docs/lab-tour, the CB154 model
#   .sources/desktop-lpbf   digital-alloy-lab PR 266 (claude/issue-260-20261113-2332): the printer's CAD
#
# Then: (cd .sources/lab-tour && npm ci) && node export_cb154.mjs .sources/lab-tour .cache/cb154.json
#       python -m lpbfvid.build_printer
set -euo pipefail
cd "$(dirname "$0")"

VLAB_SHA=3b1c730ef7836106547a4c3010ee4d7e6790d778       # byu-vcl, PR 318, 2026-12-05
TOUR_SHA=afa65c637ef463d3975547659907600ffe7953c9       # byu-vcl, PR 441, 2026-11-30: kept. At 7088cce (2026-12-05) CB154 is
                                                        # rebuilt from the 30 November walk (README: "PR 441's new room")
DAL_SHA=61c286c5f133170b100a91d36a87404ca5798e33        # digital-alloy-lab, PR 266, 2026-12-05
BYU=https://github.com/vertical-cloud-lab/byu-vcl.git
DAL=https://github.com/vertical-cloud-lab/digital-alloy-lab.git

# sparse(url, sha, dir-in-repo, clone-dir): a blob-less, sparse clone of one directory at one commit
# Any further arguments are extra sparse patterns, e.g. one file under out/ that a module loads.
sparse() {
  local url=$1 sha=$2 sub=$3 dst=$4
  if [[ ! -d "$dst/.git" ]]; then
    git clone --quiet --filter=blob:none --no-checkout "$url" "$dst"
  fi
  git -C "$dst" sparse-checkout set --no-cone "/$sub/" '!'"/$sub/out/" "${@:5}"
  git -C "$dst" fetch --quiet --depth=1 origin "$sha"
  git -C "$dst" checkout --quiet "$sha"
}

mkdir -p .sources/.clones
# atom_cams.add_units (video 4: the rePowder with DAL PR 189's three camera units and their screens) loads its
# tessellation from out/, which is otherwise left out
sparse "$BYU" "$VLAB_SHA" vertical-lab .sources/.clones/pr318 /vertical-lab/out/atom/cams_dal189_parts.npz
sparse "$BYU" "$TOUR_SHA" docs/lab-tour .sources/.clones/pr441
sparse "$DAL" "$DAL_SHA" desktop-lpbf .sources/.clones/dal266
ln -sfn .clones/pr318/vertical-lab .sources/vertical-lab
ln -sfn .clones/pr441/docs/lab-tour .sources/lab-tour
ln -sfn .clones/dal266/desktop-lpbf .sources/desktop-lpbf
echo "vertical-lab  $(git -C .sources/.clones/pr318 rev-parse --short=7 HEAD)"
echo "lab-tour      $(git -C .sources/.clones/pr441 rev-parse --short=7 HEAD)"
echo "desktop-lpbf  $(git -C .sources/.clones/dal266 rev-parse --short=7 HEAD)"
