"""ORC session 427-51741765495: scan every member of the given .tar.zst bundles, decompressing .zst/.xz members, for
the ORC username, home path, domain, login host, short node names and plausible e-mail addresses (a real-looking
top-level domain, so the random bytes of a pickle don't count). Values come from /tmp/.orcscrub.json (0600). Prints
counts per category only, never a matched value.
  python zenscan.py OUT.json BUNDLE.tar.zst [...]"""
import json, lzma, re, sys, tarfile
from concurrent.futures import ProcessPoolExecutor
import zstandard as zstd
v = json.load(open("/tmp/.orcscrub.json"))
P = {"username": re.compile(rb"(?<![A-Za-z0-9_])" + re.escape(v["U"].encode()) + rb"(?![A-Za-z0-9_])"),
     "home": re.compile(re.escape(v["H"].encode())),
     "domain": re.compile(re.escape(v["D"].encode())),
     "login_host": re.compile(rb"(?<![A-Za-z0-9_-])" + re.escape(v["L"].encode()) + rb"(?![A-Za-z0-9_])"),
     "node": re.compile(rb"(?<![A-Za-z0-9_-])m\d{1,2}-\d{1,2}-\d{1,2}(?![A-Za-z0-9_])"),
     "email": re.compile(rb"(?<![A-Za-z0-9._%+-])[A-Za-z0-9][A-Za-z0-9._%+-]{1,63}@[A-Za-z0-9][A-Za-z0-9-]{1,62}(\.[A-Za-z0-9-]{2,62})*\.(edu|com|org|net|gov|io|ai|us|uk|ca|de)(?![A-Za-z0-9])")}
OK_EMAIL = re.compile(rb"noreply@anthropic\.com|users\.noreply\.github\.com|@example\.(com|org)")
def scan(path):
    out = {}
    with open(path, "rb") as fh:
        rd = zstd.ZstdDecompressor().stream_reader(fh, read_across_frames=True)
        t = tarfile.open(fileobj=rd, mode="r|")
        for m in t:
            if not m.isfile(): continue
            data = t.extractfile(m).read()
            if m.name.endswith(".zst"):
                data = zstd.ZstdDecompressor().stream_reader(data).read()
            elif m.name.endswith(".xz"):
                data = lzma.decompress(data)
            c = {}
            for k, rx in P.items():
                n = sum(1 for x in rx.finditer(data) if not (k == "email" and OK_EMAIL.search(x.group(0))))
                if n: c[k] = n
            if c: out[m.name] = c
    return path, out
if __name__ == "__main__":
    tot, files = {}, {}
    with ProcessPoolExecutor(4) as ex:
        for path, out in ex.map(scan, sys.argv[2:]):
            for name, c in out.items():
                files[f"{path.rsplit('/', 1)[-1]}!{name}"] = c
                for k in c: tot[k] = tot.get(k, 0) + 1
    json.dump(dict(bundles=len(sys.argv) - 2, members_with_hits=files, per_category=tot), open(sys.argv[1], "w"), indent=1)
    print(f"zenscan: {len(sys.argv) - 2} bundles; members with a hit per category: {tot}")
