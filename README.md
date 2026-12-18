# Baragar's conjecture: a computer-assisted proof

*Strong approximation for Markoff triples modulo primes.* Research note by **Kokoromil**, revised 18 December 2026 (first draft 14 December 2026). Research assistance: Claude (Anthropic) and Codex (OpenAI).

> **Status.** The proof is computer-assisted and has **not** been peer reviewed. Its Lean 4 formalization is **conditional**: it proves the main theorem from computational records that are not yet checked inside Lean (see below). It is not an unconditional formal proof for all primes.

日本語の説明は[下](#日本語)にあります。

## The statement

For a prime $p$, let $\mathcal G_p$ be the graph on the non-zero solutions of $x^2+y^2+z^2=3xyz$ over $\mathbf F_p$, with edges given by the three Vieta involutions. Baragar (1991) conjectured that $\mathcal G_p$ is connected for every prime $p$; equivalently, reduction modulo $p$ maps the positive integral Markoff triples onto all non-zero solutions.

| Range of $p$ | Method | Manuscript |
|---|---|---|
| $p\le393$ | search over all vertices | §5 |
| $393<p\le\lfloor10^{158.947564}\rfloor$ | transport theorem and rank certificates of 286 integer matrices (arithmetic cover) | §§3–6 |
| $p\ge5\cdot10^{158}$ | point counts on curves over finite fields and explicit divisor bounds | §7, App. A.7, App. C |

## Manuscript

- Japanese: [PAPER_draft_JA.pdf](manuscript/PAPER_draft_JA.pdf) ([Markdown source](manuscript/PAPER_draft_JA.md))
- English: [PAPER_draft_EN.pdf](manuscript/PAPER_draft_EN.pdf) ([Markdown source](manuscript/PAPER_draft_EN.md))

## State of the Lean formalization (18 December 2026)

Lean 4.24.0 with mathlib. The only axioms used are `propext`, `Classical.choice` and `Quot.sound`. **No theorem quoted from the literature remains as a hypothesis**. Martin's criterion, the transport theorem, Chen's divisibility (via Martin's orbit sums), and the statements used from Tang's manuscript (Lemma 2.2, Proposition 2.3 and formula (4) of Proposition 3.2) are proved inside Lean, the latter only for $p\ge5\cdot10^{158}$ and with a different proof (Stepanov-type auxiliary polynomials instead of the Hasse–Weil bound).

What remains as hypotheses are computational records:

| Lean theorem (all primes) | Remaining inputs |
|---|---|
| `Baragar.Stage1.classical_all_tang` (the form in §10 of the manuscript) | (1) `Signed`: 756 equalities giving the values of signed determinants for 156 types; (2) the maximal-divisor bound $M_x\le14285\,x^{3/50}(p+1)^{11/125}$; (3) the divisor bound $D_x\le210000\,x^{777/10000}(p+1)^{807/10000}$ |
| `Baragar.Stage1.classical_all_of_maximal` | (1) and (2) |
| `Baragar.Independent.relaxed_cells` (latest, [Budget.lean](manuscript/lean-evidence/Budget.lean)) | (1) and an interval certificate for $\int_0^{6400}J_{\mathrm L}\le7193$ (`Divisor.Mode.maximal.Cells 7193`, App. C.2) |

- Proved in Lean **without any input**: all primes $p\le393$ and all primes $p\ge10^{300}$.
- Input (1) is used for the whole range $393<p<5\cdot10^{158}$. The 756 values were computed exactly outside Lean (GPU and CPU modular computation with Chinese remaindering) and checked by an independent checker (§4.4), but have not been matched inside Lean.
- For the latest form, the clipping of exponents at 65 in $J_{\mathrm L}$ and the budget 7193 are deliberate slack in the Lean formulation. The stored interval computation in [upper-analytic](upper-analytic/README.md) computes, cell by cell, exactly the data that Lean's cell certificate requires (`Cell.Valid`, `Cell.MaxBound`), and Lean proves that such cells bound $J_{\mathrm L}$ from above. As a computer-assisted result it gives $\int_0^{6400}J_{\mathrm L}\le7141.25$. The cell data have **not** yet been exported in a form Lean can read and checked by the kernel, so this input is still a hypothesis of the Lean theorem.
- The formal verification of the whole proof is therefore **not complete**.

## Repository layout

| Path | Content |
|---|---|
| [manuscript](manuscript/) | Manuscripts (JA/EN, Markdown and PDF), `md2tex.py`, Lean evidence for App. C.2 |
| [review-materials](review-materials/) | Selected reports, Lean declarations and checkers for direct reading |
| [archives](archives/) | `core-reports.zip`, `verification-sources.zip`, and the Lean sources split into seven parts (`python archives/reassemble_lean.py` rebuilds `lean-source.zip` and checks its SHA-256) |
| [upper-analytic](upper-analytic/README.md) | Interval-arithmetic code and stored results for App. A.7, with an independent check against the Lean envelope |
| [reproduce](reproduce/README.md) | CPU-only replay with the Python standard library (small primes, cover, 19 small types) |
| [gpu](gpu/README.md) | GPU/CRT pipeline for the determinant certificates |
| [proof-audit](proof-audit/README.md) | Auxiliary Lean file for the sign-change argument of §7.1 |
| [REVIEW_JA.md](REVIEW_JA.md) | Reviewer's guide (Japanese): what is included, what is not, and known obstacles to re-running |

## Not included

- The full large certificate data of the G6 supplement (atoms, matrices, all CRT residues). The whole computation cannot be redone from this repository alone.
- Third-party material. Q. Tang, *Explicit connectivity bounds for Markoff graphs* (aiXiv:2611.00017v6) and the files of its public repository are cited but not redistributed here.
- Build caches and external dependencies (mathlib is pinned in `lake-manifest.json`).

## License

Copyright 2026 Kokoromil.

- **Code** (Lean sources, Python and shell scripts, build files): [Apache License 2.0](LICENSE).
- **Everything else** (manuscripts, PDFs, reports, certificates and other data): [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Files inside the ZIP archives follow the same rule according to their type. Please cite the manuscript when you reuse the results.

---

## 日本語

素数 $p$ ごとのマルコフ方程式 $x^2+y^2+z^2=3xyz$ の非零解が、Vieta 対合で一つにつながる（Baragar 予想）ことの計算機援用証明です。著者 Kokoromil、研究補助 Claude（Anthropic）・Codex（OpenAI）。**外部の査読は受けていません。**

**Lean 形式化の現状（2026年12月18日）**
- 使う公理は `propext`、`Classical.choice`、`Quot.sound` だけです。文献の定理は仮定に残っていません（Tang の補題2.2・命題2.3・命題3.2の式 (4) は、$p\ge5\cdot10^{158}$ に限って別証で証明済み）。
- 残る仮定は計算記録だけです。論文 §10 の形では、①156型・756本の符号付き行列式の値、②極大約数の上界、③約数の上界の三つです。最新の形 `relaxed_cells` では、①と「$\int_0^{6400}J_{\mathrm L}\le7193$ の区間証明書」の二つです。
- 入力なしで証明できているのは $p\le393$ と $p\ge10^{300}$ だけです。①は $393<p<5\cdot10^{158}$ の全体で使います。
- ①の値は Lean の外で厳密に計算し、独立な検査器で確認していますが、Lean の中ではまだ照合していません。区間証明書については、保存済みの区間計算がセルごとに Lean の形式どおりの量を求めていて、計算機援用の意味では $\int_0^{6400}J_{\mathrm L}\le7141.25$ が得られています（予算 7193 と指数の切り詰めは Lean 側で取った余裕です）。ただし、そのデータを Lean が読める形で書き出して照合する作業はまだです。したがって、証明全体の形式検証は完了していません。

**含めていないもの**：G6 追補の大容量の証明書データの全体、第三者の資料（Tang の原稿の本文と、同氏のリポジトリのファイル）、ビルドキャッシュ。査読の手引きは [REVIEW_JA.md](REVIEW_JA.md) にあります。

**ライセンス**：プログラム（Lean・Python・スクリプト・ビルド用ファイル）は [Apache License 2.0](LICENSE)、それ以外（論文・PDF・報告書・証明書などのデータ）は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。ZIP 内のファイルも種類に応じて同じ扱いです。著作権者は Kokoromil です。
