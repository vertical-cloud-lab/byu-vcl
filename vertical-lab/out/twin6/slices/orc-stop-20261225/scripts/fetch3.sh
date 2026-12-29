#!/bin/bash
# Fetch a pack's finished bundles (those its log reports as packed) to the runner, 4 scp streams; repeat until the
# pack's MANIFEST.csv exists, then fetch it. Usage: fetch3.sh PACK LOG DEST
P="$1"; LOG="$2"; D="$3"; R=vcl_hpc/runs/427-51741765495
mkdir -p "$D/bundles"
while true; do
  done_flag=$(ssh orc "bash -lc 'test -f ~/$R/$P/MANIFEST.csv && echo MANIFEST_READY'" 2>/dev/null | grep -c MANIFEST_READY)
  bases=$(ssh orc "bash -lc 'grep -o \"^packed [^:]*\" ~/$R/$LOG | cut -d\" \" -f2'" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -E "^[a-z0-9_]+-(job-[0-9]+|plan)\.[0-9TZ]+$")
  for b in $bases; do
    for f in $(ssh orc "bash -lc 'cd ~/$R/$P/bundles && ls $b.tar.zst $b.part*.tar.zst 2>/dev/null'" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -E "\.tar\.zst$"); do
      [ -f "$D/bundles/$f" ] || echo "$f"
    done
  done | xargs -r -P 4 -I{} scp -q "orc:$R/$P/bundles/{}" "$D/bundles/{}"
  if [ "$done_flag" = 1 ]; then
    scp -q "orc:$R/$P/MANIFEST.csv" "orc:$R/$P/problems.txt" "$D/"; echo "fetched all of $P"; break
  fi
  sleep 30
done
