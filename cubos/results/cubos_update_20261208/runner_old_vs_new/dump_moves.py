"""Dump every commanded InstrumentedGantry.move during a mock run, as JSON lines."""
import json, sys
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/cubos/tools")
import passive_shadow
events = passive_shadow.record_moves(sys.argv[1], sys.argv[2], sys.argv[3])
for e in events:
    print(json.dumps(e, sort_keys=True, default=str))
