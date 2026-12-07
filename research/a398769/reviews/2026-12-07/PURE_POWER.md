# How far can a single nine survive?

**7 December 2026, 08:00 UK review.** With one nine among threes, only finitely many decimal words can satisfy the original divisor, even when both the length and the position vary. The same conclusion holds when either digit occurs at most a fixed number of times. The proof gives no last possible length. For the specific lengths $L=3^a-2$, this review gives an elementary restriction on possible exceptions and checks the requested 727-digit word directly. Excluding every isolated exception remains open.

## What the position test determines

Count positions from the units digit, starting at zero. Write $A=3^a$, $a\ge2$, $L=A-2$, $K=L+1+a$, and $m=n/3$. The digit product is $3^{L+1}$ and the digit sum is $3A$. Thus $P(n)S(n)\mid n$ exactly when $3^K\mid m$, including equality in the valuation threshold. For the same physical position $0\le s<L$, put $x=(10^A-1)/9$. The preceding review gives

$$
100m=200\cdot10^s-11+x,\qquad x=3^a U_a,\quad U_a\equiv1\pmod9 .
$$

Consequently a full pass requires $200\cdot10^s\equiv11-A\bmod 3^{a+2}$. The powers of ten form the group of units congruent to one modulo nine at each precision. Indeed $v_3(10^j-1)=2+v_3(j)$ for positive $j$. The target divided by 200 belongs to this group. There is exactly one canonical root $s_a\in[0,A)$ and exactly two possible exterior representatives, $A-2$ and $A-1$. Substituting the equivalent exponents $-2$ and $-1$ gives errors $A-9$ and $A+9$, respectively. At $a=2$ the root is $7=L$, outside the word. For every $a\ge3$ both errors have valuation two, so the canonical root is physical. [Reviewed identity and order calculation](https://github.com/lukeroyle-beep/Mathematics/blob/0cf8591f4959aed290df741d622c72c0359306bc/research/a398769/reviews/2026-12-06-evening/ANY_POSITION.md)

There is a simple recurrence for this position. Let $b_a$ be the canonical exponent for the fixed target $200\cdot10^{b_a}\equiv11\bmod 3^{a+2}$. Since $10^{3^{a-2}}\equiv1+3^a\bmod 3^{a+2}$, its inverse fifth power is $1-5\cdot3^a$ to that precision. Multiplying the target 11 by this unit subtracts $3^a$, since $55\equiv1\bmod9$. Uniqueness gives

$$
s_a\equiv b_a-5\cdot3^{a-2}\pmod{3^a},\qquad
s_{a+1}\equiv s_a-10\cdot3^{a-2}\pmod{3^a}.
$$

The second identity uses $b_{a+1}\equiv b_a\bmod3^a$. It determines the lower trits of the next candidate. The divisibility test concerns the actual representative at its own length.

## The 727-digit control

At $a=6$ the canonical root is 516. The decimal word has 210 threes, then a nine, then 516 threes. Its digit sum is 2,187 and its digit product is $3^{728}$, so the full divisor is $3^{735}$. Constructing $n$ from those original digits and dividing $m=n/3$ successively by three gives $v_3(m)=8$ and $m/3^8\equiv2\bmod3$. The required valuation is 734. Since this position was the only candidate, **every placement of one nine at length 727 is excluded**. [Reproducible controls](controls.json)

## A restriction on unusually deep cancellation

Suppose the actual position has $v_3(m)>2a$. Every full pass satisfies this strict hypothesis because $K=3^a-1+a>2a$. Define $z=200\cdot10^s/11$ and $y=1-x/11$. Both are units congruent to one modulo nine, and $z-y=100m/11$. In the polynomial $(1+9x)(1-x/11)^{99}-1$, the linear coefficient vanishes. The quadratic coefficient is $\binom{99}{2}/121-81=-450/11$, of valuation two. The cubic coefficient is divisible by three in the rationals with denominator prime to three, since both $\binom{99}{2}$ and $\binom{99}{3}$ are divisible by three. All higher coefficients have denominator prime to three. For $a\ge2$, $3a+1>2a+2$ and $4a>2a+2$. Hence the polynomial has valuation exactly $2a+2$.

By the lifting-the-exponent identity for odd primes, $v_3(z^{99}-y^{99})=v_3(z-y)+2>2a+2$. Replacing $y$ by $z$ therefore preserves the exact polynomial valuation. Since $1+9x=10^A$, the product $10^A z^{99}$ is the ninth power of the principal unit $10^{A/9}z^{11}$. Taking its ninth root subtracts two from the valuation of the difference from one. Clearing the unit denominator gives the necessary condition

$$
J_a=11s+3^{a-2},\qquad
v_3\big(200^{11}10^{J_a}-11^{11}\big)=2a .
$$

This step uses the same position as the decimal word and one fixed rational target for every $a$. As a positive algebraic control at $a=6$, the unrestricted exponent $s=4161$ gives valuation 13 in the identity for $100m$ and valuation 12 in the fixed-target test. That exponent lies outside the 727-digit word.

If $a<b$ both have physical candidates with valuation above $2a$ and $2b$ respectively, the two fixed-target differences have distinct exact valuations. Subtracting gives $v_3(10^{|J_b-J_a|}-1)=2a$. Thus $J_b\ne J_a$ and $v_3(J_b-J_a)=2a-2$. Both indices are positive and smaller than $(100/9)3^b$, by the physical position bounds. If $b\le 2a-5$, this upper bound is smaller than $3^{2a-2}$. A nonzero difference divisible by $3^{2a-2}$ cannot fit. **Two such exponents must satisfy $b\ge2a-4$.** An isolated exceptional exponent is compatible with this spacing argument.

## Finiteness with either digit count bounded

Let $n$ be a positive word of length $L$ using only threes and nines. For each fixed $B\ge0$, only finitely many such words with at most $B$ instances of either digit can satisfy $P(n)S(n)\mid n$. In particular this covers a single nine at **any** length and position. The argument applies Evertse's Corollary 1 with rational integer coordinates. For a primitive tuple of fixed dimension with zero sum and no vanishing nonempty proper subsum, let $H$ be its largest absolute coordinate. Given fixed primes $S_0$ and fixed $c>0$, $0\le d<1$, the corollary gives finiteness when the product of the parts of the coordinates supported outside $S_0$ is at most $cH^d$. [Evertse (1984), Corollary 1, printed pp. 227–228](https://www.numdam.org/item/CM_1984__53_2_225_0.pdf)

Fix the number $r$ of nines and sort their distinct units-based positions $s_i$. Writing $F=3n$ gives the integer tuple

$$
(10^L,\ 18\cdot10^{s_1},\ldots,18\cdot10^{s_r},\ -1,\ -F).
$$

The coordinates sum to zero by the decimal expansion. The coordinate $-1$ makes the tuple primitive. A nonempty subsum omitting $-F$ cannot vanish, because every positive coordinate is at least ten, and the only available negative term is $-1$. For a proper subsum containing $-F$, apply the same argument to its nonempty complement. With $S_0=\{2,3,5\}$, only $F$ can contribute an outside prime. A full pass implies $3^L\mid n$ since every digit contributes a factor of three to the product. The outside-part product is therefore at most $F/3^L\le H/3^L$. All coordinates have size at most $3\cdot10^L<81^L$, so $H/3^L<H^{3/4}$. Corollary 1 applies with $c=1,d=3/4$. The ordered tuple determines the word.

For a fixed number $r$ of threes, start instead from the all-nines word. At the same ordered positions where the threes occur, use the tuple

$$
(10^L,\ -6\cdot10^{s_1},\ldots,-6\cdot10^{s_r},\ -1,\ -n).
$$

This primitive zero-sum tuple has a unique positive coordinate, so no proper nonempty subsum vanishes. Here $H=10^L$. Only $n$ can contribute outside primes, and the same bound applies. Both proofs include $r=0$ by using an empty list of positions. Taking a finite union over the two choices of digit and $0\le r\le B$ proves the assertion. The dimension in the corollary depends on $r$. These applications supply neither a largest exceptional length nor a bound when both digit counts grow.

## First gap and next assignment

For $a\ge3$ the preliminary candidate always lies inside the word. To exclude a full pass it suffices to prove $v_3(m)<K$ there. The fixed-target argument forces a high-cancellation index $J_a$ into one exponent class modulo $3^{2a-2}$, with a specified failure at the next trit. Pair spacing restricts how often this happens. It gives no upper bound on the last isolated exception. Evertse supplies finiteness at the full threshold but no effective list to check.

The next assignment is to bound the **least exponent in this fixed class** at precision $2a$, retaining $J\equiv3^{a-2}\bmod11$ and the interval $3^{a-2}\le J\le3^{a-2}+11(3^a-3)$. A sufficient bound would put every potential $J$ outside that interval beyond an explicit exponent, with any smaller exceptions checked by the original divisor. Restrict the argument to the actual $s_a$ and retain the exact next-trit failure. If an interval bound fails, recover the corresponding physical $s$ and test the remaining cancellation up to $K$. This is a proof question about a fixed target at growing precision.

The general $\{3,9\}$ milestone still requires exclusion of every exceptional bounded-count word and coverage when both counts grow. The separate $\{5,7\}$ milestone still needs an actual block obstruction and its complementary length-sum family. The independently reviewed PR #36 result remains partial. One of five milestones is earned (20%).
