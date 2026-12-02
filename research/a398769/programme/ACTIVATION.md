# Observed continuation — 2 December 2026, 08:53 GMT

Historical activation receipt. The later subscription-policy amendment in
[CONTINUATION.md](CONTINUATION.md) removes the 20% reserve; the observations
below describe the earlier snapshot and are not current runtime status.

The deterministic campaign is enabled and has completed its first independently
verified generated batch. The worker is currently **idle between scheduled
wakes**, with five eligible compute batches (1615,1621,1627,1633,1639), each
with a required verifier. It is not paused. The existing LaunchAgent remains the
only scheduler, at900 seconds; its actual next wake timestamp is not exposed.
No further prompt, PR or merge is needed for these ordinary jobs or qualified
refill within the reviewed template.

Published executable snapshot:
`26705f52e33bf0f5883342468c7faf6fc8f0ccee`, campaign
[PR #33](https://github.com/lukeroyle-beep/Mathematics/pull/33), draft and unmerged.
Later documentation/evidence checkpoints on that branch do not change this
immutable runtime revision. Main remains the recovered PR32 merge
`bd164ed8afd487a0af5a0a9a1a9bc8bc19f36234`.

## Actual launch and result

The same user LaunchAgent initiated dispatch through RunAtLoad on2December
**08:44:48 GMT** after the reviewed cutover. It deterministically refilled the
empty queue to six eligible batches, claimed1609 and ran its separate verifier.
The attempt closed on **08:51:18 GMT**, charging389.871 seconds including the
workflow and verification; coordinator overhead is separately charged.

At a1609, the unique actual position is coprime to L. Its actual ternary
increment is k=100, K=468, and j5=1395>K. The independent original-block checker
finds first failed depth3, hence v7(F)=2<L-2. This excludes this named family
member. The full same-position non-seven condition is checked. It is an already
known obstruction signature, so the plateau counter is1. It neither falsifies
H nor advances the universal carry deadline.

[Certificate, verifier, input and log](evidence/continuation/first-new-batch/manifest.json)
and [final live status](evidence/continuation/live-verified-status.json) retain
exact source/environment/specification hashes. With the explicitly reconciled
263-member base inventory, this one additional verified member makes264 named
exponents31..1609 step6:85 class misses,179 actual positions, histogram
{1:155,2:20,3:3,4:1}. This is a union of enumerated certificates, not inference
from a maximum. The base inventory stays immutable; see the separate
[addition record](evidence/continuation/post-activation-inventory.json).
B=1,000,002,000,000 inclusive is unchanged. All broader conjectural targets
remain open; no new Lean result is claimed.

## Demonstrated versus configured

Observed live: published exact-source cutover; old snapshot/result/job/attempt
preservation; actual LaunchAgent launch; deterministic six-job refill; one
completed independently verified new batch; assessment of its known signature;
persistent2-call model ledger; current healthy household probes and resource
measurements. All original limits, environment and service fingerprints matched.

Demonstrated in isolated tests: successive below-two refill toward six across
completed batches and restart; duplicate prevention; orphan-spec recovery;
model-trigger deduplication; daily/weekly/review-slot budget enforcement; pause
and allowance refusals; malformed/false certificate rejection; immutable review
binding; queued-provenance migration refusal; retained peer locks after parent
exit; stale descendant ownership refusal after explicit resume; status-probe
interruption cleanup.44 normal tests and19 optimized tests passed.

Not observed in production during this session: a later900-second interval wake,
a second refill after five more completions, a real crash or resource exhaustion,
a plateau/domain retirement, or a model-trigger event. Those paths are tested
or configured, not claimed as live research outcomes. RunAtLoad is an observed
scheduler launch, not an observed later periodic wake. Unattended reasoning is
**paused**, not operational: there is no verified model-specific bounded debit
allocation preserving the20% subscription reserve. The live89% weekly sample is
insufficient to remove that hold.

## Resource/model accounting and retained controls

At08:53:06 GMT the rolling24-hour worker charge is460.313 seconds (7.67 minutes),
including measured commissioning and coordinator overhead. The original487.589
workflow seconds and600-second commissioning charge remain in history outside
this window. Peak sampled research RSS in the new live batch was158.22MB;
free storage remained above43GB and programme output was about2.1MB. Household
checks remained healthy. These are sampled thresholds, not hard OS guarantees.

The adopted limits are unchanged: one single-threaded numerical worker;
8 aggregate worker-hours/rolling24h;30min/chunk inclusive of verification and
coordination;4GB sampled research RSS;30GB free;2GB programme output;
checkpoints no more than60s apart while progressing. Partial-row interruption
may restart that row. Existing health, ownership, stop and explicit-resume
policies are preserved. Migration journal and consistent pre-cutover DB/config
backup remain under the runtime's migrations directory; never reset budgets by
restoring an older database.

Two additional model invocations used the actually observed gpt-6-astra through
collaboration.spawn_agent, reserved before launch and persisted at cutover:
implementation/reconciliation651.32s and independent review871.81s. No calls
remain active. Both are below20min;2/24h is now used, within4/7d, with the review
slot consumed by the independent review. There were no hidden delegates/retries,
paid API calls or local-model judgement. The current user-initiated entry session
is recorded separately. Future unattended reasoning remains held regardless of
rolling-call expiry until a supported allowance allocation can protect20%.

PDAC remains untouched, paused for postflight_health; its model hold and known
cleanup issue remain. Mathematics retained exclusive operation throughout.
No outside-mandate authority is required for the five queued jobs. The outstanding
capability decision is a reliable supported subscription-reserve allocation,
not permission to spend or to weaken the reserve. No automatic merge occurs.

## Reproduce and inspect

Runtime: `/Users/lukesmacminim41/Research/runs/a398769/`.
Worktree: `/Users/lukesmacminim41/Documents/ChatGPT/Mathematics/a398769-campaign`.
Use `control status` for fresh deterministic status; see CONTINUATION.md for
budgeted test commands and HANDOVER.md for retained six-batch reproduction.
The mathematical proofs, reviewed implementation, finite certificates and live
operating observations remain separate evidence classes.
