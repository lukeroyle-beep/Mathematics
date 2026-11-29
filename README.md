# Mathematics
Repository for mathematical conjectures. Solutions are verified in Lean.

The [bounded A398769 research programme](research/a398769/programme/README.md)
provides six finite experiment batches, independent verification, and a
resource-limited local queue with no autonomous model calls. Its research
plan, proof-obligation ledger, operating controls and observed startup are
recorded separately from theorem status.

The [one-step power-of-three carry audit](research/a398769/five-seven/power-three-carry/README.md)
proves an exact individual increment test and the stronger necessary
condition `q^61>L^20`, a corollary of PR #30's bound and finite certificates.
The moving-position family remains open: no universal carry deadline is
proved for the remaining positions, including gcd one with failing neighbours.
Two reconstruction methods exclude a=1585,1591,1597, bringing the named
family count to 262 through a=1597, with a=1603 next. Consecutive coverage
remains 1–1,000,002,000,000 inclusive; the unrestricted `{5,7}` subclass
and wider digit-1 assertion remain open. No new Lean verification was performed.

The [isolated power-of-three audit](research/a398769/five-seven/power-three-individual/README.md)
proves that every full witness in the S=3^a family must have
`q^4>L`, where `q=L/gcd(L,s_a)`, regardless of either neighbour.
The unique fixed-position index classes do not yet force the moving ternary
position to escape. Independent decimal checks exclude a=1573 and a=1579;
259 named family lengths are now excluded through a=1579, with a=1585 next.
The remaining individual family and both wider conjectures remain open.
Consecutive coverage stays 1–1,000,002,000,000 inclusive; no new Lean
verification was performed.

The [adjacent power-of-three pair theorem](research/a398769/five-seven/power-three-pair/README.md)
proves that for every `a=31+6u`, `u>=0`, the members at a and a+6 cannot
both contain a full witness. An effective eliminant bound handles a>=100;
individual certificates cover every smaller start. The next individual,
a=1567, also fails, with exact valuation one and original-word residue
`n mod49=7`. Isolated witnesses remain unexcluded in general; the individual
family, unrestricted `{5,7}` subclass and wider digit-1 conjecture remain
open. Consecutive coverage stays 1–1,000,002,000,000 inclusive. These are
ordinary proofs and exact computations, with no new Lean verification.

The [power-of-three family audit](research/a398769/five-seven/power-three/README.md)
proves that among every three successive admissible pure-power digit sums
above the inherited endpoint, at least one length has no actual full-sum
position surviving depth nine.
Independent computations also exclude all 256 specified family lengths
with exponents 31 through 1561 in steps of six. The individual infinite
family remains open, with no effective cutoff; consecutive coverage stays
1–1,000,002,000,000. These are ordinary proofs and exact computations,
with no new Lean formalization or build.

The [five-adic quotient audit](research/a398769/five-seven/five-adic-quotient/README.md)
excludes at every length all full `{5,7}` witnesses whose exact quotient's
seven-free part satisfies `q0<=L^35`, without a position restriction.
Above the inherited endpoint it proves `ln(9*(7L-4)*q0)>L/10^9`.
The whole-length endpoint remains 1,000,002,000,000; the unrestricted
subclass and wider digit-1 conjecture remain open. This is an ordinary
proof with independent exact checks, with no new Lean formalization.

The [rational-centre band exhaustion](research/a398769/five-seven/rational-centres/README.md)
excludes at all lengths every residual two-five full witness admitting a
reduced `0<a<b<=K(L)^2` with `|bi-aL|<=K(L)^2`. Two fresh exhaustive
enumerations agree on all 300 remaining denominator partitions and the
original b=289 control, with zero depth-22 survivors. The whole-length
endpoint remains 1,000,002,000,000; the unrestricted `{5,7}` subclass and
wider digit-1 conjecture remain open. This is an ordinary proof and exact
computation, with no new Lean theorem.

The [explicit length-bound investigation](research/a398769/five-seven/explicit-length/README.md)
finds no global cutoff, but proves explicit bounds for moving rational-centre
and seven-free-quotient subfamilies. One subfamily bound lies below the
certified endpoint and closes that subfamily. Independent decimal arithmetic
confirms zero digit-sum passes among all 74,601 retained high-valuation
archive pairs. The complete `{5,7}` subclass and wider conjecture remain open;
these are ordinary proofs and exact computations, not new Lean theorems.

The [decimal-height investigation](research/a398769/five-seven/decimal-height/README.md)
audits `10^v7(F)<=10^12*F/(225S)`, derives the cutoff `L<=444,444,444,445`
conditional on that open inequality, proves effective position subdomains,
and checks sparse decimal arithmetic and actual
sum-compatible positions. The global inequality and both conjecture
statuses remain open; the precise unresolved lift assertion is recorded.
These are ordinary proofs and exact computations, with no new Lean theorem.

The [prime digit-sum audit](research/a398769/five-seven/prime-sum/README.md)
proves exact half and two-thirds prime-sum exclusion densities, independently
certifies the recovered trillion-length archive, and derives an explicit
signed power-saving bound with an insufficient exponent. With PR #21's
adjacent interval, documented consecutive exclusion reaches
1,000,002,000,000. The all-length `{5,7}` problem remains open. These are
ordinary proofs and exact computations, with no new Lean formalization.

The [trillion-length witness investigation](research/a398769/five-seven/trillion-witness/README.md)
independently excludes the next million odd lengths above a trillion,
checks 1,808 larger sampled lengths and all digit-sum-compatible positions
at 32 selected giant lengths. No witness or all-length proof was found.
The reported earlier trillion-length archive was unavailable; the new
interval is certified separately. These are exact computations and ordinary
proofs, with no new Lean formalization.

The [uniform-bound investigation](research/a398769/five-seven/uniform-bound/README.md)
proves the proposed quadratic valuation bound would close the `{5,7}`
subclass, gives uniform derivative control and a general Hensel reduction,
and quantifies the limits of specified degree-and-span rational-centre
estimates. General position thresholds retain their earlier
finite obligations. The valuation target remains unproved; all conjecture
statuses and whole-length coverage are unchanged. These are
ordinary proofs and exact checks, not new Lean formalizations.

The [three-deduction audit](research/a398769/five-seven/three-deductions-audit/README.md)
certifies the first depth-44 exception and restricted minus-line (E) through
`L<6*7^99`, excludes the closed strip `abs(12i-7L)<=L/10^9`, and excludes
the opposite line `12i-5L=+1`. These are position results; complete length
coverage and the open status of both conjectures are unchanged.

The [five-twelfths strip audit](research/a398769/five-seven/strip-audit/README.md)
excludes `abs(12i-5L)<=L/10^9` from full `{5,7}` witnesses and, with an
independently reproduced modular certificate, excludes every admissible
position on `12i-5L=-1` without a Fermat hypothesis. Complete length and
broad (E) coverage are unchanged; the wider conjectures remain open.

Lean proofs use the pinned toolchain and Mathlib dependency at the repository root.
The [Stage 2 counterexample restrictions](research/a398769/stage2/README.md) apply to all decimal digit lengths. The [Stage 4 reduction](research/a398769/stage4/README.md) treats numbers whose digits are all 3 or 9.

The [Stage 5 checkpoint](research/a398769/stage5/README.md) proves that a counterexample without a 7 uses only 3 and 9, and independently extends the finite search bound to `n < 10^24`.

The [two-five audit](research/a398769/five-seven/README.md) excludes position `i=3` at every length and proves that only finitely many `{5,7}` candidates remain. These analytic deductions are ordinary proofs; Lean checks the preserved at-most-two-fives and no-single-five restrictions. No numerical cutoff or complete `{5,7}` exclusion is claimed.

The [two-five follow-up](research/a398769/five-seven/settlement/README.md) independently excludes all lengths through 10,000,000 and proves all-length exclusions when the second-five position or its gap from the length is at most 395. The region where both grow remains open; these new results are ordinary proofs and exact finite computations, not new Lean theorems.

The [global follow-up](research/a398769/five-seven/global/README.md) verifies the limitation of fixed-modulus quotient tests and an exact two-quotient procedure for each length, correcting the supplied numerical bounds. It adds a seven-adic spacing lemma and a large digit-sum-only control. The subclass remains open; no global cutoff or new exhaustive interval above 10,000,000 is claimed.

The [effectivity investigation](research/a398769/five-seven/effective/README.md) proves uniform qualitative `v_7(F)=o(L)` and an effective all-length exclusion of the central strip `|L-2i|<=47`, with its finite obligation covered by the reproduced ten-million certificates. It also refines the exact quotient and digit-sum reductions. The full `{5,7}` subclass remains unresolved: no global effective cutoff or full witness is established, and the certified complete interval is unchanged. These are ordinary proofs and exact arithmetic, not new Lean formalizations.

The [proportional-position investigation](research/a398769/five-seven/proportional/README.md) verifies all five proposed proportional exclusions, strengthens the all-length midpoint strip to `|L-2i|<=179`, and excludes positive-width regions around `2/5` and `3/5`. It gives exact remaining ratio intervals and an explicit admissible family missed by the uniform rational-centre degree/height estimate. Both ten-million certificates were rerun; complete length coverage is unchanged, and no global cutoff, witness, or new Lean formalization is claimed.

The [digit-sum and depth investigation](research/a398769/five-seven/depth/README.md) audits an infinite family passing the full digit sum and the fourth power of seven, proves eight further forbidden prime divisors of the digit sum, and tracks exact bounded exponent representatives. At that stage the arbitrary fixed-depth construction and global effective cutoff remained unproved; complete consecutive length coverage remained through 10,000,000, with no new Lean formalization.

The [arbitrary fixed-depth audit](research/a398769/five-seven/fixed-depth/README.md) verifies the submitted theorem as written: every fixed positive seven-adic depth occurs exactly, with the full digit sum, at infinitely many odd lengths and actual positions in every open ratio interval. The two numerical examples and grid checks pass independent exact verification. The growing witness threshold at the same length, the all-length `{5,7}` subclass, and the full digit-1 conjecture remain unresolved. Inherited complete coverage is unchanged, including PR #12's one isolated excluded length; no new Lean formalization is claimed.

The [whole-length audit](research/a398769/five-seven/whole-length/README.md) strengthens this to infinitely many entire excluded lengths for each fixed maximum depth and each open position-ratio interval, including depth one via a checked choice of lift. Complete enumeration of both appendix lengths gives maxima four and seven. These are distinct from the earlier maximum-six isolated length and do not extend the consecutive certificate through 10,000,000. The all-length subclass and full digit-1 conjecture remain open.

The [high-depth position investigation](research/a398769/five-seven/high-depth/README.md), starting from merged PR #14, independently checks the unique bounded representative and zero-lift criterion. It proves that full-sum exponent CRT compatibility already stabilizes at the first depth with `T_k>L`, but obtains no bound forcing that representative to escape before depth `L-2`. Independent exact bounded diagnostics agree under ordinary and optimized Python. **No closing advance:** no global cutoff, full witness, added length interval, or new Lean formalization; consecutive coverage remains 1 through 10,000,000 inclusive.

The [early-rejection investigation](research/a398769/five-seven/early-rejection/README.md), starting from merged PR #15, independently reproduces both reported rows and certifies the stronger finite implication `9S|F => v_7(F)<K(L)` for every odd length 5 through 9,999,999. Complete power-cycle and linearized-lift/repunit implementations agree on ordered per-length digests under normal and optimized Python. A declared search of 2,768 structured lengths, including 2,721 beyond that interval, finds no counterexample. **No structural advance:** broad early rejection remains unproved, both conjectures remain open, and consecutive exclusion remains 1 through 10,000,000 inclusive. No new Lean verification is claimed.
