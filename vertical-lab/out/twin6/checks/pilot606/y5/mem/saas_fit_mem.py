"""Peak memory of one SAAS NUTS refit (bo7.Fit kind='saas', BoTorch's defaults) on a saved saasbo7 state's rows.
    python saas_fit_mem.py STATE OUT.json [quantities=log_por] [rows=N]
Samples /proc/self/status every 20 ms in a thread (resident set), and reads VmPeak and VmHWM after each fit."""
import json, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "out/twin6/checks/pilot606/stage0/slow"))
a = [x for x in sys.argv[1:] if "=" not in x]
kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x)
STATE, OUT = Path(a[0]), Path(a[1])
import common606s as CS
pin = CS.setup(str(OUT.parent / "acqlog_saasfit"))
import numpy as np, torch
from twin import ckpt6
from twin.opt import bo7

def status():
    v = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        k = line.split(":")[0]
        if k in ("VmSize", "VmPeak", "VmRSS", "VmHWM"):
            v[k] = round(float(line.split()[1]) / 1024.0, 1)
    return v

stop = [False]; peak = [0.0]
def watch():
    while not stop[0]:
        peak[0] = max(peak[0], status()["VmRSS"]); time.sleep(0.02)

st = ckpt6.load(str(STATE))
if "globals" in st:
    ckpt6.set_globals_state(st["globals"])
tw = st["tw"]
pol = tw.campaigns["flaime_al"].policy
pol = getattr(pol, "inner", pol)
R = dict(state=STATE.name, pin=pin, fits={}, before=None)
import gc; gc.collect()
R["before"] = status()
Path("/proc/self/clear_refs").write_text("5")
th = threading.Thread(target=watch, daemon=True); th.start()
for k in kv.get("quantities", "log_por").split(","):
    f0 = pol.fits[k]
    X, Y = f0.X, f0.Y
    n = int(kv.get("rows", len(X)))
    X, Y = X[:n], Y[:n]
    f = bo7.Fit(k, "saas", f0.growth, f0.n_min, seed=f0.seed)
    peak[0] = 0.0
    Path("/proc/self/clear_refs").write_text("5")
    s0 = status(); c0 = time.process_time(); w0 = time.time()
    f.update(X, Y)
    s1 = status()
    R["fits"][k] = dict(rows=int(len(X)), cpu_s=round(time.process_time() - c0, 1), wall_s=round(time.time() - w0, 1),
                        before=s0, after=s1, rss_peak_sampled=peak[0], hwm=s1["VmHWM"], vmpeak=s1["VmPeak"])
    print(k, R["fits"][k], flush=True)
    del f; gc.collect()
    OUT.write_text(json.dumps(R, indent=1))
stop[0] = True
