#!/usr/bin/env python3
"""Read-only lookups in the lab's Bambu Lab account: print history, messages and job settings.

For a @claude-print run, which has BAMBU_USERNAME, BAMBU_PASSWORD and bambu-totp. Every call
is a GET except the two login POSTs. Nothing here starts, changes or deletes anything in the
account or on a printer. It never prints the token, a code, a signed link or a printer serial.

    pip install --user curl_cffi            # the 2FA step refuses plain python-requests
    python3 bambu/cloud_history/bambu_cloud.py login
    python3 bambu/cloud_history/bambu_cloud.py tasks            # the account's task list (~90 days)
    python3 bambu/cloud_history/bambu_cloud.py messages         # print messages, back to May 2026
    python3 bambu/cloud_history/bambu_cloud.py configs TASK_ID [TASK_ID ...]

Output goes to /tmp/bambu_cloud (mode 0700). The token is kept in /tmp/.bambu_tok (0600);
delete it when done. See README.md for what each endpoint returns and how far back it goes.
"""
import json, os, re, subprocess, sys, time
from urllib.parse import urlparse

import requests

API = "https://api.bambulab.com"
OUT = "/tmp/bambu_cloud"
TOKFILE = "/tmp/.bambu_tok"
VER = "02.09.02.65"
H = {
    "User-Agent": "bambu_network_agent/" + VER,
    "X-BBL-Client-Name": "BambuStudio",
    "X-BBL-Client-Type": "slicer",
    "X-BBL-Client-Version": VER,
    "X-BBL-Language": "en-US",
    "X-BBL-OS-Type": "linux",
    "X-BBL-OS-Version": "6.8.0",
    "X-BBL-Agent-Version": VER,
    "X-BBL-Executable-info": "{}",
    "X-BBL-Agent-OS-Type": "linux",
    "Accept": "application/json",
    "Content-Type": "application/json",
}


def _out(*parts):
    os.makedirs(OUT, mode=0o700, exist_ok=True)
    return os.path.join(OUT, *parts)


def _get(path, **params):
    h = dict(H)
    h["Authorization"] = "Bearer " + open(TOKFILE).read().strip()
    return requests.get(API + path, headers=h, params=params, timeout=60)


def login():
    """Password, then the authenticator code from bambu-totp. Stops if Bambu asks for an e-mailed code."""
    from curl_cffi import requests as creq
    s = creq.Session(impersonate="chrome")
    r = s.post(API + "/v1/user-service/user/login", headers=H, timeout=30,
               json={"account": os.environ["BAMBU_USERNAME"], "password": os.environ["BAMBU_PASSWORD"], "apiError": ""})
    j = r.json()
    print("login HTTP", r.status_code, "loginType:", j.get("loginType"))
    tok = j.get("accessToken") or ""
    if not tok and j.get("loginType") == "verifyCode":
        sys.exit("STOP: Bambu asks for an e-mailed code. Don't relay one; say so in the thread.")
    if not tok and j.get("loginType") == "tfa":
        hb = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
              "Accept": "application/json, text/plain, */*", "Origin": "https://bambulab.com",
              "Referer": "https://bambulab.com/en/sign-in"}
        s.get("https://bambulab.com/api/csrf", headers=hb, timeout=30)   # sets the bbl_csrf_token cookie
        hb["Content-Type"] = "application/json"
        hb["x-bbl-csrf-token"] = s.cookies.get("bbl_csrf_token") or ""
        if 30 - time.time() % 30 < 29:                                   # never reuse a code from a failed try
            time.sleep(30 - time.time() % 30 + 1)
        code = subprocess.run(["bambu-totp"], capture_output=True, text=True, check=True).stdout.strip()
        r2 = s.post("https://bambulab.com/api/sign-in/tfa", headers=hb, timeout=30,
                    json={"tfaKey": j.get("tfaKey"), "tfaCode": code})
        del code
        print("2FA HTTP", r2.status_code)
        tok = r2.cookies.get("token") or s.cookies.get("token") or ""
    if not tok:
        sys.exit("no token")
    fd = os.open(TOKFILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(tok)
    print("logged in; token saved (length %d)" % len(tok))


def _pages(path, **params):
    hits, off = [], 0
    while True:
        j = _get(path, limit=20, offset=off, **params).json()
        page = j.get("hits") or []
        hits += page
        if len(page) < 20:
            return hits
        off += 20


def tasks():
    """The account's task list. Only about the last 90 days come back, even with startTime/endTime (epoch s)."""
    hits = _pages("/v1/user-service/my/tasks")
    json.dump(hits, open(_out("tasks.json"), "w"))
    for t in sorted(hits, key=lambda x: x["startTime"]):
        fil = ";".join("%s:%sg" % (m.get("filamentType"), m.get("weight")) for m in t.get("amsDetailMapping") or [])
        print(t["id"], t["startTime"][:16], "→", (t.get("endTime") or "")[:16], "| status", t.get("status"),
              "|", t.get("deviceModel"), "|", t.get("title"), "|", fil)
    print(len(hits), "tasks ->", _out("tasks.json"))


def messages():
    """Print messages (type 4): task id, title, status and HMS text for each event, much further back than tasks."""
    hits = _pages("/v1/user-service/my/messages", type=4)
    json.dump(hits, open(_out("messages.json"), "w"))
    seen = {}
    for m in sorted(hits, key=lambda x: x["createTime"]):
        t = m.get("taskMessage") or {}
        e = seen.setdefault(t.get("id"), {"title": t.get("title"), "device": t.get("deviceName"), "events": []})
        e["events"].append((m["createTime"][:16], t.get("status"), t.get("detail")))
    for tid, e in seen.items():
        print(tid, e["events"][0][0], "→", e["events"][-1][0], "| final status", e["events"][-1][1],
              "|", e["device"], "|", e["title"])
    print(len(hits), "messages ->", _out("messages.json"))


def _model_profile_from_messages(task_id):
    """The thumbnail link in a message is .../private/<model id>/<profile id>/3mf/Metadata/plate_N.png."""
    path = _out("messages.json")
    if not os.path.exists(path):
        return None
    for m in json.load(open(path)):
        t = m.get("taskMessage") or {}
        if t.get("id") == task_id and t.get("cover"):
            mm = re.match(r"/private/([^/]+)/(\d+)/3mf/", urlparse(t["cover"]).path)
            if mm:
                return mm.group(1), mm.group(2)
    return None


def configs(task_ids):
    """Download a job's config files (project_settings.config, slice_info.config, ...), not its G-code.
    Tries the task record first, then the profile named in the message log. Both are gone after ~90 days."""
    for tid in task_ids:
        tid = int(tid)
        files = []
        r = _get("/v1/user-service/my/task/%d" % tid)
        if r.status_code == 200 and "id" in r.json():
            files = ((r.json().get("extention") or {}).get("modelInfo") or {}).get("configs") or []
            src = "task record"
        else:
            mp = _model_profile_from_messages(tid)
            if not mp:
                print(tid, "task HTTP", r.status_code, "and no thumbnail path in messages.json (run `messages` first)")
                continue
            r = _get("/v1/iot-service/api/user/profile/%s" % mp[1], model_id=mp[0])
            j = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
            files = ((j or {}).get("context") or {}).get("configs") or []
            src = "profile"
            if not files:
                print(tid, "profile HTTP", r.status_code, (j or {}).get("error"))
                continue
        d = _out(str(tid))
        os.makedirs(d, mode=0o700, exist_ok=True)
        got = []
        for c in files:
            if c.get("url"):
                rr = requests.get(c["url"], timeout=60)
                open(os.path.join(d, os.path.basename(c["name"])), "wb").write(rr.content)
                got.append("%s %d" % (os.path.basename(c["name"]), rr.status_code))
        print(tid, "from", src, "->", d, "|", ", ".join(got))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "login":
        login()
    elif cmd == "tasks":
        tasks()
    elif cmd == "messages":
        messages()
    elif cmd == "configs":
        configs(sys.argv[2:])
    else:
        sys.exit(__doc__)
