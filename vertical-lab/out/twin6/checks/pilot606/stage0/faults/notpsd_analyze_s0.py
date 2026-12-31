"""Fault 3 (PR 606, 2026-12-31): what made ``bofn7``'s baseline covariance fail ``psd_safe_cholesky``. Reads a
``fail_N.pt`` that ``diag_notpsd_s0.py`` kept (the failing node's fitted part, its inputs and the covariance) and
rebuilds that covariance four ways, to see which step loses positive definiteness:

* as ``bofn7`` builds it: squared distances by the expansion |a|^2 + |b|^2 - 2 a.b, and k(Z,X) Kinv k(X,Z) with the
  explicit inverse;
* the distances exact (differences first, ``torch.cdist`` without the matrix-product shortcut);
* the distances centered on the inputs' mean first, as GPyTorch's ``sq_dist`` does;
* the posterior from the training factor, kZZ - V^T V with V = L^-1 k(X,Z) (GPyTorch's form), with each distance rule.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/notpsd_analyze_s0.py FAIL.pt [OUT.json]

Everything is simulated."""
import json
import sys

import torch


def sq_expand(A, B):
    d2 = (A * A).sum(-1).unsqueeze(-1) + (B * B).sum(-1).unsqueeze(-2) - 2.0 * A @ B.transpose(-1, -2)
    return d2.clamp_min(0.0)


def sq_exact(A, B):
    return torch.cdist(A, B, compute_mode="donot_use_mm_for_euclid_dist") ** 2


def sq_centered(A, B):
    m = A.mean(-2, keepdim=True)
    return sq_expand(A - m, B - m)


def cov_of(Z, Xs, Kinv, L, sq, stable):
    kZZ = (-0.5 * sq(Z, Z)).exp()
    kZX = (-0.5 * sq(Z, Xs)).exp()
    if stable:
        V = torch.linalg.solve_triangular(L, kZX.transpose(-1, -2), upper=False)
        return kZZ - V.transpose(-1, -2) @ V
    return kZZ - (kZX @ Kinv) @ kZX.transpose(-1, -2)


def main(argv):
    rec = torch.load(argv[0], weights_only=False)
    out = dict(node=rec.get("node"), parents=rec.get("parents"), where=rec.get("where"), call=rec.get("call"),
               shape=list(rec["C"].shape))
    C = rec["C"]
    ev = torch.linalg.eigvalsh(C)
    mins = ev[..., 0].reshape(-1)
    out["min_eig_worst"] = float(mins.min())
    out["members_below_minus_1e6"] = int((mins < -1e-6).sum())
    out["members"] = int(mins.numel())
    b = int(mins.argmin())
    part = rec.get("part") or {}
    Z = rec.get("ZBs")
    if Z is None or not part:
        print(json.dumps(out, indent=1))
        return
    Zb = Z if Z.dim() == 2 else Z.reshape(-1, Z.shape[-2], Z.shape[-1])[b]
    Cb = C if C.dim() == 2 else C.reshape(-1, C.shape[-2], C.shape[-1])[b]
    Xs, Kinv = part["Xs"], part["Kinv"]
    noise = part.get("_noise")
    n = Xs.shape[0]
    if noise is not None and noise.numel() == n:
        K = (-0.5 * sq_expand(Xs, Xs)).exp() + torch.diag(noise.to(Xs.dtype))
    elif noise is not None:
        K = (-0.5 * sq_expand(Xs, Xs)).exp() + noise[0] * torch.eye(n, dtype=Xs.dtype)
    else:
        K = torch.linalg.inv(Kinv)
    L = torch.linalg.cholesky(K + 1e-12 * torch.eye(n, dtype=K.dtype))
    out.update(worst_member=b, n_train=n, d=int(Xs.shape[-1]), noise=None if noise is None else
               [float(noise.min()), float(noise.max())], lengthscale=[float(x) for x in part["ls"]],
               z_abs_max=float(Zb.abs().max()), z_abs_max_by_dim=[float(x) for x in Zb.abs().max(0).values],
               xs_abs_max=float(Xs.abs().max()), xs_range_by_dim=[float(x) for x in (Xs.max(0).values -
                                                                                     Xs.min(0).values)],
               k_cond=float(torch.linalg.cond(K)))
    D = sq_exact(Zb, Zb) + torch.diag(torch.full((Zb.shape[0],), float("inf"), dtype=Zb.dtype))
    out["closest_pair_sq"] = float(D.min())
    out["pairs_closer_than_1e-6"] = int(((D < 1e-6).sum() // 2))
    rebuilt = cov_of(Zb, Xs, Kinv, L, sq_expand, False)
    out["rebuilt_max_abs_diff"] = float((rebuilt - Cb).abs().max())
    for name, sq in (("expand", sq_expand), ("exact", sq_exact), ("centered", sq_centered)):
        for stable in (False, True):
            c = cov_of(Zb, Xs, Kinv, L, sq, stable)
            c = 0.5 * (c + c.transpose(-1, -2))
            out[f"min_eig_{name}_{'stable' if stable else 'kinv'}"] = float(torch.linalg.eigvalsh(c)[0])
    # the same for every failing member, the two extremes of the rules
    if C.dim() > 2:
        Zall = Z.reshape(-1, Z.shape[-2], Z.shape[-1])
        bad = [int(i) for i in torch.nonzero(mins < -1e-6).reshape(-1)]
        fixed = []
        for i in bad:
            c = cov_of(Zall[i], Xs, Kinv, L, sq_exact, True)
            fixed.append(float(torch.linalg.eigvalsh(0.5 * (c + c.transpose(-1, -2)))[0]))
        out["failing_members_min_eig_exact_stable"] = [min(fixed), max(fixed)] if fixed else None
    print(json.dumps(out, indent=1))
    if len(argv) > 1:
        with open(argv[1], "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
