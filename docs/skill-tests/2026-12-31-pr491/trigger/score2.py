import json, sys
q = {x["id"]: x for x in json.load(open(sys.argv[1]))}
def score(path, names):
    a = {x["id"]: x["skills"] for x in json.load(open(path))}
    ours = set(names)
    rows, hits = [], 0
    for i in sorted(q):
        exp = q[i]["expect"]; got = a.get(i, [])
        exp_n = exp.replace("vertical-lab-design", "facility-design")
        if exp_n == "none":
            ok = not (set(got) & ours)
        elif exp_n.startswith("not "):
            target = exp_n[4:]
            target = {"facility-design": names[1]}.get(target, target)
            ok = target not in got
        else:
            target = {"facility-design": names[1]}.get(exp_n, exp_n)
            ok = target in got
        hits += ok
        rows.append((i, exp, got, ok))
    return hits, rows
for path, names in [(sys.argv[2], ["visual-requests", "vertical-lab-design", "cad-renders"]),
                    (sys.argv[3], ["visual-requests", "facility-design", "cad-renders"])]:
    h, rows = score(path, names)
    print(path, f"{h}/{len(rows)}")
    for i, exp, got, ok in rows:
        if not ok:
            print("   MISS", i, exp, "->", got)
