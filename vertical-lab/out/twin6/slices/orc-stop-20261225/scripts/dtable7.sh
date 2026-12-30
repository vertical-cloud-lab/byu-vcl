#!/bin/bash
# ORC session 427-52681185319's data table: datatable7.py over the 13 ledgers (hourly7.sh's output) and the original manifests
L=/tmp/w/ledger; G=/tmp/g7
args=()
while IFS='|' read -r p what; do args+=("$p=$L/$p.MANIFEST.csv:$G/$p/MANIFEST.csv:$what"); done <<'LIST'
pack7a|the 34 saves made after 11:43 UTC on 25 Dec (priority 1)
pack7b|priority 3: tier1b_orc
pack7c|priority 3: bound_max
pack7d|priority 3: decade_bofn3, decade_pkgfn3
pack7e|priority 3: tier2_orc–tier5_orc
pack7f|priority 4, part 1 of 8
pack7g|priority 4, part 2
pack7h|priority 4, part 3 (19 bundles on Box as `pack7h.<name>`)
pack7i|priority 4, part 4
pack7j|priority 4, part 5
pack7k|priority 4, part 6
pack7l|priority 4, part 7
pack7m|priority 4, part 8
LIST
python3 -I $(dirname "$0")/datatable7.py "${args[@]}"
