# Permanent authenticated Site publishing check

Approved by Luke on 11 December 2026. Run after every normal 08:00/20:00 UK
publish or candidate no-change, before calling the display current or verified.
No new schedule, credentials, model call or write-enabled MCP is required.

## Collect two independent records

- **Expected record:** start with the exact current scheduled supervisor
  cycle, canonical evidence and accepted review receipts, not the live page.
  Record `scheduledReview` (ISO instant), `completedRun` and
  `verifiedReview` (exact MCP contract objects; explicit null if unavailable,
  retaining the last accepted review beside an unverified successor),
  `milestoneCount`, and `strands`. For every strand record its latest
  independently verified wording, displayed date normalised to ISO and primary
  evidence URL as `advance/date/evidence`, or all null for a genuinely unknown
  finding. Don't treat a newer reviewed slot or a job timestamp as an advance.
  Set `plan` to null or the approved `startsAt/endsAt/total/slots` record
  from the current mandate; use the same five strand IDs. Bind it to the exact
  native Site `projectId/version/deploymentId/sourceCommit` under verification.
- **Live record:** query the exact native Site deployment and owner-only
  access policy; check the authenticated MCP is still discoverably read-only
  and returns the run, last accepted review and count. Use the authenticated
  rendered Strands view to collect the actual five visible evidence cards and
  percentages; a source file or new native version does not prove rendering.
  Record the matching identity fields, `deploymentStatus`, `ownerOnly`,
  `mcpReadOnly`, `authenticatedRenderedReadback`, `checkedAt`,
  `completedRun`, `verifiedReview`, `milestoneCount`, `strands` and
  `plan`. For a current plan the live `plan` has `label` ("Planned review
  slots"), `endsAt`, and `cards` and `summary` maps of displayed integer
  percentages (normalise label typography only). If no plan is current,
  live plan is null; an explicit historical plan may still be shown as such.
  Keep observations and source evidence with the cycle receipt; no secrets.

Run `python3 -B site_publication_check.py --expected EXPECTED.json --live LIVE.json`
and keep its result with the publishing evidence. Native success is a
transport fact, not a pass for the display. Use the same check on a no-change:
an unchanged mathematical finding may be legitimate, a missed scheduled
observation or stale plan may not.

## On failure

Preserve the last verified data and dates. Distinguish a missed refresh from
an old result correctly retained and from a worker observation that is old
but separate. Flag the affected view or precise blocker in the normal
report; retry or correct via the existing supported publishing path, without
manufacturing a new timestamp or overwriting exact native receipts. Retain
terminal native success/failure and ownership transitions exactly as they
happened, with display acceptance separately pass/fail/not verified. If
authenticated rendering is unavailable, no display pass; use the next
normal readback or report a persistent blocker. Do not republish solely to
advance a historical embedded receipt or apply a correction without evidence.
