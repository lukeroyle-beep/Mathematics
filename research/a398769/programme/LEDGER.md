# Proof-obligation ledger

Baseline for every inherited reference below:
`613f34cc6d801e84a293ae6da26279765602b353`. Stage paths are relative to
`research/a398769/`; power-three and explicit-length paths are under
`research/a398769/five-seven/`; `A398769/*.lean` is repository-root-relative.
This file is human/reasoning-session maintained;
background jobs cannot modify it. See ACCEPTANCE.md for fresh checks.

| ID | Exact statement/domain | Dependencies/source | Evidence status | Remaining gap / permitted experiment |
|---|---|---|---|---|
| O0 | Every positive odd n with P(n)>0 and P(n)S(n) dividing n contains1 | Original decimal definition; stage2/README.md | **Open**, full conjecture | Exclude all remaining odd-length words over3579; no finite result closes this |
| O1 | Exclude every actual full-sum position of the family a=31+6u by v7(F)<L-2 | power-three-individual/COMMON_FACTOR.md, power-three-carry/COROLLARY.md and MOVING_BOUND.md | Inherited ordinary theorem t<312000 q^3(a+20)^2; inherited necessary q^61>L^20 for a full witness | q=L remains allowed. `denominator-table` checks effective finite q cutoffs, not the unproved universal implication |
| O2 | For actual s_a and independently reconstructed increment k, if j5=k, some carry c_m is nonzero for5<=m<=L-3 | power-three-carry/ONE_STEP.md; same-position9S condition, a>=37 | Exact one-step/lift formulation is an inherited ordinary proof; **universal deadline open** | Finite positivity only gives eventual carry. `carry-*` checks specified members through a cap64; equality t=L-2 must never be excluded |
| O3 | For every remaining odd L>=5 and i=3 mod6,3<=i<L, show225(7L-4)7^(L-2) does not divide7*10^L-18*10^i-25 | five-seven/README.md; five-adic-quotient/OBSTRUCTION.md; explicit-length/ROUTE2.md | **Open**, unrestricted two-five family; qualitative finiteness and several effective subfamilies inherited | Need same-position full-sum escape beforeL-2, an effective global cutoff with complete remainder, or a literal witness. Power-three evidence alone does not resolve it |
| O4 | For any P,S>0 and integer n, PS divides n iff M divides n and gcd(P,S) divides n/M, M=lcm(P,S) | PLAN.md elementary PS=gM derivation; original digits; Stage4 n=3m | Ordinary elementary identity, freshly explicit here; not Lean | Exploit a proved restriction on deficits for all actual words. Bounded overlap tables only falsify finite templates or suggest questions |
| O5 | For k<=9, every full candidate with >=k fives has a width-k suffix in3579 divisible by5^k | stage2/README.md; 5^k divides10^k, P divides n | Inherited necessary suffix argument; at most8 fives is inherited Lean theorem at pinned revision | Exact suffix lists may suggest mixed-family restrictions; a suffix success does not imply same-number sum/product divisibility |
| O6 | For every word in{3,9} of lengthL with b nines and n=3m, PS divides n iff3^(L+b)(L+2b) divides m | A398769/Stage4.lean; stage4/README.md | Inherited Lean-checked reduction; inherited finite coverage L<=75 (2925 count cases) | All-length exclusion still open. Fresh word checks through9 are reproduction of reduction only |
| V1 | Every finite certificate contains every declared input exactly once and is checked independently against its complete mathematical condition | specs.json, common.py, verifiers.py, test_programme.py | Implementation obligation, acceptance evidence in ACCEPTANCE.md | A discrepancy stops the queue; a capped unresolved candidate remains unresolved even if its finite residue checks verify |

Ordinary proofs referenced here were read for the relevant reductions and
initial experiments. Their historical independent reviews are inherited.
No fresh kernel build, whole-trillion archive rerun or 75-digit search is
claimed. Lean toolchain availability is not theorem verification.
