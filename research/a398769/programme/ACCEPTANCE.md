# Acceptance and initial findings

Code revision: `2f9bb49467d1ee936d96878e695b530b1f07b8da`.
All dates/times below are29November2026, Europe/London (GMT).
The source is committed and published in [draft PR32](https://github.com/lukeroyle-beep/Mathematics/pull/32).
The real pilot and independent pre-activation review passed. The LaunchAgent
has executed an actual research batch and exited successfully; it remains
enabled for the finite remaining queue. Final reviewer readback is retained
in REVIEW.md.

## Checks and corrections

25tests passed in7.20seconds; [pytest.xml](evidence/pytest.xml) records each.
This includes real research checkpoint interruption/recovery, separate
verification methods, nonzero original-predicate successes, negative
separate-divisor/factor-nine controls, altered and rehashed false certificate
rejection, `python -O`, process locking, no-op, admission and in-flight
resource/health fault simulations, timeout termination, persistent crash
reservations, rolling budget expiry, one transient retry and pause/resume.

The sole independent reviewer found two material defects before activation:
the first heartbeat could overwrite a checkpoint before loading it, and a
child could survive if its process-group leader exited first. Both were
repaired. The recovery regression now refuses recomputation of saved inputs;
the orphan regression uses a harmless child ignoring TERM and checks its
whole group's termination. A further cleanup-monitor finding was repaired
with bounded process queries, a durable pause/expired UUID lease, and full
reservation retention on unconfirmed cleanup. Source review then reported
no remaining material source blocker. These are implementation findings,
not mathematical discrepancies.

Resource and service failure tests are safe simulations. The monitored
pilot and the real Snakemake no-op below are separate live evidence. No
historical long search or Lean build was rerun. No new Lean claim is made.

## Real pilot and first finding

At13:23:00–13:23:04 the immutable snapshot ran `denominator-table` through
Snakemake9.27.2 with `--cores 1 --scheduler greedy`, followed by its separate
verifier. All296 exponents31..1801 step6 passed independent exact cube-root
endpoint checks. Runtime4.13seconds; sampled peak RSS221,249,536bytes.
Both compute and verifier are `verified` in SQLite. Important certificate
and log lengths/hashes are in [pilot.json](evidence/pilot.json); full outputs
are preserved under the runtime's `results/` directory.

**Finite diagnostic:** none of these296 rows makes the inherited
t<312000q^3(a+20)^2 bound useful at q=L. At a=31 the sufficient q cap is47.
The first sampled exponent satisfying
3^a>7(624000(a+20)^2)^61 is1561 (the preceding sampled1555 fails), whereas
PR31 used1585 as a sufficient analytic start. This can inform a later
constant/monotonicity review, but no new theorem or296 new length exclusions
are asserted. The table reproduces/checks an inherited bound's consequences.

An actual second Snakemake invocation scheduled no jobs and reported
“Nothing to be done”; [log](evidence/snakemake-noop.log). Certificate and
pilot-log hashes remained unchanged. The dispatcher also has a tested
no-op path that skips verified jobs before starting Snakemake.

## Host and service checks

The Phase1 environment matches all reported relevant versions and `pip
check` passes. [host-before.json](evidence/host-before.json) records current
package/interpreter/lock hashes and service configuration fingerprints.
The pilot ended with43.717GB free, warning pressure2 and available indicator
41%, under1MB runtime output. Home Assistant's port80 page hash matches
Phase1, the same VM is running, and the latest collector delivery was
successful and30seconds old. No service configuration, schedule or unrelated
process was changed. These checks do not assert physical device outcomes.

## Demonstrated unattended startup

The published branch head at activation was
`3ae2d30385a554a763cdfd04996db855c93a3489`, containing the fixed code revision
above plus pilot evidence. Later evidence-only commits do not update the
background snapshot. All executable/specification hashes were compared
again after activation and remained identical.

`uk.lukeroyle.a398769.programme` was bootstrapped in `gui/501` at13:26GMT.
Its real launchd PID17605 dispatched `overlap-small`, which completed its
compute and independent-verifier rules at13:26:04. The dispatcher closed
normally after6.70seconds. launchd reports one run, exit0, interval900seconds,
and is now idle between dispatches. [launchd readback](evidence/launchd.txt)
and [startup receipt](evidence/startup.json) bind the observed state.

All17,476 words over3579 at lengths1,3,5,7 were checked. There are five
separate-divisor passes and zero full-PS passes: four single digits and735.
This reproduces the failure of the naive separate-divisor formulation and
records a finite deficit table; it does not extend existing search coverage.
The verifier also checked the inherited Stage4 digit-map identity on all170
{3,9} words in these lengths.

At13:27:06GMT:43.688GB free, pressure2, available indicator41%, runtime
footprint569,711logical bytes; HA/VM/collector healthy, collector17.8seconds
old. All four relevant configuration fingerprints remain unchanged.
Sampled research RSS peaked at221.25MB during the pilot and120.49MB during
the LaunchAgent batch. Rolling usage610.83worker-seconds includes a
conservative600-second commissioning reserve. No model call or new expense.

| Workstream | Observed state |
|---|---|
|1 Analytical number theory|296 bound rows independently verified; further argument awaits reasoning|
|2 Alternative proof discovery|Lengths1,3,5,7 verified; length9 queued|
|3 Computational discovery|21-member reproduction and four-member frontier/control batch queued|
|4 Wider conjecture|Mixed suffix widths1..9 queued|
|5 Independent verification|Two batches verified; four dependent verifier jobs queued|

No job was running at this receipt. Remaining compute jobs in order:
`overlap-nine` (262,144words), `carry-reproduction` (a31..151 step6),
`carry-frontier` (a1231,1579,1597,1603), `mixed-suffix` (widths1..9).
Each has its own registered verifier. Next interval is expected around
13:41GMT if logged in/awake and health/budget permit; no exact launchd next
timestamp is exposed. No further interactive supervision is required.

## Acceptance coverage

| Requirement | Evidence and result |
|---|---|
|Real obligation-linked experiment|O1 denominator table and O4 actual LaunchAgent word experiment: passed|
|Materially separate verification|SymPy roots vs binary endpoints; Cartesian words vs rank enumeration: passed|
|Positive/negative original predicate controls|111, a21-digit positive, separate-divisor trap, zero-product trap and factor-nine trap: passed|
|Altered certificate rejection|Both stale-hash alteration and rehashed false mathematics rejected, including Python-O: passed|
|Checkpoint recovery|Controlled interruption of real bound computation; guarded resume forbids recomputing saved rows: passed|
|Duplicate/no-op|Separate process flock rejection; dispatcher no-op test and real Snakemake no-op with unchanged hashes: passed|
|Timeout/resources/monitor failures|Safe threshold simulations, in-flight termination and cleanup-monitor fail-closed tests: passed|
|Pause/resume/shutdown|Control CLI tests, real paused pilot/resume, orphan-child whole-group shutdown regression: passed|
|Existing service preservation|Phase1-compatible live pre/post checks plus unchanged configuration hashes: passed|
|Provenance/status|Exact code/environment/spec hashes, atomic certificates, persistent usage and readable London-time status: passed|

The independent reviewer inspected implementation and mathematical scope,
and independently recalculated the representative bound certificate.
This acceptance is for the bounded programme. The individual infinite
power-three family, unrestricted{5,7} subclass and full conjecture remain
open. New arguments still need mathematical review; no Lean theorem was
added or freshly checked.

## Continuing campaign gates — 2 December 2026

The historical acceptance/startup sections above remain unchanged. Current
scope and authority are in CONTINUATION.md; six-batch reconciliation is in
HANDOVER.md. New code is reviewed in evidence/continuation/independent-review.md
and its exact executable-manifest receipt. The final commissioning runs passed
**44 ordinary tests and19 optimized-Python tests**. The expected pytest warning
about disabled Python assertions does not disable our essential explicit
`require`/exception checks.

New checks cover successive refill and restart deduplication, orphan spec reuse,
verification dependencies, forged/rehashed false certificates, scientific-status
integrity, novelty/domain retirement, unchanged-event reasoning deduplication,
persistent compute/model reservations, daily/weekly/review-slot model ceilings,
refusal without allowance and under pauses, exact activation review hashes,
queued-source cutover refusal, peer lock inheritance after actual parent exit,
retained descendant ownership after explicit resume, and interrupted status-probe
cleanup. Original predicate, factor-nine/separate-divisor traps and nonzero
controls remain; new deep/root controls reuse the separately certified1231/1579
representatives while checking the new modular root calculations independently.

Tests used the existing worker allowance and exclusive locks. Final ordinary
run measured9.385s including supervision, peak sampled214.6MB; optimized run
2.209s,88.6MB. Pre/post Home Assistant and collector checks passed. Receipts and
logs9/10 are retained under evidence/continuation. Earlier reviewed failures and
repairs are described in the independent review; no failing test was promoted.

The live read-only account probe completed with ChatGPT login, three advertised
CLI model identifiers and89% weekly remaining. This does NOT establish a bounded
subscription allocation; unattended reasoning is paused. Two separately counted
interactive delegations under this mandate are recorded with actual model and
elapsed times. No further model session may start in the same rolling24 hours.

Synthetic refill/retirement/recovery tests are separate from production dispatch.
See the subsequent ACTIVATION.md and runtime status for observed activation,
actual generated jobs and independent verification. No scheduling configuration,
process exit or hash alone constitutes mathematical or live-operation acceptance.
