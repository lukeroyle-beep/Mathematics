# How many two-five pairs could reach the required power of seven?

## Statement and scope

Let \(L\ge 5\) and \(3\le i<L\) be integers. Write

\[
F(L,i)=7\cdot10^L-18\cdot10^i-25.
\]

Call a pair eligible in this note if \(7^{L-2}\mid F(L,i)\). This is only one necessary condition for the original problem. In the residual two-five problem there are fives at positions zero and \(i\), with sevens elsewhere. Then the number is \(F/9\), the digit sum is \(7L-4\), and the digit product is \(25\cdot7^{L-2}\). Full divisibility therefore requires \(225(7L-4)7^{L-2}\mid F\).

**Claim.** Across all lengths, there are fewer than \(4\cdot10^{15}\) eligible pairs. For every real \(N\ge1000\), there are at most four with \(N\le L<2N\).

These bounds allow even lengths, omit the digit-sum condition and use no inherited computation. The local result is elementary. The global count uses the published quantitative Subspace Theorem. Neither statement gives a maximum exceptional length. A single isolated pair could still refute the original conjecture if it also meets the other conditions. This is an ordinary proof for review.

## 1. Two differences give a gap principle

First,
\[
7^{L-2}>61\cdot10^{0.84L}\qquad(L\ge1000).
\]
Indeed \(7^{32}>10^{27}\), \(27/32-0.84=3/800\), and \(10^{15/4}>61\cdot49\).

No two distinct eligible pairs with the same length \(L\ge1000\) are possible. Subtraction would imply \(7^{L-2}\mid 10^{|j-i|}-1\). The order of ten modulo \(7^k\) is \(6\cdot7^{k-1}\). To see this, its order modulo seven is six, \(10^6\equiv8\pmod{49}\), and raising any \(1+u\) with \(7\mid u\) and \(u\ne0\) to the seventh power increases the valuation of the difference from one by exactly one, by the binomial expansion. Raising it to a positive power coprime to seven leaves that valuation unchanged. Thus \(|j-i|\) would be at least \(6\cdot7^{L-3}>L\).

Now take two eligible pairs \((L,i),(M,j)\) with \(1000\le L<M\) and put \(h=M-L\). Let \(r=M-0.84L\). We claim

\[
\min(i,j)<r,\qquad \min(L-i,M-j)<r. \tag{1}
\]

For the first inequality take \(H=F(M,j)-F(L,i)\). Then \(0<H<7\cdot10^M\), since \(7\cdot10^M-18\cdot10^{M-1}-25>7\cdot10^{M-1}\). The integer \(H\) is divisible by both \(7^{L-2}\) and \(10^{\min(i,j)}\), hence by their product. If \(\min(i,j)\ge r\) this product exceeds \(61\cdot10^M\), impossible.

For the second inequality take
\[
G=F(M,j)-10^hF(L,i)=18(10^{i+h}-10^j)+25(10^h-1).
\]
This is nonzero since it is five modulo ten, and \(7^{L-2}\mid G\). If \(\min(L-i,M-j)\ge r\), both \(i+h\) and \(j\) are at most \(0.84L\). Since \(h<i+h\), the triangle inequality gives \(|G|<61\cdot10^{0.84L}\), again impossible.

Colour a pair according to which of its coordinates \((i,L-i)\) is larger, choosing the first in a tie. For two of the same colour, the minimum of their two larger coordinates is at least \(L/2\). Thus (1) gives

\[
M>1.34L. \tag{2}
\]

In particular each half of the position range has at most one eligible pair per factor of 1.34 in length. Since \(1.34^3>2\), this alone gives at most six in a dyadic band. Only (2) is used for the global bound.

## 2. Sharpening the local bound to four

Write \(s(L)\) and \(w(L)\) for the smaller and larger coordinates, so \(s(L)+w(L)=L\). We may divide all lengths and coordinates in (1) by the same positive number. The inequalities below are homogeneous.

* Same colour, \(M<1.68L\). Since \(w(M)\ge M/2>r\), we have \(w(L)<r\).
* Opposite colours. Always \(s(L)<r\), because \(\min(s(L),w(M))=s(L)\). When \(M<1.34L\) also \(s(M)<r\), since \(w(L)\ge L/2>r\).

Suppose five pairs lie in a dyadic band. Divide by \(N\) so the lengths are in \([1,2)\). Four of one colour are impossible by (2). Write \(x<y<z\) for the three lengths of one colour and \(u<v\) for the other two. Then \(1.34<y<1.5\), \(u<1.5\), \(x<1.12\). In particular \(w(x)<y-0.84x\) and \(w(y)<z-0.84y\).

* If \(u<x\), we have \(x<1.34u\) so \(s(x)<x-0.84u\). Adding the bound on \(w(x)\) gives \(y>0.84(x+u)\ge1.68\), impossible.
* If \(x<u<y\), then \(s(x)<u-0.84x\) gives \(u+y>2.68x\), hence \(u>1.18\). Thus \(y<1.34u\) and \(s(y)<y-0.84u\). Adding the bound on \(w(y)\) gives \(z>0.84(y+u)>0.84\cdot2.68>2\).
* If \(y<u\), then \(s(y)<u-0.84y\) yields \(z+u>2.68y>2.68\cdot1.34>3.5\), whereas \(z+u<3.5\).

The three cases exhaust all choices, proving the local bound.

## 3. A quantitative interval theorem gives a global count

The source is J.-H. Evertse and R. G. Ferretti, [A further improvement of the Quantitative Subspace Theorem](https://annals.math.princeton.edu/wp-content/uploads/annals-v177-n2-p04-p.pdf), *Annals of Mathematics* 177 (2013), 513–590. Use pp. 513–515 for the normalization, twisted height (1.3) and conditions (1.5)–(1.6), p. 516 for Theorem 1.2 and (1.7), and p. 517 for the change of weights below Corollary 1.3. We apply Theorem 1.2 directly with its own sharper constants.

Work over the rationals in dimension three with places \(\infty,2,5,7\). At the first three places use coordinate forms \(X_1,X_2,X_3\). At seven use \(X_1,X_2,X_1+X_2+X_3\). These are independent at each place and satisfy (1.6). Use

\[
A=7\cdot10^L/25,\qquad V=18\cdot10^i/25,\qquad x=(A,-V,-1).
\]

All coordinates are integers. Thus the maximum absolute value of the coordinates is one at every finite place and \(A\) at infinity, giving height \(H=A\). We have \(L-1<\log_{10} H<L\). No nonempty subsum of the coordinates vanishes since \(A>V+1\) and the last two coordinates are negative.

Split the range of \(i/L\) into four intervals \([a,b]\) of width \(1/4\). Ties may be assigned to one interval, choosing the third at \(1/2\) to respect the colour. Each interval then has a single colour. For one such interval and \(L\ge1000\), set \(c_p=\log_{10}p\) and use the positive parts \(r_+=\max(r,0)\). The following nonnegative rows bound the normalized forms by \(|L^{(v)}_k(x)|_v/\|x\|_v\le H^{-\beta_{kv}}\).

| Place | First exponent | Second exponent | Third exponent |
|---|---:|---:|---:|
| Infinity | 0 | \((1-b-0.01)_+\) | 1 |
| 2 | \(c_2\) | \(a c_2\) | 0 |
| 5 | \(0.99c_5\) | \((a-0.01)_+ c_5\) | 0 |
| 7 | 0 | 0 | 0.84 |

At infinity \(V/A=(18/7)10^{i-L}\le 10^{1-(1-b)L}\), and also \(V/A<1\). At two the absolute values of the first two coordinates are \(2^{-L},2^{-(i+1)}\). At five they are \(5^{-(L-2)},5^{-(i-2)}\). In particular \(L-2\ge0.99L\) and \(i-2\ge(a-0.01)L\), with \(i\ge3\) handling zero exponents. At seven the third form is \(F/25\) and Section 1 gives its absolute value below \(H^{-0.84}\). All remaining bounds follow from integrality or the maximum norm.

The sum of the twelve exponents is at least
\[
1+(1-b-0.01)+(1+a-0.02)(c_2+c_5)+0.84=3.56.
\]
Reduce all exponents proportionally to obtain rows \(\beta'\) of total sum \(3.5\). Put \(d_{kv}=-\beta'_{kv}\), let \(\bar d_v\) denote a row mean, and choose
\[
c_{kv}=\tfrac67(d_{kv}-\bar d_v),\qquad
\delta=1/7,\qquad Q=H^{7/6}.
\]
The weights are fixed throughout each interval. Each row of weights sums to zero, and the corresponding exponents satisfy \(\max_k d_{kv}=0\). Consequently \(\sum_v\max_k c_{kv}=-(6/7)\sum_v\bar d_v=1\), verifying (1.5). Directly from (1.3),
\[
H_Q(x)\le \prod_{v}\|x\|_v\, H^{\sum_v\bar d_v}
=H^{1-7/6}=Q^{-1/7}.
\]
Here the means are summed over the four selected places and all other local norms are one.

The exceptional subspace \(T\) in Theorem 1.2 is proper and by (1.7) is defined by vanishing coordinate subsums. Thus \(x\notin T\), so the full small-height set at this \(Q\) is not contained in \(T\). Also \(Q>3^7\). Therefore for this interval of ratios, all the relevant \(Q\) lie in at most
\[
m=\lfloor 10^5\cdot 2^6\cdot3^{10}\cdot49\ln(126)\rfloor
 <89\,625\,989\,376\,000
\]
intervals \([Q_j,Q_j^\omega)\) with \(\omega=7\ln18<21\). The bound uses \(\ln126<4.84\). The two logarithmic inequalities follow by summing the exponential series up to terms 12 and 5 respectively at 4.84 and 3.

For one such interval put \(R=(6/7)\log_{10}Q_j\), \(D=\max(1000,R)\). Since \(H=7\cdot10^L/25\), its relevant lengths satisfy
\[
D\le L<21R+1\le21.001D<1.34^{11}D.
\]
All pairs here have the same colour, so (2) allows at most eleven pairs. Four ratio intervals and fewer than \(10^6\) pairs below length 1000 give an overall count smaller than
\[
4\cdot11\cdot89\,625\,989\,376\,000+10^6
=3\,943\,543\,533\,544\,000<4\cdot10^{15}.
\]

The existence of these intervals gives a bound on the count despite their unspecified locations. As Evertse and Ferretti explain directly below Theorem 1.2, their proof does not determine the \(Q_j\) effectively. This argument cannot authorize a terminal search or rule out one isolated solution.

## 4. What the pair inequalities cannot exclude

The following explicit control points are in one band \([N,2N)\), where \(N=1{,}000{,}100{,}000{,}000\). They all pass \(25S\cdot7^3\mid n\), and all six pairwise comparisons satisfy (1), even with 0.84 replaced by 0.846. None meets the required exponent \(L-2\).

| Length | Second position | Exact exponent of seven in the number |
|---:|---:|---:|
| 1,000,100,071,681 | 117,405,095,007 | 3 |
| 1,035,103,598,139 | 921,441,935,319 | 3 |
| 1,865,186,509,183 | 176,215,181,559 | 3 |
| 1,905,190,530,001 | 1,751,922,891,597 | 4 |

To find these controls, choose lengths near the two ends of the band. At each length, divisibility by 343 fixes one position class modulo 294. For digit sums coprime to ten, search this class over a chosen subinterval by splitting the exponent step into two parts and matching powers modulo the sum. The attached checker needs no search. It tests each listed point by concatenating the original decimal blocks modulo the proposed divisors and by evaluating the sparse expression independently.

Thus one cannot infer a bound of three from these inequalities and the digit sum and depth-three tests alone. This does not show that four fully eligible pairs exist, or exclude other positions at any of the four lengths.
