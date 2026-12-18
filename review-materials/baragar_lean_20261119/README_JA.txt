マルコフ強近似　Lean 4 形式化の部分成果（2026年11月20日）

第5列の固定レベル N=13,14 で得た5組の正規化行と、残余176組に対する単一レベル判定の限界は FIFTH_FIXED_JA.txt を参照。入口は Baragar/FifthFixedPivots.lean。

任意の N≥9・全シフトの第4列、高階時間差分の初期値、一般の端点公式から (H) への帰着、残余191組と低次数の判定限界は FOURTH_COLUMNS_JA.txt にまとめた。定理の入口は Baragar/FourthColumns.lean と Baragar/FaceTransport.lean。

任意の N≥7・全シフトの第3列、一般の深さの射影初期値と面分解、残余次数の立方根境界と265組の検算は THIRD_COLUMNS_JA.txt を参照。定理の入口は Baragar/ThirdColumns.lean、Baragar/ProjectedWalkSeed.lean、Baragar/ThirdCube.lean。

任意の N≥5 での第2列、全深さの反射歩道の交換関係、第2列で得た正規化行と残余 R2 は SECOND_COLUMNS_JA.txt にまとめた。Lean の入口は Baragar/SecondColumns.lean。

上端公式の第1列、内部次数の平方根境界、一般の列を扱う整数初期窓は INNER_COLUMNS_JA.txt にまとめた。任意シフトの次数上界と実セレクターの根は BAND_H_JA.txt、保存行列と低次恒等式は SELECTOR_ROWS_JA.txt を参照できる。この二つはそれぞれの時点の未証明事項を含む。以下の TCPInput は有限行と尾の許容行を受け取る共通インターフェースである。

対象と結論

素数 p≥5 に対して、方程式 x²+y²+z²=xyz の順序付き非原点解を ZMod p 上の部分型として定義した。Baragar.ConnectedAt p は、一つの頂点から全頂点へ三つの Vieta 対合の有限語で到達できるという命題である。座標の一つが零の点を含む。

古典式 a²+b²+c²=3abc では、種点 (1,1,1) からの到達を全素数について定式化した。p=2,3 は Lean 内の有限計算で証明した。p>3 では座標を3倍し、同じ Vieta 語を正規化式から古典式へ戻す。さらに同じ語を整数上で実行し、各段の正値性を保ちながら指定された剰余の上に正整数解を得る。

統合定理 Baragar.connectedAt_of_research_inputs と Baragar.strongApprox_of_research_inputs は、下側の凍結記録、中間域の記録と一般輸送の入力、上側の幾何・計数の入力を明示的な引数に持つ。両定理の型は Audit.lean で表示できる。これらの引数をすべて構成して初めて、Baragar 予想そのものの Lean 証明になる。

コードの読み方

・Graph.lean は曲面、順序付き頂点、三つの Vieta 対合とその可逆性、語による軌道を定義する。
・Classical.lean は古典式、標数2と3の直接証明、正規化式からの語の輸送を扱う。Integral.lean は正整数解で Vieta 対合が閉じることと、各移動が剰余写像と可換であることを証明する。
・Phi.lean は整数単項式の一次変数への再帰的還元を定義し、有限不変集合の軌道和を保つことを示す。入力の多項式係数を写像の外へ無条件に出す操作は用いない。
・Minors.lean は整数行列の行輸送、指定小行列式のイデアル、縁付き整数・Bézout 証人からの素数体上での列単射性を扱う。検査の数学的意味を証明するために保存整数そのものを再計算する必要はない。
・FiniteRoute.connected_of_prime_rank は、実素数上の満列階数、実際の行の係数と許容性、次数の尾の証人から Vieta 連結性を導く。整数証明書を用いる TC と実素数上の TCP はこの定理を共用する。MartinDimension.lean は試験多項式の直交補空間の次元から直接連結性を導く。証明、入力の比較、独立検算の詳細は TC_MARTIN_JA.txt に記した。
・Transport.lean と GraphTransport.lean は、置換・二座標符号変更を含む軌道から Vieta だけの軌道への降下を実際の順序付きグラフに接続する。FiniteRoute.connected_of_extended は、任意の素数 p>3 について拡大作用の推移性から Vieta 連結性を導く。二座標符号変更のために必要な証人の存在も Lean 内で証明した。
・Middle.lean は E/O 半位数、U/R と D2 の許容約数、適用閾値、剰余類の分岐と次数の尾を扱う。保存表の U/R 258型と D2 28型を併用する。
・Lower.lean は二つの半分に分けた CRT 列挙の完全性、各候補の合成証人・素数証明・点証明の処理を扱う。対象の上端は 10^72。具体的な証明書テープは評価していない。
・Upper.lean と Cage.lean は正確な有理定数を用いる解析上界と、補集合の大きさへの適用を扱う。Upper.xi_ratio_bound は p≥10^158.947564 で Ξ(p)/(4p)<999999973/1000000000 を示す。端点の有理数比較と単調性は Lean 内で証明した。Cage.AnalyticInput の各フィールドが幾何学・約数評価への引き渡し箇所である。
・Endpoints.lean と Global.lean で三領域を接続する。採用した精密な解析端を U=10^(39736891/250000)、G6の算術列挙の上限を A=887·10^156、表示上端を R=10^(3179/20) と定義した。U<A<R を取り、A<p<R と p=R も解析側に含める。

残っている証明義務

下側の FrozenInput は、小素数の基底、型で閉じる枝と残余葉の網羅性、提供されたテープの受理、素数検査器と点検査器の健全性を要求する。中間の MiddleInput は、省略枝のCRT除外と、各型の実セレクター・元行列・保存証人の対応を要求する。共通の TCPInput に残るのは 3≤K、2K+1<p、有限行の係数・許容性と、K を超えて (p−3)/2 までの各次数に適用できる先頭係数非零の行である。上側には幾何的な一軌道の構成と 4p 整除性、低位数での点数上界、補正 E2、不等位数 H2、重み付き約数和からの計数上界が残る。整数証明書の個別再生は今回の作業に含めていない。

再現

このディレクトリが Lake のパッケージのルートである。lean-toolchain で Lean 4.24.0 を指定し、lake-manifest.json で mathlib と依存をコミット単位で指定する。

    lake build
    lake env lean Audit.lean
    lake env lean KernelCheck.lean

外部依存を初めて取得する環境では公式 mathlib キャッシュを使える。

    lake exe cache get

Audit.lean はコンパイル済み環境内の Baragar 名前空間に属する各定理について、推移的な公理依存を調べる。許容するのは Lean 標準の propext、Classical.choice、Quot.sound。個々の定理の型に明示した仮定は別途読む必要がある。作業結果は同梱の BUILD_LOG.txt と AUDIT_LOG.txt に記録する。

KernelCheck.lean は外部依存だけを読み込んだ環境を出発点とし、このプロジェクトの定義・補題・定理をモジュール順に Lean カーネルへ再提出する。非公開の補題も定義元モジュールで選ぶ。結果は KERNEL_LOG.txt に記録する。

依存資料の固定値

親G6　b3aeb63821695e7bdb908c966c9d65c2e7276fa2709ffba1d2ad14e03b5e6a09
G6追補　f7d4c3891ded74ff178ceef7d5e0b00b1b34d0d10ab2285ea9c47b5bec131b93
全素数接合報告の目録　0ce8db4ea14ef7a7459c76799728a9aa56cf8f175985d7bdf3fd74f87e60babe
