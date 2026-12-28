#!/usr/bin/env python3
"""H12, Frame C: the 1,000 most-liked public datasets on the Hugging Face Hub, and their owners.

Run from closed_vs_open_data/. Uses the public API (with HF_TOKEN from the environment, if set, only to raise the
rate limit; it is never printed). Outputs:

    data/c_datasets.csv   one row per dataset: likes, 30-day and all-time downloads, gating, licence, tasks, size
    data/c_owners.csv     one row per namespace: organization or personal account, profile fields, frame totals
    data/c_harvest_log.json  when and how the harvest ran
"""
import csv, datetime as dt, json, os, re, sys, time
import requests

API = "https://huggingface.co/api"
N = 1000
S = requests.Session()
if os.environ.get("HF_TOKEN"):
    S.headers["Authorization"] = "Bearer " + os.environ["HF_TOKEN"]
S.headers["User-Agent"] = "open-data-study research-script"
EXPAND = ["author", "likes", "downloads", "downloadsAllTime", "gated", "tags", "createdAt", "lastModified",
          "private", "disabled", "cardData", "description"]


def get(url, params=None):
    for attempt in range(5):
        r = S.get(url, params=params, timeout=60)
        if r.status_code == 429:
            time.sleep(30 * (attempt + 1))
            continue
        return r
    return r


def datasets():
    out, url = [], f"{API}/datasets"
    params = [("sort", "likes"), ("direction", "-1"), ("limit", "500")] + [("expand[]", e) for e in EXPAND]
    while url and len(out) < N:
        r = get(url, params)
        r.raise_for_status()
        out += r.json()
        nxt = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link", ""))
        url, params = (nxt.group(1), None) if nxt else (None, None)
        time.sleep(0.5)
    return out[:N]


def tagvals(tags, prefix):
    return "|".join(t.split(":", 1)[1] for t in tags if t.startswith(prefix + ":"))


def main():
    os.makedirs("data", exist_ok=True)
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    ds = datasets()
    rows = []
    for rank, d in enumerate(ds, 1):
        tags = d.get("tags") or []
        card = d.get("cardData") or {}
        lic = card.get("license") if isinstance(card, dict) else None
        if isinstance(lic, list):
            lic = "|".join(map(str, lic))
        rows.append({
            "rank": rank, "id": d["id"], "owner": d["id"].split("/")[0] if "/" in d["id"] else "",
            "likes": d.get("likes", 0), "downloads_30d": d.get("downloads", 0),
            "downloads_all_time": d.get("downloadsAllTime", ""), "gated": d.get("gated", False),
            "disabled": d.get("disabled", False), "license_tag": tagvals(tags, "license"),
            "license_card": lic or "", "task_categories": tagvals(tags, "task_categories"),
            "modality": tagvals(tags, "modality"), "size_categories": tagvals(tags, "size_categories"),
            "language": tagvals(tags, "language")[:80], "created": (d.get("createdAt") or "")[:10],
            "last_modified": (d.get("lastModified") or "")[:10],
            "pretty_name": (card.get("pretty_name") if isinstance(card, dict) else "") or "",
            "description": re.sub(r"\s+", " ", d.get("description") or "")[:300]})
    with open("data/c_datasets.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "datasets; likes range", rows[-1]["likes"], "-", rows[0]["likes"], file=sys.stderr)

    owners = {}
    for r in rows:
        o = owners.setdefault(r["owner"], {"owner": r["owner"], "n_datasets": 0, "likes": 0, "downloads_30d": 0,
                                           "downloads_all_time": 0, "top_datasets": []})
        o["n_datasets"] += 1
        o["likes"] += int(r["likes"] or 0)
        o["downloads_30d"] += int(r["downloads_30d"] or 0)
        o["downloads_all_time"] += int(r["downloads_all_time"] or 0)
        if len(o["top_datasets"]) < 3:
            o["top_datasets"].append(r["id"].split("/", 1)[-1])
    out = []
    for i, (name, o) in enumerate(sorted(owners.items(), key=lambda kv: -kv[1]["likes"])):
        kind, prof = "unknown", {}
        if not name:
            kind = "canonical"  # legacy datasets without a namespace
        else:
            r = get(f"{API}/organizations/{name}/overview")
            if r.status_code == 200:
                kind, prof = "organization", r.json()
            else:
                r = get(f"{API}/users/{name}/overview")
                if r.status_code == 200:
                    kind, prof = "user", r.json()
            time.sleep(0.25)
        out.append({"owner": name, "kind": kind, "fullname": prof.get("fullname", ""),
                    "details": re.sub(r"\s+", " ", str(prof.get("details") or ""))[:300],
                    "is_verified": prof.get("isVerified", ""), "plan": prof.get("plan", ""),
                    "num_users": prof.get("numUsers", ""), "num_models": prof.get("numModels", ""),
                    "num_datasets_total": prof.get("numDatasets", ""), "num_followers": prof.get("numFollowers", ""),
                    "n_datasets": o["n_datasets"], "likes": o["likes"], "downloads_30d": o["downloads_30d"],
                    "downloads_all_time": o["downloads_all_time"], "top_datasets": " | ".join(o["top_datasets"])})
        if (i + 1) % 100 == 0:
            print(i + 1, "owners", file=sys.stderr, flush=True)
    with open("data/c_owners.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    json.dump({"started_utc": started, "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "endpoint": f"{API}/datasets?sort=likes&direction=-1", "n_datasets": len(rows),
               "n_owners": len(out), "expand": EXPAND, "authenticated": bool(os.environ.get("HF_TOKEN"))},
              open("data/c_harvest_log.json", "w"), indent=1)
    from collections import Counter
    print(Counter(o["kind"] for o in out), file=sys.stderr)


if __name__ == "__main__":
    main()
