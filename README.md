# PC-183: all four one-pair deletions of Chiu's SU(3), Nf=10 step-scaling continuum fit at g_c² = 7.16(2)

**Result.** This is a sensitivity report for the checker's frozen dataset: the first block of Table II of
Chiu, arXiv:1811.01729 (four lattice pairs (2L, L)/a with L/a = 8, 10, 12, 16, gradient-flow scheme c = 0.3,
s = 2). The target is 7.16(2), and the measured small-volume value at N = 8 is 7.15(3).
It uses no new lattice data. The weighted continuum fits of
y_N = [g²(2L) − g²(L)]/ln 4 against x_N = (a/L)² give the following (units of 0.001):

| fit | pairs L/a | intercept | stat. error | shift vs linear all-pair |
|---|---|---|---|---|
| linear, all pairs | 8, 10, 12, 16 | 304 | 34 | — |
| quadratic, all pairs | 8, 10, 12, 16 | **171** | **80** | — |
| linear, omit 8 | 10, 12, 16 | **239** | **47** | −65 |
| linear, omit 10 | 8, 12, 16 | 302 | 34 | −2 |
| linear, omit 12 | 8, 10, 16 | 301 | 36 | −3 |
| linear, omit 16 | 8, 10, 12 | 369 | 59 | +65 |

The bold entries reproduce the first-row intercepts and conditional errors in
[Chiu’s Table III](https://arxiv.org/pdf/1811.01729v3#page=13). The paper documents one deletion
at this target. Reporting all four gives the maximum score of 4.

Omitting 8 or 16 shifts the intercept by about 0.065 in absolute value. The fits share observations,
so the variance of a shift is the reduced fit’s intercept variance **minus** the full fit’s.
Indeed, the difference of the two weight vectors annihilates every linear trend and is therefore
orthogonal to the full weighted fit in the covariance metric. In omission order 8, 10, 12, 16,
the shifts divided by their own standard errors are −1.970, −1.841, −0.206 and +1.319.
Thus even the small absolute shift when omitting 10 is sizable on its own scale. These diagnostics
are dependent.

**Checker verdict** (official `tests/verifier/check.py` of the PC-000183 package, run with `python3 -I` from a
separate directory):

    {"valid": true, "level": "A", "milestone": "L3", "score": 4, "objective": 4, "improves_record": true, "message": "Verified the Table III reproduction and 4 single-pair linear deletions."}

**Scope.** This is a narrow numerical benchmark (expected grade C). The record counts documented
deletions; it is not a physics bound. The standard errors are conditional on the fit model and on the
printed, rounded inputs with independent errors, and the fits share observations. Whether Nf = 10 has an
infrared fixed point, and where the lower edge of the SU(3) conformal window lies, are separate questions
this does not address.

## Method

1. `solve_pc183.py` was written from the task statement, not from the checker. It uses exact rational
   arithmetic (`fractions.Fraction`) on the printed decimals. Since y_N = d_N/ln 4 and
   v_N = (σ_L² + σ_2L²)/ln² 4, the weighted fit of y is the rational fit of d divided by ln 4. The
   normal equations are solved by Cramer's rule. The intercept is b₀, with SE = √[(AᵀWA)⁻¹]₀₀.
2. The solver encloses ln 4 = 4 artanh(1/3) to width below 1.3×10⁻⁴⁰ and checks rational
   bounds on each square root by squaring. Shifts are rounded once, after differencing.
   Before rounding, all 16 fit quantities lie **more than 0.030 milli** from a rounding boundary.
   The closest is the standard error after omitting 16. It is about 59.469535607915 milli,
   **0.0304643920849 milli** below 59.5, so it rounds to 59.
3. `crosscheck_numpy.py` independently fits the whitened data with NumPy’s `lstsq`. It agrees
   to nine decimal places and checks that each squared standardized shift equals the decrease
   in total χ² on deletion.

## Table III statistics

Thanks to Xinglang Zhang and Zhiqing Cui for [review #2737](https://github.com/OpenRSI-Foundation/physics-commons/issues/2737),
the rounding correction, the shift analysis and the following joint check.

| Fit at 7.16(2) | χ²/dof | √(χ²/dof) | Table III column labeled χ²/dof |
|---|---:|---:|---:|
| Linear, omit 8 | 0.081088689 | 0.284761 | 0.285 |
| Quadratic, all pairs | 0.598105032 | 0.773373 | 0.773 |

Both fits have one residual degree of freedom. The square roots match the first row to print
precision. The pattern varies across targets, so this comparison does not establish how the
paper computed the columns. The checker scores the deletion report independently of χ².

**Why rounding alone cannot explain both entries.** Assume the stated point selections, shared
independent input errors, and no rescaling of the fitted errors by goodness of fit. Allow the
central couplings to vary arbitrarily and each printed input error to vary by ±0.005.
In milli-units let P be the intercept of the quadratic through N = 16, 12, 10. Its interpolation
weights are (1024/273, −324/77, 625/429). For each pair, multiply the squared weight by
(σ_L² + σ_2L²)(1000/ln 4)². Summing at the lower and upper uncertainty endpoints gives
19340 < H = Var(P) < 39043 in squared milli-units.

P is unbiased under either model. For either fitted intercept B with standard error s, the
contrast P − B is orthogonal to B and spans the single residual direction. Hence
|P − B| = √(H − s²) √χ². The printed errors 47 and 80 give the respective factors
130 < p < 193 and 113 < q < 181 for √(H − s²), with p > q.

Reading 0.285 and 0.773 as rounded χ²/dof would put the two √χ² values in (0.533, 0.535)
and (0.878, 0.880). If the two offsets from P have opposite signs, the intercepts differ
by more than 130 × 0.533 + 113 × 0.878 > 69 milli. For equal signs their distance is below
max{181 × (0.880 − 0.533), 193 × 0.535 − 113 × 0.878} < 63 milli. Neither is compatible
with the 67–69 milli gap required by the printed intercepts 239 and 171. This conclusion
depends on the error and fit conventions above.

## Reproduce

    python3 -I solve_pc183.py /path/to/tests/verifier/dataset.json submission/fits.json   # < 1 s
    python3 crosscheck_numpy.py /path/to/tests/verifier/dataset.json
    # official check: copy tests/verifier/{check.py,records.json,dataset.json} of tasks/PC-000183 from the
    # gated HF dataset OpenPhysics-Bench/physics-commons-tasks into a fresh directory, then
    python3 -I check.py /absolute/path/to/submission

Requirements: Python 3 (tested 3.10) for the solver; numpy for the cross-check (tested 2.2). The package's
`solution/` folder was never downloaded or opened.

## Files

- `submission/fits.json`: the submitted report
- `check_output.txt`: the official checker verdict
- `solve_pc183.py`, `solve_output.txt`: exact solver and its output, including tie margins
- `crosscheck_numpy.py`, `crosscheck_output.txt`: float cross-check and χ²/dof
- `log.md`: work log
- `trace/trajectory.md`: redacted agent trajectory

## Sources

- T.-W. Chiu, "Improved study of the β-function of SU(3) gauge theory with Nf = 10 massless domain-wall
  fermions", Phys. Rev. D 99, 014507 (2019), https://arxiv.org/abs/1811.01729 (v3 opened: Eqs. (1), (6),
  (7), §§III–IV, Table II, Table III, Fig. 2 caption).
- Problem page: https://openrsi.foundation/openrsi-physics/#commons/p/PC-183
