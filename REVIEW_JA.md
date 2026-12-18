# Baragar 研究資料・査読の手引き（2026-12-18 JST）

この文書は査読用の案内です（英語の入口は [README.md](README.md)）。このリポジトリは、全素数についての無条件の Lean 証明や、第三者による計算の完全な再現を意味しません。低域・中間域の計算機支援証明と、仮定を明示した Lean 形式化は別物です。

## 最新原稿（2026年12月18日改訂、著者 Kokoromil）

- 日本語版：[原稿](manuscript/PAPER_draft_JA.md)・[PDF](manuscript/PAPER_draft_JA.pdf)
- 英語版：[原稿](manuscript/PAPER_draft_EN.md)・[PDF](manuscript/PAPER_draft_EN.pdf)
- [積分上限を7193に緩和する Lean 証明](manuscript/lean-evidence/Budget.lean)と[再検査ログ](manuscript/lean-evidence/Replay.log)。個々の積分証明書と156型・756整数等式の Lean 接続は未完です。

## CPUだけで動く査読用の再現プログラム

[軽量再現パック](reproduce/README.md)を追加しました。Pythonの標準ライブラリだけで、小素数44件・合同類の被覆・個別の点階数、および小型19型の行列式95本を再計算できます。大規模GPU/CRT部分と上側解析は対象外です。

## GPU/CRT版

[GPU/CRT再現コード](gpu/README.md)を追加しました。RTX 5070で小型の原子再生成からCRTまでと、大型K=604の保存済み原子からの全27,121法を検証しています。大容量の全証明データと全235型の再実行は含みません。

## GitHub に入れたもの

| 場所 | 内容 |
|---|---|
| [review-materials](review-materials/) | 直接閲覧用23ファイル：全素数接合稿、上側接合稿、低・中域の報告、主要 Lean 宣言、検査器 |
| [core-reports.zip](archives/core-reports.zip) | 低・中域・上側の統合稿、付随する検査・台帳の選抜112ファイル（第三者の資料9件を除外。下記） |
| [upper-analytic](upper-analytic/README.md) | 付録 A.7 の区間演算のコードと保存結果（G6 から無変更で複製） |
| [verification-sources.zip](archives/verification-sources.zip) | 目録、親・追補の封印台帳、小素数データ、BAND・U33・H2等の主要証明稿を含む40ファイル |
| [Leanソースの7分割](archives/) | 主ライブラリと監査ファイル等864ファイル（Lean 4.24.0、mathlibの固定情報を含む。外部依存・ビルドキャッシュは同梱しない） |

アーカイブには閲覧用ファイルや別アーカイブとの重複があります。各ZIPには元のフォルダー構成を保持しています。確認用ファイルのコピーは元資料を書き換えていません。

## 収録範囲と追試の障害

- 根拠資料の目録は `verification-sources.zip` 内にあります。`INCLUDED.tsv` は PC 上で切り出した候補8,618ファイルの目録で、GitHubへのアップロード済み一覧ではありません。`EXCLUDED.tsv` はそのローカル候補からの除外理由です。
- **未収録**：G6追補の大容量原子・行列・CRT証明書の全体、外部論文PDF、ビルドキャッシュ等。
- **第三者の資料は含めない**：Tang の原稿（aiXiv:2611.00017v6）の本文を文字に起こしたファイルと、同氏の公開リポジトリ（tqyqiqi1509/markoff-connectivity-bounds）から写した `lane4_upper/Tang_*` の8件は、2026-12-18 に `core-reports.zip` から外した。元の目録（`GLOBAL_INVENTORY.json`）にはこれらの名前とハッシュが残るので、目録全体の照合ではこの9件が欠けとして出る。必要なら原典から取得する。元の全証明書をGitHubだけで最初から再計算することはできません。
- 上側の補題 `E3_ANALYTIC_REDUCTION_JA.md`（指数は旧版）と `DIVISOR_HALF_LINE_LEMMA_JA.md` は、`core-reports.zip` の `baragar_global_join_20261119/divisor_sources/` にある。
- 一部の再現スクリプトに Windows の絶対パスが残っています。実行前に依存データを配置し、経路を合わせる必要があります。`verify_global.py` のPASSは、全行列式または一般補題を独立に再証明したという意味ではありません。
- 次の確認単位は、保存済みの成功ログを参照せず、代表1型について原子、係数、行列、行列式、適用合同類を順に再計算することです。

## Lean ソースの復元

リポジトリを取得してから `python archives/reassemble_lean.py` を実行すると、各分割ファイルのSHA-256、結合後のSHA-256、ZIPの整合性を検査して `archives/lean-source.zip` を作ります。既存の異なるZIPは上書きしません。

```text
e71e58a16949ff781e461a942c865e9da038298731a0e46649d918cae7bd9182  core-reports.zip
52a87ce9f0f8bf6ba39d2a8124b57513b9a672397f9bfeb1dca9c9bda32e31ef  verification-sources.zip
075d956eb95389b281484ffdd34d1706d946dc03facb3664efdb4561d4ba80e8  lean-source.zip
```
