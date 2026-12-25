"""Delete the runner's own copies of bundles that both Box (SHA-1 match) and OneDrive (size match) have, per the
uploader's JSON lines. Never touches ORC.  python prune_local.py DIR BOX.jsonl OD.jsonl [more jsonl ...]"""
import json, os, sys
d = sys.argv[1]; ok = {}
for p in sys.argv[2:]:
    if not os.path.exists(p): continue
    for ln in open(p):
        r = json.loads(ln)
        good = r.get("hash_match") if r["service"] == "box" else r.get("size_match")
        if good: ok.setdefault(r["name"], set()).add(r["service"])
freed = n = 0
for f in sorted(os.listdir(d)):
    if ok.get(f, set()) >= {"box", "onedrive"}:
        try: sz = os.path.getsize(os.path.join(d, f)); os.remove(os.path.join(d, f))
        except FileNotFoundError: continue     # an upload worker pruned it first
        freed += sz; n += 1
print(f"{d}: deleted {n} runner copies held by both services ({freed/1e9:.1f} GB); {len(os.listdir(d))} left")
