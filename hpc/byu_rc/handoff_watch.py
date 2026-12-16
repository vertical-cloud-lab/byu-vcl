"""On the runner: wait for a person's encrypted engine link in a thread, and write the block to a file.

The other half of `orc.sh handoff` (README, section 3). The session posts the certificate from `orc.sh handoff key`;
the person posts the link encrypted to it, as a `-----BEGIN CMS-----` block in a comment; this watches the thread for
that comment from that person alone, writes the block (mode 600) and exits. The session then copies it to ORC and
opens it there with `orc.sh handoff open`. The block is useless without the key, which never leaves ORC, but it is
deleted with the key all the same once the download has started.

    python3 -I hpc/byu_rc/handoff_watch.py --issue 519 --user sgbaird --since 2026-12-06T04:20:30Z \\
        --out /tmp/handoff/block.pem [--minutes 30] [--every 20] [--repo vertical-cloud-lab/byu-vcl]

Exit 0 with the block written, 2 if none came in time. If the comment also gives the block's sha256 (a line
`sha256 <hex>`), it says whether the block it wrote matches. Reads with GH_TOKEN, else DEFAULT_WORKFLOW_TOKEN (which
outlives the session's first hour). Run it as one foreground call with a timeout longer than --minutes. Standard
library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone


def comments(repo: str, issue: int, since: str, token: str) -> list:
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues/{issue}/comments?since={since}&per_page=100",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def block_of(body: str) -> str | None:
    """The CMS block, rebuilt as PEM (64-character lines) from whatever a comment wraps it in."""
    m = re.search(r"-----BEGIN CMS-----(.*?)-----END CMS-----", body, re.S)
    if not m:
        return None
    b64 = re.sub(r"[^A-Za-z0-9+/=]", "", m.group(1))
    return "-----BEGIN CMS-----\n" + "\n".join(b64[i:i + 64] for i in range(0, len(b64), 64)) + "\n-----END CMS-----\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default="vertical-cloud-lab/byu-vcl")
    ap.add_argument("--issue", type=int, required=True, help="issue or pull request number")
    ap.add_argument("--user", required=True, help="the only login whose block counts")
    ap.add_argument("--since", required=True, help="ignore comments last updated before this (ISO 8601, UTC)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--minutes", type=float, default=30)
    ap.add_argument("--every", type=float, default=20)
    a = ap.parse_args()
    token = os.environ.get("GH_TOKEN") or os.environ.get("DEFAULT_WORKFLOW_TOKEN") or ""
    if not token:
        sys.exit("no GH_TOKEN or DEFAULT_WORKFLOW_TOKEN")
    end = time.time() + a.minutes * 60
    seen: set = set()
    while time.time() < end:
        try:
            cs = comments(a.repo, a.issue, a.since, token)
        except Exception as exc:  # a transient API error: try again at the next tick
            print("poll error:", type(exc).__name__, flush=True)
            cs = []
        for c in cs:
            body = c.get("body") or ""
            key = (c["id"], hashlib.sha256(body.encode()).hexdigest())
            if (c.get("user") or {}).get("login") != a.user or key in seen or "-----BEGIN CMS-----" not in body:
                continue
            seen.add(key)
            blk = block_of(body)
            if not blk:
                print(f"comment {c['id']}: a BEGIN CMS line but no whole block", flush=True)
                continue
            fd = os.open(a.out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w") as fh:
                fh.write(blk)
            got = hashlib.sha256(blk.encode()).hexdigest()
            want = re.search(r"sha256\W+([0-9a-f]{64})", body)
            print(f"comment {c['id']} from {a.user} at {c['created_at']}: block written to {a.out}, sha256 {got[:16]}"
                  + (f", {'matching' if want.group(1) == got else 'NOT matching'} the posted sha256" if want else ""),
                  flush=True)
            return 0
        time.sleep(a.every)
    print(f"no block from {a.user} by {datetime.now(timezone.utc):%H:%M:%S} UTC", flush=True)
    return 2


if __name__ == "__main__":
    sys.exit(main())
