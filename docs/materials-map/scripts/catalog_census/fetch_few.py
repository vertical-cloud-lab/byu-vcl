#!/usr/bin/env python
"""Fetch a handful of single pages (robots.txt checked by hand beforehand), 1.5 s apart.
Usage: python -I fetch_few.py <downloads_dir> <site> <url> [<url> ...]"""
import json, re, sys, time
from datetime import datetime, timezone
from pathlib import Path
import requests
UA = "materials-map-research/0.1 (academic; sitemap census)"
out, site, urls = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
d = out / site / "pages"; d.mkdir(parents=True, exist_ok=True)
for i, url in enumerate(urls):
    if i: time.sleep(1.5)
    rec = {"site": site, "url": url, "fetched_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.5"}, timeout=60)
        rec.update(status=r.status_code, final_url=r.url, n_bytes=len(r.content))
        name = re.sub(r"[^A-Za-z0-9._-]+", "_", url.split("://", 1)[1])[-120:] + ".html"
        (d / name).write_bytes(r.content); rec["file"] = name
    except Exception as e:
        rec.update(status=None, error=f"{type(e).__name__}: {e}"[:200])
    with (out / site / "pages_manifest.jsonl").open("a") as f: f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)
