> Current authority: [AUTONOMOUS.md](AUTONOMOUS.md), 2 December 2026. Twice-daily native Codex supervision and Site publication supersede the manual reasoning gates and old model-call ceilings below. Mathematical obligations and evidence remain unchanged.

# Current mandate: 2 December 2026

[CONTINUATION.md](CONTINUATION.md) is the current standing mandate and operating contract.
[HANDOVER.md](HANDOVER.md) reconciles all six verified original batches. The
29 November text below is preserved as historical instructions; its six-batch,
no-replenishment and mandatory-new-session restrictions are specifically
superseded by the dated mandate. All other protections remain in force.

---

# A398769 bounded local research programme

Approved mandate: Luke's implementation mission, 29 November 2026 (GMT).
Source baseline: main `613f34cc6d801e84a293ae6da26279765602b353`, PR #31.
Five queues share **one** worker, one dispatcher and one persistent budget.
Zero autonomous model calls and £0 additional dependencies/compute. A later
user-initiated reasoning session owns new arguments and changed directions.

## Exact problem and evidence boundary

For positive odd n, S is its decimal digit sum and P its digit product.
A counterexample has no 1, P nonzero and **PS divides n**. Separate P and S
tests do not suffice. The Stage 2/5 reductions leave odd lengths over
{3,5,7,9}, at most eight fives, and only {3,9} when no 7 occurs.

In the residual {5,7} family, L is odd, L>=5, and the other five has actual
position i in [3,L), i=3 mod6; the units position is zero. Then
S=7L-4, P=25*7^(L-2), F=9n=7*10^L-18*10^i-25, and the exact condition is
**225 S 7^(L-2) divides F**. Every full-sum and seven-power test is at that
same i. Equality v7(F)=L-2 qualifies. The programme never substitutes a
different root or drops the factor 9 from the sum condition.

See [LEDGER.md](LEDGER.md) for obligations and [BASELINE.md](BASELINE.md) for
inherited evidence. A completed process, verified finite result, reviewed
ordinary proof and Lean theorem are different statuses. Jobs cannot edit
the ledger or mark a conjecture proved. A surviving depth cap is unresolved.

## 1. Analytical number theory

**Mandate:** seek effective exclusions on explicitly stated domains.
**Immediate question:** where does the inherited bound
t<312000 q^3(a+20)^2 beat L-2 for a=31+6u, S=3^a,
L=(3^a+4)/7, q=L/gcd(L,s_a)? Its hypothesis is an actual, sum-compatible
position in this family; it does not apply to arbitrary {5,7} lengths.

**Task:** `denominator-table`, all 296 exponents 31..1801 step6. Compute
the largest integer q with 312000 q^3(a+20)^2<=L-2 and the exact large-a
corollary comparison. Independent binary cube roots check both endpoints.
Dependencies: O1 and PR #30 COMMON_FACTOR.md / PR #31 COROLLARY.md.
Evidence: full finite table, certificate and verifier receipt.
**Stop/decision:** no extrapolation; identify insufficient coprime q=L
region. A better constant, a uniform height estimate or a coprime argument
requires a reasoning task, not automated fitting. This queue awaits that
reasoning after its fixed table.

## 2. Alternative proof discovery

**Mandate:** use exact formulations to propose testable structural lemmas;
consult [FAILED_APPROACHES.md](FAILED_APPROACHES.md) first.
**Alternative formulation:** with g=gcd(P,S), M=lcm(P,S),
PS|n iff M|n and g|(n/M). Indeed PS=gM, so the equivalence follows by
integer division. Equivalently, after P|n, require S|(n/P). This is an
elementary ordinary derivation, not a Lean theorem or a conjecture proof.
The naive candidate lemma “separate divisibility suffices” is false; the
repository's 357937935933375 is an explicit negative control.

**Tasks:** `overlap-small` and `overlap-nine`, exhaustive words at lengths
1,3,5,7 and9. Compare separate/full passes, first spurious word and missing
factor g/gcd(n/M,g). The verifier separately computes S/gcd(n/P,S) and
enumerates words by integer ranks. It also checks the Stage4 n=3m map on
every {3,9} word. O4 is the dependency.
**Competing possibilities:** common-factor deficits change with length or
retain a small set. Either result is finite evidence; only a new proved
restriction on overlapping valuations would change the global obligation.
**Stop:** lengths above9 and new templates require reasoning. No inference
of a universal finite pattern is permitted.

## 3. Computational discovery

**Mandate:** answer targeted questions about actual positions and carries,
not maximize a search endpoint. O2 supplies the exact remaining deadline.
**Tasks:** `carry-reproduction` covers the first21 named exponents31..151.
`carry-frontier` selects deepest retained a=1231 (valuation4), a=1579
(in-range seven root but wrong ternary increment in PR31), endpoint1597,
and the first untested1603. This is a deterministic selection, not a
statistical sample. Sparse F arithmetic reconstructs the actual ternary
position, then checks powers of7 through64. A different original-block
calculation reconstructs the position and checks n mod25S and the first
failed7-power. No full giant decimal word is materialized.

**Competing possibilities:** class miss, actual position with early
valuation failure, or actual depth64 survivor. A survivor becomes a compact
reasoning handoff; a first failure only excludes that named member when its
depth is <=L-2. Reproductions remain labelled reproductions. The a=1603
diagnostic can add one named exclusion, not a consecutive-length interval.
**Stop:** no follow-up beyond1603, no automatic cap increase, no theorem
promotion. The one-step/carry deadline remains a reasoning obligation.

## 4. The wider conjecture

**Mandate:** identify transferable restrictions for the full {3,5,7,9}
alphabet, keeping it logically separate from the two-five subclass.
**Question/task:** `mixed-suffix` lists every width-k suffix in the alphabet
divisible by5^k, k=1..9, and its number of7s/5s and sum mod9. Enumerating
2^k multiples is cheap; the independent verifier enumerates all4^k words.
If a full candidate has >=k fives, this suffix condition is necessary
because 5^k divides10^k. Empty rows exclude that many fives at all lengths;
nonempty rows constrain only suffixes, not whole-number digit sums.
O3/O5 and Stage2/5 are dependencies. k=9 reproduces the established bound.
The Stage4 identity check in workstream2 covers the separate {3,9} domain
without rerunning or extending its 75-digit historical search.
**Stop/decision:** inspect possible additional constraints from the exact
lists. A proposed cross-prime or prefix restriction needs new reasoning.

## 5. Independent verification

**Mandate:** corroborate every substantive batch through different arithmetic
or enumeration, preserving complete finite coverage and provenance.
Each of the six specifications has a dependent verification job. Outputs
remain `completed-unverified` until that job verifies them. Representative
controls include two nonzero original-predicate successes, separate-divisor
and factor-nine traps, direct literal two-five words, and the a=25
seven-power survival control. Essential checks use explicit exceptions
under ordinary Python and `python -O`; altered hashes and rehashed false
mathematics must both fail. A same-code rerun is only reproducibility.

One focused independent implementation/acceptance reviewer is used. This is
not a new review of every inherited proof. No new Lean result is planned;
the existing toolchain is not installed/upgraded and no cache is downloaded.

## Execution and decision budget

The six [specifications](specs.json) are the complete approved finite seed
queue; each expands only to its listed values and one verifier. Each batch
has a shared 30-minute maximum including its verifier. One worker remains
the configured limit after the pilot; there is no automatic increase to2.
All verified jobs are skipped on future wakes. No unlimited parameter
generation, model scheduler, source pull, commit, PR or message occurs in
the background. Empty queue => idle with a reasoning handoff.

Every result is scoped by its input list. Values, rows and checksums are
ordered; missing cases reject the certificate. No time-limited computation
is an exclusion. Review significant evidence and any new arguments in Git
during a later user-initiated session. Runtime reports are not canonical
proof claims.
