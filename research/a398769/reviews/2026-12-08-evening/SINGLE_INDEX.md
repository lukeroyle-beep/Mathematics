# How small can the integer for one candidate be?

Scheduled evening review, 8 December 2026. The morning's assignment was to construct a nonzero integer at one physical candidate and compare its real size with the power of three it must contain. The construction below works at a single index. For this family of approximations the guaranteed precision is insufficient for a contradiction by size for every sufficiently large exponent. The four named base degrees fail this size comparison even after full fraction reduction.

## From the actual digits to the relaxed necessary test

Put \(A_0=3^a,\ a\ge3,\ L=A_0-2\). The single nine is at \(0\le s<L\) from the units digit. Put \(m=n/3,\ K=L+1+a,\ P=3^{2a-2},\ J=11s+A_0/9\). Here \(P\) denotes a coefficient of the logarithmic form. The original digit product times the digit sum is \(3^{K+1}\), so passing means \(v_3(m)\ge K\), inclusively. At this same position, \(A_0/9\le J\le A_0/9+11(A_0-3)\) and \(J\equiv A_0/9\bmod 11\).

The morning reduction gives \(v_3(m)\ge3a-1\) exactly when \(v_3(F)\ge3a+1\), where \(F=99J\ell-1089h+50P\ell^2,\ \ell=\log(10),\ h=\log(11/200)\) use the 3-adic logarithm. This is a necessary precision for the original problem. We use the same \(a,s,J\) in every term. The earlier proof and one-log integral estimates used below are in [the reviewed morning source](https://github.com/lukeroyle-beep/Mathematics/blob/1f683de9bde0c5e5119bc119d7c0475b3dbffc2d/research/a398769/reviews/2026-12-08/CANDIDATE_GAPS.md).

## Rational approximations to both logarithms

For integer \(k\ge3\), let \(f(t)=(t-2)^k(t-11)^k(t-20)^k=\sum c_i t^i,\ A=c_k\). The primitive of \(f(t)t^{-k-1}\) gives a common rational part in the real and 3-adic formulas
\[
 I_r=A\log(r/2)-B_r,\qquad r=11,20.
\]
In the real formula \(\log=\ln\) and \(I_r\) is the integral from 2 to \(r\). In the 3-adic formula the primitive is evaluated in the disk of 2. For \(i\ne k\) the contribution to \(-B_r\) is \(c_i(r^{i-k}-2^{i-k})/(i-k)\). If \(i<k\), each coefficient contribution uses at least \(k-i\) constant factors from \((t-r)^k\), and separately from \((t-2)^k\). Thus \({\rm lcm}(1,\ldots,2k)B_r\) is integral. The sign at index \(k\) is positive, and \(A=[t^k](t^3+33t^2+282t+440)^k\). Taking all linear terms bounds \(A\) below by \(282^k\); evaluation at 4 bounds it above by \(540^k\).

Reduce \(x/y=B_{20}/A,\ z/w=(B_{11}-2B_{20})/A\) individually, with positive denominators. On the real interval \([2,20]\) the absolute value of the cubic divided by \(t\) is at most \(9(22-2\sqrt{40})<90\), by maximizing \((t-2)(20-t)/t\) and using \(|t-11|\le9\). Consequently \(|I_r|\le\ln(r/2)90^k\). With \(q=15/47\), this gives \(|x/y-\ln10|\le3q^k,\ |z/w-\ln(11/200)|\le9q^k\), hence \(x/y>1,\ z/w<0\).

For the 3-adic evaluation substitute \(t=2+9u\). The factor \(9^{3k+1}2^{-k-1}\) multiplies the integral from zero to 1 or 2 of \([u(u-1)(u-2)]^k(1+9u/2)^{-k-1}\). Term \(j\ge0\) of the binomial expansion supplies \(9^j\). Its integration denominators are at most \(3k+j+1\le(3k+1)3^j\), so the integrated terms converge 3-adically and \(v_3(I_r)\ge6k+2-\lfloor\log_3(3k+1)\rfloor\). In all bounds \(\log_3\) means the ordinary real base-three logarithm. Each normalized logarithm error has valuation at least
\[
 S=6k+2-\lfloor\log_3(3k+1)\rfloor-v_3(A).
\]
Here \(1\le S\le6k\). Indeed \(540^4<3^{23}\) gives \(v_3(A)<23k/4\), and \(\log_3(3k+1)<k/4+2\) follows at 3 and 4 directly and from its derivative for \(k\ge4\). Both rational approximants are therefore 3-adically integral and \(3\nmid yw\).

## A nonzero integer and its necessary height

Set \(W=99Jx/y-1089z/w+50P(x/y)^2>50P\). Let \(B\) be the least common multiple of the three rational term denominators after separately reducing them. It is prime to 3 and \(E=BW\) is a positive integer. At a relaxed survivor \(v_3(E)\ge T=\min(3a+1,S+2)\): replacing the logarithms changes the form by an element of \(3^{S+2}\mathbf Z_3\). When \(S+2\ge3a+1\), the modular test on \(E\) is equivalent to the relaxed test on \(F\).

Since \(P\) is a power of 3, the quadratic term alone requires \(B\ge y^2/50\). Thus \(E>Py^2\). The two bounds \(T-(2a-2)\le a+3,\ S+4-2a\), combined with weights \(2/3,1/3\), give \(T-(2a-2)\le S/3+10/3\). A contradiction by \(0<E<3^T\) would require \(y<3^{S/6+5/3}\).

## A lower bound on the reduced denominator

Use the morning's one-log forms \(A'_j\ell-B'_j\), with \(d_j={\rm lcm}(1,\ldots,j)\). Recall \(A'_j\le18^j,\ d_j\le4^j,\ d_jB'_j\in\mathbf Z\), \(0<A'_j\ln10-B'_j\le3\cdot5^j\), and the ratios \(B'_j/A'_j\) strictly increase. The 3-adic form has valuation at least \(4j+2-\lfloor\log_3(2j+1)\rfloor\). Put \(n_0=\lfloor S/4\rfloor\). At least one of \(V_j=d_j(A'_jx-B'_jy)\), \(j=n_0,n_0+1\), is nonzero by strict increase (the degree-zero form has \(A'_0=1,B'_0=0,d_0=1\)). Each is divisible by \(3^{4n_0-\lfloor\log_3(2n_0+3)\rfloor}\) whenever the exponent is positive. Both have absolute value at most \(3y(20^{n_0+1}+72^{n_0+1}q^k)\). Comparison yields
\[
 y\ \ge\ \frac{3^{4n_0}}{3(2n_0+3)(20^{n_0+1}+72^{n_0+1}q^k)}.
\]

For \(k\ge4096,\ \log_3(3k+1)<k/20\) by its value and derivative there. Thus \(S>k/5,\ k/20-1<n_0\le3k/2\). Put \(G=81/3^{2/3}\). Then \(G/20>19/10\) and \((G/72)^{n_0}(47/15)^k>(6/5)^k\), since \(G/72>15/28\) and \((15/28)^3(47/15)^2>(6/5)^2\). Also \(S\le4n_0+3\) implies \(3^{S/6+5/3}<12\cdot3^{2n_0/3}\). Substituting these inequalities into the denominator bound, it suffices that \(36(2n_0+3)[20(10/19)^{n_0}+72(5/6)^k]<1\). The left side is at most \(4032(3k+3)2^{-k/40}\) since \((19/10)^2>2,\ (6/5)^4>2\). The latter bound decreases for \(k\ge4096\) and is below one at 4096. We obtain \(y>3^{S/6+5/3}\).

Consequently termwise clearing gives \(E>3^T\) for **every \(k\ge4096,\ a\ge3\)**. Also for **every \(a\ge12288\) and every \(k\ge3\)**: for \(3\le k\le4095\), \(T\le6k+2\le24572<2a-2\) and \(E>P\). This excludes a uniform size argument using the guaranteed termwise precision. Particular candidates can still be rejected by modular evaluation; stronger divisibility than guaranteed could also change the comparison.

## What can cancel in the complete sum?

For \(p\mid y,\ p\notin\{2,3,5,11\}\), put \(d=v_p(y)>0,\ e=v_p(w)\). The first summand has valuation at least \(-d\), the third exactly \(-2d\), and the second exactly \(-e\) if \(e>0\), otherwise nonnegative. Unless \(e=2d\), the minimum is unique and the denominator of the complete sum retains at least \(p^{2d}\). In the balanced case put \(y=p^dy',\ w=p^{2d}w'\). For \(1\le j\le d\), cancellation of at least \(j\) powers in the scaled sum is equivalent to
\[
 50\,3^{2a-2}x^2w'\equiv1089z(y')^2\pmod{p^j}.
\]
In particular \(2zw'\) must be a quadratic residue modulo \(p\). After \(d\) powers the actual \(J\) enters the test. All primes must work at the same \(a,J\).

A readily computed lower bound uses \(g=\gcd(y,w/\gcd(w,y))\). Remove all factors of 2, 3, 5 and 11 from \(y/g\) to get \(c\). If \(e=2d\), the entire \(p^d\) divides \(g\). Every \(p\mid c\) therefore retains at least \(p^{2v_p(c)}\) in the total denominator. The independent exact calculations give \(c^6>3^{S+10}\) at \(k=3,9,27,81\). Even after reducing the complete sum its positive numerator exceeds \(3^T\) at these four degrees for every physical \(J\) and every \(a\ge3\). As a control on the exception take \(a=3,s=0,J=3\) and synthetic fractions \(9/7,-108/49\). Their full sum is 9477, integral despite the quadratic denominator 49. They test the cancellation algebra only.

## Original-digit controls, remaining implication and next assignment

At degree 3, \(A=47574408,\ S=17,\ x/y=45588411/19822670,\ z/w=-919035909/317162720\). From the original decimal words the length-25 nine at position 15 gives \(v_3(m)=6<29\) and the length-727 nine at position 516 gives \(8<734\). A formal position \(s=6171\) at \(a=3\) attains the relaxed arithmetic valuation 10 and \(v_3(E)=T=10\), with \(E=9732608058007620995319\). It lies outside the length-25 word. The arithmetic positive control 135 passes its full digit-product-times-digit-sum divisor.

The first missing implication is that full fraction reduction saves enough denominator at the *same* candidate to produce a small nonzero numerator, or that a stronger 3-adic estimate provides the required excess. The next assignment is to bound the protected part \(c\) across degrees from the primitive coefficients, then analyse balanced prime powers using the displayed congruence and 2, 5 and 11 individually. Compare the genuinely reduced numerator with its guaranteed power at the same \(a,J\). This assignment requires no larger search window. Arbitrary-position single-nine exclusion, the other words over \(\{3,9\}\), and the full \(\{5,7\}\) gate remain open. PR #36 is separate reviewed partial work. One of five milestones is earned.
