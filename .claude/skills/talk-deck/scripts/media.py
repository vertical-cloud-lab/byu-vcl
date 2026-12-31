"""Resolve every media item in storyboard.json to a local file in media/.

    DECK_DIR=example python scripts/media.py

Clips are trimmed to [in, out] (re-encoded H.264/AAC, audio dropped when "audio": false) and get a
poster PNG at their first frame; images are copied. Paths are relative to the deck folder. Writes
media/manifest.json, which build_html.py, narrated.py and build_pptx.py read.
"""
import json, os, shutil, subprocess
from pathlib import Path

DECK = Path(os.environ.get("DECK_DIR", ".")).resolve()
OUT = DECK / "media"
OUT.mkdir(exist_ok=True)


def locate(path):
    p = DECK / path
    if p.exists():
        return p
    raise FileNotFoundError(p)


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


sb = json.loads((DECK / "storyboard.json").read_text(encoding="utf-8"))
man = {}
for s in sb["slides"]:
    for k, m in enumerate(s.get("media") or []):
        key = f"{s['n']:02d}-{s['id']}-{k}"
        src = locate(m["path"])
        if m.get("kind") == "clip":
            dst = OUT / f"{key}.mp4"
            a, b = float(m.get("in") or 0), m.get("out")
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", str(src)] + (["-t", f"{float(b) - a:.3f}"] if b else [])
                cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
                cmd += (["-c:a", "aac", "-b:a", "160k"] if m.get("audio") else ["-an"])
                subprocess.run(cmd + [str(dst)], check=True)
            poster = OUT / f"{key}.png"
            if not poster.exists() or poster.stat().st_mtime < dst.stat().st_mtime:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(dst), "-frames:v", "1", str(poster)], check=True)
            man[key] = {"file": dst.name, "poster": poster.name, "seconds": probe(dst), "audio": bool(m.get("audio")), "kind": "clip"}
        else:
            dst = OUT / f"{key}{src.suffix.lower()}"
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                shutil.copyfile(src, dst)
            man[key] = {"file": dst.name, "kind": m.get("kind", "image")}
        print(f"{key}: {man[key]['file']}" + (f" ({man[key]['seconds']:.1f} s)" if man[key].get("seconds") else ""))
(OUT / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
print(len(man), "media items")
