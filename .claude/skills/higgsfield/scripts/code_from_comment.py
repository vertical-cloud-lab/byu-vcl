#!/usr/bin/env python3
"""Wait for Sterling's reply with the 6-digit Higgsfield code, pipe it straight to the Pi's
sign_in.py --code, then delete the reply. Runs on the GitHub runner, not on the Pi.

    python3 .claude/skills/higgsfield/scripts/code_from_comment.py ISSUE \\
        --since 2026-11-30T12:23:36Z --until 2026-11-30T12:33:30Z [--ignore ID,ID]

--since: only replies created at or after this count. Use the time the code was sent, so a quick
reply that lands before your ready comment isn't missed. --until: give up then. Use a little
before status.py's code_expires_at, since typing the code takes a few seconds.

Only comments by sgbaird count. A reply counts if its whole body is the six digits, allowing
spaces, a hyphen, quotes or backticks, or if it is a short reply holding exactly one 6-digit
number. A reply with other digits in it stops the wait with exit 4, without using or printing
it, so you can ask again. Pass its ID to --ignore when you resume.

Never prints the code or a reply that might hold one. sign_in.py's output is printed with every
digit masked, because the code screen draws each digit in its own box. Uses GH_TOKEN, or
/tmp/.ghtok after scripts/refresh_github_app_token.py has re-minted it, plus GITHUB_REPOSITORY,
CUBXL_PI_USERNAME and CUBXL_PI_HOSTNAME.

Exit codes: 0 signed in, reply deleted; 4 ambiguous reply; 5 no reply before --until;
10 sign_in.py --code did not sign in (reply still deleted; see its masked output).
First used 2026-11-30 on #442: reply 17 s after the ready comment, signed in 9 s later.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime

ALLOWED = "sgbaird"


def token():
    p = "/tmp/.ghtok"
    return open(p).read().strip() if os.path.exists(p) else os.environ["GH_TOKEN"]


def api(method, path):
    req = urllib.request.Request("https://api.github.com" + path, method=method, headers={
        "Authorization": "Bearer " + token(), "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "higgsfield-code-from-comment"})
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read()
        return r.status, (json.loads(body) if body else None)


def extract(body):
    """(code, how) or (None, "ambiguous") or (None, None). Never returns anything else."""
    body = body or ""
    squeezed = re.sub(r"[\s`'\"\-]", "", body)
    if re.fullmatch(r"\d{6}", squeezed):
        return squeezed, "whole body"
    runs = re.findall(r"(?<!\d)\d{6}(?!\d)", body)
    if len(runs) == 1 and len(body.strip()) <= 60:
        return runs[0], "one 6-digit number in a short reply"
    return None, ("ambiguous" if re.search(r"\d", body) else None)


def stamp():
    return time.strftime("%H:%M:%S", time.gmtime())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("issue")
    ap.add_argument("--since", required=True, help="ISO time, e.g. 2026-11-30T12:23:36Z")
    ap.add_argument("--until", required=True, help="ISO time to give up")
    ap.add_argument("--ignore", default="", help="comment IDs to skip, comma-separated")
    a = ap.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    since = a.since
    until = datetime.fromisoformat(a.until.replace("Z", "+00:00")).timestamp()
    seen = {int(i) for i in a.ignore.split(",") if i}
    pi = f"{os.environ['CUBXL_PI_USERNAME']}@{os.environ['CUBXL_PI_HOSTNAME']}"

    while time.time() < until:
        try:
            _, comments = api("GET", f"/repos/{repo}/issues/{a.issue}/comments?since={since}&per_page=100")
        except Exception as e:  # noqa: BLE001 - keep polling through a blip
            print(f"{stamp()} poll error {type(e).__name__} {getattr(e, 'code', '')}", flush=True)
            time.sleep(8)
            continue
        for c in comments:
            if (c["id"] in seen or c["user"]["login"] != ALLOWED or c["user"].get("type") != "User"
                    or c["created_at"] < since):
                continue
            seen.add(c["id"])
            code, how = extract(c["body"])
            if not code:
                if how == "ambiguous":
                    print(f"{stamp()} reply {c['id']} by {ALLOWED} has digits but not one clear code; "
                          "not used, not shown", flush=True)
                    return 4
                print(f"{stamp()} reply {c['id']} by {ALLOWED}, no code in it: {c['body'][:300]!r}", flush=True)
                continue
            print(f"{stamp()} code reply {c['id']} (created {c['created_at']}, {how}): piping to the Pi",
                  flush=True)
            p = subprocess.run(["ssh", "-o", "BatchMode=yes", pi, "python3 ~/higgsfield/sign_in.py --code"],
                               input=(code + "\n").encode(), capture_output=True, timeout=150)
            code = None
            out = re.sub(r"\d", "#", (p.stdout + p.stderr).decode(errors="replace"))
            print(f"{stamp()} sign_in.py --code exit {p.returncode}:\n{out}", flush=True)
            try:
                st, _ = api("DELETE", f"/repos/{repo}/issues/comments/{c['id']}")
                print(f"{stamp()} code reply deleted (HTTP {st})", flush=True)
            except urllib.error.HTTPError as e:
                print(f"{stamp()} DELETE of reply {c['id']} FAILED: HTTP {e.code}. Delete it by hand.", flush=True)
            return 0 if p.returncode == 0 else 10
        time.sleep(5)
    print(f"{stamp()} no code reply before {a.until}", flush=True)
    return 5


if __name__ == "__main__":
    sys.exit(main())
