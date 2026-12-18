# Independent check of the Lean envelope $J_{\mathrm L}$ (18 December 2026)

This folder is not part of the sealed archive G6. It compares the maximal-divisor envelope $J_{\mathrm L}$ of the Lean development (`Baragar.Stage1.Divisor.Mode.maximal.envelope`; manuscript Appendix A.7, paragraph after (5)) with the stored interval kernel in `../outputs/` (envelope $J_*$, Appendix A.7 (8)).

## Result

- $J_{\mathrm L}$ and $J_*$ are different functions. $J_{\mathrm L}$ is the exact maximum over admissible pairs of exponent vectors, with exponents clipped at 65 (slack added in Lean). $J_*$ relaxes the coupling of the two sides $p-1$ and $p+1$. Hence $J_{\mathrm L}\le J_*$.
- For each cell the stored kernel computes exactly the data of Lean's cell certificate: centre and radius, cutoff exponents, coefficients $g_q$, upper bounds for the local factors, the recurrence over odd primes, the split at 2 and the coupling grid (`Cell.Valid`, `Cell.MaxBound` with `Simple` or `Coupled`). Lean proves that such a cell bounds $J_{\mathrm L}$ on it (`Cell.Valid.bound`, `Mode.Cells.area_le`). The stored results therefore give $\int_0^{6400}J_{\mathrm L}\le7141.25$, within the budget 7193 of `Baragar.Independent.relaxed_cells`. Lean's `Cell.Valid` also asks for a coefficient `g 0` of the half-line, which the maximal-divisor bound does not use; it is not computed by the kernel and would have to be added when the cells are exported.
- Not done: exporting the 511,555 cells in a form Lean can read, and checking the comparisons of each cell in the Lean kernel.

## Scripts

| File | What it does |
|---|---|
| `jl_exact.py` | Evaluates $J_{\mathrm L}(\omega)$ from the Lean definitions only (it does not use the stored kernel). The maximum over admissible pairs is computed exactly in floating point by a dynamic program over the odd primes that drops dominated states and states inside the convex hull of the others. |
| `compare.py` | Compares $J_{\mathrm L}$ with the kernel's cell bound at 17 frequencies in $[0,0.5]$, and checks the normalization $Z(a)=2\pi\kappa$, the coefficients $g_q$ and the local factors. Output `compare_points.json`. |
| `clip_effect.py` | Increase of $J_{\mathrm L}$ caused by the clipping at 65. Output `clip_effect.json`. |
| `integral_est.py` | Non-rigorous Simpson estimate of $\int J_{\mathrm L}$ on $[0,0.3]$ and $[0.3,0.5]$. Output `J_L_samples_0_05.json`. |
| `piece.py` | Recomputes the stored pieces $[0.3,0.5]$ and $[1233.8,6400]$ with the unchanged kernel. Output `pieces.json`. |
| `_kernel.py` | Loads the kernel from `../outputs/` without changing it. |

Run with Python 3.11+, NumPy, SciPy and python-flint, for example `python -B -I compare.py`.

## Findings

- $Z(a)$ integrated directly from the Lean definition agrees with $2\pi\kappa$ of the kernel to 15 digits; $g_q$ and the local factors do not exceed the kernel's bounds.
- $J_{\mathrm L}\le J_*$ at all 17 frequencies. The ratio is above 0.999 for $\omega\le0.05$ and about 0.65 to 0.70 for $\omega\ge0.25$.
- The clipping raises $J_{\mathrm L}$ by about 0.005 at $\omega=0$ (value about 114,000) and about 0.1 at $\omega=0.5$ (value about 4.9).
- $\int_0^{0.3}J_{\mathrm L}\approx6770.2$ and $\int_{0.3}^{0.5}J_{\mathrm L}\approx2.88$; the stored interval bounds are 6789.56 and 4.44.
- The two recomputed pieces agree with the stored values.
- For $\omega\ge1$ the exact maximization keeps more than $10^4$ states and was not run; there the comparison rests on the correspondence of the cell data with Lean's certificate format.

---

Lean の包絡 $J_{\mathrm L}$ を、保存済みの区間計算（$J_*$）と比べた点検です（封印資料 G6 には含まれません）。$J_{\mathrm L}$ は許容される指数の組の上での正確な最大値で、指数を 65 で切り詰める余裕を Lean 側で取っています。$J_*$ は両側の結合をゆるめた上界なので、$J_{\mathrm L}\le J_*$ です。保存済みの計算がセルごとに求める量は Lean の区間証明書の形式どおりで、計算機援用の意味では $\int_0^{6400}J_{\mathrm L}\le7141.25$（予算 7193 以内）が得られます。セルのデータを Lean が読める形で書き出して照合する作業はまだです。数値の点検では、$\omega\in[0,0.5]$ の 17 点すべてで $J_{\mathrm L}\le J_*$ でした。$\omega\ge1$ は計算が重く点検していません。
