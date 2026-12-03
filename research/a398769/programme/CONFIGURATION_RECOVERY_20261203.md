# Scheduled recovery — 3 December 2026

The 2 December evening native turn ended with an approval-service usage error
after source activation. Its final review follow-up, controller completion and
Site publication did not finish. The morning controller read the exact failed
native turn and completion timestamp, reconciled the failed review, and retained
the previous cycle as interrupted before starting a new scheduled cycle.

## Diagnosed configuration mismatch

The immutable f6e687f65bd114b4e8128329b36394fe9c05d910 snapshot removed the
unrelated collector limit, but activation copied the predecessor configuration's
limits unchanged. The dispatcher's exact equality check rejected the obsolete
collector_max_age_seconds field and kept an integrity hold. No scientific job
ran under that mismatch. Registration was therefore not proof of execution.

The repair aligned only that obsolete field with the independently reviewed
monitor definition, under dispatcher, peer and controller locks, with a full
configuration/database backup. It kept the exact integrity hold intact. A fresh
independent reviewer verified the installed snapshot, environment, configuration
delta, absence of unfinished work and retention of every job and attempt.
The separately reviewed adoption script changes only the exact diagnosed hold
to a recoverable pause; the next scheduled dispatch must still perform fresh
host-resource, source, environment, ownership and budget checks.

The source fix now copies the reviewed limits during the household-decoupling
cutover. Its regression fixture includes the real predecessor's obsolete field
and requires exact post-cutover limits equality. All167 tests passed normally
and with Python assertions disabled, under a recorded22.7-second maintenance
reservation while the integrity hold stayed in place.

Exact scripts, independent receipts, test logs and native ended-turn evidence
are retained in [the recovery evidence](evidence/configuration-recovery-20261203/).
This repair does not rewrite an attempted specification, grant a fourth chunk,
reset the novelty counter, expand the research domain or alter household services.
The installed scientific source remains f6e687f; the new activation regression
fix is a branch change and is not falsely reported as a new running snapshot.

## Research continuity

The nineteen verified compute batches and ten new evening results are unchanged
at recovery.1687 remains an uncomputed gap after three attempts;1693/1699 are the
only pending tail. The next autonomous scientific objective remains the
fixed-kappa increment/carry relation in SCHEDULED_REVIEW_20261202.md. The
whole-length endpoint and all universal obligations remain unchanged.

PR33 had been merged externally before this morning review. Subsequent changes
remain on the campaign branch and belong in a successor draft PR; the autonomous
controller has not merged or modified main. The overdue private Site update
uses the current cycle's normal checked publication path; its native deployment
receipt, rather than this preparation note, establishes publication.
