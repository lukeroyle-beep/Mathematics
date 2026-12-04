# Exact normal form for the fourteen missing ternary digits

This is an ordinary algebraic reduction, conditional on the retained kappa
construction in ../../five-seven/power-three/INDIVIDUAL.md. It does not extend
search coverage, identify a witness, prove coprimality, or prove the universal
seven-adic deadline. The actual full-precision representative is never replaced
by a conveniently chosen compatible completion.

Let a=31+6u with a>=37, L=(3^a+4)/7, p=a-16, and P0=3^p. Let r be the odd
representative of kappa in [0,2P0). The retained congruence kappa=6 mod9 gives
r=15 mod18, hence 3<=r<=2P0-3. Write the actual odd representative uniquely as

    s_a = r + 2P0 U_a,       0 <= U_a < 3^14 = 4,782,969.

This follows from reduction of the odd class modulo 2P0 and the full range
0<=s_a<2*3^(a-2). It packages exactly fourteen ternary digits, not a relaxed
choice of the actual position.

## Position bound, including the boundary increment

For any integer U>=0, put s(U)=r+2P0 U and

    H = floor((L-1-r)/(2P0)).

Then 3<=s(U)<L exactly when 0<=U<=H. Since

    (L-1-r)/(2P0) = 3^16/14 - r/(2P0) - 3/(14P0),
    3^16 = 14*3,074,765 + 11,

and 3<=r<=2P0-3, it follows that

    H is either 3,074,764 or 3,074,765.

Decompose U=u0+6561k with 0<=u0<6561. This is the previous decomposition
s=s_b+2*3^(a-8)k, with s_b=r+2P0 u0, when U=U_a. Every U in the position range
has k<=468. At k=468 the precise partial-prefix condition is

    u0 <= H-468*6561, which is either 4216 or 4217.

Thus the borderline increment is included with its range condition. This is
consistent with the actual-predecessor switch in ../../programme/INCREMENT_BOUNDARY.md;
it does not assert that either boundary value occurs for the fixed kappa.

## Exact depth-five restriction on that same block

Let e modulo 2401 be the unique exponent defined by

    (10^6)^e = (7*10^L-25)/(18*1000) modulo 7^5.

The right side lies in 1+7Z/7^5Z and 10^6 generates that order-2401 group.
Writing h_r=(r-3)/6 gives s(U)=3+6(h_r+3^(p-1)U), so

    7^5 | F(L,s(U))
      iff h_r+3^(p-1)U = e modulo 2401
      iff U = q modulo 2401,

where q is the least nonnegative residue of
(e-h_r)*(3^(p-1))^(-1) modulo 2401. The inverse exists because 3 and 7 are coprime.
Multiplication by nine does not change seven-adic divisibility.

Since H=2401*1280+R with R in {1484,1485}, the number of integers U in [0,H]
passing this test is exactly

    1281 if q<=R, and 1280 if q>R.

Each corresponding actual decimal word satisfies

    25*3^(a-14)*7^5 | n(L,s(U)).

The factor 25 follows from the terminal digits 75. The ternary factor follows
from s(U)=kappa modulo 3^p and the retained logarithm precision; the three
factors are pairwise coprime. This is a partial divisor, not P*S.

## Consequence and the first missing implication

The fourteen-digit block and actual position range alone always admit at least
1280 depth-five-compatible partial completions. The full ternary sum condition
selects the unique actual U_a; these calculations do not determine whether it
is among those completions. Likewise they say nothing about gcd(L,s_a).

A depth-five exclusion would require the additional implication

    U_a<=H implies U_a modulo2401 differs from q.

No such implication is proved here. If equality occurs, the remaining obligation
is still to force a nonzero seven-adic carry by index L-3, retaining the original
same-position divisor 225*3^a*7^(L-2) of F and its inclusive threshold.
A future method must constrain the actual block, or prove that later deadline;
simply sampling or choosing one of these 1280/1281 completions cannot do so.

The companion script checks three already covered exponents (37,43,49), comparing
the root formula with independent original-decimal-block arithmetic and checking
all compatible partial completions at those three lengths. A representative
outside the word receives only an algebraic F-congruence check, never an actual
word or witness claim. These controls validate the reduction; they do not add
any new excluded exponent or whole-length coverage.
