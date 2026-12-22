"""Collapse a YouTube .vtt (manual or rolling auto-captions) into '[mm:ss] text' lines."""
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
blocks = re.split(r"\n\n+", src)
out, last = [], ""
for b in blocks:
    m = re.search(r"(\d+):(\d+):(\d+)\.\d+ --> ", b)
    if not m: continue
    t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
    lines = [re.sub(r"<[^>]+>", "", l).strip() for l in b.split("\n")[1:]]
    lines = [l for l in lines if l and "-->" not in l]
    for l in lines:
        if l != last and not (last and l in last):
            out.append("[%d:%02d] %s" % (t // 60, t % 60, l)); last = l
open(sys.argv[2], "w").write("\n".join(out) + "\n")
print(sys.argv[2], len(out))
