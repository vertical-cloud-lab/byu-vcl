"""ORC session 427-52681185319: upload every pack's bundles to Box, Box only (Sterling's choice for the older saves), in
pack order, with N workers taking bundles from one queue (427-51741765495's upq.py split them by name hash, which left
a worker idle). A bundle counts as kept when Box's SHA-1 of the stored file equals the local file's (orc_upload2.py
records both); its runner copy is then deleted. When a pack is fetched ("fetched all" in its fetch.log) and every bundle
its MANIFEST.csv lists is kept, its MANIFEST.csv goes to Box as <pack>-<stamp>.MANIFEST.csv. A file that fails three
times is left for a later session. Records: /tmp/up/g<pack>_box<worker>.jsonl (orc_upload2.py's lines); a pack's
bundles count as kept only from its own records. ROOT/rename.txt lists "<pack> <bundle>" pairs whose bundle name
another pack also has (pack7g and pack7h were packed in the same second): those go to Box as <pack>.<bundle>.
  python upall7.py ROOT pack7a,pack7b,... NWORKERS"""
import csv, glob, json, os, re, subprocess, sys, threading, time
root, packs, nw = sys.argv[1], sys.argv[2].split(","), int(sys.argv[3])
TAG = os.environ.get("UP_TAG", "")      # a second instance's records: g<pack>_box<TAG><worker>.jsonl
UP = ["/tmp/pwenv/bin/python", "/tmp/up/orc_upload2.py", "box"]
lock = threading.Lock(); tries = {}; stop = False
def claim(path):
    """a claim is PATH.claim, made atomically, so several instances of this script can share the queue"""
    try:
        os.close(os.open(path + ".claim", os.O_CREAT | os.O_EXCL | os.O_WRONLY)); return True
    except FileExistsError:
        return False
def unclaim(path):
    try: os.remove(path + ".claim")
    except FileNotFoundError: pass
def claimed(path): return os.path.exists(path + ".claim")
RENAME = set()     # (pack, bundle) pairs whose name another pack's bundle also has: uploaded as <pack>.<bundle>
if os.path.exists(f"{root}/rename.txt"):
    RENAME = {tuple(ln.split()[:2]) for ln in open(f"{root}/rename.txt") if ln.strip()}
def kept_names(p):
    """the names Box holds with a matching SHA-1, from pack p's own upload records only (pack7g and pack7h were packed
    in the same second, so 19 of their bundle names are the same), with a "<pack>." upload prefix taken off"""
    ok = set()
    for f in glob.glob(f"/tmp/up/g{p.replace('pack', '')}_box*.jsonl"):
        for ln in open(f):
            try: r = json.loads(ln)
            except ValueError: continue
            if r.get("service") == "box" and r.get("hash_match"):
                n = r["name"]; ok.add(n[len(p) + 1:] if n.startswith(p + ".") else n)
    return ok
def pack_state(p, kept):
    d = f"{root}/{p}"
    fetched = os.path.exists(f"{d}/fetch.log") and "fetched all" in open(f"{d}/fetch.log").read()
    failed = os.path.exists(f"{d}/fetch.log") and "the pack failed" in open(f"{d}/fetch.log").read()
    here = sorted(f for f in os.listdir(f"{d}/bundles") if f.endswith(".tar.zst")) if os.path.isdir(f"{d}/bundles") else []
    names = set()
    if fetched and os.path.exists(f"{d}/MANIFEST.csv"):
        names = {r["file"].split("/")[-1] for r in csv.DictReader(open(f"{d}/MANIFEST.csv")) if r["kind"] == "bundle"}
    man = None
    if fetched and names and names <= kept:
        stamp = next((m.group(1) for f in sorted(names) for m in [re.search(r"\.(\d{8}T\d{6}Z)\.", f)] if m), None)
        if stamp:
            man = f"{d}/{p}-{stamp}.MANIFEST.csv"
            if not os.path.exists(man): subprocess.run(["cp", f"{d}/MANIFEST.csv", man])
    return fetched, failed, here, names, man
def next_job():
    all_done = True
    for p in packs:
        kept = kept_names(p)
        fetched, failed, here, names, man = pack_state(p, kept)
        for f in here:
            path = f"{root}/{p}/bundles/{f}"
            if f not in kept and not claimed(path) and tries.get(path, 0) < 3 and claim(path):
                tries[path] = tries.get(path, 0) + 1; return p, path
        if failed: continue
        if not fetched or not names or not names <= kept:
            if any(tries.get(f"{root}/{p}/bundles/{f}", 0) < 3 for f in (names - kept) or [None]): all_done = False
            continue
        if man and os.path.basename(man) not in kept:
            if not claimed(man) and tries.get(man, 0) < 3 and claim(man):
                tries[man] = tries.get(man, 0) + 1; return p, man
            all_done = all_done and tries.get(man, 0) >= 3 and not claimed(man)
    return "DONE" if all_done else None
def prune():
    for p in packs:
        kept = kept_names(p)
        for f in glob.glob(f"{root}/{p}/bundles/*.tar.zst"):
            if os.path.basename(f) in kept and not claimed(f):
                os.remove(f); print(f"pruned runner copy {p}/{os.path.basename(f)}", flush=True)
                link = f"{root}/{p}/boxname/{p}.{os.path.basename(f)}"
                if os.path.exists(link): os.remove(link)
def upload_path(p, path):
    """the path to upload: a hard link named <pack>.<bundle> when another pack has a bundle of the same name"""
    b = os.path.basename(path)
    if (p, b) not in RENAME: return path
    os.makedirs(f"{root}/{p}/boxname", exist_ok=True)
    link = f"{root}/{p}/boxname/{p}.{b}"
    if not os.path.exists(link): os.link(path, link)
    return link
def worker(w):
    global stop
    while not stop:
        with lock:
            j = next_job()
        if j == "DONE":
            stop = True; break
        if j is None:
            time.sleep(15); continue
        p, path = j
        out = f"/tmp/up/g{p.replace('pack', '')}_box{TAG}{w}.jsonl"
        t0 = time.time()
        subprocess.run(UP + [out, "3e9", upload_path(p, path) if path.endswith(".tar.zst") else path], env=dict(os.environ, UP_WATCH="1"))
        with lock:
            unclaim(path); prune()
        print(f"worker {w}: {os.path.basename(path)} {os.path.getsize(path)/1e9 if os.path.exists(path) else 0:.2f} GB left on disk, {time.time()-t0:.0f} s", flush=True)
ts = [threading.Thread(target=worker, args=(w,)) for w in range(nw)]
for t in ts: t.start()
for t in ts: t.join()
for p in packs:
    kept = kept_names(p)
    fetched, failed, here, names, man = pack_state(p, kept)
    print(f"{p}: fetched={fetched} failed={failed} bundles kept {len(names & kept)}/{len(names)} manifest kept={bool(man) and os.path.basename(man) in kept}", flush=True)
