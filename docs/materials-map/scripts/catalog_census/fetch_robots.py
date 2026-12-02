#!/usr/bin/env python
"""Step 1: fetch /robots.txt (and nothing else) for each candidate site.

Usage: python -I fetch_robots.py <downloads_dir>

Saves downloads/<site>/robots.txt (raw body, whatever came back) and
downloads/<site>/robots_meta.json (status, final URL, time, content type).
mcmaster.com is deliberately NOT in the list: the lead has already read its
robots.txt and it bars AI agents; nothing is fetched from that host.
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

UA = "materials-map-research/0.1 (academic; sitemap census)"

SITES = {
    "onlinemetals.com": "https://www.onlinemetals.com/robots.txt",
    "metalsupermarkets.com": "https://www.metalsupermarkets.com/robots.txt",
    "metalsdepot.com": "https://www.metalsdepot.com/robots.txt",
    "speedymetals.com": "https://www.speedymetals.com/robots.txt",
    "midweststeelsupply.com": "https://www.midweststeelsupply.com/robots.txt",
    "grainger.com": "https://www.grainger.com/robots.txt",
    "mscdirect.com": "https://www.mscdirect.com/robots.txt",
    "us.misumi-ec.com": "https://us.misumi-ec.com/robots.txt",
    "goodfellow.com": "https://www.goodfellow.com/robots.txt",
    "americanelements.com": "https://www.americanelements.com/robots.txt",
    "thermofisher.com": "https://www.thermofisher.com/robots.txt",
    "sigmaaldrich.com": "https://www.sigmaaldrich.com/robots.txt",
    "strem.com": "https://www.strem.com/robots.txt",
    "lesker.com": "https://www.lesker.com/robots.txt",
    "matweb.com": "https://www.matweb.com/robots.txt",
    "makeitfrom.com": "https://www.makeitfrom.com/robots.txt",
    "professionalplastics.com": "https://www.professionalplastics.com/robots.txt",
    "curbellplastics.com": "https://www.curbellplastics.com/robots.txt",
    "eplastics.com": "https://www.eplastics.com/robots.txt",
    "interstateplastics.com": "https://www.interstateplastics.com/robots.txt",
    "tapplastics.com": "https://www.tapplastics.com/robots.txt",
}


def main():
    out = Path(sys.argv[1])
    only = set(sys.argv[2:])
    for site, url in SITES.items():
        if only and site not in only:
            continue
        d = out / site
        d.mkdir(parents=True, exist_ok=True)
        meta = {"site": site, "requested_url": url,
                "fetched_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        try:
            r = requests.get(url, headers={"User-Agent": UA, "Accept": "text/plain,*/*;q=0.5"},
                             timeout=30, allow_redirects=True)
            meta.update(status=r.status_code, final_url=r.url,
                        content_type=r.headers.get("Content-Type", ""),
                        n_bytes=len(r.content),
                        redirect_chain=[h.url for h in r.history])
            (d / "robots.txt").write_bytes(r.content)
        except Exception as e:  # network error, TLS error, timeout
            meta.update(status=None, error=f"{type(e).__name__}: {e}"[:300])
        (d / "robots_meta.json").write_text(json.dumps(meta, indent=1))
        print(site, meta.get("status"), meta.get("n_bytes"), meta.get("content_type"),
              meta.get("final_url"), meta.get("error", ""), flush=True)
        time.sleep(1.0)  # different host each time; still unhurried


if __name__ == "__main__":
    main()
