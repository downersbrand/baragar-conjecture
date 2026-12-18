# Interval certificates for the divisor bounds (Appendix A.7)

This folder contains the programs and stored results behind the two divisor-count bounds of Section 7.3 and Appendix A.7 of the manuscript. The files under `outputs/` are copied unchanged from the sealed archive G6 (`evidence/analytic/outputs/`); the folder layout is kept so that the scripts find each other.

| File | Content |
|---|---|
| `outputs/baragar_e3_h2_audit_20261001/verify_e3_interval.py` | Interval kernel (python-flint `arb` at 192 bits for constants and tails, outward-rounded binary64 vectors for the cells). |
| `outputs/baragar_e3prime_review_20261001/verify_e3prime_interval.py` | Runs the kernel with the current exponents $a=3/50$, $\eta=11/125$ (maximal divisors). |
| `outputs/baragar_e3prime_review_20261001/E3_PRIME_INTERVAL_CERTIFICATE.json` | Stored result: 511,555 cells in five pieces, total of the piece bounds about 7141.25. |
| `outputs/baragar_middle_progress_20261001/verify_halfline_euler.py` | All divisors, exponents $b=777/10000$, $\zeta=807/10000$. |
| `outputs/baragar_middle_progress_20261001/HALF_LINE_EULER_FINE_CERTIFICATE.json` | Stored result: 201,700 cells, piece ceilings summing to 104,426. |
| `G6_REPLAY.json` (two folders) | Replay records made when G6 was sealed. |
| `jl-check/` | Added on 18 December 2026 (not part of G6): independent evaluation of the Lean envelope $J_{\mathrm L}$ and comparison with the kernel above. |

## Status

- These programs evaluate the envelope $J_*$ of the original derivation. The Lean envelope $J_{\mathrm L}$ (Appendix A.7, paragraph after (5)) adds slack by clipping exponents at 65, while $J_*$ relaxes the coupling of the two sides; $J_{\mathrm L}\le J_*$ at every frequency.
- The quantities computed for each cell are exactly the data of Lean's cell certificate (`Cell.Valid`, `Cell.MaxBound`), so the stored results also bound $\int_0^{6400}J_{\mathrm L}$ (by 7141.25, within the budget 7193 of `relaxed_cells`). They have not been exported in a Lean-readable form or checked by the Lean kernel.
- [jl-check](jl-check/README.md) evaluates $J_{\mathrm L}$ independently from the Lean definitions and compares it with these programs.
- Running the scripts needs Python 3.11+, NumPy and python-flint.

---

付録 A.7 の約数個数の上界を支える区間演算のプログラムと結果です。`outputs/` 以下は封印資料 G6 から無変更で写しました。ここにあるのは元の導出の包絡 $J_*$ の評価です。この計算はセルごとに Lean の区間証明書の形式どおりの量を求めていて、Lean が使う $J_{\mathrm L}$ も上から抑えます。Lean が読める形への書き出しと照合はまだです。$J_{\mathrm L}$ を Lean の定義から独立に計算して比べた結果は [jl-check](jl-check/README.md) にあります。
