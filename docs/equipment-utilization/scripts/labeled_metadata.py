"""Timestamps of every cited record, and the zipped, labelled metadata behind the utilization figures.

    python docs/equipment-utilization/scripts/labeled_metadata.py times   # -> data/record_times.csv
    python docs/equipment-utilization/scripts/labeled_metadata.py zip     # -> labeled_metadata.zip

Needs /tmp/util/corpus.pkl (scripts/fetch_gh.py, then scripts/corpus.py) and /tmp/util/yt/youtube.json
(scripts/fetch_yt.py). `times` must run before compute_time_utilization.py; `zip` after it, because the zip
includes sessions.csv.

Before anything is written, record text is scanned for credentials: common token formats, connection strings with
a password, private-key blocks, and the values of this session's own credential environment variables. Matches are
replaced with [REDACTED]. Only counts are printed, never a matched value.
"""
import glob
import io
import json
import os
import re
import sys
import zipfile

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = "/tmp/util/corpus.pkl"
YOUTUBE = "/tmp/util/yt/youtube.json"
TZ = "America/Denver"

# Automatic keyword labels. These say only that a record mentions an instrument; `cited_for` is the verified label.
MENTIONS = {
    "ot2": r"\bOT-?2\b|opentrons",
    "opentrons-p20-pipette": r"\bP20\b",
    "opentrons-p300-pipette": r"\bP300\b",
    "ot2-temperature-module": r"temperature module|temp ?deck",
    "opentrons-heater-shaker": r"heater[- ]?shaker",
    "color-sensor": r"AS7341|colou?r sensor",
    "ad-hr-100a-balance": r"HR-?100A|\bA&D\b|analytical balance",
    "autotrickler-v4": r"auto ?trickler",
    "powder-doser-d1pr": r"\bd1pr\b|powder doser",
    "repowder-atomizer": r"atomi[sz]er|re ?powder|amazemet",
    "powder-sieves": r"\bsieve",
    "cubxl": r"\bcub ?xl\b|\bcubos\b",
    "vial-stirrer": r"vial[- ]stirrer|stir(?:rer)? module",
    "ezstat-pro": r"ez ?stat|potentiostat",
    "piper-arm": r"\bpiper\b|agilex",
    "bambu-h2d": r"\bH2D\b|theoden",
    "bambu-a1-mini": r"\bA1 ?mini\b|thumbelina",
    "bambu-a1-mini-tinkerbell": r"tinkerbell",
    "drop-tower": r"drop[- ]tower|lansmont",
    "caliber": r"\bSEM\b|\bEDS\b|\bEBSD\b",
}
MENTION_RE = {k: re.compile(v, re.I) for k, v in MENTIONS.items()}

TOKEN_PATTERNS = {
    "github token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})",
    "hugging face token": r"\bhf_[A-Za-z0-9]{30,}",
    "api key (sk-)": r"\bsk-[A-Za-z0-9_\-]{24,}",
    "aws key id": r"\bAKIA[0-9A-Z]{16}\b",
    "google api key": r"\bAIza[0-9A-Za-z_\-]{35}",
    "slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "tailscale key": r"\btskey-[A-Za-z0-9-]{10,}",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)",
}
URI_PASSWORD = re.compile(r"((?:mongodb(?:\+srv)?|mqtts?|postgres(?:ql)?|mysql|redis|amqps?)://[^:/\s@]+:)([^@\s]+)(@)")
SECRET_ENV = re.compile(r"TOKEN|SECRET|PASSWORD|PASSWD|_KEY$|_PAT$|_URI$|HOSTNAME|ACCESS_CODE|SEED|PICKLE|BROKER|TAILNET|_IP$|_EMAIL$")


def redactor():
    """Return (redact(text) -> text, counts). Values of credential-like env vars are matched but never printed."""
    values = sorted({v for k, v in os.environ.items() if SECRET_ENV.search(k) and v and len(v) >= 6}, key=len, reverse=True)
    pats = {name: re.compile(p) for name, p in TOKEN_PATTERNS.items()}
    counts = {}

    def redact(text):
        if not isinstance(text, str) or not text:
            return text
        for v in values:
            if v in text:
                counts["session credential value"] = counts.get("session credential value", 0) + text.count(v)
                text = text.replace(v, "[REDACTED]")
        for name, p in pats.items():
            text, n = p.subn("[REDACTED]", text)
            if n:
                counts[name] = counts.get(name, 0) + n
        text, n = URI_PASSWORD.subn(lambda m: m.group(1) + "[REDACTED]" + m.group(3), text)
        if n:
            counts["password in a connection string"] = counts.get("password in a connection string", 0) + n
        return text

    return redact, counts


def video_index():
    d = json.load(open(YOUTUBE))
    rows = []
    for ch, v in d.items():
        member = {}
        for pid, p in v["playlists"].items():
            for vid in p["videoIds"]:
                member.setdefault(vid, []).append(p["title"])
        for x in v["videos"]:
            sn, live = x["snippet"], x.get("liveStreamingDetails") or {}
            rows.append(dict(
                video_id=x["id"], url=f"https://youtu.be/{x['id']}", channel=ch, title=sn["title"],
                description=sn.get("description", ""), published_utc=sn["publishedAt"],
                duration_h=pd.Timedelta(x["contentDetails"].get("duration", "PT0S")).total_seconds() / 3600
                if x["contentDetails"].get("duration") not in (None, "P0D") else 0.0,
                live_start_utc=live.get("actualStartTime"), live_end_utc=live.get("actualEndTime"),
                kind="livestream archive" if live.get("actualStartTime") else "upload",
                recording_date=(x.get("recordingDetails") or {}).get("recordingDate"),
                playlists="; ".join(member.get(x["id"], [])), privacy=(x.get("status") or {}).get("privacyStatus")))
    return pd.DataFrame(rows)


def evidence_links():
    """One row per (instrument, day, cited link): what the earlier evidence pass says that link shows."""
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, "evidence", "*.json"))):
        data = json.load(open(f))
        for e in data if isinstance(data, list) else [data]:
            for key in ("purchased", "arrived", "first_operated", "end"):
                ev = (e.get(key) or {}).get("evidence")
                if ev:
                    out.append(dict(slug=e["slug"], instrument=e["instrument"], date=(e.get(key) or {}).get("date"),
                                    label=f"acquisition: {key}", what=(e.get(key) or {}).get("note"), outcome=None,
                                    hours=None, confidence=None, link=ev))
            for d in e.get("days") or []:
                for u in d.get("evidence") or []:
                    out.append(dict(slug=e["slug"], instrument=e["instrument"], date=d["date"], label=d["category"],
                                    what=d.get("what"), outcome=d.get("outcome"), hours=d.get("hours"),
                                    confidence=d.get("confidence"), link=u))
    return pd.DataFrame(out)


def yt_id(u):
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:watch\?v=|live/|shorts/))([A-Za-z0-9_-]{11})", u or "")
    return m.group(1) if m else None


def times():
    df = pd.read_pickle(CORPUS)
    vids = video_index().set_index("video_id")
    links = evidence_links()
    by_url = df.drop_duplicates("url").set_index("url")
    commits = df[df.kind == "commit"]
    rows = []
    for u in sorted(set(links.link.dropna())):
        r = dict(link=u, source=None, kind=None, created_utc=None, duration_h=None, live_start_utc=None, live_end_utc=None)
        vid = yt_id(u)
        if vid:
            r["source"] = "youtube"
            if vid in vids.index:
                v = vids.loc[vid]
                r.update(kind=v.kind, created_utc=v.published_utc, duration_h=v.duration_h,
                         live_start_utc=v.live_start_utc, live_end_utc=v.live_end_utc)
        elif "github.com" in u:
            r["source"] = "github"
            key = u.split("?")[0].rstrip("/")
            hit = by_url.loc[key] if key in by_url.index else None
            if hit is None:
                m = re.search(r"github\.com/vertical-cloud-lab/([^/]+)/commit/([0-9a-f]{7,40})", u)
                if m:
                    c = commits[(commits.repo == m.group(1)) & commits.url.str.contains("/commit/" + m.group(2))]
                    hit = c.iloc[0] if len(c) else None
            if hit is not None:
                r.update(kind=hit.kind, created_utc=hit.created.isoformat())
            elif re.search(r"/(blob|tree)/", u):
                r["kind"] = "file (no timestamp)"
        else:
            r["source"], r["kind"] = "device record", "file listing (no timestamp)"
        rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "data", "record_times.csv"), index=False)
    run_videos(vids.reset_index())
    print(out.groupby(["source", "kind"], dropna=False).size().to_string())
    print("with a timestamp:", out.created_utc.notna().sum(), "of", len(out))


MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def title_date(title, published_utc):
    """The run date a video title names (10/27/2026, 11-10-2026, (Oct 2), November 17th), else its upload date."""
    m = re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d\d)\b", title)
    if m:
        return f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}"
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (\d{1,2})(?:st|nd|rd|th)?\b", title, re.I)
    year = pd.Timestamp(published_utc).tz_convert(TZ).year
    if m:
        return f"{year}-{MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"
    return pd.Timestamp(published_utc).tz_convert(TZ).strftime("%Y-%m-%d")


def run_videos(vids):
    """Footage of each atomizer run day, from the channel's own *Atomizer Runs* playlist."""
    v = vids[vids.playlists.str.contains("Atomizer Runs", na=False)].copy()
    v["run_date"] = [title_date(t, p) for t, p in zip(v.title, v.published_utc)]
    v[["video_id", "url", "title", "published_utc", "duration_h", "run_date"]].sort_values("run_date").to_csv(
        os.path.join(HERE, "data", "atomizer_run_videos.csv"), index=False)
    print(v.groupby("run_date").duration_h.agg(["size", "sum"]).round(2).to_string())


def mentions(text):
    return ";".join(k for k, p in MENTION_RE.items() if p.search(text or ""))


def make_zip():
    redact, counts = redactor()
    df = pd.read_pickle(CORPUS).reset_index(drop=True)
    links = evidence_links()
    cite = links.assign(tag=links.slug + "|" + links.date.fillna("") + "|" + links.label)
    cited = cite.groupby("link").tag.apply(lambda s: ";".join(sorted(set(s))))
    gh = pd.DataFrame(dict(
        record_id=[f"gh{i:05d}" for i in range(len(df))], repo=df.repo, kind=df.kind,
        number=df.number.astype("Int64"), title=df.title.map(redact), created_utc=df.created.dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        created_local=df.created.dt.tz_convert(TZ).dt.strftime("%Y-%m-%d %H:%M"), author=df.author, url=df.url,
        body=df.body.map(redact)))
    gh["cited_for"] = gh.url.map(cited).fillna("")
    gh["mentions"] = (gh.title.fillna("") + "\n" + gh.body.fillna("")).map(mentions)
    vids = video_index()
    vids["title"] = vids.title.map(redact)
    vids["description"] = vids.description.map(redact)
    vids["cited_for"] = vids.video_id.map(cite.assign(v=cite.link.map(yt_id)).dropna(subset=["v"]).groupby("v").tag.apply(
        lambda s: ";".join(sorted(set(s))))).fillna("")
    vids["mentions"] = (vids.title + "\n" + vids.description).map(mentions)
    for c in ("what", "outcome"):
        links[c] = links[c].map(redact)
    rt = pd.read_csv(os.path.join(HERE, "data", "record_times.csv"))
    links = links.merge(rt.rename(columns={"created_utc": "link_created_utc", "kind": "link_kind"})[
        ["link", "link_kind", "link_created_utc", "duration_h"]], on="link", how="left")
    readme = open(os.path.join(HERE, "scripts", "LABELED_METADATA_README.md")).read()
    stats = (f"\n## This build\n\n- GitHub records: {len(gh):,} ({(gh.cited_for != '').sum():,} cited as evidence, "
             f"{(gh.mentions != '').sum():,} mention an instrument)\n- YouTube videos: {len(vids):,} "
             f"({(vids.cited_for != '').sum():,} cited as evidence)\n- Evidence links: {len(links):,}\n- Redactions: "
             + (", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "none") + "\n")
    path = os.path.join(HERE, "labeled_metadata.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("README.md", readme + stats)
        for name, frame in [("github_records.csv", gh), ("youtube_videos.csv", vids), ("evidence_links.csv", links)]:
            buf = io.StringIO()
            frame.to_csv(buf, index=False)
            z.writestr(name, buf.getvalue())
        for name in ("daily_log.csv", "sessions.csv", "utilization.csv", "time_utilization.csv", "costs.csv",
                     "data/record_times.csv", "data/livestreams.csv", "data/cubos_campaigns.csv", "data/a1mini_storage_files.csv"):
            p = os.path.join(HERE, name)
            if os.path.exists(p):
                z.write(p, name)
    print(stats)
    print("wrote", path, round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    {"times": times, "zip": make_zip}[sys.argv[1]]()
