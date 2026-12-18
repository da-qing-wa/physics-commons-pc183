#!/usr/bin/env python3
"""Independent float cross-check of the PC-183 fits with numpy.linalg.lstsq.

Fits y = (g2(2L)-g2(L))/ln4 directly (no ln4 factoring) with weights 1/v_N,
v_N = (sigma_L^2 + sigma_2L^2)/ln4^2; standard error from inv(A^T W A)[0,0].
Usage: python3 crosscheck_numpy.py DATASET_JSON
"""
import json
import sys

import numpy as np

data = json.load(open(sys.argv[1]))
ln4 = np.log(4.0)
N = np.array([e["L_over_a"] for e in data["ensembles"]])
x = 1.0 / N.astype(float) ** 2
y = np.array([float(e["g2_2L"]) - float(e["g2_L"]) for e in data["ensembles"]]) / ln4
v = np.array([float(e["error_L"]) ** 2 + float(e["error_2L"]) ** 2 for e in data["ensembles"]]) / ln4**2


def fit(mask, deg):
    A = np.vander(x[mask], deg + 1, increasing=True)
    w = 1.0 / np.sqrt(v[mask])
    coef, *_ = np.linalg.lstsq(A * w[:, None], y[mask] * w, rcond=None)
    cov = np.linalg.inv(A.T @ (A / v[mask][:, None]))
    chi2 = float(np.sum((y[mask] - A @ coef) ** 2 / v[mask]))
    dof = mask.sum() - (deg + 1)
    return coef[0], np.sqrt(cov[0, 0]), (chi2 / dof if dof else float("nan"))


allm = np.ones(len(N), bool)
b_lin, se_lin, c2_lin = fit(allm, 1)
print(f"linear_all     b0={b_lin:.9f} se={se_lin:.9f} chi2/dof={c2_lin:.9f}")
b, se, c2 = fit(allm, 2)
print(f"quadratic_all  b0={b:.9f} se={se:.9f} chi2/dof={c2:.9f} sqrt(chi2/dof)={np.sqrt(c2):.6f}"
      "   (Chiu Table III: 0.171(80), 0.773)")
for i, n in enumerate(N):
    m = allm.copy()
    m[i] = False
    b, se, c2 = fit(m, 1)
    # The covariance with the full linear intercept equals the full intercept variance.
    z = (b - b_lin) / np.sqrt(se**2 - se_lin**2)
    # Compare total chi-squares (two degrees of freedom before deletion, one after).
    np.testing.assert_allclose(z**2, 2 * c2_lin - c2, rtol=1e-9)
    note = f" sqrt(chi2/dof)={np.sqrt(c2):.6f}   (Chiu Table III: 0.239(47), 0.285)" if n == 8 else ""
    print(f"omit {n:2d}        b0={b:.9f} se={se:.9f} shift={b - b_lin:+.9f} shift/SE_shift={z:+.3f}"
          f" chi2/dof={c2:.9f}{note}")
