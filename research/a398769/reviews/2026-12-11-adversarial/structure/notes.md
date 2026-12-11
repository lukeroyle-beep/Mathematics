# A398769 | Two independent approaches

Research note, 11 December 2026

The first result limits how much of a long candidate can be covered by short repeating patterns. It applies to the full digit alphabet and gives no numerical cutoff. The second result reduces the entire two-five branch to a weak explicit radical inequality on two special families of triples. The reduction and finite computations are unconditional. The inequality itself is unproved.

## Definitions and elementary restrictions

Let $N$ have decimal length $L$, digit sum $S$, digit product $P$ and digit counts $c_j$. A counterexample would be a positive odd $N$ with no 1 and $PS\mid N$. Zero is impossible because $0$ cannot divide a positive number. Every digit is odd and $S$ is odd, so the possible digits are $3,5,7,9$ and $L$ is odd.

If $5^h$ divides $N$, the last $h$ odd digits are forced, provided $h\le L$. Given the suffix $u$ modulo $10^j$ with $5^j\mid u$, the next digit $d$ must satisfy $u/5^j+2^j d\equiv0\pmod5$. Exactly one of $1,3,5,7,9$ does. For $h=1,\ldots,9$ the forced suffixes are

$$
5,\ 75,\ 375,\ 9375,\ 59375,\ 359375,\ 3359375,\ 93359375,\ 193359375.
$$

Thus $c_5\le8$. In particular

$$
D=3^{c_3+2c_9}7^{c_7}\mid N,\qquad D\ge3^{L-8}.
$$

The arguments below use only the indicated necessary conditions. Neither requires the digit-sum test after these reductions.

## 1. How much repetition can a hypothetical witness contain?

**Theorem.** Fix $k\ge1$. In a sequence of counterexamples with $L\to\infty$, take at most $k$ pairwise disjoint digit intervals of lengths $m_j$. Suppose each has a positive period $t_j\le m_j$ and put $T=\sum_j t_j$. A period means that two digits in the interval agree whenever their positions differ by $t_j$. There is no requirement that $t_j$ divide $m_j$. Then

$$
\sum_j m_j\ \le\ L-\log_{10}D+(k+1)T+o(L).
$$

In particular, if every period is $o(L)$, these intervals together can occupy at most $(1-\log_{10}3+o(1))L$ positions. The limiting fraction is at most 52.288%. The number of intervals must be bounded independently of length.

**Auxiliary estimate.** Let a nonzero multiple of $D$ be represented by a fixed number of signed blocks

$$
Z=\sum_{\nu=1}^s x_\nu,\quad 10^{a_\nu}\mid x_\nu,\quad
0<|x_\nu|<10^{a_\nu+w_\nu},\quad
a_{\nu+1}\ge a_\nu+w_\nu.
$$

The offsets $a_\nu$ are nonnegative integers, the widths $w_\nu$ are positive integers, and the largest endpoint is $O(L)$. Then $W=\sum_\nu w_\nu\ge\log_{10}D-o(L)$.

To prove this, suppose $W\le\log_{10}D-\varepsilon L$ infinitely often for some fixed $\varepsilon>0$. Pass to a subsequence on which every gap is bounded or tends to infinity. Merge blocks separated by bounded gaps. This costs $O(1)$ total extra width. A merged block still has absolute value less than ten to the power of its upper endpoint, since the sum of the absolute bounds $10^{a_\nu+w_\nu}-10^{a_\nu}$ telescopes or decreases across gaps. The highest nonzero block dominates the sum of all lower blocks, so the merged block is nonzero. If only one block remains, coprimality of $D$ with 10 gives $D\mid x_1/10^{a_1}$, already a contradiction.

For $s\ge2$, use the rational $p$-adic Subspace Theorem [1, 2]. At the ordinary absolute value and at 2 and 5 use the coordinate forms. At 3 and 7 use $X_1+\cdots+X_s,X_2,\ldots,X_s$. Each set of forms is linearly independent. Normalise $|p|_p=p^{-1}$. Their product of absolute values satisfies

$$
\prod_{v\in\{\infty,2,3,5,7\}}\prod_{\nu=1}^s
|\ell_{\nu,v}(x)|_v
\le \frac{\prod_\nu |x_\nu|10^{-a_\nu}}{D}
<10^{W-\log_{10}D}
\le 10^{-\varepsilon L+O(1)}.
$$

Here $W$ includes the bounded merging cost. The sup norm is at most $10^{CL}$ for a fixed $C>0$, so the last bound is at most $\|x\|^{-\varepsilon/(2C)}$ for sufficiently large $L$. If a primitive vector is required, dividing by the common divisor $g$ cannot increase the left side, since $\prod_v|g|_v\ge1$ over these places, and can only increase the right side.

Consequently one fixed proper rational linear subspace contains infinitely many vectors. This forces a fixed nonzero linear relation among the coordinates. The absolute ratio $|x_{\nu+1}/x_\nu|$ tends to infinity across every remaining gap, so the highest term with nonzero coefficient eventually exceeds the sum of the absolute values of all the others. This contradiction proves the auxiliary estimate.

**Applying the estimate.** Number the digits from position zero on the right. For an interval starting at $b_j$, regard $N$ as a polynomial in 10 and expand

$$
Z=N\prod_j(10^{t_j}-1)
$$

before performing any carries. Every signed coefficient has absolute value at most $9\cdot2^k$. The coefficient at position $q$ vanishes whenever $b_j+T\le q<b_j+m_j$. In the expansion, pair the subsets of shifts that differ by inclusion of $t_j$. Their source digits both belong to interval $j$, differ in position by $t_j$ and have opposite signs.

The remaining coefficients lie in at most $k+1$ intervals within $[0,L+T)$. Their total width is at most

$$
L+T-\sum_j\max(0,m_j-T)
\le L-\sum_jm_j+(k+1)T.
$$

Each interval with lower endpoint $a$ and width $w$ contributes an integer divisible by $10^a$ of absolute value less than $2^k10^{a+w}$. Increase the widths by a bounded number of digits to accommodate this factor. For precision, first merge any intervals separated by fewer than $k+1$ positions, then enlarge each resulting width by $k+1$. Discard contributions that are zero. This yields disjoint signed blocks and adds only $O_k(1)$ width. Their sum is a nonzero multiple of $D$, and $L+T\le2L$. The auxiliary estimate proves the theorem.

**Interpretation.** Boundedly many runs or a bounded concatenation of motifs with sublinear periods can give only finitely many counterexamples. The result also constrains an isolated periodic interior even when the rest of the word is arbitrary. For a fixed digit $d$ in $\{3,7,9\}$, let $M$ be the total length of at most $k$ disjoint runs of that digit. Since $D\ge3^{L-8}(d/3)^M$, the asymptotic upper bound for $M/L$ is

$$
\frac{1-\log_{10}3}{1+\log_{10}(d/3)}.
$$

The bounds rounded upwards are 52.288% for 3, 38.223% for 7 and 35.399% for 9. These are bounds on runs, not on the total frequency of a digit spread across an unbounded number of runs. The proof does not locate the last possible exception. Bugeaud's digital sparsity theorem [3] is a useful precedent. Applying it directly to $N$ would fail because every digit of $N$ is nonzero. The argument above works with separated signed blocks in a multiple of $N$.

## 2. The two-five branch as a test of a radical inequality

In the alphabet $\{5,7\}$ a counterexample must have exactly two fives. With no fives, $N=7(10^L-1)/9$ has exactly one factor 7 at odd lengths because 10 has order 6 modulo 7, whereas $PS$ requires at least two. If there is a five it must be the units digit. A single five with any sevens leaves remainder $-2$ modulo 7. The number 5 itself fails $25\mid N$. Three or more fives would force the forbidden suffix 375.

For a second five at position $i$ with $1\le i<L$, write

$$
F=9N=7\cdot10^L-18\cdot10^i-25.
$$

We need $7^{L-2}\mid F$. The following implication uses only this divisibility for $L\ge3$, even if $L$ is even.

**Proposition.** Such a pair would give positive coprime integers $a+b=c$ with

$$
c>10^{155}\operatorname{rad}(abc)^{3/2},
$$

where the radical multiplies the distinct prime divisors once each. In particular the pair would disprove Baker's explicit conjecture [4, 5]. This implication does not rely on that conjecture being true.

**Proof.** Use the nearer end of the word to choose a sum.

| Position | Unreduced sum |
|---|---|
| $i\le L/2$ | $F+(18\cdot10^i+25)=7\cdot10^L$ |
| $i>L/2$ | $F+25=10^i(7\cdot10^{L-i}-18)$ |

Divide by the greatest common divisor of the summands. In the first case this is at most $175=7\cdot25$. The second summand is odd and has at most two factors of 5, as is immediate for $i\ge3$ and follows from 205 and 1825 for $i=1,2$. The right side has at most one factor of 7. In the second case the common divisor is at most 25. In either case $c>10^{L-2}$. Also $c$ is even and greater than 2, so the primitive triple has radical greater than 2.

Write $R=\operatorname{rad}(abc)$. The chosen sum ensures that the nonconstant residual factor besides $F$ and powers of 10 is at most $21\cdot10^{L/2}$. In the second case the additional factor 25 introduces only the prime 5. Since $7^{L-2}\mid F$,

$$
\operatorname{rad}(F)\le \frac{7F}{7^{L-2}}
< 7^4\,10^L/7^L.
$$

Consequently

$$
R\le70\cdot21\cdot10^{L/2}\operatorname{rad}(F)
<10^{7+(131/200)L}.
$$

This uses $70\cdot21\cdot7^4<10^7$ and $7^{200}>10^{169}$. If $c\le10^{155}R^{3/2}$, then

$$
L-2 < 155+\tfrac32(7+131L/200),
\qquad 7L<67000.
$$

Thus $L<10000$. The finite check below excludes the entire remaining interval, proving the proposition.

**Why Baker would suffice.** Put $\omega$ equal to the number of distinct primes dividing $R$. Baker's Conjecture 4 would give

$$
c<\tfrac65 R\frac{(\ln R)^\omega}{\omega!}
\le\tfrac65 R^{5/4}4^\omega
\le\tfrac65 4^{256}R^{3/2}
<10^{155}R^{3/2}.
$$

The first comparison uses one term of the exponential series for $R^{1/4}$. Every prime $p\ge256$ absorbs one factor 4 because $p^{1/4}\ge4$. Fewer than 256 smaller primes remain. The final numerical comparison is exact. A version of the general $abc$ conjecture with an unspecified or much larger constant does not establish this particular inequality.

**Finite verification.** Run the accompanying Python file radical.py. It tests every $3\le L\le9999$ and $1\le i<L$ without using any archive or digit-sum restriction. An indexed residue lookup and a direct enumeration independently select the same 464 pairs modulo $7^{\min(6,L-2)}$ out of 49,985,000. Exact division of the full integers and modular exponentiation agree for all retained pairs. None survives modulo $7^{L-2}$. This is a reproducible finite computation, with no formal proof assistant involved.

## References

1. Hans Peter Schlickewei, [Die p-adische Verallgemeinerung des Satzes von Thue-Siegel-Roth-Schmidt](https://doi.org/10.1515/crll.1976.288.86), Journal für die reine und angewandte Mathematik 288 (1976), 86–105.
2. Jan-Hendrik Evertse, [The p-adic Subspace Theorem](https://pub.math.leidenuniv.nl/~evertsejh/dio2011-padicsubspace.pdf), lecture notes (2011), Theorem 1.1, with the number of forms at each place equal to the dimension.
3. Yann Bugeaud, [On the digital representation of integers with bounded prime factors](https://ir.library.osaka-u.ac.jp/repo/ouka/all/68354/ojm55_02_315.pdf), Osaka Journal of Mathematics 55 (2018), 315–324, Theorem 1.1.
4. Alan Baker, [Experiments on the abc-conjecture](https://publi.math.unideb.hu/paper/972/download/10_5486_PMD_2004_3348.pdf), Publicationes Mathematicae Debrecen 65 (2004), 253–260, Conjecture 4, page 257.
5. Shanta Laishram and Tarlok Nath Shorey, [Baker's explicit abc-conjecture and applications](https://www.impan.pl/shop/en/publication/transaction/download/product/82793), Acta Arithmetica 155 (2012), 419–430, Conjecture 1.2.
