#!/usr/bin/env python3
"""H14: which of Frame E's 107 hosts block AI training crawlers in robots.txt, now and in 2023-25.

The hosts and their groups are read from the pre-registration's "Frame E hosts" table, so the list is the one
committed before any fetch. For each host it reads /robots.txt

* live, from the runner, then with a browser's TLS fingerprint, then through the lab Pi (SOCKS tunnel on
  127.0.0.1:1080, one request at a time across processes, shared with ../owners/scripts/via_pi.py), and
* from the Wayback Machine snapshot closest to 2023-06-01, 2024-06-01 and 2025-06-01 within 60 days.

and decides, under RFC 9309, whether each AI crawler may fetch "/". Outputs (run from closed_vs_open_data/):

    data/e_robots.csv                one row per host and period: status, per-crawler blocks, summary flags
    data/e_robots_snapshots.jsonl.gz the robots.txt bodies as read, with their source

Bodies are untrusted data: they are parsed, never executed or followed.
"""
import csv, datetime as dt, gzip, json, os, re, sys, time
import requests
from curl_cffi import requests as cr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "owners", "scripts"))
from via_pi import _Gap, PI_PROXY  # noqa: E402  (shared Pi rate limit)

TRAINING = ["GPTBot", "CCBot", "ClaudeBot", "anthropic-ai", "Google-Extended", "Applebot-Extended", "Bytespider",
            "Meta-ExternalAgent", "cohere-ai"]
ANSWER = ["ChatGPT-User", "OAI-SearchBot", "PerplexityBot", "Claude-User", "Claude-SearchBot"]
SEARCH = ["Googlebot", "Bingbot"]  # for context: does the host block search engines too?
PERIODS = {"2023-06": dt.date(2023, 6, 1), "2024-06": dt.date(2024, 6, 1), "2025-06": dt.date(2025, 6, 1)}
WINDOW = 60
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
WB_GAP = float(os.environ.get("WB_GAP", "5"))


def hosts_from_prereg(path="PREREGISTRATION.md"):
    txt = open(path).read().split("## Frame E hosts", 1)[1]
    out = []
    for line in txt.splitlines():
        m = re.match(r"\|\s*([^|]+?)\s*\(`(closed|open|hubs)`, (\d+)\)\s*\|\s*([^|]+)\|", line)
        if not m:
            continue
        label, group, n, hosts = m.group(1), m.group(2), int(m.group(3)), [h.strip() for h in m.group(4).split(",")]
        assert len(hosts) == n, (label, len(hosts), n)
        out += [(h, group, label) for h in hosts]
    return out


# ---------------------------------------------------------------- parsing (RFC 9309)
def parse(body):
    """[(set of user-agent tokens, [(kind, pattern)])] and the Content-Signal lines."""
    groups, cur, in_rules, signals = [], None, False, []
    for raw in body.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if cur is None or in_rules:
                cur = (set(), [])
                groups.append(cur)
                in_rules = False
            cur[0].add(v.split("/")[0].strip().lower())
        elif k in ("allow", "disallow"):
            if cur is None:
                continue
            in_rules = True
            cur[1].append((k, v))
        elif k == "content-signal":
            signals.append(v)
    return groups, signals


def _matches(pattern, path):
    if pattern == "":
        return False
    rx = "^" + re.escape(pattern).replace(r"\*", ".*")
    if rx.endswith(r"\$"):
        rx = rx[:-2] + "$"
    return re.match(rx, path) is not None


def rules_for(groups, token):
    t = token.lower()
    named = [g for g in groups if t in g[0]]
    use = named or [g for g in groups if "*" in g[0]]
    return [r for g in use for r in g[1]], bool(named)


def allowed(rules, path):
    best = None  # (length, is_allow)
    for kind, pat in rules:
        if _matches(pat, path):
            cand = (len(pat), kind == "allow")
            if best is None or cand > best:
                best = cand
    return True if best is None else best[1]


def assess(body):
    groups, signals = parse(body)
    out = {}
    for tok in TRAINING + ANSWER + SEARCH:
        rules, named = rules_for(groups, tok)
        out[tok] = {"root_blocked": not allowed(rules, "/"), "deep_blocked": not allowed(rules, "/x"),
                    "named": named, "partial": named and any(k == "disallow" and p for k, p in rules)}
    sig = " ".join(signals).lower().replace(" ", "")
    out["_content_signal_ai_train_no"] = "ai-train=no" in sig
    out["_n_groups"] = len(groups)
    return out


# ---------------------------------------------------------------- fetching
def looks_like_robots(status, body):
    if status == 404 or status == 410:
        return "none"
    if status != 200:
        return None
    head = body[:2000].lstrip().lower()
    if head.startswith(b"<") or b"<html" in head:
        return None
    return "ok"


def live(host):
    url = f"https://{host}/robots.txt"
    tried = []
    for route in ("runner", "runner-tls", "pi"):
        try:
            if route == "runner":
                r = requests.get(url, headers={"User-Agent": UA}, timeout=(10, 20), allow_redirects=True)
                status, body, final = r.status_code, r.content[:2_000_000], r.url
            elif route == "runner-tls":
                r = cr.get(url, impersonate="chrome", timeout=20, allow_redirects=True)
                status, body, final = r.status_code, (r.content or b"")[:2_000_000], str(r.url)
            else:
                with _Gap("pi", 3):
                    r = cr.get(url, impersonate="chrome", timeout=30, allow_redirects=True,
                               proxies={"http": PI_PROXY, "https": PI_PROXY}, max_recv_speed=500_000)
                status, body, final = r.status_code, (r.content or b"")[:2_000_000], str(r.url)
        except Exception as e:
            tried.append(f"{route}:ERR {type(e).__name__}")
            continue
        tried.append(f"{route}:{status}")
        kind = looks_like_robots(status, body)
        if kind:
            return {"status": kind, "route": route, "http": status, "final_url": final, "body": body, "tried": tried}
    return {"status": "unreachable", "route": "", "http": "", "final_url": "", "body": b"", "tried": tried}


import threading
_wb_lock, _wb_last = threading.Lock(), [0.0]
_runner_refused = [3 if os.environ.get("WB_VIA_PI") else 0]  # WB_VIA_PI=1: a second lane through the Pi
CACHE = os.environ.get("ROBOTS_CACHE", "/tmp/robots_cache.jsonl")


def _wb_get(url, params=None, gap=None):
    """GET from the Internet Archive, one request at a time, at least `gap` seconds apart (default WB_GAP).
    After three consecutive runner timeouts the archive is reached through the lab Pi instead (one request at a
    time, shared with the other scripts that use the Pi)."""
    gap = WB_GAP if gap is None else gap
    for attempt in range(3):
        with _wb_lock:
            wait = gap - (time.time() - _wb_last[0])
            if wait > 0:
                time.sleep(wait)
            try:
                if _runner_refused[0] < 3:
                    r = requests.get(url, params=params, headers={"User-Agent": "open-data-study research-script"},
                                     timeout=(6, 30))
                    _runner_refused[0] = 0 if not os.environ.get("WB_VIA_PI") else 3
                else:
                    with _Gap("pi", 3):
                        r = cr.get(url, params=params, impersonate="chrome", timeout=40,
                                   proxies={"https": PI_PROXY}, max_recv_speed=500_000)
            except Exception:
                r = None
                _runner_refused[0] += 1
            _wb_last[0] = time.time()
        if r is None:
            continue
        if r.status_code in (429, 502, 503, 504):
            time.sleep(30 * (attempt + 1))
            continue
        return r
    return None


def _snapshot(ts, orig):
    s = _wb_get(f"https://web.archive.org/web/{ts}id_/{orig}")
    if s is None:
        return None
    kind = looks_like_robots(s.status_code, s.content)
    if kind:
        return {"status": kind, "snapshot": ts, "http": s.status_code, "body": s.content[:2_000_000], "original": orig}
    return None


def wayback(host, target):
    """The snapshot of host/robots.txt with status 200 (or 404/410: no robots.txt) closest to target, within WINDOW
    days: the availability API first, then the CDX index sorted by closeness."""
    t0 = dt.datetime.combine(target, dt.time())
    within = lambda ts: abs((dt.datetime.strptime(ts[:14], "%Y%m%d%H%M%S") - t0).days) <= WINDOW
    for scheme in ("https", "http"):
        r = _wb_get("https://archive.org/wayback/available",
                    {"url": f"{scheme}://{host}/robots.txt", "timestamp": target.strftime("%Y%m%d")}, gap=1.5)
        try:
            snap = ((r.json() or {}).get("archived_snapshots") or {}).get("closest") or {} if r is not None else {}
        except Exception:
            snap = {}
        if snap.get("timestamp") and str(snap.get("status")) == "200" and within(snap["timestamp"]):
            got = _snapshot(snap["timestamp"], f"{scheme}://{host}/robots.txt")
            if got:
                return got
    lo, hi = target - dt.timedelta(days=WINDOW), target + dt.timedelta(days=WINDOW)
    r = _wb_get("https://web.archive.org/cdx/search/cdx",
                {"url": f"{host}/robots.txt", "output": "json", "from": lo.strftime("%Y%m%d"),
                 "to": hi.strftime("%Y%m%d"), "fl": "timestamp,original,statuscode", "closest":
                 target.strftime("%Y%m%d"), "sort": "closest", "filter": "statuscode:(200|404|410)", "limit": "5"})
    if r is None or r.status_code != 200:
        return {"status": "wayback_error", "http": getattr(r, "status_code", "ERR"), "body": b""}
    try:
        rows = r.json()[1:]
    except Exception:
        rows = []
    rows = [x for x in rows if within(x[0])]
    if not rows:
        return {"status": "no_snapshot", "body": b""}
    rows.sort(key=lambda x: abs((dt.datetime.strptime(x[0][:14], "%Y%m%d%H%M%S") - t0).total_seconds()))
    for ts, orig, st in rows[:2]:
        if st in ("404", "410"):
            return {"status": "none", "snapshot": ts, "http": int(st), "body": b"", "original": orig}
        got = _snapshot(ts, orig)
        if got:
            return got
    return {"status": "wayback_unreadable", "body": b""}


def _load_cache():
    out = {}
    if os.path.exists(CACHE):
        for line in open(CACHE):
            x = json.loads(line)
            x["body"] = x["body"].encode("utf-8")
            out[(x["host"], x["period"])] = x
    return out


def _save(host, period, res):
    x = {k: v for k, v in res.items() if k != "body"}
    x.update({"host": host, "period": period, "body": (res.get("body") or b"").decode("utf-8", "replace")})
    with open(CACHE, "a") as f:
        f.write(json.dumps(x) + "\n")


def one_host(item, cache):
    host, group, label = item
    results = {}
    if (host, "live") in cache:
        results["live"] = cache[(host, "live")]
    else:
        results["live"] = live(host)
        _save(host, "live", results["live"])
    return results


def main():
    os.makedirs("data", exist_ok=True)
    hosts = hosts_from_prereg()
    print(len(hosts), "hosts", file=sys.stderr)
    only = set(sys.argv[1:])
    rows, snaps = [], []
    from concurrent.futures import ThreadPoolExecutor
    todo = [h for h in hosts if not only or h[0] in only]
    cache = _load_cache()
    with ThreadPoolExecutor(max_workers=6) as ex:  # live robots.txt: different sites, in parallel
        lives = list(ex.map(lambda h: one_host(h, cache), todo))
    done = []
    for (host, group, label), res in zip(todo, lives):  # the archive: one request at a time
        for p, d in PERIODS.items():
            if (host, p) in cache:
                res[p] = cache[(host, p)]
            else:
                res[p] = wayback(host, d)
                _save(host, p, res[p])
        print(time.strftime("%H:%M:%S"), host, {k: v["status"] for k, v in res.items()}, file=sys.stderr,
              flush=True)
        done.append((host, group, label, res))
    for i, (host, group, label, results) in enumerate(done):
        for period, res in results.items():
            body = res.get("body") or b""
            text = body.decode("utf-8", "replace")
            row = {"host": host, "group": group, "group_label": label, "period": period,
                   "status": res["status"], "source": res.get("route") or res.get("snapshot", ""),
                   "http": res.get("http", ""), "bytes": len(body)}
            if res["status"] in ("ok", "none"):
                a = assess(text if res["status"] == "ok" else "")
                blocked = [t for t in TRAINING if a[t]["root_blocked"]]
                row.update({
                    "n_training_blocked": len(blocked), "training_blocked": " ".join(blocked),
                    "any_training_blocked": int(bool(blocked)),
                    "any_training_deep_blocked": int(any(a[t]["deep_blocked"] for t in TRAINING)),
                    "any_training_named": int(any(a[t]["named"] for t in TRAINING)),
                    "any_training_partial": int(any(a[t]["partial"] and not a[t]["root_blocked"] for t in TRAINING)),
                    "answer_blocked": " ".join(t for t in ANSWER if a[t]["root_blocked"]),
                    "search_blocked": " ".join(t for t in SEARCH if a[t]["root_blocked"]),
                    "content_signal_ai_train_no": int(a["_content_signal_ai_train_no"]), "n_groups": a["_n_groups"]})
                for t in TRAINING:
                    row["block_" + t] = int(a[t]["root_blocked"])
            rows.append(row)
            snaps.append({"host": host, "period": period, "status": res["status"], "source": row["source"],
                          "tried": res.get("tried", ""), "final_url": res.get("final_url", res.get("original", "")),
                          "body": text})
        live_row = [r for r in rows if r["host"] == host and r["period"] == "live"][0]
        print(f"{i+1:3d} {host:36s} live={live_row['status']:11s} {live_row.get('training_blocked','')}",
              file=sys.stderr, flush=True)
    cols = ["host", "group", "group_label", "period", "status", "source", "http", "bytes", "n_training_blocked",
            "training_blocked", "any_training_blocked", "any_training_deep_blocked", "any_training_named",
            "any_training_partial", "answer_blocked", "search_blocked", "content_signal_ai_train_no", "n_groups"] + \
           ["block_" + t for t in TRAINING]
    suffix = "_partial" if only else ""
    with open(f"data/e_robots{suffix}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    with gzip.open(f"data/e_robots_snapshots{suffix}.jsonl.gz", "wt") as f:
        for s in snaps:
            f.write(json.dumps(s) + "\n")
    print("wrote", len(rows), "rows", file=sys.stderr)


if __name__ == "__main__":
    main()
