"""A GP-like load for measuring how much sharing the runner slows a fit: one thread, Cholesky factors and solves of a
2,000-row kernel matrix in a loop, for SECONDS. Usage: busy.py SECONDS"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
import torch
torch.set_num_threads(1)
torch.manual_seed(0)
X = torch.randn(2000, 24, dtype=torch.float64)
K = torch.exp(-torch.cdist(X, X) ** 2 / 48.0) + 1e-2 * torch.eye(2000, dtype=torch.float64)
y = torch.randn(2000, 1, dtype=torch.float64)
t_end = time.time() + float(sys.argv[1])
k = 0
while time.time() < t_end:
    L = torch.linalg.cholesky(K)
    torch.cholesky_solve(y, L)
    k += 1
print("busy iterations", k)
