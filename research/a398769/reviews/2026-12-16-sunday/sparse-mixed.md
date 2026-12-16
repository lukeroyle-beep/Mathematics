# Sparse mixed extension for independent review

Prepared 16 December 2026 from the public campaign at
`53c0b92fa03bc32126cde0481630278c2ba51d42`.
This extends `reviews/2026-12-11-adversarial/full/thin.md`.
It is an ordinary proof candidate, not a Lean theorem or a full-conjecture solution.

## Claim

No positive odd decimal integer n with no digit 1, nonzero digit product P,
and P times its digit sum S dividing n can have exactly one occurrence from
{3,9} and a length L divisible by 9 but not 27.

More generally, suppose 9 divides L and exactly one digit is from {3,9}.
Every hypothetical witness has exactly one five, at the units place, one
nine at a physical position j with 0<j<L, and all other digits seven.
Write L=3^a m with a>=2 and 3 not dividing m. If a=2 there are no positions
passing even the necessary divisor 7*3^(a+2). If a>=3 the positions passing
that local divisor are exactly

    j=3^(a-2)u,  0<u<9m,  u=m (mod 9),  u even.

The local condition is necessary but not sufficient for the original full
product-times-sum divisibility. In particular m=1 reproduces the inherited
power-of-three-length exclusion, whereas m=5 allows local positions.

## Proof

All digits belong to {3,5,7,9}. If at least four are five, divisibility by
5^4 forces the odd-digit suffix 9375. That has both a three and a nine,
contradicting the unique occurrence. Thus the number b of fives is at most
three. Let e be the unique digit from {3,9}. The product P is divisible by
three, so 3 divides n and its digit sum S. Consequently 9 divides PS and n,
and therefore 9 divides S. Since

    S=7L-2b+e-7,

reduction modulo three gives b=1 modulo three; hence b=1. Divisibility by
five places that five at the units digit. Reduction modulo nine excludes
e=3 and forces e=9, so S=7L. Put R_L=(10^L-1)/9. Then

    n=7R_L+2(10^j-1),  P=45*7^(L-2).

The full divisor requires 7 dividing n and 3^(a+2) dividing n. The first
condition is equivalent to 6 dividing j, because ten has order six modulo
seven. The elementary lifting identity gives

    v3(R_L)=a,  v3(2(10^j-1))=2+v3(j).

For the sum to be divisible by 3^(a+2), these two summands must have equal
valuation. Thus v3(j)=a-2. If a=2 this contradicts 3 dividing j, completing
the stated all-length exclusion.

For the exact local position description when a>=3, write j=3^(a-2)u.
The binomial expansion of (1+9)^x gives

    10^x-1 = 9x (mod 3^(4+v3(x))).

Indeed the term of index r>=2 has valuation at least
2r+v3(x)-v3(r)>=4+v3(x). Therefore

    n = 7L+18j (mod 3^(a+2)).

The required three-power condition becomes 7m+2u=0 modulo nine,
equivalently u=m modulo nine. This ensures 3 does not divide u. Since
a>=3, the remaining condition 6 dividing j is exactly that u is even.
The physical bounds are exactly 0<u<9m. The same congruences prove the
converse for the local divisor. No converse for PS is claimed.

## Additional exact seven-square restriction

In the reduced family, L is odd and divisible by nine, hence L=3 modulo
six. Once 6 divides j, the following equivalence holds:

    49 divides n  if and only if  j=24 modulo 42.

Indeed R_L=6 modulo seven, while 10^6=1+7 modulo 49. Thus
(10^j-1)/7=j/6 modulo seven and n/7=6+j/3 modulo seven. This vanishes
exactly when j=3 modulo 21; together with 6 dividing j this is j=24
modulo 42. Every full witness in this family requires this extra condition.
It immediately excludes any u divisible by seven.

For the first new cofactor m=5, the local position candidates are u=14
and u=32. The seven-square test leaves only u=32 with a=5 modulo six.
This is a surviving local branch, not an asserted counterexample.
The control L=1215, j=864 passes S and 49, but v7(n)=2 compared with
the required 1214. A plan pursuing this branch must attack the full
threshold, not repeat a shallower congruence.

## Finite arithmetic cross-check

Literal big-integer evaluation of every j in [1,L) for odd lengths
L=9,27,...,999 agreed with the formula: 56 lengths and 28,168 positions.
All 37 tested lengths with v3(L)=2 had zero local survivors. This is a
finite check of the formula, not the proof of its infinite scope.

Positive local control: L=135, j=42. Its literal word passes S=945 and
has v3(n)=5, exactly the required three threshold. But v7(n)=1 whereas
PS requires exponent 134. It is not a counterexample. This guards against
silently treating the local conditions as the full divisor.

## Scope remaining open

This closes only the unique-{3,9} mixed family at lengths 9|L and 27 not
dividing L, plus recovers the inherited pure powers. It leaves the other
local positions, lengths not divisible by nine, arbitrary mixed inventories,
the entire no-seven family and the remaining two-five family unresolved.
