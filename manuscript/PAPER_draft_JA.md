# 素数を法とするマルコフ三つ組の強近似 — Baragar 予想の計算機援用証明

**Kokoromil**

研究ノート 改訂稿（2026年12月18日、初稿12月14日）

研究補助：Claude（Anthropic）、Codex（OpenAI）

---

## 要旨

方程式
$$
x^2+y^2+z^2=3xyz
$$
の原点以外の $\mathbf F_p$-解を頂点とし、三つの Vieta 対合で辺を張ったグラフを $\mathcal G_p$ と書く。Baragar（1991）は、すべての素数 $p$ について $\mathcal G_p$ が連結であると予想した。これは、正整数のマルコフ三つ組を法 $p$ で還元した像が、原点以外のすべての解を尽くすという主張（素数を法とする強近似）と同値である。

本稿では、この予想をすべての素数について証明する。証明は素数の大きさで次の四つの範囲に分かれる。

| 範囲 | 方法 |
|---|---|
| $p\le 393$ | 全頂点の直接探索 |
| $393<p\le 10^{72}$ | 整数行列の階数証明書と輸送定理 |
| $10^{72}<p\le 10^{158.947564}$ | 同上（258型の型証明書と28型の D2 証明書による算術被覆） |
| $p\ge 5\cdot10^{158}$ | 有限体上の曲線の点数評価と約数評価 |

中間二つの範囲では、行列の階数から連結性を導く**輸送定理**（第3節）を用い、有限個の整数行列式の値と、その最大公約数の素因数分解を証明書として使う。上側では Tang の幾何評価と、極大約数の個数・約数の個数に関する明示的な上界を組み合わせる。型証明書の行列式（最大で1,586次）は、GPU 上の剰余計算と中国剰余定理による復元で厳密に求めた（§4.4）。範囲の継ぎ目には素数の抜けがないことを、隣り合う素数の素数性証明と、その間の整数の合成数証人で確認した。

本稿の証明は計算機援用証明であり、大量の整数計算を含む。計算はすべて保存・封印し、独立な実装で再検算した。外部の査読は未了である。

---

## 1　序論

### 1.1　問題

素数 $p$ に対し
$$
X^*(p)=\{(x,y,z)\in\mathbf F_p^3 : x^2+y^2+z^2=3xyz\}\setminus\{(0,0,0)\}
$$
とおく。頂点は**順序付き**の三つ組で、座標が零のものも含む。三つの Vieta 対合
$$
R_1(x,y,z)=(3yz-x,\,y,\,z),\quad R_2(x,y,z)=(x,\,3xz-y,\,z),\quad R_3(x,y,z)=(x,\,y,\,3xy-z)
$$
は $X^*(p)$ を保つ。$\mathcal G_p$ は頂点集合 $X^*(p)$、辺を $R_1,R_2,R_3$ で定める無向グラフである。

> **Baragar 予想.** すべての素数 $p$ について $\mathcal G_p$ は連結である。

**主定理.** すべての素数 $p$ について $\mathcal G_p$ は連結である。

**系（素数を法とする強近似）.** すべての素数 $p$ について、正整数のマルコフ三つ組全体を法 $p$ で還元する写像は $X^*(p)$ への全射である。

系は主定理から直ちに従う（§2.3）。

### 1.2　これまでの結果

- Markoff（1879–80）は、方程式の正整数解がすべて $(1,1,1)$ から Vieta 対合の繰り返しで得られること（マルコフ木）を示した。
- Baragar（1991）が上の予想を立てた。
- Bourgain–Gamburd–Sarnak（2016）は、例外となる素数の集合が極めて疎であることを示し、$\mathcal G_p$ に巨大な連結成分があることを証明した。
- Chen（2024）は、連結成分の大きさがすべて $p$ で割り切れることを示し、BGS と合わせて、例外の素数が高々有限個であることが従った。Martin（2025）はこの定理に別証明を与えた。
- Eddy–Fuchs–Litman–Martin–Tripeny（2025）は、$p>3.45\cdot10^{392}$ のすべての素数で連結であることを示した。
- Brown（2025）は連結性を判定するほぼ線形時間のアルゴリズムを与え、有限範囲を検証した。
- Martin（arXiv:2510.07577）は、ある次元条件から連結性を導く判定法を与えた。本稿の輸送定理はこれを基礎にしている。
- Tang（aiXiv:2611.00017v6）は、$5\le p\le10^{84}$ と $p\ge10^{151}$ で連結であることを主張している。本稿の上側の証明では、同稿の命題2.3・3.2を引用する（§7）。

### 1.3　証明の概略

**中間の範囲（§§3–6）.** Martin の判定法では、ある関数空間が十分大きいこと、すなわち「許される多項式」が各次数にあることを示せば、グラフが連結になる。許される多項式は、素数 $p$ ごとに決まる**実 selector**（$p\pm1$ の約数の集合）から作られる。本稿の輸送定理（定理 TC）は、有限の整数行列 $M_S(K)$ の最大小行列式の最大公約数 $g$ が $p$ で割れなければ、$S$ を含む実 selector をもつすべての素数 $p$ で $\mathcal G_p$ が連結であることを示す。こうして、一つの整数行列（**型**）が、合同条件で指定される無限個の素数を一度に処理する。

型は三種類を用いる。

- **D2 型**（28型）：$p\pm1$ の2冪、27、25、49 の不足、または小さい奇素数の分離による型。
- **U 型** $U(q)$：奇素数 $q\le397$ が $p^2-1$ を割らないときに使う型。
- **R 型** $R(r)$：$p^2-1$ の「奇数側」の最小素因数 $r$ による型。

素数の剰余による場合分けで、$393<p\le10^{158.947564}$ のすべての素数がいずれかの型に入ること（**算術被覆**）を示す。場合分けからこぼれる候補は有限個の整数（63個）になり、すべて合成数である。

**上側（§7）.** 連結でないと仮定すると、主成分の補集合が $4p$ 点以上をもつ。一方、有限体上の曲線の点数評価（Stepanov 型の補助多項式と Wronskian 法。付録 C）から、補集合の大きさは $p$ の約数の個数で抑えられる。約数の個数に関する明示的な上界を入れると、$p\ge5\cdot10^{158}$ で矛盾が出る。

### 1.4　証明の身分

本稿の証明は計算機援用証明である。用いた計算は次のとおり。

1. 286個の整数行列の最大小行列式（D2 の56本、U/R の1,290本）と、その最大公約数の完全素因数分解。U/R 型は GPU を用いて厳密に計算した（§4.4）。
2. 中間域の合同式の場合分けと、こぼれる63個の整数の合成数証人。
3. $p\le393$ の77個の素数での全頂点探索。
4. 上側で使う約数個数の上界の数値証明書（区間演算による積分セル計91万余）。
5. 範囲の継ぎ目にある素数の素数性証明。

これらはすべて保存し、SHA-256 で封印した（§9）。研究内では、元の作業とは別の実装で、全項目を再検算した。一般定理の証明（輸送定理、帯の公式、上側の幾何評価）は研究稿として本文または付録に示す。外部の査読と、証明全体の形式検証はまだである。証明支援系 Lean 4 では、計算記録を入力として、主定理までを形式化した（§10）。

---

## 2　準備

### 2.1　二つの規約

本稿の大部分では、全座標を3倍した**正規化式**
$$
x^2+y^2+z^2=xyz
$$
を用いる。対合は $v_x(x,y,z)=(yz-x,y,z)$ などとなる。$p\ne3$ では $(u,v,w)\mapsto(3u,3v,3w)$ が古典式の解を正規化式の解に移す全単射であり、各対合と可換である（例えば $3(3vw-u)=(3v)(3w)-3u$）。よって $p\ge5$ では二つのグラフは辺のラベルまで含めて同型である。

$p=2,3$ は古典式で直接確かめる。$p=2$ の非原点解は4点、$p=3$ は8点で、いずれも一つの軌道をなす。なお $p=3$ では正規化式の非原点解は空であり、正規化式で「すべての素数で非原点解がちょうど一つの軌道をなす」と述べると $p=3$ で偽になる。主定理は古典式で述べる。

### 2.2　群と軌道

$H=\langle v_x,v_y,v_z\rangle$ を Vieta 群とする。$\Gamma$ を、$H$、座標置換、二座標の符号変更 $(x,y,z)\mapsto(x,-y,-z)$ などで生成される群とする。$H$ は $\Gamma$ の正規部分群で、$B=V_4\rtimes S_3\cong S_4$ が $H$ の軌道の集合に作用する。$\mathcal G_p$ の連結性は、$H$ が $X^*(p)$ 上で推移的であることと同値である。

### 2.3　系の証明（整数軌道への持ち上げ）

古典式で正整数解の一座標を変えると、新しい座標は $c'=3ab-c=(a^2+b^2)/c>0$ となり、正値性が保たれる。主定理により、$\mathcal G_p$ で $(1,1,1)$ から目標の点へ至る Vieta の語がある。同じ語を整数上で $(1,1,1)$ に作用させると、各段で正整数解が得られ、最後の解は目標と法 $p$ で合同になる。よって還元写像は全射である。

注意として、素数冪や合成数を法とする全射は、この議論からは従わない。例えば法4では、原始解 $(1,3,3)$ は $(1,1,1)$ の軌道に入らない。

---

## 3　輸送定理

この節では、整数行列の階数から $\mathcal G_p$ の連結性を導く定理を述べる。以下 $p$ は奇素数、$X=x^2$ とする。

### 3.1　記号

**入力多項式.** 整数係数の二変数多項式
$$
f_N(X,Y)=\sum_{i=0}^N a_{N,i}\,X^{N-i}(X-4)^iY^i,\qquad a_{N,i}=(-1)^i\Bigl[\tbinom{N+i}{N-i}+\tbinom{N+i-1}{N-i-1}\Bigr]
$$
を用いる（範囲外の二項係数は0）。

**写像 $\Phi$.** 三変数単項式から一変数多項式への整数線形写像 $\Phi$ を、指数を降順 $r\ge s\ge t$ に並べたうえで次の再帰で定める。

- $s=0$ なら $\Phi(x^r)=x^r$。
- $t=0<s$ なら $\Phi(x^ry^s)=2\,\Phi(x^{r-1}y^{s-1}z)$。
- 三指数が正なら、マルコフ関係 $xyz=x^2+y^2+z^2$ で総次数を下げる。

総次数が毎回減るので再帰は停止する。$\Phi$ は変数の置換と Vieta 変換で不変であり、任意の有限な $\Gamma$-不変点集合の上で和を保つ。$\Phi$ は $\mathbf Z$-線形だが、$\mathbf Z[X]$-線形ではない。

**消滅多項式.** $\psi_e(X)$ を $2+\zeta_e+\zeta_e^{-1}$ の最小多項式とする（$\psi_2=X$、$e\ge3$ では次数 $\varphi(e)/2$）。
$$
\mathrm{ann}_N(X)=\prod_{e\mid N,\ e\ge2}\psi_e(X),\qquad \deg\mathrm{ann}_N=\lfloor N/2\rfloor .
$$

**実 selector.** $a=(p-1)/2$、$b=(p+1)/2$ とし、
$$
A(p)=\{e\ge2 : e\mid a \text{ または } e\mid b\}
$$
とおく。$p\equiv1\pmod 4$（**minus 族**）では $\mathrm{Sel}(p)=A(p)$、$p\equiv3\pmod4$（**plus 族**）では $\mathrm{Sel}(p)=A(p)\setminus\{2\}$ とする。

**帯と不足.** 集合 $A$ に対し
$$
G_{A,N}=\prod_{e\mid N,\ e\in A}\psi_e,\qquad d_N=\lfloor N/2\rfloor-\deg G_{A,N}.
$$
水準 $N$ の**帯**を $[N-d_N+1,\,N]$（$d_N=0$ なら空）とし、どの $N\ge3$ の帯にも属さない $c\ge3$ の集合を $U_\infty(p)$ と書く。

**型行列.** 有限集合 $S\subset\{2,\dots,K\}$ について、行列 $M_S(K)$ の行を
$$
[X^3,\dots,X^K]\ \Phi\bigl(X^m\,G_{S,N}\,f_N\bigr)\qquad(3\le N\le K,\ 0\le m<d_N^S)
$$
とする。列は常に $X^3,\dots,X^K$ の $K-2$ 列である。

### 3.2　定理

**定理 TC（輸送定理）.** $K\ge3$ とし、$M_S(K)$ の $(K-2)$ 次小行列式が生成する整数イデアルに属する非零整数 $g$ をとる。素数 $p$ が

1. $\mathrm{Sel}(p)\cap[2,K]\subseteq S$、
2. $U_\infty(p)\subseteq[3,K]$、
3. $p\nmid g$、
4. $p>2K+1$

を満たせば、$\mathcal G_p$ は連結である。

**定理 TCP（点版）.** $p>2K+1$ を素数、$A=\mathrm{Sel}(p)\cap[2,K]$ とする。$\mathrm{rank}_{\mathbf F_p}M_A(K)=K-2$ かつ $U_\infty(p)\subseteq[3,K]$ なら、$\mathcal G_p$ は連結である。

実際の証明書では、$g$ として保存した二つ以上の最大小行列式 $\delta_i$ の Bézout 等式 $g=\sum u_i\delta_i$ を用いる。$g$ が全小行列式の最大公約数と一致する必要はない。

### 3.3　証明

**(a) 整数階数の輸送.** $A=\mathrm{Sel}(p)\cap[2,K]$ とする。条件1より $G_{S,N}=G_{A,N}H_N$ で、$H_N$ は整数係数のモニック多項式である。$H_N=\sum_jh_jX^j$ と展開すると
$$
\Phi(X^mG_{S,N}f_N)=\sum_jh_j\,\Phi(X^{m+j}G_{A,N}f_N)
$$
であり、全項で $m+j<d_N(p)$。よって $M_S(K)=L\,M_A(K)$（$L$ は整数行列）となり、Cauchy–Binet の公式からイデアルの包含 $I_{K-2}(M_S)\subseteq I_{K-2}(M_A)$ が従う。$p\nmid g$ より $\mathrm{rank}_{\mathbf F_p}M_A(K)=K-2$。これで定理 TC は定理 TCP に帰着する。以下では TCP を示す。

**(b) 行の許容性.** $\mathcal P(\mathbf F_p)$ を、すべての有限 $\Gamma$-不変点集合の上で和が0になる一変数多項式（$x^p-x$ を法とする関数）の空間とする。$\rho(x,y,z)=(x,z,xz-y)$ とおくと、整数マルコフ環で次の恒等式が成り立つ。
$$
(\rho-1)H_N=U_{N-1}(x)\,f_N(x^2,y^2),\qquad
H_N=(-1)^{N+1}\sum_{k=0}^{2N}\tbinom{2N}{k}(-z)^{2N-k}y^kU_{N+k-1}(x).
$$
ここで $U_r$ は第二種 Chebyshev 多項式を $U_{r-1}(t+t^{-1})=(t^r-t^{-r})/(t-t^{-1})$ と正規化したものである（証明は付録 A.3）。第一座標を固定した $\rho$-軌道で和をとると、$U_{N-1}(\xi)\ne0$ なら和は0（望遠和）。$U_{N-1}(\xi)=0$ なら、$t^2-\xi t+1=0$ の根 $t$ について $e=\mathrm{ord}(t^2)$ が $N$ と $a$ または $b$ を割るので、$G_{A,N}(\xi^2)=0$ となる。$\xi=0$ は minus 族では $\psi_2$ が消し、plus 族では $y^2+z^2=0$ の非零解がないことによる。よって $\Phi(X^mG_{A,N}f_N)\in\mathcal P(\mathbf F_p)$。

**(c) 上半域の係数公式.** 整数モニック基底 $b_B(X)=\sum_{r=0}^B\binom{2r}{r}\frac{1}{1-2r}X^{B-r}$ をとる。次の二つの一般式を用いる（付録 A に証明を収録する）。

- **(B0′) 次数上界（BAND）.** 任意の $A\ge0$ について $\deg\Phi(X^Af_N)\le N$。
- **(H) 上半域公式.** $N\ge3$、$A\ge0$、$0\le j<N/2$ について
$$
[b_{N-j}]\,\Phi(X^Af_N)=\frac1N\tbinom{2N-j-1}{j}\sum_{\beta\in\mathrm{Roots}(\mathrm{ann}_N)}w_\beta\,\beta^{A+j}(4-\beta)^{N-j},
$$
ただし $w_\beta=2$（$\beta\ne0$）、$w_0=1$、$0^0=1$。

**(d) 帯が本物の先頭次数を与えること.** $2N<p$ とし、$T=\mathrm{ann}_N/G_{A,N}$ の相異なる根を $\beta_1,\dots,\beta_d$（$d=d_N(p)$）とする。(H) を $X^mG$ の係数で結合すると、上端 $d\times d$ の係数行列は
$$
\det B=N^{-d}\Bigl(\prod_jC_j\Bigr)4^{d(d-1)/2}\prod_iw_iG(\beta_i)(4-\beta_i)^{N-d+1}\prod_{i<k}(\beta_k-\beta_i)^2,\qquad C_j=\tbinom{2N-j-1}{j}
$$
となり、$2N<p$ では各因子が非零である。よって帯 $[N-d+1,N]$ の各次数 $c$ について、$\mathcal P(\mathbf F_p)$ に次数ちょうど $c$ の多項式がある。

**(e) 尾の水準の選び方.** $M=(p-3)/2$ とする。$K<c\le M$ を任意にとる。$c\notin A(p)$ なら $N=c$ とすれば $c$ は帯の最上端で、$2N\le p-3$。$c\in A(p)$ なら $c$ は $a$ または $b$ の真の約数なので $c\le(p+1)/4$ であり、条件2から $c$ を含む帯の水準 $N\le2c-2$ がとれて $2N\le p-3$。いずれの場合も (d) が使える。

**(f) 低次数の三制約.** $3\le L\le M$ に対し
$$
E_L=\Bigl\{\textstyle\sum_{j=0}^Lc_jX^j : c_0=0,\ c_1-12c_2=0,\ \sum_j\binom{2j}{j}c_j=0\Bigr\}
$$
とおくと、$\dim E_L=L-2$ で、高係数への射影 $E_L\to[X^3,\dots,X^L]$ は同型である（低係数を決める行列式は30）。(a) の満列階数と (e) から $E_M\subseteq\mathcal P(\mathbf F_p)$。奇数次の単項式は符号変更により $\mathcal P(\mathbf F_p)$ に入る。よって $\mathcal P(\mathbf F_p)$ は次元 $p-4$ の空間 $W=E_M(x^2)+\mathrm{span}\{x,x^3,\dots,x^{p-2}\}$ を含む。

**(g) 点数ベクトルと最後の二本.** 全マルコフ点の第一座標の点数ベクトルは
$$
Y_M=e_{p-1}+\sum_{j=0}^{(p-1)/2}\tbinom{2j}{j}e_{2j}
$$
である。Martin の (4.2) に印刷された式は最高係数を $2e_{p-1}$ としており、1だけ過大である（$\sum_{\alpha\in\mathbf F_p}\alpha^{p-1}=-1$ による。例えば $p=13$ で実測は2）。$W^\perp=\mathrm{span}\{Y_M,e_0,Y_0,Y_p\}$（$Y_0=e_2-12e_4$、$Y_p=e_{p-1}/4$）であり、
$$
q_1=\Phi\bigl((x^{p+1}-x^2)y^2\bigr),\qquad q_2=\Phi\bigl((x^{p+1}-x^2)[\tfrac23(y^4+y^2z^2)+\tfrac16x^2y^2]\bigr)
$$
は $\mathcal P(\mathbf F_p)$ に属し、$\begin{pmatrix}q_1\\q_2\end{pmatrix}(Y_0,Y_p)=\begin{pmatrix}-4&2\\0&20\end{pmatrix}$（行列式 $-80$）。よって $\mathcal P(\mathbf F_p)^\perp=\mathrm{span}\{Y_M,e_0\}$ となり、Martin の判定法（Theorem 4.7、$\kappa=0$）から原点以外の $\Gamma$-軌道は一つである。ただし Martin の Corollary 4.2 は $\pm2$ のファイバーを除外しているので、例外ファイバーについて次の補足を用いる：原始 split トレースのファイバーは $p-1$ 点を一つの軌道が占め、他の軌道の点数関数は0になる。三座標がすべて $\{0,\pm2\}$ に入る非原点は、$x^2+y^2+z^2-xyz$ の値が 4, 8, 20 のいずれかになるので解ではない（$p\ge11$）。

**(h) Vieta 群への降下.** $B\cong S_4$ は $H$-軌道の集合に推移的に作用し、$(3,3,3)$ を含む $H$-軌道の安定化群は $S_3$ を含む。よって $H$-軌道の個数は1または4。4のとき、二座標符号変更は固定軌道をもたない。一方、$L=p-1$（minus）または $p+1$（plus）は4の倍数であり、原始 $L$ 乗根 $\zeta$ のトレース $\xi$ を第一座標とするファイバーでは、二つの Vieta の積の $L/4$ 乗が $-I$ になる。よって符号変更はある $H$-軌道を固定し、4の場合は起こらない。ゆえに $H$-軌道は一つで、$\mathcal G_p$ は連結である。$\square$

**注意.** TCP の小さい標数の除外は、$2N<p$、$p\ge11$（行列式30と $-80$）、$L\ge12$ ですべて尽くされる。

---

## 4　型と無限帯の有限化

### 4.1　型の定義

$D\ge3$ に対し、型の無限 selector を次のように定める（minus 族ではそのまま、plus 族では2を除く）。

- **素数冪型** $D=q^k$：$\bar A_D=\{e\ge2 : D\nmid e\}$。$A(p)\subseteq\bar A_D$ は、$q$ が奇数なら $v_q(p^2-1)\le k-1$、$q=2$ なら $v_2(E)\le k-1$ と同値。ここで $E$ は $a,b$ のうち偶数のほう、$O$ は奇数のほうである。
- **分離型** $D=2q$：$\bar A_D$ は、「$q$ で割れ、かつ $q$ より小さい素因数をもつ」という二条件を同時には満たさない $e\ge2$ の全体。$A(p)\subseteq\bar A_{2q}$ は、条件 $\mathrm{Sep}_q(p)$：「$q\nmid p^2-1$、または $q$ を含む側（$E$ か $O$）が $q$ より小さい素因数をもたない」と同値。

**U 型** $U(q)$ は $D=q$（奇素数）の素数冪型であり、$q\nmid p^2-1$ のとき使える。**R 型** $R(r)$ は $D=2r$ の分離型であり、$r$ が $O$ の最小素因数のとき使える。

### 4.2　補題 C2（無限帯の有限化）

**補題.** 型の selector が $D$ のすべての倍数を欠くとし、$\delta=\deg\psi_D$ とする。このとき $d_{jD}\ge j\delta$ であり、帯 $[j(D-\delta)+1,\,jD]$ は $j\ge\lceil D/\delta\rceil-1$ で隣り合って $[c_0,\infty)$ を覆う。

**証明.** $\varphi(Df)\ge\varphi(D)\varphi(f)$ と $\sum_{f\mid j}\varphi(f)=j$ から $d_{jD}\ge\sum_{f\mid j}\deg\psi_{Df}\ge j\delta$。$\square$

$c<c_0$ の部分は、$c$ を含む帯の水準が $N\le2c-1$ に限られるので、有限の計算で $U_\infty$ が決まる。各型の証明書では、$U_\infty\subseteq[3,K]$ をこの方法で確かめた。

### 4.3　証明書

各型について、次を保存した。

- 型行列 $M_S(K)$ の定義（原子データから再構成可能）と、その SHA-256。
- 符号付き最大小行列式（二つ以上）の整数値。
- Bézout 等式 $g=\sum u_i\delta_i$ と、$g$ の完全素因数分解。
- 補題 C2 による $U_\infty\subseteq[3,K]$ の確認。

型の**厳密閾値**を $\max(2K+1,\ P^+(g))$（$P^+(g)$ は $g$ の最大素因数）とすると、閾値を超える素数で条件3・4が成り立つ。

| 族 | 型数 | 最大 $K$ | 最大 $P^+(g)$ | 最大閾値 |
|---|---:|---:|---:|---:|
| D2 | 28 | 196 | 389 | 393 |
| U/R | 258 | 1588 | 3169 | 3177 |

U/R の258型は、minus・plus の両族で $5\le q\le397$ のすべての素数 $q$ に対する $U(q)$ と、採用した $r$ に対する $R(r)$ からなる。保存した整数は1,290個である。

### 4.4　証明書の計算（GPU による厳密計算）

U/R 型の行列は最大で1,985行×1,586列（minus $U(397)$、$K=1588$）になり、最大小行列式は数十万ビット以上の整数である。これらは浮動小数点の近似ではなく、次の手順で**厳密な整数**として求めた。

1. **原子表.** 型行列の成分は、$\Phi(X^Af_N)$ の係数（原子）から組み立てる。必要な765準位（最大 $N=1588$）の原子を計算した。下半分の係数は、$\Phi$ の再帰を31ビットの素数を法として GPU 上で実行し、中国剰余定理（CRT）で整数に戻した。素数の個数は、成分の絶対値の証明済みの上界と、冗長分8個から決めた。上半分の係数は公式 (H) から整数のまま計算した。
2. **行列式.** 各型について、行列を多数の31ビット素数で還元し、素数ごとに LU 分解で小行列式の剰余を求め、CRT で整数に戻した。素数の個数は、Hadamard の不等式による行列式の上界 $2^H$ に対し、冗長分8個を除いた素数の積が $2^{H+2}$ を超えるようにとった。剰余への還元には、8ビット整数の行列積（Ozaki Scheme II の考え方）を用いた。
3. **独立チェッカー.** 生成とは別のプログラムで、各証明書の行列のハッシュ、剰余の範囲、冗長素数との整合、検算用素数での行列式の一致、$g$ の素因数分解を検査した。誤りを意図的に入れた4種類の証明書（剰余1個の誤り、整合した誤り、行列の成分の違い、計算途中の化け）は、すべて不合格になることを確かめた。

型ごとに保存した整数は5個（最大小行列式1個と、縁付き行列式4個）で、258型で1,290個である。

| 対象 | 計算 | 結果 |
|---|---|---|
| 258型の満階数（予備確認） | GPU、31ビット素数2個 | すべて階数 $K-2$ |
| $K\le600$ の151型 | CPU の厳密計算（FLINT） | チェッカーに全件合格 |
| $K>600$ の107型 | GPU（NVIDIA L4） | チェッカーに全件合格 |
| GPU と CPU の照合 | 同じ型を両方で計算（20件超） | 保存整数がバイト単位で一致 |

258型すべてで、$g$ から20000未満の素因数を除いた余因子は1であり、最大素因数は3169（$K=1588$）であった。GPU は NVIDIA RTX 5070 と L4 を用いた。GPU で主軸が0になった素数（計3個）は、CPU で計算し直した。

**注意.** この種の証明書では、小行列式の値を誤ると、$g$ が偶然小さい素因数だけになって「合格」に見えることがある。冗長素数による範囲検査と検算用素数は、これを防ぐために必須である。

---

## 5　小さい素数（$p\le393$）

$p\le393$ の77個の素数について、古典式の種点 $(1,1,1)$ から三つの Vieta 対合だけで幅優先探索を行った。各 $(x,y)$ について $z$ の二次方程式の判別式から全点数を別に数え、到達数が原点を除く全点数と一致することを確かめた。延べ3,420,912点である。$p=2$ は直接列挙した。よって $p\le393$ で主定理が成り立つ。

---

## 6　算術被覆（$393<p\le 10^{158.947564}$）

以下 $p>393$、$\varepsilon=1$（minus）または $-1$（plus）とし、$E=(p-\varepsilon)/2$（偶数）、$O=(p+\varepsilon)/2$（奇数）とおく。$\gcd(E,O)=1$ である。

### 6.1　D2 の根の外

**定理 D2.** $p>393$ が
$$
p\not\equiv1\pmod{1124388064800}\quad(\text{minus}),\qquad p\not\equiv-1\pmod{74801040398884800}\quad(\text{plus})
$$
を満たせば、$\mathcal G_p$ は連結である。ここで
$$
1124388064800=2^5\cdot3^3\cdot5^2\cdot7^2\cdot11\cdot13\cdot17\cdot19\cdot23,
$$
$$
74801040398884800=2^6\cdot3^3\cdot5^2\cdot7^2\cdot11\cdot13\cdot17\cdot19\cdot23\cdot29\cdot31\cdot37 .
$$

**証明.** 24型（$D=6,10,14,16,22,26,27,32,34,38,46,58,62,74$ の各族）のいずれかが使える条件を $C(p)$ とする。$C(p)$ が成り立たないとすると、$\mathrm{Sep}_3$ の否定から3は $E$ 側にある（3より小さい素数は2だけで、$O$ は奇数だから）。昇順の帰納法で、それまでの小さい素数はすべて $E$ 側にあり、$\mathrm{Sep}_q$ の否定が毎回 $q$ を $E$ 側に強制する。よって $C(p)$ の否定は弱い合同条件（法 $32125373280$ または $2137172582825280$）と同値であり、さらに追加の25型・49型を使えない条件 $25,49\mid p^2-1$ を加えたものが上の根である。各型の厳密閾値は393以下なので、定理 TC が適用できる。$\square$

### 6.2　根の内側

根の内側の素数は $p\ge1{,}124{,}388{,}064{,}801$ であり、U/R の最大閾値3177を大きく超える。

**(i) U 型.** $p>3$ では $3\mid p^2-1$ である。$5\le q\le397$ のある素数 $q$ が $p^2-1$ を割らなければ $U(q)$ を使う。

**(ii) R 型.** $3\le q\le397$ のすべての奇素数が $p^2-1$ を割るとし、$r$ を $O$ の最小素因数とする。$r>397$ と仮定すると、397以下のすべての奇素数が $E$ 側にあり、$4\prod_{3\le s\le397}s$ が $p-\varepsilon$ を割る。左辺は162桁で $10^{159}+1$ を超えるので、範囲内の $p$ では矛盾。よって $r\le397$。$O$ には $r$ より小さい素因数がないので $\mathrm{Sep}_r(p)$ が成り立ち、$r$ が採用パラメータなら $R(r)$ を使う。

**(iii) 省略した枝.** 採用していない $r$ の枝（各族24枝）では、$s<r$ に $p\equiv\varepsilon\pmod s$、$s=r$ に反対の符号、$r<s\le397$ には両符号を割り当てる。D2 の根と合わせた中国剰余定理の法は範囲の上端を超えるので、各符号配置は高々一つの整数を与える。minus で16,777,215通り、plus で46,137,343通りの配置を検査した結果、範囲内に残る整数は minus 18個、plus 45個で、すべて $2^{n-1}\not\equiv1\pmod n$ を満たす合成数である。検査は右端を $887\cdot10^{156}$（$>10^{158.947564}$）まで含めて行い、範囲を厳密に上端までに限った別実装とも63個の集合が一致した。

**(iv) 下側での簡略化.** $p\le10^{72}$ では、省略枝の最小パラメータは minus で257、plus で241である。$r$ がそれ以上なら $4\prod_{3\le q<r_0}q\mid p-\varepsilon$ で、左辺はそれぞれ102桁、97桁となり $10^{72}+1$ を超える。よって $r$ は常に採用パラメータであり、(iii) は不要である。

以上で、$393<p\le10^{158.947564}$ のすべての素数 $p$ が D2、U、R のいずれかの型に入り、定理 TC から $\mathcal G_p$ は連結である。

### 6.3　注意：固定した型の集合の限界

型の集合は有限なので、そのまま全素数に使うことはできない。例えば
$$
F=\mathrm{lcm}\Bigl(1124388064800,\ 4\prod_{3\le q\le397}q\Bigr)
$$
に対し $p=9F+1$ は166桁の素数で、286型のいずれも selector の包含条件を満たさない。上の被覆が範囲の上端で止まるのはこのためであり、上側は別の方法（§7）で扱う。なお、この素数自体については、補助 selector $\{e\ge2 : 32\nmid e\}$ から $K=192$ の行列を作り、その素数を法として階数190を確かめた（定理 TCP）。

---

## 7　上側（$p\ge5\cdot10^{158}$）

この節では正規化式を用いる。$N=p-1$、$P=p+1$、$\tau$ を約数の個数、$\omega$ を相異なる素因数の個数とする。

**命題.** $p_0=5\cdot10^{158}$ とする。すべての素数 $p\ge p_0$ について、$\mathcal G_p$ は連結である。$5^4<10^3$ より $p_0<10^{158.75}$ であり、§6 の範囲と重なる。

### 7.1　主成分と補集合

すべての正整数 $n$ で $\tau(n)\le50000\,n^{1/8}$ が成り立つ（各素数ごとの $(j+1)^8/q^j$ の最大値の積を有限計算で評価する）。また $n/\varphi(n)\le2^{\omega(n)}\le\tau(n)$。$\Lambda=50000P^{1/8}$ とおくと、$p\ge p_0$ で $\sqrt p>192\Lambda^3$ であり、特に $(p+1)\varphi(N)/N>16\sqrt p\,2^{\omega(N)}$。

$p\ge p_0$ では、原始的な split・nonsplit 座標を持つ点と、放物座標 $\pm2$ を持つ点は、一つの軌道 $C_0$ に入る（Tang [10, 命題2.3] に対応する独立な証明は付録 C）。二座標符号変更は軌道を軌道へ移す。実際、Vieta 反転とは可換で、座標置換による共役も二座標符号変更である。$p-1,p+1$ のうち4で割れる方のトーラスで生成元 $r$ を取ると、$-r$ も生成元である。従って $a=r+r^{-1}$ と $-a$ はともに原始的である。その正則な座標 $a$ を持つ点が存在する（付録 C）。その点と二座標符号変更後の点はすべて $C_0$ に属するため、各符号変更は $C_0$ を保つ。その補集合 $\mathcal B$ も符号変更および Vieta 反転で閉じる。

符号変更群の位数は4である。非自明な元が点を固定すると、符号を変える二座標がともに0になり（$p$ は奇素数）、マルコフ方程式から第三座標も0になる。原点は除いているので作用は自由であり、$4\mid|\mathcal B|$。一方、Chen の整除定理（Martin の軌道和による証明を形式化、付録 C）より $p\mid|\mathcal B|$。ゆえに $4p\mid|\mathcal B|$ であり、$\mathcal B\ne\varnothing$ なら $|\mathcal B|\ge4p$。この下界に Hasse–Weil 評価は使わない。

### 7.2　補集合の位数の評価

$\mathcal B\ne\varnothing$ と仮定する。$d_o$ を $\mathcal B$ の座標の最大位数、$m_o$ を $p\pm1$ の $d_o$ 以下の極大約数の個数とすると、$d_o\le4\sqrt p\,\Lambda^2$、$m_o\le2\Lambda$ より $24m_od_o<p$（標数条件）。位数上界は Tang [10, 補題2.2] に対応し、この範囲での独立な Lean 証明を付録 C に記す。

各座標を $r+r^{-1}$ と書き、$d$ を $\mathcal B$ の最大半位数（$\mathrm{ord}(r^2)$）とする（$d_o=2d$）。$n_\mp=(p\mp1)/2$ の $d$ 以下の極大約数の総数を $m$、総和を $E$、約数 $t\le d$ についての $\varphi(t)/t$ の和を $R$ とする。Tang の命題3.2の式 (4) は
$$
d^2<\tfrac{27}{2}m^2E,\qquad p\le m\bigl(\tfrac{27}{2}m^2+3\bigr)\,d\,R/2
$$
を与える。$E\le md$、$m\ge2$ を使って二式を掛けると
$$
p^2<\tfrac{87723}{128}\,m^9\,d\,R^2 .\tag{A}
$$

### 7.3　約数の個数の上界

$M_x$ を $p\pm1$ それぞれの $x$ 以下の極大約数の個数の和、$D_x$ を $x$ 以下の約数の個数の和とする。区間演算による数値証明書から
$$
M_x\le14285\,x^{a}P^{\eta},\qquad D_x\le210000\,x^{b}P^{\zeta},\qquad a=\tfrac{3}{50},\ \eta=\tfrac{11}{125},\ b=\tfrac{777}{10000},\ \zeta=\tfrac{807}{10000}
$$
が成り立つ。これから $m\le15000\,d^aP^\eta$、$R\le210000\,d^bP^\zeta$。

### 7.4　矛盾

$k=15000$、$v=210000$ とおくと $d^{1-3a}<\frac{27}{2}k^3P^{3\eta}$。これを (A) に代入すると、右辺を $p^2$ で割った値は
$$
\tfrac{87723}{128}k^9v^2\bigl(\tfrac{27}{2}k^3\bigr)^uP^s/p^2,\qquad u=\tfrac{8477}{4100}<\tfrac{207}{100},\quad s=\tfrac{1536717}{1025000}<\tfrac32 .
$$
$P\le\frac{1001}{1000}p$ より、$p\ge p_0$ でこの値は次の整数比較で $0.98$ 未満になる。
$$
\Bigl(\tfrac{87723}{128}k^9v^2\Bigr)^{100}\Bigl(\tfrac{27}{2}k^3\Bigr)^{207}\Bigl(\tfrac{1001}{1000}\Bigr)^{150}<\Bigl(\tfrac{98}{100}\Bigr)^{100}p_0^{50}.
$$
これは (A) に反する。よって $\mathcal B=\varnothing$ で、$\Gamma$ は推移的。$(3,3,3)$ が置換で固定されることから $H$ も推移的である。$\square$

### 7.5　別経路

上側には独立性の異なる別証明もある。

- **原経路**（$p\ge10^{158.947564}$）：型付き E1、補正 E2、相異なる位数に対する評価 H2（定数 4.370）、重み付き約数和。採用端で $0.99999996271914696\le\Xi/(4p)\le0.99999996271914697<1$。
- **数値積分を使わない経路**（$p\ge10^{228}$）：$\tau$ の初等的上界だけで (A) から矛盾を導く。
- **Tang の定理1.1を引用する経路**（$p\ge10^{151}$）：Tang の定理1.1は $p\ge10^{151}$ での連結性を主張する。これを引用する場合、§6 の被覆は $10^{151}$ まであれば足りる。§6 の被覆は $10^{158.947564}$ まで届くので、約8桁の重なりがある。ただし、この経路は同稿の計算補遺の全体に依存する。本稿ではその数値入力の全部は再計算していないので、主経路には §§7.1–7.4 を用いる。

---

## 8　範囲の接合

$L=10^{72}$、$\mathsf B=\lfloor10^{39736891/250000}\rfloor$（$=\lfloor10^{158.947564}\rfloor$）とする。$\mathsf B^{250000}<10^{39736891}<(\mathsf B+1)^{250000}$ を整数で確かめた。

| 継ぎ目 | 両側の素数 | 間の整数 |
|---|---|---|
| 下側／中間 | $L-117$、$L+39$ | 155個、すべて合成数証人あり |
| 中間／上側 | $\mathsf B-74$、$\mathsf B+40$ | 113個、すべて合成数証人あり |

4個の素数には素数性証明を与えた。§6 は $393<p\le\mathsf B$ を、§7 は $p\ge5\cdot10^{158}$ を覆い、両者は重なる。§5 と合わせて、すべての素数が覆われる。これで主定理の証明を終える。$\blacksquare$

---

## 9　計算の再現性

計算結果は次の封印にまとめた。

- **G6**：D2 の28型と U/R の258型の証明書、被覆の検査器、例外整数の証人。
  SHA-256 `b3aeb63821695e7bdb908c966c9d65c2e7276fa2709ffba1d2ad14e03b5e6a09`
- **G6 追補**：235型の行列式を定義から作り直した記録（7,913ファイル）。
  SHA-256 `f7d4c3891ded74ff178ceef7d5e0b00b1b34d0d10ab2285ea9c47b5bec131b93`

**独立検算.** 元の計算とは別の実装で次を再計算した。

- 保存整数1,290個から3,232万余の剰余を再計算し、258件の $g$ の余因子1を確認。
- D2 の28型の行列を原子データから組み立て、最大小行列式56個を整数演算で再計算。
- 235型について、行列を $\Phi$ の定義から作り直し、整数1,290個の一致を確認（G6 追補）。
- 被覆の場合分け（§6）を標準 Python だけで再構成。
- 上側の約数評価の数値積分（極大約数511,555セル、約数201,700セル、トーシェント重み201,700セル）を再実行。
- §5 の全探索、§8 の素数性証明と合成数証人。

**再実行.** 各封印フォルダで `python -B verify_seal.py --expect <SHA-256>`（同梱全ファイルの照合）、`verify_cover.py`（被覆の再構成）、`verify_ledger.py`（剰余と gcd の照合）などを実行する。

---

## 10　形式化の状況

証明支援系 Lean 4（4.24.0、mathlib）で、主定理を次の形の定理として形式化した（`Baragar.Stage1.classical_all_tang`）。

> 下の三つの入力が成り立てば、すべての素数 $p$ で $\mathcal G_p$ は連結である。

系（正整数解への持ち上げ）は `strongApprox_all_tang` である。使われる公理は `propext`、`Classical.choice`、`Quot.sound` だけである。

**仮定として残る入力。** 三つとも計算記録であり、引用した文献の定理は仮定に残っていない。

1. 156型・756本の符号付き行列式の値の等式（§4 の証明書のうち、Lean の中でまだ値を照合していないもの）。
2. 極大約数の評価 $M_x\le14285\,x^{a}P^{\eta}$（$p\ge5\cdot10^{158}$ の素数、$0<x<p-1$）。
3. 約数の評価 $D_x\le210000\,x^{b}P^{\zeta}$（同じ範囲の素数、$x>0$）。

**最新の形（2026年12月18日）.** 付録 C.2 の `Baragar.Independent.relaxed_cells` は、入力2・3の代わりに、極大約数の包絡 $J_{\mathrm L}$ について $\int_0^{6400}J_{\mathrm L}\le7193$ を区間ごとに保証する証明書（`Divisor.Mode.maximal.Cells 7193`）だけを取る。このとき残る入力は、1 とこの区間証明書の二つである。$J_{\mathrm L}$ の定義（指数の切り詰め）と予算 7193 には、Lean で扱いやすくするための余裕を取ってある。付録 A.7 (8) の保存済みの区間計算は、セルごとにこの証明書の形式どおりの量を求めており、計算機援用の意味で $\int_0^{6400}J_{\mathrm L}\le7141.25$ を与える。ただし、セルのデータを Lean が読める形で書き出してカーネルで照合する作業は済んでいないので、この入力は Lean の中では仮定のままである。

**Lean の中で証明したもの。**

- Martin の判定法、輸送定理 TC/TCP、全深さの公式 (H)（§3、付録 A.1–A.6）。
- 算術被覆（§6）と範囲の接合（§8）。上端は本文の $\mathsf B=\lfloor10^{39736891/250000}\rfloor$ をそのまま使う。
- $p\le393$ の77素数（§5）。外部の探索記録を入力にせず、Lean のカーネルの中で検査した。
- Chen の定理（Vieta 軌道の点数は $p$ で割り切れる）と、補集合が空でなければ $4p$ 点以上あること。Martin の軌道和による証明を形式化した。
- §7 で引用した Tang の補題2.2、命題2.3、命題3.2の式 (4)。$p\ge5\cdot10^{158}$ の範囲に限って証明した。原始的な split 座標どうしを結ぶ部分は、原典の Hasse–Weil 評価の代わりに、補助多項式による点数評価（Stepanov の方法）を使う別証である。
- §7.2–7.4 の不等式 (A) と整数比較。

**別の版。** 同じ結論を、より少ない入力から導く定理も形式化した。

- $p\ge10^{300}$ では、三つの入力のどれも使わずに連結性が証明されている（`connected_tail`）。
- 入力3を使わない版（`classical_all_of_maximal`）。§7.2 の和 $R$ を直接評価する。
- 入力2・3を、有限区間の積分の上界、さらに区間ごとの有限個の数値比較に置き換えた版。数値そのものの検証は含まない。

**検査。** 今回追加した147モジュール（2,667宣言）を先頭からビルドし直し、カーネルでの再検査と公理監査（517件）を行った。それ以前の部分の公理監査は10,049定理である。

形式化されていないのは、計算記録そのもの（上の入力1–3の数値）である。したがって、証明全体の形式検証はまだ完了していない。

---

## 11　文献の補正

証明の過程で、引用する文献に次の補正が必要であることを確認した。

1. **Martin（arXiv:2510.07577v2）の (4.2).** 点数ベクトルの最高係数は1だけ過大に印刷されている（§3.3(g)）。同 Corollary 4.2 は $\pm2$ のファイバーを除外しているので、例外ファイバーの扱いを補う必要がある。
2. **Eddy–Fuchs–Litman–Martin–Tripeny の補題2.1.** 射影三次曲線 $\alpha X^2Y-XY^2-XZ^2+\beta YZ^2=0$ の境界の列挙から点 $[1:\alpha:0]$ が抜けている。例：$p=11$、$\alpha=\beta=9$。このため同論文の定数 $6oe$、$4oe/p$ は、その代入からは直接出ない。また閾値の十進表記 $3.488\ldots\cdot10^{392}$ は、実際の積 $3.448\ldots\cdot10^{392}$ と食い違う。
3. **放物座標 $-2$ での回転.** 回転一回では元の直線を出ることがあり（$p=13$、$x=-2$、$(y,z)=(0,3)\mapsto(3,7)$）、回転の二乗を使う必要がある。

---

## 参考文献

1. A. Markoff, Sur les formes quadratiques binaires indéfinies, *Math. Ann.* 15 (1879); 17 (1880).
2. A. Baragar, *The Markoff equation and equations of Hurwitz*, Ph.D. thesis, Brown University, 1991.
3. J. Bourgain, A. Gamburd, P. Sarnak, Markoff triples and strong approximation, *C. R. Math. Acad. Sci. Paris* 354 (2016), 131–135.
4. J. Bourgain, A. Gamburd, P. Sarnak, Markoff surfaces and strong approximation: 1, arXiv:1607.01530.
5. W. Y. Chen, Nonabelian level structures, Nielsen equivalence, and Markoff triples, *Ann. of Math.* 199 (2024), 301–443.
6. D. E. Martin, A new proof of Chen's theorem for Markoff graphs, *Invent. Math.* 241 (2025), arXiv:2502.15960.
7. J. Eddy, E. Fuchs, M. Litman, D. E. Martin, N. Tripeny, Connectivity of Markoff mod-$p$ graphs and maximal divisors, *Proc. London Math. Soc.* 130 (2025), e70027, arXiv:2308.07579.
8. C. A. Brown, An almost linear time algorithm testing whether the Markoff graph modulo $p$ is connected, *Res. Number Theory* 11 (2025), arXiv:2401.00630.
9. D. E. Martin, Markoff triples and Nielsen equivalence in $\mathrm{SL}_2(\mathbf F_p)$, arXiv:2510.07577v2.
10. Q. Tang, Explicit connectivity bounds for Markoff graphs, aiXiv:2611.00017v6.
11. P. Corvaja, U. Zannier, Greatest common divisors of $u-1$, $v-1$ in positive characteristic and rational points on curves over finite fields, *J. Eur. Math. Soc.* 15 (2013).
12. D. McCullough, M. Wanderley, Nielsen equivalence of generating pairs of $\mathrm{SL}(2,q)$, *Glasgow Math. J.* 55 (2013).
13. K. Ozaki, Y. Uchino, T. Imamura, Ozaki Scheme II, *Int. J. High Perform. Comput. Appl.* (2026), arXiv:2504.08009.
14. L. de Moura, S. Ullrich, The Lean 4 theorem prover and programming language, CADE-28 (2021).

---

## 付録 A　一般式の証明

本文 §3.3 で使った一般式（A.1–A.6）と、§7.3 の約数個数の上界の導出（A.7）を収録する。A.1–A.6 は整数係数の恒等式であり、素数も有限体も仮定しない。記号は §3.1 に従い、$X=x^2$、$Y=y^2$ と書く。$\Phi$ は $\mathbf Z$-線形だが $\mathbf Z[X]$-線形ではないので、以下では $X$ の多項式を $\Phi$ の外へ出す操作を一度も行わない。

水準を $N$、シフトを $A$、深さを $k$（本文 (H) の $j$）と書く。数列 $f(A)$ に対するシフト作用素を $(\sigma f)(A)=f(A+1)$ とする。$U_r$ は $U_0=1$、$U_1=x$、$U_{r+1}=xU_r-U_{r-1}$ で定まる多項式であり、$U_{r-1}(t+t^{-1})=(t^r-t^{-r})/(t-t^{-1})$ を満たす。

A.1–A.6 の内容は Lean でも形式化されている（§10。次数上界は `ArbitraryBand.atom_band`、消滅子は `PhiAnnihilator.selectorRow_ann`、全深さの公式は `GreenBoundaryRoute.endpoint`）。ここでは人が読める形の証明を与える。各式は、一般証明とは別に、小さい範囲で定義どおりの再帰から計算した値と照合した（A.8）。

### A.1　$\Phi$ の基本性質

$F=x^2+y^2+z^2-xyz$、$\mathcal S=\mathbf Z[x,y,z]/(F)$ とする。

**補題 A.1.** (i) 任意の多項式 $P$ について $\Phi(FP)=0$。したがって $\Phi$ は $\mathcal S$ 上の $\mathbf Z$-線形写像を定める。(ii) 任意の $Q\in\mathbf Z[x,y]$ について $\Phi((xy-2z)Q)=0$。(iii) 三つの指数の偶奇が等しい単項式の像は、$X$ の整数多項式である。

**証明.** $\Phi$ は指数を並べ替えてから定義するので、変数の置換で不変である。よって再帰の二つの規則は、指数の順序によらず、任意の $a,b,c\ge0$ について
$$
\Phi(x^{a+1}y^{b+1}z^{c+1})=\Phi(x^{a+2}y^bz^c)+\Phi(x^ay^{b+2}z^c)+\Phi(x^ay^bz^{c+2}),\qquad
\Phi(x^{a+1}y^{b+1})=2\,\Phi(x^ay^bz)
$$
の形で成り立つ。これは単項式に対する (i)、(ii) であり、線形性から一般の場合が従う。(iii) 再帰の各段階で三つの指数の偶奇は同時に反転する。軸に達したとき二つの指数は0なので、残る指数は偶数である。$\square$

**補題 A.2（Vieta 不変性）.** $\nu(x,y,z)=(x,y,xy-z)$ とすると、任意の $P\in\mathcal S$ について $\Phi(\nu P)=\Phi(P)$。したがって $\rho(x,y,z)=(x,z,xz-y)$ についても $\Phi(\rho P)=\Phi(P)$ であり、
$$
\Phi\bigl(g(x)\,(\rho H-H)\bigr)=0\qquad(g\in\mathbf Z[x],\ H\in\mathcal S).\tag{A.1}
$$

**証明.** $z'=xy-z$ とおくと、$\mathcal S$ で $z+z'=xy$、$zz'=x^2+y^2$。$k\ge1$ について $(z')^k-z^k=(z'-z)\,h_{k-1}(z,z')$ で、$h_{k-1}$ は完全対称式なので $\mathbf Z[x,y]$ に属する。$z'-z=xy-2z$ だから、$x^ay^b\bigl((z')^k-z^k\bigr)$ は $(xy-2z)$ と $\mathbf Z[x,y]$ の元の積であり、補題 A.1 (ii) により $\Phi$ で消える。$\rho$ は $y,z$ の交換と $\nu$ の合成である。$\rho$ は $x$ を固定するので $g(x)\rho H=\rho(g(x)H)$ であり、(A.1) が従う。$\square$

### A.2　次数上界 (B0′)

**補題 A.3.** 任意の $r,s,t\ge0$ について $\deg_x\Phi(x^ry^sz^t)\le\max(r,s,t)+\min(r,s,t)$。特に
$$
\deg_X\Phi(X^AY^i)\le\max(A,i).\tag{A.2}
$$

**証明.** $r\ge s\ge t$ と並べ、重みを $r+t$（総次数から中央値を引いた数）とする。再帰のどの子も総次数が1小さく、$s-1$ 以上の成分を二つ以上もつので中央値は $s-1$ 以上である。よって子の重みは親の重み以下である。軸 $x^r$ では出力の次数が重み $r$ に等しい。総次数に関する帰納法で結論を得る。$\square$

**形式的な境界平均.** $x=\infty$ での形式 Laurent 級数として
$$
\Delta=x(1-4x^{-2})^{1/2},\qquad\theta=\tfrac12(x+\Delta),\qquad\kappa=x/\Delta
$$
とおく。$\theta+\theta^{-1}=x$、$\kappa^2=x^2/(x^2-4)$ である。独立な変数 $w$ を用いて
$$
\mathsf Y=\kappa(w+w^{-1}),\qquad\mathsf Z=\kappa(\theta w+\theta^{-1}w^{-1}),\qquad
\mathcal M(x^ry^sz^t)=\mathrm{CT}_w\bigl(x^r\,\mathsf Y^s\mathsf Z^t\bigr)
$$
と定め、線形に延長する（$\mathrm{CT}_w$ は $w^0$ の係数）。$\mathcal M$ は $x$ を特別扱いする。

**補題 A.4.** (i) $\mathcal M(x^r)=x^r$。(ii) $\mathcal M$ は $y,z$ の交換で不変。(iii) $\mathcal M$ は、変数名を固定した補題 A.1 の二つの規則を満たす。(iv) $\mathcal M(x^ry^sz^t)$ に現れる $x$ の最大指数は $r+\min(s,t)$ 以下。(v) $\mathcal M(X^AY^i)=\binom{2i}{i}X^{A+i}(X-4)^{-i}$。

**証明.** (ii) 変換 $w\mapsto\theta^{-1}w^{-1}$ は $\mathsf Y,\mathsf Z$ を交換し、定数項を保つ。(iii) 直接の計算で $\mathsf Y^2+\mathsf Z^2-x\mathsf Y\mathsf Z=\kappa^2(4-x^2)=-x^2$ となるので、$x^2+\mathsf Y^2+\mathsf Z^2=x\mathsf Y\mathsf Z$。これに単項式を掛けて定数項をとれば第一の規則を得る。第二の規則は $\mathrm{CT}_w(\mathsf Y^{s-1}\mathsf Z)=\tfrac x2\mathrm{CT}_w(\mathsf Y^s)$ と同値であり、$s=2k$ のとき $\binom{2k-1}{k}=\binom{2k-1}{k-1}=\tfrac12\binom{2k}{k}$ と $\theta+\theta^{-1}=x$ から従う（$s$ が奇数なら両辺は0）。(iv) $\mathsf Z^t$ の項の $w$ と $\theta$ の指数は等しく、それを $e$ とすると $|e|\le t$。$\mathsf Y^s$ と掛けて $w^0$ が生じるには $|e|\le s$ が要る。$\kappa$ の最大指数は0、$\theta^e$ の最大指数は $e$ である。(v) $\mathrm{CT}_w(\mathsf Y^{2i})=\binom{2i}{i}\kappa^{2i}$。$\square$

**命題 A.5（境界比較）.** 任意の $A,i\ge0$ について、
$$
\Phi(X^AY^i)-\binom{2i}{i}\frac{X^{A+i}}{(X-4)^i}
$$
に現れる $X$ の最大指数は $i$ 以下である。すなわち $X^{i+1}$ 以上の全係数で、$\Phi(X^AY^i)$ は第二項の展開と一致する。

**証明.** $A<i$ なら、(A.2) と補題 A.4 (iv) から両項とも次数が $i$ 以下である。$A\ge i$ とし、$x^{2A}y^{2i}$ から次の有限な木を作る。$x$ の変数名は固定する。$x$ の指数 $r$ が他の二つの指数 $s,t$ 以上である間は、補題 A.1 の規則で展開する。軸（$s=t=0$）に着くか、$r<\max(s,t)$ となったら、その枝を止める。展開する節点では $x$ の指数が最大なので、定義どおりの再帰が適用でき、補題 A.4 (iii) により同じ木が $\mathcal M$ にも適用できる。枝の重みは整数1または2だけである。

$s+t$ は規則の適用で増えないので、全節点で $s+t\le2i$。軸の葉では $\Phi=\mathcal M=x^r$ で差は0。他の葉では $r<\max(s,t)$ だから $\max(r,s,t)+\min(r,s,t)\le s+t\le2i$ かつ $r+\min(s,t)\le s+t\le2i$ であり、補題 A.3 と補題 A.4 (iv) から、$\Phi$ と $\mathcal M$ の $x$ の最大指数はともに $2i$ 以下である。よって根での差も同じ上界を満たす。補題 A.4 (v) を代入すれば結論を得る。$\square$

**補題 A.6.** 任意の $N\ge1$ について $\sum_{i=0}^Na_{N,i}\binom{2i}{i}=0$。

**証明.** $a_{N,i}=(-1)^i\frac{2N}{N+i}\binom{N+i}{N-i}$ であり、$a_{N,i}\binom{2i}{i}=2(-1)^i\binom Ni\binom{N+i-1}{N-1}$。$\binom{N+i-1}{N-1}$ は $i$ の $N-1$ 次多項式なので、その $N$ 階差分は0である。$\square$

**定理 A.7（(B0′)）.** 任意の $N\ge1$ と $P\in\mathbf Z[X]$ について $\deg_X\Phi\bigl(P(X)f_N(X,Y)\bigr)\le N$。

**証明.** $P=X^A$ としてよい。$(X-4)^i$ を展開すると
$$
X^Af_N=\sum_{i=0}^N\sum_{l=0}^ia_{N,i}\tbinom il(-4)^{i-l}X^{A+N-i+l}\,Y^i .
$$
各単項式に命題 A.5 を適用すると、$\Phi-\mathcal M$ の $X$ の最大指数は $i\le N$ 以下である。一方、補題 A.4 (v) と補題 A.6 から
$$
\mathcal M(X^Af_N)=X^{A+N}\sum_{i=0}^Na_{N,i}\tbinom{2i}{i}=0 .
$$
$\Phi(X^Af_N)$ は多項式なので、次数は $N$ 以下である。$\square$

誤差の上界 $i$ が第一の指数 $A$ によらないことが、$(X-4)^i$ を展開してから項ごとに比較する操作を可能にしている。

### A.3　コバウンダリと消滅子

**定理 A.8.** $N\ge1$ に対し
$$
H_N=(-1)^{N+1}\sum_{k=0}^{2N}\tbinom{2N}{k}(-z)^{2N-k}y^k\,U_{N+k-1}(x)\in\mathbf Z[x,y,z]
$$
とおくと、$\mathcal S$ で $(\rho-1)H_N=U_{N-1}(x)\,f_N(x^2,y^2)$ が成り立つ。

**証明.** $t^2-xt+1=0$ を満たす $t$ を添加し、$\phi_+=ty-z$、$\phi_-=t^{-1}y-z$ とおく。$F=0$ から
$$
\phi_+\phi_-=-x^2,\qquad\phi_+^2+\phi_-^2=(x^2-4)y^2-2x^2 .
$$
$p_N(v)=\sum_ia_{N,i}v^i$ は $p_N\bigl((u+u^{-1})^2\bigr)=(-1)^N(u^{2N}+u^{-2N})$ を満たす（Dickson 多項式の展開）ので、$f_0=2$ とおけば $f_{N+1}=(2X-(X-4)Y)f_N-X^2f_{N-1}$。これを二根の冪和の漸化式と比べて
$$
f_N(x^2,y^2)=(-1)^N\bigl(\phi_+^{2N}+\phi_-^{2N}\bigr).
$$
$\rho$ は $t$ を固定して延長でき、$\rho\phi_-=t\phi_-$、$\rho\phi_+=t^{-1}\phi_+$。また $H_N$ の定義を二項展開と見比べると
$$
(t-t^{-1})H_N=(-1)^N\bigl(t^{-N}\phi_-^{2N}-t^{N}\phi_+^{2N}\bigr).
$$
よって $(t-t^{-1})(\rho-1)H_N=(-1)^N(t^N-t^{-N})(\phi_+^{2N}+\phi_-^{2N})$ であり、両辺を $t-t^{-1}$ で割れば主張を得る。$\mathcal S$ は $\mathbf Z[x,y]$ 上自由で、$t$ の添加も自由拡大であり、$(t-t^{-1})^2=x^2-4$ は零因子でないから、この割り算は正当で、等式は $\mathcal S$ で成り立つ。$\square$

$\epsilon=1$（$N$ 偶数）、$\epsilon=0$（$N$ 奇数）とすると、$x^\epsilon U_{N-1}(x)$ は $X$ のモニック整数多項式で、次数は $\lfloor N/2\rfloor$ である。その根は $X=2+\zeta^k+\zeta^{-k}$（$\zeta=e^{2\pi i/N}$、$1\le k\le\lfloor N/2\rfloor$）で、すべて相異なる。根を $\zeta^k$ の位数 $e\ge2$ で分けると
$$
x^\epsilon U_{N-1}(x)=\prod_{e\mid N,\ e\ge2}\psi_e(X)=\mathrm{ann}_N(X)
$$
となり、§3.1 の定義と一致する。特に $\mathrm{ann}_N$ は平方因子をもたない。

**系 A.9（消滅子）.** 任意の $N\ge1$ と $P\in\mathbf Z[X]$ について $\Phi\bigl(P(X)\,\mathrm{ann}_N(X)\,f_N\bigr)=0$。したがって、$\mathbf Z[X]$ 上の任意の線形汎関数 $\lambda$ について、数列 $s(A)=\lambda\bigl(\Phi(X^Af_N)\bigr)$ は $\mathrm{ann}_N(\sigma)s=0$ を満たす。

**証明.** 定理 A.8 の両辺に $x^{2A+\epsilon}$ を掛け、(A.1) を適用する。$\square$

定理 A.8 を $\mathbf F_p$ 上で読んだものが、§3.3 (b) の行の許容性である。

### A.4　経路展開と最上端の係数

**経路展開.** 指数の三つ組 $(r,s,t)$ の上で、次の移動を考える。三成分が正のときは
$$
\mathsf P=(+1,-1,-1),\qquad\mathsf Q=(-1,+1,-1),\qquad\mathsf R=(-1,-1,+1)
$$
を各重み1で使う。一成分だけが0のときは、0の成分を増やす唯一の移動を重み2で使う。二成分が0（軸）なら停止する。置換不変性により、$\Phi(x^ry^sz^t)$ は、$(r,s,t)$ から軸に至る全経路について、重みの積と軸の指数 $e$ の単項式 $x^e$ を掛けたものの和に等しい。

$N\ge1$、$k\ge0$、$c\ge0$ に対し $\mu_{N,k}(c)=[X^{N-k}]\Phi(X^cY^N)$ とおく。これは $(2c,2N,0)$ から出て、指数 $2(N-k)$ の軸の点に終わる経路の重み付き個数である。経路の長さは $2c+2k$ で、$\mathsf P$ の回数は、第一軸に終わるなら $N$、他の二軸に終わるなら $k$ である。そこで
$$
\mu_{N,k}(c)=Q_{N,k}(c)+K_{N,k}(c)
$$
と分ける。$Q_{N,k}$ は第一軸に終わる経路、$K_{N,k}$ は他の二軸に終わる経路の寄与である。

**補題 A.10.** $N>2k$ とする。(i) $c\ge N-k$ なら $Q_{N,k}(c)=\binom{2N}{N}4^{c-N+k}\binom{c+k-1}{N-1}$、$c<N-k$ なら $Q_{N,k}(c)=0$。(ii) $k\ge1$ なら $(\sigma-4)^NQ_{N,k}=0$。$k=0$ なら $(\sigma-4)^NQ_{N,0}(A)=\binom{2N}{N}\delta_{A,0}$。(iii) $K_{N,0}(c)=L_N(c)$。ここで
$$
L_h(c)=\sum_{v\in\mathbf Z}\tbinom{2c}{c+hv}=\frac1h\sum_{\zeta^h=1}(2+\zeta+\zeta^{-1})^c .
$$

**証明.** (i) 第一軸に終わる経路を終点から逆にたどる。ある時刻より後に残る $\mathsf P$ の回数は $N$ 以下なので、第一成分は常に $2(N-k)-N=N-2k>0$ 以上である。よってこの族は、第一成分が0になる境界を使わない。残る二成分 $(s,t)$ だけを見ると、$\mathsf P$ は $(s,t)$ をともに1減らし、$\mathsf Q,\mathsf R$ は和を保ち、片方が0のときは重み2で内側へ戻る。原点 $(0,0)$ を吸収点とし、$\mathsf P$ に $x$、$\mathsf Q,\mathsf R$ に $x^{-1}$ の重みを付けた全経路の母関数を $\mathcal P_{s,t}$ とすると、$\mathcal P_{0,0}=1$ と、補題 A.4 (iii) と同じ二つの漸化式を満たす。和 $s+t=2h$ ごとに、和を保つ移動の行列 $T$ について $I-x^{-1}T$ は $x^{-1}$ の形式冪級数として可逆なので、解は一意であり、$\mathcal P_{s,t}=\mathcal M(y^sz^t)$。逆に、$x^{2c}\mathcal M(y^{2N})$ の $x^{2(N-k)}$ の係数に寄与する経路は、上の評価により第一成分が常に正で、定義どおりの経路である。補題 A.4 (v) の $\mathcal M(y^{2N})=\binom{2N}{N}(1-4x^{-2})^{-N}$ を展開して (i) を得る。

(ii) $\binom{c+k-1}{N-1}$ を $c$ の $N-1$ 次多項式と読んだ式を $\widetilde Q(c)$ とすると、$(\sigma-4)^N\widetilde Q=0$。$k\ge1$ では $1-k\le c\le N-k-1$ で $\widetilde Q(c)=0$ なので $Q_{N,k}=\widetilde Q$。$k=0$ では $c=0$ だけが食い違い、$\widetilde Q(0)=(-1)^{N-1}4^{-N}\binom{2N}{N}$ から主張を得る。

(iii) $\mathsf P$ を使わない経路では、第一成分は毎回1減り、最後まで正である。第二成分は区間 $[0,2N]$ の上を動き、内部では左右に各重み1、端では内向きに重み2で動く。出発点は $2N$、終点は $0$ または $2N$、長さは $2c$。これは直線上の $\pm1$ 歩道を周期 $4N$ で折り返したものであり、個数は変位が $2N$ の倍数になる歩道の数 $\sum_v\binom{2c}{c+Nv}$ に等しい。第二の等号は1の冪根による選別である。$\square$

**補題 A.11（双対二項恒等式）.** $N\ge1$ について
$$
(X-4)^NY^N=\tbinom{2N}{N}X^N+\sum_{i=0}^{N-1}(-1)^{N-i}\tbinom{2N}{i}X^{i}f_{N-i}(X,Y).
$$

**証明.** $(u+u^{-1})^{2N}=\binom{2N}{N}+\sum_{m=1}^N\binom{2N}{N-m}(u^{2m}+u^{-2m})$ に $u^{2m}+u^{-2m}=(-1)^mp_m\bigl((u+u^{-1})^2\bigr)$ を代入し、$(u+u^{-1})^2=(X-4)Y/X$ とおいて $X^N$ を掛ける。$f_m=X^mp_m((X-4)Y/X)$ である。$\square$

**命題 A.12（最上端の係数）.** $N\ge1$、$A\ge0$ について
$$
[X^N]\,\Phi(X^Af_N)=(-1)^N(\sigma-4)^NL_N(A)=\frac1N\sum_{\zeta^N=1}\beta_\zeta^A(4-\beta_\zeta)^N,\qquad\beta_\zeta=2+\zeta+\zeta^{-1}.
$$
$A=0$ では $\beta_\zeta^0=1$ と読む。

**証明.** 補題 A.11 に $X^A$ を掛け、$\Phi$ と $[X^N]$ を適用する。左辺は $(\sigma-4)^N\mu_{N,0}(A)$。右辺では、定理 A.7 により $i\ge1$ の項が消え、軸の項が $\binom{2N}{N}\delta_{A,0}$、$i=0$ の項が $(-1)^N[X^N]\Phi(X^Af_N)$ を与える。補題 A.10 (ii)、(iii) により軸の項は $Q_{N,0}$ の寄与と相殺する。$\square$

### A.5　全深さの公式 (H)

$h\ge1$ に対し、状態 $0,\dots,2h$ の上の関数に作用する反射歩道の作用素 $T_h$ を
$$
(T_hf)(s)=f(s-1)+f(s+1)\ \ (0<s<2h),\qquad(T_hf)(0)=2f(1),\qquad(T_hf)(2h)=2f(2h-1)
$$
で定める。$\mathbf v_h$ を両端 $\{0,2h\}$ の指示関数、$\mathbf e_h$ を状態 $2h$ での値をとる汎関数とする。水準 $h-1$ の関数を水準 $h$ へ移す作用素を $(\Pi_hf)(s)=f(s-1)$（$1\le s\le2h-1$）、$(\Pi_hf)(0)=(\Pi_hf)(2h)=0$ とする。$T_h$ は移動 $\mathsf Q,\mathsf R$、$\Pi_h$ は移動 $\mathsf P$ に対応する。以下、$[\,\cdot\,]$ は条件が真なら1、偽なら0を表す。形式冪級数として
$$
\begin{aligned}
\mathcal R_h&=(I-zT_h)^{-1},\qquad\mathcal L_h(z)=\sum_{c\ge0}L_h(c)z^{2c},\\
g_{N,k}(z)&=\mathbf e_N\mathcal R_N\Pi_N\mathcal R_{N-1}\Pi_{N-1}\cdots\Pi_{N-k+1}\mathcal R_{N-k}\mathbf v_{N-k}
\end{aligned}
$$
とおく。$g_{N,0}=\mathcal L_N$ である（補題 A.10 (iii) の証明）。また
$$
z=\frac{u}{1+u^2},\qquad\delta=\sqrt{1-4z^2}=\frac{1-u^2}{1+u^2}
$$
で $u=z+O(z^3)$ を定めると、$\sum_c\binom{2c}{c+j}z^{2c}=u^{2|j|}/\delta$ から
$$
\mathcal L_h=\frac1\delta\cdot\frac{1+u^{2h}}{1-u^{2h}} .\tag{A.3}
$$

**命題 A.13（Green 関数の評価）.** $0\le k<N$ について
$$
\frac{g_{N,k}}{z^k}=\frac{1}{(1-4z^2)^k}\sum_{i=0}^k\epsilon_{N,k,i}\,\mathcal L_{N-i},\qquad
\epsilon_{N,k,i}=(-1)^{k-i}\tbinom{2N}{i}\tbinom{2N-k-i-1}{k-i}.
$$

**証明.** $h_0=N-k$ とし、独立な変数 $\eta$ をとる。ベクトル $\mathbf m_h$（$h\ge0$）を
$$
\mathbf m_0=0,\qquad\mathbf m_h=\mathcal R_h\bigl(\eta\,\Pi_h\mathbf m_{h-1}+[h=h_0]\,\mathbf v_h\bigr)
$$
で定める。$h<h_0$ では $\mathbf m_h=0$ であり、$\mathbf e_N\mathbf m_N=\eta^kg_{N,k}$ である。二変数 $V,W$ の多項式の上の線形汎関数 $\mathsf L$ を、$\mathsf L(V^sW^{2h-s})=\mathbf m_h(s)$、奇数次の単項式では0、と定める。$\mathsf L(1)=0$ である。

$\mathbf m_h$ の定義式の内部の成分は、$\mathsf L$ が二次曲線
$$
VW-z(V^2+W^2)=\eta
$$
の定義式の倍元を消すことを意味する。両端の成分は
$$
\mathsf L\bigl(V^{2h}-2zV^{2h-1}W\bigr)=[h=h_0]\qquad(h\ge1)\tag{A.4}
$$
を与える。反射対称性から、$\mathsf L$ は $V,W$ の交換で不変である。

係数体を拡大して $\gamma^2=\eta z/\delta^2$ とし、
$$
V=\gamma(t+t^{-1}),\qquad W=\gamma(ut+u^{-1}t^{-1})
$$
とおくと、これは上の二次曲線の式を満たす。$t$ と $t^{-1}$ は $V,W$ の一次式で書けるので、曲線の座標環は Laurent 多項式環 $\mathbf K[t,t^{-1}]$ と同一視でき、$\mathsf L$ はその上の線形汎関数とみなせる。$V,W$ の交換は $t\mapsto u^{-1}t^{-1}$ に対応するので
$$
\mathsf L(t^{-2m})=u^{2m}\,\mathsf L(t^{2m}).\tag{A.5}
$$
導分 $\mathcal D$ を $\mathcal DV=V-2zW$、$\mathcal DW=2zV-W$ で定めると、$\mathcal D$ は曲線に接し、$t$ で書けば $\mathcal D=\delta\,t\,\partial_t$ である。(A.4) から $\mathsf L(\mathcal DV^{2h})=2h\,[h=h_0]$。

$q_m=\gamma^{2m}(t^{2m}+t^{-2m})$ とおく。Dickson の展開
$$
q_m=\sum_{h=0}^md_{m,h}\,\gamma^{2(m-h)}V^{2h},\qquad d_{m,h}=(-1)^{m-h}\tfrac{2m}{m+h}\tbinom{m+h}{m-h}
$$
と (A.5) から、$C_m=(1+u^{2m})/(1-u^{2m})$ として
$$
\mathsf L(q_m)=\frac{C_m}{2m\delta}\,\mathsf L(\mathcal Dq_m)=\frac{h_0\,d_{m,h_0}}{m\,\delta}\,\gamma^{2(m-h_0)}C_m\quad(m\ge h_0),\qquad\mathsf L(q_m)=0\quad(m<h_0).
$$
一方 $V^{2N}=\binom{2N}{N}\gamma^{2N}+\sum_{m=1}^N\binom{2N}{N-m}\gamma^{2(N-m)}q_m$ で、定数項は $\mathsf L(1)=0$ で消える。$m=N-i$ とおくと $\frac{h_0}{m}d_{m,h_0}=(-1)^{k-i}\binom{2N-k-i-1}{k-i}$ であるから
$$
\eta^kg_{N,k}=\mathsf L(V^{2N})=\frac{\gamma^{2k}}{\delta}\sum_{i=0}^k\epsilon_{N,k,i}\,C_{N-i}.
$$
$\gamma^{2k}=\eta^kz^k/\delta^{2k}$ と (A.3) の $C_h=\delta\mathcal L_h$ を代入すれば主張を得る。$\square$

Vandermonde の恒等式から
$$
\sum_{i=0}^k\epsilon_{N,k,i}=\sum_{i=0}^k\tbinom{2N}{i}\tbinom{-(2N-2k)}{k-i}=\tbinom{2k}{k}.\tag{A.6}
$$

**命題 A.14（境界の相殺）.** $\mathcal K_{N,k}(z)=\sum_{c\ge0}K_{N,k}(c)z^{2c}$ とおく。$N>2k$ なら
$$
\sum_{r=0}^k\tbinom{2r}{r}\,\mathcal K_{N,k-r}=\frac{g_{N,k}}{z^k}.
$$

$g_{N,k}/z^k$ は、第一成分の境界を無視して数えた経路の母関数である。実際の経路では、第一成分が0になると移動 $\mathsf P$ が重み2で強制される。命題はこの補正が中央二項係数との畳み込みに一致することを述べる。

**証明.** 三段階に分ける。

*第一段階（漸化式）.* $\mathbf v_{h,k}(r)$ を、第一成分 $r$、残る二成分の和 $2h$ の各状態から出て、$\mathsf P$ をちょうど $k$ 回使い、第二・第三軸に終わる経路の重み付き個数のベクトルとする。経路の最初の一歩で分けると
$$
\begin{aligned}
\mathbf v_{h,0}(r)&=T_h^r\mathbf v_h,\qquad\mathbf v_{h,k}(0)=2\,\Pi_h\mathbf v_{h-1,k-1}(1),\\
\mathbf v_{h,k}(r)&=T_h\mathbf v_{h,k}(r-1)+\Pi_h\mathbf v_{h-1,k-1}(r+1)\quad(r\ge1).
\end{aligned}
$$
$K_{N,k}(c)=\mathbf e_N\mathbf v_{N,k}(2c)$ であり、偶奇から $r$ が奇数なら $\mathbf e_N\mathbf v_{N,k}(r)=0$。$\mathbf V_{h,k}=\sum_{r\ge0}\mathbf v_{h,k}(r)z^r$ とおくと
$$
\mathbf V_{h,k}=\frac1z\,\mathcal R_h\Pi_h\bigl(\mathbf V_{h-1,k-1}-\mathbf v_{h-1,k-1}(0)+z\,\mathbf v_{h-1,k-1}(1)\bigr),\qquad\mathbf e_N\mathbf V_{N,k}=\mathcal K_{N,k}.\tag{A.7}
$$

*第二段階（水準によらない多項式への還元）.* $\Theta_0=1$、$\Theta_1=T$、$\Theta_2=T^2-2$、$\Theta_{r+1}=T\Theta_r-\Theta_{r-1}$（$r\ge2$）とすると、$0\le r\le h$ で $\Theta_r(T_h)\mathbf v_h$ は両端からの距離が $r$ の状態の指示関数の和である（中央で重なるときは値2）。したがって、線形写像 $\ell$ を $\ell\Theta_r=\Theta_{r+1}$ で定めると、次数 $h-1$ 以下の多項式 $\Theta$ について
$$
\Pi_h\,\Theta(T_{h-1})\mathbf v_{h-1}=(\ell\Theta)(T_h)\mathbf v_h .
$$
多項式 $P_{r,k}(T)$ を $P_{r,0}=T^r$、$P_{0,k}=2\,\ell P_{1,k-1}$、$P_{r,k}=TP_{r-1,k}+\ell P_{r+1,k-1}$ で定めると、$\deg P_{r,k}\le r+2k$ であり、第一段階の漸化式から、$h\ge r+2k$ のとき $\mathbf v_{h,k}(r)=P_{r,k}(T_h)\mathbf v_h$。

$\mathbf Q[z,z^{-1}]$ 係数の多項式 $F_k(T)$ と $r_k\in\mathbf Q[z,z^{-1}]$ を、$F_0=0$、$r_0=1$ と、$T$ についての割り算
$$
\pi_k(T)=\tfrac1z\,\ell F_{k-1}-\tfrac1z\,\ell P_{0,k-1}+\ell P_{1,k-1},\qquad r_k=\pi_k(1/z),\qquad\pi_k(T)=r_k+(1-zT)F_k(T)
$$
で定める。$\deg F_k\le2k-1$ である。(A.7) に繰り返し代入すると、$h\ge2k$ のとき
$$
\mathbf V_{h,k}=\sum_{i=0}^kr_i\,z^{-(k-i)}\,\mathcal R_h\Pi_h\mathcal R_{h-1}\cdots\Pi_{h-k+i+1}\mathcal R_{h-k+i}\mathbf v_{h-k+i}+F_k(T_h)\mathbf v_h .
$$
$\mathbf e_N$ を適用すると、$N\ge2k$ で
$$
\mathcal K_{N,k}=\sum_{i=0}^kr_i(z)\,\frac{g_{N,k-i}}{z^{k-i}}+\varphi_k(z),\qquad\varphi_k=\mathbf e_NF_k(T_N)\mathbf v_N .\tag{A.8}
$$
$j<2N$ では $\mathbf e_NT_N^j\mathbf v_N$ は $j$ が偶数なら $\binom{j}{j/2}$、奇数なら0であり、$N$ によらない。よって $r_k$ と $\varphi_k$ は $N$ によらない Laurent 多項式である。

*第三段階（局所安定化）.* $k$ に関する帰納法で $r_k=c_k$、$\varphi_k=0$ を示す。ここで $c_k$ は $\sqrt{1-4\tau}=\sum_kc_k\tau^k$ の係数である。$k=0$ は定義による。

$k$ と係数の次数を固定して $N\to\infty$ とする。$\mathcal L_{N-i}$ は $z^{2(N-i)}$ 未満の係数で $1/\delta$ と一致するので、命題 A.13 と (A.6) から、係数ごとに
$$
\frac{g_{N,k}}{z^k}\ \longrightarrow\ \chi_k(z)=\tbinom{2k}{k}(1-4z^2)^{-k-1/2},\qquad\sum_{k\ge0}\chi_k\tau^k=\frac{1}{\sqrt{1-4\tau-4z^2}} .
$$
一方 $c<N-k$ では $Q_{N,k}(c)=0$ であり、命題 A.5 で $x,y$ を交換したもの（$\Phi(X^cY^N)=\Phi(X^NY^c)$）から、$c\ge1$ で $K_{N,k}(c)=\binom{2c}{c}4^k\binom{c+k-1}{k}$、また $K_{N,k}(0)=[k=0]$。よって $\mathcal K_{N,k}$ も係数ごとに安定し、その極限 $\kappa_k$ は
$$
\sum_{k\ge0}\kappa_k\tau^k=\sum_{c\ge0}\tbinom{2c}{c}\Bigl(\frac{z^2}{1-4\tau}\Bigr)^c=\frac{\sqrt{1-4\tau}}{\sqrt{1-4\tau-4z^2}},\qquad\text{すなわち}\quad\kappa_k=\sum_{i=0}^kc_i\chi_{k-i}
$$
を満たす（$\chi_0=1/\delta$）。(A.8) の極限をとり、帰納法の仮定を使うと $(r_k-c_k)/\delta+\varphi_k=0$。$r_k,\varphi_k$ は有理関数で、$\delta=\sqrt{1-4z^2}$ は有理関数でないから、$r_k=c_k$、$\varphi_k=0$ である。

以上で、$N>2k$ のとき $\mathcal K_{N,k}=\sum_{i=0}^kc_i\,g_{N,k-i}/z^{k-i}$。$(1-4\tau)^{-1/2}=\sum_r\binom{2r}{r}\tau^r$ でこの三角関係を逆に解けば主張を得る。$\square$

**定理 A.15（上半域公式 (H)）.** $N\ge1$、$A\ge0$、$0\le k<N/2$ について
$$
[b_{N-k}]\,\Phi(X^Af_N)=\frac1N\tbinom{2N-k-1}{k}\sum_{\zeta^N=1,\ \zeta\ne1}\beta_\zeta^{A+k}(4-\beta_\zeta)^{N-k},\qquad\beta_\zeta=2+\zeta+\zeta^{-1}.
$$
$\beta_\zeta$ は $\mathrm{ann}_N$ の根を動き、非零の根は2回、根0（$N$ 偶数、$\zeta=-1$）は1回現れる。これは §3.3 (c) の式である。

**証明.** $s_{N,k}(A)$ を左辺とする。$b_B=\sum_rc_rX^{B-r}$ であるから、次数 $N$ 以下の多項式 $P$ について
$$
[b_{N-k}]P=\sum_{r=0}^k\tbinom{2r}{r}[X^{N-k+r}]P .
$$
右辺の汎関数を、補題 A.11 に $X^A$ を掛けて $\Phi$ を適用した式の両辺に施す。定理 A.7 により、右辺の $i>k$ の項は消え、$i\le k$ の項は $s_{N-i,k-i}(A+i)$ を与える。左辺は $\sum_r\binom{2r}{r}(\sigma-4)^N\mu_{N,k-r}(A)$ であり、補題 A.10 により、$Q_{N,0}$ の寄与は軸の項 $\binom{2N}{N}\binom{2k}{k}\delta_{A,0}$ と相殺し、$k-r\ge1$ の $Q_{N,k-r}$ の寄与は消える。$J_{N,k}=\sum_{r=0}^k\binom{2r}{r}K_{N,k-r}$ とおけば
$$
s_{N,k}=(-1)^N(\sigma-4)^NJ_{N,k}+\sum_{i=1}^k(-1)^{i+1}\tbinom{2N}{i}\,\sigma^is_{N-i,k-i}.\tag{A.9}
$$
命題 A.13、A.14 の係数を比べると
$$
(\sigma-4)^kJ_{N,k}=\sum_{i=0}^k\epsilon_{N,k,i}\,\sigma^kL_{N-i}.\tag{A.10}
$$
次に、$N>2k$ について
$$
(4-\sigma)^ks_{N,k}=\tbinom{2N-k-1}{k}\,\sigma^ks_{N,0}\tag{A.11}
$$
を $k$ に関する帰納法で示す。(A.9) に $(4-\sigma)^k$ を掛け、(A.10) を代入する。$i\ge1$ では $N-i>2(k-i)$ なので帰納法の仮定と命題 A.12 が使え、(A.9) の第二項は
$$
(-1)^{N-i+1}\tbinom{2N}{i}\tbinom{2N-k-i-1}{k-i}\,\sigma^k(\sigma-4)^NL_{N-i}
$$
となる。これは (A.10) の $i\ge1$ の項の寄与と符号が逆で、相殺する。残る $i=0$ の項が (A.11) の右辺である。

最後に、定理の右辺を $\tilde s_{N,k}(A)$ とすると、命題 A.12 から $\tilde s_{N,k}$ も (A.11) を満たす。$s_{N,k}$ と $\tilde s_{N,k}$ はともに $\mathrm{ann}_N(\sigma)$ で消える（系 A.9 と、$\beta_\zeta$ が $\mathrm{ann}_N$ の根であること）。差 $\varDelta$ は $\mathrm{ann}_N(\sigma)\varDelta=0$ と $(4-\sigma)^k\varDelta=0$ を満たし、$\mathrm{ann}_N(4)\ne0$ から二つの多項式は互いに素なので、$\varDelta=0$。$\square$

### A.6　帯の行列式

**命題 A.16.** $G$ を $\mathrm{ann}_N$ のモニックな約数、$T=\mathrm{ann}_N/G$、$d=\deg T$ とし、$T$ の根を $\beta_1,\dots,\beta_d$ とする。行列 $B=\bigl([b_{N-j}]\,\Phi(X^mGf_N)\bigr)_{0\le m,j<d}$ について
$$
\det B=N^{-d}\Bigl(\prod_{j=0}^{d-1}C_j\Bigr)4^{d(d-1)/2}\prod_{i=1}^dw_i\,G(\beta_i)\,(4-\beta_i)^{N-d+1}\prod_{i<l}(\beta_l-\beta_i)^2,\qquad C_j=\tbinom{2N-j-1}{j}.
$$
ここで $w_i=2$（$\beta_i\ne0$）、$w_i=1$（$\beta_i=0$）。

**証明.** $d\le\lfloor N/2\rfloor$ なので $j\le d-1<N/2$ であり、定理 A.15 が使える。$G$ の係数で線形結合をとると、$G$ の根の項は消え、
$$
B_{m,j}=\frac{C_j}{N}\sum_{i=1}^dw_i\,G(\beta_i)\,(4-\beta_i)^N\,\beta_i^{\,m}\,\alpha_i^{\,j},\qquad\alpha_i=\frac{\beta_i}{4-\beta_i}.
$$
$B$ は二つの Vandermonde 行列と対角行列の積であり、$\alpha_l-\alpha_i=4(\beta_l-\beta_i)/\bigl((4-\beta_l)(4-\beta_i)\bigr)$ から主張を得る。$\square$

$\det B$ は整数であり、右辺はその値を根で表した式である。$2N<p$ のとき、右辺を $\mathbf F_p$ の代数閉包で読むと、 $\mathrm{ann}_N$ の根は相異なり、$N$、$C_j$、$4$、$w_i$、$G(\beta_i)$、$4-\beta_i$、$\beta_l-\beta_i$ はどれも0でない。これが §3.3 (d) である。

### A.7　約数の個数の上界

§7.3 の二つの評価の導出を述べる。正整数 $n$ と実数 $x>0$ に対し、$D_x(n)$ を $n$ の $x$ 以下の約数の個数とする。$0<x<n$ のとき、$n$ の約数 $e\le x$ で、$e$ の真の倍数である $n$ の約数がすべて $x$ を超えるものを、$x$ における**極大約数**と呼び、その集合を $\mathcal M_x(n)$ と書く。奇数 $p\ge3$ に対し
$$
M_x=|\mathcal M_x(p-1)|+|\mathcal M_x(p+1)|\quad(0<x<p-1),\qquad D_x=D_x(p-1)+D_x(p+1)\quad(x>0)
$$
とする。

**命題 A.17（計算機援用）.** $a=\frac{3}{50}$、$\eta=\frac{11}{125}$、$b=\frac{777}{10000}$、$\zeta=\frac{807}{10000}$ とする。任意の奇数 $p\ge3$ について
$$
M_x\le14285\,x^{a}(p+1)^{\eta},\qquad D_x\le210000\,x^{b}(p+1)^{\zeta}.
$$
$p$ が素数であることは使わない。

以下、$\varphi_h$ を平均0、分散 $h^2$ の Gauss 密度とし、$m=\frac1{200}$、$h=\frac1{800}$ とする。

**(1) 極大約数の類分解.** $e\in\mathcal M_x(n)$ に対し、$n/e>1$ の最小素因数を $q$ とする。極大性から $eq>x$、すなわち $x/q<e\le x$。$q$ より小さい素数 $q'$ では $v_{q'}(e)=v_{q'}(n)$、$q$ では $v_q(e)<v_q(n)$ である。逆に、この三条件を満たす約数 $e$ は極大である（$n/e$ の素因数 $r$ はすべて $r\ge q$ なので $er>x$）。したがって $\mathcal M_x(n)$ は、$q$ ごとの類の直和に等しい。

**(2) 窓の上からの被覆.** $\kappa_0=\int_{-m}^me^{-as}\varphi_h(s)\,ds$ とし、
$$
G_q(u)=\kappa_0^{-1}\bigl[(e^{a\,\cdot}\,\mathbf 1_{[-\log q-m,\ m]})*\varphi_h\bigr](u)
$$
とおく。$G_q\ge0$ であり、$-\log q\le u\le0$ では畳み込みの積分範囲が $[-m,m]$ を含むので $G_q(u)\ge e^{au}$。よって、すべての $e>0$ で
$$
\mathbf 1_{x/q<e\le x}\le(e/x)^{-a}\,G_q(\log(e/x)).
$$

**(3) 局所因子.** $G_q(u)=\int\hat g_q(\omega)e^{i\omega u}d\omega$ と書くと、類 $q$ についての和は、素数ごとの有限等比和の積の積分になる。$n^\eta$ で正規化し、絶対値をとると、類 $q$ の被積分関数は
$$
g_q(\omega)\prod_{q'<q}F_{q'}\cdot N_q\cdot\prod_{q'>q}P_{q'}
$$
以下である。ここで $g_q\ge|\hat g_q|$ は明示的な包絡、指数 $j=v_{q'}(n)$ に対し
$$
F_{q'}=q'^{-j(a+\eta)},\qquad N_q=q^{-j\eta}\Bigl|\sum_{l=0}^{j-1}q^{l(-a+i\omega)}\Bigr|,\qquad P_{q'}=q'^{-j\eta}\Bigl|\sum_{l=0}^{j}q'^{\,l(-a+i\omega)}\Bigr|
$$
である。有限和と Gauss 型の減衰により、和と積分の交換は正当である。

形式化で用いる包絡を明示する。

$
L_q=e^{-a(\log q+m)},\qquad U=e^{am},\qquad
g_q(\omega)=\frac{e^{-h^2\omega^2/2}}{2\pi\kappa_0}
\min\left\{\frac{U-L_q}{a},\frac{U+L_q}{\sqrt{a^2+\omega^2}}\right\}.
$

**(4) 指数と素数についての最大化.** $\Psi_q=\max_{j\ge0}P_q$ とおく（$\Psi_q\ge1$）。$q\ge512$ では $q^{-\eta}(1+q^{-a})<1$ から $\Psi_q=1$。$q<512$ の97個の素数では、$P_q\le q^{-j\eta}/(1-q^{-a})$ により、最大化は有限個の指数（53以下）に帰着する。片側 $n$ についての $q<512$ の類の和は、素数を大きい順に処理する漸化式
$$
\mathsf T\leftarrow\max\Bigl\{\mathsf T,\ \max_{j\ge1}\bigl[F_q\mathsf T+g_qN_q\mathsf R\bigr]\Bigr\},\qquad\mathsf R\leftarrow\Psi_q\mathsf R\qquad(\mathsf T=0,\ \mathsf R=1\text{ から始める})
$$
の最終値 $\mathsf T$ 以下である。

**(5) 両側の結合.** $p-1$ と $p+1$ の奇素因数は共通しない。2進付値は、一方が1、他方が2以上である。この二点を使うと、両側の $q<512$ の類の和を、片側の上界の和 $\mathsf T_A+\mathsf T_B$ 以下の包絡 $J_*(\omega)$ で覆える（両側の $\Psi_q$ の積が全体の積 $\prod_q\Psi_q$ を超えないことによる）。(8) の元の数値証明書は、この $J_*$ を評価したものである。$J_*$ の式と2進の指数の無限の尾の扱いは、解析的導出 `divisor_sources/E3_ANALYTIC_REDUCTION_JA.md`（`archives/core-reports.zip` 内。指数は旧版）と、計算コード（`upper-analytic/` の `verify_e3_interval.py` と `verify_e3prime_interval.py`。後者が前者を現在の指数に差し替えて実行する）にある。次段落の $J_{\mathrm L}$ は本稿の中で定義が完結する包絡であり、形式化された経路（付録 C.2）はこちらを使う。$J_*$ は両側の結合を一部ゆるめているので、各点で $J_{\mathrm L}\le J_*$ である（次段落）。

Lean では $q<512$ の素数ごとに指数 $j$ を $\min(j,65)$ に切り詰め、両側の指数ベクトルを同時に扱う。奇素数では一方の指数が0であり、2では一方が1、他方が2以上である。指数65は尾全体を表し、対応する $P_q$ は $1$、$N_q$ は $q^{-\eta}$ で上から抑える。$F_q$ は指数65の値で抑える。これらの局所包絡を (3) の積・和に代入し、許容される指数対すべてについて両側の和の最大を取る。これが Lean の極大約数用包絡 $J_{\mathrm L}$（モジュール DivisorBoxes、DivisorClip、DivisorEnvelope）である。指数65の扱いは Lean で扱いやすくするための余裕で、これによる増分はわずかである。(8) の区間計算がセルごとに求める量（中心と半径、打ち切り指数、係数 $g_q$、局所因子の上界、奇素数の漸化式、2での分岐、両側を結ぶ格子）は、Lean の `Cell.Valid` と `Cell.MaxBound` が要求するデータと一対一に対応する。そのようなセルが $J_{\mathrm L}$ を上から抑えることは Lean で証明されている（`Cell.Valid.bound`、`Mode.Cells.area_le`）。したがって、(8) の結果はそのまま $J_{\mathrm L}$ の積分の上界でもある。

**(6) 大きい素数の類.** $q\ge512$ の類では、$512$ 未満の素数の指数がすべて満杯である。窓を捨てて $\mathbf 1_{e\le x}\le(x/e)^a$ とし、$q\ge512$ で $P_q\le1$ を使うと、片側の寄与は $x^an^\eta\cdot2^{-v_2(n)(a+\eta)}$ 以下、両側で $x^a(p+1)^\eta\bigl(2^{-(a+\eta)}+2^{-2(a+\eta)}\bigr)$ 以下である。

以上から
$$
M_x\le K_M\,x^a(p+1)^\eta,\qquad K_M=2\int_0^\infty J_*(\omega)\,d\omega+2^{-(a+\eta)}+2^{-2(a+\eta)} .
$$

**(7) 全約数.** $D_x$ では、半直線の指示関数を $\mathbf 1_{d\le x}\le(d/x)^{-b}G_\infty(\log(d/x))$、$G_\infty=\kappa_b^{-1}\bigl[(e^{b\,\cdot}\mathbf 1_{(-\infty,m]})*\varphi_h\bigr]$ で覆う。その Fourier 変換の絶対値は
$$
g_\infty(\omega)=\frac{\kappa_b^{-1}e^{bm}}{2\pi}\cdot\frac{e^{-h^2\omega^2/2}}{\sqrt{b^2+\omega^2}}
$$
である。類に分けず、全約数の Euler 積をそのまま評価する。指数を $(b,\zeta)$ に替えた局所因子を同じ記号で書き、$\alpha=\Psi_2$、$\beta=P_2|_{j=1}$、$\mathsf V=\prod_{q\ \text{奇}}\Psi_q$ とする。2進付値が1の側と2以上の側の奇素数部分の包絡を $\mathsf A,\mathsf B\ge1$ とすると、$\mathsf A\mathsf B\le\mathsf V$、$\alpha\ge\beta$ から
$$
\beta\mathsf A+\alpha\mathsf B\le\alpha\mathsf A\mathsf B+\beta\le\alpha\mathsf V+\beta
$$
（最初の差は $(\mathsf A-1)(\alpha\mathsf B-\beta)\ge0$）。したがって
$$
D_x\le K_D\,x^b(p+1)^\zeta,\qquad K_D=2\int_0^\infty g_\infty(\omega)\bigl(\alpha(\omega)\mathsf V(\omega)+\beta(\omega)\bigr)\,d\omega .
$$
$q\ge512$ では $q^{-\zeta}(1+q^{-b})<1$ から局所因子は1以下であり、指数64以上は $2^{-64\zeta}/(1-2^{-b})<1$ で支配される。

**(8) 数値積分の証明書.** $K_M$ と $K_D$ の積分は、外向きに丸めた区間演算で上から評価した。周波数 $[0,6400]$ を有限個の区間に分け、各区間で局所因子を、中点での値と Lipschitz 評価、または $\omega=0$ での値の小さいほうで上から抑える。$\omega\ge W=6400$ の部分は $\int_W^\infty e^{-h^2\omega^2/2}\,d\omega/\omega\le e^{-h^2W^2/2}/(h^2W^2)$ で抑える。結果は次のとおりである。

| 量 | 区間の数 | 証明された上界 | 本文で使う定数 |
|---|---|---|---|
| $K_M$ | 511,555 | 14284.2115 | 14285 |
| $K_D$ | 201,700 | 208849.4241 | 210000 |

これは計算機による証明書であり、本文 §7 の入力である（§9、§10）。

**§7.3 への接続.** $e$ が $(p\mp1)/2$ の $d$ 以下の極大約数なら、$2e$ は $p\mp1$ の $2d$ 以下の極大約数である（$2e$ の真の倍数で $2d$ 以下のものがあれば、2で割って $e$ の極大性に反する）。$\mathcal B$ には位数 $p\pm1$ の座標がないので $2d\le(p+1)/2<p-1$ であり、$M_{2d}$ が定義される。よって $m\le M_{2d}\le14285\cdot2^{a}\,d^aP^\eta<15000\,d^aP^\eta$（$14285^{50}\cdot2^3<15000^{50}$）。また $\varphi(t)/t\le1$ から $R\le D_d\le210000\,d^bP^\zeta$。

**Lean 用の緩和版。** 命題 A.17 の既存の計算機援用証明とは別に、付録 C.2 の経路では有限区間の積分上限を緩められる。証明書に必要な区間の仕様と、未認証の範囲は付録 C.2 に記す。

### A.8　有限照合

この付録に載せた式は、定義どおりの再帰で $\Phi$ を計算するプログラム（`check_appendix_a.py`）で、次の範囲について厳密な整数・有理数演算で照合した。有限照合は符号・添字・規約の確認であり、一般証明の代わりではない。

| 対象 | 範囲 | 件数 |
|---|---|---|
| 補題 A.3 | 各指数 0–10 | 1,331 |
| 定理 A.7 (B0′) | $1\le N\le12$、$0\le A\le8$ | 108 |
| 命題 A.5 | $0\le A\le12$、$0\le i\le10$ | 143 |
| 定理 A.8 | $1\le N\le4$（多項式の恒等式） | 4 |
| $\mathrm{ann}_N=\prod\psi_e$ と系 A.9 | $1\le N\le12$、$0\le A\le6$ | 84 |
| 補題 A.10（$k=0$ の分解） | $1\le N\le12$、$0\le c\le16$ | 204 |
| 補題 A.11 | $1\le N\le12$ | 12 |
| 定理 A.15 (H) | $3\le N\le13$、$0\le A\le6$、全深さ | 329 |
| 命題 A.13 | $2\le N\le9$、$0\le k<N$ | 44 |
| 命題 A.14 | $2\le N\le9$、$N>2k$ | 292 |
| 命題 A.16 | $3\le N\le12$、$G$ の全選択 | 62 |

**出典.** A.2–A.5 は、2026年9月5日の四つの研究稿（次数上界、消滅子、最上端の列、全深さの公式）を整理したものである。原稿は封印した資料の `evidence/theory/TC/` に収めてある。A.7 は同年10月1日の二つの研究稿（極大約数の解析的導出、全約数の半直線補題）による。

## 付録 B　数値表

この付録の表は、封印した資料（G6 の `G6_LEDGER.json`、`G6_COVER.json`、`D2_EXACT_REPLAY.json`、接合報告の `lane5_glue/EVIDENCE.json`）から機械的に作った。作成時に、63個の整数の合成数証人、継ぎ目の素数とその間の整数、上端 $\mathsf B$ の整数比較を計算し直した（B.5）。

### B.1　D2 の28型

$P^+(g)$ は $g$ の最大素因数、閾値はその型を使える素数の下限（閾値を超える素数で使える）。D2 の閾値は、元の証明稿に合わせて $\max(2K+1,\ 200,\ P^+(g))$ としてある。

| 族 | $D$ | $K$ | $P^+(g)$ | 閾値 |
|---|---|---|---|---|
| minus | 6 | 48 | 89 | 200 |
| minus | 10 | 45 | 83 | 200 |
| minus | 14 | 42 | 79 | 200 |
| minus | 16 | 96 | 181 | 200 |
| minus | 22 | 66 | 127 | 200 |
| minus | 25 | 100 | 197 | 201 |
| minus | 26 | 78 | 151 | 200 |
| minus | 27 | 135 | 263 | 271 |
| minus | 34 | 102 | 199 | 205 |
| minus | 38 | 114 | 223 | 229 |
| minus | 46 | 138 | 271 | 277 |
| minus | 49 | 196 | 389 | 393 |
| plus | 6 | 24 | 43 | 200 |
| plus | 10 | 20 | 23 | 200 |
| plus | 14 | 28 | 47 | 200 |
| plus | 16 | 48 | 89 | 200 |
| plus | 22 | 44 | 83 | 200 |
| plus | 25 | 50 | 89 | 200 |
| plus | 26 | 52 | 97 | 200 |
| plus | 27 | 54 | 103 | 200 |
| plus | 32 | 96 | 181 | 200 |
| plus | 34 | 68 | 131 | 200 |
| plus | 38 | 76 | 139 | 200 |
| plus | 46 | 92 | 179 | 200 |
| plus | 49 | 98 | 191 | 200 |
| plus | 58 | 116 | 227 | 233 |
| plus | 62 | 124 | 241 | 249 |
| plus | 74 | 148 | 283 | 297 |

### B.2　U 型（152型）

$U(q)$ は、奇素数 $q$ が $p^2-1$ を割らないときに使う。$5\le q\le397$ のすべての素数について、両族にある。

| $q$ | minus：$K$ | minus：$P^+(g)$ | plus：$K$ | plus：$P^+(g)$ |
|---|---|---|---|---|
| 5 | 20 | 37 | 10 | 7 |
| 7 | 28 | 53 | 14 | 23 |
| 11 | 44 | 83 | 22 | 37 |
| 13 | 52 | 101 | 26 | 47 |
| 17 | 68 | 131 | 34 | 61 |
| 19 | 76 | 149 | 38 | 71 |
| 23 | 92 | 181 | 46 | 83 |
| 29 | 116 | 229 | 58 | 109 |
| 31 | 124 | 241 | 62 | 113 |
| 37 | 148 | 293 | 74 | 139 |
| 41 | 164 | 317 | 82 | 157 |
| 43 | 172 | 337 | 86 | 167 |
| 47 | 188 | 373 | 94 | 181 |
| 53 | 212 | 421 | 106 | 199 |
| 59 | 236 | 467 | 118 | 229 |
| 61 | 244 | 479 | 122 | 239 |
| 67 | 268 | 523 | 134 | 263 |
| 71 | 284 | 563 | 142 | 277 |
| 73 | 292 | 577 | 146 | 283 |
| 79 | 316 | 619 | 158 | 311 |
| 83 | 332 | 661 | 166 | 317 |
| 89 | 356 | 709 | 178 | 349 |
| 97 | 388 | 773 | 194 | 383 |
| 101 | 404 | 797 | 202 | 397 |
| 103 | 412 | 821 | 206 | 401 |
| 107 | 428 | 853 | 214 | 421 |
| 109 | 436 | 863 | 218 | 431 |
| 113 | 452 | 887 | 226 | 443 |
| 127 | 508 | 1013 | 254 | 503 |
| 131 | 524 | 1039 | 262 | 509 |
| 137 | 548 | 1093 | 274 | 541 |
| 139 | 556 | 1109 | 278 | 547 |
| 149 | 596 | 1187 | 298 | 587 |
| 151 | 604 | 1201 | 302 | 599 |
| 157 | 628 | 1249 | 314 | 619 |
| 163 | 652 | 1301 | 326 | 647 |
| 167 | 668 | 1327 | 334 | 661 |
| 173 | 692 | 1381 | 346 | 683 |
| 179 | 716 | 1429 | 358 | 709 |
| 181 | 724 | 1439 | 362 | 719 |
| 191 | 764 | 1523 | 382 | 757 |
| 193 | 772 | 1531 | 386 | 761 |
| 197 | 788 | 1571 | 394 | 773 |
| 199 | 796 | 1583 | 398 | 787 |
| 211 | 844 | 1669 | 422 | 839 |
| 223 | 892 | 1777 | 446 | 887 |
| 227 | 908 | 1811 | 454 | 887 |
| 229 | 916 | 1823 | 458 | 911 |
| 233 | 932 | 1861 | 466 | 919 |
| 239 | 956 | 1907 | 478 | 947 |
| 241 | 964 | 1913 | 482 | 953 |
| 251 | 1004 | 2003 | 502 | 997 |
| 257 | 1028 | 2053 | 514 | 1021 |
| 263 | 1052 | 2099 | 526 | 1039 |
| 269 | 1076 | 2143 | 538 | 1069 |
| 271 | 1084 | 2161 | 542 | 1069 |
| 277 | 1108 | 2213 | 554 | 1103 |
| 281 | 1124 | 2243 | 562 | 1117 |
| 283 | 1132 | 2251 | 566 | 1123 |
| 293 | 1172 | 2341 | 586 | 1163 |
| 307 | 1228 | 2447 | 614 | 1223 |
| 311 | 1244 | 2477 | 622 | 1237 |
| 313 | 1252 | 2477 | 626 | 1237 |
| 317 | 1268 | 2531 | 634 | 1259 |
| 331 | 1324 | 2633 | 662 | 1319 |
| 337 | 1348 | 2693 | 674 | 1327 |
| 347 | 1388 | 2767 | 694 | 1381 |
| 349 | 1396 | 2789 | 698 | 1381 |
| 353 | 1412 | 2819 | 706 | 1399 |
| 359 | 1436 | 2861 | 718 | 1429 |
| 367 | 1468 | 2927 | 734 | 1459 |
| 373 | 1492 | 2971 | 746 | 1487 |
| 379 | 1516 | 3023 | 758 | 1511 |
| 383 | 1532 | 3061 | 766 | 1523 |
| 389 | 1556 | 3109 | 778 | 1549 |
| 397 | 1588 | 3169 | 794 | 1583 |

### B.3　R 型（106型）

$R(r)$ は、$r$ が奇数側 $O$ の最小素因数のときに使う。「—」は、その族で採用していない（省略枝として合同式の場合分けで処理した）ことを表す。

| $r$ | minus：$K$ | minus：$P^+(g)$ | plus：$K$ | plus：$P^+(g)$ |
|---|---|---|---|---|
| 3 | 48 | 89 | 24 | 43 |
| 5 | 45 | 83 | 20 | 23 |
| 7 | 42 | 79 | 28 | 47 |
| 11 | 66 | 127 | 44 | 83 |
| 13 | 78 | 151 | 52 | 97 |
| 17 | 102 | 199 | 68 | 131 |
| 19 | 114 | 223 | 76 | 139 |
| 23 | 138 | 271 | 92 | 179 |
| 29 | 174 | 337 | 116 | 227 |
| 31 | 186 | 367 | 124 | 241 |
| 37 | 222 | 439 | 148 | 283 |
| 41 | 246 | 487 | 164 | 317 |
| 43 | 258 | 509 | 172 | 337 |
| 47 | 282 | 557 | 188 | 367 |
| 53 | 318 | 631 | 212 | 419 |
| 59 | 354 | 701 | 236 | 467 |
| 61 | 366 | 727 | 244 | 479 |
| 67 | 402 | 797 | 268 | 523 |
| 71 | 426 | 839 | 284 | 563 |
| 73 | 438 | 863 | 292 | 577 |
| 79 | 474 | 941 | 316 | 619 |
| 83 | 498 | 991 | 332 | 659 |
| 89 | 534 | 1063 | 356 | 701 |
| 97 | 582 | 1153 | 388 | 769 |
| 101 | 606 | 1201 | 404 | 797 |
| 103 | 618 | 1231 | 412 | 811 |
| 107 | 642 | 1279 | 428 | 839 |
| 109 | 654 | 1303 | 436 | 863 |
| 113 | 678 | 1327 | 452 | 887 |
| 127 | 762 | 1511 | 508 | 1009 |
| 131 | 786 | 1567 | 524 | 1039 |
| 137 | 822 | 1637 | 548 | 1091 |
| 139 | 834 | 1663 | 556 | 1103 |
| 149 | 894 | 1783 | 596 | 1187 |
| 151 | 906 | 1801 | 604 | 1201 |
| 157 | 942 | 1879 | 628 | 1249 |
| 163 | 978 | 1951 | 652 | 1297 |
| 167 | 1002 | 1999 | 668 | 1327 |
| 173 | 1038 | 2069 | 692 | 1373 |
| 179 | 1074 | 2143 | 716 | 1427 |
| 181 | 1086 | 2161 | 724 | 1439 |
| 191 | 1146 | 2287 | 764 | 1523 |
| 193 | 1158 | 2311 | 772 | 1531 |
| 197 | 1182 | 2357 | 788 | 1571 |
| 199 | 1194 | 2383 | 796 | 1583 |
| 211 | 1266 | 2521 | 844 | 1669 |
| 223 | 1338 | 2671 | 892 | 1777 |
| 227 | 1362 | 2719 | 908 | 1811 |
| 229 | 1374 | 2741 | 916 | 1823 |
| 233 | 1398 | 2791 | 932 | 1847 |
| 239 | 1434 | 2861 | 956 | 1907 |
| 241 | 1446 | 2887 | — | — |
| 251 | 1506 | 3001 | 1004 | 2003 |
| 263 | — | — | 1052 | 2099 |

どの型でも、$g$ から20000未満の素因数を除いた余因子は1である。厳密閾値は $\max(2K+1,\ P^+(g))$ 以上にとってあり、最大は 3177（$K=1588$ の型）である。

### B.4　算術被覆からこぼれる63個の整数

§6.2 (iii) の場合分けで範囲内に残る整数 $n$ の全部である。すべて $2^{n-1}\not\equiv1\pmod n$ を満たすので合成数である。$r$ は対応する省略枝を表す。

**minus 族（18個）**

1. $r=257$、158桁：`72089624373629871647350115101612967629939140694910802706299201501713909215299931215075995456430874338999441582843522751692613298288055770041187659052989869601`
2. $r=257$、158桁：`93893399998413146543302070920436433173567738145416825014396870384325563069185008650370933985679482048926212999423718462143880251106952885050571654631689751201`
3. $r=257$、159桁：`310563081833202362212047529340151126836652919222585019773559958000000356303295910291347569772226507722806369557130999468141874299600245103195093204685149484001`
4. $r=257$、159桁：`432622922170196636671076016218834011051106772593321698624345688366317978118598172621537413817390442697580967080054670534361584848399911894930186803634875196001`
5. $r=257$、159桁：`461849551287731471241542715918377111563290415212756317240306042316014218961587090989254179096279927309137048521165956760007300161518095468073858284178921514401`
6. $r=257$、159桁：`590392440182764985361259002617797894243999789077262304586520573950079581209055047284422107116092920499735631375871766251579938323479727091133836471980278114401`
7. $r=257$、159桁：`606351544195402419971356285325843697779105818154846551637708548530855864754245640747004221087594467016807709771577293094596905521908997190892826648303777393601`
8. $r=257$、159桁：`615801374787464420341901745011500671696665375225998937999544435869456228724185694273600704701866628979035914018786067031683906802112492279587276759031398584801`
9. $r=263$、159桁：`140792385038068890062477876632727186321299130015487683508246913515182102612925981771648450016417269273765817090216354321751734376602987344729087959350052805601`
10. $r=263$、159桁：`293952711360819212919889439422399093689473004686154213468889776477580477672951428683929020892240260188431194215252552052423814420688841273423469742841909177601`
11. $r=263$、159桁：`558423563094209881770188402135024286508329228740466408104304531336127726455196196369700757244292974703719479733709869901105990427212615554172416142200347360801`
12. $r=263$、159桁：`814667164116369395643505647247319198983305713938240343611943519847363450793710005888688877742450078778209704797854451233656802587422868156288044519622120492801`
13. $r=263$、159桁：`845995316621444424567957164776266298839098639154027727109299930082094615735886413079645964222827540010252135484689566516873355097872184627809971103926223085601`
14. $r=269$、158桁：`58115177031943087878456193749760564950717505801555052420252354783179563504144534101126288821188612147687682033448073356506905247908476861054340964589579860801`
15. $r=269$、159桁：`338168770338217113665457505750584586506590000152256117388518820799161195247444807372052010013163145996282100090691565584051123600809317169578160434500999085601`
16. $r=269$、159桁：`675739071252718833649652014273632399459132042587900027355721028841364593736846507922481460022401914431091135232668190481047198087016666225753370899214656572801`
17. $r=271$、159桁：`694640657034303033481768636847047288726561147846887183445571610068605433682402273900275916205057265904234785806590805121708631323838485213353439742883593036001`
18. $r=271$、159桁：`715484581803661503586475942509439976184958690809439437154040792687187759838643590427835423553279436296767832718064684043616672544987903027076826659054397972001`

**plus 族（45個）**

19. $r=241$、158桁：`17116304836723936041562086829570202392989300482594722921662395049084867377344194563402366815000737242258991547134518899485648868177705989879204003198971980799`
20. $r=241$、158桁：`38377742594665934786173884693384613741808712754578771423238022815324377464936285386876088421510280697456047666466353224605631166953966268722333973634854665599`
21. $r=241$、158桁：`38595663684178742476372485319927634956411513966189437644174511758905580029705703171682406382083977208867342082679805849531480713184049673806935844037432561599`
22. $r=241$、158桁：`75515687400072896132769673554614477109541795855326471228096402085816667453313124327021334801313719119457675817023373976714733759519354246054239219966193879999`
23. $r=241$、159桁：`123533972598273211887779337874680032989998905033258304732967805293486056753960573225041008065211613397835197497746161003169632333266580452766694441919314598399`
24. $r=241$、159桁：`124734879851304623919916418086756754997545292866876135464407215103104882844439228743357764890203399181705742803580010102963851260285463469412496096911808318399`
25. $r=241$、159桁：`128554769293230525025488513310246380813081859833287333394361281670265885110452092447955499536394814091675235967385331603699030227254525134394210147156108385599`
26. $r=241$、159桁：`148827681773383550447450426865355723693096081917591774748477996360855449094390190773653306772881271632847180857070476618669319960980581401668229879307265638399`
27. $r=241$、159桁：`153864754203400758979238951389501736856964820406904937501218851356523302108349558350353440502746598321313978058219957878737078767858285292578078097221483806399`
28. $r=241$、159桁：`169516025703769090992960358367175838178364539626661016841151589040596710416198220503831620869009442325675442401110067639405856202758776503321231769073503339199`
29. $r=241$、159桁：`199899497888238179475448696860631065511161131826283373746500370853335680594398520622162458764864756587489056312937893402206709940454546372179777134205979414399`
30. $r=241$、159桁：`252857174952143148529902066271475517584380411280525378667536877829796253174645188883695733993422692730380398643865483130989678866689929488893236826758536027199`
31. $r=241$、159桁：`312656544744856415064091767399281016089527444325026903872628440038886038336876922399598930474625440934014272143560965990478406521007644060671525580479621143999`
32. $r=241$、159桁：`365038432788373021772878635423680816299980552445344330640529144571765266247727958252362142488850188233569467163472919400215998178565635069408311266358191059199`
33. $r=241$、159桁：`397645280698683791189326276254161826345238429789139162799399177024883457157521896022674004506116014424822767488795930453781544922246838381177594404798021713599`
34. $r=241$、159桁：`416997483729111579652671288674873026966391186019921064700921803367564510198870388576619462883589400269103932673796684398478815443678053783048945840343812582399`
35. $r=241$、159桁：`442284881677086932280085720330540029950413036027186490172962018260548063389362089543235737301898658358519672118527457554379292893668635485620829260051776460799`
36. $r=241$、159桁：`467062086555060017447729722485840812651795991683163783609961254537600368013479737488189200354893870621152058942833030716693544276138753976259777461486366991999`
37. $r=241$、159桁：`503474950082675556820572007460367020995928002264459519693380042458523891840458810070499823008894500663976201360975558312004030515395581562324895629127747977599`
38. $r=241$、159桁：`556519343500983215806992639959555277544001506498103533343518803171755531051889096980355737289221785787910676492556131668335954804953593736743051401649064415999`
39. $r=241$、159桁：`575904811704588525977495453878658482147807486427505188418719023453072942907453702968834418674846521995153462371887043898470050923733807747744965746925175115199`
40. $r=241$、159桁：`579840475372640524408241366446318053517090229057484588706912608018373515680896757467621273708547643853630060176167290711041108122583547481737978321414412793599`
41. $r=241$、159桁：`584241543785173184854296503157076411596666976228605904031001132911028514331938381557693838008831814965445728521864717853730803040112481713018576664727441185599`
42. $r=241$、159桁：`590716532856942754306790843190330407533848570468118034245080629738685255902454345107560030711963547817343078814188079698098062990179180751906737656288934497599`
43. $r=241$、159桁：`686032276744481971197344810392499635617073547303580740949338249896717122247207569853473085800444180340523199093185332804750771189254560709295218356665013663999`
44. $r=241$、159桁：`722179939741438686055597306790459013493653809855536376288020137943212690848546721658240997781891861833285743839303946350514088802046611498874086711003560399999`
45. $r=241$、159桁：`737482780168427685983234094332826242284054978582316600524586758813729589003302032097511648429016261263525581329482481722520340139060918081023686098056885286399`
46. $r=241$、159桁：`738570462347061920098730793779356483691670287170558440504614742723619964080458263794544602118645959316825159580351106272567757881611332092640625110987271908799`
47. $r=241$、159桁：`791295492820548796516573910810689940834409253115458353794642427819273890108827223736411090109841501340176583704192256613941625104700979733620390820712648142399`
48. $r=241$、159桁：`822332205389630967145403140198358183191560414275279546474084900420193498756167228329238674159652909363454042837526858227698391101099650681791867626626933487999`
49. $r=241$、159桁：`834367474748206367691030481986309149060174170185029958600780643272460113567815643998754681957415346086182874739235240913546680895818047567834420712858967497599`
50. $r=241$、159桁：`847413187496590428628496525172174153187681781914899845313372511639092538974432229275189820438598610690826563009405119454344264529206385864125813396426080031999`
51. $r=241$、159桁：`856887551947574513868503739785107707098663568844096914513805127045627945443794566780872632844469423523219112343532157244652264574662197772615162210807345676799`
52. $r=257$、157桁：`1583463815606134953020547651299648680623486851251996385577994772006844336410368303189114632572338650966728501320218773073853599341410167838595515029132619199`
53. $r=257$、159桁：`134174187787790630768128043642059722099980970713709373187649224351500961591148035594272037011163292328728030990089683005715028484402627483275686749748267137599`
54. $r=257$、159桁：`155314176829105764038983502411553665523552216113886253857135796373831021508118498947424586099291081752515472773479117674764042152031848987684177540787347231999`
55. $r=257$、159桁：`243087924005705944838119845200300431990605134263338022293139334050286053830177753330510249056210913486700998167046977170120219444640464784480212339468009079999`
56. $r=257$、159桁：`300934439982561960834497597184473626438109410021394672734972310482798313623671658749865309302843425068267743372668051247743158961154311846316317596171009291199`
57. $r=257$、159桁：`353842683787081727259155467347237877239849840868974949923877591716635120309164398194598247642390772759073251330972471142977938031559118341197408900121688387199`
58. $r=257$、159桁：`475632628262222420681586730015971362123923849888341964883835993609571236329643169002989814751887967352376880901722238523000158722096909978299121613035657041599`
59. $r=257$、159桁：`490409000393131177991239514806480473902454705777407073957330735191406409221410605756964154216214682733446937895056043530919137451883216844566836767464479300799`
60. $r=257$、159桁：`842523359195960539182131087529932689433438826201673191769685256810695726590331080241766540419937356981323420401409849724868208884888374703747268520464396214399`
61. $r=269$、159桁：`266194690395174036933713643939706118489700752382451073048137548294098038559024856991260868903564046379511435156657382934264952247481768886744934880020413843199`
62. $r=269$、159桁：`366769194277014036147316046775925552840871240171860018944865616174731395936048965216214402500584939239061996301504083577664559134149281239566590040085582580799`
63. $r=269$、159桁：`722623238031843112246545531367902224438219983239852099421395192486512285944122407898194339501357371059499389604694750055867226869748165428788703204134948207999`

### B.5　範囲の継ぎ目

上端は $\mathsf B=\lfloor10^{39736891/250000}\rfloor$ で、159桁の整数である。

`886265818994291383647488819418189718713858141289675870190478814404508747017386798492700269369508396897246101525549727346484231962526615084341554616213022267763`

$\mathsf B^{250000}<10^{39736891}<(\mathsf B+1)^{250000}$ を整数で確かめた。

| 継ぎ目 | 手前の素数 | 次の素数 | 間の整数 |
|---|---|---|---|
| 下側／中間 | $L-117$ | $L+39$ | 155個、すべて合成数 |
| 中間／上側 | $\mathsf B-74$ | $\mathsf B+40$ | 113個、すべて合成数 |

4個の素数の素数性証明と、間の整数それぞれの合成数証人は、封印した資料に収めてある。この表を作る際に、4個が確率的素数判定に通ること、間の整数に判定を通るものが一つもないことを、別のライブラリ（GMP）で計算し直した。

## 付録 C　上側の独立な Lean 証明

### C.1　主成分・標数条件・質量評価

$p\ge5\cdot10^{158}$ の素数に限る。LargeCore の `large_component` は原始的な座標を持つ点および放物点を含む主成分を構成する。原始的 split 座標の接続には Stepanov 型点数評価を用いる。Chen の整除は Chen モジュールで Martin の軌道和から導き、OrderThreshold の `tang23_complete` は主成分の一意性、補集合の閉性および $4p$ 整除を与える。`Independent.lean` の `stable_from_primitive` は、正則な第一座標のファイバーに点が存在することを `Transport.exists_trace_fiber` で与えて符号不変性を導く。下界への短い導出が §7.1 である。

`tang22_large` が位数上界を与え、`MainComponent.characteristic_large` が $24m_od_o<p$ を証明する。Proposition32、FullMass および TangBridge は、この標数条件の下で Tang の命題3.2の式 (4) に対応する評価を独立に導き、§7.2 の (A) へつなぐ。引用は先行結果との対応を示すもので、この経路の未証明の仮定ではない。独立査読では Lean 4.24.0 で Stage1 の147モジュール・2,667宣言がカーネル再検査を通過した。

### C.2　積分上限の緩和と有限証明書

$A=\int_0^{6400}J_{\mathrm L}(\omega)\,d\omega$ とする。Budget.lean の `relaxed_upper` は、同じ素数境界のまま、$A\le7193$ なら上側で連結性が従うことを証明する。両側の数え上げには $2(A+1/20)+2\le143881/10$ を使う。$m\le M_{2d}$ への代入に伴う $2^{3/50}$ を掛けても、$(143881/10)\,2^{3/50}\le15000$ である。さらに $R$ の直接評価を使う。この経路から従来の係数 $14285$ を主張するわけではない。

`five_intervals` は、同一の $J_{\mathrm L}$ に対する隣接5区間の積分上界 $6790,5,61,279,9$ を受け取り、加法性と $6790+5+61+279+9=7144<7193$ を使う。保存表の区切りは $0,0.3,0.5,5,1233.8,6400$（小数表示）である。Lean への証明書では実際の端点を正確に指定して共有し、各区間内のセルの被覆、点ごとの上界（外向き評価）、幅を掛けた総和を検査する必要がある。保存表を整数に切り上げただけではこの認証にならない。付録 A.7 (8) の保存済みの区間計算は、この5区間の区切りで行われている。各区間の上界（順に 6789.56、4.44、60.33、278.10、8.82）は、セルごとに $J_{\mathrm L}$ を上から抑える量の和である。したがって5つの仮定は、計算機援用の意味では成り立っている。Lean で認証するには、511,555 個のセルのデータを書き出し、各セルの比較（exp・cos・平方根・erf を含む）を検査する必要がある。

この還元は Lean 検証済みである。全5区間の数値上界は、保存済みの区間計算により計算機援用の意味では得られている。ただし、それを Lean で認証することと、中間域の156型・756本の符号付き整数等式を `Signed` に渡すことは未完である。本稿の主定理は引き続き計算機援用証明であり、全素数に対する無条件の Lean 形式化を主張しない。
