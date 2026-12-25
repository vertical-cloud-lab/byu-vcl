#!/bin/bash
L=/tmp/ledger
python3 -I /tmp/orcs/datatable.py \
  "pack1=$L/pack1.MANIFEST.csv:/tmp/g1/pack1/MANIFEST.csv:group 1, every file but the saves (11 plans):batch 1 (re-wrapped, one bundle a plan)" \
  "pack4=$L/pack4.MANIFEST.csv:/tmp/g4/pack4/MANIFEST.csv:group 1 for r6g_arms, packed while s10 ran:superseded by pack5" \
  "pack5=$L/pack5.MANIFEST.csv:/tmp/g5/MANIFEST.csv:group 1 for r6g_arms after s10 finished:batch 1" \
  "pack2=$L/pack2.MANIFEST.csv:/tmp/g2/MANIFEST.csv:group 2, every SAAS save to 07:36 UTC:saas_orc's in batch 1; the rest batch 2 (planned)" \
  "pack3g=$L/pack3g.MANIFEST.csv:/tmp/g3g/MANIFEST.csv:group 2, the saas_max saves made since:batch 2 (planned)" \
  "pack3a=$L/pack3a.MANIFEST.csv:/tmp/g3a/MANIFEST.csv:group 3, stopped plans' newest saves at 07:57 UTC:–" \
  "pack3b=$L/pack3b.MANIFEST.csv:/tmp/g3b/MANIFEST.csv:group 3, the ended tasks' saves to 09:21 UTC:–" \
  "pack3c=$L/pack3c.MANIFEST.csv:/tmp/g3c/MANIFEST.csv:group 3, decade_pkgfn3's last save:–" \
  "pack6=$L/pack6.MANIFEST.csv:/tmp/g6/MANIFEST.csv:group 3, r6g_arms's day-1446 save:–" \
  "pack3d=$L/pack3d.MANIFEST.csv:/tmp/g3d/MANIFEST.csv:group 3, tier3 and tier5 newest saves:–" \
  "pack3e=$L/pack3e.MANIFEST.csv:/tmp/g3e/MANIFEST.csv:group 3, tier4 newest saves:–" \
  "pack3f=$L/pack3f.MANIFEST.csv:/tmp/g3f/MANIFEST.csv:group 3, tier2 newest saves:–"
