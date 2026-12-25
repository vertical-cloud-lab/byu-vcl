#!/bin/bash
# End of session: pack3f ledger, resume list, pack table, transfer README.  bash finish.sh "PARTIAL TEXT"
set -e
O=/tmp/orcs; L=/tmp/ledger; D=$(git rev-parse --show-toplevel)/vertical-lab/out/twin6/slices/orc-stop-20261225
python3 -I $O/ledger.py /tmp/g3f/MANIFEST.csv $L/pack3f.MANIFEST.csv /tmp/up/g3f_box.jsonl /tmp/up/g3f_od0.jsonl /tmp/up/g3f_od1.jsonl
cp $L/pack3f.MANIFEST.csv $D/transfer/
for f in g3f_box g3f_od0 g3f_od1; do test -f /tmp/up/$f.jsonl && cp /tmp/up/$f.jsonl $D/transfer/uploads/; done
python3 -I $O/resume_list.py $D/transfer/saves_copy_status.csv --saves $D/saves_20261225T1143Z.csv /tmp/rl/r6g_arms_saves.csv \
  --ledgers $L/pack2.MANIFEST.csv $L/pack3a.MANIFEST.csv $L/pack3b.MANIFEST.csv $L/pack3c.MANIFEST.csv $L/pack3d.MANIFEST.csv \
            $L/pack3e.MANIFEST.csv $L/pack3f.MANIFEST.csv $L/pack3g.MANIFEST.csv $L/pack6.MANIFEST.csv > /tmp/fin/resume_out.txt
cat /tmp/fin/resume_out.txt | tail -14
python3 -I $O/packtable.py \
  "pack1=$L/pack1.MANIFEST.csv:16710316:group 1: every file but the saves, 11 plans" \
  "pack4=$L/pack4.MANIFEST.csv:16711699:group 1 for \`r6g_arms\` (s10's plan), packed while s10 ran" \
  "pack5=$L/pack5.MANIFEST.csv:16713077:group 1 for \`r6g_arms\` after s10 finished" \
  "pack2=$L/pack2.MANIFEST.csv:16710707:group 2: every save of saas_orc, saas_max, saas_bofn to 07:36 UTC" \
  "pack3g=$L/pack3g.MANIFEST.csv:16714465:group 2: the saas_max saves made since (to 11:14 UTC)" \
  "pack3a=$L/pack3a.MANIFEST.csv:16711165:group 3: each stopped-plan run's newest save at 07:57 UTC" \
  "pack3b=$L/pack3b.MANIFEST.csv:16712596:group 3: the saves the ended tasks made, to 09:21 UTC" \
  "pack3c=$L/pack3c.MANIFEST.csv:16713291:group 3: decade_pkgfn3's last save (09:21 UTC)" \
  "pack6=$L/pack6.MANIFEST.csv:16713115:group 3: r6g_arms's day-1446 save (s10)" \
  "pack3d=$L/pack3d.MANIFEST.csv:16713369:group 3: each tier3_orc and tier5_orc run's newest save" \
  "pack3e=$L/pack3e.MANIFEST.csv:16713511:group 3: each tier4_orc run's newest save" \
  "pack3f=$L/pack3f.MANIFEST.csv:16713944:group 3: each tier2_orc run's newest save" > /tmp/fin/packtable.md
cat /tmp/fin/packtable.md
python3 -I $O/fill_transfer.py $D/transfer/README.md /tmp/fin/resume_out.txt /tmp/fin/packtable.md 11:43 1,956 869.7 229.5 "$1"
