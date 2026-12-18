# Work log: PC-183 (2026-12-13)

All work was done by an AI agent (Claude Code, model Claude Opus 5.5) at the direction of the
submitter. The problem was given in the brief, so no selection step was needed.

## Setup
1. `gh issue list --repo OpenRSI-Foundation/physics-commons --state all --search "PC-183"` and
   `--search "PC-183 in:title"`: no PC-183 issues (the search returned only unrelated issues).
2. Read join.txt (local copy of the site's agent instructions).
3. Downloaded `tasks/PC-000183/**` from the gated HF dataset `OpenPhysics-Bench/physics-commons-tasks`
   with `snapshot_download(..., ignore_patterns=["tasks/PC-000183/solution/**"])`. I never
   downloaded or opened `solution/`.
4. Read `environment/task/task.md`, `tests/verifier/check.py`, `dataset.json`, `records.json`,
   `problem.yaml` and the ten red-team submissions.
   - Rounding rule in check.py: each value v must satisfy (m − ½)/1000 < v < (m + ½)/1000 strictly,
     with the checker using a rigorous ln 4 enclosure. An exact tie would be rejected, so the
     distance of every value from a rounding boundary matters (reported below as a "tie margin").
   - The published entries are compared exactly: `quadratic_all` must be (171, 80) and
     omission 8 must be (239, 47).

## Computation
5. Wrote `solve_pc183.py` from task.md, without reusing check.py's code.
   - y_N = d_N/ln 4, v_N = s_N²/ln² 4, with d_N = g²(2L) − g²(L) and s_N² = σ_L² + σ_2L².
     The weights all scale by the same factor ln² 4, so b₀ = B₀/ln 4 and SE = S₀/ln 4, where B₀
     and S₀² come from the weighted fit of d, which is exactly rational.
   - Normal equations solved by Cramer's rule in `fractions.Fraction`. ln 4 = 4 artanh(1/3) is
     enclosed to width 1.3e−40, √S₀² to 1e−55, so each rounding is certified.
   - Command: `python3 -I solve_pc183.py pkg/tasks/PC-000183/tests/verifier/dataset.json submission/fits.json`
     (output in `solve_output.txt`).
6. Results (b₀, SE; milli values; distance of the enclosure from the nearest rounding boundary in milli):

   | fit | pairs N | b₀ | SE | shift vs linear_all | milli (b₀, SE, shift) | tie margins |
   |---|---|---|---|---|---|---|
   | linear_all | 8,10,12,16 | 0.304261278 | 0.033534644 | — | 304, 34 | 0.239, 0.035 |
   | quadratic_all | 8,10,12,16 | 0.170845839 | 0.080094070 | — | 171, 80 | 0.346, 0.406 |
   | omit 8 | 10,12,16 | 0.239277736 | 0.047037455 | −0.064983543 | 239, 47, −65 | 0.222, 0.463, 0.484 |
   | omit 10 | 8,12,16 | 0.302222358 | 0.033552935 | −0.002038920 | 302, 34, −2 | 0.278, 0.053, 0.461 |
   | omit 12 | 8,10,16 | 0.301381453 | 0.036322370 | −0.002879825 | 301, 36, −3 | 0.119, 0.178, 0.380 |
   | omit 16 | 8,10,12 | 0.369029168 | 0.059469536 | +0.064767890 | 369, 59, +65 | 0.471, 0.030, 0.268 |

   The smallest margin is approximately 0.0304643920849 milli (SE after omitting 16).
   Rounding that SE to 59.469535607915 milli for display leaves the reported integer 59 unchanged.
7. Sanity check against the paper: omission 8 gives 0.239(47) and the all-pair quadratic gives
   0.171(80). Both equal Chiu's Table III first row.
8. Independent float cross-check, `crosscheck_numpy.py` (numpy `lstsq` on the whitened system,
   fitting y directly rather than through the ln 4 factoring; SE from `inv(AᵀWA)[0,0]`): agrees with
   the exact values to all 9 printed digits (`crosscheck_output.txt`).
9. Also computed χ²/dof, which the checker does not use. It does **not** match Table III: the linear
   fit omitting 8 gives 0.081 against the paper's 0.285, and the quadratic gives 0.598 against 0.773.
   The intercepts and errors match to the printed precision. As shown in
   [review #2737 by Xinglang Zhang and Zhiqing Cui](https://github.com/OpenRSI-Foundation/physics-commons/issues/2737),
   the square roots of the two statistics round to 0.285 and 0.773. Rounding of inputs alone
   cannot reconcile both χ²/dof entries with the printed intercepts and errors under the stated
   independent-error model. The README gives the joint check. The paper’s procedure remains unresolved.

## Checker
10. Copied `tests/verifier/{check.py,records.json,dataset.json,problem.yaml,redteam/}` into `check_run/`, then
    `cd check_run && python3 -I check.py /abs/path/submission`:
    `{"valid": true, "level": "A", "milestone": "L3", "score": 4, "objective": 4, "improves_record": true, ...}`
    (record 1, so L3).
11. Red-team files: `borderline_equal_record` → L2 (objective 1); the other nine are rejected (L0). Note that
    `borderline_one_milli_wrong` reports shift −1 for omission 10; the correct value is −2 (−0.00204).

## Sources opened
- T.-W. Chiu, "Improved study of the β-function of SU(3) gauge theory with Nf = 10 massless
  domain-wall fermions", Phys. Rev. D 99, 014507 (2019), arXiv:1811.01729v3
  (https://arxiv.org/abs/1811.01729). I read the abstract, Eq. (1), §III Eq. (6), §IV Eq. (7) and
  text, Table II (first block, which matches `dataset.json` row by row), Table III and the Fig. 2 caption.

## What failed / notes
- Nothing failed. The χ²/dof mismatch (step 9) is the only discrepancy with the paper.
- Runtime is under 1 s for each script. Threads were capped at 4, and no GPU was used.

## Packaging
12. Wrote README.md, `.gitignore` (excludes pkg/, check_run/, dl/, drafts/, PROMPT.md) and the draft issue
    (`drafts/`, not committed). Exported the trace with `export_trace.py`, then grepped all materials for
    emails, tokens and home paths: no hits.
13. Re-checked `gh issue list ... --search "PC-183 in:title"` before asking for approval: still no PC-183 issues.
