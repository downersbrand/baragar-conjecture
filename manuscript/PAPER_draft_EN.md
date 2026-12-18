# Strong approximation for Markoff triples modulo primes: a computer-assisted proof of Baragar's conjecture

**Kokoromil**

Research note, revised 18 December 2026 (first draft 14 December). English version of the Japanese original.

Research assistance: Claude (Anthropic), Codex (OpenAI)

---

## Abstract

Let $\mathcal G_p$ be the graph whose vertices are the non-zero $\mathbf F_p$-solutions of
$$
x^2+y^2+z^2=3xyz
$$
and whose edges are given by the three Vieta involutions. Baragar (1991) conjectured that $\mathcal G_p$ is connected for every prime $p$. This is equivalent to the statement that the reduction modulo $p$ of the positive integral Markoff triples exhausts all non-zero solutions (strong approximation modulo primes).

In this note we prove the conjecture for all primes. The proof splits into four ranges according to the size of the prime.

| Range | Method |
|---|---|
| $p\le 393$ | direct search over all vertices |
| $393<p\le 10^{72}$ | rank certificates for integer matrices and the transport theorem |
| $10^{72}<p\le 10^{158.947564}$ | the same (arithmetic cover by 258 type certificates and 28 D2 certificates) |
| $p\ge 5\cdot10^{158}$ | point counts on curves over finite fields and divisor bounds |

In the two middle ranges we use a **transport theorem** (Section 3), which derives connectivity from the rank of a matrix; the certificates are the values of finitely many integer determinants together with the prime factorization of their greatest common divisor. In the upper range we combine a geometric estimate of Tang with explicit upper bounds for the number of maximal divisors and the number of divisors. The determinants in the type certificates (of order up to 1,586) were computed exactly, by modular computation on GPUs followed by reconstruction with the Chinese remainder theorem (Section 4.4). That no prime is missed at the junctions between the ranges was confirmed by primality proofs for the neighbouring primes and compositeness witnesses for the integers between them.

The proof is computer-assisted and involves a large amount of integer computation. All computations have been stored and sealed, and have been rechecked with independent implementations. The proof has not yet been externally peer reviewed.

---

## 1 Introduction

### 1.1 The problem

For a prime $p$ put
$$
X^*(p)=\{(x,y,z)\in\mathbf F_p^3 : x^2+y^2+z^2=3xyz\}\setminus\{(0,0,0)\}.
$$
The vertices are **ordered** triples, and triples with a zero coordinate are included. The three Vieta involutions
$$
R_1(x,y,z)=(3yz-x,\,y,\,z),\quad R_2(x,y,z)=(x,\,3xz-y,\,z),\quad R_3(x,y,z)=(x,\,y,\,3xy-z)
$$
preserve $X^*(p)$. The graph $\mathcal G_p$ is the undirected graph with vertex set $X^*(p)$ and edges given by $R_1,R_2,R_3$.

> **Baragar's conjecture.** The graph $\mathcal G_p$ is connected for every prime $p$.

**Main Theorem.** The graph $\mathcal G_p$ is connected for every prime $p$.

**Corollary (strong approximation modulo primes).** For every prime $p$, reduction modulo $p$ maps the set of positive integral Markoff triples onto $X^*(p)$.

The corollary follows at once from the Main Theorem (Section 2.3).

### 1.2 Earlier results

- Markoff (1879--80) showed that every positive integral solution is obtained from $(1,1,1)$ by repeated Vieta involutions (the Markoff tree).
- Baragar (1991) formulated the conjecture above.
- Bourgain--Gamburd--Sarnak (2016) showed that the set of exceptional primes is extremely sparse and that $\mathcal G_p$ has a giant connected component.
- Chen (2024) showed that the size of every connected component is divisible by $p$; together with BGS this implies that there are at most finitely many exceptional primes. Martin (2025) gave another proof of this theorem.
- Eddy--Fuchs--Litman--Martin--Tripeny (2025) proved connectivity for all primes $p>3.45\cdot10^{392}$.
- Brown (2025) gave an almost linear time algorithm deciding connectivity and verified a finite range.
- Martin (arXiv:2510.07577) gave a criterion deriving connectivity from a dimension condition. Our transport theorem is built on it.
- Tang (aiXiv:2611.00017v6) claims connectivity for $5\le p\le10^{84}$ and for $p\ge10^{151}$. Our proof in the upper range quotes Propositions 2.3 and 3.2 of that manuscript (Section 7).

### 1.3 Outline of the proof

**The middle ranges (Sections 3--6).** In Martin's criterion the graph is connected as soon as a certain function space is large enough, that is, as soon as there is an "admissible polynomial" in every degree. Admissible polynomials are built from the **actual selector** of the prime $p$, a set of divisors of $p\pm1$. Our transport theorem (Theorem TC) shows that if the greatest common divisor $g$ of the maximal minors of a finite integer matrix $M_S(K)$ is not divisible by $p$, then $\mathcal G_p$ is connected for every prime $p$ whose actual selector is contained in $S$ up to height $K$. In this way a single integer matrix (a **type**) handles at once the infinitely many primes singled out by congruence conditions.

We use three kinds of types.

- **D2 types** (28 types): types coming from a deficiency of the power of 2, of 27, of 25 or of 49 in $p\pm1$, or from the separation of a small odd prime.
- **U types** $U(q)$: used when an odd prime $q\le397$ does not divide $p^2-1$.
- **R types** $R(r)$: defined by the least prime factor $r$ of the "odd side" of $p^2-1$.

A case distinction by residues shows that every prime with $393<p\le10^{158.947564}$ falls under one of the types (the **arithmetic cover**). The candidates that escape the case distinction form a finite set of 63 integers, all of which are composite.

**The upper range (Section 7).** If the graph were disconnected, the complement of the main component would have at least $4p$ points. On the other hand, point counts on curves over finite fields (auxiliary polynomials of Stepanov type and the Wronskian method; Appendix C) bound the size of the complement in terms of numbers of divisors of $p\pm1$. Inserting explicit upper bounds for these numbers gives a contradiction for $p\ge5\cdot10^{158}$.

### 1.4 Status of the proof

The proof is computer-assisted. The computations used are the following.

1. The maximal minors of 286 integer matrices (56 for D2, 1,290 for U/R) and the complete prime factorization of their greatest common divisors. The U/R types were computed exactly with GPUs (Section 4.4).
2. The case distinction by congruences in the middle range, and compositeness witnesses for the 63 escaping integers.
3. The search over all vertices for the 77 primes $p\le393$.
4. Numerical certificates for the divisor bounds used in the upper range (interval arithmetic over more than 910,000 integration cells in total).
5. Primality proofs for the primes at the junctions of the ranges.

All of these have been stored and sealed with SHA-256 (Section 9). Within the project, every item was recomputed with an implementation different from the original one. The proofs of the general theorems (the transport theorem, the band formulas, the geometric estimate in the upper range) are given in the text or in the appendices, as a research manuscript. External peer review and a formal verification of the whole proof have not yet been carried out. In the proof assistant Lean 4 the proof has been formalized up to the Main Theorem, with the computational records as inputs (Section 10).

---

## 2 Preliminaries

### 2.1 Two conventions

In most of this note we use the **normalized equation**
$$
x^2+y^2+z^2=xyz,
$$
obtained by multiplying all coordinates by 3. The involutions become $v_x(x,y,z)=(yz-x,y,z)$ and so on. For $p\ne3$ the map $(u,v,w)\mapsto(3u,3v,3w)$ is a bijection from the solutions of the classical equation to those of the normalized equation, and it commutes with each involution (for instance $3(3vw-u)=(3v)(3w)-3u$). Hence for $p\ge5$ the two graphs are isomorphic, edge labels included.

The primes $p=2,3$ are checked directly in the classical form. For $p=2$ there are 4 non-zero solutions and for $p=3$ there are 8; in both cases they form a single orbit. Note that for $p=3$ the normalized equation has no non-zero solution, so the statement "for every prime the non-zero solutions form exactly one orbit" is false for $p=3$ in the normalized form. The Main Theorem is stated in the classical form.

### 2.2 Groups and orbits

Let $H=\langle v_x,v_y,v_z\rangle$ be the Vieta group. Let $\Gamma$ be the group generated by $H$, the coordinate permutations and the double sign changes $(x,y,z)\mapsto(x,-y,-z)$ and so on. Then $H$ is a normal subgroup of $\Gamma$, and $B=V_4\rtimes S_3\cong S_4$ acts on the set of $H$-orbits. Connectivity of $\mathcal G_p$ is equivalent to transitivity of $H$ on $X^*(p)$.

### 2.3 Proof of the corollary (lifting to integral orbits)

In the classical form, changing one coordinate of a positive integral solution gives the new coordinate $c'=3ab-c=(a^2+b^2)/c>0$, so positivity is preserved. By the Main Theorem there is a word in the Vieta involutions leading in $\mathcal G_p$ from $(1,1,1)$ to the target point. Applying the same word to $(1,1,1)$ over the integers gives a positive integral solution at every step, and the last one is congruent to the target modulo $p$. Hence the reduction map is surjective.

We remark that surjectivity modulo prime powers or composite moduli does not follow from this argument. For example, modulo 4 the primitive solution $(1,3,3)$ does not lie in the orbit of $(1,1,1)$.

---

## 3 The transport theorem

In this section we state a theorem that derives connectivity of $\mathcal G_p$ from the rank of an integer matrix. Throughout, $p$ is an odd prime and $X=x^2$.

### 3.1 Notation

**Input polynomials.** We use the two-variable polynomials with integer coefficients
$$
f_N(X,Y)=\sum_{i=0}^N a_{N,i}\,X^{N-i}(X-4)^iY^i,\qquad a_{N,i}=(-1)^i\Bigl[\tbinom{N+i}{N-i}+\tbinom{N+i-1}{N-i-1}\Bigr]
$$
(binomial coefficients outside the usual range are 0).

**The map $\Phi$.** The integer-linear map $\Phi$ from monomials in three variables to polynomials in one variable is defined by the following recursion, after arranging the exponents in decreasing order $r\ge s\ge t$.

- If $s=0$, then $\Phi(x^r)=x^r$.
- If $t=0<s$, then $\Phi(x^ry^s)=2\,\Phi(x^{r-1}y^{s-1}z)$.
- If all three exponents are positive, the total degree is lowered by the Markoff relation $xyz=x^2+y^2+z^2$.

The total degree decreases at every step, so the recursion terminates. The map $\Phi$ is invariant under permutations of the variables and under the Vieta transformations, and it preserves sums over any finite $\Gamma$-invariant set of points. It is $\mathbf Z$-linear but not $\mathbf Z[X]$-linear.

**Annihilating polynomials.** Let $\psi_e(X)$ be the minimal polynomial of $2+\zeta_e+\zeta_e^{-1}$ (so $\psi_2=X$, and for $e\ge3$ the degree is $\varphi(e)/2$). Put
$$
\mathrm{ann}_N(X)=\prod_{e\mid N,\ e\ge2}\psi_e(X),\qquad \deg\mathrm{ann}_N=\lfloor N/2\rfloor .
$$

**The actual selector.** Let $a=(p-1)/2$, $b=(p+1)/2$ and
$$
A(p)=\{e\ge2 : e\mid a \text{ or } e\mid b\}.
$$
For $p\equiv1\pmod 4$ (the **minus family**) put $\mathrm{Sel}(p)=A(p)$; for $p\equiv3\pmod4$ (the **plus family**) put $\mathrm{Sel}(p)=A(p)\setminus\{2\}$.

**Bands and deficiencies.** For a set $A$ put
$$
G_{A,N}=\prod_{e\mid N,\ e\in A}\psi_e,\qquad d_N=\lfloor N/2\rfloor-\deg G_{A,N}.
$$
The **band** of level $N$ is $[N-d_N+1,\,N]$ (empty if $d_N=0$). We write $U_\infty(p)$ for the set of $c\ge3$ that lie in no band of any level $N\ge3$.

**Type matrices.** For a finite set $S\subset\{2,\dots,K\}$, the rows of the matrix $M_S(K)$ are
$$
[X^3,\dots,X^K]\ \Phi\bigl(X^m\,G_{S,N}\,f_N\bigr)\qquad(3\le N\le K,\ 0\le m<d_N^S).
$$
The columns are always the $K-2$ columns $X^3,\dots,X^K$.

### 3.2 The theorems

**Theorem TC (transport theorem).** Let $K\ge3$ and let $g$ be a non-zero integer in the ideal of $\mathbf Z$ generated by the minors of order $K-2$ of $M_S(K)$. If a prime $p$ satisfies

1. $\mathrm{Sel}(p)\cap[2,K]\subseteq S$,
2. $U_\infty(p)\subseteq[3,K]$,
3. $p\nmid g$,
4. $p>2K+1$,

then $\mathcal G_p$ is connected.

**Theorem TCP (pointwise version).** Let $p>2K+1$ be a prime and $A=\mathrm{Sel}(p)\cap[2,K]$. If $\mathrm{rank}_{\mathbf F_p}M_A(K)=K-2$ and $U_\infty(p)\subseteq[3,K]$, then $\mathcal G_p$ is connected.

In the actual certificates $g$ is given by a Bezout identity $g=\sum u_i\delta_i$ among two or more stored maximal minors $\delta_i$. It is not necessary that $g$ be the greatest common divisor of all minors.

### 3.3 Proof

**(a) Transport of the integral rank.** Let $A=\mathrm{Sel}(p)\cap[2,K]$. By condition 1 we have $G_{S,N}=G_{A,N}H_N$ with $H_N$ a monic polynomial with integer coefficients. Writing $H_N=\sum_jh_jX^j$,
$$
\Phi(X^mG_{S,N}f_N)=\sum_jh_j\,\Phi(X^{m+j}G_{A,N}f_N),
$$
and $m+j<d_N(p)$ in every term. Hence $M_S(K)=L\,M_A(K)$ with an integer matrix $L$, and the Cauchy--Binet formula gives the inclusion of ideals $I_{K-2}(M_S)\subseteq I_{K-2}(M_A)$. Since $p\nmid g$, we get $\mathrm{rank}_{\mathbf F_p}M_A(K)=K-2$. This reduces Theorem TC to Theorem TCP, which we now prove.

**(b) Admissibility of the rows.** Let $\mathcal P(\mathbf F_p)$ be the space of one-variable polynomials (functions modulo $x^p-x$) whose sum over every finite $\Gamma$-invariant set of points is 0. With $\rho(x,y,z)=(x,z,xz-y)$, the following identity holds in the integral Markoff ring:
$$
(\rho-1)H_N=U_{N-1}(x)\,f_N(x^2,y^2),\qquad
H_N=(-1)^{N+1}\sum_{k=0}^{2N}\tbinom{2N}{k}(-z)^{2N-k}y^kU_{N+k-1}(x).
$$
Here $U_r$ is the Chebyshev polynomial of the second kind, normalized by $U_{r-1}(t+t^{-1})=(t^r-t^{-r})/(t-t^{-1})$ (the proof is in Appendix A.3). Sum over a $\rho$-orbit with fixed first coordinate $\xi$. If $U_{N-1}(\xi)\ne0$ the sum is 0 (it telescopes). If $U_{N-1}(\xi)=0$, then for a root $t$ of $t^2-\xi t+1=0$ the order $e=\mathrm{ord}(t^2)$ divides $N$ and divides $a$ or $b$, so $G_{A,N}(\xi^2)=0$. The value $\xi=0$ is killed by $\psi_2$ in the minus family, and in the plus family it does not occur because $y^2+z^2=0$ has no non-zero solution. Therefore $\Phi(X^mG_{A,N}f_N)\in\mathcal P(\mathbf F_p)$.

**(c) Coefficient formulas in the upper half.** Take the monic integral basis $b_B(X)=\sum_{r=0}^B\binom{2r}{r}\frac{1}{1-2r}X^{B-r}$. We use the following two general formulas (proved in Appendix A).

- **(B0$'$) Degree bound (BAND).** For every $A\ge0$, $\deg\Phi(X^Af_N)\le N$.
- **(H) Upper-half formula.** For $N\ge3$, $A\ge0$ and $0\le j<N/2$,
$$
[b_{N-j}]\,\Phi(X^Af_N)=\frac1N\tbinom{2N-j-1}{j}\sum_{\beta\in\mathrm{Roots}(\mathrm{ann}_N)}w_\beta\,\beta^{A+j}(4-\beta)^{N-j},
$$
where $w_\beta=2$ for $\beta\ne0$, $w_0=1$ and $0^0=1$.

**(d) The band gives genuine leading degrees.** Assume $2N<p$ and let $\beta_1,\dots,\beta_d$ ($d=d_N(p)$) be the distinct roots of $T=\mathrm{ann}_N/G_{A,N}$. Combining (H) with the coefficients of $X^mG$, the top $d\times d$ coefficient matrix has determinant
$$
\det B=N^{-d}\Bigl(\prod_jC_j\Bigr)4^{d(d-1)/2}\prod_iw_iG(\beta_i)(4-\beta_i)^{N-d+1}\prod_{i<k}(\beta_k-\beta_i)^2,\qquad C_j=\tbinom{2N-j-1}{j},
$$
and for $2N<p$ every factor is non-zero. Hence for each degree $c$ in the band $[N-d+1,N]$ there is a polynomial of degree exactly $c$ in $\mathcal P(\mathbf F_p)$.

**(e) Choice of the level for the tail.** Put $M=(p-3)/2$ and take any $c$ with $K<c\le M$. If $c\notin A(p)$, take $N=c$; then $c$ is the top of the band and $2N\le p-3$. If $c\in A(p)$, then $c$ is a proper divisor of $a$ or $b$, so $c\le(p+1)/4$, and by condition 2 there is a level $N\le2c-2$ whose band contains $c$, with $2N\le p-3$. In both cases (d) applies.

**(f) Three constraints in low degree.** For $3\le L\le M$ put
$$
E_L=\Bigl\{\textstyle\sum_{j=0}^Lc_jX^j : c_0=0,\ c_1-12c_2=0,\ \sum_j\binom{2j}{j}c_j=0\Bigr\}.
$$
Then $\dim E_L=L-2$ and the projection $E_L\to[X^3,\dots,X^L]$ onto the high coefficients is an isomorphism (the determinant fixing the low coefficients is 30). From the full column rank in (a) and from (e) we get $E_M\subseteq\mathcal P(\mathbf F_p)$. Monomials of odd degree lie in $\mathcal P(\mathbf F_p)$ by the sign changes. Hence $\mathcal P(\mathbf F_p)$ contains the space $W=E_M(x^2)+\mathrm{span}\{x,x^3,\dots,x^{p-2}\}$ of dimension $p-4$.

**(g) The point-count vector and the last two rows.** The point-count vector of the first coordinate over all Markoff points is
$$
Y_M=e_{p-1}+\sum_{j=0}^{(p-1)/2}\tbinom{2j}{j}e_{2j}.
$$
The formula printed as (4.2) in Martin's paper has leading coefficient $2e_{p-1}$, which is too large by 1 (because $\sum_{\alpha\in\mathbf F_p}\alpha^{p-1}=-1$; for instance for $p=13$ the observed value is 2). We have $W^\perp=\mathrm{span}\{Y_M,e_0,Y_0,Y_p\}$ with $Y_0=e_2-12e_4$ and $Y_p=e_{p-1}/4$, and
$$
q_1=\Phi\bigl((x^{p+1}-x^2)y^2\bigr),\qquad q_2=\Phi\bigl((x^{p+1}-x^2)[\tfrac23(y^4+y^2z^2)+\tfrac16x^2y^2]\bigr)
$$
belong to $\mathcal P(\mathbf F_p)$, with $\begin{pmatrix}q_1\\q_2\end{pmatrix}(Y_0,Y_p)=\begin{pmatrix}-4&2\\0&20\end{pmatrix}$ (determinant $-80$). Hence $\mathcal P(\mathbf F_p)^\perp=\mathrm{span}\{Y_M,e_0\}$, and Martin's criterion (Theorem 4.7 with $\kappa=0$) shows that there is only one $\Gamma$-orbit apart from the origin. Since Martin's Corollary 4.2 excludes the fibres over $\pm2$, we add the following supplement for the exceptional fibres: the fibre over a primitive split trace consists of $p-1$ points forming a single orbit, so the point-count function of any other orbit vanishes there. A non-zero point all of whose coordinates lie in $\{0,\pm2\}$ gives $x^2+y^2+z^2-xyz\in\{4,8,20\}$ and is therefore not a solution ($p\ge11$).

**(h) Descent to the Vieta group.** The group $B\cong S_4$ acts transitively on the set of $H$-orbits, and the stabilizer of the $H$-orbit containing $(3,3,3)$ contains $S_3$. Hence the number of $H$-orbits is 1 or 4. If it were 4, the double sign changes would fix no orbit. On the other hand $L=p-1$ (minus) or $p+1$ (plus) is a multiple of 4, and in the fibre whose first coordinate is the trace $\xi$ of a primitive $L$-th root of unity $\zeta$, the $(L/4)$-th power of the product of two Vieta involutions equals $-I$. Hence a sign change fixes some $H$-orbit, and the case of 4 orbits does not occur. So there is one $H$-orbit and $\mathcal G_p$ is connected. $\square$

**Remark.** The small characteristics excluded in TCP are exhausted by $2N<p$, by $p\ge11$ (the determinants 30 and $-80$) and by $L\ge12$.

---

## 4 Types and the reduction of infinite bands to finite data

### 4.1 Definition of the types

For $D\ge3$ the infinite selector of a type is defined as follows (as it stands in the minus family; with 2 removed in the plus family).

- **Prime-power type** $D=q^k$: $\bar A_D=\{e\ge2 : D\nmid e\}$. The inclusion $A(p)\subseteq\bar A_D$ is equivalent to $v_q(p^2-1)\le k-1$ if $q$ is odd, and to $v_2(E)\le k-1$ if $q=2$. Here $E$ is the even one of $a,b$ and $O$ is the odd one.
- **Separated type** $D=2q$: $\bar A_D$ is the set of all $e\ge2$ that do not satisfy both conditions "divisible by $q$" and "having a prime factor smaller than $q$". The inclusion $A(p)\subseteq\bar A_{2q}$ is equivalent to the condition $\mathrm{Sep}_q(p)$: "$q\nmid p^2-1$, or the side ($E$ or $O$) containing $q$ has no prime factor smaller than $q$".

The **U type** $U(q)$ is the prime-power type with $D=q$ an odd prime; it applies when $q\nmid p^2-1$. The **R type** $R(r)$ is the separated type with $D=2r$; it applies when $r$ is the least prime factor of $O$.

### 4.2 Lemma C2 (reduction of infinite bands)

**Lemma.** Suppose the selector of a type contains no multiple of $D$, and let $\delta=\deg\psi_D$. Then $d_{jD}\ge j\delta$, and the bands $[j(D-\delta)+1,\,jD]$ are adjacent for $j\ge\lceil D/\delta\rceil-1$ and cover $[c_0,\infty)$.

**Proof.** From $\varphi(Df)\ge\varphi(D)\varphi(f)$ and $\sum_{f\mid j}\varphi(f)=j$ we get $d_{jD}\ge\sum_{f\mid j}\deg\psi_{Df}\ge j\delta$. $\square$

For $c<c_0$, the levels of the bands containing $c$ are restricted to $N\le2c-1$, so $U_\infty$ is determined by a finite computation. In each type certificate, $U_\infty\subseteq[3,K]$ was verified in this way.

### 4.3 Certificates

For each type we stored the following.

- The definition of the type matrix $M_S(K)$ (reconstructible from the atom data) and its SHA-256.
- The integer values of two or more signed maximal minors.
- The Bezout identity $g=\sum u_i\delta_i$ and the complete prime factorization of $g$.
- The verification of $U_\infty\subseteq[3,K]$ by Lemma C2.

Define the **strict threshold** of a type as $\max(2K+1,\ P^+(g))$, where $P^+(g)$ is the largest prime factor of $g$. Conditions 3 and 4 hold for every prime above the threshold.

| Family | Types | Largest $K$ | Largest $P^+(g)$ | Largest threshold |
|---|---:|---:|---:|---:|
| D2 | 28 | 196 | 389 | 393 |
| U/R | 258 | 1588 | 3169 | 3177 |

The 258 U/R types consist of $U(q)$ for every prime $5\le q\le397$ in both the minus and the plus family, and of $R(r)$ for the adopted values of $r$. The number of stored integers is 1,290.

### 4.4 Computing the certificates (exact computation on GPUs)

The matrices of the U/R types are as large as 1,985 rows by 1,586 columns (minus $U(397)$, $K=1588$), and the maximal minors are integers of several hundred thousand bits or more. They were obtained not as floating-point approximations but as **exact integers**, by the following procedure.

1. **Atom tables.** The entries of the type matrices are assembled from the coefficients of $\Phi(X^Af_N)$ (the atoms). We computed the atoms for the 765 levels required (largest $N=1588$). The coefficients in the lower half were obtained by running the recursion for $\Phi$ on a GPU modulo 31-bit primes and reconstructing the integers by the Chinese remainder theorem (CRT). The number of primes was determined by a proved upper bound for the absolute values of the entries, plus 8 redundant primes. The coefficients in the upper half were computed directly as integers from formula (H).
2. **Determinants.** For each type the matrix was reduced modulo many 31-bit primes, the residues of the minors were obtained by LU decomposition for each prime, and the integers were reconstructed by CRT. The number of primes was chosen so that, for the Hadamard bound $2^H$ of the determinant, the product of the primes other than the 8 redundant ones exceeds $2^{H+2}$. The reductions modulo primes used matrix products of 8-bit integers (in the spirit of Ozaki Scheme II).
3. **Independent checker.** A program separate from the generator checked, for each certificate, the hash of the matrix, the range of the residues, consistency with the redundant primes, agreement of the determinant modulo check primes, and the factorization of $g$. We confirmed that four kinds of deliberately corrupted certificates (a single wrong residue, a consistent error, a changed matrix entry, a corruption in the middle of the computation) are all rejected.

Five integers were stored for each type (one maximal minor and four bordered determinants), which makes 1,290 for the 258 types.

| Object | Computation | Result |
|---|---|---|
| Full rank of the 258 types (preliminary check) | GPU, two 31-bit primes | rank $K-2$ in all cases |
| The 151 types with $K\le600$ | exact computation on CPU (FLINT) | all pass the checker |
| The 107 types with $K>600$ | GPU (NVIDIA L4) | all pass the checker |
| Comparison of GPU and CPU | the same types computed both ways (more than 20) | stored integers agree byte for byte |

For all 258 types, the cofactor of $g$ after removing the prime factors below 20000 is 1, and the largest prime factor is 3169 (for $K=1588$). The GPUs used were an NVIDIA RTX 5070 and an L4. For the three primes at which a pivot vanished on the GPU, the computation was redone on the CPU.

**Remark.** With certificates of this kind, a wrong value of a minor may by accident produce a $g$ with only small prime factors and thus look like a "pass". The range check with redundant primes and the check primes are indispensable to prevent this.

---

## 5 Small primes ($p\le393$)

For the 77 primes $p\le393$ we ran a breadth-first search from the seed point $(1,1,1)$ of the classical equation using only the three Vieta involutions. Independently, the total number of points was counted from the discriminant of the quadratic equation in $z$ for each $(x,y)$, and the number of points reached was found to equal the number of all points other than the origin. In total 3,420,912 points were visited. The prime $p=2$ was enumerated directly. Hence the Main Theorem holds for $p\le393$.

---

## 6 The arithmetic cover ($393<p\le 10^{158.947564}$)

In this section $p>393$, $\varepsilon=1$ (minus) or $-1$ (plus), $E=(p-\varepsilon)/2$ (even) and $O=(p+\varepsilon)/2$ (odd). We have $\gcd(E,O)=1$.

### 6.1 Outside the D2 root

**Theorem D2.** If $p>393$ satisfies
$$
p\not\equiv1\pmod{1124388064800}\quad(\text{minus}),\qquad p\not\equiv-1\pmod{74801040398884800}\quad(\text{plus}),
$$
then $\mathcal G_p$ is connected. Here
$$
1124388064800=2^5\cdot3^3\cdot5^2\cdot7^2\cdot11\cdot13\cdot17\cdot19\cdot23,
$$
$$
74801040398884800=2^6\cdot3^3\cdot5^2\cdot7^2\cdot11\cdot13\cdot17\cdot19\cdot23\cdot29\cdot31\cdot37 .
$$
We call the excluded residue class the **root**.

**Proof.** Let $C(p)$ be the condition that one of the 24 types (those with $D=6$, 10, 14, 16, 22, 26, 27, 32, 34, 38, 46, 58, 62, 74 in the respective families) applies. Suppose $C(p)$ fails. From the negation of $\mathrm{Sep}_3$, the prime 3 is on the $E$ side (the only prime smaller than 3 is 2, and $O$ is odd). By induction in increasing order, all smaller primes so far are on the $E$ side, and the negation of $\mathrm{Sep}_q$ forces $q$ onto the $E$ side each time. Hence the negation of $C(p)$ is equivalent to a weak congruence condition (modulo $32125373280$ or $2137172582825280$), and adding the condition $25,49\mid p^2-1$, under which the additional types for 25 and 49 do not apply, gives the root above. The strict threshold of each type is at most 393, so Theorem TC applies. $\square$

### 6.2 Inside the root

A prime inside the root satisfies $p\ge1{,}124{,}388{,}064{,}801$, far above the largest U/R threshold 3177.

**(i) U types.** For $p>3$ we have $3\mid p^2-1$. If some prime $q$ with $5\le q\le397$ does not divide $p^2-1$, we use $U(q)$.

**(ii) R types.** Suppose every odd prime $3\le q\le397$ divides $p^2-1$, and let $r$ be the least prime factor of $O$. If $r>397$, then all odd primes up to 397 are on the $E$ side and $4\prod_{3\le s\le397}s$ divides $p-\varepsilon$. The left-hand side has 162 digits and exceeds $10^{159}+1$, a contradiction for $p$ in our range. Hence $r\le397$. Since $O$ has no prime factor smaller than $r$, the condition $\mathrm{Sep}_r(p)$ holds, and if $r$ is an adopted parameter we use $R(r)$.

**(iii) Omitted branches.** In the branches for the values of $r$ that were not adopted (24 branches in each family), we assign $p\equiv\varepsilon\pmod s$ for $s<r$, the opposite sign for $s=r$, and both signs for $r<s\le397$. Together with the D2 root, the modulus of the Chinese remainder theorem exceeds the upper end of the range, so each sign assignment gives at most one integer. We examined 16,777,215 assignments in the minus family and 46,137,343 in the plus family; the integers remaining in the range are 18 (minus) and 45 (plus), and all of them are composite, satisfying $2^{n-1}\not\equiv1\pmod n$. The examination was carried out up to the right end $887\cdot10^{156}$ ($>10^{158.947564}$), and the set of 63 integers agrees with that of a separate implementation restricted strictly to the range.

**(iv) Simplification in the lower range.** For $p\le10^{72}$, the least omitted parameter is 257 in the minus family and 241 in the plus family. If $r$ were at least that, then $4\prod_{3\le q<r_0}q\mid p-\varepsilon$, where the left-hand side has 102 and 97 digits respectively and exceeds $10^{72}+1$. Hence $r$ is always an adopted parameter and (iii) is not needed.

Thus every prime $p$ with $393<p\le10^{158.947564}$ falls under one of the types D2, U, R, and $\mathcal G_p$ is connected by Theorem TC.

### 6.3 Remark: the limit of a fixed set of types

Since the set of types is finite, it cannot be used as it stands for all primes. For example, for
$$
F=\mathrm{lcm}\Bigl(1124388064800,\ 4\prod_{3\le q\le397}q\Bigr)
$$
the number $p=9F+1$ is a prime with 166 digits for which none of the 286 types satisfies the selector inclusion. This is why the cover above stops at the upper end of the range, and why the upper range is treated by a different method (Section 7). For this particular prime, we built the matrix with $K=192$ from the auxiliary selector $\{e\ge2 : 32\nmid e\}$ and verified that its rank modulo that prime is 190 (Theorem TCP).

---

## 7 The upper range ($p\ge5\cdot10^{158}$)

In this section we use the normalized equation. Put $N=p-1$, $P=p+1$; $\tau$ denotes the number of divisors and $\omega$ the number of distinct prime factors.

**Proposition.** Let $p_0=5\cdot10^{158}$. For every prime $p\ge p_0$ the graph $\mathcal G_p$ is connected. Since $5^4<10^3$ we have $p_0<10^{158.75}$, so this range overlaps that of Section 6.

### 7.1 The main component and its complement

For every positive integer $n$ we have $\tau(n)\le50000\,n^{1/8}$ (the product over primes of the maxima of $(j+1)^8/q^j$ is evaluated by a finite computation). Moreover $n/\varphi(n)\le2^{\omega(n)}\le\tau(n)$. Put $\Lambda=50000P^{1/8}$. For $p\ge p_0$ we have $\sqrt p>192\Lambda^3$, and in particular $(p+1)\varphi(N)/N>16\sqrt p\,2^{\omega(N)}$.

For $p\ge p_0$, all points with a primitive split or non-split coordinate, as well as all points with a parabolic coordinate $\pm2$, lie in one orbit $C_0$ (cf. Tang [10, Proposition 2.3]; see Appendix C for the independent proof). A double sign change sends orbits to orbits: it commutes with Vieta involutions, and conjugation by a coordinate permutation sends it to another double sign change. In the torus whose order among $p-1$ and $p+1$ is divisible by four, a generator $r$ has $-r$ as another generator. Thus $a=r+r^{-1}$ and $-a$ are both primitive. A point with this regular coordinate $a$ exists (Appendix C). This point and each of its double sign changes belong to $C_0$, so each sign change preserves $C_0$. Its complement $\mathcal B$ is invariant under sign changes and Vieta involutions.

The group of double sign changes has order four. If a nonidentity element fixes a point, the two coordinates whose signs change must vanish because $p$ is odd; the Markoff equation forces the third coordinate to vanish as well. The origin was removed, so the action is free and $4\mid|\mathcal B|$. By Chen's divisibility theorem (formalized via Martin's orbit-sum proof; Appendix C), $p\mid|\mathcal B|$. Thus $4p\mid|\mathcal B|$, and $|\mathcal B|\ge4p$ if $\mathcal B$ is nonempty. This lower bound does not use Hasse--Weil.

### 7.2 Bounding the orders in the complement

Assume $\mathcal B\ne\varnothing$. Let $d_o$ be the largest order of a coordinate in $\mathcal B$ and $m_o$ the number of maximal divisors of $p\pm1$ not exceeding $d_o$. From $d_o\le4\sqrt p\,\Lambda^2$ and $m_o\le2\Lambda$ we get $24m_od_o<p$ (the characteristic condition). The order bound corresponds to Tang [10, Lemma 2.2]; Appendix C records the independent Lean proof in this range.

Write each coordinate as $r+r^{-1}$ and let $d$ be the largest half-order ($\mathrm{ord}(r^2)$) in $\mathcal B$, so that $d_o=2d$. Let $m$ be the total number, and $E$ the total sum, of the maximal divisors of $n_\mp=(p\mp1)/2$ not exceeding $d$, and let $R$ be the sum of $\varphi(t)/t$ over the divisors $t\le d$. Formula (4) in Proposition 3.2 of Tang gives
$$
d^2<\tfrac{27}{2}m^2E,\qquad p\le m\bigl(\tfrac{27}{2}m^2+3\bigr)\,d\,R/2 .
$$
Using $E\le md$ and $m\ge2$ and multiplying the two inequalities, we obtain
$$
p^2<\tfrac{87723}{128}\,m^9\,d\,R^2 .\tag{A}
$$

### 7.3 Upper bounds for the numbers of divisors

Let $M_x$ be the sum, over $p-1$ and $p+1$, of the numbers of maximal divisors not exceeding $x$, and $D_x$ the corresponding sum of the numbers of divisors not exceeding $x$. Numerical certificates obtained by interval arithmetic give
$$
M_x\le14285\,x^{a}P^{\eta},\qquad D_x\le210000\,x^{b}P^{\zeta},\qquad a=\tfrac{3}{50},\ \eta=\tfrac{11}{125},\ b=\tfrac{777}{10000},\ \zeta=\tfrac{807}{10000}
$$
(the derivation is in Appendix A.7). It follows that $m\le15000\,d^aP^\eta$ and $R\le210000\,d^bP^\zeta$.

### 7.4 The contradiction

Put $k=15000$ and $v=210000$. Then $d^{1-3a}<\frac{27}{2}k^3P^{3\eta}$. Substituting this into (A), the right-hand side divided by $p^2$ is
$$
\tfrac{87723}{128}k^9v^2\bigl(\tfrac{27}{2}k^3\bigr)^uP^s/p^2,\qquad u=\tfrac{8477}{4100}<\tfrac{207}{100},\quad s=\tfrac{1536717}{1025000}<\tfrac32 .
$$
Since $P\le\frac{1001}{1000}p$, for $p\ge p_0$ this value is less than $0.98$ by the following comparison of integers:
$$
\Bigl(\tfrac{87723}{128}k^9v^2\Bigr)^{100}\Bigl(\tfrac{27}{2}k^3\Bigr)^{207}\Bigl(\tfrac{1001}{1000}\Bigr)^{150}<\Bigl(\tfrac{98}{100}\Bigr)^{100}p_0^{50}.
$$
This contradicts (A). Hence $\mathcal B=\varnothing$ and $\Gamma$ is transitive. Since $(3,3,3)$ is fixed by the permutations, $H$ is transitive as well. $\square$

### 7.5 Other routes

There are other proofs for the upper range, with different dependencies.

- **The original route** ($p\ge10^{158.947564}$): the typed estimate E1, the corrected E2, the estimate H2 for distinct orders (constant 4.370), and weighted divisor sums. At the adopted end point, $0.99999996271914696\le\Xi/(4p)\le0.99999996271914697<1$.
- **A route without numerical integration** ($p\ge10^{228}$): the contradiction is derived from (A) using only elementary upper bounds for $\tau$.
- **A route quoting Theorem 1.1 of Tang** ($p\ge10^{151}$): Theorem 1.1 of Tang claims connectivity for $p\ge10^{151}$. If it is quoted, the cover of Section 6 is needed only up to $10^{151}$. Since the cover of Section 6 reaches $10^{158.947564}$, there is an overlap of about 8 digits. This route, however, depends on the whole computational appendix of that manuscript. We have not recomputed all of its numerical inputs, so the main route of this note is Sections 7.1--7.4.

---

## 8 Joining the ranges

Let $L=10^{72}$ and $\mathsf B=\lfloor10^{39736891/250000}\rfloor$ ($=\lfloor10^{158.947564}\rfloor$). We verified in integers that $\mathsf B^{250000}<10^{39736891}<(\mathsf B+1)^{250000}$.

| Junction | Primes on both sides | Integers in between |
|---|---|---|
| lower / middle | $L-117$, $L+39$ | 155, each with a compositeness witness |
| middle / upper | $\mathsf B-74$, $\mathsf B+40$ | 113, each with a compositeness witness |

Primality proofs were given for the four primes. Section 6 covers $393<p\le\mathsf B$ and Section 7 covers $p\ge5\cdot10^{158}$, and the two overlap. Together with Section 5, all primes are covered. This completes the proof of the Main Theorem. $\blacksquare$

---

## 9 Reproducibility of the computations

The results of the computations are collected in the following sealed archives.

- **G6**: the certificates of the 28 D2 types and the 258 U/R types, the checker for the cover, and the witnesses for the exceptional integers.
  SHA-256 `b3aeb63821695e7bdb908c966c9d65c2e7276fa2709ffba1d2ad14e03b5e6a09`
- **G6 supplement**: the record of rebuilding the determinants of 235 types from the definition (7,913 files).
  SHA-256 `f7d4c3891ded74ff178ceef7d5e0b00b1b34d0d10ab2285ea9c47b5bec131b93`

**Independent recomputation.** The following were recomputed with implementations different from the original ones.

- More than 32.32 million residues were recomputed from the 1,290 stored integers, and the cofactor 1 of $g$ was confirmed in all 258 cases.
- The matrices of the 28 D2 types were assembled from the atom data and the 56 maximal minors were recomputed in integer arithmetic.
- For 235 types the matrices were rebuilt from the definition of $\Phi$, and agreement of the 1,290 integers was confirmed (G6 supplement).
- The case distinction of the cover (Section 6) was reconstructed using standard Python only.
- The numerical integrals for the divisor bounds in the upper range were rerun (511,555 cells for maximal divisors, 201,700 cells for divisors, 201,700 cells for the totient-weighted sum).
- The exhaustive search of Section 5, and the primality proofs and compositeness witnesses of Section 8.

**Rerunning.** In each sealed folder, run `python -B verify_seal.py --expect <SHA-256>` (comparison of all bundled files), `verify_cover.py` (reconstruction of the cover), `verify_ledger.py` (comparison of residues and gcds), and so on.

---

## 10 State of the formalization

In the proof assistant Lean 4 (version 4.24.0, with mathlib) the Main Theorem has been formalized as a theorem of the following form (`Baragar.Stage1.classical_all_tang`).

> If the three inputs below hold, then $\mathcal G_p$ is connected for every prime $p$.

The corollary (lifting to positive integral solutions) is `strongApprox_all_tang`. The only axioms used are `propext`, `Classical.choice` and `Quot.sound`.

**Inputs remaining as hypotheses.** All three are computational records; no theorem quoted from the literature remains as a hypothesis.

1. The equalities giving the values of the signed determinants for 156 types, 756 equalities (those certificates of Section 4 whose values have not yet been matched inside Lean).
2. The bound for maximal divisors $M_x\le14285\,x^{a}P^{\eta}$ (for primes $p\ge5\cdot10^{158}$ and $0<x<p-1$).
3. The bound for divisors $D_x\le210000\,x^{b}P^{\zeta}$ (for the same primes and $x>0$).

**Latest form (18 December 2026).** The theorem `Baragar.Independent.relaxed_cells` of Appendix C.2 replaces inputs 2 and 3 by a single certificate guaranteeing, interval by interval, that $\int_0^{6400}J_{\mathrm L}\le7193$ for the maximal-divisor envelope $J_{\mathrm L}$ (`Divisor.Mode.maximal.Cells 7193`). The remaining inputs are then input 1 and this interval certificate. The definition of $J_{\mathrm L}$ (clipping of exponents) and the budget 7193 include slack chosen to make the Lean formulation convenient. The stored interval computation of Appendix A.7 (8) computes, cell by cell, the quantities in exactly the form of this certificate, and gives $\int_0^{6400}J_{\mathrm L}\le7141.25$ in the computer-assisted sense. However, the cell data have not yet been exported in a form Lean can read and checked by the kernel, so this input remains a hypothesis inside Lean.

**Proved inside Lean.**

- Martin's criterion, the transport theorems TC/TCP, and the formula (H) in all depths (Section 3, Appendix A.1--A.6).
- The arithmetic cover (Section 6) and the joining of the ranges (Section 8). The upper end is the $\mathsf B=\lfloor10^{39736891/250000}\rfloor$ of the text.
- The 77 primes $p\le393$ (Section 5). No external search record is used as input; the check is carried out inside the Lean kernel.
- Chen's theorem (the size of every Vieta orbit is divisible by $p$), and the fact that a non-empty complement has at least $4p$ points. The proof by Martin's orbit sums was formalized.
- Lemma 2.2, Proposition 2.3 and formula (4) of Proposition 3.2 of Tang, which are quoted in Section 7. They were proved only in the range $p\ge5\cdot10^{158}$. The part connecting primitive split coordinates uses, instead of the Hasse--Weil bound of the original, a different proof with a point count by auxiliary polynomials (Stepanov's method).
- Inequality (A) and the comparison of integers of Sections 7.2--7.4.

**Other versions.** Theorems deriving the same conclusion from fewer inputs were also formalized.

- For $p\ge10^{300}$ connectivity is proved without any of the three inputs (`connected_tail`).
- A version without input 3 (`classical_all_of_maximal`), which bounds the sum $R$ of Section 7.2 directly.
- Versions in which inputs 2 and 3 are replaced by upper bounds for integrals over a finite interval, and further by finitely many numerical comparisons per cell. The verification of the numbers themselves is not included.

**Checks.** The 147 modules added for this (2,667 declarations) were rebuilt from the first one, replayed in the kernel and audited for axioms (517 items). The axiom audit of the earlier part covered 10,049 theorems.

What has not been formalized is the computational records themselves (the numbers in inputs 1--3). The formal verification of the whole proof is therefore not yet complete.

---

## 11 Corrections to the literature

In the course of the proof we found that the following corrections to the quoted literature are needed.

1. **Formula (4.2) of Martin (arXiv:2510.07577v2).** The leading coefficient of the point-count vector is printed too large by 1 (Section 3.3 (g)). Corollary 4.2 of the same paper excludes the fibres over $\pm2$, so the treatment of the exceptional fibres has to be supplemented.
2. **Lemma 2.1 of Eddy--Fuchs--Litman--Martin--Tripeny.** The point $[1:\alpha:0]$ is missing from the enumeration of the boundary of the projective cubic $\alpha X^2Y-XY^2-XZ^2+\beta YZ^2=0$. Example: $p=11$, $\alpha=\beta=9$. For this reason the constants $6oe$ and $4oe/p$ of that paper do not follow directly from the substitution made there. In addition, the decimal form $3.488\ldots\cdot10^{392}$ of the threshold disagrees with the actual product $3.448\ldots\cdot10^{392}$.
3. **The rotation at the parabolic coordinate $-2$.** A single rotation may leave the original line ($p=13$, $x=-2$, $(y,z)=(0,3)\mapsto(3,7)$); the square of the rotation has to be used.

---

## References

1. A. Markoff, Sur les formes quadratiques binaires indéfinies, *Math. Ann.* 15 (1879); 17 (1880).
2. A. Baragar, *The Markoff equation and equations of Hurwitz*, Ph.D. thesis, Brown University, 1991.
3. J. Bourgain, A. Gamburd, P. Sarnak, Markoff triples and strong approximation, *C. R. Math. Acad. Sci. Paris* 354 (2016), 131--135.
4. J. Bourgain, A. Gamburd, P. Sarnak, Markoff surfaces and strong approximation: 1, arXiv:1607.01530.
5. W. Y. Chen, Nonabelian level structures, Nielsen equivalence, and Markoff triples, *Ann. of Math.* 199 (2024), 301--443.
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

## Appendix A. Proofs of the general formulas

This appendix contains the general formulas used in Section 3.3 (A.1--A.6) and the derivation of the divisor bounds of Section 7.3 (A.7). The statements in A.1--A.6 are identities with integer coefficients; no prime and no finite field is assumed. The notation is that of Section 3.1, and we write $X=x^2$, $Y=y^2$. Since $\Phi$ is $\mathbf Z$-linear but not $\mathbf Z[X]$-linear, a polynomial in $X$ is never taken outside $\Phi$ in what follows.

We write $N$ for the level, $A$ for the shift and $k$ for the depth (the $j$ of formula (H) in the text). The shift operator on sequences $f(A)$ is $(\sigma f)(A)=f(A+1)$. The polynomials $U_r$ are defined by $U_0=1$, $U_1=x$, $U_{r+1}=xU_r-U_{r-1}$; they satisfy $U_{r-1}(t+t^{-1})=(t^r-t^{-r})/(t-t^{-1})$.

The contents of A.1--A.6 have also been formalized in Lean (Section 10; the degree bound is `ArbitraryBand.atom_band`, the annihilator is `PhiAnnihilator.selectorRow_ann`, and the formula in all depths is `GreenBoundaryRoute.endpoint`). Here we give proofs in human-readable form. Apart from the general proofs, each formula was compared, in a small range, with the values computed from the recursion exactly as defined (A.8).

### A.1 Basic properties of $\Phi$

Let $F=x^2+y^2+z^2-xyz$ and $\mathcal S=\mathbf Z[x,y,z]/(F)$.

**Lemma A.1.** (i) $\Phi(FP)=0$ for every polynomial $P$. Hence $\Phi$ defines a $\mathbf Z$-linear map on $\mathcal S$. (ii) $\Phi((xy-2z)Q)=0$ for every $Q\in\mathbf Z[x,y]$. (iii) The image of a monomial whose three exponents have the same parity is a polynomial in $X$ with integer coefficients.

**Proof.** Since $\Phi$ is defined after sorting the exponents, it is invariant under permutations of the variables. Hence the two rules of the recursion hold irrespective of the order of the exponents, in the form
$$
\Phi(x^{a+1}y^{b+1}z^{c+1})=\Phi(x^{a+2}y^bz^c)+\Phi(x^ay^{b+2}z^c)+\Phi(x^ay^bz^{c+2}),\qquad
\Phi(x^{a+1}y^{b+1})=2\,\Phi(x^ay^bz)
$$
for all $a,b,c\ge0$. These are (i) and (ii) for monomials, and the general case follows by linearity. (iii) At each step of the recursion the parities of the three exponents flip simultaneously. On reaching an axis two exponents are 0, so the remaining one is even. $\square$

**Lemma A.2 (Vieta invariance).** Let $\nu(x,y,z)=(x,y,xy-z)$. Then $\Phi(\nu P)=\Phi(P)$ for every $P\in\mathcal S$. Consequently $\Phi(\rho P)=\Phi(P)$ for $\rho(x,y,z)=(x,z,xz-y)$, and
$$
\Phi\bigl(g(x)\,(\rho H-H)\bigr)=0\qquad(g\in\mathbf Z[x],\ H\in\mathcal S).\tag{A.1}
$$

**Proof.** Put $z'=xy-z$; in $\mathcal S$ we have $z+z'=xy$ and $zz'=x^2+y^2$. For $k\ge1$, $(z')^k-z^k=(z'-z)\,h_{k-1}(z,z')$, where $h_{k-1}$ is a complete symmetric polynomial and therefore lies in $\mathbf Z[x,y]$. Since $z'-z=xy-2z$, the element $x^ay^b\bigl((z')^k-z^k\bigr)$ is the product of $(xy-2z)$ and an element of $\mathbf Z[x,y]$, and it is killed by $\Phi$ by Lemma A.1 (ii). The map $\rho$ is the composition of $\nu$ with the exchange of $y$ and $z$. Since $\rho$ fixes $x$, we have $g(x)\rho H=\rho(g(x)H)$, and (A.1) follows. $\square$

### A.2 The degree bound (B0$'$)

**Lemma A.3.** For all $r,s,t\ge0$, $\deg_x\Phi(x^ry^sz^t)\le\max(r,s,t)+\min(r,s,t)$. In particular
$$
\deg_X\Phi(X^AY^i)\le\max(A,i).\tag{A.2}
$$

**Proof.** Arrange $r\ge s\ge t$ and define the weight as $r+t$ (the total degree minus the median). Every child in the recursion has total degree smaller by 1 and has at least two components that are at least $s-1$, so its median is at least $s-1$. Hence the weight of a child does not exceed the weight of its parent. On an axis $x^r$ the degree of the output equals the weight $r$. The claim follows by induction on the total degree. $\square$

**The formal boundary mean.** As formal Laurent series at $x=\infty$ put
$$
\Delta=x(1-4x^{-2})^{1/2},\qquad\theta=\tfrac12(x+\Delta),\qquad\kappa=x/\Delta .
$$
Then $\theta+\theta^{-1}=x$ and $\kappa^2=x^2/(x^2-4)$. With an independent variable $w$ define
$$
\mathsf Y=\kappa(w+w^{-1}),\qquad\mathsf Z=\kappa(\theta w+\theta^{-1}w^{-1}),\qquad
\mathcal M(x^ry^sz^t)=\mathrm{CT}_w\bigl(x^r\,\mathsf Y^s\mathsf Z^t\bigr)
$$
and extend linearly ($\mathrm{CT}_w$ is the coefficient of $w^0$). The map $\mathcal M$ treats $x$ in a special way.

**Lemma A.4.** (i) $\mathcal M(x^r)=x^r$. (ii) $\mathcal M$ is invariant under the exchange of $y$ and $z$. (iii) $\mathcal M$ satisfies the two rules of Lemma A.1 with the names of the variables fixed. (iv) The largest exponent of $x$ occurring in $\mathcal M(x^ry^sz^t)$ is at most $r+\min(s,t)$. (v) $\mathcal M(X^AY^i)=\binom{2i}{i}X^{A+i}(X-4)^{-i}$.

**Proof.** (ii) The substitution $w\mapsto\theta^{-1}w^{-1}$ exchanges $\mathsf Y$ and $\mathsf Z$ and preserves constant terms. (iii) A direct computation gives $\mathsf Y^2+\mathsf Z^2-x\mathsf Y\mathsf Z=\kappa^2(4-x^2)=-x^2$, so $x^2+\mathsf Y^2+\mathsf Z^2=x\mathsf Y\mathsf Z$. Multiplying by a monomial and taking the constant term gives the first rule. The second rule is equivalent to $\mathrm{CT}_w(\mathsf Y^{s-1}\mathsf Z)=\tfrac x2\mathrm{CT}_w(\mathsf Y^s)$, which for $s=2k$ follows from $\binom{2k-1}{k}=\binom{2k-1}{k-1}=\tfrac12\binom{2k}{k}$ and $\theta+\theta^{-1}=x$ (both sides are 0 if $s$ is odd). (iv) In each term of $\mathsf Z^t$ the exponents of $w$ and of $\theta$ are equal; call this exponent $e$, so $|e|\le t$. For $w^0$ to arise after multiplying by $\mathsf Y^s$ we need $|e|\le s$. The largest exponent of $x$ in $\kappa$ is 0 and in $\theta^e$ it is $e$. (v) $\mathrm{CT}_w(\mathsf Y^{2i})=\binom{2i}{i}\kappa^{2i}$. $\square$

**Proposition A.5 (boundary comparison).** For all $A,i\ge0$, the largest exponent of $X$ occurring in
$$
\Phi(X^AY^i)-\binom{2i}{i}\frac{X^{A+i}}{(X-4)^i}
$$
is at most $i$. In other words, $\Phi(X^AY^i)$ agrees with the expansion of the second term in all coefficients of $X^{i+1}$ and higher.

**Proof.** If $A<i$, both terms have degree at most $i$ by (A.2) and Lemma A.4 (iv). Let $A\ge i$ and build the following finite tree from $x^{2A}y^{2i}$. The name of the variable $x$ is kept fixed. As long as the exponent $r$ of $x$ is at least as large as the other two exponents $s,t$, we expand by the rules of Lemma A.1. A branch is stopped when it reaches an axis ($s=t=0$) or when $r<\max(s,t)$. At a node that is expanded the exponent of $x$ is the largest, so the recursion as defined applies, and by Lemma A.4 (iii) the same tree applies to $\mathcal M$. The weights of the branches are only the integers 1 and 2.

The sum $s+t$ does not increase under the rules, so $s+t\le2i$ at every node. At a leaf on an axis, $\Phi=\mathcal M=x^r$ and the difference is 0. At any other leaf $r<\max(s,t)$, so $\max(r,s,t)+\min(r,s,t)\le s+t\le2i$ and $r+\min(s,t)\le s+t\le2i$; by Lemma A.3 and Lemma A.4 (iv) the largest exponents of $x$ in $\Phi$ and in $\mathcal M$ are both at most $2i$. Hence the difference at the root satisfies the same bound. Substituting Lemma A.4 (v) gives the claim. $\square$

**Lemma A.6.** For every $N\ge1$, $\sum_{i=0}^Na_{N,i}\binom{2i}{i}=0$.

**Proof.** We have $a_{N,i}=(-1)^i\frac{2N}{N+i}\binom{N+i}{N-i}$ and $a_{N,i}\binom{2i}{i}=2(-1)^i\binom Ni\binom{N+i-1}{N-1}$. Since $\binom{N+i-1}{N-1}$ is a polynomial of degree $N-1$ in $i$, its $N$-th finite difference vanishes. $\square$

**Theorem A.7 ((B0$'$)).** For every $N\ge1$ and $P\in\mathbf Z[X]$, $\deg_X\Phi\bigl(P(X)f_N(X,Y)\bigr)\le N$.

**Proof.** We may take $P=X^A$. Expanding $(X-4)^i$,
$$
X^Af_N=\sum_{i=0}^N\sum_{l=0}^ia_{N,i}\tbinom il(-4)^{i-l}X^{A+N-i+l}\,Y^i .
$$
Applying Proposition A.5 to each monomial, the largest exponent of $X$ in $\Phi-\mathcal M$ is at most $i\le N$. On the other hand, by Lemma A.4 (v) and Lemma A.6,
$$
\mathcal M(X^Af_N)=X^{A+N}\sum_{i=0}^Na_{N,i}\tbinom{2i}{i}=0 .
$$
Since $\Phi(X^Af_N)$ is a polynomial, its degree is at most $N$. $\square$

The fact that the error bound $i$ does not depend on the first exponent $A$ is what makes it possible to expand $(X-4)^i$ first and compare term by term.

### A.3 The coboundary and the annihilator

**Theorem A.8.** For $N\ge1$ put
$$
H_N=(-1)^{N+1}\sum_{k=0}^{2N}\tbinom{2N}{k}(-z)^{2N-k}y^k\,U_{N+k-1}(x)\in\mathbf Z[x,y,z].
$$
Then $(\rho-1)H_N=U_{N-1}(x)\,f_N(x^2,y^2)$ holds in $\mathcal S$.

**Proof.** Adjoin $t$ with $t^2-xt+1=0$ and put $\phi_+=ty-z$, $\phi_-=t^{-1}y-z$. From $F=0$,
$$
\phi_+\phi_-=-x^2,\qquad\phi_+^2+\phi_-^2=(x^2-4)y^2-2x^2 .
$$
The polynomial $p_N(v)=\sum_ia_{N,i}v^i$ satisfies $p_N\bigl((u+u^{-1})^2\bigr)=(-1)^N(u^{2N}+u^{-2N})$ (the expansion of the Dickson polynomials), so with $f_0=2$ we have $f_{N+1}=(2X-(X-4)Y)f_N-X^2f_{N-1}$. Comparing with the recurrence for the power sums of two roots,
$$
f_N(x^2,y^2)=(-1)^N\bigl(\phi_+^{2N}+\phi_-^{2N}\bigr).
$$
The map $\rho$ extends so as to fix $t$, and $\rho\phi_-=t\phi_-$, $\rho\phi_+=t^{-1}\phi_+$. Comparing the definition of $H_N$ with the binomial expansions,
$$
(t-t^{-1})H_N=(-1)^N\bigl(t^{-N}\phi_-^{2N}-t^{N}\phi_+^{2N}\bigr).
$$
Hence $(t-t^{-1})(\rho-1)H_N=(-1)^N(t^N-t^{-N})(\phi_+^{2N}+\phi_-^{2N})$, and dividing both sides by $t-t^{-1}$ gives the claim. The ring $\mathcal S$ is free over $\mathbf Z[x,y]$, adjoining $t$ is again a free extension, and $(t-t^{-1})^2=x^2-4$ is not a zero divisor; so the division is legitimate and the identity holds in $\mathcal S$. $\square$

Let $\epsilon=1$ for $N$ even and $\epsilon=0$ for $N$ odd. Then $x^\epsilon U_{N-1}(x)$ is a monic polynomial in $X$ with integer coefficients, of degree $\lfloor N/2\rfloor$. Its roots are $X=2+\zeta^k+\zeta^{-k}$ ($\zeta=e^{2\pi i/N}$, $1\le k\le\lfloor N/2\rfloor$), and they are pairwise distinct. Grouping the roots by the order $e\ge2$ of $\zeta^k$ gives
$$
x^\epsilon U_{N-1}(x)=\prod_{e\mid N,\ e\ge2}\psi_e(X)=\mathrm{ann}_N(X),
$$
in agreement with the definition in Section 3.1. In particular $\mathrm{ann}_N$ is square-free.

**Corollary A.9 (annihilator).** For every $N\ge1$ and $P\in\mathbf Z[X]$, $\Phi\bigl(P(X)\,\mathrm{ann}_N(X)\,f_N\bigr)=0$. Consequently, for every linear functional $\lambda$ on $\mathbf Z[X]$ the sequence $s(A)=\lambda\bigl(\Phi(X^Af_N)\bigr)$ satisfies $\mathrm{ann}_N(\sigma)s=0$.

**Proof.** Multiply both sides of Theorem A.8 by $x^{2A+\epsilon}$ and apply (A.1). $\square$

Theorem A.8 read over $\mathbf F_p$ is the admissibility of the rows in Section 3.3 (b).

### A.4 Path expansion and the top coefficient

**Path expansion.** On triples of exponents $(r,s,t)$ consider the following moves. When all three components are positive we use
$$
\mathsf P=(+1,-1,-1),\qquad\mathsf Q=(-1,+1,-1),\qquad\mathsf R=(-1,-1,+1),
$$
each with weight 1. When exactly one component is 0 we use the unique move that increases the zero component, with weight 2. When two components are 0 (an axis) we stop. By permutation invariance, $\Phi(x^ry^sz^t)$ equals the sum, over all paths from $(r,s,t)$ to an axis, of the product of the weights times the monomial $x^e$, where $e$ is the exponent on the axis.

For $N\ge1$, $k\ge0$, $c\ge0$ put $\mu_{N,k}(c)=[X^{N-k}]\Phi(X^cY^N)$. This is the weighted number of paths from $(2c,2N,0)$ ending at the point of an axis with exponent $2(N-k)$. Such a path has length $2c+2k$, and the number of moves $\mathsf P$ is $N$ if it ends on the first axis and $k$ if it ends on one of the other two axes. Accordingly we split
$$
\mu_{N,k}(c)=Q_{N,k}(c)+K_{N,k}(c),
$$
where $Q_{N,k}$ is the contribution of the paths ending on the first axis and $K_{N,k}$ that of the paths ending on the other two axes.

**Lemma A.10.** Let $N>2k$. (i) $Q_{N,k}(c)=\binom{2N}{N}4^{c-N+k}\binom{c+k-1}{N-1}$ for $c\ge N-k$, and $Q_{N,k}(c)=0$ for $c<N-k$. (ii) If $k\ge1$ then $(\sigma-4)^NQ_{N,k}=0$. If $k=0$ then $(\sigma-4)^NQ_{N,0}(A)=\binom{2N}{N}\delta_{A,0}$. (iii) $K_{N,0}(c)=L_N(c)$, where
$$
L_h(c)=\sum_{v\in\mathbf Z}\tbinom{2c}{c+hv}=\frac1h\sum_{\zeta^h=1}(2+\zeta+\zeta^{-1})^c .
$$

**Proof.** (i) Trace a path ending on the first axis backwards from its end point. The number of moves $\mathsf P$ remaining after any given time is at most $N$, so the first component is always at least $2(N-k)-N=N-2k>0$. Hence this family never uses the boundary where the first component is 0. Looking only at the other two components $(s,t)$: the move $\mathsf P$ decreases both by 1, the moves $\mathsf Q,\mathsf R$ preserve the sum, and when one of them is 0 the path returns inwards with weight 2. Take the origin $(0,0)$ as absorbing point, give weight $x$ to $\mathsf P$ and weight $x^{-1}$ to $\mathsf Q,\mathsf R$, and let $\mathcal P_{s,t}$ be the generating function of all paths. It satisfies $\mathcal P_{0,0}=1$ and the same two recurrences as in Lemma A.4 (iii). For each value $s+t=2h$, if $T$ denotes the matrix of the moves preserving the sum, $I-x^{-1}T$ is invertible as a formal power series in $x^{-1}$; so the solution is unique and $\mathcal P_{s,t}=\mathcal M(y^sz^t)$. Conversely, the paths contributing to the coefficient of $x^{2(N-k)}$ in $x^{2c}\mathcal M(y^{2N})$ have positive first component throughout, by the estimate above, and are paths in the sense of the definition. Expanding $\mathcal M(y^{2N})=\binom{2N}{N}(1-4x^{-2})^{-N}$ from Lemma A.4 (v) gives (i).

(ii) Let $\widetilde Q(c)$ be the same expression with $\binom{c+k-1}{N-1}$ read as a polynomial of degree $N-1$ in $c$; then $(\sigma-4)^N\widetilde Q=0$. For $k\ge1$ we have $\widetilde Q(c)=0$ for $1-k\le c\le N-k-1$, so $Q_{N,k}=\widetilde Q$. For $k=0$ only $c=0$ differs, and the claim follows from $\widetilde Q(0)=(-1)^{N-1}4^{-N}\binom{2N}{N}$.

(iii) In a path without the move $\mathsf P$ the first component decreases by 1 at each step and stays positive until the end. The second component moves on the interval $[0,2N]$, with weight 1 to the left and to the right in the interior and with weight 2 inwards at the ends. The starting point is $2N$, the end point is $0$ or $2N$, and the length is $2c$. This is the walk with steps $\pm1$ on the line folded with period $4N$, and the number of such paths equals the number of walks whose displacement is a multiple of $2N$, namely $\sum_v\binom{2c}{c+Nv}$. The second equality is the usual filter by roots of unity. $\square$

**Lemma A.11 (dual binomial identity).** For $N\ge1$,
$$
(X-4)^NY^N=\tbinom{2N}{N}X^N+\sum_{i=0}^{N-1}(-1)^{N-i}\tbinom{2N}{i}X^{i}f_{N-i}(X,Y).
$$

**Proof.** In $(u+u^{-1})^{2N}=\binom{2N}{N}+\sum_{m=1}^N\binom{2N}{N-m}(u^{2m}+u^{-2m})$ substitute $u^{2m}+u^{-2m}=(-1)^mp_m\bigl((u+u^{-1})^2\bigr)$, put $(u+u^{-1})^2=(X-4)Y/X$ and multiply by $X^N$; recall $f_m=X^mp_m((X-4)Y/X)$. $\square$

**Proposition A.12 (the top coefficient).** For $N\ge1$ and $A\ge0$,
$$
[X^N]\,\Phi(X^Af_N)=(-1)^N(\sigma-4)^NL_N(A)=\frac1N\sum_{\zeta^N=1}\beta_\zeta^A(4-\beta_\zeta)^N,\qquad\beta_\zeta=2+\zeta+\zeta^{-1}.
$$
For $A=0$ we read $\beta_\zeta^0=1$.

**Proof.** Multiply Lemma A.11 by $X^A$ and apply $\Phi$ and $[X^N]$. The left-hand side becomes $(\sigma-4)^N\mu_{N,0}(A)$. On the right-hand side the terms with $i\ge1$ vanish by Theorem A.7, the axis term gives $\binom{2N}{N}\delta_{A,0}$, and the term $i=0$ gives $(-1)^N[X^N]\Phi(X^Af_N)$. By Lemma A.10 (ii), (iii) the axis term cancels against the contribution of $Q_{N,0}$. $\square$

### A.5 The formula (H) in all depths

For $h\ge1$ define the operator $T_h$ of the reflected walk, acting on functions on the states $0,\dots,2h$, by
$$
(T_hf)(s)=f(s-1)+f(s+1)\ \ (0<s<2h),\qquad(T_hf)(0)=2f(1),\qquad(T_hf)(2h)=2f(2h-1).
$$
Let $\mathbf v_h$ be the indicator function of the two ends $\{0,2h\}$ and $\mathbf e_h$ the functional taking the value at the state $2h$. Define the operator $\Pi_h$ from functions on level $h-1$ to functions on level $h$ by $(\Pi_hf)(s)=f(s-1)$ for $1\le s\le2h-1$ and $(\Pi_hf)(0)=(\Pi_hf)(2h)=0$. The operator $T_h$ corresponds to the moves $\mathsf Q,\mathsf R$ and $\Pi_h$ to the move $\mathsf P$. Below, $[\,\cdot\,]$ is 1 if the condition holds and 0 otherwise. As formal power series put
$$
\begin{aligned}
\mathcal R_h&=(I-zT_h)^{-1},\qquad\mathcal L_h(z)=\sum_{c\ge0}L_h(c)z^{2c},\\
g_{N,k}(z)&=\mathbf e_N\mathcal R_N\Pi_N\mathcal R_{N-1}\Pi_{N-1}\cdots\Pi_{N-k+1}\mathcal R_{N-k}\mathbf v_{N-k} .
\end{aligned}
$$
We have $g_{N,0}=\mathcal L_N$ (proof of Lemma A.10 (iii)). Define $u=z+O(z^3)$ by
$$
z=\frac{u}{1+u^2},\qquad\delta=\sqrt{1-4z^2}=\frac{1-u^2}{1+u^2} .
$$
From $\sum_c\binom{2c}{c+j}z^{2c}=u^{2|j|}/\delta$ we get
$$
\mathcal L_h=\frac1\delta\cdot\frac{1+u^{2h}}{1-u^{2h}} .\tag{A.3}
$$

**Proposition A.13 (evaluation of the Green function).** For $0\le k<N$,
$$
\frac{g_{N,k}}{z^k}=\frac{1}{(1-4z^2)^k}\sum_{i=0}^k\epsilon_{N,k,i}\,\mathcal L_{N-i},\qquad
\epsilon_{N,k,i}=(-1)^{k-i}\tbinom{2N}{i}\tbinom{2N-k-i-1}{k-i}.
$$

**Proof.** Put $h_0=N-k$ and take an independent variable $\eta$. Define vectors $\mathbf m_h$ ($h\ge0$) by
$$
\mathbf m_0=0,\qquad\mathbf m_h=\mathcal R_h\bigl(\eta\,\Pi_h\mathbf m_{h-1}+[h=h_0]\,\mathbf v_h\bigr).
$$
Then $\mathbf m_h=0$ for $h<h_0$ and $\mathbf e_N\mathbf m_N=\eta^kg_{N,k}$. Define a linear functional $\mathsf L$ on polynomials in two variables $V,W$ by $\mathsf L(V^sW^{2h-s})=\mathbf m_h(s)$ and by 0 on monomials of odd degree. Note $\mathsf L(1)=0$.

The interior components of the defining equation of $\mathbf m_h$ mean that $\mathsf L$ kills the multiples of the equation of the conic
$$
VW-z(V^2+W^2)=\eta .
$$
The components at the two ends give
$$
\mathsf L\bigl(V^{2h}-2zV^{2h-1}W\bigr)=[h=h_0]\qquad(h\ge1).\tag{A.4}
$$
By the reflection symmetry, $\mathsf L$ is invariant under the exchange of $V$ and $W$.

Extend the field of coefficients, let $\gamma^2=\eta z/\delta^2$ and put
$$
V=\gamma(t+t^{-1}),\qquad W=\gamma(ut+u^{-1}t^{-1}).
$$
This satisfies the equation of the conic. Since $t$ and $t^{-1}$ are linear forms in $V,W$, the coordinate ring of the conic is identified with the ring of Laurent polynomials $\mathbf K[t,t^{-1}]$, and $\mathsf L$ can be regarded as a linear functional on it. The exchange of $V$ and $W$ corresponds to $t\mapsto u^{-1}t^{-1}$, so
$$
\mathsf L(t^{-2m})=u^{2m}\,\mathsf L(t^{2m}).\tag{A.5}
$$
Define the derivation $\mathcal D$ by $\mathcal DV=V-2zW$, $\mathcal DW=2zV-W$. It is tangent to the conic, and in terms of $t$ it is $\mathcal D=\delta\,t\,\partial_t$. From (A.4), $\mathsf L(\mathcal DV^{2h})=2h\,[h=h_0]$.

Put $q_m=\gamma^{2m}(t^{2m}+t^{-2m})$. From the Dickson expansion
$$
q_m=\sum_{h=0}^md_{m,h}\,\gamma^{2(m-h)}V^{2h},\qquad d_{m,h}=(-1)^{m-h}\tfrac{2m}{m+h}\tbinom{m+h}{m-h}
$$
and (A.5) we get, with $C_m=(1+u^{2m})/(1-u^{2m})$,
$$
\mathsf L(q_m)=\frac{C_m}{2m\delta}\,\mathsf L(\mathcal Dq_m)=\frac{h_0\,d_{m,h_0}}{m\,\delta}\,\gamma^{2(m-h_0)}C_m\quad(m\ge h_0),\qquad\mathsf L(q_m)=0\quad(m<h_0).
$$
On the other hand $V^{2N}=\binom{2N}{N}\gamma^{2N}+\sum_{m=1}^N\binom{2N}{N-m}\gamma^{2(N-m)}q_m$, and the constant term disappears because $\mathsf L(1)=0$. With $m=N-i$ we have $\frac{h_0}{m}d_{m,h_0}=(-1)^{k-i}\binom{2N-k-i-1}{k-i}$, hence
$$
\eta^kg_{N,k}=\mathsf L(V^{2N})=\frac{\gamma^{2k}}{\delta}\sum_{i=0}^k\epsilon_{N,k,i}\,C_{N-i}.
$$
Substituting $\gamma^{2k}=\eta^kz^k/\delta^{2k}$ and $C_h=\delta\mathcal L_h$ from (A.3) gives the claim. $\square$

By Vandermonde's identity,
$$
\sum_{i=0}^k\epsilon_{N,k,i}=\sum_{i=0}^k\tbinom{2N}{i}\tbinom{-(2N-2k)}{k-i}=\tbinom{2k}{k}.\tag{A.6}
$$

**Proposition A.14 (cancellation of the boundary).** Put $\mathcal K_{N,k}(z)=\sum_{c\ge0}K_{N,k}(c)z^{2c}$. If $N>2k$, then
$$
\sum_{r=0}^k\tbinom{2r}{r}\,\mathcal K_{N,k-r}=\frac{g_{N,k}}{z^k}.
$$

The series $g_{N,k}/z^k$ is the generating function of the paths counted while ignoring the boundary of the first component. In an actual path, the move $\mathsf P$ is forced with weight 2 when the first component becomes 0. The proposition says that this correction amounts to a convolution with the central binomial coefficients.

**Proof.** The proof has three steps.

*Step 1 (recurrence).* Let $\mathbf v_{h,k}(r)$ be the vector of the weighted numbers of paths that start from the states with first component $r$ and sum $2h$ of the other two components, use the move $\mathsf P$ exactly $k$ times and end on the second or third axis. Splitting according to the first step of the path,
$$
\begin{aligned}
\mathbf v_{h,0}(r)&=T_h^r\mathbf v_h,\qquad\mathbf v_{h,k}(0)=2\,\Pi_h\mathbf v_{h-1,k-1}(1),\\
\mathbf v_{h,k}(r)&=T_h\mathbf v_{h,k}(r-1)+\Pi_h\mathbf v_{h-1,k-1}(r+1)\quad(r\ge1).
\end{aligned}
$$
We have $K_{N,k}(c)=\mathbf e_N\mathbf v_{N,k}(2c)$, and by parity $\mathbf e_N\mathbf v_{N,k}(r)=0$ for odd $r$. With $\mathbf V_{h,k}=\sum_{r\ge0}\mathbf v_{h,k}(r)z^r$,
$$
\mathbf V_{h,k}=\frac1z\,\mathcal R_h\Pi_h\bigl(\mathbf V_{h-1,k-1}-\mathbf v_{h-1,k-1}(0)+z\,\mathbf v_{h-1,k-1}(1)\bigr),\qquad\mathbf e_N\mathbf V_{N,k}=\mathcal K_{N,k}.\tag{A.7}
$$

*Step 2 (reduction to polynomials independent of the level).* Let $\Theta_0=1$, $\Theta_1=T$, $\Theta_2=T^2-2$ and $\Theta_{r+1}=T\Theta_r-\Theta_{r-1}$ for $r\ge2$. For $0\le r\le h$, $\Theta_r(T_h)\mathbf v_h$ is the sum of the indicator functions of the states at distance $r$ from the two ends (with value 2 when they coincide at the centre). Therefore, if the linear map $\ell$ is defined by $\ell\Theta_r=\Theta_{r+1}$, then for every polynomial $\Theta$ of degree at most $h-1$
$$
\Pi_h\,\Theta(T_{h-1})\mathbf v_{h-1}=(\ell\Theta)(T_h)\mathbf v_h .
$$
Define polynomials $P_{r,k}(T)$ by $P_{r,0}=T^r$, $P_{0,k}=2\,\ell P_{1,k-1}$ and $P_{r,k}=TP_{r-1,k}+\ell P_{r+1,k-1}$. Then $\deg P_{r,k}\le r+2k$, and by the recurrence of Step 1, $\mathbf v_{h,k}(r)=P_{r,k}(T_h)\mathbf v_h$ whenever $h\ge r+2k$.

Define polynomials $F_k(T)$ with coefficients in $\mathbf Q[z,z^{-1}]$ and elements $r_k\in\mathbf Q[z,z^{-1}]$ by $F_0=0$, $r_0=1$ and the division with respect to $T$
$$
\pi_k(T)=\tfrac1z\,\ell F_{k-1}-\tfrac1z\,\ell P_{0,k-1}+\ell P_{1,k-1},\qquad r_k=\pi_k(1/z),\qquad\pi_k(T)=r_k+(1-zT)F_k(T).
$$
Then $\deg F_k\le2k-1$. Substituting repeatedly into (A.7) we obtain, for $h\ge2k$,
$$
\mathbf V_{h,k}=\sum_{i=0}^kr_i\,z^{-(k-i)}\,\mathcal R_h\Pi_h\mathcal R_{h-1}\cdots\Pi_{h-k+i+1}\mathcal R_{h-k+i}\mathbf v_{h-k+i}+F_k(T_h)\mathbf v_h .
$$
Applying $\mathbf e_N$, for $N\ge2k$,
$$
\mathcal K_{N,k}=\sum_{i=0}^kr_i(z)\,\frac{g_{N,k-i}}{z^{k-i}}+\varphi_k(z),\qquad\varphi_k=\mathbf e_NF_k(T_N)\mathbf v_N .\tag{A.8}
$$
For $j<2N$ the number $\mathbf e_NT_N^j\mathbf v_N$ equals $\binom{j}{j/2}$ if $j$ is even and 0 if $j$ is odd, independently of $N$. Hence $r_k$ and $\varphi_k$ are Laurent polynomials that do not depend on $N$.

*Step 3 (local stabilization).* We show $r_k=c_k$ and $\varphi_k=0$ by induction on $k$, where $c_k$ are the coefficients of $\sqrt{1-4\tau}=\sum_kc_k\tau^k$. The case $k=0$ holds by definition.

Fix $k$ and the degree of a coefficient, and let $N\to\infty$. Since $\mathcal L_{N-i}$ agrees with $1/\delta$ in the coefficients below $z^{2(N-i)}$, Proposition A.13 and (A.6) give, coefficient by coefficient,
$$
\frac{g_{N,k}}{z^k}\ \longrightarrow\ \chi_k(z)=\tbinom{2k}{k}(1-4z^2)^{-k-1/2},\qquad\sum_{k\ge0}\chi_k\tau^k=\frac{1}{\sqrt{1-4\tau-4z^2}} .
$$
On the other hand, for $c<N-k$ we have $Q_{N,k}(c)=0$, and Proposition A.5 with $x$ and $y$ exchanged ($\Phi(X^cY^N)=\Phi(X^NY^c)$) gives $K_{N,k}(c)=\binom{2c}{c}4^k\binom{c+k-1}{k}$ for $c\ge1$, and $K_{N,k}(0)=[k=0]$. Hence $\mathcal K_{N,k}$ also stabilizes coefficient by coefficient, and its limit $\kappa_k$ satisfies
$$
\sum_{k\ge0}\kappa_k\tau^k=\sum_{c\ge0}\tbinom{2c}{c}\Bigl(\frac{z^2}{1-4\tau}\Bigr)^c=\frac{\sqrt{1-4\tau}}{\sqrt{1-4\tau-4z^2}},\qquad\text{that is,}\quad\kappa_k=\sum_{i=0}^kc_i\chi_{k-i}
$$
(note $\chi_0=1/\delta$). Taking the limit in (A.8) and using the induction hypothesis gives $(r_k-c_k)/\delta+\varphi_k=0$. Since $r_k,\varphi_k$ are rational functions and $\delta=\sqrt{1-4z^2}$ is not, we conclude $r_k=c_k$ and $\varphi_k=0$.

Thus $\mathcal K_{N,k}=\sum_{i=0}^kc_i\,g_{N,k-i}/z^{k-i}$ for $N>2k$. Inverting this triangular relation with $(1-4\tau)^{-1/2}=\sum_r\binom{2r}{r}\tau^r$ gives the claim. $\square$

**Theorem A.15 (the upper-half formula (H)).** For $N\ge1$, $A\ge0$ and $0\le k<N/2$,
$$
[b_{N-k}]\,\Phi(X^Af_N)=\frac1N\tbinom{2N-k-1}{k}\sum_{\zeta^N=1,\ \zeta\ne1}\beta_\zeta^{A+k}(4-\beta_\zeta)^{N-k},\qquad\beta_\zeta=2+\zeta+\zeta^{-1}.
$$
Here $\beta_\zeta$ runs over the roots of $\mathrm{ann}_N$; a non-zero root occurs twice and the root 0 ($N$ even, $\zeta=-1$) occurs once. This is the formula of Section 3.3 (c).

**Proof.** Let $s_{N,k}(A)$ denote the left-hand side. Since $b_B=\sum_rc_rX^{B-r}$, for a polynomial $P$ of degree at most $N$ we have
$$
[b_{N-k}]P=\sum_{r=0}^k\tbinom{2r}{r}[X^{N-k+r}]P .
$$
Apply the functional on the right to both sides of Lemma A.11 multiplied by $X^A$ and with $\Phi$ applied. By Theorem A.7 the terms with $i>k$ on the right-hand side vanish, and the terms with $i\le k$ give $s_{N-i,k-i}(A+i)$. The left-hand side is $\sum_r\binom{2r}{r}(\sigma-4)^N\mu_{N,k-r}(A)$, and by Lemma A.10 the contribution of $Q_{N,0}$ cancels against the axis term $\binom{2N}{N}\binom{2k}{k}\delta_{A,0}$, while the contributions of $Q_{N,k-r}$ with $k-r\ge1$ vanish. With $J_{N,k}=\sum_{r=0}^k\binom{2r}{r}K_{N,k-r}$ we obtain
$$
s_{N,k}=(-1)^N(\sigma-4)^NJ_{N,k}+\sum_{i=1}^k(-1)^{i+1}\tbinom{2N}{i}\,\sigma^is_{N-i,k-i}.\tag{A.9}
$$
Comparing coefficients in Propositions A.13 and A.14,
$$
(\sigma-4)^kJ_{N,k}=\sum_{i=0}^k\epsilon_{N,k,i}\,\sigma^kL_{N-i}.\tag{A.10}
$$
Next we show, for $N>2k$,
$$
(4-\sigma)^ks_{N,k}=\tbinom{2N-k-1}{k}\,\sigma^ks_{N,0}\tag{A.11}
$$
by induction on $k$. Multiply (A.9) by $(4-\sigma)^k$ and substitute (A.10). For $i\ge1$ we have $N-i>2(k-i)$, so the induction hypothesis and Proposition A.12 apply, and the $i$-th term of the sum in (A.9) becomes
$$
(-1)^{N-i+1}\tbinom{2N}{i}\tbinom{2N-k-i-1}{k-i}\,\sigma^k(\sigma-4)^NL_{N-i} .
$$
This has the opposite sign to the contribution of the $i$-th term of (A.10), and the two cancel. The remaining term $i=0$ is the right-hand side of (A.11).

Finally, let $\tilde s_{N,k}(A)$ be the right-hand side of the theorem. By Proposition A.12, $\tilde s_{N,k}$ also satisfies (A.11). Both $s_{N,k}$ and $\tilde s_{N,k}$ are annihilated by $\mathrm{ann}_N(\sigma)$ (Corollary A.9, and the fact that the $\beta_\zeta$ are roots of $\mathrm{ann}_N$). The difference $\varDelta$ satisfies $\mathrm{ann}_N(\sigma)\varDelta=0$ and $(4-\sigma)^k\varDelta=0$, and the two polynomials are coprime because $\mathrm{ann}_N(4)\ne0$; hence $\varDelta=0$. $\square$

### A.6 The band determinant

**Proposition A.16.** Let $G$ be a monic divisor of $\mathrm{ann}_N$, $T=\mathrm{ann}_N/G$, $d=\deg T$, and let $\beta_1,\dots,\beta_d$ be the roots of $T$. For the matrix $B=\bigl([b_{N-j}]\,\Phi(X^mGf_N)\bigr)_{0\le m,j<d}$ we have
$$
\det B=N^{-d}\Bigl(\prod_{j=0}^{d-1}C_j\Bigr)4^{d(d-1)/2}\prod_{i=1}^dw_i\,G(\beta_i)\,(4-\beta_i)^{N-d+1}\prod_{i<l}(\beta_l-\beta_i)^2,\qquad C_j=\tbinom{2N-j-1}{j},
$$
where $w_i=2$ if $\beta_i\ne0$ and $w_i=1$ if $\beta_i=0$.

**Proof.** Since $d\le\lfloor N/2\rfloor$ we have $j\le d-1<N/2$, so Theorem A.15 applies. Taking the linear combination with the coefficients of $G$, the terms belonging to the roots of $G$ vanish and
$$
B_{m,j}=\frac{C_j}{N}\sum_{i=1}^dw_i\,G(\beta_i)\,(4-\beta_i)^N\,\beta_i^{\,m}\,\alpha_i^{\,j},\qquad\alpha_i=\frac{\beta_i}{4-\beta_i}.
$$
So $B$ is a product of two Vandermonde matrices and diagonal matrices, and the claim follows from $\alpha_l-\alpha_i=4(\beta_l-\beta_i)/\bigl((4-\beta_l)(4-\beta_i)\bigr)$. $\square$

The determinant $\det B$ is an integer, and the right-hand side expresses its value in terms of the roots. If $2N<p$ and the right-hand side is read in an algebraic closure of $\mathbf F_p$, the roots of $\mathrm{ann}_N$ are still distinct and none of $N$, $C_j$, $4$, $w_i$, $G(\beta_i)$, $4-\beta_i$, $\beta_l-\beta_i$ is 0. This is Section 3.3 (d).

### A.7 Upper bounds for the numbers of divisors

We describe the derivation of the two estimates of Section 7.3. For a positive integer $n$ and a real number $x>0$ let $D_x(n)$ be the number of divisors of $n$ not exceeding $x$. For $0<x<n$, a divisor $e\le x$ of $n$ is called a **maximal divisor** at $x$ if every divisor of $n$ that is a proper multiple of $e$ exceeds $x$; the set of these is denoted $\mathcal M_x(n)$. For an odd integer $p\ge3$ put
$$
M_x=|\mathcal M_x(p-1)|+|\mathcal M_x(p+1)|\quad(0<x<p-1),\qquad D_x=D_x(p-1)+D_x(p+1)\quad(x>0).
$$

**Proposition A.17 (computer-assisted).** Let $a=\frac{3}{50}$, $\eta=\frac{11}{125}$, $b=\frac{777}{10000}$, $\zeta=\frac{807}{10000}$. For every odd integer $p\ge3$,
$$
M_x\le14285\,x^{a}(p+1)^{\eta},\qquad D_x\le210000\,x^{b}(p+1)^{\zeta}.
$$
Primality of $p$ is not used.

Below, $\varphi_h$ is the Gaussian density with mean 0 and variance $h^2$, and $m=\frac1{200}$, $h=\frac1{800}$.

**(1) Decomposition of the maximal divisors into classes.** For $e\in\mathcal M_x(n)$ let $q$ be the least prime factor of $n/e>1$. Maximality gives $eq>x$, that is, $x/q<e\le x$. For primes $q'$ smaller than $q$ we have $v_{q'}(e)=v_{q'}(n)$, and for $q$ we have $v_q(e)<v_q(n)$. Conversely, a divisor $e$ satisfying these three conditions is maximal (every prime factor $r$ of $n/e$ satisfies $r\ge q$, so $er>x$). Hence $\mathcal M_x(n)$ is the disjoint union of the classes belonging to the primes $q$.

**(2) Majorizing the window.** Let $\kappa_0=\int_{-m}^me^{-as}\varphi_h(s)\,ds$ and
$$
G_q(u)=\kappa_0^{-1}\bigl[(e^{a\,\cdot}\,\mathbf 1_{[-\log q-m,\ m]})*\varphi_h\bigr](u).
$$
Then $G_q\ge0$, and for $-\log q\le u\le0$ the range of integration in the convolution contains $[-m,m]$, so $G_q(u)\ge e^{au}$. Hence for all $e>0$
$$
\mathbf 1_{x/q<e\le x}\le(e/x)^{-a}\,G_q(\log(e/x)).
$$

**(3) Local factors.** Writing $G_q(u)=\int\hat g_q(\omega)e^{i\omega u}d\omega$, the sum over the class of $q$ becomes the integral of a product, over the primes, of finite geometric sums. After normalizing by $n^\eta$ and taking absolute values, the integrand for the class of $q$ is at most
$$
g_q(\omega)\prod_{q'<q}F_{q'}\cdot N_q\cdot\prod_{q'>q}P_{q'} .
$$
Here $g_q\ge|\hat g_q|$ is an explicit envelope and, for the exponent $j=v_{q'}(n)$,
$$
F_{q'}=q'^{-j(a+\eta)},\qquad N_q=q^{-j\eta}\Bigl|\sum_{l=0}^{j-1}q^{l(-a+i\omega)}\Bigr|,\qquad P_{q'}=q'^{-j\eta}\Bigl|\sum_{l=0}^{j}q'^{\,l(-a+i\omega)}\Bigr| .
$$
The exchange of sum and integral is justified by the finiteness of the sums and the Gaussian decay.

The majorant used in the formalization is explicit.

$
L_q=e^{-a(\log q+m)},\qquad U=e^{am},\qquad
g_q(\omega)=\frac{e^{-h^2\omega^2/2}}{2\pi\kappa_0}
\min\left\{\frac{U-L_q}{a},\frac{U+L_q}{\sqrt{a^2+\omega^2}}\right\}.
$

**(4) Maximizing over exponents and primes.** Put $\Psi_q=\max_{j\ge0}P_q$ (so $\Psi_q\ge1$). For $q\ge512$ we have $q^{-\eta}(1+q^{-a})<1$ and hence $\Psi_q=1$. For the 97 primes $q<512$, the bound $P_q\le q^{-j\eta}/(1-q^{-a})$ reduces the maximization to finitely many exponents (at most 53). For one side $n$, the sum over the classes with $q<512$ is at most the final value $\mathsf T$ of the recurrence that processes the primes in decreasing order,
$$
\mathsf T\leftarrow\max\Bigl\{\mathsf T,\ \max_{j\ge1}\bigl[F_q\mathsf T+g_qN_q\mathsf R\bigr]\Bigr\},\qquad\mathsf R\leftarrow\Psi_q\mathsf R\qquad(\text{starting from }\mathsf T=0,\ \mathsf R=1).
$$

**(5) Coupling the two sides.** The integers $p-1$ and $p+1$ have no odd prime factor in common, and one of them has 2-adic valuation 1 while the other has 2-adic valuation at least 2. Using these two facts, the sum over the classes with $q<512$ on both sides can be covered by an envelope $J_*(\omega)$ not exceeding the sum $\mathsf T_A+\mathsf T_B$ of the one-sided bounds (because the product of the $\Psi_q$ over the two sides does not exceed the full product $\prod_q\Psi_q$). The original numerical certificate of (8) evaluates this $J_*$. Its formula and the treatment of the infinite tail of 2-adic exponents are in the analytic derivation `divisor_sources/E3_ANALYTIC_REDUCTION_JA.md` (in `archives/core-reports.zip`; written for the earlier exponents) and in the code `verify_e3_interval.py` and `verify_e3prime_interval.py` in the folder `upper-analytic/` (the latter runs the former with the current exponents). The envelope $J_{\mathrm L}$ of the next paragraph is defined completely within this note, and the formalized route (Appendix C.2) uses it. Since $J_*$ partly relaxes the coupling of the two sides, $J_{\mathrm L}\le J_*$ at every frequency (next paragraph).

In Lean, at each prime $q<512$ the exponent $j$ is clipped to $\min(j,65)$ and the exponent vectors for the two sides are treated jointly. At every odd prime one exponent is zero; at 2 one exponent is 1 and the other at least 2. The index 65 stands for the whole tail: there $P_q$ is bounded by $1$, $N_q$ by $q^{-\eta}$, and $F_q$ by its value at 65. Substitute the local bounds into the products and sums in (3), and maximize the sum of the two sides over all admissible exponent pairs. This defines the maximal-divisor envelope $J_{\mathrm L}$ in Lean (DivisorBoxes, DivisorClip and DivisorEnvelope). The treatment of the index 65 is slack added for convenience in Lean, and the increase it causes is small. The quantities that the interval computation of (8) computes for each cell (centre and radius, cutoff exponents, coefficients $g_q$, upper bounds for the local factors, the recurrence over the odd primes, the split at 2, and the grid coupling the two sides) correspond one to one to the data required by `Cell.Valid` and `Cell.MaxBound` in Lean, and Lean proves that such cells bound $J_{\mathrm L}$ from above (`Cell.Valid.bound`, `Mode.Cells.area_le`). Hence the results of (8) also bound the integral of $J_{\mathrm L}$.

**(6) Classes of large primes.** In a class with $q\ge512$ all exponents of the primes below 512 are full. Dropping the window, using $\mathbf 1_{e\le x}\le(x/e)^a$ and $P_q\le1$ for $q\ge512$, the contribution of one side is at most $x^an^\eta\cdot2^{-v_2(n)(a+\eta)}$, and that of both sides at most $x^a(p+1)^\eta\bigl(2^{-(a+\eta)}+2^{-2(a+\eta)}\bigr)$.

Altogether
$$
M_x\le K_M\,x^a(p+1)^\eta,\qquad K_M=2\int_0^\infty J_*(\omega)\,d\omega+2^{-(a+\eta)}+2^{-2(a+\eta)} .
$$

**(7) All divisors.** For $D_x$ we majorize the indicator of the half-line by $\mathbf 1_{d\le x}\le(d/x)^{-b}G_\infty(\log(d/x))$ with $G_\infty=\kappa_b^{-1}\bigl[(e^{b\,\cdot}\mathbf 1_{(-\infty,m]})*\varphi_h\bigr]$. The absolute value of its Fourier transform is
$$
g_\infty(\omega)=\frac{\kappa_b^{-1}e^{bm}}{2\pi}\cdot\frac{e^{-h^2\omega^2/2}}{\sqrt{b^2+\omega^2}} .
$$
We do not split into classes but estimate the Euler product over all divisors directly. Write the local factors with the exponents $(b,\zeta)$ by the same symbols, and let $\alpha=\Psi_2$, $\beta=P_2|_{j=1}$ and $\mathsf V=\prod_{q\ \mathrm{odd}}\Psi_q$. If $\mathsf A,\mathsf B\ge1$ are the envelopes of the odd parts of the side with 2-adic valuation 1 and of the side with 2-adic valuation at least 2, then $\mathsf A\mathsf B\le\mathsf V$ and $\alpha\ge\beta$ give
$$
\beta\mathsf A+\alpha\mathsf B\le\alpha\mathsf A\mathsf B+\beta\le\alpha\mathsf V+\beta
$$
(the first difference is $(\mathsf A-1)(\alpha\mathsf B-\beta)\ge0$). Hence
$$
D_x\le K_D\,x^b(p+1)^\zeta,\qquad K_D=2\int_0^\infty g_\infty(\omega)\bigl(\alpha(\omega)\mathsf V(\omega)+\beta(\omega)\bigr)\,d\omega .
$$
For $q\ge512$ the local factors are at most 1 because $q^{-\zeta}(1+q^{-b})<1$, and the exponents from 64 on are controlled by $2^{-64\zeta}/(1-2^{-b})<1$.

**(8) Certificates for the numerical integrals.** The integrals $K_M$ and $K_D$ were bounded from above by interval arithmetic with outward rounding. The frequency range $[0,6400]$ is divided into finitely many cells, and in each cell the local factors are bounded from above by the smaller of two quantities: the value at the midpoint plus a Lipschitz estimate, or the value at $\omega=0$. The part $\omega\ge W=6400$ is bounded using $\int_W^\infty e^{-h^2\omega^2/2}\,d\omega/\omega\le e^{-h^2W^2/2}/(h^2W^2)$. The results are as follows.

| Quantity | Number of cells | Certified upper bound | Constant used in the text |
|---|---|---|---|
| $K_M$ | 511,555 | 14284.2115 | 14285 |
| $K_D$ | 201,700 | 208849.4241 | 210000 |

These are computer-generated certificates and are inputs to Section 7 (see Sections 9 and 10).

**Connection with Section 7.3.** If $e$ is a maximal divisor of $(p\mp1)/2$ not exceeding $d$, then $2e$ is a maximal divisor of $p\mp1$ not exceeding $2d$ (a proper multiple of $2e$ not exceeding $2d$ would, after division by 2, contradict the maximality of $e$). Since $\mathcal B$ has no coordinate of order $p\pm1$, we have $2d\le(p+1)/2<p-1$, so $M_{2d}$ is defined. Hence $m\le M_{2d}\le14285\cdot2^{a}\,d^aP^\eta<15000\,d^aP^\eta$ (because $14285^{50}\cdot2^3<15000^{50}$). Moreover $\varphi(t)/t\le1$ gives $R\le D_d\le210000\,d^bP^\zeta$.

**Relaxed formal route.** Appendix C.2 gives a weaker sufficient bound on the finite-interval integral, separate from the existing computer-assisted proof of Proposition A.17. It specifies the interval certificates and what still needs certification.

### A.8 Finite checks

The formulas of this appendix were compared, in exact integer and rational arithmetic, with a program (`check_appendix_a.py`) that computes $\Phi$ from the recursion as defined, in the following ranges. The finite checks confirm signs, indices and conventions; they do not replace the general proofs.

| Object | Range | Cases |
|---|---|---|
| Lemma A.3 | each exponent 0--10 | 1,331 |
| Theorem A.7 (B0$'$) | $1\le N\le12$, $0\le A\le8$ | 108 |
| Proposition A.5 | $0\le A\le12$, $0\le i\le10$ | 143 |
| Theorem A.8 | $1\le N\le4$ (polynomial identity) | 4 |
| $\mathrm{ann}_N=\prod\psi_e$ and Corollary A.9 | $1\le N\le12$, $0\le A\le6$ | 84 |
| Lemma A.10 (the decomposition for $k=0$) | $1\le N\le12$, $0\le c\le16$ | 204 |
| Lemma A.11 | $1\le N\le12$ | 12 |
| Theorem A.15 (H) | $3\le N\le13$, $0\le A\le6$, all depths | 329 |
| Proposition A.13 | $2\le N\le9$, $0\le k<N$ | 44 |
| Proposition A.14 | $2\le N\le9$, $N>2k$ | 292 |
| Proposition A.16 | $3\le N\le12$, all choices of $G$ | 62 |

**Sources.** A.2--A.5 are a consolidated account of four research manuscripts dated 5 September 2026 (the degree bound, the annihilator, the top column, the formula in all depths). The manuscripts are kept in the sealed archive under `evidence/theory/TC/`. A.7 is based on two research manuscripts dated 1 October 2026 (the analytic derivation for maximal divisors and the half-line lemma for all divisors). The manuscripts are written in Japanese.

## Appendix B. Numerical tables

The tables of this appendix were produced mechanically from the sealed archives (`G6_LEDGER.json`, `G6_COVER.json` and `D2_EXACT_REPLAY.json` of G6, and `lane5_glue/EVIDENCE.json` of the joining report). While producing them we recomputed the compositeness witnesses of the 63 integers, the primes at the junctions and the integers between them, and the integer comparison for the upper end $\mathsf B$ (B.5).

### B.1 The 28 D2 types

$P^+(g)$ is the largest prime factor of $g$, and the threshold is the lower limit for the primes to which the type applies (it applies to primes above the threshold). For D2 the threshold is taken as $\max(2K+1,\ 200,\ P^+(g))$, following the original proof manuscript.

| Family | $D$ | $K$ | $P^+(g)$ | Threshold |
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

### B.2 The U types (152 types)

$U(q)$ is used when the odd prime $q$ does not divide $p^2-1$. It exists in both families for every prime $5\le q\le397$.

| $q$ | minus: $K$ | minus: $P^+(g)$ | plus: $K$ | plus: $P^+(g)$ |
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

### B.3 The R types (106 types)

$R(r)$ is used when $r$ is the least prime factor of the odd side $O$. A dash means that the parameter was not adopted in that family (it was treated as an omitted branch by the case distinction with congruences).

| $r$ | minus: $K$ | minus: $P^+(g)$ | plus: $K$ | plus: $P^+(g)$ |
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
| 241 | 1446 | 2887 | -- | -- |
| 251 | 1506 | 3001 | 1004 | 2003 |
| 263 | -- | -- | 1052 | 2099 |

For every type the cofactor of $g$ after removing the prime factors below 20000 is 1. The strict thresholds are taken at least $\max(2K+1,\ P^+(g))$; the largest is 3177 (for the type with $K=1588$).

### B.4 The 63 integers escaping the arithmetic cover

These are all the integers $n$ remaining in the range in the case distinction of Section 6.2 (iii). All of them satisfy $2^{n-1}\not\equiv1\pmod n$ and are therefore composite. The value $r$ indicates the corresponding omitted branch.

**Minus family (18 integers)**

1. $r=257$, 158 digits: `72089624373629871647350115101612967629939140694910802706299201501713909215299931215075995456430874338999441582843522751692613298288055770041187659052989869601`
2. $r=257$, 158 digits: `93893399998413146543302070920436433173567738145416825014396870384325563069185008650370933985679482048926212999423718462143880251106952885050571654631689751201`
3. $r=257$, 159 digits: `310563081833202362212047529340151126836652919222585019773559958000000356303295910291347569772226507722806369557130999468141874299600245103195093204685149484001`
4. $r=257$, 159 digits: `432622922170196636671076016218834011051106772593321698624345688366317978118598172621537413817390442697580967080054670534361584848399911894930186803634875196001`
5. $r=257$, 159 digits: `461849551287731471241542715918377111563290415212756317240306042316014218961587090989254179096279927309137048521165956760007300161518095468073858284178921514401`
6. $r=257$, 159 digits: `590392440182764985361259002617797894243999789077262304586520573950079581209055047284422107116092920499735631375871766251579938323479727091133836471980278114401`
7. $r=257$, 159 digits: `606351544195402419971356285325843697779105818154846551637708548530855864754245640747004221087594467016807709771577293094596905521908997190892826648303777393601`
8. $r=257$, 159 digits: `615801374787464420341901745011500671696665375225998937999544435869456228724185694273600704701866628979035914018786067031683906802112492279587276759031398584801`
9. $r=263$, 159 digits: `140792385038068890062477876632727186321299130015487683508246913515182102612925981771648450016417269273765817090216354321751734376602987344729087959350052805601`
10. $r=263$, 159 digits: `293952711360819212919889439422399093689473004686154213468889776477580477672951428683929020892240260188431194215252552052423814420688841273423469742841909177601`
11. $r=263$, 159 digits: `558423563094209881770188402135024286508329228740466408104304531336127726455196196369700757244292974703719479733709869901105990427212615554172416142200347360801`
12. $r=263$, 159 digits: `814667164116369395643505647247319198983305713938240343611943519847363450793710005888688877742450078778209704797854451233656802587422868156288044519622120492801`
13. $r=263$, 159 digits: `845995316621444424567957164776266298839098639154027727109299930082094615735886413079645964222827540010252135484689566516873355097872184627809971103926223085601`
14. $r=269$, 158 digits: `58115177031943087878456193749760564950717505801555052420252354783179563504144534101126288821188612147687682033448073356506905247908476861054340964589579860801`
15. $r=269$, 159 digits: `338168770338217113665457505750584586506590000152256117388518820799161195247444807372052010013163145996282100090691565584051123600809317169578160434500999085601`
16. $r=269$, 159 digits: `675739071252718833649652014273632399459132042587900027355721028841364593736846507922481460022401914431091135232668190481047198087016666225753370899214656572801`
17. $r=271$, 159 digits: `694640657034303033481768636847047288726561147846887183445571610068605433682402273900275916205057265904234785806590805121708631323838485213353439742883593036001`
18. $r=271$, 159 digits: `715484581803661503586475942509439976184958690809439437154040792687187759838643590427835423553279436296767832718064684043616672544987903027076826659054397972001`

**Plus family (45 integers)**

19. $r=241$, 158 digits: `17116304836723936041562086829570202392989300482594722921662395049084867377344194563402366815000737242258991547134518899485648868177705989879204003198971980799`
20. $r=241$, 158 digits: `38377742594665934786173884693384613741808712754578771423238022815324377464936285386876088421510280697456047666466353224605631166953966268722333973634854665599`
21. $r=241$, 158 digits: `38595663684178742476372485319927634956411513966189437644174511758905580029705703171682406382083977208867342082679805849531480713184049673806935844037432561599`
22. $r=241$, 158 digits: `75515687400072896132769673554614477109541795855326471228096402085816667453313124327021334801313719119457675817023373976714733759519354246054239219966193879999`
23. $r=241$, 159 digits: `123533972598273211887779337874680032989998905033258304732967805293486056753960573225041008065211613397835197497746161003169632333266580452766694441919314598399`
24. $r=241$, 159 digits: `124734879851304623919916418086756754997545292866876135464407215103104882844439228743357764890203399181705742803580010102963851260285463469412496096911808318399`
25. $r=241$, 159 digits: `128554769293230525025488513310246380813081859833287333394361281670265885110452092447955499536394814091675235967385331603699030227254525134394210147156108385599`
26. $r=241$, 159 digits: `148827681773383550447450426865355723693096081917591774748477996360855449094390190773653306772881271632847180857070476618669319960980581401668229879307265638399`
27. $r=241$, 159 digits: `153864754203400758979238951389501736856964820406904937501218851356523302108349558350353440502746598321313978058219957878737078767858285292578078097221483806399`
28. $r=241$, 159 digits: `169516025703769090992960358367175838178364539626661016841151589040596710416198220503831620869009442325675442401110067639405856202758776503321231769073503339199`
29. $r=241$, 159 digits: `199899497888238179475448696860631065511161131826283373746500370853335680594398520622162458764864756587489056312937893402206709940454546372179777134205979414399`
30. $r=241$, 159 digits: `252857174952143148529902066271475517584380411280525378667536877829796253174645188883695733993422692730380398643865483130989678866689929488893236826758536027199`
31. $r=241$, 159 digits: `312656544744856415064091767399281016089527444325026903872628440038886038336876922399598930474625440934014272143560965990478406521007644060671525580479621143999`
32. $r=241$, 159 digits: `365038432788373021772878635423680816299980552445344330640529144571765266247727958252362142488850188233569467163472919400215998178565635069408311266358191059199`
33. $r=241$, 159 digits: `397645280698683791189326276254161826345238429789139162799399177024883457157521896022674004506116014424822767488795930453781544922246838381177594404798021713599`
34. $r=241$, 159 digits: `416997483729111579652671288674873026966391186019921064700921803367564510198870388576619462883589400269103932673796684398478815443678053783048945840343812582399`
35. $r=241$, 159 digits: `442284881677086932280085720330540029950413036027186490172962018260548063389362089543235737301898658358519672118527457554379292893668635485620829260051776460799`
36. $r=241$, 159 digits: `467062086555060017447729722485840812651795991683163783609961254537600368013479737488189200354893870621152058942833030716693544276138753976259777461486366991999`
37. $r=241$, 159 digits: `503474950082675556820572007460367020995928002264459519693380042458523891840458810070499823008894500663976201360975558312004030515395581562324895629127747977599`
38. $r=241$, 159 digits: `556519343500983215806992639959555277544001506498103533343518803171755531051889096980355737289221785787910676492556131668335954804953593736743051401649064415999`
39. $r=241$, 159 digits: `575904811704588525977495453878658482147807486427505188418719023453072942907453702968834418674846521995153462371887043898470050923733807747744965746925175115199`
40. $r=241$, 159 digits: `579840475372640524408241366446318053517090229057484588706912608018373515680896757467621273708547643853630060176167290711041108122583547481737978321414412793599`
41. $r=241$, 159 digits: `584241543785173184854296503157076411596666976228605904031001132911028514331938381557693838008831814965445728521864717853730803040112481713018576664727441185599`
42. $r=241$, 159 digits: `590716532856942754306790843190330407533848570468118034245080629738685255902454345107560030711963547817343078814188079698098062990179180751906737656288934497599`
43. $r=241$, 159 digits: `686032276744481971197344810392499635617073547303580740949338249896717122247207569853473085800444180340523199093185332804750771189254560709295218356665013663999`
44. $r=241$, 159 digits: `722179939741438686055597306790459013493653809855536376288020137943212690848546721658240997781891861833285743839303946350514088802046611498874086711003560399999`
45. $r=241$, 159 digits: `737482780168427685983234094332826242284054978582316600524586758813729589003302032097511648429016261263525581329482481722520340139060918081023686098056885286399`
46. $r=241$, 159 digits: `738570462347061920098730793779356483691670287170558440504614742723619964080458263794544602118645959316825159580351106272567757881611332092640625110987271908799`
47. $r=241$, 159 digits: `791295492820548796516573910810689940834409253115458353794642427819273890108827223736411090109841501340176583704192256613941625104700979733620390820712648142399`
48. $r=241$, 159 digits: `822332205389630967145403140198358183191560414275279546474084900420193498756167228329238674159652909363454042837526858227698391101099650681791867626626933487999`
49. $r=241$, 159 digits: `834367474748206367691030481986309149060174170185029958600780643272460113567815643998754681957415346086182874739235240913546680895818047567834420712858967497599`
50. $r=241$, 159 digits: `847413187496590428628496525172174153187681781914899845313372511639092538974432229275189820438598610690826563009405119454344264529206385864125813396426080031999`
51. $r=241$, 159 digits: `856887551947574513868503739785107707098663568844096914513805127045627945443794566780872632844469423523219112343532157244652264574662197772615162210807345676799`
52. $r=257$, 157 digits: `1583463815606134953020547651299648680623486851251996385577994772006844336410368303189114632572338650966728501320218773073853599341410167838595515029132619199`
53. $r=257$, 159 digits: `134174187787790630768128043642059722099980970713709373187649224351500961591148035594272037011163292328728030990089683005715028484402627483275686749748267137599`
54. $r=257$, 159 digits: `155314176829105764038983502411553665523552216113886253857135796373831021508118498947424586099291081752515472773479117674764042152031848987684177540787347231999`
55. $r=257$, 159 digits: `243087924005705944838119845200300431990605134263338022293139334050286053830177753330510249056210913486700998167046977170120219444640464784480212339468009079999`
56. $r=257$, 159 digits: `300934439982561960834497597184473626438109410021394672734972310482798313623671658749865309302843425068267743372668051247743158961154311846316317596171009291199`
57. $r=257$, 159 digits: `353842683787081727259155467347237877239849840868974949923877591716635120309164398194598247642390772759073251330972471142977938031559118341197408900121688387199`
58. $r=257$, 159 digits: `475632628262222420681586730015971362123923849888341964883835993609571236329643169002989814751887967352376880901722238523000158722096909978299121613035657041599`
59. $r=257$, 159 digits: `490409000393131177991239514806480473902454705777407073957330735191406409221410605756964154216214682733446937895056043530919137451883216844566836767464479300799`
60. $r=257$, 159 digits: `842523359195960539182131087529932689433438826201673191769685256810695726590331080241766540419937356981323420401409849724868208884888374703747268520464396214399`
61. $r=269$, 159 digits: `266194690395174036933713643939706118489700752382451073048137548294098038559024856991260868903564046379511435156657382934264952247481768886744934880020413843199`
62. $r=269$, 159 digits: `366769194277014036147316046775925552840871240171860018944865616174731395936048965216214402500584939239061996301504083577664559134149281239566590040085582580799`
63. $r=269$, 159 digits: `722623238031843112246545531367902224438219983239852099421395192486512285944122407898194339501357371059499389604694750055867226869748165428788703204134948207999`

### B.5 The junctions of the ranges

The upper end is $\mathsf B=\lfloor10^{39736891/250000}\rfloor$, an integer with 159 digits:

`886265818994291383647488819418189718713858141289675870190478814404508747017386798492700269369508396897246101525549727346484231962526615084341554616213022267763`

We verified in integers that $\mathsf B^{250000}<10^{39736891}<(\mathsf B+1)^{250000}$.

| Junction | Preceding prime | Next prime | Integers in between |
|---|---|---|---|
| lower / middle | $L-117$ | $L+39$ | 155, all composite |
| middle / upper | $\mathsf B-74$ | $\mathsf B+40$ | 113, all composite |

The primality proofs of the four primes and the compositeness witness of each integer in between are contained in the sealed archive. While producing this table we recomputed, with a different library (GMP), that the four numbers pass a probabilistic primality test and that none of the integers in between does.

## Appendix C. Independent Lean proofs in the upper range

### C.1 The main component, characteristic condition and mass bounds

Here $p$ is a prime with $p\ge5\cdot10^{158}$. The theorem `large_component` in LargeCore constructs the main component containing the points with a primitive coordinate and the parabolic points. The connection of primitive split coordinates uses a Stepanov-type point count. The Chen module derives Chen's divisibility from Martin's orbit-sum argument. The theorem `tang23_complete` in OrderThreshold supplies uniqueness of the main component, closure of its complement and divisibility by $4p$. In Independent.lean, `stable_from_primitive` obtains a point in the regular first-coordinate fibre from `Transport.exists_trace_fiber` and derives sign stability. Section 7.1 gives the short derivation of the lower bound.

`tang22_large` supplies the order bound, and `MainComponent.characteristic_large` proves $24m_od_o<p$. Proposition32, FullMass and TangBridge independently derive the estimates corresponding to formula (4) of Tang's Proposition 3.2 under this characteristic condition and connect them to (A) in Section 7.2. The citations identify earlier results; those results are not unproved hypotheses of this route. The independent replay in Lean 4.24.0 kernel-checked all 2,667 declarations in 147 Stage1 modules.

### C.2 The relaxed integral bound and finite certificates

Set $A=\int_0^{6400}J_{\mathrm L}(\omega)\,d\omega$. The theorem `relaxed_upper` in Budget.lean shows that $A\le7193$ implies connectivity in the upper range, without moving the prime threshold. The count for both sides uses $2(A+1/20)+2\le143881/10$. After substituting $m\le M_{2d}$ the factor $2^{3/50}$ still gives $(143881/10)\,2^{3/50}\le15000$. This route also bounds $R$ directly. It does not recover the earlier coefficient $14285$ from the relaxed hypothesis.

The theorem `five_intervals` takes five upper bounds $6790,5,61,279,9$ for integrals of the same $J_{\mathrm L}$ on adjacent intervals, and uses additivity and $6790+5+61+279+9=7144<7193$. The breakpoints of the stored table, in decimal notation, are $0,0.3,0.5,5,1233.8,6400$. A Lean certificate must specify and share the exact endpoints, cover each interval by cells, certify pointwise bounds by outward enclosures, and sum the bounds times cell widths. Rounding the stored aggregate entries to integers does not by itself certify these hypotheses. The stored interval computation of Appendix A.7 (8) uses these five intervals. Its upper bounds for the intervals (6789.56, 4.44, 60.33, 278.10 and 8.82, in order) are sums of cell quantities that bound $J_{\mathrm L}$ from above, so the five hypotheses hold in the computer-assisted sense. To certify them in Lean, the data of the 511,555 cells must be exported and the comparison in each cell (involving exp, cos, square roots and erf) must be checked.

The reduction is Lean-checked. The upper bounds for all five integrals are available in the computer-assisted sense from the stored interval computation. Their certification in Lean and the construction of `Signed` from 756 signed integer equalities for 156 middle-range types remain unfinished. The main theorem of this paper remains computer-assisted; we do not claim an unconditional Lean formalization for all primes.
