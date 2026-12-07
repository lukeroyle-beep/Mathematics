# A single nine in the middle, and bounds near rational positions

**7 December 2026, 20:00 UK.** A word made of threes with one nine in the middle fails the full digit-product-times-sum test at every odd length. More generally, for every fixed rational fraction strictly between zero and one, an explicitly bounded, widening interval of positions around that fraction is excluded at sufficiently large lengths. For lengths $3^a-2$, the fixed congruence from the morning review also gives an exact test for one further ternary digit. A uniform exclusion of the remaining isolated candidates is open.

## The physical word

Write $n$ for a word of $L$ decimal digits, all threes except for one nine situated $s$ places from the units digit, with $0\le s<L$. Put $m=n/3$, $F=9m=10^L+18\cdot10^s-1$, $v=v_3(L+2)$, $W=(L+2)/3^v$ and $K=L+1+v$. Then the digit product is $3^{L+1}$ and the digit sum is $3(L+2)$. The original divisibility test is exactly $3^K W\mid m$. In particular $v_3(F)\ge K+2$ is necessary, with equality allowed. A passing length must be odd since $n$ is odd. Also $L\equiv7\bmod9$, since $9\mid m$ and the digit sum of $m$ is $L+2$.

## What the fixed exponent can decide

First specialize to $A=3^a$, $a\ge2$, $L=A-2$. Set $x=(10^A-1)/9$, $y=1-x/11$, $z=200\cdot10^s/11$ and $J=11s+A/9$. The physical interval is $A/9\le J\le A/9+11(A-3)$, with $J\equiv A/9\bmod11$. Define

$$
R=(200/11)^{11}10^J,\qquad T=10^{A/9}y^{11}.
$$

The exact identity $100m=200\cdot10^s-11+x$ gives $z-y=100m/11$. Both $y$ and $z$ are one modulo nine. Factoring the eleventh-power difference shows that $v_3(R-T)=v_3(m)$. Thus the actual full pass in this family is equivalent to $R\equiv T\bmod 3^K$. Precision beyond $2a$ already distinguishes the two possible nonzero next digits. [Reviewed identity and quadratic expansion](https://github.com/lukeroyle-beep/Mathematics/blob/fe7e85c82a811549d5c3247679fc6a3e185f0545/research/a398769/reviews/2026-12-07/PURE_POWER.md)

Indeed $T^9=(1+9x)(1-x/11)^{99}$. After its constant term, the first nonzero coefficient is $-450/11$ at degree two. The cubic coefficient is divisible by three, and the higher coefficients are integral at three. Since $v_3(x)=a$ and $x/3^a\equiv1\bmod3$, division by $3^{2a+2}$ leaves $-50/11\equiv2\bmod3$ in $T^9-1$. The binomial expansion of the ninth power gives $v_3(T-1)=2a$ and $(T^9-1)/(9(T-1))\equiv1\bmod3$. Therefore

$$
v_3(m)>2a \quad\Longleftrightarrow\quad R\equiv1+2\cdot3^{2a}\pmod{3^{2a+1}}.
$$

Every full pass meets this criterion because $K>2a$. If $r$ is the least exponent satisfying $(200/11)^{11}10^r\equiv1\bmod3^{2a+1}$, the qualifying exponents are precisely $r+2\cdot3^{2a-2}\bmod3^{2a-1}$. This follows from $10^{3^j}\equiv1+3^{j+2}\bmod3^{j+3}$, obtained by cubing from $j=0$. For $a\ge5$, even the coarser period $3^{2a-2}$ exceeds the upper physical bound. Consequently the least representative of that coarser fixed class must itself lie in the interval and pass the mod-11 and next-digit tests. The controls at $a=2$ give both possible nonzero digits at unrestricted exponents and keep those exponents outside the physical word.

One modular power supplies a bounded example of an effective exclusion interval. At precision 32, the canonical fixed exponent is $62{,}240{,}613{,}612{,}396$, modulo $3^{30}=205{,}891{,}132{,}094{,}649$. Its defining residue is independently reproducible by verifying $200^{11}10^r\equiv11^{11}\bmod3^{32}$ once. For $16\le a\le26$, the necessary precision $2a$ is at least 32 and the maximum physical index is smaller than $r$. Thus all single-nine positions at those eleven lengths fail. This argument supplies no cutoff on larger $a$. Applying a fixed-base two-logarithm bound directly to $J=O(3^a)$ gives an upper bound of order $a^2$ for a valuation required to be exactly $2a$, leaving isolated exceptions possible. [Arithmetic certificates](controls.json)

## Exclusion near any fixed rational fraction of the length

Let $1\le p<q$, $s>0$, $d=qs-pL$, $B=|d|+p+1$ and $H(L)=\max(\log L+1,12)$, using natural logarithms. The following explicit estimate holds for every such word:

$$
v_3(F)<432\,q^3\,3^{v_3(q)}B\,H(L)^2 .
$$

Thus the full divisor fails wherever the right side is at most $K+2$. For each fixed $p/q$ the admissible upper limit on $|qs-pL|$ in this exclusion grows on the order of $L/(\log L)^2$. Both signs of the offset and both edges of the inequality are included.

**Proof.** Set $U=10^L$, $V=10^s$. The monic polynomial $G(X)=X^q-10^d(1-18X)^p$ satisfies $G(V)=10^d[U^p-(1-18V)^p]$. The bases in brackets are one modulo nine. Lifting the exponent gives $v_3(G(V))=v_3(F)+v_3(p)$. Every root $\alpha$ is a 3-adic unit, since $G$ is monic, integral at three and has unit constant term. Modulo three, $G$ reduces to $X^q-1$. In a splitting field, exactly $3^{v_3(q)}$ roots counted with multiplicity reduce to one, by factoring the reduction in characteristic three. All other roots contribute zero to $v_3(G(V))$.

Every root is multiplicatively independent of 10. Otherwise $\alpha^k=10^w$ for some nonzero integer $k$ and integer $w$. Put $t=w/k$. In extensions of the 2-adic and 5-adic valuations normalized by $v_\ell(\ell)=1$, both give $v_\ell(\alpha)=t$. The root equation forces $v_2(1-18\alpha)=v_5(1-18\alpha)$ because $qt=d+p\,v_\ell(1-18\alpha)$ at either prime. For $t<0$ the 5-adic valuation equals $t$, while at two both summands have valuation larger than $t$. For $t\ge0$ the 2-adic valuation is zero, so $qt=d$. Then $\alpha^q/10^d$ is a root of unity, and the equation forces $1-18\alpha$ to be one as well. But every complex embedding gives $|\alpha|=10^t\ge1$, hence $|1-18\alpha|\ge17$. This proves independence, including for reducible $G$.

For any contributing root, apply Bugeaud–Laurent, Corollary 2, to $10^s-\alpha$. Both bases are principal 3-adic units. Let $n_\alpha=[\mathbb Q(\alpha):\mathbb Q]$, $f$ be the local residue degree, and $D=n_\alpha/f$. Thus $1\le D\le n_\alpha\le q$. Clearing powers of ten in $G$ gives an integer polynomial with coefficient absolute sum at most $2\cdot10^{|d|}19^p$. The Mahler measure is bounded by that sum (Jensen's formula on the unit circle), is multiplicative, and is at least one for a nonzero integer polynomial. Hence $n_\alpha h(\alpha)\le\log(2\cdot10^{|d|}19^p)<4B$. Choose $\log A_1=3$ and $\log A_2=4B/D$. These dominate the respective absolute heights and $\log(3)/D$. The theorem's $b'=s/(4B)+1/(3D)$ is smaller than $L$. Its maximum of three logarithmic terms is at most $H(L)$ since $1<\log3<6/5$ and $\log\log3<1/5$. The coefficient before those terms squared is
$36D^4(\log A_1)(\log A_2)/(\log3)^4<432q^3B$. Summing over the contributing roots proves the estimate. [Bugeaud and Laurent, definitions on pp. 2–4 and Corollary 2 on p. 5](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf)

## The middle digit at every length

Here $L=2s+1$. Use $p=1,q=2,d=-1$ in the estimate. The upper bound is $10{,}368H(L)^2$. For $L\ge10^9$ this is smaller than $L$. At $10^9$, $H<24$ because $\log10<5/2$. Both $1/L$ and $(\log L+1)^2/L$ decrease on this tail. Thus all these lengths fail even the necessary power of three.

For $22\le L<10^9$, a pass requires $3^{24}\mid F$, where $F=f(10^s)$ and $f(t)=10t^2+18t-1$. On units congruent to one modulo three, $v_3(f(t)-f(u))=v_3(t-u)$ for distinct $t,u$, by factoring the difference. A direct modular certificate is

$$
10^{22{,}844{,}784{,}090}\bmod3^{24}=158{,}803{,}250{,}869,\qquad
f(158{,}803{,}250{,}869)\equiv0\bmod3^{24}.
$$

Since $v_3(10^j-1)=2+v_3(j)$ for $j>0$, the canonical exponent is $22{,}844{,}784{,}090$ and the period is $3^{22}=31{,}381{,}059{,}609$. The previous representative is negative and even the canonical exponent exceeds $10^9$. Thus no physical center in this range works. For $L<22$, oddness and $L\equiv7\bmod9$ leave only $L=7$. Its centered word is $3{,}339{,}333$, with $v_3(n/3)=2<K=10$. These intervals cover every possible length. [Independent controls](independent-controls.json)

## Where the route stops

The rational-position estimate cannot cover every physical position, even when all denominators are available. Write $\theta=(\sqrt5-1)/2$, take $L\ge1728$, and set $s=\lfloor\theta L\rfloor$. For $0<p/q<1$ the integer norm $|p^2+pq-q^2|\ge1$ and the conjugate of $\theta$ give $|q\theta-p|>1/(3q)$. Suppose the bound certifies this $s$. Since $K+2=L+3+v_3(L+2)\le2L$ here, the inequality forces $q^3\le L$, so $q^2\le L/12$. But then $|qs-pL|>L/(3q)-q\ge L/(4q)$, which makes the upper bound expression greater than $2L$. This contradiction concerns coverage of the bound. It does not assert that these positions pass the preliminary congruence.

The next review should test whether the **actual canonical position** for $L=3^a-2$ must admit a sufficiently close rational approximation. Use its fixed exponent, mod-11 condition and signed trit together. A successful bound must imply the displayed exclusion inequality at that same position or make the fixed representative impossible. If a physically admissible representative evades both arguments, identify which remaining trits of $R\equiv T\bmod3^K$ can rule it out. A larger exponent table alone would give no uniform implication.

The possible isolated pure-power exceptions, the other single-nine positions and words with both digit counts growing keep the full $\{3,9\}$ milestone open. The morning finiteness theorem gives no effective last exception. The separate $\{5,7\}$ block selection and complementary length-sum family also remain open. The reviewed PR #36 result retains its earlier partial scope. One of the five proof milestones is earned (20%).
