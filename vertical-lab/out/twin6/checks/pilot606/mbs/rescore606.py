"""PR 606, the mineral-burden cap: the recommendations and confirmations already recorded in the pilot-preparation runs,
scored again by the fixed rule.

    cd vertical-lab
    python out/twin6/checks/pilot606/mbs/rescore606.py [RUN_DIR ...]     # default: every recorded run in pilot606/

The fixed rule (``confirm606.rank`` since PR 606) leaves out an aluminum alloy above the cap (``confirm606.over_cap``,
``policies.al_obs_utility``'s rule) and changes no other alloy's score: the objective is bit for bit the same below the
cap, and each alloy is scored on its own (``posterior_scores``: one design per batch row, the same Sobol draws). So a
recorded recommendation under the cap stands as it is, exactly. One above the cap is replaced by the best alloy under
the cap: for the posterior-mean rule that is the first alloy under the cap in the recorded top five (sorted by the
mean), exact whenever the top five holds one. For the 10th-percentile rule and the tested-twice rule a replacement
cannot be read from the record, and it is marked as such. A confirmation sent for an alloy above the cap would not have
been sent, and everything the run did after it would differ. Compositions come from each run's trace (its designs, by
id). Writes ``rescore606.json`` and ``rescore606.md`` next to this file. Everything is simulated."""
import json
import lzma
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P606 = HERE.parent
sys.path.insert(0, ".")
from twin import confirm606 as CF  # noqa: E402
from twin import spaces as SP  # noqa: E402
from twin import usgs  # noqa: E402

KEY = "flaime_al"
SPACE = SP.SPACES[KEY]
# a run without its own trace takes the compositions from the trace of the same arm and seed (the same design ids:
# resume_test's runs are measure/conventional_gpbo7_s0's first 175 days, checked below on every id they name)
TRACE_OF = {"resume_test/A": "measure/conventional_gpbo7_s0", "resume_test/B": "measure/conventional_gpbo7_s0"}


def comps(trace):
    tr = json.load(lzma.open(trace, "rt"))
    out = {}
    for D in tr["campaigns"][KEY]["designs"]:
        w = {e: round(float(D["design"].get(e, 0.0)), 3) for e in SPACE.elements}
        out[int(D["id"])] = SPACE.composition(w)
    return out


def mbs(c):
    return round(usgs.mineral_burden(c)["mbs_lin"], 5)


def one(rec_file):
    d = rec_file.parent
    name = rec_file.name[:-len(".rec.json")]
    rel = str(d.relative_to(P606))
    tfile = d / f"{name}.trace.json.xz"
    if not tfile.exists() and rel in TRACE_OF:
        tfile = P606 / TRACE_OF[rel] / f"{name}.trace.json.xz"
    R = json.loads(rec_file.read_text())
    st = d / f"{name}.status.json"
    status = json.loads(st.read_text()) if st.exists() else {}
    C = comps(tfile)
    rows, conf = [], []
    for r in R.get("rec") or []:
        a = r.get(KEY)
        if not isinstance(a, dict) or a.get("rec") is None:
            continue
        row = dict(day=a["day"], n_new=a.get("n_new"))
        top = a.get("top5") or []
        for tag in ("rec", "rec_q", "rec_conf"):
            x = a.get(tag)
            if isinstance(x, (int, float)) and not isinstance(x, bool):     # step 1's earlier record: the id alone
                x = dict(design=int(x), mean=a.get(f"{tag}_post"), true=a.get(f"{tag}_true"))
            if x is None:
                row[tag] = None
                continue
            c = C[int(x["design"])]
            cap = CF.over_cap(KEY, c)
            row[tag] = dict(design=int(x["design"]), mbs=mbs(c), capped=cap, mean=x.get("mean"), q=x.get("q"),
                            n=x.get("n"), true=x.get("true"))
            if cap:
                if tag == "rec":
                    alt = next((t for t in top if not CF.over_cap(KEY, C[int(t[0])])), None)
                    row[tag]["fixed"] = None if alt is None else dict(design=int(alt[0]), mean=alt[1],
                                                                      q=alt[2] if len(alt) > 2 else None,
                                                                      n=alt[3] if len(alt) > 3 else None)
                    row[tag]["fixed_how"] = "first under the cap in the top five" if alt else "not in the record"
                else:
                    row[tag]["fixed_how"] = "not in the record"
        row["top5_capped"] = [int(t[0]) for t in top if CF.over_cap(KEY, C[int(t[0])])]
        row["changes"] = any(isinstance(row[t], dict) and row[t]["capped"] for t in ("rec", "rec_q", "rec_conf"))
        rows.append(row)
    for r in R.get("confirm") or []:
        if r.get("campaign") != KEY:
            continue
        for s in r.get("sent", []):
            if "design" not in s:
                continue
            c = C[int(s["design"])]
            conf.append(dict(day=r["day"], design=int(s["design"]), mbs=mbs(c), capped=CF.over_cap(KEY, c),
                             how=s.get("how") or s.get("skipped")))
    return dict(run=f"{rel}/{name}", status=status.get("status"), day_end=status.get("day"), trace=str(tfile.relative_to(P606)),
                rec=rows, confirm=conf, n_rec=len(rows), n_changed=sum(r["changes"] for r in rows),
                n_conf=len(conf), n_conf_capped=sum(c["capped"] for c in conf),
                n_top5_capped=sum(len(r["top5_capped"]) for r in rows))


def main(dirs):
    files = sorted(f for x in dirs for f in Path(x).rglob("*.rec.json")) if dirs else \
        sorted(f for f in P606.rglob("*.rec.json") if "mbs" not in f.relative_to(P606).parts)
    out = [one(f) for f in files]
    (HERE / "rescore606.json").write_text(json.dumps(out, indent=1))
    L = ["# The recorded recommendations, scored again by the fixed rule (PR 606)", "",
         "Every recommendation (posterior mean `rec`, 10th percentile `rec_q`, tested twice `rec_conf`) and confirmation "
         "recorded for aluminum in the pilot-preparation runs, against the mineral-burden cap (MBS 0.174, "
         "`confirm606.over_cap`). A recommendation under the cap stands exactly as recorded under the fixed rule (see "
         "`rescore606.py`). Everything is simulated.", "",
         "| Run | Status | Dates | Recommendations above the cap (any rule) | Top-five entries above the cap | "
         "Confirmations sent | above the cap |", "|---|---|---|---|---|---|---|"]
    for o in out:
        L.append(f"| `{o['run']}` | {o['status']} {o['day_end']} | {o['n_rec']} | {o['n_changed']} | {o['n_top5_capped']} | "
                 f"{o['n_conf']} | {o['n_conf_capped']} |")
    ch = [(o["run"], r) for o in out for r in o["rec"] if r["changes"]]
    L += ["", f"**Recommendations that change: {len(ch)}** of {sum(o['n_rec'] for o in out)} dates in {len(out)} runs. "
          f"Confirmations sent for an alloy above the cap: {sum(o['n_conf_capped'] for o in out)} of "
          f"{sum(o['n_conf'] for o in out)}."]
    for run, r in ch:
        L.append(f"- `{run}` day {r['day']}: " + "; ".join(
            f"{t} {r[t]['design']} (MBS {r[t]['mbs']}, true {r[t]['true']}) -> "
            + (f"{r[t]['fixed']['design']}" if r[t].get('fixed') else r[t]['fixed_how'])
            for t in ("rec", "rec_q", "rec_conf") if isinstance(r[t], dict) and r[t]["capped"]))
    (HERE / "rescore606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))




# ------------------------------------------------------------------------------------------ exact: the view rebuilt
def view_at(camp, g):
    """The planner's aluminum view at hour ``g`` rebuilt from a trace (what ``confirm606.rank`` reads: each design's
    lots and their atomizer settings, each build back by ``g`` at its bars' cube, each test back by ``g``), and the true
    utility of each test (``Campaign.demonstrated``). A design's tested builds and its tests are paired in time order."""
    v = dict(key=KEY, designs={}, design_inputs={}, lots={}, builds={}, tests=[], now_h=g)
    dem = []
    for D in camp["designs"]:
        did = int(D["id"])
        des = dict(D["design"])
        v["design_inputs"][did] = des
        v["designs"][did] = SPACE.composition({e: round(float(des.get(e, 0.0)), 3) for e in SPACE.elements})
        for L in D.get("lots", []):
            v["lots"][int(L["id"])] = dict(design=did, proc=L.get("proc"), measured=dict(cut_g=L.get("cut_g") or 0.0),
                                           remaining_g=L.get("remaining_g"))
        tests = sorted(D.get("tests", []), key=lambda t: t["t_d"])
        tb = sorted((B for B in D.get("builds", []) if B.get("tested")), key=lambda B: B["t_d"])
        tmap = {int(B["id"]): t for B, t in zip(tb, tests)}
        tru = sorted(D.get("true", []), key=lambda t: t["t_d"])
        for k, t in enumerate(tests):
            if t["t_d"] * 24.0 <= g + 1e-9 and k < len(tru):
                dem.append(dict(t_h=t["t_d"] * 24.0, design=did, u=float(tru[k]["u"])))
        for B in D.get("builds", []):
            if B["t_d"] * 24.0 > g + 1e-9:
                continue
            bid = int(B["id"])
            v["builds"][bid] = dict(lot=int(B["lot"]), design=did, bars_at=0,
                                    measured=[dict(params=dict(B.get("params") or {}), rel_density=float(B["meas_density"]),
                                                   crack_density=float(B["meas_crack"]))])
            t = tmap.get(bid)
            if t is not None and t["t_d"] * 24.0 <= g + 1e-9:
                v["tests"].append(dict(build=bid, design=did, measured=dict(ys_MPa=float(t["ys"]), el_pct=float(t["el"]))))
    v["builds"] = dict(sorted(v["builds"].items()))
    return v, dem


class _C:
    def __init__(self, v, dem, seed):
        self.key, self._v, self.demonstrated = KEY, v, dem
        self.spec = type("S", (), dict(seed=int(seed)))()

    def view(self, g):
        return self._v


def exact(runs):
    """Each recorded date of ``runs`` (paths of ``.rec.json`` files) rebuilt and scored by the rule before the fix
    (the objective without the cap and no alloy left out: it must give the recorded top five, which checks the rebuild)
    and by the fixed rule. Writes ``rescore606_exact.json``."""
    from twin.opt import bo7
    out = []
    for f in runs:
        f = Path(f).resolve()
        R = json.loads(f.read_text())
        name = f.name[:-len(".rec.json")]
        rel = str(f.parent.relative_to(P606))
        tfile = f.parent / f"{name}.trace.json.xz"
        if not tfile.exists() and rel in TRACE_OF:
            tfile = P606 / TRACE_OF[rel] / f"{name}.trace.json.xz"
        camp = json.load(lzma.open(tfile, "rt"))["campaigns"][KEY]
        seed = int((R.get("cfg") or {}).get("seed", 0))
        for r in R.get("rec") or []:
            a = r.get(KEY)
            if not isinstance(a, dict) or a.get("rec") is None:
                continue
            g = float(a["day"]) * 24.0
            v, dem = view_at(camp, g)
            c = _C(v, dem, seed)
            old, oc = bo7.Acq.MBS_ZERO, CF.over_cap
            try:
                bo7.Acq.MBS_ZERO, CF.over_cap = False, (lambda key, comp: False)
                before = CF.recommend(c, g)
            finally:
                bo7.Acq.MBS_ZERO, CF.over_cap = old, oc
            after = CF.recommend(c, g)
            rec_top = [[int(t[0]), round(float(t[1]), 4)] for t in (a.get("top5") or [])]
            got_top = [[int(t[0]), round(float(t[1]), 4)] for t in (before.get("top5") or [])]
            same = rec_top == got_top
            near = len(rec_top) == len(got_top) and all(x[0] == y[0] and abs(x[1] - y[1]) <= 2e-4
                                                        for x, y in zip(rec_top, got_top))
            row = dict(run=f"{rel}/{name}", day=a["day"], rebuild_matches=same, rebuild_matches_1e4=near,
                       recorded_top5=rec_top, rebuilt_top5=got_top)
            for tag in ("rec", "rec_q", "rec_conf"):
                b, x = before.get(tag), after.get(tag)
                row[tag] = dict(before=None if b is None else dict(design=b["design"], mean=b.get("mean"), q=b.get("q"),
                                                                   true=b.get("true"),
                                                                   capped=CF.over_cap(KEY, v["designs"][b["design"]])),
                                after=None if x is None else dict(design=x["design"], mean=x.get("mean"), q=x.get("q"),
                                                                  true=x.get("true"),
                                                                  capped=CF.over_cap(KEY, v["designs"][x["design"]])))
            row["changes"] = any((row[t]["before"] or {}).get("design") != (row[t]["after"] or {}).get("design")
                                 for t in ("rec", "rec_q", "rec_conf"))
            out.append(row)
            print(row["run"], row["day"], "rebuild", "exact" if same else ("1e-4" if near else "DIFFERS"),
                  " ".join(f"{t}:{(row[t]['before'] or {}).get('design')}->{(row[t]['after'] or {}).get('design')}"
                           for t in ("rec", "rec_q", "rec_conf")), flush=True)
    (HERE / "rescore606_exact.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["exact"]:
        exact(sys.argv[2:])
    else:
        main(sys.argv[1:])
