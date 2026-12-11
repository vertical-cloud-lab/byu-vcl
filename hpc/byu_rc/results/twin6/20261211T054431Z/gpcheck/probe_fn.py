"""Per-function sha256 of gpcheck6's numpy_math probe, and which libm/libc the process mapped."""
import hashlib, json, os, sys
os.environ.setdefault("TWIN_PIN", "portable")
sys.path.insert(0, os.getcwd())
try:
    import twin.repro  # noqa: F401  the pin, as the twin applies it on import
except Exception as e:
    print("no twin.repro:", e)
import numpy as np
rng = np.random.default_rng(20261127)
N = 200_000
x = rng.normal(0, 2.0, N); p = np.abs(x) + 1e-3; u = rng.uniform(-1, 1, N); y = rng.uniform(0.1, 3.0, N)
out = {}
G = hashlib.sha256()
def h(name, a):
    a = np.ascontiguousarray(np.asarray(a, dtype="<f8")); out[name] = hashlib.sha256(a.tobytes()).hexdigest()[:10]; G.update(name.encode() + a.tobytes())
for name, f, a in [("exp", np.exp, x), ("expm1", np.expm1, x), ("exp2", np.exp2, x), ("log", np.log, p),
                   ("log2", np.log2, p), ("log10", np.log10, p), ("log1p", np.log1p, p), ("sqrt", np.sqrt, p),
                   ("cbrt", np.cbrt, x), ("sin", np.sin, x), ("cos", np.cos, x), ("tan", np.tan, x),
                   ("arcsin", np.arcsin, u), ("arccos", np.arccos, u), ("arctan", np.arctan, x),
                   ("sinh", np.sinh, x), ("cosh", np.cosh, x), ("tanh", np.tanh, x), ("arcsinh", np.arcsinh, x),
                   ("arctanh", np.arctanh, u * 0.999), ("square", np.square, x), ("reciprocal", np.reciprocal, p)]:
    h(name, f(a))
h("power", np.power(p, y)); h("power10", 10.0 ** x); h("arctan2", np.arctan2(x, y)); h("hypot", np.hypot(x, y))
h("scalar_exp", [float(np.exp(v)) for v in x[:2000]]); h("scalar_log", [float(np.log(v)) for v in p[:2000]])
libs = sorted({l.split()[-1] for l in open("/proc/self/maps") if (".so" in l and any(k in l for k in ("libm", "libc.so", "libc-", "libmvec", "ld-linux")))})
info = dict(numpy=np.__version__, numpy_file=os.path.dirname(np.__file__).replace(os.environ.get("HOME", "~"), "~"),
            python=sys.version.split()[0], executable=sys.executable.replace(os.environ.get("HOME", "~"), "~"),
            libs=[l.replace(os.environ.get("HOME", "~"), "~") for l in libs], simd=np.lib._utils_impl if False else None)
try:
    from numpy._core._multiarray_umath import __cpu_features__ as cf, __cpu_dispatch__ as cd  # noqa
    info["dispatch"] = list(cd)
except Exception:
    pass
from numpy._core._multiarray_umath import __cpu_features__ as cf
info["v4_on"] = cf.get("X86_V4"); info["group"] = G.hexdigest()[:12]; info["npy_disable"] = os.environ.get("NPY_DISABLE_CPU_FEATURES")
print(json.dumps(dict(fn=out, info=info)))
