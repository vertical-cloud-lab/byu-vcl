#!/bin/bash
# PR 427's ORC session 427-51741765495, group 2: every kept and live save of saas_orc, saas_max and saas_bofn, packed
# scrubbed (same-length, so each pickle still loads) by PR 566's twin_archive.py, then deep-scanned for node names,
# the login host and e-mail addresses too. Read-only on the plans.
#SBATCH --job-name=twin6-pack2
#SBATCH --partition=m12
#SBATCH --exclude=m12-2-25
#SBATCH --time=04:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G
#SBATCH --output=pack2_%j.out
set -eo pipefail
S="$HOME/vcl_hpc/runs/427-51741765495"
HERE="$HOME/vcl_hpc/orc-sif/hpc/byu_rc"
echo "pack2 at $(date -u +%FT%TZ)"
python3 "$HERE/twin_archive.py" inventory "$S/inv_all2.json"
python3 "$S/filter_inv.py" "$S/inv_all2.json" "$S/inv_g2.json" saves saas_orc saas_max saas_bofn
PACK_WORKERS=8 python3 "$HERE/twin_archive.py" pack "$S/inv_g2.json" "$S/pack2" --env "$S/env"
PACK_WORKERS=8 python3 "$S/deepscan.py" "$S/inv_g2.json" "$S/deepscan2.json"
echo "done at $(date -u +%FT%TZ): $(ls "$S/pack2/bundles" | wc -l) bundles, $(du -sb "$S/pack2/bundles" | cut -f1) bytes"
