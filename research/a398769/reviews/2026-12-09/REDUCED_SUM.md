# Reducing the complete sum at one physical nine

**9 December 2026, 08:00 UK.** We determine exactly how the three rational terms cancel as the nine moves. At any one word there is at most one approximation degree in the entire range \(k\ge\max(5,a)\) for which the reduced numerator can be smaller than its guaranteed power of three. At the canonical position of the known 727-digit example no degree \(k\ge3\) delivers such a certificate. This establishes a limitation of the proposed proof, including at a word which the original divisibility test readily excludes.

## Original condition and the rational test

Fix \(a\ge3,\ A_0=3^a,\ L=A_0-2,\ 0\le s<L\), with the nine at position \(s\) from the units digit and threes elsewhere. Put \(m=n/3,\ K=L+1+a,\ P=3^{2a-2},\ J=11s+3^{a-2}\). Here \(P\) denotes the coefficient in the approximation. The actual digit-product-times-digit-sum divisor is \(3^{K+1}\), so the inclusive original criterion is \(v_3(m)\ge K\). The preceding review established the weaker equivalence \(v_3(m)\ge3a-1\) iff \(v_3(F)\ge3a+1\), where \(F=99J\log(10)-1089\log(11/200)+50P\log(10)^2\) uses 3-adic logarithms.

For \(k\ge3\) take the preceding joint integral approximants \(\alpha=x/y=B_{20}/A,\ \beta=z/w=(B_{11}-2B_{20})/A\) in lowest terms. The coefficient \(A=[t^k]f(t)\) belongs to \(f=(t-2)^k(t-11)^k(t-20)^k=\sum c_i t^i\). Write \(S_k=6k+2-\lfloor\log_3(3k+1)\rfloor-v_3(A)\) for the common lower precision bound on both logarithm errors, and \(T_k=\min(3a+1,S_k+2)\). Both denominators are units at three and \(1\le S_k\le6k\).

Use the **entire reduced rational**
\[
 W_k=99J\alpha-1089\beta+50P\alpha^2=N_k/D_k,\qquad D_k>0,\ \gcd(N_k,D_k)=1.
\]
Since \(v_3(W_k-F)\ge S_k+2\), a relaxed survivor would require \(3^{T_k}\mid N_k\). A positive \(N_k<3^{T_k}\) would exclude the candidate. All terms refer to the same \(a,s\). [Reviewed joint integrals, including the original reduction](https://github.com/lukeroyle-beep/Mathematics/blob/0422809b83cf435221cc69fc4ddca1ed359df9cd/research/a398769/reviews/2026-12-08-evening/SINGLE_INDEX.md)

## Exact denominator, including ties at 2, 5 and 11

Take \(H=\operatorname{lcm}(y,w),\ X=H\alpha,\ Z=H\beta\); the triple \((H,X,Z)\) is primitive. At fixed \(a,k\) write \(W_k=(C+Bs)/H^2\), with
\[
 C=50PX^2+99\,3^{a-2}XH-1089ZH,\qquad B=1089XH .
\]
Divide \(H^2,C,B\) by their common gcd to give \(h,c,b\). Let \(g\) be the full part of \(h\) supported on primes dividing \(b\); put \(u=h/g\). This is computable as \(g=\gcd(h,b^{\operatorname{bitlength}(h)})\) by modular powering. For each \(p\mid g\), \(p\nmid c\), so the whole \(p\)-part survives for every \(s\). As \(\gcd(b,u)=1\), let \(r=-c/b\bmod u\), taking \(r=0\) for \(u=1\). The exact answer is
\[
 D_k(s)=g\frac{u}{\gcd(u,s-r)}.
\]
Thus \(g\) is the sharp unrestricted minimum and it occurs exactly at \(s\equiv r\bmod u\). A physical canonical position must be substituted into this formula. Independent selections of \(s\) at different primes do not test the word. More generally \(D_k(s)\mid g e\) for \(e\mid u\) iff \(s\equiv r\bmod u/e\). This treats all cancellation levels including those where the position term first enters. For the synthetic pair \((9/7,-108/49)\) at \(a=3\), \(g=1,u=7,r=0\): \(W(0)=9477\) is integral and \(W(1)\) has denominator 7.

We can bound specific factors directly from the primitive. At 5 and 11 exactly one endpoint is zero modulo the prime, and \(A\equiv22^k\bmod5,\ A\equiv40^k\bmod11\). Since \({\rm lcm}(1,\ldots,2k)\) clears \(B_{11},B_{20}\), each of the 5- and 11-parts of either denominator is at most \(2k\). At 2 the unique term of minimal order in \(A\) takes the \(t\)-term from every factor with root 20 and the constants from all the other factors. It has order \(k\); any other choice increases the order. In the primitive from 2 to 20 put \(t=2v\). After extracting \(2^k\) the polynomial is \((v-1)^k(2v-11)^k(v-10)^k\) and the endpoints are 1 and 10. In negative powers the factor \(10^{k-i}\) divides the coefficient of \(v^i\); the rational part clears with the same least common multiple. Hence \(v_2(y)\le R=\lfloor\log_2(2k)\rfloor\). Removing the 2-, 5- and 11-parts from \(y\) costs at most \((2k)^3\); the 3-part is one.

There is an infinite class with an exact surviving 2-factor. Suppose \(k=2^R-2^b,\ 0\le b<R,\ k\ge3\). In the rational part \(B_{11}\), only exponent \(i-k=2^R\) can have denominator order \(R\) at 2. The endpoint difference \(11^{2^R}-2^{2^R}\) is odd. Modulo 2, \(f=t^{2k}(t+1)^k\), so the required coefficient is \(\binom{k}{2^b}\), odd by expansion into the binary factors of \((1+t)^k\bmod2\). Negative endpoint powers cancel in the coefficients as above. Thus \(v_2(B_{11})=-R\), whereas \(v_2(B_{20})\ge k-R\). We obtain \(v_2(w)=k+R\). The other summands in \(W_k\) have orders at least \(-R\) and \(1-2R\). The unique lowest term gives **\(v_2(D_k)=k+R\)** for every exponent and physical position at these degrees.

For a prime \(k<p\le2k,\ p>11\), only \(i-k=p\) can contribute to the residue after multiplying the two primitives by \(p\). Fermat's identity at the endpoints gives residues \(-18c_{k+p}\) for \(pB_{20}\) and \(27c_{k+p}\) for \(p(B_{11}-2B_{20})\). Whenever \(c_{k+p}\ne0\bmod p\), both reduced denominators have order \(d=1+v_p(A)\), and the quadratic term uniquely forces \(p^{2d}\mid D_k\). These prime powers multiply. Their total size has no uniform lower estimate sufficient to settle the remaining degrees.

## At most one small numerator in the high-degree range

Here \(\ell=\ln10\) is real, \(q=15/47\), and \(W_\infty=99J\ell-1089\ln(11/200)+50P\ell^2\). The preceding real estimates give \(|\alpha-\ell|\le3q^k,\ |\beta-\ln(11/200)|\le9q^k\). In particular \(\alpha>2\) for \(k\ge3\), \(\alpha>11/5\) for \(k\ge5\), using \(\ln10>9/4\), and \(\beta<0\). Thus \(W_k>200P\), improving to \(W_k>242P\) at \(k\ge5\). If \(a\ge3k\), already \(200P\ge200\cdot3^{6k-2}>3^{6k+2}\ge3^{T_k}\). The completely reduced numerator cannot meet the size test at any such degree.

We need strict separation at the same word. Let \(U_k\) be the real integral of \(f(t)t^{-k-1}\) from 2 to 11, and \(V_k\) the signed part from 11 to 20. The first is positive. On \([4,6]\) the absolute cubic divided by \(t\) is at least 35, so \(U_k>35^k/3\). On \([11,20]\) it is at most \(81/4<21\) by \((t-2)/t<1\) and \((t-11)(20-t)\le81/4\). Hence \(|V_k|<(3/5)21^k\), since \(\ln(20/11)<3/5\). Thus \(\epsilon_k=V_k/U_k\) has absolute value below \(1/6\) for \(k\ge5\), and \(\alpha<\ell\). Subtracting the two real forms gives
\[
 W_\infty-W_k=\frac{U_k}{A_k}\left[(99J+50P(\ell+\alpha))(1+\epsilon_k)+1089(1+2\epsilon_k)\right] .
\]
The positive bracket increases by a factor of at most 2 in one degree: the first contribution has factor at most \(\frac{2\ell}{\ell+2}\frac75<2\), the second at most 2. Meanwhile \(U_{k+1}\le90 U_k,\ A_{k+1}\ge282 A_k\) by the real integrand bound and the positive cubic coefficient formula in the preceding source. The positive error strictly decreases, so all these \(W_k\) are distinct and increasing. The previous real estimates, \(J/P<4,\ P\ge81,\ \ell<3\), give
\[
 0<W_\infty-W_k<2210Pq^k\quad (k\ge5).
\]

Suppose two degrees \(5\le i<j\) gave \(0<N_i<3^{T_i},\ 0<N_j<3^{T_j}\). Then \(D_t<3^{T_t}/(242P)\) at both degrees. The nonzero integer \(D_iD_j(W_j-W_i)\) is divisible by \(3^{\min(T_i,T_j)}\), since both approximate the *same* 3-adic \(F\) at the stated precisions. Consequently
\[
 W_j-W_i>\frac{242^2P^2}{3^{\max(T_i,T_j)}}\ge242^2\,3^{a-5}.
\]
But if \(i\ge a\), the entire remaining real interval has width below \(2210Pq^i\le2210\cdot27(45/47)\,3^{a-5}<242^2\,3^{a-5}\). This proves the assertion. All possible size certificates at a fixed word lie at degrees \(a/3<k<\max(5,a)\), apart from **at most one** degree in the whole upper range. This bound counts degrees, not words. It supplies no particular successful degree.

## The canonical 727-digit word defeats this size test at every degree

At \(a=6,\ s=516\), a small numerator requires \(D_k<3^{19}/(50P)\), hence \(D_k\le393\). For \(3\le k\le31\) the exact primitive formula above gives \(g>393\) at all 29 degrees, for every position at this exponent. The retained integer list uses exact coefficient arithmetic. For \(k\ge32\) the monotonicity argument brackets the full tail at the canonical position in the interval with endpoints \(W_{32}\) and \(W_{32}+3500Pq^{32}\). Exact rational comparison puts that closed interval strictly between
\[
 \frac{1408434461}{83}\quad\text{and}\quad\frac{6261594170}{369}.
\]
The endpoints have determinant one, so every intervening reduced fraction has denominator at least \(83+369=452\) (expand its numerator-denominator vector in this unimodular basis). This excludes every remaining degree in one step. The finite degree checks certify part of this statement; the interval controls the infinite tail.

The 727 actual decimal digits give \(v_3(m)=8<K=734\). The original-word control and the all-degree size obstruction are compatible: signed divisibility can reject a word even when every rational numerator is too large for rejection by size. The example falsifies a universal prescription that every excluded canonical word must have some successful degree. The larger-exponent single-nine problem and the two full family milestones remain open. The score is one of five.

## Successor from the original digits

Rather than require every exceptional word to admit a small rational numerator, test the signed residual itself across the **actual** canonical positions. The earlier preliminary-position recurrence implies \(s_{a+1}-s_a=j\,3^{a-2}\), where \(-9<j<27,\ j\equiv-1\bmod9\); hence \(j\in\{-1,8,17,26\}\). The next preliminary congruence selects the physical child. Put \(Y=10^{3^{a-2}}\) and \(R_a=900m_a=Y^9+1800\,10^{s_a}-100\). Direct subtraction gives the exact transition
\[
 R_{a+1}=Y^j R_a+G_j(Y),\qquad G_j(Y)=Y^{27}+(100-Y^9)Y^j-100 .
\]
For \(j=-1\) the identity can be multiplied by the 3-adic unit \(Y\). In fact this transition forces a signed condition on the predecessor. Write \(t=Y-1\). Repeated cubing of \(1+9\) gives \(v_3(t)=a\) and \(t/3^a\equiv1\bmod3\). In the expansion of \(G_j(1+t)\), the linear coefficient is \(9(2+11j)\), of order \(d=4\) for \(j=-1,8,26\) and \(d=5\) for \(j=17\). The quadratic coefficient \(315-9j+99\binom{j}{2}\) is divisible by 9. All later coefficients are integral, also for \(j=-1\) by the convergent geometric series. For \(a\ge4\) the linear term alone has lowest order \(a+d\). If the child has \(v_3(R_{a+1})>a+d\), its parent must have \(v_3(m_a)=a+d-2\), and the normalized parent unit \(m_a/3^{a+d-2}\bmod3\) must be \(+1,-1,-1,+1\) for \(j=-1,8,17,26\), respectively. Here \(900/9=100\equiv1\bmod3\) and \(Y^j\equiv1\bmod3\).

More precisely, for a child reaching \(v_3(R_{a+1})\ge2a+2\) the same expansion and \(Y^{-j}\equiv1\bmod 3^a\) force
\[
 R_a\equiv-9(2+11j)(Y-1)\pmod{3^{2a+2}}.
\]
This is an exact necessary restriction on the same parent and the selected physical child. The actual transition from \(a=5,s=57\) to \(a=6,s=516\) uses \(j=17\). Both summands have order 10, but their units are 1 and 7 modulo 9, so the sum still has order 10. This reproduces \(v_3(m_6)=8\) from the adjacent words. A different parent can in principle have the required opposite unit.

The next assignment is to use the physical lift selector together with this higher signed remainder. For a tie define the exact error \(E_a=(R_a+Y^{-j}G_j(Y))/3^{a+d}\); then \(v_3(R_{a+1})=a+d+v_3(E_a)\). Prove a bound on this residual strictly below \(K_{a+1}+2-a-d\), or identify an actual or compatible state that breaks the proposed bound. Control of adjacent deep events alone leaves an isolated exponent open. The all-length bound on the signed error is the missing implication. [Canonical position recurrence](https://github.com/lukeroyle-beep/Mathematics/blob/fe7e85c82a811549d5c3247679fc6a3e185f0545/research/a398769/reviews/2026-12-07/PURE_POWER.md)
