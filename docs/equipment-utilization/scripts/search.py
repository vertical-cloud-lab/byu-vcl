"""Search the org-wide GitHub corpus (issues, PRs, comments, review comments, commits).

usage: python3 /tmp/util/scripts/search.py REGEX [--repo R] [--kind issue|pr|comment|review_comment|commit]
           [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--author A] [--exclude-bots] [--width 300] [--max 200]
           [--full URL_OR_INDEX]   # print one record in full
           [--thread REPO NUM]     # print a whole issue/PR thread, chronologically (bodies truncated to --width)
Dates printed are America/Denver local. Regex is case-insensitive and matched on title+body.
"""
import argparse, re, sys
import pandas as pd
df = pd.read_pickle("/tmp/util/corpus.pkl")
df["local"] = df.created.dt.tz_convert("America/Denver")
ap = argparse.ArgumentParser()
ap.add_argument("regex", nargs="?")
ap.add_argument("--repo"); ap.add_argument("--kind"); ap.add_argument("--since"); ap.add_argument("--until")
ap.add_argument("--author"); ap.add_argument("--exclude-bots", action="store_true")
ap.add_argument("--width", type=int, default=300); ap.add_argument("--max", type=int, default=200)
ap.add_argument("--full"); ap.add_argument("--thread", nargs=2)
a = ap.parse_args()
if a.full:
    r = df[df.url == a.full] if not a.full.isdigit() else df.loc[[int(a.full)]]
    for i, x in r.iterrows():
        print(f"[{i}] {x.local:%Y-%m-%d %H:%M} {x.repo}#{x.number} {x.kind} {x.author}\n{x.url}\nTITLE: {x.title}\n{x.body}")
    sys.exit()
if a.thread:
    t = df[(df.repo == a.thread[0]) & (df.number == float(a.thread[1]))].sort_values("created")
    for i, x in t.iterrows():
        body = re.sub(r"\s+", " ", x.body)[: a.width]
        print(f"[{i}] {x.local:%Y-%m-%d %H:%M} {x.kind} {x.author} {x.url}\n    {body}")
    sys.exit()
d = df
if a.repo: d = d[d.repo == a.repo]
if a.kind: d = d[d.kind == a.kind]
if a.since: d = d[d.local >= pd.Timestamp(a.since, tz="America/Denver")]
if a.until: d = d[d.local < pd.Timestamp(a.until, tz="America/Denver") + pd.Timedelta(days=1)]
if a.author: d = d[d.author == a.author]
if a.exclude_bots: d = d[~d.author.fillna("").str.contains(r"\[bot\]|^Copilot$|^claude$")]
pat = re.compile(a.regex, re.I) if a.regex else None
n = 0
for i, x in d.sort_values("created").iterrows():
    text = (x.title or "") + "\n" + (x.body or "")
    m = pat.search(text) if pat else None
    if pat and not m: continue
    s = max(0, (m.start() if m else 0) - a.width // 3)
    snip = re.sub(r"\s+", " ", text[s: s + a.width])
    print(f"[{i}] {x.local:%Y-%m-%d %H:%M} {x.repo}#{'' if pd.isna(x.number) else int(x.number)} {x.kind} {x.author} {x.url}\n    T: {str(x.title)[:90]}\n    > {snip}")
    n += 1
    if n >= a.max: print(f"... truncated at --max {a.max}"); break
print(f"{n} hits")
