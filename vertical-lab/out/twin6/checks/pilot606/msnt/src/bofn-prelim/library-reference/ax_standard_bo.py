"""Standard BO through Ax's public API with Ax's defaults (issue 655, planner 1).

Seven continuous parameters on [0, 1] and one objective, the true objective of a design
carried through all four stages ($4,210 per new alloy). The five shared starting
experiments are attached as completed trials. Nothing about the generation strategy, model,
scaling, acquisition or optimizer is set here (only `Client(random_seed=seed)`, so a run can
be repeated); `ax_choices()` records what Ax used at every step.

Scored like the stored runs: `best_validated` is the best tested alloy. `rec` is the true
objective of Ax's own recommendation, `Client.get_best_parameterization()` (default:
model-predicted best of the tried arms).

Custom code, one line each:
- the loop that turns Ax's trial into a $4,210 lab run: Ax has no notion of this lab's costs
  and inventory;
- the resume logic (an Ax JSON snapshot plus the torch RNG state after every trial, with the lab
  inventory rebuilt by replaying the trials): Ax's snapshot holds the experiment, not the lab.

    /tmp/libref-venv/bin/python ax_standard_bo.py --kappas 1 --seeds 0-19 --workers 1
"""

from __future__ import annotations

import json
import time

import torch

from common import at_bound, initial, run_record, versions

PARAMS = ["zn_mg", "cu", "zr", "sc", "atomizer", "power", "speed"]
OBJ = "strength_net"
COST = 10.0 + 1500.0 + 2500.0 + 200.0


def make_client(d, seed):
    from ax import Client, RangeParameterConfig

    client = Client(random_seed=seed)
    client.configure_experiment(
        name="bofn_prelim_standard_bo",
        parameters=[RangeParameterConfig(name=p, parameter_type="float", bounds=(0.0, 1.0)) for p in PARAMS],
    )
    client.configure_optimization(objective=OBJ)
    for x, y in d.full:  # the five shared starting experiments
        idx = client.attach_trial(parameters={p: float(v) for p, v in zip(PARAMS, x)})
        client.complete_trial(trial_index=idx, raw_data={OBJ: float(y)})
    return client


def ax_choices(client):
    """What Ax used for the last generated trial: node, model, transforms, acquisition, optimizer."""
    gs = client._generation_strategy
    exp = client._experiment
    gr = exp.trials[max(exp.trials)].generator_runs[0]
    out = {
        "generation_strategy": gs.name,
        "node": gr._generation_node_name,
        "generator_key": gr._generator_key,
        "generator_kwargs": {k: repr(v) for k, v in (gr._generator_kwargs or {}).items()},
    }
    if out["node"] != "MBM":
        return out
    try:
        adapter = gs.adapter
        gen = adapter.generator
        m = gen.surrogate.model
        out["adapter_transforms"] = [t.__name__ if isinstance(t, type) else type(t).__name__ for t in adapter.transforms.values()] if hasattr(adapter, "transforms") else None
        out["botorch_model"] = type(m).__name__
        out["covar_module"] = repr(m.covar_module).split("\n")[0]
        out["outcome_transform"] = type(getattr(m, "outcome_transform", None)).__name__
        out["input_transform"] = type(getattr(m, "input_transform", None)).__name__
        out["likelihood"] = type(m.likelihood).__name__
        out["noise"] = float(m.likelihood.noise.mean()) if hasattr(m.likelihood, "noise") else None
        out["lengthscale"] = [round(float(v), 4) for v in m.covar_module.lengthscale.reshape(-1)] if hasattr(m.covar_module, "lengthscale") else None
        meta = gr.gen_metadata or {}
        out["acquisition"] = meta.get("botorch_acqf_class") or type(getattr(gen, "_acquisition", None) and gen._acquisition.acqf).__name__
        out["gen_metadata"] = {k: (v if isinstance(v, (int, float, str, bool, type(None))) else repr(v)) for k, v in meta.items()}
        out["expected_acquisition_value"] = meta.get("expected_acquisition_value")
    except Exception as e:  # recording must never stop a run
        out["error"] = repr(e)
    return out


def model_state(client):
    try:
        m = client._generation_strategy.adapter.generator.surrogate.model
        return {k: v.detach().clone() for k, v in m.state_dict().items()}
    except Exception as e:
        return {"error": repr(e)}


def recommend(client, truth):
    try:
        params, pred, idx, _ = client.get_best_parameterization(use_model_predictions=True)
        x = torch.tensor([float(params[p]) for p in PARAMS])
        return float(truth.objective(x)), [round(float(v), 6) for v in x], idx
    except Exception as e:
        return float("nan"), repr(e), None


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
    from ax import Client

    torch.manual_seed(seed)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    snap = ckpt_dir / "ax_client.json" if ckpt_dir is not None else None
    state = ckpt_dir / "state.pt" if ckpt_dir is not None else None
    choices = []
    if snap is not None and snap.exists() and state.exists():  # resume: rebuild the lab by replaying Ax's trials
        client = Client.load_from_json_file(str(snap))
        st = torch.load(state, weights_only=False)
        exp = client._experiment
        for i in sorted(exp.trials)[len(d.full):]:
            lab.full_eval(torch.tensor([float(exp.trials[i].arm.parameters[p]) for p in PARAMS]))
        rec.rows, choices = st["rows"], st["choices"]
        torch.set_rng_state(st["rng"])
        it = st["it"]
        log(f"resumed at it {it}, ${d.spent:.0f}")
    else:
        client = make_client(d, seed)
        r, rx, _ = recommend(client, truth)
        rec.add("init", extra={"rec": r, "rec_x": rx})
        it = 0
    while d.spent + COST <= budget:
        it += 1
        t0 = time.time()
        ((idx, params),) = client.get_next_trials(max_trials=1).items()
        t_gen = time.time() - t0
        x = torch.tensor([float(params[p]) for p in PARAMS])
        lab.full_eval(x)
        y = d.full[-1][1]
        client.complete_trial(trial_index=idx, raw_data={OBJ: float(y)})
        ch = ax_choices(client)
        choices.append(ch)
        r, rx, _ = recommend(client, truth)
        rec.add("full", x=x, extra={
            "t_gen_s": round(t_gen, 2), "node": ch.get("node"), "acqf_value": ch.get("expected_acquisition_value"),
            "at_bound": at_bound(x), "rec": r, "rec_x": rx,
        })
        log(f"ax k{kappa:g} s{seed} it {it:2d} ${d.spent:7.0f} y {y:.4f} best {rec.rows[-1]['best_validated']:.4f} rec {r:.4f} node {ch.get('node')} bound {at_bound(x)} {t_gen:.1f}s")
        if ckpt_dir is not None:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            client.save_to_json_file(str(snap) + ".tmp")
            (ckpt_dir / "ax_client.json.tmp").rename(snap)
            torch.save({"it": it, "rows": rec.rows, "choices": choices, "rng": torch.get_rng_state()}, str(state) + ".tmp")
            (ckpt_dir / "state.pt.tmp").rename(state)
            if it % 5 == 0:
                torch.save({"it": it, "model_state": model_state(client), "choices": ch}, ckpt_dir / f"model_it{it:03d}.pt")
    if snap is not None and snap.exists():  # finished: keep the final Ax snapshot, compressed
        import gzip
        import shutil

        with open(snap, "rb") as f, gzip.open(str(snap) + ".gz", "wb") as g:
            shutil.copyfileobj(f, g)
        snap.unlink()
    out = rec.result("ax_ei", kappa, seed, budget)
    out["ax_choices_first_mbm"] = next((c for c in choices if c.get("node") == "MBM"), None)
    out["ax_choices_last"] = choices[-1] if choices else None
    out["ax_nodes"] = [c.get("node") for c in choices]
    out["versions"] = versions()
    return out


if __name__ == "__main__":
    import argparse

    from common import run_cells

    ap = argparse.ArgumentParser()
    ap.add_argument("--kappas", nargs="+", type=float, default=[1.0])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    run_cells("ax_ei", run, a.kappas, a.seeds, a.workers)
