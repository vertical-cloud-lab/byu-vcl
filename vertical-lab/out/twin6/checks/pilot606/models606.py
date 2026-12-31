"""PR 606 stage 2 (2026-12-31): the planners' fitted models, saved at a day's boundary by ``pilot606.py models=K``.

A planner's models are found by walking it: its own attributes and, below them, dicts, lists and objects of the
planners' modules (``twin.opt``) or of BoTorch and gpytorch, to depth 5, keeping every ``torch.nn.Module`` met (a GP,
a model list, a variational GP). The lab's own objects (other ``twin`` modules) are not entered: they are not the
planner's models. Each model is saved as its class, a detached copy of its ``state_dict`` and every submodule's
training data. Reading them changes nothing in the run (``pilot606.py``'s rows are the same with and without
``models=``). Everything is simulated.

    import io, lzma, torch
    snap = torch.load(io.BytesIO(lzma.open("NAME.models.d300.pt.xz").read()), weights_only=False)
    snap["models"]["flaime_al"]["policy.inner.fits['ys'].model"]["train"]["."]["inputs"][0]   # (n, d)
"""
import io
import lzma
from pathlib import Path


def module_paths(obj, path, out, depth=0, seen=None):
    """{attribute path: module} for the torch modules ``obj`` holds (see the module's docstring)."""
    import torch
    seen = set() if seen is None else seen
    if id(obj) in seen or depth > 5:
        return out
    seen.add(id(obj))
    if isinstance(obj, torch.nn.Module):
        out[path] = obj
        return out
    if isinstance(obj, dict):
        for k, v in list(obj.items())[:1000]:
            module_paths(v, f"{path}[{k!r}]", out, depth + 1, seen)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj[:1000]):
            module_paths(v, f"{path}[{i}]", out, depth + 1, seen)
    elif hasattr(obj, "__dict__") and (depth == 0 or type(obj).__module__.startswith(("twin.opt", "botorch",
                                                                                       "gpytorch"))):
        for k, v in list(vars(obj).items()):
            module_paths(v, f"{path}.{k}", out, depth + 1, seen)
    return out


def model_record(m):
    """A model's class, its state_dict and every submodule's training data, as detached copies on the CPU."""
    rec = dict(cls=f"{type(m).__module__}.{type(m).__name__}",
               state={k: v.detach().cpu().clone() for k, v in m.state_dict().items()}, train={})
    for nm, sub in m.named_modules():
        ti, tt = getattr(sub, "train_inputs", None), getattr(sub, "train_targets", None)
        if ti is not None and tt is not None:
            rec["train"][nm or "."] = dict(inputs=[t.detach().cpu().clone() for t in ti],
                                           targets=tt.detach().cpu().clone())
    return rec


def save_models(campaigns, path, name, day):
    """Every campaign's planner's models to ``path`` (torch.save, xz); nothing if no planner holds one (the random
    searches, ``tiered``, ``expert``). Returns the file's bytes, or None."""
    import torch
    out = {}
    for k, c in campaigns.items():
        mods = module_paths(c.policy, "policy", {})
        if mods:
            out[k] = {p: model_record(m) for p, m in mods.items()}
    if not out:
        return None
    buf = io.BytesIO()
    torch.save(dict(name=name, day=float(day), models=out), buf)
    path = Path(path)
    with lzma.open(path, "wb", preset=6) as fh:
        fh.write(buf.getvalue())
    return path.stat().st_size
