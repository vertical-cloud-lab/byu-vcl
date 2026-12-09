"""Round 21 (#303, PR #318; V4 is #518): keep each rendered file where the long-form build can fetch it without going
through YouTube, and record where.

Sterling (#518): "No render survives a runner, and round 19's long-form was 42 parts cut from a YouTube copy. Upload
each finished clip unlisted, and also keep the encoded file somewhere the long-form build can fetch it without going
through YouTube (a dataset under the lab's Hugging Face account, with `HF_TOKEN`, is what the LPBF videos use).
Record each file's path and sha256 in the clip's JSON."

    python3 keep_r21.py put v4 out/r21v4/alloy_prep.mp4 ...   # -> byu-vcl/vertical-lab-renders: r21/v4/alloy_prep.mp4
    python3 keep_r21.py get v4 alloy_prep.mp4 [DEST]            # fetch one back (HF_TOKEN), checking its sha256
    python3 keep_r21.py list [v4]                               # what out/r21<run>.json records

Each file goes to the private dataset byu-vcl/vertical-lab-renders under r21/<run>/ (its path under out/r21<run>/ kept),
and its sha256, size, frames and the dataset path are written (a) into the JSON the render wrote beside it
(out/r21<run>/<name>.json, under "kept"; that JSON is committed with `git add -f`, the MP4 is not) and (b) into
out/r21<run>.json, the run's list. `youtube` in either is filled when the file (or a cut it is part of) is uploaded.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
REPO = "byu-vcl/vertical-lab-renders"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets,width,height,r_frame_rate:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    s, f = d["streams"][0], d["format"]
    num, den = (int(v) for v in s["r_frame_rate"].split("/"))
    return dict(frames=int(s["nb_read_packets"]), fps=round(num / den, 3), size=[s["width"], s["height"]],
                seconds=round(float(f["duration"]), 2))


def manifest(run: str) -> Path:
    return OUT / f"r21{run}.json"


def load(run: str) -> dict:
    p = manifest(run)
    if p.exists():
        return json.loads(p.read_text())
    return dict(repo=REPO, repo_type="dataset", private=True,
                note="Round 21's renders by run " + run + " (byu-vcl #518 for v4): each file kept in the Hugging Face "
                     "dataset at path, with its sha256. Fetch with HF_TOKEN: python3 keep_r21.py get " + run + " NAME",
                files={})


def put(run: str, paths: list[str]) -> None:
    from huggingface_hub import HfApi
    api = HfApi(token=os.environ["HF_TOKEN"])
    rec = load(run)
    base = OUT / f"r21{run}"
    commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                            cwd=HERE).stdout.strip()
    for a in paths:
        p = Path(a).resolve()
        rel = p.relative_to(base.resolve()).as_posix()
        dst = f"r21/{run}/{rel}"
        digest = sha256(p)
        info = dict(path=dst, sha256=digest, bytes=p.stat().st_size, **probe(p), code_commit=commit,
                    kept=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        old = rec["files"].get(rel)
        if old and old.get("sha256") == digest:
            print(f"{rel}: already kept ({digest[:12]})")
        else:
            api.upload_file(path_or_fileobj=str(p), path_in_repo=dst, repo_id=REPO, repo_type="dataset",
                            commit_message=f"round 21 {run}: {rel} ({digest[:12]})")
            print(f"{rel} -> {REPO}:{dst} ({info['bytes'] / 1e6:.1f} MB, {info['frames']} frames, {digest[:12]})")
        if old and old.get("youtube"):
            info["youtube"] = old["youtube"] if old.get("sha256") == digest else None
        rec["files"][rel] = {**(old or {}), **info}
        js = p.with_suffix(".json")
        if js.exists():                       # the render's own JSON: where its file is kept
            d = json.loads(js.read_text())
            d["kept"] = dict(repo=REPO, repo_type="dataset", path=dst, sha256=digest, bytes=info["bytes"])
            js.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    manifest(run).write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")


def get(run: str, name: str, dest: str | None = None) -> Path:
    from huggingface_hub import hf_hub_download
    rec = load(run)
    e = rec["files"][name]
    p = Path(hf_hub_download(REPO, e["path"], repo_type="dataset", token=os.environ.get("HF_TOKEN")))
    if sha256(p) != e["sha256"]:
        sys.exit(f"{name}: sha256 differs from the record")
    if dest:
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        Path(dest).write_bytes(p.read_bytes())
        p = Path(dest)
    print(p)
    return p


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "put":
        put(sys.argv[2], sys.argv[3:])
    elif cmd == "get":
        get(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
    else:
        run = sys.argv[2] if len(sys.argv) > 2 else "v4"
        for k, v in load(run)["files"].items():
            print(f"{k:50s} {v['seconds']:7.1f} s {v['bytes'] / 1e6:7.1f} MB  {v['sha256'][:12]}  {v['path']}  "
                  f"{v.get('youtube') or ''}")
