# Interval certificates for the divisor bounds (Appendix A.7)

This folder contains the programs and stored results behind the two divisor-count bounds of Section 7.3 and Appendix A.7 of the manuscript. The files are copied unchanged from the sealed archive G6 (`evidence/analytic/outputs/`); the folder layout is kept so that the scripts find each other.

| File | Content |
|---|---|
| `outputs/baragar_e3_h2_audit_20261001/verify_e3_interval.py` | Interval kernel (python-flint `arb` at 192 bits for constants and tails, outward-rounded binary64 vectors for the cells). |
| `outputs/baragar_e3prime_review_20261001/verify_e3prime_interval.py` | Runs the kernel with the current exponents $a=3/50$, $\eta=11/125$ (maximal divisors). |
| `outputs/baragar_e3prime_review_20261001/E3_PRIME_INTERVAL_CERTIFICATE.json` | Stored result: 511,555 cells in five pieces, total of the piece bounds about 7141.25. |
| `outputs/baragar_middle_progress_20261001/verify_halfline_euler.py` | All divisors, exponents $b=777/10000$, $\zeta=807/10000$. |
| `outputs/baragar_middle_progress_20261001/HALF_LINE_EULER_FINE_CERTIFICATE.json` | Stored result: 201,700 cells, piece ceilings summing to 104,426. |
| `G6_REPLAY.json` (two folders) | Replay records made when G6 was sealed. |

## Status

- These programs evaluate the envelope $J_*$ of the original derivation. The envelope $J_{\mathrm L}$ that the Lean development uses (Appendix A.7, paragraph after (5); Appendix C.2) is defined completely in the manuscript, but it is **not** assumed to coincide with $J_*$.
- The Lean theorem `Baragar.Independent.relaxed_cells` needs a certificate that $\int_0^{6400}J_{\mathrm L}\le7193$, checked interval by interval as specified in Appendix C.2. Such a certificate has **not** been produced yet; the stored results above are evidence, not that certificate.
- Running the scripts needs Python 3.11+, NumPy and python-flint.

---

付録 A.7 の約数個数の上界を支える区間演算のプログラムと結果です。封印資料 G6 から無変更で写しました。ここにあるのは元の導出の包絡 $J_*$ の評価です。Lean が使う $J_{\mathrm L}$ についての、仕様どおりの区間証明書（付録 C.2）はまだ作られていません。
