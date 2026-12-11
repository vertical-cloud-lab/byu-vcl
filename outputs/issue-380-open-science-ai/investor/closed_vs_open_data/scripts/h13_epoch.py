#!/usr/bin/env python3
"""H13: are notable AI models for science trained on open data, by industry, and kept closed?

Frame D (pre-registered): Epoch AI's notable-models database, downloaded 2026-12-02, models whose Domain includes
Biology, Medicine, Earth science or Materials science (the labels in the database that name a natural science,
medicine or earth science). Training data from Epoch's `Training dataset` field, classed by
data/d_epoch/dataset_classes.csv. Run from closed_vs_open_data/:

    python scripts/h13_epoch.py [path to notable_ai_models.csv]

Writes data/d_epoch/h13_models.csv (one row per model with its data class) and data/d_epoch/h13_summary.json.
"""
import json, sys
import numpy as np
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "data/d_epoch/frame_d_models.csv"
d = pd.read_csv(SRC)
if "Training dataset" not in d.columns:
    raise SystemExit("expected Epoch's columns")
SCI = {"Biology", "Medicine", "Earth science", "Materials science"}
d = d[d["Domain"].fillna("").apply(lambda v: bool(SCI & {x.strip() for x in v.split(",")}))].copy()
cls = pd.read_csv("data/d_epoch/dataset_classes.csv").set_index("dataset")["class"].to_dict()


def data_class(v):
    if pd.isna(v) or not str(v).strip():
        return "unstated"
    names = [x.strip() for x in str(v).split(",") if x.strip()]
    cs = [cls.get(n, "unclear") for n in names]
    if any(c == "closed" for c in cs):
        return "uses closed"
    if any(c == "controlled" for c in cs):
        return "controlled"
    if all(c == "open" for c in cs):
        return "open only"
    if all(c == "unclear" for c in cs):
        return "unstated"
    return "unclear"


d["data_class"] = d["Training dataset"].apply(data_class)
cat = d["Organization categorization"].fillna("")
d["industry"] = cat.str.contains("Industry")
acc = d["Model accessibility"].fillna("")
d["open_weights_any"] = acc.str.startswith("Open weights")
d["open_weights_unrestricted"] = acc.eq("Open weights (unrestricted)")
d["year"] = pd.to_datetime(d["Publication date"], errors="coerce").dt.year
d["accessibility_known"] = acc.ne("")

stated = d[d.data_class != "unstated"]
open_only = stated[stated.data_class == "open only"]
ind_open = open_only[open_only.industry]
ind_open_known = ind_open[ind_open.accessibility_known]
a = len(open_only) / len(stated)
b = len(ind_open) / len(open_only)
c = (~ind_open_known.open_weights_any).mean()
c_strict = (~ind_open_known.open_weights_unrestricted).mean()
# sensitivity: unstated counted as closed
a_sens = len(open_only) / len(d)
# modern era only (2018+), where the field's practice is relevant to an investor now
mod = stated[stated.year >= 2018]
a_mod = (mod.data_class == "open only").mean()
# exploratory: by period, and concentration in Alphabet (Google, DeepMind, Isomorphic Labs)
ind_open = ind_open.assign(period=np.where(ind_open.year >= 2023, "2023-26", "2016-22"))
by_period = ind_open.groupby("period").agg(
    n=("Model", "count"), unrestricted=("open_weights_unrestricted", "sum"), any_open=("open_weights_any", "sum"))
alphabet = ind_open["Organization"].str.contains("Google|DeepMind|Isomorphic", case=False)
era5 = stated["Training dataset"].fillna("").str.contains("ERA5")
verdict = ("stands" if a >= .70 and b >= .50 and c >= .50 else
           "weakened" if a < .50 or b < .33 or c < .33 else "on the line")
out = {
    "n_frame": int(len(d)), "n_stated": int(len(stated)), "data_class_counts": d.data_class.value_counts().to_dict(),
    "a_open_only_share": round(a, 4), "a_open_only_n": int(len(open_only)),
    "b_industry_share_of_open_only": round(b, 4), "b_industry_n": int(len(ind_open)),
    "c_no_open_weights_share_of_industry_open_only": round(float(c), 4),
    "c_n_with_known_accessibility": int(len(ind_open_known)),
    "c_strict_not_unrestricted_share": round(float(c_strict), 4),
    "sensitivity_a_unstated_as_closed": round(a_sens, 4),
    "exploratory_a_2018_on": round(float(a_mod), 4), "exploratory_n_2018_on": int(len(mod)),
    "verdict": verdict,
    "exploratory_industry_open_only_by_period": by_period.to_dict("index"),
    "exploratory_alphabet_share_of_industry_open_only": [int(alphabet.sum()), int(len(ind_open))],
    "exploratory_era5_models": stated[era5][["Model", "Organization", "Model accessibility"]].to_dict("records"),
    "uses_closed_models": stated[stated.data_class == "uses closed"]["Model"].tolist(),
    "industry_open_only_models": ind_open[["Model", "Organization", "Model accessibility"]].to_dict("records"),
}
cols = ["Model", "Organization", "Publication date", "Domain", "Training dataset", "data_class",
        "Organization categorization", "industry", "Model accessibility", "open_weights_any",
        "open_weights_unrestricted", "Link"]
d[cols].to_csv("data/d_epoch/h13_models.csv", index=False)
json.dump(out, open("data/d_epoch/h13_summary.json", "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("industry_open_only_models",)}, indent=1, default=str))
