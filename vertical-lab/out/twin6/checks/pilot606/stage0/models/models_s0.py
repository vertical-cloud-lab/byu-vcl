"""PR 606, stage 0: the planners' new noise models checked on the pilot's saved data, before any campaign uses them.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/models/models_s0.py [workers] [run ...]   # -> rows/<run>.jsonl
    python out/twin6/checks/pilot606/stage0/models/models_s0.py report                # -> models_s0.md, .json

Part 2 checked the noise fixes on the lab's recommendation (tested alloys). The planners use the same models for a
different job: to judge designs not yet built. So this check holds out the future. For each finished pilot run and
each date d (``DATES``), the models are fitted to the aluminum view at d (every build back by then, as the planner had
it), and judged on the builds that came back in the next 30 days (``HOLD_D``), against the truth of each build's
bars-cube part (the twin's own porosity and crack density; read here for scoring only):

* the porosity model (one noise level, as before) and two crack models: the pilot's (V0: the bars cube's reading, one
  noise level) and stage 0's (V2 + V3: the nine-cube mean with each build's known variance and a learned extra);
* each model's probability that the new build meets its bar, latent (the pilot's planners: the posterior of the mean)
  and with a new build's scatter (V1: the model's noise added; for V2 + V3 the learned extra);
* the truth's pass: true porosity at most 0.5 % (density 99.5 %) and true crack density below 0.05.

Reported by lab: the Brier score and log loss of each probability, its calibration (stated against actual pass rate,
in bins), and the 90 % interval coverage of the truth's own log value under each model's predictive distribution.
The models are the planners' own (``bo7.Fit``, ``noisefix606.fit_fixed``), fitted fresh at each date with the run's
seed. A held-out check judges the models, not the planners: the planners' own picks need campaigns. Everything is
simulated."""
from __future__ import annotations

import json
import lzma
import math
import os
import resource
import sys
import time
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[5]
sys.path.insert(0, str(VL))
RUNS = VL / "out" / "twin6" / "checks" / "pilot606" / "results" / "runs"
OUT = HERE / "rows"
KEY = "flaime_al"
DATES = (150, 240, 330)
HOLD_D = 30.0
MEM_GB = float(os.environ.get("MODELS_MEM_GB", "3.0"))


def view_and_held(camp, g, space, dom):
    """The planner's aluminum view at hour g (nine cubes a build) and the builds back in (g, g + HOLD_D days], with
    their unit coordinates and their truth (scoring only)."""
    from twin.opt import bo7
    v = dict(key=KEY, designs={}, design_inputs={}, lots={}, builds={}, tests=[], now_h=g)
    held = []
    for D in camp["designs"]:
        did = int(D["id"])
        des = dict(D["design"])
        v["design_inputs"][did] = des
        v["designs"][did] = space.composition({e: round(float(des.get(e, 0.0)), 3) for e in space.elements})
        lproc = {}
        for L in D.get("lots", []):
            lproc[int(L["id"])] = L.get("proc")
            v["lots"][int(L["id"])] = dict(design=did, proc=L.get("proc"), measured=dict(cut_g=L.get("cut_g") or 0.0),
                                           remaining_g=L.get("remaining_g"))
        tests = sorted(D.get("tests", []), key=lambda t: t["t_d"])
        tb = sorted((B for B in D.get("builds", []) if B.get("tested")), key=lambda B: B["t_d"])
        tmap = {int(B["id"]): t for B, t in zip(tb, tests)}
        for B in D.get("builds", []):
            bid, td = int(B["id"]), float(B["t_d"])
            i = int(B.get("bars_at", 0))
            if td * 24.0 <= g + 1e-9:
                cubes = [dict(params=(dict(B.get("params") or {}) if k == i else {}),
                              rel_density=None if m[0] is None else float(m[0]),
                              crack_density=None if m[1] is None else float(m[1]))
                         for k, m in enumerate(B.get("all_meas") or [])] or \
                    [dict(params=dict(B.get("params") or {}), rel_density=float(B["meas_density"]),
                          crack_density=float(B["meas_crack"]))]
                if i >= len(cubes):
                    i = 0
                cubes[i].update(params=dict(B.get("params") or {}), rel_density=float(B["meas_density"]),
                                crack_density=float(B["meas_crack"]))
                v["builds"][bid] = dict(lot=int(B["lot"]), design=did, bars_at=i, measured=cubes)
                t = tmap.get(bid)
                if t is not None and t["t_d"] * 24.0 <= g + 1e-9:
                    v["tests"].append(dict(build=bid, design=did, measured=dict(ys_MPa=float(t["ys"]),
                                                                                el_pct=float(t["el"]))))
            elif td * 24.0 <= g + HOLD_D * 24.0 + 1e-9 and B.get("true_porosity") is not None \
                    and B.get("true_crack") is not None:
                proc = dict(lproc.get(int(B["lot"])) or {})
                proc.update({k: x for k, x in (B.get("params") or {}).items() if k not in proc})
                x = dom.to_unit(bo7._z(dom, des, proc))[0]
                held.append(dict(build=bid, design=did, x=x, por=float(B["true_porosity"]),
                                 crack=float(B["true_crack"])))
    v["builds"] = dict(sorted(v["builds"].items()))
    return v, held


def one_date(camp, g, seed, space, dom):
    import torch
    from torch.distributions import Normal
    from twin.opt import bo7
    from twin.opt import noisefix606 as NF
    v, held = view_and_held(camp, g, space, dom)
    out = dict(day=round(g / 24.0, 2), n_builds=len(v["builds"]), n_held=len(held))
    if len(v["builds"]) < 4 or not held:
        out["none"] = "too few builds or nothing held out"
        return out
    D0 = bo7.data_al(None, v, dom, nine=False)
    D9 = bo7.data_al(None, v, dom, nine=True)
    t0 = time.process_time()
    i_p, i_c = bo7.AL_OUT.index("log_por"), bo7.AL_OUT.index("log_crack")
    fp = bo7.Fit("log_por", "gp", growth=0.0, n_min=1, seed=int(seed) * 31 + i_p)
    fp.update(np.array(D0.q["log_por"][0]), np.array(D0.q["log_por"][1]))
    fc = bo7.Fit("log_crack", "gp", growth=0.0, n_min=1, seed=int(seed) * 31 + i_c)
    fc.update(np.array(D0.q["log_crack"][0]), np.array(D0.q["log_crack"][1]))
    m9 = NF.fit_fixed(D9.q["log_crack"][0], D9.q["log_crack"][1], D9.yvar["log_crack"], int(seed) * 31 + i_c)
    out["cpu_fit"] = round(time.process_time() - t0, 2)
    X = torch.as_tensor(np.array([h["x"] for h in held]), dtype=torch.double)
    lp = math.log(1.0 - bo7.AL_DENSE)
    lc = math.log(bo7.CRACK_FREE + bo7.CRACK_OFF)
    truth = dict(por=np.array([max(h["por"], 1e-4) for h in held]), crack=np.array([h["crack"] for h in held]))
    y_true = dict(por=np.log(truth["por"]), crack=np.log(truth["crack"] + bo7.CRACK_OFF))
    ok = dict(por=(truth["por"] <= 1.0 - bo7.AL_DENSE + 1e-12), crack=(truth["crack"] < bo7.CRACK_FREE))
    res = {}
    N01 = Normal(0.0, 1.0)
    for tag, model, bar, q in (("por", fp.model, lp, "por"), ("crack_v0", fc.model, lc, "crack"),
                               ("crack_v23", m9, lc, "crack")):
        with torch.no_grad():
            post = model.posterior(X)
            mu = post.mean.reshape(-1)
            var = post.variance.clamp_min(1e-12).reshape(-1)
        nz = float(NF.new_build_var(model).reshape(-1)[0])
        for kind, vv in (("latent", var), ("build", var + nz)):
            sd = vv.sqrt()
            p = N01.cdf((bar - mu) / sd).numpy()
            z = ((torch.as_tensor(y_true[q]) - mu) / sd).numpy()
            res[f"{tag}|{kind}"] = dict(p=[round(float(a), 5) for a in p], z=[round(float(a), 4) for a in z])
        res[f"{tag}|noise"] = round(nz, 5)
    out.update(res=res, ok_por=ok["por"].astype(int).tolist(), ok_crack=ok["crack"].astype(int).tolist(),
               held=[h["build"] for h in held])
    return out


def one_run(name):
    resource.setrlimit(resource.RLIMIT_AS, (int(MEM_GB * 2 ** 30), int(MEM_GB * 2 ** 30)))
    import torch
    torch.set_num_threads(1)
    warnings.simplefilter("ignore")
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    space = SP.SPACES[KEY]
    dom = AO.Domain(space)
    t = json.load(lzma.open(RUNS / name / f"{name}.trace_tested.json.xz", "rt"))
    camp = t["campaigns"][KEY]
    R = json.loads((RUNS / name / f"{name}.rec.json").read_text())
    seed = int(R["cfg"]["seed"])
    OUT.mkdir(exist_ok=True)
    f = OUT / f"{name}.jsonl"
    done = set()
    if f.exists():
        done = {int(round(json.loads(x)["day"])) for x in f.read_text().splitlines() if x.strip()}
    for day in DATES:
        if day in done:
            continue
        t0 = time.time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            o = one_date(camp, day * 24.0, seed, space, dom)
        o.update(run=name, wall_s=round(time.time() - t0, 1))
        with f.open("a") as fh:
            fh.write(json.dumps(o) + "\n")
        print(name, day, o.get("n_held"), o.get("none", ""), f"{o['wall_s']}s", flush=True)
    return name


def _brier(p, y):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2)) if len(p) else float("nan")


def _logloss(p, y):
    p = np.clip(np.asarray(p, float), 1e-6, 1 - 1e-6)
    y = np.asarray(y, float)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))) if len(p) else float("nan")


def report():
    rows = []
    for f in sorted(OUT.glob("*.jsonl")):
        for x in f.read_text().splitlines():
            if x.strip():
                r = json.loads(x)
                if "res" in r:
                    rows.append(r)
    out = {}
    lines = ["# Stage 0: the planners' noise models on the pilot's saved data, held out 30 days ahead",
             "", "Written by `models_s0.py report` from `rows/*.jsonl`. Everything is simulated.", "",
             f"{len(rows)} run-dates (dates {', '.join(map(str, DATES))}; the builds back in the next {HOLD_D:g} days, "
             "judged against the truth of each build's bars-cube part). *Latent*: the probability the pilot's planners "
             "used (the posterior of the mean). *Build*: with a new build's scatter (V1). Brier score and log loss: "
             "lower is better. Coverage: the share of the truth's own log values inside the 90 % predictive interval "
             "(0.90 is calibrated).", ""]
    for lab in ("vertical", "conventional"):
        R = [r for r in rows if r["run"].startswith(lab)]
        if not R:
            continue
        lab_name = "Automated lab" if lab == "vertical" else "Conventional lab"
        lines += [f"## {lab_name}", "", f"{sum(len(r['held']) for r in R)} held-out builds in {len(R)} run-dates.", "",
                  "| Quantity | Model | Probability | Brier | Log loss | Stated P(pass), mean | Actual pass rate | "
                  "90 % coverage of the truth |", "|---|---|---|---|---|---|---|---|"]
        out[lab] = {}
        for tag, qname, okk in (("por", "porosity (one noise level)", "ok_por"),
                                ("crack_v0", "crack, pilot's (bars cube)", "ok_crack"),
                                ("crack_v23", "crack, stage 0's (V2 + V3)", "ok_crack")):
            for kind in ("latent", "build"):
                P = np.concatenate([r["res"][f"{tag}|{kind}"]["p"] for r in R])
                Z = np.concatenate([r["res"][f"{tag}|{kind}"]["z"] for r in R])
                Y = np.concatenate([r[okk] for r in R])
                cov = float(np.mean(np.abs(Z) <= 1.6449))
                b, ll = _brier(P, Y), _logloss(P, Y)
                out[lab][f"{tag}|{kind}"] = dict(n=int(len(P)), brier=round(b, 4), logloss=round(ll, 4),
                                                 stated=round(float(P.mean()), 4), actual=round(float(Y.mean()), 4),
                                                 cover90=round(cov, 4))
                lines.append(f"| {'porosity' if tag == 'por' else 'crack'} | {qname} | {kind} | {b:.4f} | {ll:.4f} | "
                             f"{P.mean():.3f} | {Y.mean():.3f} | {cov:.2f} |")
        # calibration bins for the crack-free probability
        lines += ["", "Calibration of P(crack-free), held-out builds (stated in bins against the actual share crack-free):",
                  "", "| Bin | pilot's, latent: n / stated / actual | stage 0's (V2 + V3 + V1): n / stated / actual |",
                  "|---|---|---|"]
        Y = np.concatenate([r["ok_crack"] for r in R])
        P0 = np.concatenate([r["res"]["crack_v0|latent"]["p"] for r in R])
        P1 = np.concatenate([r["res"]["crack_v23|build"]["p"] for r in R])
        cal = []
        for lo, hi in ((0, 0.5), (0.5, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.0001)):
            a, b = (P0 >= lo) & (P0 < hi), (P1 >= lo) & (P1 < hi)
            f0 = f"{a.sum()} / {P0[a].mean():.3f} / {Y[a].mean():.3f}" if a.any() else "0"
            f1 = f"{b.sum()} / {P1[b].mean():.3f} / {Y[b].mean():.3f}" if b.any() else "0"
            lines.append(f"| {lo:.2f}-{min(hi, 1):.2f} | {f0} | {f1} |")
            cal.append(dict(lo=lo, hi=min(hi, 1.0), v0=[int(a.sum()), float(P0[a].mean()) if a.any() else None,
                                                         float(Y[a].mean()) if a.any() else None],
                            v23=[int(b.sum()), float(P1[b].mean()) if b.any() else None,
                                 float(Y[b].mean()) if b.any() else None]))
        out[lab]["calibration_crack"] = cal
        lines.append("")
    (HERE / "models_s0.json").write_text(json.dumps(out, indent=1))
    (HERE / "models_s0.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main(argv):
    if argv[:1] == ["report"]:
        report()
        return
    workers = int(argv[0]) if argv else 2
    names = argv[1:] or sorted(p.name for p in RUNS.iterdir() if p.is_dir() and "random_uniform" not in p.name)
    names = sorted(names, key=lambda n: -(RUNS / n / f"{n}.trace_tested.json.xz").stat().st_size)
    if workers <= 1:
        for n in names:
            one_run(n)
        return
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers, maxtasksperchild=1) as pool:
        for n in pool.imap_unordered(one_run, names):
            print("done", n, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
