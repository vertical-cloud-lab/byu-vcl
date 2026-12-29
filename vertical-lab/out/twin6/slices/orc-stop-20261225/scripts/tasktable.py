"""The final comment's per-plan task table from endstate.py's output (stdin)."""
import sys, collections
rows = [l.rstrip("\n").split(" | ") for l in sys.stdin if " | " in l and not l.startswith("plan |")]
ENDS = {"tier1b_orc": "ended", "decade_pkgfn3": "ended", "decade_bofn3": "ended",
        "saas_max": "after the H mark: 10:20 (`_3`), 12:20, 14:20; limits 13:12, 15:12, 17:12",
        "saas_orc": "after 16:35 and 22:35; limits 18:27 and 00:27 (26 Dec)",
        "bound_max": "after 21:30–23:30; limits 01:22–03:22 (26 Dec)"}
by = collections.OrderedDict()
for r in rows: by.setdefault(r[0], []).append(r)
for plan, rs in by.items():
    st = collections.Counter(r[2] for r in rs)
    parts = []
    for s in ("COMPLETED", "CANCELLED", "RUNNING"):
        sub = [r for r in rs if r[2] == s]
        if not sub: continue
        if s == "RUNNING": parts.append(f"{len(sub)} RUNNING")
        else:
            ends = sorted(r[4].split()[-1] for r in sub)
            when = ends[0] if len(ends) == 1 else f"{ends[0]}–{ends[-1]}"
            parts.append(f"{len(sub)} {s} ({when})")
    saved = sum(int(r[7]) for r in rs)
    going = sum(int(r[11].split()[0]) for r in rs if r[2] == "RUNNING" and r[11].strip())
    print(f"| {plan} | {len(rs)} | {', '.join(parts)} | {saved} | {going} | {ENDS.get(plan, '')} |")
