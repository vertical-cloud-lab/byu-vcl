#!/bin/bash
# One extra --locals dump of the worker (PID $1) into the dumps directory, and the GP fit's state from it: the time,
# the worker's CPU seconds, the node and rows (BOFN.fit), BoTorch's attempt, L-BFGS-B's iterations and its last f.
f=/tmp/s10/dumps/extra_$(date -u +%H%M%S)_locals.txt
cpu=$(awk '{print ($14+$15)/100}' /proc/$1/stat)
echo "# $(date -u +%Y-%m-%dT%H:%M:%SZ) cpu_s=$cpu rss_gb=$(awk '/VmRSS/{print $2/1e6}' /proc/$1/status)" > $f
sudo /tmp/pyspy/bin/py-spy dump --pid $1 --locals >> $f 2>&1
python3 - "$f" <<'PY'
import re, sys
t = open(sys.argv[1]).read()
def loc(fn, name):
    m = re.search(re.escape(fn) + r" \(.*?\)\n(?:(?!^    \S).*\n)*?^            " + name + r": (.*)$", t, re.M)
    return m.group(1) if m else "-"
print(t.splitlines()[0], "| node", loc("BOFN.fit", "k"), "n", loc("BOFN.fit", "n"), "| attempt", loc("_fit_fallback", "attempt"),
      "| n_iterations", loc("_minimize_lbfgsb", "n_iterations"), "| f", loc("_minimize_lbfgsb", "f"),
      "| top", re.search(r"^    (\S.*?) \(", t, re.M).group(1))
PY
