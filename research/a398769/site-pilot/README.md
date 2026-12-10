# A398769 private Site MCP pilot

This change targets the existing research branch. Approval to merge the Mathematics
source and approval to publish the private Site are separate. The pilot adds one
stateless tool, `get_research_status`, on `POST /mcp`. The reviewed implementation
and integration patch belong in Mathematics. The owner identity binding, compiled
Site, snapshots, deployment receipts and private mathematical evidence belong in
the private publisher checkout or existing private evidence archive.

## What the tool reads

The regular `scripts/prepare-update.py` importer validates the existing Mac snapshot.
Its publisher-only receipt join enriches that same snapshot
before computing the content revision. A completed independent review requires a
completed review invocation and controller run, an accepted independent decision
receipt matching the ledger digest, the reviewed finding in the sanitized
snapshot, and proof objects at the exact reviewed Git commit. The independent
review's completion timestamp comes from that receipt. The most recent completed
controller run has a separate time and verification status. An unverified
successor retains an older review only while its receipt, finding and immutable
proof bytes still validate. A private supplement has
its own reviewed source commit and links when its proof bytes can be verified.
The native successful deployment receipt is joined separately by digest, Site,
version, deployment ID, content and source. Its timestamp describes the latest
verified publication available **at build time**. A publication cannot attest to
its own completion inside the archive being published. A publication receipt on
its own leaves the served snapshot at the last genuine release.

The whole-ledger digest guards a consistent local read. The served evidence
contains the research fields read from that ledger. On a repeat preparation the
publisher rebuilds using the acknowledged snapshot's publication annotation and
requires both its data revision and its release content SHA-256 to match the
validated native receipt before returning `no_change`. A change to the UI,
Worker, owner binding, manifest or research inputs requires a fresh comparison
and publication. The submitted archive's exact byte SHA-256 is checked and
recorded separately in that release's receipt.

The Worker serves the dashboard and reads its two packaged JSON assets in memory.
The browser and tool share the freshness and milestone functions. The producer
observation becomes stale after 2,700 seconds. A stale snapshot retains verified
facts. Null denotes missing or invalid evidence for that field. A valid independent
milestone assessment can remain available when the compute observation is unknown.
Review start, schedule, branch tip, importer time, fetch time and job count cannot
advance the verified review or milestone count.

## Owner boundary

The Sites gateway authenticates the plugin caller, checks the Site's viewer policy
and supplies verified identity headers. Verify the native policy has exactly the
owner, with no additional user, editor, group or external visitor. The Worker also
requires a Site-scoped user ID and matches the verified email against the pinned
sole-owner digest on **every route**, including discovery, listing, the tool,
dashboard assets and proof downloads. It ignores request-supplied authorization
tokens. The supported origin is the private Sites gateway. The handler must never
be exposed through a proxy that trusts caller-provided identity headers.

The server uses the installed Sites MCP 2026-07-28 protocol. Owner publication with
the MCP capability provisions or refreshes the existing Site's own private plugin.

## Apply and rehearse

1. Read the existing Site's native owner policy, live deployment and source
   version. Save these as the rollback reference. Open a clean private source
   checkout. Run `python3 -B install.py /path/to/site` from this directory and
   enter the verified sole owner's email at the hidden prompt. Review the Site
   diff. The installer moves the dashboard inputs into `dashboard/`. The normal
   publisher now builds only a server entry point under `dist/`.
2. Run `python3 -B scripts/prepare-update.py` in the Site checkout. Supply
   `--review-evidence DIR` when the controller has accepted current receipts in
   its working evidence directory before archival. Existing archived receipts
   remain discoverable in the usual Mathematics workspace. Preparation reads
   the closed ledger and immutable local Git blobs. Only sanitized fields enter
   the release. The original controller, worker and scheduled jobs keep their
   existing responsibilities.
3. From a clean copy of the resulting Site source commit, run the regular
   publisher again. With the installed Sites plugin, run
   `env COPYFILE_DISABLE=1 node SITES_PLUGIN/scripts/package-site.mjs SITE ARCHIVE`
   using absolute paths. This invokes the same packager as `site-workflow.mjs`
   without a remote source push, version save or deployment. The environment
   setting omits macOS resource-fork sidecars.
4. Run `python3 -B check-archive.py SITE ARCHIVE` and enter the same verified
   owner email. It checks the exact Worker and manifest, replays authorized and
   denied requests against the extracted module, compares every dashboard asset,
   checks dashboard/tool parity at two times and checks snapshot bytes after
   calls. Identity headers in this test are fixtures. Preserve the printed
   `archiveSha256` as `archive_sha256` in the receipt. After native success,
   run the same command with `--receipt RECEIPT --prepared PREPARATION` before
   recording it with the supervisor.

To reproduce the refresh regression, run
`python3 -B rehearse-refresh.py PRIVATE_STATIC_CHECKOUT SITES_PLUGIN/scripts/package-site.mjs`.
It clones the Site into temporary storage with a fixture owner, creates an
isolated ledger and proof repository, runs the normal publisher and packager,
checks the extracted endpoint, and records and closes simulated successes using
the supervisor. An optional `--evidence NEW_DIRECTORY` retains the two tested
private archives and their hashes.

## Owner acceptance and rollback

After Luke approves publication, recheck the native policy and the pinned digest.
Use the existing private source helper and private save/deploy route documented in
the Site's `AUTOMATIC_UPDATES.md`. Check the final archive before saving. Confirm
the deployment succeeded with MCP enabled. Request `get_site` with
`include_mcp_connection: true`, install or connect its returned private plugin
as Luke and invoke the tool with an empty object. Check the private dashboard,
the proof links, and an unauthenticated denial. Check a non-owner denial through
the hosted route where a separate identity is available. Keep this coverage
distinct from local fixture results. Repeat the owner plugin readback after the
next normal Site refresh, comparing the review, publication and evidence against
that refresh's receipts. The five-strand sprint remains outside the pilot.

The private handoff records the exact known-good saved version and source.
Re-read the current predecessor immediately before owner publication. On a failed acceptance, use
`deploy_private_site_version` on the same project and that saved, archive-backed
version and verify its terminal deployment, private audience and expected MCP
state. For the pre-pilot release the expected MCP state is disabled. In the publisher's private
source, revert the pilot integration with a forward commit restoring the matching
predecessor tree before another scheduled publish. Preserve any subsequent reviewed
research input separately and reconcile it before publishing again. Keep the
existing review schedule. Confirm the old tool cannot return data through any
previously installed plugin.
