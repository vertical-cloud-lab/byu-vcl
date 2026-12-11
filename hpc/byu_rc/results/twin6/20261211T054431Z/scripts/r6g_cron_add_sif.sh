#!/bin/bash
# cron_add.sh PLAN... : add round 6g's cron line (in the image) for each named plan to this login node's crontab, once
set -eo pipefail
lines=~/vcl_hpc/r6g_cron_lines_sif.txt
mkdir -p ~/vcl_hpc/logs
cur="$(mktemp)"; new="$(mktemp)"
crontab -l > "$cur" 2>/dev/null || true
[ -f ~/vcl_hpc/logs/crontab.before-r6g ] || cp "$cur" ~/vcl_hpc/logs/crontab.before-r6g
cp "$cur" "$new"
for p in "$@"; do
    l="$(grep -E "# twin6-$p\$" "$lines")"
    [ -n "$l" ] || { echo "no line for $p"; exit 1; }
    if grep -qF -- "# twin6-$p" "$cur"; then echo "$p: already in the crontab"; else echo "$l" >> "$new"; echo "$p: added"; fi
done
crontab "$new"
rm -f "$cur" "$new"
echo "crontab now has $(crontab -l | grep -c '# twin6-') twin6 lines and $(crontab -l | grep -vc '# twin6-') other lines"
