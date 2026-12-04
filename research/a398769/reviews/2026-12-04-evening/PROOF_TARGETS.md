# Coprime partial completions and the next all-length proof target

Scheduled review: 4 December 2026, 20:00 Europe/London. Disposition of
`A398769-20261204-2000-proof-first-milestone`. This is ordinary mathematics,
not a Lean theorem, a new numerical batch, a witness or a milestone closure.
The morning PR #36 reduction remains a separate reviewed result. GitHub
reports that PR externally merged at `fc63c158b359dc8617790d5171cdfda9ede3f099`;
this scheduled review performed no merge.

## 1. The prime-seven shortcut is already known

Use the morning [normal form](../2026-12-04/MISSING_DIGITS.md):
`a=31+6u>=37`, `L=(3^a+4)/7`, `p=a-16`, `P0=3^p`, and the retained odd
prefix `r`. The actual representative is `s_a=r+2P0 U_a`, with
`0<=U_a<3^14`. It lies inside the word exactly when `0<=U_a<=H`, with
`H` equal to 3,074,764 or 3,074,765. The depth-five
condition is `U_a=q mod2401`, where q is fixed by that same prefix and length.

Since `L=1 mod6`, `7*10^L=21 mod49`. For `s=3+6h`, use
`10^3=20 mod49` and `10^6=8=1+7 mod49` to obtain

    F=7*10^L-18*10^s-25 = -21*(1+h) mod49.

Thus `49|F` implies `h=6 mod7`, equivalently `s=39 mod42`, and `7` does
not divide s. In particular it cannot divide both L and s. Depth five
implies this depth-two condition. This is a recovery of the stronger exact
equivalence already in [COMMON_FACTOR.md](../../five-seven/power-three-individual/COMMON_FACTOR.md),
section "Exact predicate and depth two", not a new exclusion or proof advance.

## 2. Coprimality cannot discard all partial completions under this condition

The hypothetical completions are `U_j=q+2401j` for consecutive indices
`j=0,...,N-1`, with N equal to 1280 or 1281. Their positions are

    s_j = r + 2P0*q + Delta*j,    Delta=2*3^(a-16)*2401.

L is odd and prime to 3. For every prime ell dividing L other than 7,
Delta is invertible modulo ell. Consequently exactly one index residue
modulo ell makes ell divide s_j. Repeated prime factors create no additional
condition for gcd(L,s_j)=1. The prime 7 creates none by section 1.

In any 1280 consecutive indices, one residue modulo ell occupies at most
`ceil(1280/ell)` indices. If L has at most 44 distinct prime factors other
than 7, arrange those primes increasingly. Each is at least the corresponding
member of the increasing list of primes excluding 2,3,7. The first 44 are

    5,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,
    89,97,101,103,107,109,113,127,131,137,139,149,151,157,163,167,
    173,179,181,191,193,197,199,211.

Their ceiling sum is exactly 1276. The union bound therefore leaves at least
four of those 1280 positions coprime to L. For N=1281, apply the same argument
to the first 1280. This is a sufficient condition, not an assertion that every
admissible L has at most 44 such prime factors. Including 5 in the comparison
list is conservative; no assertion that all listed primes can divide L is used.

These are still hypothetical completions. Each satisfies only the retained
partial divisor `25*3^(a-14)*7^5 | n`. None is selected as the actual U_a by
this argument. Existence of coprime partial completions supplies no full-sum
membership or common-prime conclusion for the actual position.

## 3. The two supplied controls require precise notation

Here k denotes the coarse increment in `U=u0+6561k`, `0<=u0<6561`.
It does not denote j in section 2. At the already covered exponent a=37,
`r=19661902413` and `q=183`. For each specified k, take the least
`u0=(q-6561k) mod2401`, then add one period 2401 to u0:

| k | Least u0 | gcd(L,s) | u0+2401 | gcd(L,s after change) |
|---|---:|---:|---:|---:|
| 88 | 1456 | 181 | 3857 | 1 |
| 353 | 1115 | 181 | 3516 | 1 |

Both changed u0 values are below 6561; all four positions are inside the
word and satisfy the original decimal partial-divisor test. They fail the
full ternary sum condition. They are not four actual representatives or
full witnesses. These controls refute the inference that a noncoprime least
partial completion makes the entire coarse block noncoprime. No exponent
scan is extended, and no length or exponent exclusion is added.

## 4. Compare the first missing implications

For the power-three route, the first missing implication remains a restriction
on the actual block: prove `U_a<=H` forces `U_a mod2401 != q`, or, if agreement
occurs, prove a nonzero seven-adic carry by index L-3. The original condition
is `225*3^a*7^(L-2)|F=9n` at the same actual position. Equality of valuation
with L-2 qualifies; it cannot be discarded. The union bound above does not
provide either implication. Even complete power-three closure would leave
the unrestricted two-five family with `S=7L-4` not a pure power of three.
The full {5,7} milestone still needs that complement, subject to its retained
reductions, or an effective global cutoff and a completely checked remainder.

For {3,9}, the existing [Lean reduction](../../stage4/README.md) has the full
all-length domain: write n=3m, with m's decimal digits in {1,3}, length L and
b digits equal to 3. Put `w=L+2b`, `v=v3(w)`, `W=w/3^v`, and
`K=L+b+v`. Then the exact original condition is

    P(n)*S(n)|n iff 3^K*W|m.

In particular, proving `v3(m)<K` for every such word would suffice to close
{3,9}. It is a proposed stronger target, not an equivalence or a proved bound:
if the three-part passes, the prime-to-three condition W|m still matters.
Existing coverage through 75 digits is finite and is not enlarged here.

## 5. An exact symbolic carry formulation for that target

Index decimal positions from zero, and let A be the b positions where m has
digit 3. The binomial theorem and the hockey-stick identity give

    m = R_L + 2*sum(i in A)10^i = sum(j=0..L-1) 9^j B_j,
    B_j = binom(L,j+1) + 2*sum(i in A)binom(i,j),   B_0=w.

Set `B_j=0` for j>=L and `C_0=B_0`. As long as 9 divides C_j, define the
integer carry `C_(j+1)=C_j/9+B_(j+1)`. After j successful divisions,

    m/9^j = C_j + 9 B_(j+1) + 9^2 B_(j+2) + ... .

This identity proves the exact test for `3^K|m`: for `Q=floor(K/2)`, require
`9|C_j` for every `0<=j<Q`; if K is odd, additionally require `3|C_Q`.
There is no division by a nonmultiple and no rounding. K=0 is vacuous;
K=1 uses only the final mod3 test. The formula retains all actual positions
in A. An abstract carry sequence or a count-only surrogate is insufficient.

For example, after `9|w`, the first carry is

    C_1 = w/9 + binom(L,2) + 2*sum(i in A)i.

K>=4 requires `9|C_1`; K=3 requires only `3|C_1`. This is a concrete
arrangement-sensitive starting point beyond the existing count filters.

All carries are positive when defined. This ensures eventual failed division
after the coefficients end, but does not force failure before the required
cutoff. A universal invariant forcing failure within the exact test above is
the first missing all-length lemma. This note proves only the equivalence,
not that invariant or a uniform valuation bound.

## 6. Next justified assignment and score

Select a symbolic {3,9} carry-invariant investigation for the next scheduled
review. It directly addresses an entire existing milestone, whereas the present
coprime-partial-completion route has not reduced the actual-block gap. Seek
an inequality or congruence linking the actual binomial coefficients B_j,
their carry C_j and the exact count b that forces failure by Q (including
the odd-K endpoint). Test any proposed invariant first against original-digit
positive and negative controls, then independently review its all-length
induction and boundary cases. If it fails, retain the counterexample to that
invariant and the exact remaining full-divisor condition; do not widen a search.

This is a research assignment, not a guarantee that the stronger target is
true or that a milestone can be earned by Sunday 6 December. The score stays
one of five milestones, 20%. Two of the existing five gates must actually be
earned to report 40%; finite batches, this ordinary reduction, a narrower
subfamily and reweighting earn no milestone points. PR #36 remains visible
separately. The earlier one-time LTS-161498 item already has a recorded
disposition and is not repeated. No runtime executable, numerical queue,
schedule, resource limit, whole-length endpoint, sharing policy or main branch
is changed by this review.
