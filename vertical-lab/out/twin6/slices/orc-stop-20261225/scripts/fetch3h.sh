#!/bin/bash
# (fetch3h: remembers what it fetched in DEST/fetched.txt, so a bundle deleted after upload is not fetched again.)
# Fetch a pack's finished bundles (those its log reports as packed) to the runner, 4 scp streams, at most 4 bundles a
# round and none while the runner has 14 GB free or less (bundles are at most 5 GB). Stops once the pack's MANIFEST.csv
# exists and every bundle is here, then fetches MANIFEST.csv and problems.txt. Usage: fetch3g.sh PACK LOG DEST
P="$1"; LOG="$2"; D="$3"; R=vcl_hpc/runs/427-51741765495
mkdir -p "$D/bundles"
while true; do
  done_flag=$(ssh orc "bash -lc 'test -f ~/$R/$P/MANIFEST.csv && echo MANIFEST_READY'" 2>/dev/null | grep -c MANIFEST_READY)
  bases=$(ssh orc "bash -lc 'grep -o \"^packed [^:]*\" ~/$R/$LOG | cut -d\" \" -f2'" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -E "^[a-z0-9_]+-(job-[0-9]+|plan)\.[0-9TZ]+$")
  missing=""
  for b in $bases; do
    for f in $(ssh orc "bash -lc 'cd ~/$R/$P/bundles && ls $b.tar.zst $b.part*.tar.zst 2>/dev/null'" 2>/dev/null | sed 's/\x1b\[[0-9;]*m//g' | grep -E "\.tar\.zst$"); do
      grep -qxF "$f" "$D/fetched.txt" 2>/dev/null || [ -f "$D/bundles/$f" ] || missing="$missing $f"
    done
  done
  free=$(df --output=avail -B1G / | tail -1)
  if [ -n "$missing" ] && [ "$free" -gt 14 ]; then
    printf '%s\n' $missing | head -n 4 | xargs -r -P 4 -I{} sh -c 'scp -q "orc:$0/{}" "$1/bundles/{}.part" && mv "$1/bundles/{}.part" "$1/bundles/{}" && echo "{}" >> "$1/fetched.txt"' "$R/$P/bundles" "$D"
    continue
  fi
  if [ "$done_flag" = 1 ] && [ -z "$missing" ]; then
    scp -q "orc:$R/$P/MANIFEST.csv" "orc:$R/$P/problems.txt" "$D/"; echo "fetched all of $P"; break
  fi
  sleep 30
done
