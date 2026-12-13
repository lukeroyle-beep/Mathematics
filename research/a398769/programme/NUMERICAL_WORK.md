# Numerical work at each scheduled review

Between reviews the [verified-result handler](RESULT_DRIVEN.md) also
develops, tests and assigns finite programs. Read its latest receipts and
consume any returned blocker before planning further work. Check active
assignments before interpreting a quiet inbox. Preserve the distinction
between commissioning, automatic result and scheduled assignments.

The native controller owns the research plan. The existing dispatcher is the
only consumer. Use the current programme authority without routine approvals.
The queue contains only admitted work. The offer in the feedback inbox describes
a possible next step and cannot start computation on its own.

## Operating the loop

1. Start the regular review as in AUTONOMOUS.md. Read the current handoff,
   supervisor, worker and feedback inbox. Claim all pending events. Read
   `numerical` alongside `events`. Re-read after every returned computation
   and after activating a new source. Check the full producer and verifier
   pair, the parent decision, the exact predicate, failures and prior work.
2. **Ready.** Evaluate `numerical.draft` against the current question. Use
   its exact event and installed specification. Check that either outcome
   changes a proof decision. Submit this decision for independent review in
   the current cycle. Include the completed reservation's `review_event`,
   decision digest, installed revision and manifest digest in the independent
   receipt. Resolve the event with `assign`. When also recording a finding,
   record that reviewed finding first and bind its id and digest in the
   decision and receipt. The finding and decision must use the same source.
   Process the offered event first when multiple unrelated items are pending.
3. **In flight.** Preserve the active pair and its checks. Resolve unrelated
   evidence as usual. Only a quiet input can wait for a registered unfinished
   job. Use the existing worker's normal wake. Do not start another consumer.
4. **Develop.** Examine the verified return and the previous design. Compare
   at least two candidate tests of the first missing implication, including
   a different method if the current one stalled. Use retained evidence to
   discard redundant tests. Select a decision that could change the route.
   Implement the smallest useful bounded experiment in this review. Include a
   closed specification constructor and validator, a producer and separate
   arithmetic verifier, literal controls, checkpoint and interruption tests,
   a source-bound admission rule in numerical_work.plan, the Site allowlist,
   evidence checks and display tests. Re-evaluate the original data and
   predicate independently. Prefer new information to a larger range.
5. Test candidate code through maintenance.py tests and optimized-tests under
   the usual lock, including false certificates, prior evidence, replay and
   budget boundaries. Confirm the importer rejects altered inputs. Obtain
   independent review of the exact source, controls and deployment candidate.
   Use the normal campaign publication and activate.py procedure, with the
   Site registry ready. Re-read the inbox, review the new source-bound
   assignment and resolve it in this cycle. Reuse a review only if it actually
   covers every exact artifact. Preserve review reservations and the 20-minute
   limit. Keep protected blind reviewers isolated until their first return.
6. **Hold or no qualifying experiment.** Preserve all stops. Diagnose and
   repair recoverable problems within authority. If assignment is still
   blocked, record `numerical_blocker` in the reviewed reason or defer decision.
   Give each field a concrete explanation of 12 to 800 characters.
   Use `candidate`, `domain`, `predictions`, `controls`, `verifier`,
   `stop_rule`, `blocker` and `next_step`. Set the next question to the
   unresolved issue. An available experiment requires assignment or a reviewed
   deferral. Record a new diagnosis or test if a proposed method remains
   blocked. Revisit it automatically at the next review.
7. Resolve returned events before finish. Publish the checked results and
   decisions on the existing private Site. Preserve the prior schedule, scope
   and scoring. For end-to-end verification retain the actual native trigger,
   decision, assignment generation, worker attempt, certificate and verifier
   hashes, the next Codex decision on that result and the deployment readback.
   Attribute setup to commissioning. Only a scheduled decision is evidence of
   scheduled assignment.

## First experiment

The [retained projection](../reviews/2026-12-11-adversarial/masks/NOTES.md)
uses one five and one seven, digit sum 1125, b = (373 − L)/2 nines and
L − b − 2 threes. The original divisor D = 4375·3^(L+b) forces the ending
9375 by the 625 test on all four-place endings. Variable digits equal three
plus six times a decimal mask digit. Write

    n = C + 60000 X,   C = 30000 R_(L−4) + 9375,   R_j = (10^j − 1)/9.
    M = D/1875,   Y = −(C/1875)·32^(−1) mod M.
    X = U + 10^t (10^115 K + V).

U has t = 24 places for L = 155 or t = 26 for L = 157. K has 12 leading
places, V has 115. All widths count leading zeroes. The 127 high places
are fixed throughout. A mask with r = b − 1 − weight(U) − weight(K)
remaining nines needs 0 ≤ r ≤ 115 and

    V ≡ (Y − U)·10^(−t) − 10^115 K mod M,
    R_r ≤ V ≤ 10^(115−r) R_r.

These inclusive bounds give the least and greatest binary decimal masks
with that weight. A residue inside can still have a forbidden digit. The
producer splits the t + 12 independent choices in half. Each nonnegative
rank determines a unique pair (U,K). A sorted modular range query retains
every possible middle value from 0 through R_115, including wraparound.
The exact weight interval is applied to every retained pair. Each interval
has at most one middle lift because R_115 < M. Every eligible word occurs
once. The sum over low and high weights equals binomial(L−4,b−1).

The verifier starts with the original digit product and sum. It takes literal
leading digits and the least significant suffix places together, and joins
them to the remaining suffix places. Removing 625 gives the congruence
for the literal middle W modulo D/625. Both lifts of the two reduced
summands are tested. The middle must satisfy W ≡ 3 mod 6 and lie between
the smallest and largest literal arrangements of its remaining nines.
This is equivalent to the mask interval since W = 3 R_115 + 6 V.
A proposed witness always needs both original-digit tests. Stop for review
on any discrepancy or true full-divisor hit.

- At 155 reproduce [the complete baseline](../reviews/2026-12-11-adversarial/masks/low.csv),
  16,777,216 low masks, 107801604682176811844064421003985237000 words and
  zero hits. Test every surviving interval for exact decimal membership.
- Only after verified calibration, test 157. One confirmed surviving interval
  retires the shortcut, even if its middle fails a subsequent digit test.
  An exhaustive empty result excludes just this composition.
- Only on the latter return, ask if seven is essential. Keep the same
  positions and remove seven from the modulus. The middle interval still
  fits inside one period. A survivor here shows where the weaker necessary
  filter loses the exclusion. An empty result directs work to the obstruction
  from three with the forced suffix. Never infer a witness from the filter.

Use one worker, at most 2^19 entries in each half, under the existing
1,800-second chunk, 4 GB sampled RSS and 60-second checkpoint policy.
One length is one checkpointed value. An interrupted value may restart.
The producer and verifier poll during enumeration. Controls include occupied
intervals, an empty interval, wraparound, both endpoints, a planted literal
match, and the standard positive and separate-divisor negative tests.
