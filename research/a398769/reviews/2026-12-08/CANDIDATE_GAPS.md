# The actual position, its next ternary digits, and an effective gap

**8 December 2026, 08:00 UK.** The preliminary congruence can select a physical position outside every rational exclusion interval from the previous review. At the first exponent beyond that review's finite certificate, a separate residue test excludes every placement. Two unusually deep cancellations must eventually be farther apart than a factor of two: if the smaller exponent $a$ is at least 10,000, the larger must exceed $2.02a$. This holds even at a substantially weaker threshold than full divisibility. An isolated exception remains open.

## An actual escape from the rational intervals

Take $A=3^a$, $a\ge3$, $L=A-2$. Place the single nine at $s$ counted from the units digit of a word of threes, $0\le s<L$. Write $m=n/3$, $F=9m=10^L+18\cdot10^s-1$, $K=L+1+a$. The digit product is $3^{L+1}$ and the sum is $3A$. A word passes exactly when $v_3(m)\ge K$, including equality. There is a unique preliminary candidate in the word, specified by $200\cdot10^s\equiv11-A\bmod 3^{a+2}$. [Preliminary position and original divisor](https://github.com/lukeroyle-beep/Mathematics/blob/fe7e85c82a811549d5c3247679fc6a3e185f0545/research/a398769/reviews/2026-12-07/PURE_POWER.md)

For $1\le p<q$, put $d=qs-pL$, $H=\max(\log L+1,12)$ with the real natural logarithm, and $B(p,q)=432q^3 3^{v_3(q)}(|d|+p+1)$. The earlier proof excludes a position when $B(p,q)H^2\le K+2$. Reducing a fraction can only decrease the left side. Since $K+2\le2L$, a successful reduced fraction obeys
$$
\left|s/L-p/q\right|\le\frac{2}{432q^4 H^2}<\frac{1}{2q^2}.
$$
It therefore suffices to check the regular continued-fraction convergents of the actual $s/L$, including $s/L$ itself if interior. The two finite expansions of a reduced interior $p/q$ have predecessors $h/k$ on opposite sides, with $k<q$ and $|pk-qh|=1$. These facts follow from the numerator-denominator recurrence, replacing the last quotient $c\ge2$ by $c-1,1$ for the second expansion. On each side every point strictly between $p/q$ and $(p+h)/(q+k)$ has $p/q$ as a convergent: it has the form $(pz+h)/(qz+k)$ for a continued-fraction tail $z>1$. The two endpoints have distances $1/[q(q+k)]>1/(2q^2)$. This proves the strict criterion, also for rational inputs. [Rational-interval estimate and fixed representative](https://github.com/lukeroyle-beep/Mathematics/blob/9d9dee5f725770c9d2cb6a4fe46485bb95165793/research/a398769/reviews/2026-12-07-evening/FIXED_INDEX.md)

At **$a=27$**, immediately following the earlier $16\le a\le26$ certificate, the unique position is $s=4{,}887{,}975{,}228{,}906$ at $L=7{,}625{,}597{,}484{,}985$. The Euclidean algorithm gives 28 interior convergents. The minimum of $B$, before multiplication by $H^2$, is $7{,}431{,}619{,}874{,}097{,}024$ at $1/2$. This exceeds $K+2=7{,}625{,}597{,}485{,}015$. Thus the preliminary position escapes every one of those intervals.

Nevertheless $J=11s+A/9$ must have residue 1 modulo 11. The earlier precision-32 fixed exponent $62{,}240{,}613{,}612{,}396$ has residue 10. Its period $3^{30}$ exceeds the maximum physical $J=84{,}728{,}860{,}944{,}267$, so no second representative can help. This excludes the entire length. Independently concatenating the two runs of threes with the literal nine modulo a power of three gives $v_3(n)=30$, hence $v_3(m)=29$. This tests the same position without constructing trillions of digits. The example refutes an implication from the preliminary congruence alone. Whether every physical candidate passing the signed fixed-index test must enter a rational interval is still open. [Original-word and convergent controls](independent-controls.json)

## A block of growing length at the fixed index

Here $\ell$ denotes the **3-adic logarithm of 10**, $\lambda=\ell/9\equiv1\bmod3$, $\eta=11\log(11/200)/\ell$, and $C=50\lambda/11=50\ell/99$. These constants belong to $\mathbb Z_3$. Set $P_a=3^{2a-2}$; below $P_a$ denotes this period. Use the exact targets from the previous review,
$$
R=(200/11)^{11}10^J,\qquad x=(10^A-1)/9,\qquad T=10^{A/9}(1-x/11)^{11}.
$$
They satisfy $v_3(R-T)=v_3(m)$. On principal units the 3-adic logarithm preserves the valuation of differences, by the power series for $\log(1+w)$, and $v_3(\ell)=2$. Consequently
$$
v_3(m)=2+v_3\big(J-\eta-\log(T)/\ell\big).
$$

Write $t=10^{A/9}-1=\exp(A\lambda)-1\equiv A\lambda\bmod3^{2a}$. From $x=((1+t)^9-1)/9$, at precision $3^{3a}$ we have $x\equiv t+4t^2+(28/3)t^3$. Terms of degree at least four have valuation at least $4a-2\ge3a$. Expanding $T=(1+t)(1-x/11)^{11}$ cancels the linear term and gives quadratic coefficient $-50/11$. Its cubic coefficient differs from $-28/3$ by a rational integral at three. All discarded products have valuation at least $3a$, by using the reduced expansion for $x$ before multiplication. Thus
$$
\log T\equiv -(50/11)(A\lambda)^2-(28/3)(A\lambda)^3\pmod{3^{3a}}.
$$
Taking the logarithm preserves these terms since $v_3(T-1)=2a$. After division by $\ell$ and by $P_a$, this yields two equivalences at the same index. First, $v_3(m)\ge3a-1$ exactly when $\eta-J$ is divisible by $P_a$ in $\mathbb Z_3$ and
$$
(\eta-J)/P_a\equiv C\pmod{3^{a-1}}.
$$
For $v_3(m)\ge3a$, use the same divisibility and the sharper condition
$$
(\eta-J)/P_a\equiv C+3^{a-1}\pmod{3^a},
$$
because $28\lambda^2\equiv1\bmod3$. For $a\ge5$, $J<P_a$, so whenever the first test passes, $J$ is the least residue of $\eta$ modulo $P_a$. The unrestricted control positions attain both sides of the last threshold and lie outside the decimal word. [Reproducible arithmetic](controls.json)

## Effective spacing beyond a factor of two

Suppose two physical words at $a<b$, $a\ge8$, satisfy only $v_3(m_a)\ge3a-1$ and $v_3(m_b)\ge3b-1$. Every full pass in this range meets these weaker hypotheses. Since $C$ is a unit, $v_3(J_b-J_a)=2a-2$. The indices are positive and each is smaller than $(100/9)3^b$. This forces $b\ge2a-4$, as $b\le2a-5$ would put both indices below $P_a$. Also $J_a<P_a$, so
$$
D=(J_b-J_a)/P_a \text{ is a positive integer},\qquad D<100\,3^{b-2a}.
$$
Subtract the two block congruences. Since $P_b/P_a=3^{2(b-a)}$ and $2(b-a)\ge a-1$, they give $D\equiv C\bmod3^{a-1}$. The following rational approximations turn that congruence into a size bound on $D$.

For $k\ge0$, expand $(t-1)^k(10-t)^k=\sum c_i t^i$. Integration of this polynomial times $t^{-k-1}$ between 1 and 10 gives $I_k=A_k\log(10)-B_k$, where the same rational coefficients work for the real logarithm and the 3-adic logarithm. In the latter case use the antiderivative on $1+9\mathbb Z_3$. Then
$$
A_k=c_k=\sum_{i=0}^k \binom{k}{i}^2\,10^i\le (1+\sqrt{10})^{2k}\le18^k.
$$
Put $d_k=\operatorname{lcm}(1,\ldots,k)$ with $d_0=1$. In the rational part of the primitive each exponent $i-k\ne0$ gives a denominator dividing $d_k$ apart from powers of ten when $i<k$. These powers cancel since $10^{k-i}\mid c_i$. Thus $d_kB_k$ is integral.

For completeness $d_k\le4^k$. In the even case $d_{2j}$ divides $d_j\binom{2j}{j}$. In the odd case $d_{2j+1}$ divides $d_{j+1}\binom{2j+1}{j}$. For any prime needing an extra factor, just one of its powers can lie above the indicated half and at most the full length. That prime contributes at least once to the binomial coefficient by the factorial valuation formula. Induction uses $\binom{2j}{j}\le2^{2j}$ and $\binom{2j+1}{j}\le2^{2j}$, the latter since the two equal middle terms occur in the binomial sum.

Over the reals the integral is positive and $I_{k+1}/I_k<5$. The integrand multiplier $(t-1)(10-t)/t$ is at most $11-2\sqrt{10}<5$. Pascal's identity in the sum of squares gives $A_{k+1}\ge11A_k$. Hence $B_k/A_k$ is strictly increasing from zero and lies below the real $\log 10<3$.

Over the 3-adics substitute $t=1+9u$. The integral becomes the endpoint difference of the primitive of $9^{2k+1}u^k(1-u)^k(1+9u)^{-k-1}$. Expand the last factor in powers of $9u$. For its term of degree $j$ in $9u$ every denominator from integration is at most $2k+j+1$. Since $2k+j+1\le(2k+1)3^j$, the series of integrated terms converges at both endpoints and
$$
v_3(I_k)\ge4k+2-\lfloor\log_3(2k+1)\rfloor ,
$$
where $\log_3$ in the size estimates means the real logarithm to base three.

Set $h=\lfloor a/4\rfloor$. At least one of the consecutive integers $U_k=d_k(99D A_k-50 B_k)$ for $k=h,h+1$ is nonzero, by strict increase of $B_k/A_k$. Its ordinary size is at most $(99D+150)72^{h+1}$. On the 3-adic side, $v_3(99D-50\ell)\ge a+1$ by the congruence for $D$. Writing $U_k=d_k A_k(99D-50\ell)+50d_k I_k$ gives $v_3(U_k)\ge4h-\lfloor\log_3(2h+3)\rfloor$. Comparing the two sizes proves
$$
(9900\,3^{b-2a}+150)\,72(2h+3)\ge(9/8)^h .
$$
Using $b\ge2a-4$ gives the explicit bound
$$
b\ \ge\ 2a+\log_3\!\left(\frac{(9/8)^h}{1{,}587{,}600(2h+3)}\right).
$$
In particular **$a\ge10{,}000$ implies $b>2.02a$**. Indeed $(9/8)^{10}>3$ and $1{,}587{,}600\cdot5003<3^{25}$. The real function $\log(1{,}587{,}600(2h+3))/h$ decreases for $h\ge2500$ by differentiation. The additional term therefore exceeds $0.09h>(4h+3)/50\ge a/50$. The estimate restricts pairs of deep cancellations without requiring a computable last exponent.

## The missing single-word implication

The pair argument cancels $\eta$ by subtraction. For a single word it is still necessary to control the fixed logarithm and the quadratic correction at the same index. The weaker block condition can be written
$$
v_3\big(99J\ell-1089\log(11/200)+50P_a\ell^2\big)\ge3a+1.
$$
This follows by multiplying $J-\eta+C P_a$ by $99\ell$, of valuation four. Proving a uniform failure of this condition would be sufficient. A proof could also allow individual survivors and exclude them before the inclusive full threshold $K$.

The next assignment is to construct and test simultaneous rational approximations for this **single-index** expression. Retain the known factor $P_a$, the physical bound and mod-11 condition on $J$, and the actual 3-adic precision. To yield an exclusion, a proposed nonzero integer linear combination must have ordinary size smaller than its proven power-of-three divisor. If the size comparison fails, record the quantitative shortfall before pursuing more approximants. A stronger pair bound alone cannot exclude a first isolated exception.

The general single-nine family, the case where both digit counts grow, and the other obligations of the full $\{3,9\}$ milestone remain open. The separate $\{5,7\}$ argument still needs the actual block obstruction and its complement. The reviewed PR #36 result keeps its original scope. Progress is one of five proof milestones (20%).
