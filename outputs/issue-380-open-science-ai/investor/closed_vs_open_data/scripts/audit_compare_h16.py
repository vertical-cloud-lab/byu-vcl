#!/usr/bin/env python3
"""Compare Edison's blind data-policy classes for the 36 audited AI-for-science companies (H16) with ours.

Run from closed_vs_open_data/ after part4_analysis.py (data/h16_companies.csv) and audit_prep.py
(data/g_audit_sample_key.csv), once ../scripts/edison_files.py has fetched Edison's data_policy_audit.csv:

    python scripts/audit_compare_h16.py

Writes data/g_audit_comparison.csv (one row per audited company, with how it was drawn) and
data/h16_audit_summary.json: agreement on the four classes and Cohen's kappa, for all 36 and for the random 30;
agreement on closed vs. not closed and on "released open data" (partial or open) vs. not; and the H16 closed share of
capital, as pre-registered and leaving out `unclear`, with Edison's classes substituted for the audited companies.
"""
import glob, json, re
import numpy as np
import pandas as pd

KEY = "data/g_audit_sample_key.csv"
CLASSES = ["closed", "partial", "open", "unclear"]


def norm(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def kappa(a, b):
    a, b = list(a), list(b)
    n = len(a)
    if n == 0:
        return float("nan")
    po = np.mean([x == y for x, y in zip(a, b)])
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return float((po - pe) / (1 - pe)) if pe < 1 else float("nan")


def shares(frame):
    cap = frame.groupby("data_class").capital.sum()
    tot = cap.sum()
    known = cap.drop("unclear", errors="ignore").sum()
    return {"closed_share": round(float(cap.get("closed", 0) / tot), 4),
            "closed_share_excluding_unclear": round(float(cap.get("closed", 0) / known), 4) if known else None,
            "closed_share_unclear_as_closed": round(float((cap.get("closed", 0) + cap.get("unclear", 0)) / tot), 4),
            "open_or_partial_share": round(float((cap.get("open", 0) + cap.get("partial", 0)) / tot), 4),
            "counts": frame.data_class.value_counts().to_dict()}


paths = sorted(glob.glob("../edison/inv_data_policy_audit_files/**/data_policy_audit.csv", recursive=True))
if not paths:
    raise SystemExit("Edison's data_policy_audit.csv not found under ../edison/inv_data_policy_audit_files/")
ed = pd.read_csv(paths[0])
ed.columns = [c.strip().lower() for c in ed.columns]
ed["data_class"] = ed.data_class.astype(str).str.strip().str.lower()
key = pd.read_csv(KEY)
ours = pd.read_csv("data/h16_companies.csv")
ours["k"] = ours.company.map(norm)
key["k"] = key.company.map(norm)
ed["k"] = ed.company.map(norm)

# Match by name; Edison was asked for one row per input company in input order, so fall back to position.
m = key.merge(ours[["k", "data_class", "judgment_call", "capital", "open_weights"]], on="k", how="left")
by_name = m.merge(ed[["k", "data_class", "judgment", "open_weights", "data_basis", "data_source", "open_datasets"]]
                  .rename(columns={"data_class": "edison_class", "judgment": "edison_judgment",
                                   "open_weights": "edison_open_weights", "data_basis": "edison_basis",
                                   "data_source": "edison_source", "open_datasets": "edison_open_datasets"}),
                  on="k", how="left")
missing = by_name.edison_class.isna()
if missing.any() and len(ed) == len(key):
    for i in by_name.index[missing]:
        r = ed.iloc[i]
        by_name.loc[i, ["edison_class", "edison_judgment", "edison_open_weights", "edison_basis", "edison_source",
                        "edison_open_datasets"]] = [r.data_class, r.get("judgment"), r.get("open_weights"),
                                                    r.get("data_basis"), r.get("data_source"), r.get("open_datasets")]
        by_name.loc[i, "matched_by"] = "position"
by_name["matched_by"] = by_name.get("matched_by", pd.Series(index=by_name.index, dtype=object)).fillna("name")
m = by_name
if m.edison_class.isna().any():
    raise SystemExit(f"Edison has no row for: {m[m.edison_class.isna()].company.tolist()}")
m["agree"] = m.data_class.eq(m.edison_class)
m["agree_closed"] = m.data_class.eq("closed").eq(m.edison_class.eq("closed"))
released = lambda s: s.isin(["partial", "open"])
m["agree_released"] = released(m.data_class).eq(released(m.edison_class))
m.drop(columns=["k"]).to_csv("data/g_audit_comparison.csv", index=False)


def agreement(x):
    return {"n": int(len(x)), "agree_n": int(x.agree.sum()),
            "cohen_kappa": round(kappa(x.data_class, x.edison_class), 3),
            "agree_closed_or_not_n": int(x.agree_closed.sum()),
            "agree_released_open_data_or_not_n": int(x.agree_released.sum()),
            "ours_counts": x.data_class.value_counts().to_dict(),
            "edison_counts": x.edison_class.value_counts().to_dict()}


sub = ours.copy().set_index("k")
sub.loc[m.k, "data_class"] = m.set_index("k").edison_class
dis = m[~m.agree]
out = {
    "all": agreement(m), "random_30": agreement(m[m.drawn.eq("random")]),
    "added_largest": agreement(m[m.drawn.ne("random")]),
    "confusion": pd.crosstab(m.data_class, m.edison_class).to_dict(),
    "disagreements": dis[["company", "drawn", "data_class", "edison_class", "judgment_call", "edison_judgment",
                          "capital"]].to_dict("records"),
    "disagreements_flagged_by_either": int((dis.judgment_call.eq(1) | pd.to_numeric(dis.edison_judgment,
                                                                                    errors="coerce").eq(1)).sum()),
    "capital_audited_share": round(float(m.capital.sum() / ours.capital.sum()), 4),
    "h16_primary": shares(ours),
    "h16_with_edison_classes_for_audited": shares(sub.reset_index()),
    # Isomorphic Labs is a third of all capital, and the only release Edison found for it is a paper supplement of
    # model predictions (flagged by Edison as a judgment call), so the same with Isomorphic left as ours
    "h16_with_edison_classes_isomorphic_as_ours": shares(sub.reset_index().assign(
        data_class=lambda d: np.where(d.company.eq("Isomorphic Labs"), ours.set_index("company").loc["Isomorphic Labs", "data_class"], d.data_class))),
    "edison_weights_yes_n": int(m.edison_open_weights.astype(str).str.lower().str.startswith("yes").sum()),
    "ours_weights_yes_n_audited": int(m.open_weights.astype(str).str.lower().eq("yes").sum()),
    "matched_by_position": m[m.matched_by.eq("position")].company.tolist(),
}
json.dump(out, open("data/h16_audit_summary.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
