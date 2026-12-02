# Independently reviewed sufficient start 1561 — 2 December 2026

**Disposition: independently reviewed ordinary proof; sufficient start1561
is adopted in this dated addendum.** The historical1585 proof and all its
receipts remain unchanged and valid. This tightens only the sufficient analytic
start of the same conditional denominator corollary; no new all-member theorem
or change to the whole-length endpoint is claimed.

The inherited [denominator corollary](../five-seven/power-three-carry/COROLLARY.md)
uses the sufficient comparison

```
3^a > R_a,       R_a = 7*624000^61*(a+20)^122.
```

The denominator table samples exactly `a=31+6u`, `0<=u<=295`.
Its first passing admissible exponent is1561. The preceding admissible
exponent1555 fails. Exact integer comparisons also show1560 fails;
that additional integer is not a member of the admissible progression.
All integer sides and signed differences are retained in
[threshold-comparisons.json](evidence/continuation/threshold-comparisons.json).
No floating-point logarithm determines a pass.

## Monotonicity over every required subsequent exponent

The exact positive comparison

```
3*1581^122 > 1582^122
```

implies `((a+21)/(a+20))^122 < 3` for every integer `a>=1561`, because
`(a+21)/(a+20)=1+1/(a+20)<=1582/1581`. All quantities are positive.
Thus `R_(a+1)<3R_a`. Starting with the exact strict inequality
`3^1561>R_1561`, induction gives `3^a>R_a` for every integer `a>=1561`,
and therefore for every required `a=31+6u>=1561`.

It is not necessary to assume monotonicity of this ratio below1561 to
propagate the proposed bound. The first-pass statement within the sampled
progression is separately checked against its complete retained296-row
input specification, rather than extrapolated from the preceding sample.

## Every dependent implication and hypothesis

1. The admissible domain remains `a=31+6u`, `u>=0`, `S=3^a`,
   `L=(3^a+4)/7`, with the **same actual** sum-compatible odd representative
   `s_a`, `3<=s_a<L`, and `s_a=3 mod6`. Define
   `q=L/gcd(L,s_a)>0`, `t=v7(F(L,s_a))`. The new comparison supplies no
   representative, actuality or full-sum assumption.
2. The imported ordinary valuation theorem remains exactly
   `t<312000*q^3*(a+20)^2`. Its derivation and hypotheses are in
   [COMMON_FACTOR.md](../five-seven/power-three-individual/COMMON_FACTOR.md):
   `t<=1` is immediate; for `t>=2`, the depth-two restriction makes the
   derivative a seven-adic unit; positive `F` excludes a zero; the selected
   root is a unit, multiplicatively independent of10; the degree/height
   bounds and all Bugeaud–Laurent parameters give the stated constant.
   This audit does not revise that imported logarithm theorem or its
   historical independent review.
3. Under the conditional range `q^61<=L^20`, positivity permits raising
   to the third power and taking the positive61st root, giving
   `q^3<=L^(60/61)`. This argument does not require `q<L`; its conclusion
   simply does not cover the coprime case `q=L` at these lengths.
4. `7L=3^a+4` and `3^a>7*(624000*(a+20)^2)^61` imply the strict inequality
   `L>(624000*(a+20)^2)^61`. Its positive61st root gives
   `312000*(a+20)^2*L^(60/61)<L/2`.
5. Every present family length has `L>4`, so `L/2<L-2`. Hence
   `t<312000*q^3*(a+20)^2<L/2<L-2`. This contradicts the inclusive witness
   condition `t>=L-2`; equality is never rejected by mistake.
6. The remaining admissible exponents below the proposed analytic start
   are exactly `31,37,...,1555`, 255 entries. They are a strict subset of
   the paired256-row certificates through1561, whose exact ordered coverage
   and overlap agreement are recorded in the inventory. No new finite
   computation or exceptional unverified case is introduced by lowering
   the sufficient start. The existing finite certificates remain retained.
7. The same-position full divisor remains `225*S*7^(L-2)|F`, not separate
   divisibility by P and S or a test of F modulo S alone. The proposed
   comparison changes neither that predicate nor any search pruning rule.

The result would tighten a sufficient starting point inside an already
proved conditional corollary. It does not establish `q^61<=L^20` for the
actual representative, a universal deadline, an all-member power-three
exclusion, an unrestricted two-five result, or a full-conjecture resolution.
No Lean statement is changed or newly verified.

The independent continuation reviewer checked the exact comparisons, monotonic
induction,255-member finite remainder, unchanged imported theorem hypotheses
and strict final threshold, accepting this sufficient start. See
[evidence/continuation/independent-review.md](evidence/continuation/independent-review.md).
Historical COROLLARY.md and its hash-bound receipts retain1585; this dated
addendum is the current improved ordinary result. No executable pruning rule
or Lean theorem is changed.
