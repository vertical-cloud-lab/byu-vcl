"""Round 21, render run V2 (issue #516): publish a finished clip from out/r21/ and record where it went.

For each clip (its path under out/r21/ without .mp4, e.g. instruments/ot2_corrosion_prep):

1. its encoded MP4 goes into the Hugging Face dataset byu-vcl/vertical-lab-renders (private) at r21/v2/<clip>.mp4,
   the layout the dataset's card gives (one folder per render run of the 2026-12-05 integration plan);
2. the same file goes up on the lab's YouTube channel, unlisted (youtube/yt_service.py, the upload-only token);
3. the clip's JSON (out/clean/<clip>.json, which the render wrote next to its clean copy) gets a "published" block: the
   file's path, bytes and sha256, the dataset's path and revision, the video id, and the inline audit's counts from
   out/collisions/<clip>.json; and out/youtube.json gets the upload under "../r21/<clip>.mp4" (keys are relative to
   out/mp4, as the highlights' are).

    python3 r21v2_publish.py CLIP --title "..." [--description-file F] [--commit SHA] [--no-youtube] [--no-hf]
    python3 r21v2_publish.py CLIP --record-only        # write the JSON from what is already published (re-runs)

Needs HF_TOKEN and YOUTUBE_UPLOAD_TOKEN_PICKLE_B64 (repo secrets in claude.yml's env); neither is ever printed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = "byu-vcl/vertical-lab-renders"
RUN = "v2"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def audit_counts(clip: str) -> dict:
    p = OUT / "collisions" / f"{clip}.json"
    if not p.exists():
        return {}
    a = json.loads(p.read_text())
    mv = a.get("movers") or {}
    return dict(file=str(p.relative_to(HERE)), rules=a.get("rules_version"), frames_checked=a.get("frames_checked"),
                frames_with_collisions=a.get("frames_with_collisions"),
                movers_frames_checked=mv.get("frames_checked"), movers_frames=mv.get("frames_with_collisions"),
                frames_with_collisions_all=a.get("frames_with_collisions_all"))


def hf_upload(src: Path, path_in_repo: str, message: str) -> str:
    from huggingface_hub import HfApi
    api = HfApi(token=os.environ["HF_TOKEN"])
    info = api.upload_file(path_or_fileobj=str(src), path_in_repo=path_in_repo, repo_id=REPO, repo_type="dataset",
                           commit_message=message)
    return info.oid


def yt_upload(src: Path, title: str, description: str) -> str:
    sys.path.insert(0, str(HERE.parent / "youtube"))
    import yt_service
    return yt_service.upload_video(str(src), title, description, privacy="unlisted")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("clip")
    ap.add_argument("--title", default="")
    ap.add_argument("--description-file")
    ap.add_argument("--commit", default="", help="the commit the clip was rendered from")
    ap.add_argument("--no-youtube", action="store_true")
    ap.add_argument("--no-hf", action="store_true")
    ap.add_argument("--record-only", action="store_true")
    a = ap.parse_args()

    src = OUT / "r21" / f"{a.clip}.mp4"
    if not src.exists():
        sys.exit(f"{src} is missing")
    meta_p = OUT / "clean" / f"{a.clip}.json"
    meta = json.loads(meta_p.read_text()) if meta_p.exists() else {"name": a.clip}
    pub = meta.get("published", {})
    digest, size = sha256(src), src.stat().st_size
    if pub.get("sha256") not in (None, digest) and not a.record_only:
        print(f"note: {a.clip}'s published sha256 was {pub['sha256'][:12]}, the file is now {digest[:12]}")
    commit = a.commit or subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                        cwd=HERE).stdout.strip()
    pub.update(file=f"vertical-lab/out/r21/{a.clip}.mp4", bytes=size, sha256=digest, rendered_from=commit,
               run=f"round 21, {RUN.upper()} (issue #516)")
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not a.record_only and not a.no_hf:
        path_in_repo = f"r21/{RUN}/{a.clip}.mp4"
        rev = hf_upload(src, path_in_repo, f"byu-vcl issue 516 ({RUN.upper()}): {a.clip}.mp4, sha256 {digest[:12]}")
        pub["hf"] = dict(repo=f"datasets/{REPO}", path=path_in_repo, revision=rev, sha256=digest, uploaded=now)
        print(f"hf: {REPO}/{path_in_repo} @ {rev[:10]}")
    yt_entry = None
    if not a.record_only and not a.no_youtube:
        if not a.title or len(a.title) > 100:
            sys.exit("--title is needed for the YouTube upload, at most 100 characters (YouTube refuses longer)")
        desc = Path(a.description_file).read_text().strip() if a.description_file else ""
        vid = yt_upload(src, a.title, desc)
        pub["youtube"] = dict(id=vid, privacy="unlisted", title=a.title, uploaded=now, sha256=digest)
        yt_entry = dict(id=vid, sha256=digest, bytes=size, commit=commit, uploaded=now, title=a.title,
                        privacy="unlisted", hf=pub.get("hf", {}).get("path"))
        print(f"youtube: https://www.youtube.com/watch?v={vid} (unlisted)")
    aud = audit_counts(a.clip)
    if aud:
        pub["audit"] = aud
    meta["published"] = pub
    meta_p.parent.mkdir(parents=True, exist_ok=True)
    meta_p.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print("->", meta_p.relative_to(HERE))
    if yt_entry:
        yp = OUT / "youtube.json"
        yt = json.loads(yp.read_text())
        key = f"../r21/{a.clip}.mp4"
        prev = yt["videos"].get(key, [])
        for e in prev:
            e.setdefault("superseded_by", yt_entry["id"])
        yt["videos"][key] = prev + [yt_entry]
        yp.write_text(json.dumps(yt, indent=1, ensure_ascii=False) + "\n")
        print("->", yp.relative_to(HERE), key)


if __name__ == "__main__":
    main()
