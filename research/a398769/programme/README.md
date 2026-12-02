> Current authority: [AUTONOMOUS.md](AUTONOMOUS.md), 2 December 2026. Twice-daily native Codex supervision and Site publication supersede the manual reasoning gates and old model-call ceilings below. Mathematical obligations and evidence remain unchanged.

# Current mandate: 2 December 2026

[CONTINUATION.md](CONTINUATION.md) is the current standing mandate and operating contract.
[HANDOVER.md](HANDOVER.md) reconciles all six verified original batches.
[ACTIVATION.md](ACTIVATION.md) records the observed continuing run and lane states. The
29 November text below is preserved as historical instructions; its six-batch,
no-replenishment and mandatory-new-session restrictions are specifically
superseded by the dated mandate. All other protections remain in force.

---

# Operate the A398769 programme

Read [PLAN.md](PLAN.md), [LEDGER.md](LEDGER.md), [BASELINE.md](BASELINE.md),
[FAILED_APPROACHES.md](FAILED_APPROACHES.md) and [ACCEPTANCE.md](ACCEPTANCE.md).
The complete approved finite queue is [specs.json](specs.json): six batches
across four experiment methods, each with an independent verification job.
The fifth workstream is that shared verification queue. No model runs in
the background. No additional software or paid services are needed.

## Normal commands on Luke's Mac mini

All commands use the installed stable snapshot, not the editable worktree.

```sh
# Readable status, including London time, queue, usage and latest health
/Users/lukesmacminim41/Research/runs/a398769/control status

# Pause and checkpoint current work; remain paused across restarts
/Users/lukesmacminim41/Research/runs/a398769/control pause

# Resume; next dispatch still checks host health, publication and daily budget
/Users/lukesmacminim41/Research/runs/a398769/control resume

# Run one approved bounded batch now (verification included)
/Users/lukesmacminim41/Research/runs/a398769/control dispatch

# Stop current work safely and leave paused
/Users/lukesmacminim41/Research/runs/a398769/control stop

# Disable automatic dispatch; pause first to checkpoint any active batch
/Users/lukesmacminim41/Research/runs/a398769/control stop
launchctl disable gui/$(id -u)/uk.lukeroyle.a398769.programme
launchctl bootout gui/$(id -u)/uk.lukeroyle.a398769.programme

# Remove only this programme's service; preserve all source and runtime evidence
rm /Users/lukesmacminim41/Library/LaunchAgents/uk.lukeroyle.a398769.programme.plist
```

`stop` is cooperative: check status until no job is `running` (normally
within a few seconds). Only this programme's process group may receive
TERM, followed after10seconds by KILL if necessary. Other apps/services
are never terminated. Removing a loaded plist alone does not unload it.
If `bootout` says the service is absent, no further stop is needed.

To re-enable the retained plist after a deliberate disable:

```sh
launchctl enable gui/$(id -u)/uk.lukeroyle.a398769.programme
launchctl bootstrap gui/$(id -u) /Users/lukesmacminim41/Library/LaunchAgents/uk.lukeroyle.a398769.programme.plist
/Users/lukesmacminim41/Research/runs/a398769/control resume
```

The LaunchAgent is **user-level** and depends on Luke's login session. It
does not establish operation during sleep, shutdown or logout. Interval
900seconds, RunAtLoad true, no KeepAlive restart loop, throttle900seconds,
background priority, absolute Python/source/working paths. The interval is
a scheduling request; launchd does not expose a guaranteed next-run time.
No system-wide sleep settings or privileged service is changed.

## Resource and recovery contract

| Limit | Enforcement/measurement |
|---|---|
|One worker total, maximum permitted ceiling2|Installed queue stays at1. One Snakemake `--cores 1 --scheduler greedy`; producer and verifier sequential. No automatic increase|
|4GB research memory|Decimal4,000,000,000bytes; sum of `ps` RSS (KiB converted by1024) for dispatcher, descendants and workflow process group. Shared pages may be counted twice|
|30GB free storage|Decimal30,000,000,000bytes from `shutil.disk_usage` on the runtime volume|
|2GB new programme output|Decimal2,000,000,000 logical bytes of all runtime files, including snapshots, SQLite/WAL, logs, checkpoints and partials|
|8 aggregate worker-hours per rolling24hours|SQLite reserves1800seconds before each batch, charges actual elapsed batch wall time at1worker on normal exit. Whole overlapping chunks charged conservatively. Unclosed crashed attempts retain full reservation. Setup also charges a conservative600seconds for all short commissioning tests|
|30minutes per chunk|Parent monotonic timer includes compute, verification and workflow overhead; polling plus termination latency applies|
|Checkpoints at most60seconds apart while progressing|Atomic complete-row prefixes plus heartbeat checkpoints. Interrupt inside a row restarts only that row. No partial result certificate; at most1minute of work is lost in tested progressing jobs|
|Host health|Critical pressure level4 or available-memory indicator<35% pauses. Warning level2 alone is recorded; first observed indicator41%. Missing/unknown measurement also pauses|
|Existing services|Home Assistant port80 HTML marker/hash and known VM identity, latest collector completed delivery age<=180seconds. Pre/post batch and at most60seconds during work; no device action|
|Hidden threading|OMP, OpenBLAS, MKL, vecLib, NumExpr and BLIS thread variables fixed to1|
|Retry|Only OS process-spawn EAGAIN gets one automatic retry. Arithmetic/certificate errors never retry. Unexpected workflow failures or stale dispatcher recovery pause for inspection. At most3 execution chunks per batch before blocked|

Resource sampling is every2seconds; service sampling can take up to the
bounded10-second command timeout. These are **polling thresholds, not hard
OS guarantees**. Short peaks between samples may be missed. Available
memory is macOS `memory_pressure -Q`'s percentage indicator, not unused
physical RAM. Resource/service pauses persist until explicit resume;
budget exhaustion alone automatically waits for later allowance.

SQLite transactions claim work; an OS flock permits one dispatcher and is
also inherited by the workflow process. Worker heartbeat expiry15seconds
and a dispatch-specific UUID lease stop progress if its dispatcher disappears
or is superseded. Shutdown checks the whole process group even after its
leader exits. Failed cleanup/measurement durably pauses, expires the lease
and retains the full usage reservation. Usage reservations persist
through crashes. Recovery retains completed atomic certificates as
unverified; interrupted verification is rerun. An altered checkpoint or
certificate halts instead of being counted complete. Atomic rename+fsync
separates partial writes from complete certificates.

Possible job states: queued, running, completed-unverified, verified,
incomplete, failed and blocked. `verified` means the specified finite
computation was independently checked; it does not turn an unresolved
depth-capped candidate into an exclusion. Completed pairs are never
resubmitted merely because launchd wakes. Exhaustion writes a compact
`reasoning-handoff.json` and becomes idle. Background code cannot change
its snapshot, fetch updates, edit the proof ledger or create Git commits,
PRs or messages.

## Evidence and reproducibility

Runtime root: `/Users/lukesmacminim41/Research/runs/a398769/`.
`config.json` binds exact Git revision, complete snapshot file hashes,
interpreter binary hash, package inventory, dependency-lock hash, OS,
SQLite and numerical-thread policy. Each certificate binds that source
manifest, environment and full input specification. `state.sqlite3` stores
jobs/attempts/events; `status.json`, `health.json`, `results/`, `checkpoints/`
and per-attempt `logs/` are mutable runtime evidence outside Git.
Original HA/collector configurations are read and hash-checked, never edited.

After pausing, retain the whole runtime directory for reproducible recovery.
Do not replace a database with an older copy to evade budgets. Certificates
use SHA-256 plus independent arithmetic; a hash alone is not mathematical
verification. Important small findings and manifests are copied into
`evidence/` during explicit reviewed research sessions, not by launchd.

Tests from the repository root (no installation, no service mutation):

```sh
/Users/lukesmacminim41/Research/environments/phase1/bin/python -B -m pytest -q research/a398769/programme/test_programme.py -p no:cacheprovider
```

First setup is an explicit operator operation on committed source:

```sh
/Users/lukesmacminim41/Research/environments/phase1/bin/python -B research/a398769/programme/install.py
```

It refuses existing runtime directories and installs **paused**, creates
an immutable source snapshot and an unregistered plist, and never installs
dependencies. A single named `dispatch --pilot --job denominator-table`
may run before publication. The normal queue requires exact-revision
publication recorded by `control published --revision <full-commit>` after
successful remote readback. This is an operator attestation, not a background
network check. Load the plist only after acceptance/review passes.

Changing source/ranges requires a user-initiated reasoning session and a new
reviewed revision. There is intentionally no automatic upgrade or arbitrary
job command interface. Preserve old snapshots and counters during any
future explicitly designed migration; simply rerunning install is refused.
