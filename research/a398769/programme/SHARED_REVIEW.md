# One worker for Mathematics and pancreatic cancer

## Mac Codex handoff

Use this change on the existing Mathematics campaign only. Review the diff against
the current running source and use the existing snapshot release and rollback process.
Run the normal and optimised test suites on the Mac before activation. Preserve the
Mathematics schedule, queue, locks, budgets, holds and publication safeguards. Keep
the old pancreatic ductal adenocarcinoma (PDAC) worker, reporter and evening review
disabled. Verify their state without invoking them. No new process, timer, account,
subscription or cloud compute. Do not merge on Luke's behalf.

Append the following instruction to the existing 08:00 and 20:00 UK Codex reviews.

> Complete Mathematics first. Read the separate pdac field in feedback-inbox.
> Assign one supported drug-combination goal, or hold with the specific reason.
> On a returned result, verify the receipt, compare with the evidence below and
> record your interpretation with the next decision. Update the private Pancreatic
> Cancer Research Site after review, recording the result, provenance, limits and
> next goal. Use the existing owner-private Site workflow, preserve historical
> snapshots, and confirm publication before reporting it. Keep this material out
> of the Mathematics Site, proof ledger and milestone count. Never infer activation
> or scientific validation from a test. Skip the update if nothing changed.

Within the existing scheduled review, use its actual cycle identifier, frozen
source directory and interpreter. If the inbox says unassigned, the first goal is
an independent replay of the ordering check on the Mac.

```sh
"$PYTHON" -B "$SOURCE/supervisor.py" feedback-inbox --cycle "$CYCLE"
"$PYTHON" -B "$SOURCE/supervisor.py" pdac-decision --cycle "$CYCLE" \
  --receipt initial --goal vote-order \
  --summary "Verify which repeated-measurement decisions change when averaging precedes classification."
```

Finish the review and close publication normally. Check the next eligible
ordinary dispatch, its budget charge, the unchanged Maths job identities, and
the next scheduled inbox. Never force an extra wake. A completed goal cannot
be repeated. Use the returned receipt instead of initial for every later
decision. If the ordering check is confirmed, select pair-identity to test
cross-screen matches. If either check fails, hold and reconcile. After both,
hold for evidence mapping the actual deposited fields to the published
classification rules. Record the exact unresolved point. Additional programs
need a reviewed source change. A cancelled review or changed revision leaves a
stale goal inert. Record hold against its receipt before assigning another.
To suspend, choose hold at the regular review. Reverting through the existing
snapshot procedure leaves prior evidence intact.

## Scope and evidence

The [proposed protocol](https://github.com/lukeroyle-beep/Pancreatic-cancer-research/blob/ed9bdbc7332a6a1726a65f3c4fd7fd13b61785c8/research/PCR-004/restart-20261212/decision-package.md)
concerns agreement between the original and validation screens in the
[Jaaks pancreatic panel](https://pmc.ncbi.nlm.nih.gov/articles/PMC8891012/).
Eligibility, access, matching, exclusions, aggregation and preregistration remain
open. No patient or experimental files are inputs. This does not qualify a treatment.

The 13 December 2026 isolated Linux run used Python 3.12.16 and no randomness.
The two concentration ratios just outside and just inside the strict limit and
the limit itself are 2.1, 1.9 and 2.0. Combine these with potency shifts of 2, 3
and 4 and efficacy shifts of 0.1, 0.2 and 0.3. Compare a half-or-more vote with
classifying component means for every ordered pair and triple of grid points.
An independent count grouped unordered samples and weighted their permutations.

| Repeats | Neither | Mean only | Vote only | Both |
|---|---:|---:|---:|---:|
| 2 | 351 | 10 | 162 | 206 |
| 3 | 13,096 | 2,427 | 297 | 3,863 |

The 2,896 disagreements among 20,412 artificial sequences establish that the
methods can differ. They give no population rate. Six artificial scoring checks
passed and twelve invalid joins were rejected. Reproduce from this directory

```sh
python3 -B -m unittest test_pdac
python3 -O -B -m unittest test_pdac
python3 -B -c 'import pdac_controls as p; print(p.run("vote-order")); print(p.run("pair-identity"))'
```

These exercises use temporary ledgers. They do not establish live Mac timing,
a release, a reviewed Mac result or future Site publication. A worker action can
run only after the normal dispatch and result handling, under their existing
locks. The only pending compute permitted is the just-assigned Mathematics
successor due on the next wake. Dispatching a goal adds no model calls. The
regular review makes every subsequent decision.
