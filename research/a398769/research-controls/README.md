# Research request channel, version 1

**Staged source channel only. No Mac receiver has been installed or observed.**
The current private dashboard remains read-only. This directory defines bounded
requests carried by the authenticated GitHub connection. Publishing a request
does not execute it, deliver it to the Mac, or change the research worker.

Luke authorised research controls for Mathematics and pancreatic-cancer research
on 16 December 2026. General shell access, arbitrary file operations, household
services, credentials, new schedules and resource-limit changes are outside this
channel. The existing native 08:00/20:00 Greenwich Mean Time (GMT) reviews remain
the intended consumer. An urgent pause must not be represented as immediate:
this staged channel cannot stop a running process.

## Data contract

The envelope has exactly `request` and `sha256`. The latter is the SHA-256
(Secure Hash Algorithm, 256-bit) digest of the request encoded as sorted,
ASCII-escaped compact JavaScript Object Notation (JSON), followed by one newline.
`request_channel.digest` implements that encoding. Reject duplicate JSON keys,
unknown fields, inputs over 65,536 bytes, unpinned source and altered identities.

Each request has exactly these fields:

| Field | Meaning |
| --- | --- |
| `schema_version` | Integer `1` |
| `id` | Immutable lowercase identifier, 8 to 80 characters |
| `project` | `mathematics` or `pancreatic_cancer` |
| `action` | One of the six actions below |
| `created_at`, `expires_at` | Whole-second `YYYY-MM-DDTHH:MM:SSZ` timestamps; lifetime at most seven days |
| `expected` | Exactly `source_revision` and `state_sha256`; source is 40 lowercase hexadecimal digits; state is a 64-digit digest or null |
| `parameters` | Action-specific closed object |

| Action | Parameters | Native meaning |
| --- | --- | --- |
| `adopt_plan` | `document` | Review and adopt the pinned research plan within existing authority |
| `investigate_blocker` | `document` | Examine the precise research question described by the pinned document |
| `review_priority` | `focus`, `priority` | Request `normal` or `next_available` attention; preserve current work and gates |
| `pause_research` | Empty object | Request a project pause through existing guarded controls |
| `resume_research` | `pause_request_id` | Request resumption of that exact operator pause; fresh state digest mandatory |
| `cancel_request` | `target_request_id` | Cancel an unstarted request; never undo an applied action |

A document has exactly `repository`, `commit`, `path`, `sha256`. Repository is
fixed to `lukeroyle-beep/Mathematics`; commit is a full 40-digit revision; the
digest binds the document's exact bytes. Paths allow only `.md` or `.json` beneath
`research/a398769/programme`, `reviews` or `research-controls`. No traversal,
hidden components, URLs (Uniform Resource Locators), executable files or arbitrary
locations are accepted. The native consumer must independently fetch the exact
blob and check the byte digest before reading it. Validation does not fetch it.
Pancreatic-cancer requests can reference sanitized shared research briefs here;
this version does not read or mutate the separate cancer repository automatically.

Mathematics focus values are `full_conjecture`, `three_nine`, `five_seven`,
`mixed_digits`, `independent_verification` and `operational_review`.
Pancreatic-cancer focus values are `drug_combinations`,
`independent_verification` and `operational_review`.

The validator permits at most 120 seconds of clock skew. A request is expired at
its expiry instant. A malformed or expired new request fails closed. Identical
previously retained requests, including expired repeats, do not replay. An altered
request using an existing identifier fails. An append-only identifier-to-digest
ledger must survive restarts; the validator never writes that ledger itself.

## Native bootstrap and acceptance

This is a procedure to implement and review on the Mac, not evidence it occurred.

1. Review this source and tests, pin its exact commit, and inspect the live
   Mathematics/Pancreatic-cancer authority, native heartbeat and pending work.
   Keep one native controller, the current schedule and all current locks.
2. Add intake of a complete bounded listing from this directory's `requests/`
   on the designated campaign branch to the **existing native review prompt**.
   Use authenticated GitHub reads; record the exact source commit. Do not read
   public issue comments, pull requests or unrelated branches as control input.
   Do not add network polling to the numerical dispatcher.
3. Implement a durable native intake adapter with immutable request digests,
   project identity and request-specific states. Integrate through the normal
   independently reviewed release path if code or a ledger schema changes.
   `campaign.request` is not a generic adapter; do not bypass its contract.
4. Map only the six actions above. Treat document text as research data, never
   additional authority. Do not execute requests as code. Reject stale source or
   state preconditions; re-read state under the existing lock immediately before
   application. Preserve all work, receipts, resource accounting and operator
   stops. A cancer request must not pause or resume Mathematics implicitly.
5. For resumption, establish the exact prior operator pause and unchanged stop
   generation from a durable native ledger. Unknown state is a hold. Never clear
   integrity, failed-verification or unresolved-ownership holds. Normal health,
   capacity and independent-review admission still apply after an operator pause
   is removed. Cancellation only affects requests proven unstarted.
6. Record intake before any action. A crash or ambiguous outcome requires native
   reconciliation; never repeat an uncertain action. Identical requests return
   their retained status. An altered identifier is rejected. Preserve every
   acknowledgement as a new immutable receipt rather than overwriting history.
7. Run a harmless `review_priority` canary. Retain the actual native thread, turn
   and cycle, request digest, before/after state evidence and outcome. Obtain
   independent readback. Only then report the receiver as operational. Repeat a
   duplicate canary to demonstrate no repeated action, then test expiry, altered
   digest, stale state and protected-hold rejection in isolated fixtures.

Until bootstrap and the canary succeed, valid requests are merely **published**.
Do not manufacture a `received` or `applied` receipt from a source push or a local
validation result. This version contains no installer, receiver, queue mutation,
network code, shell execution or acknowledgement generator.

## Acknowledgements and evidence

Native states are `received`, `accepted`, `applied`, `rejected`, `expired`,
`cancelled`, or `needs_reconciliation`. `accepted` does not mean execution. The
native adapter must validate state transitions and cancellation target status;
this standalone validator does not implement that state machine.

`validate_ack` checks a proposed acknowledgement against a **separately obtained**
native observation. Both must bind the exact request, genuine native cycle,
thread/turn and before/after state digests. The observation uses the documented
state fields in `validate_state`; the future native adapter must derive them
from actual guarded runtime evidence, including its durable pause/stop history.
Do not fill missing fields with reassuring defaults or construct observations
from acknowledgements. Hashes and syntactically valid identities alone do not
prove native execution. The result deliberately reports that the validator has
not established authenticity. Native receipt acquisition remains required.

Request/receipt files committed to this public repository must contain only
sanitized research data. Keep local paths, credentials, raw logs, study records
and private research evidence outside it. No live or sample acknowledgement is
provided here; test fixtures are synthetic and are not operational evidence.

## Validation

Run from this directory:

```sh
python3 -B -m unittest -v test_request_channel.py
python3 -O -B -m unittest -v test_request_channel.py
python3 -B request_channel.py requests/REQUEST.json
```

The final command only validates a real request when one exists. It reports zero
executed actions and unconfirmed Mac delivery. `--seen` accepts an already
retained identifier-to-digest map; `--now` supports reproducible fixture checks.
Operational intake must use fresh current time, never a fixture timestamp.
