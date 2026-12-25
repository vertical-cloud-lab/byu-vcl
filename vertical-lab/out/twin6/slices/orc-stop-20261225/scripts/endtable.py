"""endstate.py's output (stdin) as the README's markdown table, one row per task."""
import sys
rows = [l.rstrip("\n").split(" | ") for l in sys.stdin if " | " in l and not l.startswith("plan |")]
print("| Plan | Task | State | Started (UTC) | Ended (UTC) | Runs | Stopped and saved | Error | Still going | Days saved |")
print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for r in rows:
    plan, t, st, s, e, el, n, stop, fin, err, ns, going, days = (r + [""] * 13)[:13]
    e = "" if e == "Unknown" else e
    print(f"| {plan} | `{t}` | {st} | {s} | {e} | {n} | {stop} | {err} | {going} | {days} |")
