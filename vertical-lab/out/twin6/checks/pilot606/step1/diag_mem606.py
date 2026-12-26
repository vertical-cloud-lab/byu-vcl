"""PR 606, step 1, a third diagnostic: the automated lab's ``bofn7`` seed 0 died at day 329, when its address space
reached the 3.5 GB cap. From day 315 its resident memory had grown by 60-230 MB per decision and never came back down,
while one decision rebuilt from its log needs 0.8 GB and repeating it leaks nothing (``mem_probe606.py``). This
replays the same run (deterministic: same arguments and environment) and records, at every simulated day and without
drawing a random number:

* the live torch tensors (count and bytes), the Python objects ``gc`` tracks, and glibc's own accounting
  (``mallinfo2``: heap in use, heap free but kept, mmapped), so that growth from objects kept alive shows apart from
  a heap that grows with free holes in it;
* VmRSS, VmSize and VmPeak.

Run it with the environment under test (e.g. ``MALLOC_MMAP_THRESHOLD_=131072``, which turns off glibc's dynamic mmap
threshold so that large blocks are always mmapped and given back when freed). Writes ``NAME.heap.jsonl``. Everything
is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/step1/diag_mem606.py LAB POLICY SEED DAYS OUT_DIR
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
import torch                                             # noqa: E402

from twin import round6 as R6                            # noqa: E402

LAB, POLICY, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5])
NAME = f"{LAB}_{POLICY}_s{SEED}"
HEAP = OUT / f"{NAME}.heap.jsonl"


class _MI(ctypes.Structure):
    _fields_ = [(n, ctypes.c_size_t) for n in ("arena", "ordblks", "smblks", "hblks", "hblkhd", "usmblks", "fsmblks",
                                               "uordblks", "fordblks", "keepcost")]


try:
    _libc = ctypes.CDLL("libc.so.6")
    _libc.mallinfo2.restype = _MI
except (OSError, AttributeError):
    _libc = None


def _status():
    out = {}
    for line in open("/proc/self/status"):
        k = line.split(":")[0]
        if k in ("VmPeak", "VmSize", "VmHWM", "VmRSS"):
            out[k + "_MB"] = round(int(line.split()[1]) / 1024.0, 1)
    return out


GRAPH_DAYS = {float(x) for x in os.environ.get("DIAG_GRAPH_DAYS", "").split(",") if x}


def _graph_nodes(fn, cap=200000):
    """Autograd nodes reachable from ``fn`` (a tensor's ``grad_fn``), up to ``cap``."""
    seen, stack = set(), [fn]
    while stack and len(seen) < cap:
        f = stack.pop()
        if f is None or id(f) in seen:
            continue
        seen.add(id(f))
        stack.extend(g for g, _ in getattr(f, "next_functions", ()) if g is not None)
    return len(seen)


TM = [float(x) for x in os.environ.get("DIAG_TM", "").split(",") if x]     # tracemalloc from day TM[0] to TM[1]


def _tm(day, rec):
    """Allocations Python and numpy made from day TM[0] that are still alive at day TM[1], by where they were made."""
    import tracemalloc
    if day == TM[0]:
        tracemalloc.start(25)
    elif day == TM[1] and tracemalloc.is_tracing():
        snap = tracemalloc.take_snapshot()
        tot = sum(st.size for st in snap.statistics("filename"))
        rec["tm_total_MB"] = round(tot / 2 ** 20, 1)
        rec["tm_top"] = [dict(MB=round(st.size / 2 ** 20, 2), n=st.count,
                              where=[f"{f.filename.split('site-packages/')[-1].split('vertical-lab/')[-1]}:{f.lineno}"
                                     for f in list(st.traceback)[-10:]])
                         for st in snap.statistics("traceback")[:15]]
        tracemalloc.stop()


def snapshot(day):
    n_t = b_t = n_g = 0
    graphs = []
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor):
                n_t += 1
                if not o.is_sparse:
                    b_t += o.element_size() * o.nelement()
                if o.grad_fn is not None:
                    n_g += 1
                    if day in GRAPH_DAYS:
                        graphs.append(o)
        except Exception:                                # noqa: BLE001
            pass
    rec = dict(day=day, t=round(time.time(), 1), tensors=n_t, tensor_MB=round(b_t / 2 ** 20, 1), graph_tensors=n_g,
               gc_objects=len(gc.get_objects()), **_status())
    if TM:
        _tm(day, rec)
    if graphs:                                          # the live tensors that keep an autograd graph, and who holds them
        out = []
        for o in sorted(graphs, key=lambda t: -_graph_nodes(t.grad_fn))[:8]:
            out.append(dict(shape=list(o.shape), grad_fn=type(o.grad_fn).__name__, nodes=_graph_nodes(o.grad_fn),
                            held_by=_owner(o)[:8]))
        rec["graphs"] = out
    if b_t > DUMP_MB * 2 ** 20 and not DUMPED:
        DUMPED.append(day)
        rec["dump"] = dump()
    if _libc is not None:
        m = _libc.mallinfo2()
        rec.update(heap_MB=round(m.arena / 2 ** 20, 1), heap_used_MB=round(m.uordblks / 2 ** 20, 1),
                   heap_free_MB=round(m.fordblks / 2 ** 20, 1), mmap_MB=round(m.hblkhd / 2 ** 20, 1))
    with HEAP.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


DUMP_MB = float(os.environ.get("DIAG_DUMP_MB", "300"))
DUMPED = []


def _owner(o, depth=0, seen=None):
    """Who holds a tensor: the chain of referrers (type, and the attribute or key it sits under), up to 6 levels."""
    seen = seen if seen is not None else set()
    out = []
    for r in gc.get_referrers(o):
        if id(r) in seen or r is seen or isinstance(r, type(sys._getframe())):
            continue
        seen.add(id(r))
        name = type(r).__name__
        where = None
        if isinstance(r, dict):
            for k, v in r.items():
                if v is o:
                    where = str(k)[:40]
                    break
        elif isinstance(r, (list, tuple)):
            where = f"[{len(r)}]"
        out.append(f"{name}:{where}" if where else name)
        if depth < 5 and len(out) <= 3 and not isinstance(r, (list,)) or (isinstance(r, list) and len(r) < 50):
            if depth < 5:
                sub = _owner(r, depth + 1, seen)
                if sub:
                    out.append("<" + " | ".join(sub[:3]) + ">")
        if len(out) > 6:
            break
    return out


def dump():
    """The live tensors grouped by shape (count, MB), and for the five largest groups the referrer chain of one."""
    groups = {}
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor) and not o.is_sparse:
                k = (tuple(o.shape), str(o.dtype))
                g = groups.setdefault(k, [0, 0, None])
                g[0] += 1
                g[1] += o.element_size() * o.nelement()
                if g[2] is None:
                    g[2] = o
        except Exception:                                # noqa: BLE001
            pass
    top = sorted(groups.items(), key=lambda kv: -kv[1][1])[:12]
    out = []
    for i, (k, (n, b, ex)) in enumerate(top):
        e = dict(shape=list(k[0]), dtype=k[1], n=n, MB=round(b / 2 ** 20, 1))
        if i < 5:
            try:
                e["held_by"] = _owner(ex)[:8]
            except Exception as err:                     # noqa: BLE001
                e["held_by"] = [f"error {err!r}"[:100]]
        out.append(e)
    return out


_run_async = R6.Twin6.run_async


def run_async(self, *aa, **kw):
    orig = self._stop

    def stop(g):
        if g % 24.0 == 0.0:
            snapshot(g / 24.0)
        return orig(g)

    self._stop = stop
    try:
        return _run_async(self, *aa, **kw)
    finally:
        self._stop = orig


R6.Twin6.run_async = run_async
(OUT / f"{NAME}.malloc_env.json").write_text(json.dumps({k: v for k, v in os.environ.items() if k.startswith("MALLOC")}))
# DIAG_SCRIPT=pilot606 replays the pilot's own job script (its switches, gpbo7_cal's fully Bayesian porosity model)
SCRIPT = os.environ.get("DIAG_SCRIPT", "run606") + ".py"
sys.argv = [SCRIPT, LAB, POLICY, str(SEED), str(DAYS), str(OUT)] + (["hours=50"] if SCRIPT == "pilot606.py" else [])
runpy.run_path(str(Path(__file__).resolve().parents[1] / SCRIPT), run_name="__main__")
