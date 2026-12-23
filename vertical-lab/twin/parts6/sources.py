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
SRC_X = HERE.parents[1] / "out" / "parts6-beyond" / "sources"    # the next wave's (issue 588): thread 1's and 3's
# cross-field files (DAL market/cross-field/part_volumes.csv, qualification/cross-field/test_matrix.csv) or, until
# they land, a labeled placeholder matrix (``beyond.placeholder_matrix_rows``)


def _rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def apply(src=None, wave="aerospace") -> dict:
    """Replace placeholders from the copied files; return {'values': ..., 'gates': ...} saying what was used.

    ``src`` is the directory holding the copies (default ``out/parts6/sources``); ``before-394e5fa/sources`` holds the
    ones the run at 394e5fa read, so a report of that run can value its parts as it did."""
    from twin.parts6 import network as N
    d = Path(src) if src else (SRC if wave == "aerospace" else SRC_X)
    meta = json.loads((d / "sources.json").read_text()) if (d / "sources.json").exists() else {}
    used = dict(values=dict(source="placeholder", commit=None), gates=dict(source="placeholder", commit=None))
    try:
        from twin.parts6 import sources_map as M          # written once the files' columns are known
    except Exception:
        M = None
    vol = d / "part_volumes.csv"
    if vol.exists() and M is not None and hasattr(M, "apply_values"):
        M.apply_values(N.PARTS, _rows(vol))
        used["values"] = dict(dict(source="DAL market/part_volumes.csv"), **meta.get("part_volumes", {}))
    tm = d / "test_matrix.csv"
    if tm.exists() and M is not None and hasattr(M, "apply_gates"):
        M.apply_gates(N.PARTS, _rows(tm))
        used["gates"] = dict(dict(source="DAL qualification/test_matrix.csv"), **meta.get("test_matrix", {}))
    return used
