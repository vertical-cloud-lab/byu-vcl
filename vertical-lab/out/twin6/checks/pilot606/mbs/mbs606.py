"""PR 606, the mineral-burden cap: the campaign check, before and after the fix.

    cd vertical-lab
    python out/twin6/checks/pilot606/mbs/mbs606.py RUNS_DIR      # RUNS_DIR/{before,after,short}/NAME/ (run_mbs606.py)

Each run is ``pilot606.py``'s with its own settings, through ``run_mbs606.py`` (the incumbent record). ``before`` ran the
code before the fix (``b1696df``), ``after`` and ``short`` the fix. Per run, from its files:

* **incumbent** (``NAME.inc.jsonl``, aluminum's model decisions): decisions with a design above the cap among those
  given to the acquisition (tested, or in flight), decisions whose most frequent qLogNEI incumbent is a design above the
  cap (``modal_capped``), the mean share of samples whose incumbent is one, and the largest objective a design above the
  cap reached in any sample;
* **recommendation** (``NAME.rec.json``): dates on which the posterior-mean, 10th-percentile or tested-twice rule
  named an alloy above the cap (``confirm606.over_cap`` on the composition, from the trace), and confirmations sent for
  one;
* the run's outcome: its best true utility among new alloys and the confirmed recommendation's true utility at day 365.

Writes ``mbs606.json`` and ``mbs606.md`` next to this file. Everything is simulated."""
import json
import lzma
import pickle
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, ".")
from twin import confirm606 as CF  # noqa: E402
from twin import spaces as SP  # noqa: E402

KEY = "flaime_al"
SPACE = SP.SPACES[KEY]


def _comps(trace):
    tr = json.load(lzma.open(trace, "rt"))
    return {int(D["id"]): SPACE.composition({e: round(float(D["design"].get(e, 0.0)), 3) for e in SPACE.elements})
            for D in tr["campaigns"][KEY]["designs"]}


def run_summary(d: Path, label: str):
    name = d.name
    out = dict(run=f"{label}/{name}", label=label, name=name)
    st = d / f"{name}.status.json"
    out["status"] = json.loads(st.read_text()).get("status") if st.exists() else None
    mem = d / f"{name}.mem.jsonl"
    if mem.exists():
        last = [json.loads(x) for x in mem.read_text().splitlines() if x.strip()][-1]
        out.update(day=last["day"], cpu_s=last.get("cpu_s"), rss_mb=last.get("VmRSS_MB"))
    inc = d / f"{name}.inc.jsonl"
    recs = [json.loads(x) for x in inc.read_text().splitlines() if x.strip()] if inc.exists() else []
    good = [r for r in recs if "error" not in r]
    noisy = [r for r in good if "share_inc_capped" in r]
    out["inc"] = dict(
        decisions=len(good), errors=len(recs) - len(good), with_noisy_incumbent=len(noisy),
        with_capped_given=sum(1 for r in good if (r.get("n_capped_base", 0) + r.get("n_capped_pend", 0)) > 0
                              or r.get("n_capped_kept", 0) > 0),
        modal_capped=sum(1 for r in noisy if r.get("modal_capped")),
        any_capped_incumbent=sum(1 for r in noisy if r["share_inc_capped"] > 0),
        mean_share_capped=round(sum(r["share_inc_capped"] for r in noisy) / len(noisy), 4) if noisy else None,
        capped_max_obj=max((r["capped_max_obj"] for r in noisy if r.get("capped_max_obj") is not None), default=None),
        days_modal_capped=[r["day"] for r in noisy if r.get("modal_capped")],
        first_decision_day=good[0]["day"] if good else None)
    rj = d / f"{name}.rec.json"
    trace = d / f"{name}.trace.json.xz"
    if rj.exists() and trace.exists():
        R = json.loads(rj.read_text())
        C = _comps(trace)
        rows = []
        for r in R.get("rec") or []:
            a = r.get(KEY)
            if not isinstance(a, dict) or a.get("rec") is None:
                continue
            row = dict(day=a["day"], n_capped=a.get("n_capped"))
            for tag in ("rec", "rec_q", "rec_conf"):
                x = a.get(tag)
                row[tag] = None if x is None else dict(design=x["design"], capped=CF.over_cap(KEY, C[int(x["design"])]),
                                                      true=x.get("true"), mean=x.get("mean"))
            rows.append(row)
        conf = [dict(day=r["day"], design=s["design"], capped=CF.over_cap(KEY, C[int(s["design"])]))
                for r in R.get("confirm") or [] if r.get("campaign") == KEY for s in r.get("sent", []) if "how" in s]
        out["rec"] = dict(dates=len(rows),
                          capped={t: sum(1 for x in rows if x[t] and x[t]["capped"]) for t in ("rec", "rec_q", "rec_conf")},
                          capped_days=sorted({x["day"] for x in rows for t in ("rec", "rec_q", "rec_conf")
                                              if x[t] and x[t]["capped"]}),
                          confirm_sent=len(conf), confirm_capped=sum(c["capped"] for c in conf), rows=rows, confirm=conf)
        last = rows[-1] if rows else None
        if last and last["day"] >= 365:
            out["final"] = dict(rec=last["rec"], rec_q=last["rec_q"], rec_conf=last["rec_conf"])
    row = d / f"{name}.row.pkl.xz"
    if row.exists():
        with lzma.open(row, "rb") as fh:
            o = pickle.load(fh)
        c = o["campaigns"].get(KEY) or {}
        out["best_new"], out["n_new_alloys"] = c.get("best_new"), c.get("n_new_alloys")
    return out


def main(root):
    root = Path(root)
    res = []
    for label in ("before", "after", "short"):
        for d in sorted((root / label).glob("*")) if (root / label).exists() else []:
            if d.is_dir():
                res.append(run_summary(d, label))
    (HERE / "mbs606.json").write_text(json.dumps(res, indent=1, default=str))
    L = ["# The mineral-burden cap through campaigns (PR 606)", "",
         "`pilot606.py` with its own settings (every round 8 switch, the confirmations, both recommendation rules), "
         "through `run_mbs606.py`, which records qLogNEI's incumbent at each aluminum decision and changes nothing. "
         "`before`: the code before the fix (`b1696df`); `after`, `short`: the fix. Everything is simulated.", "",
         "`before/conventional_bofn7_s0` was stopped at day 231 by the session's 30-minute limit on background "
         "commands, so its record ends at day 228.5 and it has no recommendations. Its 61 decisions match "
         "`measure/conventional_bofn7_s0` (`compare606.json`), whose recommendations are therefore the ones before the "
         "fix, for the whole year: no alloy above the cap named on any of its 9 dates or repeated (6 repeats), and alloy 166 (0.747) at day 365.", "",
         "## The incumbent (aluminum's model decisions)", "",
         "| Run | Day reached | Decisions | With a design above the cap given | Modal incumbent above the cap | "
         "Any sample's incumbent above it | Mean share of samples | Largest objective of one |",
         "|---|---|---|---|---|---|---|---|"]
    for r in res:
        i = r["inc"]
        L.append(f"| `{r['run']}` | {r.get('day')} | {i['decisions']} | {i['with_capped_given']} | {i['modal_capped']} | "
                 f"{i['any_capped_incumbent']} | {i['mean_share_capped']} | {i['capped_max_obj']} |")
    L += ["", "## The recommendation and the confirmations (aluminum)", "",
          "| Run | Dates | Posterior mean above the cap | 10th percentile | Tested twice | Confirmations sent | above the "
          "cap | Best new (true) | Day-365 recommendation: design, true utility |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        if "rec" not in r:
            continue
        c = r["rec"]
        fin = r.get("final") or {}
        fr = fin.get("rec") or {}
        L.append(f"| `{r['run']}` | {c['dates']} | {c['capped']['rec']} | {c['capped']['rec_q']} | "
                 f"{c['capped']['rec_conf']} | {c['confirm_sent']} | {c['confirm_capped']} | {r.get('best_new')} | "
                 f"{fr.get('design', '–')}, {fr.get('true', '–')} |")
    (HERE / "mbs606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/runs606")
