#!/usr/bin/env python3
"""PC-183: weighted step-scaling fits and one-pair deletion sensitivity.

Exact rational arithmetic for Chiu's frozen Table II rows (arXiv:1811.01729,
N_f=10, c=0.3, s=2, g_c^2=7.16(2)), written from task.md (not from check.py).

Because y_N = d_N / ln4 and v_N = s_N^2 / ln4^2 (d_N = g2(2L) - g2(L),
s_N^2 = sigma_L^2 + sigma_2L^2), the weighted fit of y equals the weighted fit
of d divided by ln4: intercept = B0/ln4 and its standard error = S0/ln4 with
B0, S0^2 rational. ln4 is enclosed rigorously, so the rounding to 0.001 is
certified, including the distance to the nearest rounding tie.

Usage: python3 solve_pc183.py DATASET_JSON OUT_FITS_JSON
"""
import json
import sys
from decimal import Decimal, getcontext
from fractions import Fraction

getcontext().prec = 60


def ln4_enclosure(terms=40):
    # ln 4 = 2 ln 2 = 4 artanh(1/3) = 4 sum_j 3^-(2j+1)/(2j+1); tail < next term * 9/8
    lo = sum(Fraction(4, (2 * j + 1) * 3 ** (2 * j + 1)) for j in range(terms))
    tail = Fraction(4, (2 * terms + 1) * 3 ** (2 * terms + 1)) * Fraction(9, 8)
    return lo, lo + tail


def det(m):
    """Exact determinant by fraction-preserving Gaussian elimination."""
    m = [row[:] for row in m]
    n, d = len(m), Fraction(1)
    for i in range(n):
        p = next(r for r in range(i, n) if m[r][i] != 0)
        if p != i:
            m[i], m[p] = m[p], m[i]
            d = -d
        d *= m[i][i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    return d


def wls_intercept(rows, degree):
    """Return (B0, S0^2) for the weighted fit of d on x^0..x^degree (Cramer's rule).

    rows: list of (x, d, s2). Weight = 1/s2. Normal matrix M = A^T W A.
    B0 = det(M with column 0 replaced by A^T W d)/det(M);  [M^-1]_00 = minor_00/det(M).
    """
    k = degree + 1
    if len(rows) < k:
        raise ValueError("underdetermined fit")
    M = [[sum(x ** (i + j) / s2 for x, _, s2 in rows) for j in range(k)] for i in range(k)]
    r = [sum(x ** i * d / s2 for x, d, s2 in rows) for i in range(k)]
    D = det(M)
    M0 = [[r[i]] + M[i][1:] for i in range(k)]
    B0 = det(M0) / D
    minor = [row[1:] for row in M[1:]]
    var00 = (det(minor) if minor else Fraction(1)) / D
    return B0, var00


def certified_round(num, ln4, sqrt=False):
    """Round num/ln4 (or sqrt(num)/ln4) to the nearest 0.001, certifying no tie.

    Returns (milli, value_lo, value_hi, margin) where margin is the smallest
    distance (in units of 0.001) from the enclosure to a rounding boundary.
    """
    lo4, hi4 = ln4
    if sqrt:
        # enclose sqrt(num) with Decimal at 60 digits, widened by one ulp each way
        s = Decimal(num.numerator) / Decimal(num.denominator)
        s = s.sqrt()
        eps = Decimal(10) ** -55
        a = Fraction(s - eps)
        b = Fraction(s + eps)
        assert a * a <= num <= b * b
        cands = [a / hi4, b / lo4]
    else:
        cands = sorted([num / lo4, num / hi4])
    vlo, vhi = min(cands), max(cands)
    m_lo, m_hi = vlo * 1000, vhi * 1000
    milli = round(m_lo)  # nearest integer
    # certify both ends fall strictly inside (milli-1/2, milli+1/2)
    half = Fraction(1, 2)
    if not (milli - half < m_lo and m_hi < milli + half):
        raise ValueError(f"rounding not certified for {float(m_lo)}")
    margin = min(m_lo - (milli - half), (milli + half) - m_hi)
    return milli, vlo, vhi, margin


def main(dataset_path, out_path):
    data = json.load(open(dataset_path))
    rows = {}
    for e in data["ensembles"]:
        N = e["L_over_a"]
        x = Fraction(1, N * N)
        d = Fraction(e["g2_2L"]) - Fraction(e["g2_L"])
        s2 = Fraction(e["error_L"]) ** 2 + Fraction(e["error_2L"]) ** 2
        rows[N] = (x, d, s2)
    ln4 = ln4_enclosure()
    print("ln4 enclosure width:", float(ln4[1] - ln4[0]))
    print("rows (N, x, d, s2):")
    for N, (x, d, s2) in rows.items():
        print(f"  N={N:2d} x={x} d={d} s2={s2}")

    report, details = {}, {}

    def fit(subset, degree, label):
        B0, V0 = wls_intercept([rows[N] for N in subset], degree)
        c, clo, _, cm = certified_round(B0, ln4)
        e, elo, _, em = certified_round(V0, ln4, sqrt=True)
        print(f"{label:28s} N={subset} deg={degree}: b0 = {float(clo):.9f}  se = {float(elo):.9f}"
              f"  -> ({c}, {e}) milli; tie margins {float(cm):.4f}, {float(em):.4f}")
        details[label] = dict(B0=B0, V0=V0, b0=float(clo), se=float(elo),
                              margin_b0=float(cm), margin_se=float(em))
        return B0, c, e

    allN = sorted(rows)
    B_lin, c, e = fit(allN, 1, "linear_all")
    report["linear_all"] = {"intercept_milli": c, "stat_error_milli": e}
    _, c, e = fit(allN, 2, "quadratic_all")
    report["quadratic_all"] = {"intercept_milli": c, "stat_error_milli": e}
    om = []
    for drop in allN:
        sub = [N for N in allN if N != drop]
        B, c, e = fit(sub, 1, f"linear_omit_{drop}")
        s, slo, _, sm = certified_round(B - B_lin, ln4)
        print(f"{'':28s} shift = {float(slo):+.9f} -> {s} milli; tie margin {float(sm):.4f}")
        details[f"linear_omit_{drop}"].update(shift=float(slo), margin_shift=float(sm))
        om.append({"omit": drop, "intercept_milli": c, "stat_error_milli": e, "shift_milli": s})
    report["linear_omissions"] = om
    margin, label, field = min((v, label, k) for label, fit_data in details.items()
                               for k, v in fit_data.items() if k.startswith("margin_"))
    print(f"smallest tie margin: {margin:.13f} milli ({label}, {field})")

    with open(out_path, "w") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
    print("wrote", out_path)
    print(json.dumps(report))
    return report, details


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
