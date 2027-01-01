"""Peak memory of the four aluminum SAAS NUTS refits of one planner step, back to back, with no collection between
them (the campaign collects after the step: pilot606 gc=1), each new fit replacing the old in the policy's list.
    python saas_refit4.py STATE OUT.json
Samples /proc/self/status every 20 ms in a thread (resident set); VmPeak and VmHWM after each fit, then after one
collection and jax.clear_caches (what gc=1 does after the step)."""
import json, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "out/twin6/checks/pilot606/stage0/slow"))
STATE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
import common606s as CS
pin = CS.setup(str(OUT.parent / "acqlog_refit4"))
import gc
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
gc.collect()
R = dict(state=STATE.name, pin=pin, before=status(), fits={})
th = threading.Thread(target=watch, daemon=True); th.start()
c00 = time.process_time()
for k in ("ys", "log_el", "log_por", "log_crack"):
    f0 = pol.fits[k]
    f = bo7.Fit(k, "saas", f0.growth, f0.n_min, seed=f0.seed)
    c0 = time.process_time(); w0 = time.time()
    f.update(f0.X, f0.Y)
    pol.fits[k] = f                      # the old fit's model is now cyclic garbage, as in the campaign
    s1 = status()
    R["fits"][k] = dict(rows=int(len(f0.X)), cpu_s=round(time.process_time() - c0, 1),
                        wall_s=round(time.time() - w0, 1), after=s1, rss_peak_so_far=peak[0])
    del f0, f
    print(k, R["fits"][k], flush=True)
    OUT.write_text(json.dumps(R, indent=1))
R["step_cpu_s"] = round(time.process_time() - c00, 1)
R["rss_peak_step"] = peak[0]
R["after_step"] = status()
gc.collect()
try:
    import jax
    jax.clear_caches()
except Exception as e:                   # noqa: BLE001
    R["clear_caches_error"] = repr(e)
gc.collect()
time.sleep(0.5)
R["after_collect"] = status()
stop[0] = True
print("step", R["step_cpu_s"], R["rss_peak_step"], R["after_step"], R["after_collect"], flush=True)
OUT.write_text(json.dumps(R, indent=1))
