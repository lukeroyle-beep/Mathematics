# Independent review: research request channel

Date: 16 December 2026, Greenwich Mean Time (GMT).
Reviewer context: mathematical_priorities, independently assigned to review;
not the implementation author. No remote actions or source edits performed.

## Verdict

Accepted for the explicitly documented **staged data-validation scope**.
No must-fix finding in the reviewed source. This is not acceptance of a Mac
receiver, live write access, an executed pause/resume, or an operational
request/acknowledgement state machine. None is present or claimed.

## Exact reviewed files

All paths below are beneath `research/a398769/research-controls/`.

| File | SHA-256 digest |
| --- | --- |
| request_channel.py | 6262d75354012311a0784fe49618e970827120e7caa005b3a130a437a3d1ef81 |
| test_request_channel.py | 08747a9259ef0fcc9e6bc00c9a2b4a07843ac15b7fc80b92b2ec635d8bb4e778 |
| README.md | 5578ad543540d572139d4100653d6f07d80feec3ee31af4a999e05a1d76a517a |

Source changed during the first reading. I reread the resulting pause/resume
guards and new tests and bound this verdict to the hashes above, obtained
after both test runs and rereading. Earlier source text is not accepted by
this verdict.

## Inspection

- The closed six-action request schema grants no command execution, shell,
  network, general file-mutation, credentials, household control or scheduling
  capability. The command-line interface only reads local request files and
  prints validation output with zero runtime actions and unconfirmed delivery.
- Requests are pinned to complete source and document identities. Document
  paths reject traversal, hidden components, external repositories, executable
  suffixes and arbitrary locations. The consumer, not this validator, must
  fetch and verify the exact document bytes.
- Duplicate keys, extra fields, wrong action/project, altered digest, boolean
  version, future creation, invalid lifetime and expiry instant are rejected.
  Exact retained expired repeats do not reappear as novel; altered identifiers
  fail. The caller must persist the seen ledger and establish listing completeness.
- Applied acknowledgement checks bind request, project, native identities,
  observation status, chronology, source and optional state precondition.
  Resume requires the exact prior pause, paused-to-unpaused state, unchanged
  source and stop generation, and absence of integrity, failed-verification
  and unresolved-ownership holds before and after. Pause cannot clear those
  holds, change source or reverse the stop generation.
- The acknowledgement API explicitly returns
  `authenticity_established_by_validator: false`. Agreement with a supplied
  observation is not authentication or evidence that execution occurred.
- README correctly assigns durable intake, actual observation acquisition,
  lifecycle transitions, cross-project cancellation targeting, cancellation
  of only unstarted work, crash reconciliation, lock-held revalidation,
  independent release review and a real canary to future native bootstrap.
  Those obligations are unimplemented and must not be inferred from this review.

## Verification

From the reviewed directory:

    python3 -B -m unittest -v test_request_channel.py
    python3 -O -B -m unittest -v test_request_channel.py

Both passed all 21 tests. Five separately exercised edge cases also passed:
altered expired duplicate rejection; acceptance at exactly the 120-second
creation-clock boundary; malformed native project type rejection; unknown
native identity field rejection; and cross-project state rejection.

No test operated the native Mac, registered a schedule, wrote a request
ledger, published an acknowledgement or executed a research action.

## Operational reporting limit

It is accurate to report a staged research-only request format and validator.
It is inaccurate to report that the Mac is now writable, has received a
request, adopted the plan, or paused/resumed research. The documented native
bootstrap, authenticated intake and independent canary readback remain needed.
