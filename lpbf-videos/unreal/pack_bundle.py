#!/usr/bin/env python3
"""Packs cooked bundles for the rented GPU computer, and optionally puts them where it can fetch them.

    python unreal/pack_bundle.py BUNDLE_ROOT OUT_DIR [NAME ...] [--upload] [--repo byu-vcl/lpbf-videos-stage2]

Each BUNDLE_ROOT/NAME (made by cook.py) becomes OUT_DIR/NAME.tar.zst, holding scene.json, anim.bin, meshes.glb and
meshes/. With --upload the archives go to unreal/NAME.tar.zst in the lab's public Hugging Face dataset (the one the
stage-1 run made for its Blender records), using HF_TOKEN. The rented computer can only pull public files, and
everything in a bundle comes from the public repos the records were made from. box/fetch.sh takes the URLs this
prints. The token is read from the environment and never printed.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("root")
    ap.add_argument("out")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--repo", default="byu-vcl/lpbf-videos-stage2")
    ap.add_argument("--level", type=int, default=10, help="zstd level")
    a = ap.parse_args()
    root, out = Path(a.root), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    names = a.names or sorted(p.name for p in root.iterdir() if (p / "scene.json").exists())
    made = []
    for n in names:
        b = root / n
        parts = [f"{n}/{f}" for f in ("scene.json", "anim.bin", "meshes.glb", "meshes") if (b / f).exists()]
        if len(parts) < 3:
            sys.exit(f"{b} is not a cooked bundle")
        dst = out / f"{n}.tar.zst"
        subprocess.run(["tar", "-I", f"zstd -T0 -{a.level}", "-cf", str(dst), "-C", str(root), *parts], check=True)
        h = hashlib.sha256()
        with open(dst, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        made.append((n, dst, h.hexdigest()))
        print(f"pack: {dst} {dst.stat().st_size / 1e6:.1f} MB sha256 {h.hexdigest()[:12]}", flush=True)
    if a.upload:
        from huggingface_hub import HfApi
        api = HfApi(token=os.environ["HF_TOKEN"])
        for n, dst, digest in made:
            api.upload_file(path_or_fileobj=str(dst), path_in_repo=f"unreal/{dst.name}", repo_id=a.repo, repo_type="dataset",
                            commit_message=f"Unreal bundle {n} (byu-vcl issue 444), sha256 {digest[:12]}")
            print(f"https://huggingface.co/datasets/{a.repo}/resolve/main/unreal/{dst.name}", flush=True)


if __name__ == "__main__":
    main()
