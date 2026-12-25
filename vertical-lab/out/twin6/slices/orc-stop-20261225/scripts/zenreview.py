"""Review aid: keyword counts over the text members of .tar.zst bundles, with a few short contexts per keyword, for
the reviewer to read before writing REVIEW.json. Text = members that decode as UTF-8 (saves are skipped).
  python zenreview.py BUNDLE.tar.zst [...]"""
import collections, re, sys, tarfile
import zstandard as zstd
KW = ["password", "passwd", "secret", "token", "api_key", "apikey", "ssh-", "BEGIN ", "http://", "https://", "@",
      "byu.edu", "/home/", "~/", "sudo", "tailscale", "ts.net", "authorization", "bearer", "onedrive", "box.com",
      "sharepoint", "github_pat", "ghs_", "ghp_", "Sterling", "student", "grade"]
cnt = collections.Counter(); ctx = collections.defaultdict(list); nfile = 0; nbytes = 0; kinds = collections.Counter()
for b in sys.argv[1:]:
    with open(b, "rb") as fh:
        t = tarfile.open(fileobj=zstd.ZstdDecompressor().stream_reader(fh, read_across_frames=True), mode="r|")
        for m in t:
            if not m.isfile() or m.name.endswith((".zst", ".xz")): continue
            raw = t.extractfile(m).read()
            try: s = raw.decode("utf-8")
            except UnicodeDecodeError: continue
            nfile += 1; nbytes += len(raw); kinds[m.name.rsplit(".", 1)[-1] if "." in m.name.split("/")[-1] else "(none)"] += 1
            low = s.lower()
            for k in KW:
                kl = k.lower(); i = low.find(kl)
                if i < 0: continue
                cnt[k] += low.count(kl)
                if len(ctx[k]) < 4:
                    ctx[k].append(f"{m.name.split('/')[-1][:50]}: …{s[max(0, i-50):i+60]!r}…")
print(f"{nfile} text members, {nbytes/1e9:.2f} GB; kinds {dict(kinds.most_common(10))}")
for k in KW:
    if cnt[k]:
        print(f"{k!r}: {cnt[k]}")
        for c in ctx[k]: print("    ", c[:230])
