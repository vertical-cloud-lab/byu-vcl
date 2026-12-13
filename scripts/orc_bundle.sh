#!/usr/bin/env bash
# Pack one folder of committed ORC data into a byte-reproducible tar (same bytes on any machine with GNU tar,
# for the same files), so a session can list its sha256 in a campaign's MANIFEST.csv and REVIEW.json before
# .github/workflows/orc-data.yml packs it again and publishes it.
# Usage: scripts/orc_bundle.sh <folder> <out.tar>   (prints "<sha256>  <out.tar>")
set -euo pipefail
dir=${1:?folder}; out=${2:?out.tar}
[ -d "$dir" ] || { echo "no folder $dir" >&2; exit 1; }
dir=$(cd "$dir" && pwd)
LC_ALL=C tar --sort=name --format=posix \
  --pax-option=exthdr.name=%d/PaxHeaders/%f,delete=atime,delete=ctime \
  --mtime='1970-01-01 00:00:00Z' --owner=0 --group=0 --numeric-owner --mode='a+rX,u+w,go-w' \
  -cf "$out" -C "$(dirname "$dir")" "$(basename "$dir")"
sha256sum "$out"
