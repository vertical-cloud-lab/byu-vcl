"""Mock-run a protocol and print every public instrument method call (JSON lines)."""
import inspect, json, sys
import cubos.instruments.base_instrument as bi
calls = []
def wrap(cls, name, fn):
    def traced(self, *a, **k):
        calls.append({"cls": cls.__name__, "method": name, "args": [repr(x) for x in a],
                      "kwargs": {kk: repr(v) for kk, v in sorted(k.items())}})
        return fn(self, *a, **k)
    traced.__wrapped__ = fn
    return traced
def all_subclasses(c):
    for s in c.__subclasses__():
        yield s; yield from all_subclasses(s)
import cubos.instruments.registry  # noqa: F401  (imports vendor modules lazily below)
import importlib, pkgutil, cubos.instruments as ci
for m in pkgutil.walk_packages(ci.__path__, "cubos.instruments."):
    try: importlib.import_module(m.name)
    except Exception: pass
SKIP = {"connect", "disconnect", "health_check", "get_status", "status"}
for cls in set(all_subclasses(bi.BaseInstrument)):
    for name, fn in list(vars(cls).items()):
        if name.startswith("_") or name in SKIP or not inspect.isfunction(fn):
            continue
        setattr(cls, name, wrap(cls, name, fn))
from cubos.tools import run_protocol
try:
    rc = run_protocol.main(["--mock", "--database", sys.argv[4], sys.argv[1], sys.argv[2], sys.argv[3]])
except SystemExit as exc:
    rc = exc.code
for c in calls:
    print(json.dumps(c, sort_keys=True))
print(json.dumps({"exit": rc}), file=sys.stderr)
