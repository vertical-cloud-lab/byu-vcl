#!/usr/bin/env python3
"""Compare Edison's blind re-classification of the 60 sampled organizations (H12) with ours.

Run from closed_vs_open_data/ after part4_analysis.py has written data/h12_owner_classes.csv:

    python scripts/audit_compare.py

Writes data/c_classify/audit_comparison.csv (one row per sampled organization) and data/h12_audit_summary.json:
agreement on the seven classes and Cohen's kappa, agreement on "sells data" (core) vs. everything else, and the H12
share (core's share of company-held likes) with Edison's class substituted for each sampled organization.
"""
import json
import numpy as np
import pandas as pd

ED = "../edison/inv_data_owner_audit_files/data_owner_audit.csv"
SAMPLE = "../edison/uploads_part4/audit_h12_sample.csv"


def kappa(a, b):
    cats = sorted(set(a) | set(b))
    n = len(a)
    po = np.mean([x == y for x, y in zip(a, b)])
    pe = sum((list(a).count(c) / n) * (list(b).count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


ours = pd.read_csv("data/h12_owner_classes.csv")
ed = pd.read_csv(ED)
sample = pd.read_csv(SAMPLE)
m = (sample[["owner"]]
     .merge(ours[["owner", "cls", "judgment", "basis", "likes"]], on="owner", how="left")
     .merge(ed[["owner", "cls", "judgment", "basis", "source_url"]].rename(
         columns={"cls": "edison_cls", "judgment": "edison_judgment", "basis": "edison_basis",
                  "source_url": "edison_source_url"}), on="owner", how="left"))
if m.edison_cls.isna().any():
    raise SystemExit(f"Edison has no row for: {m[m.edison_cls.isna()].owner.tolist()}")
m["agree"] = m.cls.eq(m.edison_cls)
m["agree_sells_data"] = m.cls.eq("core").eq(m.edison_cls.eq("core"))
m.to_csv("data/c_classify/audit_comparison.csv", index=False)


def core_share(frame):
    tot = frame.groupby("cls")["likes"].sum()
    comp = tot.get("core", 0) + tot.get("complement", 0)
    return float(tot.get("core", 0) / comp) if comp else float("nan")


sub = ours.copy().set_index("owner")
sub.loc[m.owner, "cls"] = m.set_index("owner").edison_cls
dis = m[~m.agree]
out = {
    "n": int(len(m)),
    "agree_n": int(m.agree.sum()), "agree_share": round(float(m.agree.mean()), 4),
    "cohen_kappa": round(float(kappa(m.cls.tolist(), m.edison_cls.tolist())), 3),
    "agree_sells_data_n": int(m.agree_sells_data.sum()),
    "cohen_kappa_sells_data": round(float(kappa(m.cls.eq("core").tolist(), m.edison_cls.eq("core").tolist())), 3),
    "ours_counts": m.cls.value_counts().to_dict(), "edison_counts": m.edison_cls.value_counts().to_dict(),
    "disagreements": dis[["owner", "cls", "edison_cls", "judgment", "edison_judgment", "likes"]].to_dict("records"),
    "disagreements_flagged_by_either": int((dis.judgment.eq(1) | dis.edison_judgment.eq(1)).sum()),
    "h12_core_share_primary": round(core_share(ours), 4),
    "h12_core_share_with_edison_classes_for_sample": round(core_share(sub.reset_index()), 4),
}
json.dump(out, open("data/h12_audit_summary.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
