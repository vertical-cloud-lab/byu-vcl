#!/usr/bin/env python3
"""Draw the blind audit samples for Edison (pre-registered): 60 random dataset-owning organizations (H12) and 30
random AI-for-science companies (H16), without their classes. Run from closed_vs_open_data/; writes
../edison/uploads_part4/audit_h12_sample.csv, audit_h16_sample.csv and copies of the rules.
"""
import os, shutil
import pandas as pd

RNG = 380
out = "../edison/uploads_part4"
os.makedirs(out, exist_ok=True)
orgs = pd.read_csv("data/c_classify/input_all_orgs.csv")
s12 = orgs.sample(n=min(60, len(orgs)), random_state=RNG)[
    ["owner", "fullname", "details", "num_models", "num_datasets_total", "top_dataset_notes", "hf_url"]]
s12.to_csv(f"{out}/audit_h12_sample.csv", index=False)
g = pd.concat([pd.read_csv(f) for f in ("data/g_companies_physical.csv", "data/g_companies_bio.csv")
               if os.path.exists(f)], ignore_index=True)
g = g.drop_duplicates("company")
s16 = g.sample(n=min(30, len(g)), random_state=RNG)[["company", "domain", "website"]]
s16.to_csv(f"{out}/audit_h16_sample.csv", index=False)
shutil.copy("classify_rules_data.md", out)
shutil.copy("PREREGISTRATION.md", f"{out}/part4_preregistration.md")
print(len(s12), len(s16))
