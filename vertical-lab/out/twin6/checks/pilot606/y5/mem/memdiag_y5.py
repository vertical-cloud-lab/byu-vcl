"""PR 606, five years (2027-01-01): where a gpbo7-family run's memory goes past day 365, recorded without drawing a
random number or changing anything the run computes. It runs ``pilot606.py`` with the given arguments (``runpy``) and
records, in ``OUT_DIR/NAME.memdiag.jsonl``:

* at every simulated hour's step, after pilot606.py's own step (its hooks, and its collection with ``gc=1``): the address space (VmSize, what the run's ``ulimit -v`` cap counts) and the resident
  memory (VmRSS), and the largest of each over the hour (VmHWM is reset each hour through ``/proc/self/clear_refs``, so
  an hour's record holds the peak resident memory inside that hour: the decision's own peak);
* at every day's boundary: glibc's own accounting (``mallinfo2``: the heap's size, what is in use, what is free but
  kept, what is mmapped) and the bytes of every torch tensor Python can reach, so that memory held by objects shows
  apart from a heap that grows with free holes in it;
* the planners' counters (decisions, fits, rows of the largest model).

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/mem/memdiag_y5.py LAB POLICY SEED DAYS OUT_DIR [pilot606 options ...]

Run it under the environment being tested (e.g. ``MALLOC_MMAP_THRESHOLD_``). Everything is simulated.
"""
import ctypes
import gc
import json
import os
import runpy
import sys
import time
from pathlib import Path

sys.path.insert(0, ".")
HERE = Path(__file__).resolve().parent
PILOT606 = HERE.parents[1] / "pilot606.py"
sys.path.insert(0, str(PILOT606.parent))               # as when pilot606.py runs as a script (models606, jobs606)
argv = sys.argv[1:]
pos = [x for x in argv if "=" not in x and not x.startswith("--")]
kv = dict(x.split("=", 1) for x in argv if "=" in x and not x.startswith("--"))
OUT = Path(pos[4])
NAME = kv.get("name") or f"{pos[0]}_{pos[1]}_s{pos[2]}"
REC = OUT / f"{NAME}.memdiag.jsonl"
TENSORS = os.environ.get("MEMDIAG_TENSORS", "1") == "1"
# days on which the live tensors are grouped by shape, with who holds the largest groups (slow: seconds a day)
DUMP_DAYS = {float(x) for x in os.environ.get("MEMDIAG_DUMP_DAYS", "").split(",") if x.strip()}
# days on which the cyclic garbage is collected and described (what it holds, and one reference cycle through each kind
# of object that holds tensors): changes the run's memory from then on, not what it computes
CYCLE_DAYS = {float(x) for x in os.environ.get("MEMDIAG_CYCLE_DAYS", "").split(",") if x.strip()}
GC_EVERY_STEP = os.environ.get("MEMDIAG_GC", "0") == "1"    # a full collection at every hour's step (a test)


class _MI(ctypes.Structure):
    _fields_ = [(n, ctypes.c_size_t) for n in ("arena", "ordblks", "smblks", "hblks", "hblkhd", "usmblks", "fsmblks",
                                               "uordblks", "fordblks", "keepcost")]


try:
    _libc = ctypes.CDLL("libc.so.6")
    _libc.mallinfo2.restype = _MI
except (OSError, AttributeError):
    _libc = None


def _st():
    out = {}
    with open("/proc/self/status") as fh:
        for line in fh:
            k = line.split(":")[0]
            if k in ("VmPeak", "VmSize", "VmHWM", "VmRSS"):
                out[k] = round(int(line.split()[1]) / 1024.0, 1)
    return out


def _reset_hwm():
    try:
        with open("/proc/self/clear_refs", "w") as fh:
            fh.write("5")
    except OSError:
        pass


def _tensor_mb():
    import torch
    b = 0
    n = 0
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor) and not o.is_sparse:
                n += 1
                b += o.untyped_storage().nbytes() if o._base is None else 0
        except Exception:                                  # noqa: BLE001
            pass
    return n, round(b / 2 ** 20, 1)


def _owner(o, depth=0, seen=None):
    """Who holds an object: referrers up to 5 levels, with the attribute or key it sits under."""
    seen = seen if seen is not None else set()
    out = []
    frames = type(sys._getframe())
    for r in gc.get_referrers(o):
        if id(r) in seen or isinstance(r, frames) or r is seen:
            continue
        seen.add(id(r))
        where = None
        if isinstance(r, dict):
            for k, v in r.items():
                if v is o:
                    where = str(k)[:40]
                    break
            # an instance's __dict__: name its owner's class
            for rr in gc.get_referrers(r):
                if getattr(rr, "__dict__", None) is r:
                    out.append(f"{type(rr).__module__}.{type(rr).__name__}.{where}")
                    if depth < 5:
                        sub = _owner(rr, depth + 1, seen)
                        if sub:
                            out.append("<" + " | ".join(sub[:3]) + ">")
                    break
            else:
                out.append(f"dict[{where}]")
        elif isinstance(r, (list, tuple)):
            out.append(f"{type(r).__name__}[{len(r)}]")
            if depth < 5 and len(r) < 64:
                sub = _owner(r, depth + 1, seen)
                if sub:
                    out.append("<" + " | ".join(sub[:3]) + ">")
        else:
            out.append(type(r).__name__)
        if len(out) > 8:
            break
    return out


def _dump():
    import torch
    groups = {}
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor) and not o.is_sparse and o._base is None:
                k = (tuple(o.shape), str(o.dtype))
                g = groups.setdefault(k, [0, 0, None])
                g[0] += 1
                g[1] += o.untyped_storage().nbytes()
                if g[2] is None:
                    g[2] = o
        except Exception:                                  # noqa: BLE001
            pass
    top = sorted(groups.items(), key=lambda kv: -kv[1][1])[:15]
    out = []
    for i, (k, (n, b, ex)) in enumerate(top):
        e = dict(shape=list(k[0]), dtype=k[1], n=n, MB=round(b / 2 ** 20, 1))
        if i < 8:
            try:
                e["held_by"] = _owner(ex)[:10]
            except Exception as err:                       # noqa: BLE001
                e["held_by"] = [f"error {err!r}"[:100]]
        out.append(e)
    return out


def _edge(a, b):
    """How object ``a`` refers to ``b``: an attribute, a key, an index, or the type."""
    try:
        if isinstance(a, dict):
            for k, v in a.items():
                if v is b:
                    return f"[{str(k)[:40]}]"
                if k is b:
                    return "<key>"
        if isinstance(a, (list, tuple)):
            for i, v in enumerate(a):
                if v is b:
                    return f"[{i}]"
        d = getattr(a, "__dict__", None)
        if d is b:
            return ".__dict__"
        if type(a).__name__ in ("function", "cell", "method", "frame"):
            return f"({type(a).__name__})"
    except Exception:                                      # noqa: BLE001
        pass
    return ""


def _name(o):
    t = type(o)
    return f"{t.__module__}.{t.__qualname__}" if t.__module__ not in ("builtins",) else t.__qualname__


def _cycle_from(start, ids):
    """One reference path from ``start`` back to itself through objects in ``ids`` (breadth first), or None."""
    from collections import deque
    prev = {id(start): None}
    objs = {id(start): start}
    q = deque([start])
    while q:
        o = q.popleft()
        for r in gc.get_referents(o):
            if r is start:
                path = [r, o]
                k = id(o)
                while prev[k] is not None:
                    k = prev[k]
                    path.append(objs[k])
                path.reverse()
                return path
            if id(r) in ids and id(r) not in prev:
                prev[id(r)] = id(o)
                objs[id(r)] = r
                q.append(r)
    return None


def _cycles():
    import torch
    before = _tensor_mb()
    gc.set_debug(gc.DEBUG_SAVEALL)
    n = gc.collect()
    garbage = list(gc.garbage)
    gc.garbage.clear()
    gc.set_debug(0)
    ids = {id(o) for o in garbage}
    kinds, tb = {}, 0
    for o in garbage:
        k = _name(o)
        kinds[k] = kinds.get(k, 0) + 1
        if isinstance(o, torch.Tensor):
            try:
                tb += o.untyped_storage().nbytes() if o._base is None else 0
            except Exception:                              # noqa: BLE001
                pass
    found = {}
    for o in garbage:
        k = _name(o)
        if k in found or not any(x in k for x in ("Acq", "qLogNoisy", "qLogExpected", "ModelListGP", "SingleTaskGP",
                                                  "FullyBayesian", "BuildScatter", "DefaultPredictionStrategy",
                                                  "NetModel", "BOFN", "Posterior")):
            continue
        path = _cycle_from(o, ids)
        if path:
            found[k] = [f"{_name(a)}{_edge(a, b)}" for a, b in zip(path, path[1:])][:24]
        if len(found) >= 8:
            break
    del garbage
    after = _tensor_mb()
    top = sorted(kinds.items(), key=lambda kv: -kv[1])[:25]
    return dict(collected=n, tensor_MB_before=before[1], tensor_MB_after=after[1], garbage_tensor_MB=round(tb / 2 ** 20, 1),
                kinds=top, cycles=found)


# days on which a deeper census runs (slow: tens of seconds): Python objects by type, NumPy arrays held by them, tensors
# with an autograd graph and the bytes that graph saves, JAX's live arrays, the largest containers
DEEP_DAYS = {float(x) for x in os.environ.get("MEMDIAG_DEEP_DAYS", "").split(",") if x.strip()}


def _deep():
    import collections
    import numpy as np
    import torch
    objs = gc.get_objects()
    types = collections.Counter(type(o).__name__ for o in objs)
    arrs, nb_np, shapes = set(), 0, collections.Counter()
    graph_nodes, saved, n_grad = set(), {}, 0
    big = []
    for o in objs:
        if isinstance(o, (list, dict, tuple, set)) and len(o) > 20000:
            big.append((type(o).__name__, len(o), _name(o)))
        if isinstance(o, torch.Tensor) and o.grad_fn is not None:
            n_grad += 1
            st = [o.grad_fn]
            while st:
                f = st.pop()
                if f is None or id(f) in graph_nodes:
                    continue
                graph_nodes.add(id(f))
                for a in dir(f):
                    if a.startswith("_saved_"):
                        try:
                            v = getattr(f, a)
                        except Exception:                  # noqa: BLE001
                            continue
                        if isinstance(v, torch.Tensor):
                            try:
                                saved[v.untyped_storage().data_ptr()] = v.untyped_storage().nbytes()
                            except Exception:              # noqa: BLE001
                                pass
                st.extend(nf for nf, _ in getattr(f, "next_functions", ()))
        try:
            refs = gc.get_referents(o)
        except Exception:                                  # noqa: BLE001
            continue
        for r in refs:
            if type(r) is np.ndarray:
                b = r
                while isinstance(b.base, np.ndarray):
                    b = b.base
                if id(b) not in arrs:
                    arrs.add(id(b))
                    nb_np += b.nbytes
                    if b.nbytes > 1 << 20:
                        shapes[(str(b.dtype), tuple(b.shape))] += 1
    out = dict(objects=len(objs), top_types=types.most_common(30), numpy_MB=round(nb_np / 2 ** 20, 1),
               numpy_arrays=len(arrs), numpy_big=[[list(k), v] for k, v in shapes.most_common(15)],
               grad_tensors=n_grad, graph_nodes=len(graph_nodes), graph_saved_MB=round(sum(saved.values()) / 2 ** 20, 1),
               big_containers=sorted(big, key=lambda x: -x[1])[:10])
    # classes made at run time (a class statement inside a function: ``<locals>`` in its qualified name), by name and
    # module, and who holds the most common one (a chain of referrers)
    loc = collections.Counter(f"{getattr(o, '__module__', '?')}.{o.__qualname__}" for o in objs
                              if isinstance(o, type) and "<locals>" in getattr(o, "__qualname__", ""))
    out["local_classes"] = loc.most_common(20)
    fn = collections.Counter(f"{getattr(o, '__module__', '?')}.{o.__qualname__}" for o in objs
                             if type(o).__name__ == "function")
    out["functions_top"] = fn.most_common(20)
    if loc:
        top = loc.most_common(1)[0][0]
        t = next(o for o in objs if isinstance(o, type) and f"{getattr(o, '__module__', '?')}.{o.__qualname__}" == top)
        try:
            out["local_class_owner"] = _owner(t)
        except Exception as e:                             # noqa: BLE001
            out["local_class_owner"] = repr(e)
    if "jax" in sys.modules:
        try:
            la = sys.modules["jax"].live_arrays()
            out["jax_live"] = len(la)
            out["jax_live_MB"] = round(sum(int(a.nbytes) for a in la) / 2 ** 20, 1)
        except Exception as e:                             # noqa: BLE001
            out["jax_live"] = repr(e)
    del objs
    return out


def _counts(tw):
    out = {}
    for k, c in getattr(tw, "campaigns", {}).items():
        cn = getattr(c.policy, "counts", None)
        if isinstance(cn, dict):
            out[k] = {x: cn[x] for x in ("decisions", "fit", "cond") if x in cn}
    return out


_S = dict(g=None, vmax=0.0, t=None)


def _wrap():
    from twin import round6 as R6
    orig_run = R6.Twin6.run_async

    def run_async(self, *a, **kw):
        orig_stop = self._stop

        def stop(g):
            res = orig_stop(g) if orig_stop is not None else False    # pilot606's step first (its hooks, gc=1)
            s = _st()
            rec = dict(g=g, day=round(g / 24.0, 3), VmSize=s.get("VmSize"), VmRSS=s.get("VmRSS"),
                       hwm_hour=s.get("VmHWM"), VmPeak=s.get("VmPeak"), cpu_s=round(time.process_time(), 1))
            if not g % 24.0:
                if _libc is not None:
                    m = _libc.mallinfo2()
                    rec.update(heap_MB=round(m.arena / 2 ** 20, 1), heap_used_MB=round(m.uordblks / 2 ** 20, 1),
                               heap_free_MB=round(m.fordblks / 2 ** 20, 1), mmap_MB=round(m.hblkhd / 2 ** 20, 1),
                               mmap_n=int(m.hblks))
                if TENSORS:
                    rec["tensors"], rec["tensor_MB"] = _tensor_mb()
                if round(g / 24.0, 3) in DUMP_DAYS:
                    rec["dump"] = _dump()
                if round(g / 24.0, 3) in CYCLE_DAYS:
                    rec["cycles"] = _cycles()
                if round(g / 24.0, 3) in DEEP_DAYS:
                    rec["deep"] = _deep()
                rec["counts"] = _counts(self)
                try:
                    import importlib
                    P = sys.modules.get("__main__")
                    if hasattr(P, "_max_rows"):
                        rec["max_rows"] = P._max_rows(self)
                except Exception:                          # noqa: BLE001
                    pass
            if GC_EVERY_STEP:
                rec["gc"] = gc.collect()
            with REC.open("a") as fh:
                fh.write(json.dumps(rec, default=str) + "\n")
            _reset_hwm()
            return res

        self._stop = stop
        try:
            return orig_run(self, *a, **kw)
        finally:
            self._stop = orig_stop

    R6.Twin6.run_async = run_async


_wrap()
sys.argv = [str(PILOT606)] + argv
_reset_hwm()
runpy.run_path(str(PILOT606), run_name="__main__")
