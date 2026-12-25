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


def snapshot(day):
    n_t = b_t = 0
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor):
                n_t += 1
                if not o.is_sparse:
                    b_t += o.element_size() * o.nelement()
        except Exception:                                # noqa: BLE001
            pass
    rec = dict(day=day, t=round(time.time(), 1), tensors=n_t, tensor_MB=round(b_t / 2 ** 20, 1),
               gc_objects=len(gc.get_objects()), **_status())
    if _libc is not None:
        m = _libc.mallinfo2()
        rec.update(heap_MB=round(m.arena / 2 ** 20, 1), heap_used_MB=round(m.uordblks / 2 ** 20, 1),
                   heap_free_MB=round(m.fordblks / 2 ** 20, 1), mmap_MB=round(m.hblkhd / 2 ** 20, 1))
    with HEAP.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")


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
sys.argv = ["run606.py", LAB, POLICY, str(SEED), str(DAYS), str(OUT)]
runpy.run_path(str(Path(__file__).resolve().parents[1] / "run606.py"), run_name="__main__")
