#!/bin/bash
# Fill this session's ledgers from the upload records, rebuild saves_copy_status.csv, commit and push.
#   bash hourly7.sh "commit message"
set -e
REPO=/home/runner/work/byu-vcl/byu-vcl
D=$REPO/vertical-lab/out/twin6/slices/orc-stop-20261225
T=$D/transfer; S=$D/scripts; L=/tmp/w/ledger
mkdir -p $T/uploads $T/lists7
NEW=""
for p in pack7a pack7b pack7c pack7d pack7e pack7f pack7g pack7h pack7i pack7j pack7k pack7l pack7m; do
  x=${p#pack}
  [ -f /tmp/g7/$p/MANIFEST.csv ] || continue
  J=$(ls /tmp/up/g${x}_box*.jsonl 2>/dev/null || true)
  if [ -n "$J" ]; then python3 -I $S/ledger.py /tmp/g7/$p/MANIFEST.csv $L/$p.MANIFEST.csv $J; else cp /tmp/g7/$p/MANIFEST.csv $L/$p.MANIFEST.csv; fi
  cp $L/$p.MANIFEST.csv $T/
  for j in $J; do cp $j $T/uploads/; done
  NEW="$NEW $T/$p.MANIFEST.csv"
done
cp /tmp/w/lists/pack7*.tsv $T/lists7/
python3 -I $S/resume_list.py $T/saves_copy_status.csv --saves $D/saves_20261230T1600Z.csv /tmp/w/rl/r6g_arms_saves.csv \
  --ledgers $T/pack2.MANIFEST.csv $T/pack3a.MANIFEST.csv $T/pack3b.MANIFEST.csv $T/pack3c.MANIFEST.csv $T/pack3d.MANIFEST.csv \
            $T/pack3e.MANIFEST.csv $T/pack3f.MANIFEST.csv $T/pack3g.MANIFEST.csv $T/pack6.MANIFEST.csv $NEW | tee /tmp/w/resume_out.txt
cd $REPO
git add -f $T/saves_copy_status.csv $T/lists7 $T/uploads $NEW $D/saves_20261230T1600Z.csv $D/keep_20261230T1600Z.json $S/*.py $S/*.sh $S/*.sbatch 2>/dev/null || true
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git commit -q -m "$1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Co-authored-by: Sterling G. Baird <45469701+sgbaird@users.noreply.github.com>"
for i in 1 2 3; do git pull -q --rebase origin claude/twin-round6 && git push -q origin HEAD:claude/twin-round6 && break; sleep 5; done
git log --oneline -1
