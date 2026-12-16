# Independent audit of the sparse mixed extension

Date: 16 December 2026.
Reviewer context: `/root/sparse_proof_audit`.
Reviewed proof: `sparse_mixed_extension.md`, SHA-256
`8b2c03733ae9a110bdfda38ddfe09d0af47ccbf668bff3a5c5a1fd5264f35a98`.

Verdict: accepted as an ordinary mathematical proof at the scope stated below.
No must-fix mathematical finding. This is not a Lean verification and does
not close the full conjecture or any unrestricted family.

## Scope accepted

For a hypothetical positive odd, digit-1-free full-product-times-sum witness
with exactly one digit in {3,9}, no length divisible by 9 but not 27 is
possible. For the reduced family at odd lengths L=3^a m with a>=3 and
3 not dividing m, the positions passing 7*3^(a+2) are exactly
j=3^(a-2)u, 0<u<9m, u=m modulo 9 and u even.

The additional equivalence 49 divides n if and only if j=24 modulo 42 is
correct for odd 9-divisible lengths and 6-divisible j. For m=5 this leaves
u=32 and a=5 modulo 6. These are necessary conditions, not a full witness.

## Logical review

- Nonzero product excludes zero digits. A positive odd multiple of the
  product cannot contain any even digit. Thus the remaining alphabet is
  {3,5,7,9}; an odd multiple of the digit sum has odd length.
- Four or more fives force the suffix 9375, which has two occurrences from
  {3,9}. At most three fives remain. The bootstrap from 3 dividing the
  product to 3 dividing the digit sum, then 9 dividing both n and its sum,
  is valid and uses the full divisor.
- Modulo three the five count must be one; modulo nine the exceptional
  digit must be nine. The word representation and P=45*7^(L-2) follow.
- For 3^(a+2) to divide the two-term expression for n, the summands must
  have equal three-adic valuation. Hence v3(j)=a-2. At a=2 this contradicts
  6 dividing j, which follows independently from divisibility by seven.
- The binomial error bound is valid term by term because
  2r-v3(r)>=4 for r>=2. Division by nine gives the needed precision for
  R_L, and the error for the j term has that same required precision.
  After division by 3^a the test becomes 7m+2u=0 modulo nine, or u=m
  modulo nine. Physical bounds and parity are preserved in both directions.
- For the seven-square refinement, L=3 modulo six gives R_L=6 modulo
  seven; 10^6=1+7 modulo 49 gives n/7=6+j/3 modulo seven. Combining
  j=3 modulo 21 with j=0 modulo six gives j=24 modulo 42. The m=5
  specialization uses the order six of three modulo seven correctly.

For a fully standalone presentation, explicitly state the two elementary
alphabet/parity reductions in the first proof paragraph. This is a clarity
improvement, not a gap in the inherited original-witness assumptions.

## Independent finite checks

`sparse_independent_check.py` uses modular Horner digit reconstruction and
literal digit-product calculations, rather than the author's repunit
enumerator. The run checks all 110,778 physical positions at 111 odd
9-divisible lengths from 9 through 1989. All local equivalences agree;
520 positions pass the local divisor. The independent modulo-49 test
checks 18,426 positions, also with no discrepancy.

Both `python3 sparse_independent_check.py` and `python3 -O
sparse_independent_check.py` completed successfully with byte-identical
JSON output. The checker SHA-256 is
`21107eefe29c9cb269c67d65f316294d9834a9ff0cba24e67cf3c5c892210973`.

Literal positive local controls:

| L | j | S | v3(n) | v7(n) | v7(PS) | PS divides n |
|---|---|---|---|---|---|---|
| 135 | 42 | 945 | 5 | 1 | 134 | No |
| 1215 | 864 | 8505 | 7 | 2 | 1214 | No |

Both controls pass their full digit sums. They demonstrate that the local
restriction is not silently treated as sufficient. The finite checks
support arithmetic consistency; the preceding proof establishes infinite
scope. No claim of priority over uninspected literature is made. The dated
16 December Site proof concerns one nine among threes, a different family.
