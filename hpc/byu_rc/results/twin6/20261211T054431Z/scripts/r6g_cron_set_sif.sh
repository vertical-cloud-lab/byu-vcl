#!/bin/bash
# r6g_cron_set_sif.sh: replace this login node's twin6 cron lines with r6g_cron_lines_sif.txt's; the other lines stay
set -eo pipefail
lines=~/vcl_hpc/r6g_cron_lines_sif.txt
cur="$(mktemp)"; new="$(mktemp)"
crontab -l > "$cur" 2>/dev/null || true
cp "$cur" ~/vcl_hpc/logs/crontab.before-$(date -u +%Y%m%dT%H%M%SZ)
grep -v -- "# twin6-" "$cur" > "$new" || true
cat "$lines" >> "$new"
crontab "$new"
rm -f "$cur" "$new"
echo "crontab now has $(crontab -l | grep -c "# twin6-") twin6 lines and $(crontab -l | grep -vc "# twin6-") other lines"
