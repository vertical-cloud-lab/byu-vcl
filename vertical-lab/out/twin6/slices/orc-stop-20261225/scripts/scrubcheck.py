"""Check files (or every file under directories) for the ORC username, home path, cluster domain, login host short
name, numeric user id, archive path, and e-mail addresses. Prints file and category only, never the matched text.
  python3 scrubcheck.py PATH...   (values from /tmp/.orcscrub.json, mode 0600)"""
import json, re, sys
from pathlib import Path
v = json.load(open("/tmp/.orcscrub.json"))
pats = {"username": re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(v["U"].encode()) + rb"(?![A-Za-z0-9_])"),
        "home": re.compile(re.escape(v["H"].encode())),
        "domain": re.compile(re.escape(v["D"].encode())),
        "login_host": re.compile(rb"(?<![A-Za-z0-9_-])" + re.escape(v["L"].encode()) + rb"(?![A-Za-z0-9_])"),
        "uid": re.compile(rb"(?<![0-9A-Za-z])" + re.escape(v["I"].encode()) + rb"(?![0-9A-Za-z])"),
        "abs_home": re.compile(rb"/home/[A-Za-z0-9_]+|/nobackup/[A-Za-z0-9_/]*usr/[A-Za-z0-9_]+"),
        "email": re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")}
ok_email = re.compile(rb"noreply@anthropic\.com|users\.noreply\.github\.com|@example\.(com|org)")
n = 0
for a in sys.argv[1:]:
    p = Path(a)
    for f in ([p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())):
        b = f.read_bytes()
        hits = {}
        for k, rx in pats.items():
            ms = [m for m in rx.finditer(b) if not (k == "email" and ok_email.search(m.group(0)))]
            if ms: hits[k] = len(ms)
        if hits:
            n += 1; print(f"{f}: {hits}")
print(f"scrubcheck: {n} files with a hit")
