"""Fill transfer/README.md from "## Measured" to the end: measured sizes and speeds, the pack table, the resume
summary and the Zenodo plan.  python fill_transfer.py README RESUME_OUT.txt PACKTABLE.md KEEPTIME KEEPN KEEPGB PACKGB PARTIAL"""
import re, sys
readme, resume_f, table_f, keeptime, keepn, keepgb, packgb, partial = sys.argv[1:9]
s = open(readme).read()
tail = open("/tmp/rec/transfer_readme_tail.md").read()
res = open(resume_f).read()
def z(n):
    m = re.search(rf"Zenodo batch {n}[^:]*: (\d+) saves, ([0-9.]+) GB as kept on ORC \(xz\), about ([0-9.]+) GB", res)
    return m.groups() if m else ("?", "?", "?")
z2, z3 = z(2), z(3)
pri = []
for p in "1234":
    c = re.search(rf"priority {p} copied: (\d+) saves, ([0-9.]+) GB", res)
    o = re.search(rf"priority {p} only on ORC: (\d+) saves, ([0-9.]+) GB", res)
    lab = {"1": "each run's newest save, stopped plans and saas_bofn", "2": "each finished tier2–5 run's newest",
           "3": "four evenly spaced saves a run", "4": "the rest"}[p]
    pri.append(f"| {p} | {lab} | {c.group(1) if c else 0} ({c.group(2) if c else '0.0'} GB) | {o.group(1) if o else 0} ({o.group(2) if o else '0.0'} GB) |")
resume = "| Priority | What | Copied (Box kept) | Only on ORC |\n| --- | --- | --- | --- |\n" + "\n".join(pri)
mm = re.search(r"orc_sha256 mismatches between bundle and kept save: (\d+)", res)
resume += f"\n\nEvery copied save's bundled copy traces to the kept save by sha256 (`orc_sha256`; {mm.group(1) if mm else '?'} mismatches)."
t = (tail.replace("{TABLE}", open(table_f).read().strip()).replace("{PARTIAL}", partial).replace("{KEEPTIME}", keeptime)
     .replace("{RESUME}", resume).replace("{Z2N}", z2[0]).replace("{Z2GB}", z2[1]).replace("{Z2RW}", z2[2])
     .replace("{Z3N}", z3[0]).replace("{Z3GB}", z3[1]).replace("{Z3RW}", z3[2]).replace("{PACKGB}", packgb))
measured = f"""## Measured

- Size: {keepn} kept saves, {keepgb} GB, across the 11 plans at {keeptime} UTC (plus r6g_arms's one save). The forecast was
  about 0.5 TB: `tier2_orc`–`tier5_orc` kept 483 saves (194 GB), and the six stopped plans grew. The first group
  (every file but the saves) packs to 0.74 GB.
- Speed: ORC → runner 40 MB/s with one `scp` stream, 199 MB/s with four. Runner → Box 24–44 MB/s; runner → OneDrive
  13–15 MB/s a stream, 23–25 MB/s with two. With Box and two OneDrive streams side by side the runner's uplink carries
  about 50–55 MB/s, so about 85–90 GB of saves an hour reaches both services (measured from the upload records).
  Repacking (decompress, scrub, recompress at xz preset 1) runs at about 2 GB of saves a minute on 16 CPUs, so it keeps
  ahead of the upload.

"""
i = s.index("## Measured"); s = s[:i] + measured + t
open(readme, "w").write(s)
print("ok", z2, z3)
