#!/usr/bin/env python3
"""Waits for sgbaird's reply to a credit estimate posted on an issue. Runs on the GitHub runner.

    python3 unreal/runner/wait_for_approval.py ISSUE --since 2026-11-30T17:20:00Z --minutes 30 [--ignore ID,ID]

Polls the issue's comments the way the higgsfield skill's code_from_comment.py does. Only comments by sgbaird made
at or after --since count. The first such comment decides:

  exit 0   it approves: it starts with, or is only, a word such as "approved", "approve", "yes", "go ahead", "ok"
  exit 3   it says no or to wait ("no", "stop", "wait", "hold", "don't", "cancel")
  exit 4   it says something else: printed for the caller to read and act on
  exit 5   no reply within --minutes

The reply's text is printed (it holds no secret). Uses GH_TOKEN, or /tmp/.ghtok after
scripts/refresh_github_app_token.py has re-minted it, and GITHUB_REPOSITORY.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request

ALLOWED = "sgbaird"
YES = re.compile(r"^\W*(approved?|yes|yep|go(\s+ahead)?|ok(ay)?|do it|proceed|sounds good|lgtm)\b", re.I)
NO = re.compile(r"^\W*(no\b|stop|wait|hold|don'?t|do not|cancel|not yet)", re.I)


def token():
    p = "/tmp/.ghtok"
    return open(p).read().strip() if os.path.exists(p) else os.environ["GH_TOKEN"]


def comments(repo, issue, since):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues/{issue}/comments?since={since}&per_page=100",
        headers={"Authorization": "Bearer " + token(), "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "lpbf-unreal-wait-for-approval"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("issue")
    ap.add_argument("--since", required=True)
    ap.add_argument("--minutes", type=float, default=30.0)
    ap.add_argument("--ignore", default="")
    a = ap.parse_args()
    repo = os.environ.get("GITHUB_REPOSITORY", "vertical-cloud-lab/byu-vcl")
    seen = {int(i) for i in a.ignore.split(",") if i}
    end = time.time() + a.minutes * 60
    while time.time() < end:
        try:
            cs = comments(repo, a.issue, a.since)
        except Exception as e:  # noqa: BLE001 - keep polling through a blip
            print(time.strftime("%H:%M:%S", time.gmtime()), "poll error", type(e).__name__, getattr(e, "code", ""), flush=True)
            time.sleep(10)
            continue
        for c in cs:
            if c["id"] in seen or c["user"]["login"] != ALLOWED or c["user"].get("type") != "User" or c["created_at"] < a.since:
                continue
            body = (c["body"] or "").strip()
            print(f"reply {c['id']} at {c['created_at']}:\n{body[:1500]}", flush=True)
            if YES.search(body) and not NO.search(body):
                return 0
            if NO.search(body):
                return 3
            return 4
        time.sleep(15)
    print("no reply before the time ran out", flush=True)
    return 5


if __name__ == "__main__":
    sys.exit(main())
