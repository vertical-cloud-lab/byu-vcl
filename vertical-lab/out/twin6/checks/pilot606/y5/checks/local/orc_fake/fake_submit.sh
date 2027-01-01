#!/bin/bash
# PR 606, five years (simulated): orc606.sh submit against a fake Slurm, on a runner (2027-01-01). Nothing reaches
# ORC: sbatch, squeue, sinfo, module and conda are stubs on PATH, and Y5 is a temporary directory whose tree is this
# checkout. Run from anywhere: bash fake_submit.sh [PYTHON]. Prints what submit skipped and how many links it sent,
# for FIT_MAX gate and then 1000, with one run in each state submit must skip.
set -euo pipefail
PYBIN="$(dirname "$(readlink -f "${1:-$(command -v python3)}")")"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(git -C "$HERE" rev-parse --show-toplevel)"
ORC="$REPO/vertical-lab/out/twin6/checks/pilot606/y5/orc/orc606.sh"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/y5/runs" "$T/y5/logs"
ln -s "$REPO" "$T/y5/tree"
git -C "$REPO" rev-parse HEAD > "$T/y5/commit"
cat > "$T/bin/sbatch" <<'S'
#!/bin/bash
echo "$NAME" >> "$FAKE_LOG"; echo "Submitted batch job $RANDOM"
S
cat > "$T/bin/squeue" <<'S'
#!/bin/bash
printf 'y5-606 %s\n' $FAKE_QUEUED
S
printf '#!/bin/bash\necho 3-00:00:00\n' > "$T/bin/sinfo"
printf '#!/bin/bash\nexit 0\n' > "$T/bin/module"
printf '#!/bin/bash\nexit 0\n' > "$T/bin/conda"
chmod +x "$T/bin/"*
export PATH="$T/bin:$PYBIN:$PATH" Y5="$T/y5" FAKE_LOG="$T/sent.txt"
# the runs and their states, from the ORC list itself
names=($(cd "$REPO/vertical-lab" && python out/twin6/checks/pilot606/y5/orc/orc606.py runs --fit-max gate \
        | python -c 'import json,sys; [print(json.loads(l)["name"]) for l in sys.stdin if not json.loads(l)["tail"]]'))
fin=${names[0]}; que=${names[1]}; gat=${names[2]}; ref=${names[3]}; bad=${names[4]}
for n in "$fin" "$gat" "$ref" "$bad"; do mkdir -p "$Y5/runs/$n"; done
touch "$Y5/runs/$fin/$fin.row.pkl.xz"                                              # finished
echo '{"status": "stopped", "day": 470.0, "gate": 470.0}' > "$Y5/runs/$gat/$gat.status.json"   # held at the gate
touch "$Y5/runs/$ref/.refused"                                                     # refused by its pin (exit 4)
for i in 1 2 3; do echo '{"event": "end", "rc": "1"}' >> "$Y5/runs/$bad/links.jsonl"; done     # 3 failed links
export FAKE_QUEUED="$que"                                                          # queued
echo "finished $fin | queued $que | at the gate $gat | refused $ref | 3 failed links $bad"
for fm in gate 1000; do
    : > "$FAKE_LOG"
    echo "=== submit $fm"
    bash "$ORC" submit "$fm" 2>&1 | grep -v "gate checkpoint isn't imported" | sed "s#$T#T#g"
    echo "tails skipped (gate checkpoint not imported): $(bash "$ORC" submit "$fm" 2>&1 | grep -c "gate checkpoint isn't imported" || true)"
    echo "sent: $(sort -u "$FAKE_LOG" | wc -l) distinct runs (twice: the tails line reruns submit); gate run sent: $(grep -cx "$gat" "$FAKE_LOG" || true); refused run sent: $(grep -cx "$ref" "$FAKE_LOG" || true)"
done
