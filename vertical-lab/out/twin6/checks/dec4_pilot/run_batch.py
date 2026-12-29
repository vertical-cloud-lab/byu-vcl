"""Run pilot configs in a pool. args: OUT WORKERS spec... where spec = lab:stock:policy:seed:days:scale:dec4"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
out, workers, specs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
env = {"TWIN_PIN": "portable", "PYTHONHASHSEED": "0", "PATH": "/usr/bin:/bin", "HOME": __import__("os").environ.get("HOME", "/tmp")}
def one(spec):
    a = spec.split(":")
    p = subprocess.run([sys.executable, str(__import__("pathlib").Path(__file__).with_name("run_one.py")), out] + a, env=env, capture_output=True, text=True)
    print(spec, "ok" if p.returncode == 0 else "ERR " + p.stderr[-600:], flush=True)
with ThreadPoolExecutor(workers) as ex:
    list(ex.map(one, specs))
