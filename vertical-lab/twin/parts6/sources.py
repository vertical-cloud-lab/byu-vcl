"""Threads 1 and 3's files, when they land: the parts' values and their qualification tests.

Thread 1 (DAL issue 570) writes ``market/part_volumes.csv`` and thread 3 (DAL issue 572) writes
``qualification/test_matrix.csv``, both in digital-alloy-lab. ``fetch`` copies whichever exists on its branch into
``out/parts6/sources/`` with the commit it was read at (``sources.json``); ``apply`` replaces the placeholders in
``network.PARTS`` from those copies and returns what it used. Until a file lands the placeholders stay, labeled.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "out" / "parts6" / "sources"


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def apply() -> dict:
    """Replace placeholders from the copied files; return {'values': ..., 'gates': ...} saying what was used."""
    from twin.parts6 import network as N
    meta = json.loads((SRC / "sources.json").read_text()) if (SRC / "sources.json").exists() else {}
    used = dict(values=dict(source="placeholder", commit=None), gates=dict(source="placeholder", commit=None))
    try:
        from twin.parts6 import sources_map as M          # written once the files' columns are known
    except Exception:
        M = None
    vol = SRC / "part_volumes.csv"
    if vol.exists() and M is not None and hasattr(M, "apply_values"):
        M.apply_values(N.PARTS, _rows(vol))
        used["values"] = dict(source="DAL market/part_volumes.csv", **meta.get("part_volumes", {}))
    tm = SRC / "test_matrix.csv"
    if tm.exists() and M is not None and hasattr(M, "apply_gates"):
        M.apply_gates(N.PARTS, _rows(tm))
        used["gates"] = dict(source="DAL qualification/test_matrix.csv", **meta.get("test_matrix", {}))
    return used
