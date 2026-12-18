# Baragar compact replay / Baragar 査読用の軽量再現

同じフォルダーに `run.py` と `replay-inputs.zip` を置き、リポジトリ直下で実行します。Python 3.10 以降の標準ライブラリだけを使います。GPU、外部 Python パッケージ、ネットワーク接続、元の E ドライブは不要です。

```sh
python reproduce/run.py --self-test
```

- 既定の `--mode all`：小素数44件の頂点集合とVieta到達集合の一致、D2 28型・U/R 258型への合同類の振り分けと残余63整数の合成証人、個別素数の満階数、そして小型19型の符号付き行列式95本を検査します。
- `--mode quick`：上記から19型の行列式再計算だけを省きます。
- `--mode representative`：全19型の代わりに `minus_R3_K48` だけ。定義の `Phi` から54行46列を構成し、Bareiss法で5本を再計算します。gcdの最大素因数89と、(p=233) における実セレクターの階数46も調べます。この小素数は機構の検査例であり、中間域の素数を直接列挙したものではありません。
- `--self-test`：一時フォルダーだけを変更し、作業表の欠落と符号付き整数の改変を検出することを確認します。

ZIP の SHA-256 を最初に検証し、固有の一時フォルダーに展開して実行します。元の入力は書き換えません。行列式の工程は保存済みの PASS ログ、原子表、行列キャッシュ、GPU剰余を入力にせず、保存整数は再計算した結果との照合にだけ使用します。Phi・原子・Bareissの基本式は親G6の `lane5/literal_exact.py` に由来し、固定パスのない形にしました。

**まだ全計算の再現ではありません。** 合同類の判定は全型の行列式を確認したことを意味しません。中間域の大型GPU/CRT計算、D2全56整数の再計算、上側の解析・A.17、全素数のLean形式化はこのパックの対象外です。

## English

Place both files in the `reproduce/` folder and run the command above with Python 3.10+. No GPU, network, third-party Python packages, or machine-specific paths are required. The replay checks 44 small prime graphs, the middle-range routing (28 D2 and 258 U/R types, with 63 composite witnesses), one point-rank certificate, and regenerates 95 signed determinants for 19 small types from the defining recurrence. Saved determinant integers are used only for comparison. The optional negative controls reject a missing worklist and a changed determinant. The full large GPU/CRT replay, all D2 determinants, the analytic upper range, and a complete Lean proof are outside its scope.

`replay-inputs.zip` SHA-256: `6b5bbb9b0c14775c17d60e4890763192d65e9dbb91ac645ae8733942d85540ec`
