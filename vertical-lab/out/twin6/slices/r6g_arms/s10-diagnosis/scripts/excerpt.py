"""A py-spy --locals dump trimmed for the write-up: every frame (function, file:line), innermost first, with only the
locals named in KEEP (the rest of each frame's arguments and locals are in the raw dump under stacks/).
Usage: excerpt.py DUMP"""
import re, sys
KEEP = {"BOFN.fit": ("k", "n"), "_fit_fallback": ("attempt", "max_attempts", "pick_best_of_all_attempts"),
        "_minimize_lbfgsb": ("n", "maxiter", "maxfun", "ftol", "gtol", "maxls", "n_iterations", "f"),
        "Twin6.run_async": ("step", "g", "k"), "Net3.propose": ("now",), "Node.fit": ("need_fit",),
        "SeedGate.propose": (), "Net3._candidates": (), "fit_gpytorch_mll": ()}
txt = open(sys.argv[1]).read()
lines = txt.splitlines()
print(lines[0])
cur = None
for line in lines[1:]:
    m = re.match(r"^    (\S.*?) \((.+?):(\d+)\)$", line)
    if m:
        cur = m.group(1)
        print(line)
        continue
    m = re.match(r"^            (\w+): (.*)$", line)
    if m and cur in KEEP and m.group(1) in KEEP[cur]:
        v = m.group(2)
        print(f"            {m.group(1)}: {v[:100]}")
