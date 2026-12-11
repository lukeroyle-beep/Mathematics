# An effective count for up to four decimal runs

A run is a maximal block of equal digits. Assume \(n\) is a positive odd integer with no digit 1, nonzero digit product \(P\), digit sum \(S\), and \(PS\mid n\).

**Claim for review.** Fewer than \(10^{48}\) such integers have at most four runs. This covers arbitrary allowed mixtures of digits within this run limit. The bound is deliberately generous. It bounds the count, not the largest length or the number of runs of an arbitrary solution. Only \(P\mid n\) is used.

The two ingredients are the interval theorem used in the two-five proof and a determinant argument that repeatedly forces two run boundaries to have a fixed distance. The only additional external input controls cancellation in a two-term sum.

## 1. Digit support and a large prime power

The digits belong to \(\{3,5,7,9\}\), since an even digit would make the product even. There are at most eight fives. Indeed divisibility by successive powers \(5^k\) forces the unique possible suffixes of length \(k=1,\ldots,8\) to be
\[
5,\quad75,\quad375,\quad9375,\quad59375,\quad359375,\quad3359375,\quad93359375.
\]
Each step tests the four possible extensions on the left. None of the four extensions at digit nine is divisible by \(5^9\).

Let \(L\) be the length. For \(L\ge10^{10}\) at least one \(p\in\{3,7\}\) satisfies
\[
p^{v_p(9n)}\ge10^{0.20L}. \tag{1}
\]
Indeed the product of those two prime powers is at least \(3^{L-8}\) and \(3^9>10^4\).

For \(r\) runs with digits \(d_1,\ldots,d_r\) read from right to left, put \(m_0=0<m_1<\cdots<m_r=L\), where \(m_k\) is the total length through run \(k\). Then
\[
9n=\sum_{j=0}^{r} C_j10^{m_j},\qquad
C_0=-d_1,\quad C_r=d_r,\quad C_j=d_j-d_{j+1}\quad(0<j<r).
\]
Each coefficient has absolute value between one and nine. Every nonempty subsum is nonzero, since its largest power of ten exceeds the sum of the absolute contributions at all possible smaller powers with coefficients at most nine. The number of terms is \(q=r+1\), between two and five.

## 2. A finite number of length intervals

Fix the digits of the runs and one prime in (1). Put \(x_j=C_j10^{m_j}\). Its maximum norm at infinity lies between \(10^L\) and \(9\cdot10^L\). Its maximum norm at each finite prime \(v\) lies between \(1/9\) and one because of \(C_0\). The rational projective height \(H\) is the maximum ordinary absolute value divided by the common divisor, which is at most nine. Therefore
\[
L-1<\log_{10} H<L+1.
\]

For each interior index choose a bin \([a_j,b_j]\) of width 0.01 containing \(m_j/L\) from the 100 equal divisions of the unit interval. Use the exact singleton bins at zero and one for the endpoints. There are at most \(100^3\) choices. Work over the rationals at infinity, two, five and \(p\). The linear forms are the coordinates at the first three places. At \(p\), replace the zeroth coordinate by the sum of all coordinates. These are independent systems from the list in condition (1.6) of Evertse and Ferretti.

With \((u)_+=\max(0,u)\), use the following bounds of the form \(|L_j^{(v)}(x)|_v/\|x\|_v\le H^{-\beta_{jv}}\).

* At infinity, \(\beta_{j\infty}=(1-b_j-0.002)_+\), since the normalized coordinate is at most \(9\cdot10^{-(1-b_j)L}\).
* At \(v=2,5\), take \(\beta_{jv}=(a_j-0.002)_+\log_{10}v\), since the normalized coordinate is at most \(9v^{-a_j L}\).
* At \(p\), the exponent for the sum is 0.19 by (1) and the norm bound. All other exponents are zero.

For the first two lines the loss 0.002 absorbs both the factor nine and the extra one in \(\log_{10}H<L+1\), since \(0.002L>1+\log_2 9\). All normalized coordinates are at most one. Every row has minimum zero. Summing the bounds gives total exponent at least
\[
q(1-0.01-0.004)+0.19\ge q+0.12\ge 51q/50.
\]

Use J.-H. Evertse and R. G. Ferretti, [A further improvement of the Quantitative Subspace Theorem](https://annals.math.princeton.edu/wp-content/uploads/annals-v177-n2-p04-p.pdf), *Annals of Mathematics* 177 (2013), pp. 513–517, in particular Theorem 1.2 and (1.7). Reduce the exponents proportionally to sum \(51q/50\), negate them to obtain \(d_{jv}\), and put
\[
c_{jv}=(50/51)(d_{jv}-\bar d_v),\quad
Q=H^{51/50},\quad \delta=1/51,
\]
where the bar denotes the mean within a place. The weight rows sum to zero and their maxima sum to one because the maximum \(d\) at each place is zero. The twisted height (1.3) is at most \(H^{1+\sum_v\bar d_v}=H^{-1/50}=Q^{-\delta}\). The point lies outside the exceptional subspace by nonvanishing of every subsum. Also \(Q>q^{51}\). Its parameter must therefore lie in one of at most
\[
10^5\cdot 2^{2q}\cdot q^{10}\cdot51^2\ln(306q)
<3\cdot10^{19}
\]
intervals \([Q_j,Q_j^\omega)\), with \(\omega=51\ln(6q)<204\). We used \(\ln(1530)<8\) and \(\ln(30)<4\).

For each interval set \(R=(50/51)\log_{10} Q_j\), \(D=\max(10^{10},R-1)\). Then \(D\le L<204R+1<205D\). Divide \([0,205D)\) into 20,500 equal intervals of width \(D/100\). Place each \(m_j\) with \(j>0\) in one such interval. There are at most \(20500^4\) boxes. A box need only exist mathematically, since the \(Q_j\) are unknown.

## 3. A two-term valuation bound

For integers \(1\le |C|,|E|\le9\), \(1\le k\le B\), \(B\ge10^{10}\), and \(p\in\{3,7\}\), we use
\[
v_p(C10^k+E)<0.01 B. \tag{2}
\]
If the coefficient valuations differ this is immediate. Otherwise factor out their common power, of exponent at most two. Let \(\alpha=-E/C\), a rational unit at \(p\). If the bases 10 and \(\alpha\) are multiplicatively dependent then \(\alpha=\pm1\), since the prime valuations force its absolute value to be an integral power of ten and \(1/9\le|\alpha|\le9\). In this case use \(v_p(10^{2k}-1)\le2+\log_p(2k)\). This follows from \(v_3(10-1)=2\), the order six of ten modulo seven, \(v_7(10^6-1)=1\), and elementary binomial lifting.

For independent bases use Y. Bugeaud and M. Laurent, [Minoration effective de la distance p-adique entre puissances de nombres algébriques](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf), linked manuscript pp. 2–4, Corollary 1. The two bases are rational units at \(p\), the global and residue degrees are one, the positive exponents are \((k,1)\), and both logarithmic height parameters can be \(\ln10\). This gives
\[
v_p(10^k-\alpha)\le
\frac{24p(\ln10)^2}{(\ln p)^4}
\max\left(\ln\frac{k+1}{\ln10}+\ln\ln p+0.4,10\ln p,10\right)^2
<1512(\ln B+2)^2.
\]
Indeed \(1<\ln p<2\), \(2<\ln10<3\) and \(\ln B>20\). In every case the valuation including the common factor is bounded above by \(2+1512(\ln B+2)^2<0.01B\). This last comparison holds at \(10^{10}\) using \(\ln B<30\) there, and the ratio to \(B\) decreases thereafter by differentiation.

## 4. Within one box there are at most 180 words

Work inside any nonempty box, retaining the fixed prime, digit pattern and interval choices. Let \(B\) be the smallest length of a word under consideration in this box. Thus \(B\ge D\). Choose the least integer \(t\) with \(p^t\ge10^{0.20B}\). By (1) the common divisor \(p^t\) divides each signed sum.

Initially each term forms its own group. At a later stage the original terms are partitioned into \(s\) nonempty groups with all differences of exponents within each group fixed across the remaining words. Take as representative \(z_g\) the least exponent in group \(g\). The sum becomes
\[
\sum_{g=1}^s U_g10^{z_g},\qquad
U_g=\sum_{j\in g} C_j10^{m_j-z_g}.
\]
The \(U_g\) are fixed nonzero integers. Each \(z_g\) still ranges over an interval of width at most \(D/100\). If \(s=1\), all exponent differences are fixed and \(m_0=0\), so there is at most one word.

If \(s\ge2\), some group has size at most two because \(q\le5\). All fixed differences are at most \(B\) when \(B\) is taken as the smallest length in this current subcollection. Recompute \(B,t\) for the subcollection if necessary. Thus \(v_p(U_g)<0.01B\) for some \(g\), by (2) or the one-term bound.

For any \(s\) words form the square matrix whose rows are their vectors \((10^{z_1},\ldots,10^{z_s})\), subtracting from each column's exponents the column minimum. The resulting entries are integers at most \(10^{D/100}\). The adjusted coefficients are the \(U_g\) multiplied by powers of ten, preserving their valuations. Replace the column with the small coefficient valuation by the linear combination with all adjusted coefficients. This multiplies the determinant by the chosen adjusted coefficient, and every entry in the new column is divisible by \(p^t\). A nonzero original adjusted determinant would therefore have absolute value at least
\[
p^{t-0.01B}>10^{0.19B},
\]
since \(p<10\), while expansion bounds it above by \(s!10^{sD/100}\le120\cdot10^{0.05B}\). This contradiction gives determinant zero. Undoing the column scalings preserves rank. If fewer than \(s\) words were available, the rank bound is automatic.

Consequently there is a nonzero integer relation \(\sum_g A_g10^{z_g}=0\) common to the remaining words. Among nonzero terms the least value of \(v_2(A_g)+z_g\) occurs at least twice, or the sum could not vanish. Choose a tied pair. There are at most \(\binom{s}{2}\) choices, and the difference of its two exponents is fixed by the relation. Merge their two groups, keeping all within-group exponent differences fixed. This proves the induction step. The number of words in the box is at most \(\prod_{s=2}^5\binom{s}{2}=180\).

## 5. Count and limitation

There are at most \(4(1+3+9+27)=160\) patterns. Counting both prime choices and all bins, the overall number of possible words is bounded above by
\[
160(10^{10})^4+2\cdot160\cdot100^3\cdot(3\cdot10^{19})\cdot20500^4\cdot180 <10^{48}.
\]
The first term covers every length below \(10^{10}\) by freely choosing up to four positive run lengths.

For five runs the argument may reach two groups of three terms each. A uniform bound like (2) for the three-term coefficients would require a new effective estimate. Even in the proven range the enormous count does not locate one exception. The result does not extend any consecutive search interval, prove that a witness must have at least five runs, or establish priority over existing literature.
