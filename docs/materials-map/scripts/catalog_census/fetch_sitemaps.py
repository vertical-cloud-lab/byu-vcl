#!/usr/bin/env python
"""Step 2: download published XML sitemaps (not product pages) for one site.

Usage:
  python -I fetch_sitemaps.py <downloads_dir> <site> <sitemap_url> [--depth N]
         [--max-children N] [--delay SECONDS] [--include REGEX] [--exclude REGEX]

* One request at a time, `--delay` seconds (default 2.5) between requests to the
  site, honest User-Agent, no cookies kept, no retries on 4xx.
* depth 0 = fetch only the given URL. depth 1 = also fetch the child sitemaps
  named in a <sitemapindex>. depth 2 = one more level.
* Every response is saved raw under <downloads_dir>/<site>/sitemaps/ and logged
  to <downloads_dir>/<site>/sitemap_manifest.jsonl (url, status, bytes, time).
* Stops the whole site at the first 403/429/captcha-looking response.
"""
import argparse
import gzip
import hashlib
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from lxml import etree

UA = "materials-map-research/0.1 (academic; sitemap census)"


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def safe_name(url):
    tail = re.sub(r"[^A-Za-z0-9._-]+", "_", url.split("://", 1)[-1])[-120:]
    return hashlib.sha1(url.encode()).hexdigest()[:8] + "_" + tail


def parse(body):
    """Return (kind, [loc,...]) where kind is 'index', 'urlset' or 'other'."""
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    try:
        root = etree.fromstring(body, parser=etree.XMLParser(recover=True, huge_tree=True,
                                                             resolve_entities=False, no_network=True))
    except Exception:
        return "other", []
    if root is None:
        return "other", []
    tag = etree.QName(root).localname.lower()
    locs = []
    if tag == "sitemapindex":
        for sm in root:
            if not isinstance(sm.tag, str) or etree.QName(sm).localname.lower() != "sitemap":
                continue
            for c in sm:
                if isinstance(c.tag, str) and etree.QName(c).localname.lower() == "loc" and c.text:
                    locs.append(c.text.strip())
        return "index", locs
    if tag == "urlset":
        for u in root:
            if not isinstance(u.tag, str) or etree.QName(u).localname.lower() != "url":
                continue
            for c in u:
                if isinstance(c.tag, str) and etree.QName(c).localname.lower() == "loc" and c.text:
                    locs.append(c.text.strip())
        return "urlset", locs
    return "other", []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("downloads")
    ap.add_argument("site")
    ap.add_argument("url")
    ap.add_argument("--depth", type=int, default=0)
    ap.add_argument("--max-children", type=int, default=40)
    ap.add_argument("--delay", type=float, default=2.5)
    ap.add_argument("--include", default=None)
    ap.add_argument("--exclude", default=None)
    a = ap.parse_args()

    d = Path(a.downloads) / a.site / "sitemaps"
    d.mkdir(parents=True, exist_ok=True)
    manifest = Path(a.downloads) / a.site / "sitemap_manifest.jsonl"
    done = set()
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            try:
                rec = json.loads(line)
                if rec.get("status") == 200:
                    done.add(rec["url"])
            except Exception:
                pass

    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/xml,text/xml,*/*;q=0.5",
                      "Accept-Encoding": "gzip, deflate"})
    queue = [(a.url, 0)]
    n_req = 0
    while queue:
        url, depth = queue.pop(0)
        fn = d / safe_name(url)
        if url in done and fn.exists():
            body = fn.read_bytes()
            kind, locs = parse(body)
            print(f"[{a.site}] cached {kind} {len(locs)} locs {url}", flush=True)
        else:
            if n_req:
                time.sleep(a.delay)
            n_req += 1
            rec = {"site": a.site, "url": url, "fetched_utc": now()}
            try:
                r = s.get(url, timeout=120, allow_redirects=True)
            except Exception as e:
                rec.update(status=None, error=f"{type(e).__name__}: {e}"[:300])
                with manifest.open("a") as f:
                    f.write(json.dumps(rec) + "\n")
                print(f"[{a.site}] ERROR {rec['error']} {url}", flush=True)
                break
            body = r.content
            rec.update(status=r.status_code, final_url=r.url, n_bytes=len(body),
                       content_type=r.headers.get("Content-Type", ""), file=str(fn.name))
            pushback = r.status_code in (401, 403, 429, 503) or (
                b"captcha" in body[:4000].lower() and b"<urlset" not in body[:4000].lower()
                and b"<sitemapindex" not in body[:4000].lower())
            if r.status_code == 200 and not pushback:
                fn.write_bytes(body)
                kind, locs = parse(body)
            else:
                (d / (safe_name(url) + f".status{r.status_code}")).write_bytes(body[:20000])
                kind, locs = "error", []
            rec.update(kind=kind, n_locs=len(locs))
            with manifest.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"[{a.site}] {r.status_code} {kind} {len(locs)} locs {len(body)} bytes {url}", flush=True)
            if pushback:
                print(f"[{a.site}] site pushed back (status {r.status_code}); stopping this site", flush=True)
                break
        if kind == "index" and depth < a.depth:
            kids = locs
            if a.include:
                kids = [k for k in kids if re.search(a.include, k)]
            if a.exclude:
                kids = [k for k in kids if not re.search(a.exclude, k)]
            if len(kids) > a.max_children:
                print(f"[{a.site}] index lists {len(locs)} children, {len(kids)} match; "
                      f"capped at {a.max_children}", flush=True)
                kids = kids[: a.max_children]
            queue.extend((k, depth + 1) for k in kids)


if __name__ == "__main__":
    main()
