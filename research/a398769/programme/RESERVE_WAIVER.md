# Subscription reserve waiver — 2 December 2026

Luke's direct instruction removed the mathematics programme's 20% subscription
reserve. The installed snapshot is
`f3bb051cc44f6fd129fd66ecce26737a1755ac1c`. Live readback at 11:30:54 GMT
confirmed reserve 0 in configuration and reported model limits. No other model
or compute budget changed. PR #33 remains draft and unmerged.

The model state is `blocked_launch_integration_unimplemented`: the automatic
Codex launcher and result-return integration have not been implemented. The old
reserve explanation alone was incomplete. This policy update makes no model
call and does not claim an operational reasoning loop.

The Home Assistant check came from Luke's original 29 November instruction to
use Phase 1 Home Assistant/collector health checks and pause when relevant
services deteriorate or required monitoring fails. It protects other workloads
sharing the Mac; it is not a scientific input. The recorded ten-second
`VBoxManage list runningvms` timeout establishes a monitoring failure, not an HA
outage or research-caused harm. That separate policy and existing pause remain.

Validation: 44 existing tests and 20 migration tests passed, both normally and
with optimized Python. The independent reviewer separately passed 25 focused
tests in each mode and accepted the exact executable manifest. The migration
rejects changed mathematics, started jobs, forged provenance, missing job pairs,
and partial execution histories; a partial-write fault leaves a durable stop
and recovery journal. These are isolated tests, not scientific research runs.

The first cutover admission refused a busy PDAC commissioning lock before any
runtime mutation. After that process ended, the cutover completed using the
existing LaunchAgent and its 900-second interval. RunAtLoad exited successfully
with the existing pause retained; no compute/model attempt was added.

Live comparison retained all 18 result files, all checkpoints, completed job
records, attempts, model calls, campaign state and budgets. The three unstarted
pairs 1627, 1633 and 1639 retain their scientific specifications; only their
source provenance and matching ledger hashes were rebound. All predecessor
snapshots are retained. The consistent before-state and recovery journal are
under runtime `migrations/1796211019085591000`; do not restore an old ledger to
reset budgets. Tests, independent review and live comparison are retained in
[evidence/reserve-waiver](evidence/reserve-waiver/).
