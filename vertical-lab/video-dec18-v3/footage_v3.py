"""H1a's footage: the spec (footage_v3.json, or the file the environment variable V3_FOOTAGE names, e.g.
footage_v3_sound.json) and its files, fetched once into /tmp/v3/foot and checked by sha256.

A spec names its video (and its sound) as one of

* ``dal:<path>``: a file in DAL at the commit dal_outlet_v3.DAL_SHA (raw.githubusercontent.com);
* ``gh-attachment:<uuid>``: a file attached to a GitHub issue or comment (github.com/user-attachments/assets/<uuid>);
* a local path.

``variant`` (optional) names the cut it makes: narrate_v3.py writes narration_v3_<variant>.wav and graphics_v3.py
keeps the clip's frames in /tmp/v3/h1a_<variant>, so the two cuts can be made side by side.
"""
from __future__ import annotations

import hashlib
import json
import os
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC_PATH = HERE / os.environ.get("V3_FOOTAGE", "footage_v3.json")
SPEC = json.loads(SPEC_PATH.read_text())
VARIANT = SPEC.get("variant") or ""
CACHE = Path(os.environ.get("V3_FOOT_CACHE", "/tmp/v3/foot"))


def _dal_sha():
    import dal_outlet_v3 as DO
    return DO.DAL_SHA


def path(key: str = "video") -> Path | None:
    """The local file for SPEC[key] (fetched and sha256-checked on first use), or None if the spec has none."""
    v = SPEC.get(key)
    if not v:
        return None
    want = SPEC.get(f"{key}_sha256")
    if v.startswith("dal:"):
        rel = v[4:]
        url = f"https://raw.githubusercontent.com/vertical-cloud-lab/digital-alloy-lab/{_dal_sha()}/{rel}"
        p = Path(os.environ.get("DAL_CACHE", "/tmp/v3/dal")) / rel
    elif v.startswith("gh-attachment:"):
        uuid = v.split(":", 1)[1]
        url = f"https://github.com/user-attachments/assets/{uuid}"
        p = CACHE / uuid
    else:
        return Path(v)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=300) as r:
            data = r.read()
        if want and hashlib.sha256(data).hexdigest() != want:
            raise RuntimeError(f"{v}: sha256 mismatch")
        p.write_bytes(data)
    elif want:
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != want:
            raise RuntimeError(f"{v}: sha256 mismatch ({p})")
    return p
