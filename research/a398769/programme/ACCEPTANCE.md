# Acceptance and initial findings

Code revision: `2f9bb49467d1ee936d96878e695b530b1f07b8da`.
All dates/times below are29November2026, Europe/London (GMT).
The source is committed, the real pilot passed, and unattended startup is
pending publication and the reviewer's final pre-activation evidence check.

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
