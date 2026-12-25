"""Counts from committed event logs (issue 593, reader D): designs started vs finished, work booked at the end,
atomizer hours by campaign, and decision holds. Usage: python count_logs.py <glob> [<glob> ...] > out.jsonl"""
import glob, json, lzma, sys, statistics as st
from multiprocessing import Pool

H = 24.0


def one(path):
    d = json.load(lzma.open(path))
    if "events" not in d:
        return dict(file=path.split("/")[-1], skipped=sorted(d)[:8])
    meta = d.get("meta", {})
    hz = float(meta.get("horizon_days") or 0) * H
    cfg = meta.get("cfg", {})
    out = dict(file=path.split("/")[-1], policy=cfg.get("policy"), lab=cfg.get("lab"), seed=cfg.get("seed"),
               days=hz / H, camp={})
    for k in ("flaime_al", "onr_cu"):
        started, last, booked_end = {}, {}, set()
        atom_h = 0.0
        for e in d["events"]:
            if e.get("campaign") != k:
                continue
            ds = e.get("design")
            if e.get("station") == "atomizer" and e.get("what") == "atomize":
                atom_h += e["t1_h"] - e["t0_h"]
            if ds is None:
                continue
            node = e.get("node")
            if node in ("powder",) or (node == "ded_small" and e.get("blend")):
                started.setdefault(ds, e["t0_h"])
            if node not in ("sim", "stage_gas", "stage_network", "stage_part"):
                last[ds] = max(last.get(ds, -1), e["t1_h"])
                if e["t1_h"] > hz:
                    booked_end.add(ds)
        dem = {r["design"] for r in d["results"] if r["campaign"] == k and r["type"] == "demonstrated"}
        for r in d["results"]:
            if r["campaign"] == k and r.get("design") is not None and r["type"] not in ("sim", "demonstrated"):
                last[r["design"]] = max(last.get(r["design"], -1), r["t_h"])
        never = [x for x in started if x not in dem]
        active = [x for x in never if last.get(x, -1) >= hz - 30 * H]
        out["camp"][k] = dict(started=len(started), finished=len(set(started) & dem), never=len(never),
                              never_active_last30d=len(active),
                              never_booked_past_end=len([x for x in never if x in booked_end]),
                              atomizer_h=round(atom_h, 1))
    held = (d.get("round6") or {}).get("held") or {}
    for k, L in held.items():
        if L:
            dl = [(g - tr) / H for _, tr, g in L]
            out["camp"].setdefault(k, {})["held_n"] = len(dl)
            out["camp"][k]["held_days_median"] = round(st.median(dl), 2)
            out["camp"][k]["held_days_mean"] = round(sum(dl) / len(dl), 2)
        else:
            out["camp"].setdefault(k, {})["held_n"] = 0
    return out


if __name__ == "__main__":
    files = sorted({f for g in sys.argv[1:] for f in glob.glob(g)})
    with Pool(2) as p:
        for r in p.imap(one, files):
            print(json.dumps(r), flush=True)
