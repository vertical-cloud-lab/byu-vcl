"""A short PyTorch CUDA check for an ORC GPU node: the device, a float64 matrix product on the GPU against the CPU's,
and a float32 throughput figure. Writes a JSON record to the path given (default torch.json) and exits 1 if CUDA is
unavailable or the product disagrees.

    python torch_check.py OUT.json
"""
import json
import sys
import time

import torch

out = sys.argv[1] if len(sys.argv) > 1 else "torch.json"
rec = dict(torch=torch.__version__, cuda_build=torch.version.cuda, available=torch.cuda.is_available())
ok = False
try:
    if not rec["available"]:
        rec["error"] = "torch.cuda.is_available() is False (no GPU, or a driver older than this CUDA build)"
    else:
        dev = torch.device("cuda")
        rec["device"] = torch.cuda.get_device_name(0)
        rec["capability"] = "%d.%d" % torch.cuda.get_device_capability(0)
        rec["count"] = torch.cuda.device_count()
        g = torch.Generator().manual_seed(0)
        a = torch.randn(2048, 2048, generator=g, dtype=torch.float64)
        b = torch.randn(2048, 2048, generator=g, dtype=torch.float64)
        ref = a @ b
        c = (a.to(dev) @ b.to(dev)).cpu()
        rec["max_rel_err"] = float((c - ref).abs().max() / ref.abs().max())
        x = torch.randn(8192, 8192, device=dev)
        x @ x                                           # warm-up
        torch.cuda.synchronize()
        t = time.time()
        for _ in range(10):
            x @ x
        torch.cuda.synchronize()
        rec["fp32_tflops"] = round(10 * 2 * 8192**3 / (time.time() - t) / 1e12, 1)
        rec["memory_gb"] = round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1)
        ok = rec["max_rel_err"] < 1e-9
except Exception as exc:
    rec["error"] = f"{type(exc).__name__}: {exc}"
rec["ok"] = ok
with open(out, "w") as f:
    f.write(json.dumps(rec, indent=1) + "\n")
print(json.dumps(rec))
sys.exit(0 if ok else 1)
