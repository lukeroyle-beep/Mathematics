# A uniform subpower bound from interpolation

**Proposed theorem for review.** At any fixed positive exponent ε, one can give a computable constant times \(X^\varepsilon\) as a bound on the number of surviving pairs in the two cases below. This claim assumes K is at least the computable threshold below, bounded by a constant depending on ε times \(1+\log X\). This counts pairs without locating the last survivor. It supplies no effective last length and no contradiction for an individual survivor.

* For \(0\le i,j\le X\), fix an arbitrary target \(T\) and require \(10^i+10^j\equiv T\pmod{3^K}\). The bound is uniform in \(T\), including targets from a fixed background of other nines.
* In the two-five branch, take \(5\le L\le X\), \(0\le i<L\), \(i\equiv3\pmod6\), \(L\) odd. Require \(7^K\mid 7\cdot10^L-18\cdot10^i-25\). The same subpower conclusion holds for the varying necessary precision \(K=L-2\) after accounting for the short initial segment.

These are upper bounds on the number of pairs, not bounds on the largest coordinate. The argument is a local determinant method. The constants below are deliberately conservative. A direct elementary three-point proof is preferable for a modest numerical threshold.

## Shared form and explicit recipe

Let \(p=3, B=10\) or \(p=7, B=10^6\). Write \(\ell=\log_p B\) for the **p-adic** logarithm and \(\beta=v_p(\ell)=v_p(B-1)\), respectively 2 or 1. Write \(H\) for the greatest integer with \(p^H\le X\), where \(X\ge1\) is an integer. In either problem, restrict to a group of points such that subtracting any reference point gives coordinate differences \((h,k)\) satisfying
\[
 u(B^h-1)+(B^k-1)\equiv0\pmod{p^K}.
\]
The same \(u\) works for the whole group once the reference is chosen. For \(p=3\), it is \(10^{i_0-j_0}\), of valuation zero. For \(p=7\), split by \(L\bmod6\), use coordinates \(((L-r)/6,(i-3)/6)\), \(r\) the chosen residue, and take \(u=-7\cdot10^{L_0-i_0}/18\), of valuation one. In both cases \(v_p(1+u)=0\) and all absolute coordinate differences are at most \(X\). If \(K>\beta+H\) there is at most one point per first coordinate by the lifting formula \(v_p(B^k-1)=\beta+v_p(k)\) for nonzero \(k\).

For integer \(m\ge1\) take the monomials \(x^a y^b\) of total degree at most \(m\). Put
\[
 N=(m+1)(m+2)/2,\quad E=N(N-1)/2,\quad
 A=\sum(a+b)=m(m+1)(m+2)/3.
\]
Let \(D\) be the smallest nonnegative integer satisfying \(p^{DE}>N! X^A\). Constants \(C\ge0\) and \(M\ge2\) that depend only on \(m,p\) are constructed below. Provided
\[
 K\ge\beta+\max\{DE,\ C+1+(M-1)H\},
\]
there are at most \((M-1)p^D\) points per group. Since \(p^D\le p(N!)^{1/E}X^{A/E}\) and \(A/E=8/[3(m+3)]\), arbitrarily small positive powers follow by taking \(m\) large enough. For the varying precision in the second case, count all possible points with \(L<K_{\min}+2\) trivially by \((K_{\min}+2)^2\), with \(K_{\min}\) the displayed threshold. For larger lengths the three groups contribute at most \(3(M-1)7^D\). The initial term is \(O_m((1+\log X)^2)\).

## The analytic curve and a uniform coefficient bound

Use the series
\[
 g_u(z)=\log(1-u(\exp z-1)),\qquad
 f_u(x)=g_u(\ell x)/\ell .
\]
Here \(g_u\) is first viewed as a formal series over characteristic zero. On the p-adic integer disc the substitution converges, and the power and logarithm series are inverses on the indicated principal units. From the shared congruence, \(k\equiv f_u(h)\pmod{p^{K-\beta}}\). Indeed the ratio of the two principal units is one modulo \(p^K\) and its logarithm has valuation at least \(K\).

For \(u\ne0,-1\), \(g_u(z)\) is transcendental over the rational function field in \(z\). Otherwise its derivative would be algebraic by differentiating its minimal polynomial in characteristic zero. But
\[
 \exp z=\frac{(1+u)g'_u(z)}{u(g'_u(z)-1)}.
\]
This is impossible since a relation among finitely many distinct \(\exp(jz)\) with polynomial coefficients is trivial. To isolate any nonzero coefficient, apply the product over the other indices \(j\) of \((d/dz-j)\) raised to a power larger than the respective polynomial degree. This annihilates those terms and acts invertibly on the remaining polynomial times its exponential. This proof applies over any characteristic-zero extension.

Form the infinite-by-\(N\) matrix of polynomials in the indeterminate \(U\)
\[
 B_{r,(a,b)}(U)=r![z^r]z^a g_U(z)^b,\qquad r\ge0.
\]
They have integer coefficients. For \(g_U\) itself the coefficient multiplied by \(r!\) is a sum of \(-U^q(q-1)!\) times the number of partitions of an \(r\)-element set into \(q\) nonempty blocks, by expansion of the logarithm. Products preserve this integrality by the multinomial formula.

Enumerate rows up to \(r_0\), increasing \(r_0\) until the greatest common divisor over \(\mathbf Q[U]\) of the \(N\)-row minors is nonzero and has no factors except \(U\) and \(1+U\), up to constants. This terminates. A first nonzero minor exists by transcendence at, for instance, \(U=1\). Each root of that minor other than zero and minus one is excluded by another finite minor, by transcendence at the root. A polynomial Bézout identity after clearing denominators therefore expresses \(J U^q(1+U)^w\), for \(J\) a nonzero integer, as a sum of the chosen minors times integer polynomials. Consequently at the actual \(u\) some minor has valuation at most \(v_p(J)+qv_p(u)\).

The actual coefficient matrix of \(x^a f_u(x)^b\) is obtained by scaling rows by \(\ell^r/r!\) and columns by \(\ell^{-a-b}\). Thus a corresponding minor has valuation at most
\[
 C=v_p(J)+qv_p(u)+\beta N r_0.
\]
Its entries are p-adic integers. Indeed the nonzero coefficients of \(f_u\) have valuation at least \(\beta(r-1)-v_p(r!)\ge0\) for \(r\ge1\), and products remain integral. By the adjugate identity, for any vector of integer polynomial coefficients with at least one p-adic unit, some coefficient of its substituted series through degree \(r_0\) has valuation at most \(C\). Also each degree-\(r\) entry of the actual matrix has valuation at least \(\beta(r-m)-v_p(r!)\ge r/2-\beta m\). Choose \(M=\max\{2,r_0+1,2(C+\beta m+1)\}\). Every coefficient of degree at least \(M\) is then zero modulo \(p^{C+1}\).

## Why each residue class contains fewer than M points

Group first coordinates by residue modulo \(p^D\) and select the reference point within a nonempty class. All differences \(h\) are multiples of \(p^D\). In any determinant of \(N\) rows of monomial values at \((h,k)\), replace \(k\) by \(f_u(h)\) modulo \(p^{DE}\). The substituted determinant vanishes modulo \(p^{DE}\). To see this, expand each column as a convergent series in \(h\) with integral coefficients. Repeated powers give zero determinants and distinct powers sum to at least \(0+1+\dots+(N-1)=E\). The original integer determinant has absolute value at most \(N! X^A<p^{DE}\), hence vanishes exactly.

There is therefore a nonzero polynomial \(P\) of degree at most \(m\), with primitive integer coefficients, vanishing on the entire class of difference points. This follows from rank over the rationals, including the case with fewer than \(N\) points. Put \(F(x)=P(x,f_u(x))\). As above, some coefficient through degree \(r_0\) has valuation at most \(C\), and all those from degree \(M\) onward have valuation greater than \(C\).

Suppose there were \(M\) such points at distinct first coordinates \(h_j\). Every \(F(h_j)\) vanishes modulo \(p^{K-\beta}\). Truncate \(F\) to a polynomial long enough to preserve these values modulo \(p^{K-\beta}\), retaining at least the first \(M\) coefficients. Divide by the monic polynomial \(\prod_j(x-h_j)\). Its remainder agrees with the first \(M\) terms of \(F\) modulo \(p^{C+1}\), since all higher coefficients are multiples of that power and monic division is integral. However, Lagrange interpolation on these nodes shows every remainder coefficient has valuation at least \(K-\beta-(M-1)H\ge C+1\), since each difference of distinct integer nodes has valuation at most \(H\). This contradicts the coefficient of valuation at most \(C\).

Thus at most \(M-1\) points occur per class. This completes the count. The first unsupported step towards exclusion would be to infer that an arbitrarily small positive exponent forces a zero count. It does not, even when the implied constants can all be computed.

## Strengthening to a polylogarithmic count

The preceding recipe permits control of the constants as the degree grows. This part is also a proposed proof. The uniform bound becomes
\[
 O\!\left((1+\log X)^{10}\log(2+\log X)\right)
\]
when \(K\) meets the threshold below, of order at most \((1+\log X)^{11}\log(2+\log X)\). In the two-five case the count bound also holds for the original varying precision \(L-2\).

### How many Taylor rows suffice

We can take \(r_0=6m^3\) for the greatest-common-divisor calculation. Work over any algebraically closed field of characteristic zero, fix \(u\ne0,-1\), and let \(P(x,y)\) be irreducible of positive total degree \(d\). If it is independent of \(y\), its order after substitution is at most \(d\). Otherwise define
\[
 Q(x,y,z)=(1+u-uz)P_x-uzP_y.
\]
This is nonzero since \(u\ne0,-1\). Its total degree in \((x,y)\) is less than \(d\), so it is coprime to \(P\) in the polynomial ring. Since \(P\) depends on \(y\), Gauss's lemma gives a nonzero resultant \(V(x,z)=\operatorname{Res}_y(P,Q)\). From the Sylvester determinant it has degree at most \(2d^2\) in \(x\), at most \(d\) in \(z\), and is a polynomial combination of \(P,Q\). This also covers \(Q\) constant in \(y\).

The series \(V(x,\exp x)\) is nonzero by exponential independence. It satisfies the monic constant-coefficient differential equation given by
\[
 \prod_{j=0}^d (d/dx-j)^{2d^2+1}.
\]
Its order of vanishing is therefore below \((d+1)(2d^2+1)\), since that many zero initial derivatives would force all further derivatives to vanish. Along \((x,g_u(x),\exp x)\), \(Q\) is \((1+u-u\exp x)\) times the derivative of \(P(x,g_u(x))\). The polynomial combination for \(V\) thus gives
\[
 \operatorname{ord}_0 P(x,g_u(x))\le (d+1)(2d^2+1)\le6d^3.
\]
Orders add on multiplication, so the order for any nonzero polynomial of degree at most \(m\) is at most \(6m^3\). This proves that the minors through row \(r_0\) cannot vanish together at any \(u\ne0,-1\).

### Controlling the integer denominator

Set \(Z=Nr_0\), \(W=N!(2r_0 m)^Z\). Each of the chosen minors in \(U\) has degree at most \(Z\) and sum of absolute coefficient values at most \(W\). Indeed the sum of absolute coefficients of \(r![z^r]g_U(z)\) is at most \(\sum_{q=1}^r q^r\le (2r_0)^r\) for \(1\le r\le r_0\) by the surjection formula. The multinomial expansion for the \(b\) factors of \(g_U\) and the factor \(z^a\) bounds each entry by \((2r_0m)^{r_0}\) in this norm, including \(b=0\) directly. Expanding the determinant gives \(W\).

The monic greatest common divisor \(U^q(1+U)^w\) can be expressed as a rational polynomial combination of these minors with every multiplier of degree at most \(Z\). Choose a nonzero first minor and reduce the other multipliers modulo it, absorbing the quotients into the first multiplier. Comparing degrees shows that the first multiplier also has degree at most \(Z\). A constant first minor makes this immediate.

This gives a rational linear system with at most \(2Z+1\) rows by comparing coefficients, integer right side and integer entries bounded in absolute value by \(W\). Choose independent columns spanning the column space and a nonsingular row restriction. Cramer's rule gives the required common denominator satisfying
\[
 1\le |J|\le (2Z+1)!\, W^{2Z+1}.
\]
The large number of columns incurs no extra factor. Since \(q\le Z\), one may use the completely explicit upper bound
\[
 C=\left\lceil\log_2((2Z+1)!\,W^{2Z+1})\right\rceil +(1+\beta)Z
\]
in the previous threshold and in the definition of \(M\). Here the logarithm is the real base-two logarithm. Thus \(C,M=O(m^{10}\log(2m))\).

### Choosing the degree

Take \(m=\max(1,\lceil\log_2 X\rceil)\). The estimate for \(p^D\) makes it bounded independently of \(X\), since \((N!)^{1/E}\le N^{2/(N-1)}\) and \(X^{8/[3(m+3)]}\le 2^{8/3}\). The count follows, and \(DE=O(m^4)\) while the rest of the threshold is \(O(m^{11}\log(2m))\).

For the two-five case at precision \(L-2\), count all lengths above or equal to \(K_{\min}(X)+2\) by this recipe. For sufficiently large \(X\), the remaining lengths are at most \(\sqrt X\), since the threshold is bounded by a fixed polynomial in \(1+\log X\). Apply the same decomposition recursively to \(\lfloor\sqrt X\rfloor\). The logarithm at least halves at each such step, so the sum of the count bounds is bounded by a geometric series times the displayed count. The finite initial range can be bounded trivially. All constants are effective. For example, an explicit initial threshold can be found by bounding the displayed factorials by \(n^n\) and comparing the resulting fixed polynomial in \(m\) with \(2^{(m-1)/2}\) beyond the point where the ratio of the exponential to the polynomial is increasing.

This counts the much larger set selected by the local equations alone, so an additional digit-sum restriction can only decrease the count. This argument remains consistent with isolated survivors at arbitrarily large scales. It gives no effective cutoff for such survivors.
