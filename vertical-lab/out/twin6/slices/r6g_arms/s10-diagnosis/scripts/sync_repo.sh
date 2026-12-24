#!/bin/bash
# Copy the diagnosis's scripts, stack samples and logs into the repository folder next to the write-up (no checkpoint,
# no training-data pickles), and fill the write-up's measured tables from them.
set -e
R=/home/runner/work/byu-vcl/byu-vcl/vertical-lab
D=$R/out/twin6/slices/r6g_arms/s10-diagnosis
mkdir -p $D/scripts $D/stacks $D/data
cp /tmp/s10/scripts/*.py /tmp/s10/scripts/*.sh $D/scripts/
cp /tmp/s10/dumps/*.txt $D/stacks/
[ -f /tmp/s10/dumps/cpu.tsv ] && cp /tmp/s10/dumps/cpu.tsv $D/stacks/
for f in fit_n3150_print0.jsonl fit_n3150_print0_warm.jsonl probe_n3150.jsonl probe_n4095.jsonl cpu_speeds.json gpcheck_match.json busy_slowdown.json fits_vs_charge.json run.log run_start.txt \
         refits_by_seed.json s10_partial.json seed_by_arm.json paired_s10.json; do
  [ -f /tmp/s10/$f ] && cp /tmp/s10/$f $D/data/
done
xz -9 -T1 -c /tmp/s10/instr.jsonl > $D/data/instr.jsonl.xz
cp /tmp/s10/repo_staging/README.md $D/README.md
python3 /tmp/s10/scripts/plot_stall.py /tmp/s10/dumps $D/stall.png
python3 /tmp/s10/scripts/fill_doc.py /tmp/s10/doc_template.md $R/out/twin6/slices/r6g_arms/s10-diagnosis.md
du -sh $D; ls $D/stacks | wc -l
