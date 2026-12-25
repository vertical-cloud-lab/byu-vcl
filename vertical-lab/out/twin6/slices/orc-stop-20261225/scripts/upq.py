"""Upload a pack's bundles as they arrive on the runner: loop over DIR/bundles/*.tar.zst (complete files only), send
the ones this shard owns that OUT.jsonl doesn't yet show as verified (Box SHA-1 / OneDrive size), up to 4 a round,
through orc_upload2.py; when FETCHLOG says the pack is fetched and nothing is left, shard 0 also sends the pack's
MANIFEST.csv (as PACK-<stamp>.MANIFEST.csv) and every shard exits. A file that fails twice is left for later.
After each round, deletes the runner's copies that both services hold (PEER jsonl files say what the other holds).
  python upq.py box|onedrive DIR OUT.jsonl SHARD NSHARDS FETCHLOG PACK PEER.jsonl [PEER.jsonl ...]"""
import json, os, re, subprocess, sys, time, zlib
svc, d, out, shard, nsh, flog, pack = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
peers = sys.argv[8:]
UP = ["/tmp/pwenv/bin/python", "/tmp/up/orc_upload2.py"]
def verified(paths):
    ok = {}
    for p in paths:
        if not os.path.exists(p): continue
        for ln in open(p):
            r = json.loads(ln)
            if (r.get("hash_match") if r["service"] == "box" else r.get("size_match")):
                ok.setdefault(r["name"], set()).add(r["service"])
    return ok
tries = {}
while True:
    mine = verified([out]); names = set(mine)
    b = sorted(f for f in os.listdir(f"{d}/bundles") if f.endswith(".tar.zst")) if os.path.isdir(f"{d}/bundles") else []
    todo = [f for f in b if zlib.crc32(f.encode()) % nsh == shard and f not in names and tries.get(f, 0) < 2]
    fetched = os.path.exists(flog) and "fetched all" in open(flog).read()
    if todo:
        for f in todo[:4]: tries[f] = tries.get(f, 0) + 1
        subprocess.run(UP + [svc, out, "3e9"] + [f"{d}/bundles/{f}" for f in todo[:4]], env=dict(os.environ, UP_WATCH="1"))
    elif fetched:
        if shard == 0:
            seen = b + (open(f"{d}/fetched.txt").read().split() if os.path.exists(f"{d}/fetched.txt") else [])
            stamp = next((re.search(r"\.(\d{8}T\d{6}Z)\.", f).group(1) for f in seen if re.search(r"\.(\d{8}T\d{6}Z)\.", f)), None)
            if not stamp:      # never invent a name: one fixed name, or nothing
                print(f"{svc} shard {shard}: no bundle name to take the stamp from; manifest left for later", flush=True); break
            m = f"{d}/{pack}-{stamp}.MANIFEST.csv"
            if not os.path.exists(m): subprocess.run(["cp", f"{d}/MANIFEST.csv", m])
            if os.path.basename(m) not in names and tries.get(m, 0) < 2:
                tries[m] = tries.get(m, 0) + 1
                subprocess.run(UP + [svc, out, "3e9", m], env=dict(os.environ, UP_WATCH="1")); continue
        print(f"{svc} shard {shard}: done", flush=True); break
    else:
        time.sleep(30)
    both = verified([out] + peers)
    for f in b:
        p = f"{d}/bundles/{f}"
        if os.path.exists(p) and both.get(f, set()) >= {"box", "onedrive"}:
            os.remove(p); print(f"pruned runner copy {f}", flush=True)
