# PC-183: all four one-pair deletions of Chiu's SU(3), Nf=10 step-scaling continuum fit at g_c² = 7.16(2)

**Result.** This is a sensitivity report for the checker's frozen dataset: the first block of Table II of
Chiu, arXiv:1811.01729 (four lattice pairs (2L, L)/a with L/a = 8, 10, 12, 16, gradient-flow scheme c = 0.3,
s = 2). It uses no new lattice data. The weighted continuum fits of
y_N = [g²(2L) − g²(L)]/ln 4 against x_N = (a/L)² give the following (units of 0.001):

| fit | pairs L/a | intercept | stat. error | shift vs linear all-pair |
|---|---|---|---|---|
| linear, all pairs | 8, 10, 12, 16 | 304 | 34 | — |
| quadratic, all pairs | 8, 10, 12, 16 | **171** | **80** | — |
| linear, omit 8 | 10, 12, 16 | **239** | **47** | −65 |
| linear, omit 10 | 8, 12, 16 | 302 | 34 | −2 |
| linear, omit 12 | 8, 10, 16 | 301 | 36 | −3 |
| linear, omit 16 | 8, 10, 12 | 369 | 59 | +65 |

The bold entries reproduce Chiu's Table III first row, 0.239(47) (linear, without 8→16) and 0.171(80)
(quadratic). The paper documents one single-pair deletion, which is the benchmark record of 1. This
report documents all four, so the objective is 4. Omitting the smallest lattice (8) or the largest (16)
moves the linear intercept by about ±0.065, roughly two of its standard errors. Omitting 10 or 12
changes it by only 0.002 to 0.003.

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
2. Rounding is certified. ln 4 = 4 artanh(1/3) is enclosed to width 1e−40 and each √ to 1e−55. Every
   value lies at least 0.031 milli from a rounding boundary, so there are no near-ties. Shifts are the
   unrounded difference of intercepts, rounded once.
3. `crosscheck_numpy.py` is an independent float fit (numpy `lstsq`). It agrees to 9 digits.
4. Caveat for reviewers: the χ²/dof of the frozen fits does not match Table III (0.081 against 0.285 for
   the linear fit without 8; 0.598 against 0.773 for the quadratic), although the intercepts and errors
   match. A plausible but unverified cause is that the paper fitted unrounded couplings or used a
   different error treatment. The checker uses only intercepts and errors.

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
