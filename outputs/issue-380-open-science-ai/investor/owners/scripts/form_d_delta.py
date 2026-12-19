#!/usr/bin/env python3
"""Form D targets for legal names that the fourth finance pass added, and de-duplication after the delta run.

    python scripts/form_d_delta.py targets      # writes data/form_d_delta_4th.csv
    python scripts/sec_form_d.py --delta data/form_d_delta_4th.csv
    python scripts/form_d_delta.py dedupe       # drops filings counted twice, re-summarizes

A delta row carries every name for its owner (the old ones and the new), because sec_form_d.py --delta replaces the
owner's row in data/form_d_targets.csv. Filings found again through an old name are then duplicates, which `dedupe`
drops by (owner, accession) before summing. US companies only, by the rule build_core_financials.py used: country US,
or a legal name with Inc, LLC or Corp. Run from owners/.
"""
import glob, re, sys
import pandas as pd


def names(v):
    return [x.strip() for x in str(v).split("|") if x.strip() and x.strip().lower() != "nan"]


def targets():
    tg = pd.read_csv("data/form_d_targets.csv", dtype=str)
    old = {r.owner: names(r.legal_name) for r in tg.itertuples()}
    parts = sorted(glob.glob("data/finance_passes/fourth_[0-9].csv")) + glob.glob("data/finance_passes/fourth_hand.csv")
    F = pd.concat([pd.read_csv(p, dtype=str) for p in parts], ignore_index=True).drop_duplicates("owner", keep="last")
    inp = pd.read_csv("data/finance_passes/input_all.csv", dtype=str)[["owner", "country"]]
    F = F.merge(inp, on="owner", how="left")
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    rows = []
    for r in F.itertuples():
        new = names(r.legal_name)
        have = {norm(x) for x in old.get(r.owner, [])}
        add = [x for x in new if norm(x) not in have]
        us = str(r.country) == "US" or any(re.search(r"\bInc\b|LLC|Corp", x) for x in new)
        if add and us:
            rows.append({"owner": r.owner, "legal_name": "|".join(old.get(r.owner, []) + add), "added": "|".join(add)})
    d = pd.DataFrame(rows, columns=["owner", "legal_name", "added"])
    d[["owner", "legal_name"]].to_csv("data/form_d_delta_4th.csv", index=False)
    print(len(d), "owners with new legal names")
    print(d.to_string(index=False))


def dedupe():
    sys.path.insert(0, "scripts")
    from sec_form_d import summarize
    fd = pd.read_csv("data/form_d_filings.csv", dtype=str)
    n = len(fd)
    fd = fd.drop_duplicates(["owner", "accession"], keep="last")
    fd.to_csv("data/form_d_filings.csv", index=False)
    print(f"filings {n} -> {len(fd)} after dropping repeats")
    summarize(fd)


if __name__ == "__main__":
    {"targets": targets, "dedupe": dedupe}[sys.argv[1]]()
