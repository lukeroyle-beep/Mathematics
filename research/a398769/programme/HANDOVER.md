# Reconciled six-batch handover — 2 December 2026 (GMT)

This is the completed finite-programme handover, recovered before continuation
activation. The original [startup receipt](evidence/startup.json) remains
unchanged historical evidence; its two-completed-batch state is not the final
state. Current main was fetched at `bd164ed8afd487a0af5a0a9a1a9bc8bc19f36234`
(PR #32 merged), with no later main commit at this recovery. The retained
executable snapshot is `2f9bb49467d1ee936d96878e695b530b1f07b8da`; the former
programme worktree at `7dc3b5c` contains the later startup documentation.

All six compute batches and six dependent verifier jobs completed and are
independently verified finite results. No depth-capped candidate survived,
no counterexample was found, and no theorem or Lean status was promoted.
The final batch closed on **29 November 2026 at 14:34:07 GMT**.

| Batch | Exact finite inputs | Completed GMT, 29 Nov | Workflow seconds | Outcome |
|---|---|---|---:|---|
| denominator-table | 296 exponents, 31..1801 step 6 | 13:23:04 | 4.131 | Exact sufficient denominator caps; coprime case not excluded by that bound |
| overlap-small | lengths 1,3,5,7; 17,476 words | 13:26:07 | 6.701 | No full-product witness |
| overlap-nine | length 9; 262,144 words | 13:41:14 | 7.039 | No full-product witness |
| carry-reproduction | 31..151 step 6, 21 members | 13:56:20 | 4.770 | 15 actual-position exclusions; 6 class misses |
| carry-frontier | 1231,1579,1597,1603 | 14:18:59 | 457.916 | Four actual-position exclusions, valuations 4,1,2,1 |
| mixed-suffix | widths 1..9 | 14:34:07 | 7.032 | One suffix per width 1..8, none at width 9; reproduces inherited necessary restriction |

Closed workflow charges are 487.589 seconds, plus the preserved 600-second
commissioning reserve. They are historical charges, not a new reservation.
The 2 December baseline rolling-24-hour charge was zero because that work
was outside the window. Original counters were not erased. The queue was
idle because the original finite assignments had ended; no live host-health
claim follows from its last 29 November health sample.

## Evidence reconciliation

[The retained reconciliation](evidence/continuation/six-batch-reconciliation.json)
binds all six complete input lists, 335 certificate rows, six independent
verifier receipts, environment and source manifest. All copied result bytes
match the fresh 2 December review's recorded hashes. Envelopes, input
specification digests, complete row counts, verifier-to-producer links and
provenance were checked again without redoing expensive representative
construction or earlier searches.

[Exact retained replay commands and outputs](evidence/continuation/retained-independent-replay.json)
record the 2 December reviewer replaying all six independent verifiers and
controls. They also record a standalone arithmetic check importing no
programme code for all 296 denominator endpoints and all four frontier
candidates. This is retained prior execution evidence, not a claim that it
was rerun in the continuation session. The
[prior evidence record](evidence/continuation/review-20261202-evidence.json)
and [review outcome](evidence/continuation/review-20261202-audit.json) are
preserved; references to PR #32 being unmerged in that historical review
were superseded by the later live Git fetch.

## Exponent 1603

For `a=1603`, `S=3^1603` and `L=(3^1603+4)/7`, the
[certificate](evidence/continuation/six-batch/results/carry-frontier.json)
contains the exact eligible second-five position `s`, independently recovered
by the [verifier](evidence/continuation/six-batch/results/carry-frontier-verify.json).
It satisfies `3<=s<L`, `s=3 mod6`, `s=33 mod42`, and `gcd(L,s)=1`.
The exact-order and odd-representative argument makes this the sole eligible
position; the independent original-block calculation gives `n mod25S=0`.

The original predicate requires `P(n)S(n)|n`, with
`P=25*7^(L-2)`. Since this length has `L-2>=2`, **49 divides P** and hence
49 would have to divide n. But `n mod49=35`, while `n mod7=0`.
Therefore `v7(n)=v7(F)=1<L-2` and this individual member is excluded.
Equivalently `F mod49=21`; nine is a unit modulo49, so the factor-nine
conversion does not change this valuation. No separate-divisor shortcut is
used. Certificate payload hash is
`f515290343d90ef8f808d094baf31b1eebcfa682788f074ecec9b22e1fee84c8`;
its verifier payload hash is
`9125b682aed781c26f1a58a7fff4939b299cd280fcb96b224a0346ae9cfbcf6d`.

## Actual named-family inventory and unresolved targets

[The inventory](evidence/continuation/named-family-inventory.json) constructs
an explicit union from certificate rows and compares overlapping rows.
It contains exactly **263 members, a=31,37,...,1603**, without gaps in this
exponent progression: 85 class misses and 178 actual positions. Their
valuation histogram is `{1:155, 2:19, 3:3, 4:1}`. The original 256 paired
rows cover through1561; the next records supply1567,1573,1579;
PR #31 supplies1585,1591,1597; the programme supplies1603. The next unchecked
member of this named progression is1609. The `a=25` positive control is
outside the stated `a>=31` family inventory and is not silently counted.

This exact list, not the largest exponent, establishes the named-family
coverage. None of it changes the consecutive **whole-length endpoint
B=1,000,002,000,000 inclusive**. Individual exclusions, the all-member
power-three question, unrestricted two-five exclusion and the full digit-one
conjecture remain distinct. The universal carry deadline and coprime-position
obstruction remain open. Existing conditional denominator and constant-run
proofs remain valid on their stated domains.

The [threshold audit](THRESHOLD_AUDIT.md) independently establishes the
improved sufficient analytic start1561 in a dated addendum. Historical1585
proof text and receipts remain intact. This housekeeping does not resolve O1/O2.

## Reproduction

From the repository root, the inexpensive retained-evidence check is:

```sh
python3 -B research/a398769/programme/evidence/continuation/check_retained.py
python3 -O -B research/a398769/programme/evidence/continuation/check_retained.py
```

This validates integrity, exact input/receipt links, the enumerated inventory
and exact threshold comparisons. It does **not** claim to replay independent
mathematical checks. The retained replay packet includes the exact commands
for those checks; any requested rerun must go through the programme's shared
worker budget and health/ownership gate. Full historical searches and Lean
builds are not prerequisites for this reconciliation and were not repeated.

The shared operating decision from 2 December remains exclusive Mathematics /
PDAC operation. PDAC's `postflight_health` pause and unprotected-subscription
model pause remain intact. Its separately reported descendant-cleanup defect
is not authority to modify PDAC. See the continuation operating documents for
the subsequently activated mathematics snapshot and current lane states.
