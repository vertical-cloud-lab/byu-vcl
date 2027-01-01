"""Summarize a py-spy "raw" (collapsed stacks) file: top 40 functions by
inclusive ("cumulative") samples and by self samples.

    python spysum606.py RAW.txt OUT.txt [rate_hz]

Each line of RAW is "frame;frame;...;frame COUNT" (outermost first). A
function counts once per stack for the inclusive table, however often it
recurses. Seconds = samples / rate (py-spy's default rate is 100 Hz; the
runs here used --rate 50). Everything is simulated.
"""
import re
import sys
from collections import Counter

raw, out = sys.argv[1], sys.argv[2]
rate = float(sys.argv[3]) if len(sys.argv) > 3 else 50.0
incl, self_, total = Counter(), Counter(), 0
pat = re.compile(r"^(.*) (\d+)$")
for line in open(raw):
    m = pat.match(line.rstrip("\n"))
    if not m:
        continue
    stack, n = m.group(1), int(m.group(2))
    frames = stack.split(";")
    total += n
    # strip line numbers so a function is one key: "name (file:line)" -> "name (file)"
    keys = [re.sub(r":\d+\)$", ")", f) for f in frames]
    for k in set(keys):
        incl[k] += n
    self_[keys[-1]] += n

lines = [f"py-spy raw file {raw}", f"samples {total} at {rate:g} Hz = {total / rate:.1f} s of one thread",
         "", "Top 40 by inclusive samples (cumulative):",
         f"{'samples':>9} {'seconds':>9} {'share':>7}  function (file)"]
for k, n in incl.most_common(40):
    lines.append(f"{n:9d} {n / rate:9.1f} {100 * n / total:6.1f}%  {k}")
lines += ["", "Top 40 by self samples:", f"{'samples':>9} {'seconds':>9} {'share':>7}  function (file)"]
for k, n in self_.most_common(40):
    lines.append(f"{n:9d} {n / rate:9.1f} {100 * n / total:6.1f}%  {k}")
open(out, "w").write("\n".join(lines) + "\n")
print("\n".join(lines[:50]))
