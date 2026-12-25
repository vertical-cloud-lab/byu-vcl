#!/usr/bin/env python3
"""ORC session 427-51741765495: every .xz file of an inventory, decompressed in pieces, searched for what must not go
public: the home paths, the username, the cluster's domain (twin_archive.py's own lists), plus short node names
(m12-1-5 style), the login host's short name, and e-mail addresses. Writes per-file counts per category and, for
e-mail, only the distinct domains. Prints no matched value.
  deepscan.py INV.json OUT.json"""
import json, lzma, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path.home() / "vcl_hpc" / "orc-sif" / "hpc" / "byu_rc"))
import twin_archive as TA
PATS = {"home": [re.compile(re.escape(h.encode())) for h in TA.HOMES],
        "username": [re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(TA.USER.encode()) + rb"(?![A-Za-z0-9_])")] if TA.USER else [],
        "domain": [re.compile(re.escape(TA.DOMAIN.encode()))] if TA.DOMAIN else [],
        "node": [re.compile(rb"(?<![A-Za-z0-9_-])m\d{1,2}-\d{1,2}-\d{1,2}(?![A-Za-z0-9_])")],
        "email": [re.compile(rb"[A-Za-z0-9._%+-]{1,64}@([A-Za-z0-9-]{1,63}\.)+[A-Za-z]{2,12}")]}
lh = os.environ.get("LOGIN_HOST", "")
if lh:
    PATS["login_host"] = [re.compile(rb"(?<![A-Za-z0-9_-])" + re.escape(lh.encode()) + rb"(?![A-Za-z0-9_])")]
def scan(path):
    d = lzma.LZMADecompressor(); tail = b""; seen = {k: set() for k in PATS}; doms = set()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            chunk = tail + d.decompress(b)
            for k, ps in PATS.items():
                for p in ps:
                    for m in p.finditer(chunk):
                        seen[k].add(m.start() + scan.off - len(tail))
                        if k == "email":
                            doms.add(m.group(0).split(b"@", 1)[1].decode("ascii", "replace").lower())
            scan.off += len(chunk) - len(tail)
            tail = chunk[-256:]
    scan.off = 0
    return {k: len(v) for k, v in seen.items()}, sorted(doms)
scan.off = 0
def one(f):
    p = TA.real(f["path"])
    if not str(p).endswith(".xz") or not p.exists():
        return f["arc"], None, []
    c, doms = scan(p)
    return f["arc"], c, doms
if __name__ == "__main__":
    inv = json.load(open(sys.argv[1]))
    files = [f for f in inv["files"] if f["path"].endswith(".xz")]
    res = {}
    with ProcessPoolExecutor(int(os.environ.get("PACK_WORKERS", "8"))) as ex:
        for arc, c, doms in ex.map(one, files, chunksize=2):
            res[arc] = dict(counts=c, email_domains=doms)
    tot = {}
    for v in res.values():
        for k, n in (v["counts"] or {}).items():
            tot[k] = tot.get(k, 0) + (1 if n else 0)
    alld = sorted({d for v in res.values() for d in v["email_domains"]})
    json.dump(dict(files=len(res), files_with=tot, email_domains=alld, per_file=res), open(sys.argv[2], "w"), indent=1)
    print(f"deepscan: {len(res)} .xz files; files with a hit per category: {tot}; e-mail domains seen: {alld}")
