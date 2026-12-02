#!/usr/bin/env python3
"""Part 4 (closed vs. open data): H12, H14, H15, H16 and H17 against the pre-registered bars. H13 is in h13_epoch.py.

Run from closed_vs_open_data/ after the data files exist. Writes data/h1x_*.csv tables and data/results_summary.json
(merging in data/d_epoch/h13_summary.json). Any hypothesis whose inputs are missing is reported as not run.
"""
import glob, json, os, re
import numpy as np, pandas as pd

RNG = np.random.default_rng(380)
OUT = {}


def boot_share(df, num_col, den_mask_col, weight_col, n=5000):
    """Owner-level bootstrap of sum(weight where num_col) / sum(weight where den_mask_col)."""
    sub = df[df[den_mask_col]].reset_index(drop=True)
    w = sub[weight_col].to_numpy(float)
    num = sub[num_col].to_numpy(bool)
    shares = []
    for _ in range(n):
        idx = RNG.integers(0, len(sub), len(sub))
        tw = w[idx].sum()
        shares.append(w[idx][num[idx]].sum() / tw if tw else np.nan)
    return np.nanpercentile(shares, [2.5, 97.5]).round(4).tolist()


# ------------------------------------------------------------------------------------------------ H12
def h12():
    outs = sorted(glob.glob("data/c_classify/output_[0-9].csv"))
    if not outs:
        return {"run": False, "why": "no classifications"}
    ds = pd.read_csv("data/c_datasets.csv")
    own = pd.read_csv("data/c_owners.csv")
    cl = pd.concat([pd.read_csv(f) for f in outs], ignore_index=True).drop_duplicates("owner", keep="last")
    ov = "data/c_classify/overrides.csv"
    if os.path.exists(ov):
        o = pd.read_csv(ov)
        cl = cl.set_index("owner")
        for r in o.itertuples():
            cl.loc[r.owner, "cls"] = r.cls
            cl.loc[r.owner, "judgment"] = getattr(r, "judgment", 1)
        cl = cl.reset_index()
    own = own.merge(cl[["owner", "cls", "entity", "parent", "country", "basis", "judgment"]], on="owner", how="left")
    own.loc[own.kind == "user", "cls"] = "individual"
    own["cls"] = own["cls"].fillna("unknown")
    missing = own[(own.kind == "organization") & own.cls.eq("unknown") & own.basis.isna()]
    own["judgment"] = own["judgment"].fillna(0).astype(int)
    own.to_csv("data/h12_owner_classes.csv", index=False)
    ds = ds.merge(own[["owner", "cls", "judgment"]], on="owner", how="left")

    def shares(frame, weight):
        tot = frame.groupby("cls")[weight].sum()
        comp = tot.get("core", 0) + tot.get("complement", 0)
        return (tot / tot.sum()).round(4).to_dict(), (tot.get("core", 0) / comp if comp else np.nan)

    by_cls, core_share = shares(own, "likes")
    own["is_company"] = own.cls.isin(["core", "complement"])
    own["is_core"] = own.cls.eq("core")
    ci = boot_share(own, "is_core", "is_company", "likes")
    # judgment calls moved against core (core -> complement) and toward it (complement -> core)
    j = own.copy()
    j.loc[j.cls.eq("core") & j.judgment.eq(1), "cls"] = "complement"
    _, against = shares(j, "likes")
    j = own.copy()
    j.loc[j.cls.eq("complement") & j.judgment.eq(1), "cls"] = "core"
    _, toward = shares(j, "likes")
    sens = {"likes_primary": core_share, "judgment_against_core": against, "judgment_toward_core": toward}
    # namespaces kept by Hugging Face staff for legacy datasets, classed by the data's creators in the primary
    # analysis; here they are Hugging Face's (complement)
    hf_held = ["ILSVRC", "li2017dailydialog", "hotpotqa", "arxiv-community", "cornell-movie-review-data",
               "edinburghcstr", "bookcorpus", "openslr", "truthfulqa", "statmt"]
    j = own.copy()
    j.loc[j.owner.isin(hf_held), "cls"] = "complement"
    sens["hf_held_namespaces_as_hugging_face"] = shares(j, "likes")[1]
    for w in ("downloads_30d", "downloads_all_time"):
        sens[w] = shares(own, w)[1]
    ng = ds[~ds.gated.astype(str).str.lower().isin(["true", "auto", "manual"])]
    t = ng.groupby("cls")["likes"].sum()
    sens["likes_ungated_datasets_only"] = t.get("core", 0) / (t.get("core", 0) + t.get("complement", 0))
    comp = own[own.is_company].sort_values("likes", ascending=False)
    top = comp.iloc[0].owner
    t2 = own[own.owner != top]
    sens[f"likes_without_top_company_owner ({top})"] = shares(t2, "likes")[1]
    # licences, weighted by likes (exploratory)
    lic = ds.license_tag.fillna("").str.lower()
    commercial = re.compile(r"^(cc0-1\.0|cc-by-4\.0|cc-by-3\.0|cc-by-2\.0|cc-by-sa-4\.0|cc-by-sa-3\.0|mit|apache-2\.0|"
                            r"odc-by|odbl|pddl|cdla-permissive-2\.0|cdla-permissive-1\.0|cdla-sharing-1\.0|"
                            r"bsd-3-clause|bsd-2-clause|bsd|unlicense|wtfpl|gpl-3\.0|lgpl|afl-3\.0|ecl-2\.0|"
                            r"c-uda|cc-by-2\.5|etalab-2\.0|ms-pl|openrail|bigscience-openrail-m)$")
    nc = re.compile(r"(cc-by-nc|nc-sa|nc-nd|research|non-commercial|llama|gemma|other-nc)")

    def lic_kind(v):
        if not v:
            return "none stated"
        parts = v.split("|")
        if any(nc.search(p) for p in parts):
            return "non-commercial or restricted"
        if all(commercial.match(p) for p in parts):
            return "permits commercial use"
        return "other"

    ds["licence_kind"] = lic.apply(lic_kind)
    lk = (ds.groupby("licence_kind")["likes"].sum() / ds.likes.sum()).round(4).to_dict()
    gated = float(ds[ds.gated.astype(str).str.lower().isin(["true", "auto", "manual"])].likes.sum() / ds.likes.sum())
    lic_by_cls = (ds.groupby(["cls", "licence_kind"])["likes"].sum().unstack(fill_value=0))
    lic_by_cls = lic_by_cls.div(lic_by_cls.sum(axis=1), axis=0).round(3)
    lic_by_cls.to_csv("data/h12_licence_by_class.csv")
    ds.to_csv("data/h12_datasets_classified.csv", index=False)
    tab = own.groupby("cls").agg(owners=("owner", "count"), datasets=("n_datasets", "sum"), likes=("likes", "sum"),
                                 downloads_30d=("downloads_30d", "sum"),
                                 downloads_all_time=("downloads_all_time", "sum"))
    tab["likes_share"] = (tab.likes / tab.likes.sum()).round(4)
    tab.to_csv("data/h12_likes_by_class.csv")
    pd.DataFrame([{"measure": k, "core_share_of_company_likes": round(v, 4)} for k, v in sens.items()]).to_csv(
        "data/h12_sensitivity.csv", index=False)
    top_core = own[own.cls.eq("core")].sort_values("likes", ascending=False).head(15)[
        ["owner", "entity", "likes", "n_datasets", "basis"]].to_dict("records")
    top_comp = own[own.cls.eq("complement")].sort_values("likes", ascending=False).head(15)[
        ["owner", "entity", "parent", "likes", "n_datasets"]].to_dict("records")
    verdict = "weakened" if core_share >= .5 else "stands"
    return {"run": True, "n_datasets": int(len(ds)), "n_owners": int(len(own)), "orgs_unclassified": int(len(missing)),
            "likes_share_by_class": by_cls, "core_share_of_company_likes": round(core_share, 4),
            "bootstrap_ci_95": ci, "sensitivity": {k: round(v, 4) for k, v in sens.items()},
            "licence_share_of_likes": lk, "gated_share_of_likes": round(gated, 4),
            "verdict": verdict, "top_core": top_core, "top_complement": top_comp,
            "h7_comparison_core_share_software_stars": 0.595}


# ------------------------------------------------------------------------------------------------ H14
def h14():
    p = "data/e_robots.csv"
    if not os.path.exists(p):
        return {"run": False, "why": "no robots.txt data"}
    r = pd.read_csv(p)
    r = r[r.status.isin(["ok", "none"])].copy()
    r["any_training_blocked"] = r.any_training_blocked.fillna(0).astype(int)
    tab = r.groupby(["group", "period"]).agg(hosts=("host", "count"), blocking=("any_training_blocked", "sum"))
    tab["share"] = (tab.blocking / tab.hosts).round(4)
    tab.to_csv("data/h14_by_group_period.csv")
    sub = r.groupby(["group_label", "period"]).agg(hosts=("host", "count"), blocking=("any_training_blocked", "sum"))
    sub["share"] = (sub.blocking / sub.hosts).round(4)
    sub.to_csv("data/h14_by_subgroup_period.csv")
    piv = r.pivot_table(index=["host", "group", "group_label"], columns="period", values="any_training_blocked")
    piv.to_csv("data/h14_hosts_wide.csv")
    op = piv.xs("open", level="group")
    now = op["live"].dropna()
    share_now = float(now.mean())
    paired = op[["2023-06", "live"]].dropna()
    change = float(paired["live"].mean() - paired["2023-06"].mean())
    newly = paired[(paired["2023-06"] == 0) & (paired["live"] == 1)].index.get_level_values("host").tolist()
    stopped = paired[(paired["2023-06"] == 1) & (paired["live"] == 0)].index.get_level_values("host").tolist()
    cl = piv.xs("closed", level="group")["live"].dropna()
    from scipy.stats import fisher_exact
    table = [[int(cl.sum()), int(len(cl) - cl.sum())], [int(now.sum()), int(len(now) - now.sum())]]
    odds, pval = fisher_exact(table)
    verdict = ("stands" if share_now >= .20 and change >= .10 else
               "weakened" if share_now < .10 or change < .05 else "on the line")
    # secondary measures, now
    live = r[r.period == "live"]
    sec = {}
    for col in ("any_training_deep_blocked", "any_training_partial", "content_signal_ai_train_no"):
        sec[col] = live.groupby("group")[col].mean().round(4).to_dict()
    sec["answer_agents_blocked"] = live.assign(a=live.answer_blocked.fillna("").ne("")).groupby("group")["a"].mean(
    ).round(4).to_dict()
    sec["search_engines_blocked"] = live.assign(a=live.search_blocked.fillna("").ne("")).groupby("group")["a"].mean(
    ).round(4).to_dict()
    per_crawler = {c[6:]: live.groupby("group")[c].mean().round(3).to_dict() for c in live.columns
                   if c.startswith("block_")}
    unreachable = pd.read_csv(p).query("period == 'live' and status not in ['ok', 'none']").host.tolist()
    return {"run": True, "open_share_now": round(share_now, 4), "open_n_now": int(len(now)),
            "open_paired_n": int(len(paired)), "open_change_since_2023_06": round(change, 4),
            "open_newly_blocking": newly, "open_stopped_blocking": stopped,
            "closed_share_now": round(float(cl.mean()), 4), "closed_n_now": int(len(cl)),
            "fisher_closed_vs_open_now": {"table": table, "odds_ratio": round(float(odds), 3), "p": round(float(pval), 4)},
            "by_group_period": {f"{g}|{p_}": {"hosts": int(v.hosts), "blocking": int(v.blocking), "share": float(v.share)}
                                for (g, p_), v in tab.iterrows()},
            "secondary_now": sec, "per_crawler_now": per_crawler, "live_unreachable": unreachable,
            "verdict": verdict}


# ------------------------------------------------------------------------------------------------ H15
def h15():
    p = "data/f_licensing.csv"
    if not os.path.exists(p):
        return {"run": False, "why": "no licensing data"}
    f = pd.read_csv(p)
    for c in ["amount_usd", "licensor_revenue_usd", "term_years"]:
        f[c] = pd.to_numeric(f[c], errors="coerce")
    per_year = f.amount_period.fillna("").str.contains(r"^per year", case=False)
    # Contract values are spread evenly over the stated term (pre-registered). A deal stated "per year" is already
    # annual. A deal with neither is left out, with a sensitivity that spreads it over three years.
    f["annual_usd"] = np.where(f.kind.eq("income") | per_year, f.amount_usd,
                               np.where(f.term_years.gt(0), f.amount_usd / f.term_years, np.nan))
    f["share"] = f.annual_usd / f.licensor_revenue_usd
    f["annual_usd_3y"] = np.where(f.kind.eq("deal") & f.term_years.isna() & ~per_year, f.amount_usd / 3, f.annual_usd)
    f["share_3y"] = f.annual_usd_3y / f.licensor_revenue_usd
    # Flags the research agent wrote at the start of a note (rules in research_rules.md). OUT OF FRAME: the figure
    # comes from unnamed sources, not the company, so it fails Frame F. OVERLAP: the same income as another row.
    # UPPER BOUND, PROXY, MIXED: a line that includes more than AI licensing. SUPERSEDED: replaced by a later row (the
    # amended Tempus-Recursion deal's own note says "marked SUPERSEDED" of the row it replaces, so match "SUPERSEDED by").
    notes = f.notes.fillna("")
    for tag in ["OUT OF FRAME", "OVERLAP", "UPPER BOUND", "PROXY", "MIXED", "LOWER BOUND", "DERIVED"]:
        f["flag_" + tag.lower().replace(" ", "_")] = notes.str.contains(r"\b" + tag + r"\b")
    f["flag_superseded"] = notes.str.contains(r"SUPERSEDED by")
    f["not_ai_only"] = f.flag_upper_bound | f.flag_proxy | f.flag_mixed

    # One figure per licensor, so that a licensor that reports every year counts once (a rule set after seeing the
    # rows; see FINDINGS). Recognized income beats a contract value; a full year (or a 12-month LTM) beats part of a
    # year; then the latest period.
    def period(v):
        s = str(v)
        d = re.findall(r"(20\d\d)-(\d\d)(?:-(\d\d))?", s)
        part = bool(re.search(r"\bQ[1-4]\b|quarter|nine months|six months|half", s, re.I))
        if re.search(r"LTM", s) and d:
            y, m = int(d[-1][0]), int(d[-1][1])
            return y + m / 12, True
        if len(d) >= 2:
            (y0, m0, _), (y1, m1, _) = d[0], d[-1]
            months = (int(y1) - int(y0)) * 12 + int(m1) - int(m0) + 1
            return int(y1) + int(m1) / 12, (months >= 11 and not part)
        m = re.search(r"FY\s?(20\d\d)", s) or re.search(r"(20\d\d)", s)
        if m:
            return int(m.group(1)) + 1.0, not part
        return np.nan, False

    pe = f.amount_period.apply(period)
    f["period_end"] = [p[0] for p in pe]
    f["full_year"] = [p[1] for p in pe]
    f["priority"] = np.where(f.kind.eq("income") & f.full_year, 2, np.where(f.kind.eq("income"), 1, 0))
    gr = pd.read_csv("data/f_group_revenue.csv") if os.path.exists("data/f_group_revenue.csv") else None
    if gr is not None:
        f = f.merge(gr[["licensor", "amount_period", "group", "group_revenue_usd"]], on=["licensor", "amount_period"],
                    how="left")
        f["share_group"] = np.where(f.group_revenue_usd.notna(), f.annual_usd / f.group_revenue_usd, f.share)
    in_frame = ~f.flag_out_of_frame & ~f.flag_superseded
    primary = in_frame & ~f.flag_overlap & ~f.not_ai_only
    f["primary"] = primary

    def pick(mask, col="share"):
        u = f[mask].dropna(subset=[col])
        return u.sort_values(["priority", "period_end"]).groupby("licensor").tail(1)

    def med(x, col="share"):
        return round(float(x[col].median()), 4) if len(x) else None

    per = pick(primary)
    f["picked"] = f.index.isin(per.index)
    f.to_csv("data/h15_licensing_shares.csv", index=False)
    m = float(per.share.median()) if len(per) else np.nan
    verdict = ("stands" if m >= .05 else "weakened" if m < .02 else "on the line") if len(per) else "not run"
    # Sensitivities, each changing one rule.
    s_group = pick(primary, "share_group") if gr is not None else per
    s_upper = pick(in_frame & ~f.flag_overlap)
    # the same, but a licensor whose only figures are deals counts all its deals in force together
    up = f[in_frame & ~f.flag_overlap].dropna(subset=["share"])
    deal_only = up.groupby("licensor").kind.apply(lambda k: (k == "deal").all())
    summed = (up[up.licensor.isin(deal_only[deal_only].index)].groupby("licensor")
              .apply(lambda x: x.annual_usd.sum() / x.licensor_revenue_usd.max()).rename("share"))
    s_upper_sum = pd.concat([s_upper[~s_upper.licensor.isin(summed.index)][["licensor", "share"]],
                             summed.reset_index()], ignore_index=True)
    s_overlap = pick(in_frame & ~f.not_ai_only)
    s_unnamed = pick(primary | (f.flag_out_of_frame & ~f.flag_overlap & ~f.not_ai_only))
    s_3y = pick(primary, "share_3y")
    s_rows = f[primary].dropna(subset=["share"])
    show = lambda x: x[["licensor", "amount_period", "share"]].assign(share=lambda d: d.share.round(4)).to_dict("records")
    return {"run": True, "n_rows": int(len(f)), "n_in_frame_with_amount": int((in_frame & f.amount_usd.notna()).sum()),
            "n_primary_rows_with_share": int(len(s_rows)), "n_licensors_with_share": int(len(per)),
            "median_share": round(m, 4) if len(per) else None, "picked": show(per.sort_values("share")),
            "median_share_by_type": per.groupby("licensor_type").share.median().round(4).to_dict(),
            "n_by_type": per.licensor_type.value_counts().to_dict(),
            "sensitivity_group_revenue_for_divisions_median": med(s_group, "share_group"),
            "sensitivity_group_revenue_picked": s_group[["licensor", "share_group"]].round(4).to_dict("records"),
            "sensitivity_with_upper_bounds_median": med(s_upper), "n_with_upper_bounds": int(len(s_upper)),
            "sensitivity_with_upper_bounds_picked": show(s_upper.sort_values("share")),
            "sensitivity_with_upper_bounds_deals_summed_median": med(s_upper_sum),
            "sensitivity_with_upper_bounds_deals_summed": s_upper_sum.round(4).to_dict("records"),
            "sensitivity_latest_even_if_overlapping_median": med(s_overlap),
            "sensitivity_latest_even_if_overlapping_picked": show(s_overlap.sort_values("share")),
            "sensitivity_with_unnamed_source_figures_median": med(s_unnamed), "n_with_unnamed": int(len(s_unnamed)),
            "sensitivity_unknown_terms_over_3y_median": med(s_3y, "share_3y"),
            "sensitivity_all_primary_rows_median": med(s_rows),
            "max_share": per.sort_values("share").tail(3)[["licensor", "share"]].round(4).to_dict("records"),
            "total_disclosed_annualized_usd": float(per.annual_usd.sum()), "verdict": verdict}


# ------------------------------------------------------------------------------------------------ H16
def h16():
    files = sorted(glob.glob("data/g_companies_*.csv"))
    if not files:
        return {"run": False, "why": "no frame G data"}
    g = pd.concat([pd.read_csv(x).assign(half=os.path.basename(x)[12:-4]) for x in files], ignore_index=True)
    g["company_key"] = g.company.str.lower().str.replace(r"[^a-z0-9]", "", regex=True)
    g = g.drop_duplicates("company_key", keep="first")
    ov = "data/g_overrides.csv"
    if os.path.exists(ov):
        for r in pd.read_csv(ov).itertuples():
            m = g.company_key.eq(re.sub(r"[^a-z0-9]", "", r.company.lower()))
            g.loc[m, r.field] = r.value
    g["total_funding_usd"] = pd.to_numeric(g.total_funding_usd, errors="coerce")
    g["capital"] = g.total_funding_usd.fillna(pd.to_numeric(g.qualifying_round_usd, errors="coerce"))
    g.to_csv("data/h16_companies.csv", index=False)
    cap = g.groupby("data_class").capital.sum()
    share_closed = float(cap.get("closed", 0) / cap.sum())
    top3 = g.sort_values("capital", ascending=False).head(3)
    g2 = g[~g.company_key.isin(top3.company_key)]
    cap2 = g2.groupby("data_class").capital.sum()
    jc = g.copy()
    jc.loc[jc.data_class.eq("closed") & jc.judgment_call.eq(1), "data_class"] = "partial"
    cap3 = jc.groupby("data_class").capital.sum()
    tab = g.groupby(["half", "data_class"]).agg(companies=("company", "count"), capital=("capital", "sum"))
    tab.to_csv("data/h16_by_class.csv")
    ow = pd.crosstab(g.data_class, g.open_weights)
    verdict = "stands" if share_closed >= .75 else "weakened" if share_closed < .5 else "on the line"
    big_open = g[g.data_class.isin(["open", "partial"]) & g.capital.ge(1e8)][["company", "data_class", "capital"]]
    return {"run": True, "n_companies": int(len(g)), "counts": g.data_class.value_counts().to_dict(),
            "capital_by_class_usd": {k: float(v) for k, v in cap.items()},
            "closed_share_of_capital": round(share_closed, 4),
            "closed_share_without_top3": round(float(cap2.get("closed", 0) / cap2.sum()), 4),
            "top3": top3[["company", "data_class", "capital"]].to_dict("records"),
            "closed_share_judgment_calls_to_partial": round(float(cap3.get("closed", 0) / cap3.sum()), 4),
            "closed_share_of_companies": round(float((g.data_class == "closed").mean()), 4),
            # The class the result turns on is `unclear` (no public statement either way about the data the company
            # trains on). Pre-registered primary: unclear counts in the denominator as not closed.
            "closed_share_excluding_unclear": round(float(cap.get("closed", 0) / cap.drop("unclear", errors="ignore").sum()), 4),
            "closed_share_unclear_as_closed": round(float((cap.get("closed", 0) + cap.get("unclear", 0)) / cap.sum()), 4),
            "open_or_partial_share_of_capital": round(float((cap.get("open", 0) + cap.get("partial", 0)) / cap.sum()), 4),
            "unclear_share_of_capital": round(float(cap.get("unclear", 0) / cap.sum()), 4),
            "closed_share_excluding_unclear_without_top3": round(float(cap2.get("closed", 0) / cap2.drop("unclear", errors="ignore").sum()), 4),
            "top10": g.sort_values("capital", ascending=False).head(10)[["company", "data_class", "capital", "judgment_call"]].to_dict("records"),
            "open_weights_by_data_class": ow.to_dict(), "open_or_partial_with_100m": big_open.to_dict("records"),
            "by_half": {f"{h}|{c}": {"companies": int(v.companies), "capital": float(v.capital)}
                        for (h, c), v in tab.iterrows()},
            "verdict": verdict}


# ------------------------------------------------------------------------------------------------ H17
def h17():
    p = "data/h_budgets.csv"
    if not os.path.exists(p):
        return {"run": False, "why": "no budget data"}
    b = pd.read_csv(p)
    b["budget_usd"] = pd.to_numeric(b.budget_usd, errors="coerce")
    op = b[b.group.eq("open")]
    known = op.dropna(subset=["budget_usd"])
    med = float(known.budget_usd.median())
    ft = op.largest_funder_type.fillna("unknown")
    gov = float((ft == "government").sum() / ft.ne("unknown").sum()) if ft.ne("unknown").any() else np.nan
    cl = b[b.group.eq("closed")].dropna(subset=["budget_usd"])
    verdict = ("stands" if med < 10e6 and gov >= .5 else "weakened" if med >= 10e6 or gov < 1 / 3 else "on the line")
    # bounds on the median if every blank budget sat below the smallest known one, or above the largest
    n_blank = int(op.budget_usd.isna().sum())
    kv = known.budget_usd.to_numpy(float)
    med_low = float(np.median(np.concatenate([kv, np.full(n_blank, 0.0)])))
    med_high = float(np.median(np.concatenate([kv, np.full(n_blank, 1e12)])))
    # sensitivity: OurResearch's Form 990 puts all contributions on the government line, though Arcadia (a charity)
    # paid for OpenAlex; class it as philanthropy instead
    ft2 = ft.copy()
    ft2[op.org.str.contains("OurResearch")] = "philanthropy"
    gov2 = float((ft2 == "government").sum() / ft2.ne("unknown").sum())
    # exploratory: real growth since FY2019 or FY2020 (CPI-U annual averages, the series part 2 used)
    cpi = {}
    for f in ("../owners/data/cpi_u_bls.json", "../owners/data/cpi_u_bls_2009_2017.json"):
        for x in json.load(open(f))["Results"]["series"][0]["data"]:
            if x["period"].startswith("M") and x["period"] != "M13" and x["value"] != "-":
                cpi.setdefault(int(x["year"]), []).append(float(x["value"]))
    cpi = {y: sum(v) / len(v) for y, v in cpi.items()}

    def year(v):
        m = re.search(r"(20\d\d)", str(v))
        return int(m.group(1)) if m else None

    g = b.dropna(subset=["budget_usd", "fy2019_2020_budget_usd"]).copy()
    g["y1"] = g.fiscal_year.apply(year)
    g["y0"] = g.fy2019_2020_year.apply(year)
    g["nominal_growth"] = g.budget_usd / g.fy2019_2020_budget_usd - 1
    g["real_growth"] = (g.budget_usd / g.y1.map(cpi)) / (g.fy2019_2020_budget_usd / g.y0.map(cpi)) - 1
    g[["org", "group", "y0", "fy2019_2020_budget_usd", "y1", "budget_usd", "measure", "nominal_growth",
       "real_growth"]].to_csv("data/h17_growth.csv", index=False)
    go = g[g.group.eq("open")]
    return {"run": True, "open_n": int(len(op)), "open_n_with_budget": int(len(known)),
            "open_median_bounds_if_blanks_lowest_or_highest": [med_low, med_high], "open_n_blank": n_blank,
            "open_gov_majority_share_ourresearch_as_philanthropy": round(gov2, 4),
            "exploratory_open_real_growth": {"n": int(len(go)), "n_grew": int((go.real_growth > 0).sum()),
                                             "median": round(float(go.real_growth.median()), 4)},
            "open_median_budget_usd": med, "open_total_usd": float(known.budget_usd.sum()),
            "open_largest_funder_types": ft.value_counts().to_dict(), "open_gov_majority_share": round(gov, 4),
            "closed_n_with_revenue": int(len(cl)), "closed_total_revenue_usd": float(cl.budget_usd.sum()),
            "open_total_over_closed_total": round(float(known.budget_usd.sum() / cl.budget_usd.sum()), 4)
            if len(cl) else None,
            "open_median_without_wikimedia": float(known[~known.org.str.contains("Wikimedia")].budget_usd.median()),
            "verdict": verdict}


if __name__ == "__main__":
    for name, fn in (("H12", h12), ("H14", h14), ("H15", h15), ("H16", h16), ("H17", h17)):
        try:
            OUT[name] = fn()
        except Exception as e:  # report, don't hide
            OUT[name] = {"run": False, "error": f"{type(e).__name__}: {e}"}
    if os.path.exists("data/d_epoch/h13_summary.json"):
        OUT["H13"] = json.load(open("data/d_epoch/h13_summary.json"))
    json.dump(OUT, open("data/results_summary.json", "w"), indent=1, default=str)
    for k in sorted(OUT):
        v = OUT[k]
        print(k, {kk: vv for kk, vv in v.items() if not isinstance(vv, (list, dict)) or kk in ("verdict",)})
