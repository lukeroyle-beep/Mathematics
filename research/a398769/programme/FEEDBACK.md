# Result-to-successor custody

Protocol1 is enabled only by the reviewed immutable snapshot activation. The
native08:00 and20:00 controller owns reasoning; the existing900-second dispatcher
owns all computation. No model API, second worker or new paid service is added.

The [verified-result callback](RESULT_DRIVEN.md) uses the same assignment,
verification and feedback ledger. Its trigger is `result`. It cannot count
as a scheduled review or acquire a publication claim.

At each scheduled cycle, use `supervisor feedback-inbox --cycle ID`. It captures unresolved
legacy research requests, independently verified successor results, failed or
blocked successor jobs, and due reconsiderations. Each event has a content
identity. Claim it with `claim-feedback --cycle ID --event HASH`. A claim can
move only after the previous recorded native controller has ended; elapsed time
alone cannot release it. Native recovery retains the old event and owner history.

Resolve with `resolve-feedback --cycle ID --decision FILE --review FILE`.
The exact decision contains id, event, action, rationale, source_revision,
evidence, specification, finding, wait_for and next_question. Evidence uses
pinned mathematics URLs. Under [the numerical protocol](NUMERICAL_WORK.md),
read the numerical offer returned alongside the events. For every reviewed
decision include the completed reservation's `review_event` in its receipt.
An assignment can also cite a fresh reviewed finding from this cycle. For an
idle scheduled decision that cannot assign, include the reviewed
`numerical_blocker` in the exact decision before hashing. Actions are

- `assign`: a fully registered template bound to the installed source and
  environment. An accepted independent review binds the exact decision and
  installed manifest. The decision, event resolution, compute/verify pair and
  generation link commit together. Files written before a crash are reusable
  only if identical. Existing jobs and scientific identities cannot be reset.
- `reason`: bind a completed independently reviewed finding and its exact hash.
  Close that input and retain a concrete next question for the next quiet
  controller cycle. A completed reasoning step is not repeatedly reopened.
- `defer`: identify the specific missing implication or operational blocker,
  with independent review and an explicit next question. It becomes due at
  the next scheduled controller review; no new user prompt is required.
- `wait`: only for a quiet cycle with an existing unfinished feedback assignment.
  It cannot acknowledge new evidence. It requires no new model review.

`finish` synchronizes new results and rejects every pending/claimed event and
any cycle without a concrete disposition, regardless of its requested outcome.
A finding or Site update alone cannot satisfy it. Results arriving after finish
remain available to the next scheduled inbox. Do not interpret a missing record
as success. `status` displays pending events, decisions and assignment lineage.

The protocol cannot make a model invent a proof. A scientifically blocked route
must remain explicit and be reconsidered automatically. Completion of the
software loop does not close any mathematical proof obligation.

## Commissioning

The first new method is the exact343-state seven-adic phase classification in
LOCAL_INFORMATION.md. Only its actually verified affine-bijection result can
justify the second, different CRT fixed-prefix compatibility method. Do not
prequeue the second method merely to generate activity. After its result,
record the rejected limited-information route and work on the moving-precision
or global-bound question; do not create an automatic third finite scan.

Acceptance requires real producer/verifier receipts and the decision lineage
for both generations, plus an exact private Site deployment receipt. Unit tests
use isolated fixtures and never count as unattended live generations.
