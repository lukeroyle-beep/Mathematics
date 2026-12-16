# A398769 research plan: 16–20 December 2026

Owner instruction, 16 December: produce and implement a plan aimed at removing
the remaining blockers to a solution by Sunday, 20 December. The final existing
review at 20:00 GMT (Greenwich Mean Time) is the reporting checkpoint. A solution
is a research objective, not a promised outcome. These priorities are research
judgement; the mathematical completion tests below are objective.

This plan supersedes the 24 December target and remaining discretionary
allocation in CHRISTMAS_FOCUS_20261211.md. Preserve any already committed blind
review, running calculation and unresolved verification/ownership event. Record
any substitution; do not add catch-up runs. Keep the existing 08:00/20:00 GMT
reviews, the single numerical worker, result-driven callback, shared research
locks, subscription-only operation, resource limits and independent review.
The 13 December pancreatic-cancer shared-worker amendment remains in force.
Mathematics retains first use; this plan does not restart a separate worker.

## Definition of success

Let P(n) and S(n) be the product and sum of the actual decimal digits of n.
Resolve the statement: every positive odd n with P(n)S(n) dividing n contains
the digit 1. Success is either:

1. An unconditional proof covering every residual family and every length,
   independently reviewed against the original statement; or
2. An explicit positive odd integer with no digit 1 and P(n)>0, with the full
   product P(n)S(n) dividing n, reconstructed and checked independently.

An ordinary proof and a Lean kernel-checked proof have different verification
statuses. State which has actually been achieved. No theorem may depend on an
unproved hypothesis, an unspecified effective constant, a missing finite
remainder, a changed physical digit position or separate P and S tests.
Finite searches, infrastructure and infinite *subfamily* exclusions do not
increase the existing whole-solution milestone score by themselves.

## Evidence baseline and limits

- Public campaign read at `53c0b92fa03bc32126cde0481630278c2ba51d42`.
- Latest served observation: 16 December 08:11:22 GMT; independently reviewed
  finding `2026-12-16-single-nine-gaps`, review completed 08:10:38 GMT.
  The observation was stale when this plan was prepared. It is not live Mac
  state. At that observation `cut-157-h4-t32-d81` was queued, not running.
- Latest mathematical supplement was read from the private Site source at
  `f1ee8393a4739bd7007f531c998a755d18261c55`, file
  `dashboard/reviews/2026-12-16/proof.txt`; its retained research source is
  `fb1a9bd035532f8fcb392f4e27b06145d5029171`.
  [Proof note](https://a398769-research.luke-royle.chatgpt.site/reviews/2026-12-16/proof.txt)
  and [independent controls](https://a398769-research.luke-royle.chatgpt.site/reviews/2026-12-16/independent-controls.json).
- The 11 December adversarial record reports general exclusion below 10^48,
  no-seven finite coverage through 101 digits, and the inherited two-five
  coverage through 1,000,002,000,000 digits. These are different domains.
  This turn does not claim to have replayed those long computations.
- One of five existing solution milestones is recorded. It is neither a
  probability of success nor an estimate of time remaining.

Before each review, reconcile newer local evidence with this baseline. Never
overwrite a newer result or repeat a calculation solely because this note is
older. Retain exact source, receipt, domain and review status for each claim.

## Complete residual map

After the inherited digit and parity reductions, every possible counterexample
has odd length and digits in {3,5,7,9}. The following three domains are disjoint
and cover the residual problem. The reduction to them must be included in the
final proof audit.

| Domain | First unresolved implication | A closing result |
| --- | --- | --- |
| A: only fives and sevens | The residual two-five word can still have one isolated, actual sum-compatible position with enough factors of seven. | Exclude the full two-five divisor at every actual position and length, or prove an explicit cutoff and verify the entire remainder. |
| B: no seven and at least one three or nine | Fives are eliminated by the inherited suffix/sum reduction, leaving arbitrary words in {3,9}. One-nine results do not cover several or an unbounded number of nines. | A uniform same-word three-adic deficit for every inventory, or another unconditional all-length exclusion. |
| C: at least one seven and at least one three or nine | Sparse mixed words and dense mixed words remain. A single 157-digit composition is only one slice. | A proof covering all mixed inventories, including sparse limits and the full sum/product multiplicities. |

For audit of the no-seven reduction: if a three or nine occurs, 3 divides n and
S, hence the number of fives is a multiple of three. Three or more fives force
the ending 375, contradicting no seven. Thus there are no fives. A word of only
fives is already excluded by the elementary restrictions. Recheck these steps
from the original digit predicate, including the short lengths.

## Work packages and decision tests

### A. Actual-position two-five obstruction

Use the existing exact reduction with S=7L−4 and
F=7·10^L−18·10^i−25=9n. The full target is
225 S 7^(L−2) not dividing F, for each admissible odd L and the same physical
position 3<=i<L, i=3 modulo 6. In the power-of-three sum family retain the
actual sum-selected position. The carry must fail by the established deadline;
equality at valuation L−2 passes that prime-power condition.

First test whether the proposed argument uses sum compatibility in an essential
way in the coprime case gcd(L,i)=1. If it works equally without that premise,
challenge it with the retained high-lift controls before investing further.
Try one actual-position descent or carry inequality. A radical inequality is a
separate possible route only if proved for the precise required triples; Baker's
conjecture is not an available theorem. Deliver an exact lemma with hypotheses,
proof or counterexample, and a quantified remaining gap. More named exponents,
neighbouring-length exclusions and a count bound allowing one exception are not
completion tests. Do not reopen the retired exponent sweep.

### B. No-seven branch, including multiple nines

For b nines in length L, write n=3m. The original target is
3^(L+b)(L+2b) dividing m. Begin with the 16 December one-nine note, where
L=3^a−2 selects at most one physical position. Its two quotient residues agree
if and only if the full divisor passes. The proved minimum gap *when they
disagree* leaves equality open. The next lemma must force non-equality, or give
an effective length cutoff; re-establishing the gap or showing agreement is
rare does neither.

Use the actual physical controls L=25,79,241,727. Keep the zero-difference case
in the domain of every inequality. Check whether a proposed sign, order or
carry rule survives those controls and exact endpoint cases. A numerical
failure stops that proposed rule immediately. Do not replace the actual index
by a freely lifted representative.

Reserve a separate investigation for b>=2, including unbounded b. Any
determinant or sparse-expression estimate must be applied after cancellation
at the correct residual precision. Require a covering argument over all
background digit positions. A successful one-nine proof earns its own scoped
entry and does not close Domain B.

### C. Mixed-digit structural restrictions

Let a=c3+2c9. Require S|n and 5^c5 7^c7 | n/S on the same word, and seek the
strict deficit v3(n/S)<a. A stronger fractional deficit may be explored but
must not be assumed. Separate a>=delta L for a fixed stated delta>0 from the
sparse complement. A density theorem with no coverage of the complement is
incomplete. In a seven-dominated argument retain the other prime requirements.

Review the new sparse-family proof and its independent checks under
`../reviews/2026-12-16-sunday/sparse-mixed.md`. Its target is exactly one digit
from {3,9} and 9|L, 27 not dividing L. Seek a generalizable local-position
restriction; do not present that subfamily as the mixed solution.

Allow the already assigned 157-digit comparison to return through the existing
worker and verifier. Its next use must derive a structural restriction or
falsify a proposed explanation. A partial interval match is not a legal word.
Do not repeat geometry, strengthen an already empty test, or run a sequence
of easier exclusions. After two empty follow-ups, return to proof review as
already required by RESULT_DRIVEN.md. Before another diagnostic, write down
two rival predictions and the different proof decision each outcome would cause.

### D. Independent challenge and integration

Use a fresh reviewer for every substantive proposition. Have the reviewer
derive the original divisor and index range independently before reading the
proponent's conclusion. Challenge zero, equality, endpoints, short words,
prime overlap and missing families. Preserve the separate-divisibility trap
357937935933375 and valid positive controls containing 1, including 111.

For a candidate counterexample use two digit-extraction implementations,
including repeated quotient/remainder extraction. Record exact digits, length,
counts, P, S, n modulo PS and integer quotient. A timeout or evidence limit is
unresolved. For a universal proof audit its entire dependency graph and every
finite remainder. Formalise a stable decisive lemma if it helps validation;
do not spend the final day formalising a result that leaves the same blocker.

## Allocation of the remaining existing reviews

All times below are GMT. These are leads within existing slots, not additional
invocations. Keep previously committed blind stages intact and record a swap
if the current trial calendar differs from its target start.

| Date/time | Lead and required output |
| --- | --- |
| Wed 16 Dec 20:00 | Reconcile today's proof and numerical return; finish the protected shared-reduction audit. Adopt the full three-domain ledger and decide whether the sparse-family lemma is accepted. |
| Thu 17 Dec 08:00 | Multiple-nines/no-seven coverage: produce a precise lemma for b>=2 or document the first obstruction to uniformity. |
| Thu 17 Dec 20:00 | Independent synthesis of the existing seven-day trial. Select at most two strongest proof mechanisms; reject those with a known counterexample or no closing implication. |
| Fri 18 Dec 08:00 | Actual coprime two-five position: one proof attempt using the full sum constraint, with an explicit success/falsification result. |
| Fri 18 Dec 20:00 | Mixed dense/sparse coverage: seek a transferable deficit or position theorem, retaining the same word and the missing sparse complement. |
| Sat 19 Dec 08:00 | Best surviving one-nine or uniform no-seven argument; target the equality case, not another gap estimate. |
| Sat 19 Dec 20:00 | Integrate strongest accepted result; trace every remaining domain and retire failed approaches. Freeze any proposed complete proof for independent audit. |
| Sun 20 Dec 08:00 | Independent adversarial review of the complete candidate or strongest partial theorem. Repair only identified substantive gaps. |
| Sun 20 Dec 20:00 | Final evidence-backed verdict: solved by proof, refuted by explicit counterexample, or open with the exact remaining implications and accepted advances. Publish through the existing private Site path. |

If no complete argument exists on Saturday evening, Sunday remains a rigorous
review and research checkpoint. Do not rename a partial result to meet the date.
Every slot may advance a better supported closing argument when new evidence
justifies the change; log why and keep coverage of the other domains explicit.

## Experiment admission and stopping

Before computation record the exact finite inputs, full/relaxed predicate,
physical positions, two possible outcomes, independent checker, positive and
negative controls, and resource estimate. Use an already approved method or
the existing reviewed source-release process. Preserve the 4 GB memory ceiling,
eight aggregate worker-hours per rolling day, 30-minute chunks and all current
host checks. No extra paid compute, providers, schedules or autonomous workers.

After two visits using the same mechanism without a stronger implication,
switch mechanism. A test whose every outcome leaves the same proof decision is
not admitted. Stop ordinary progress on a credible witness, discrepancy or
failed verification and reconcile the evidence. Never clear a hold to meet the
deadline. Do not occupy a model session while merely awaiting the next review.

## Implementation and adoption receipts

Cloud preparation can publish reviewed source, proof notes and an immutable
research request. It cannot manufacture a native Mac cycle, install a local
receiver, change local pause state or mark a task applied.

The native controller reads this plan through AUTONOMOUS.md after it adopts the
new source. At the next normal review, retain the exact fetched commit, this
plan's digest, actual native cycle/turn and independent disposition. Reconcile
current work before changing its next uncommitted priority. Publish a dated
adoption receipt separately from mathematical findings. Repository publication
alone is not evidence of Mac adoption.

The scoped request channel in `../research-controls/` is a staged bridge for
Mathematics and pancreatic-cancer research only. Its bootstrap must complete a
harmless canary and return a genuine Mac acknowledgement before being described
as operational. It does not add arbitrary command execution or an immediate
emergency-stop facility. The numerical worker remains network-free.

## Final deliverable

On 20 December record the exact verdict, independently accepted statements,
source and verification receipts, which of A/B/C are closed, and the first
unsupported implication in every open family. State whether native adoption and
the writable request canary were actually observed. Preserve the distinction
between submitted requests, applied operational actions and proved mathematics.
