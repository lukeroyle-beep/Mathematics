# A398769 evidence · 11 December 2026

**Open conjecture.** If the product of the digits of a positive odd integer times their sum divides that integer, must it contain a 1? No counterexample was found. The calculations below are finite. The new all-length arguments are proof drafts for independent review.

| Domain | What the evidence covers |
|---|---|
| All digits allowed by the reduction | Two algorithms test the 130,000 multisets at odd lengths through 47. Parity rules out 48. Every positive n below 10^48 is covered. |
| No seven | Two modes of one program cover {3,9} through 101. The no-seven reduction and parity leave 103 as the first possible length outside this calculation. |
| Two fives with remaining digits seven | Replayed the original trillion-length scanner and separately tested all 74,601 retained pairs. An independent calculation covers the next million odd lengths. The combined endpoint is 1,000,002,000,000 in this family only. |
| S = 3^a in that family | 279 exponents from 31 through 1699 in steps of six fail. For a = 1687 the only possible odd position is outside the word. These isolated checks do not move the interval endpoint. |
| One five and one seven at sum 1125 | 23 of 123 compositions excluded. Tests around three endings at lengths 245 and 247 concern portions of the other 100 compositions. |

Start with [the adversarial ledger](REVIEW.md) and [the next proof questions](NEXT.md). The [Fourier argument](switches/fourier.md) proposes infinite families of false positives for shallow tests. The [short position argument](full/thin.md) addresses one sparse class for every power-of-three length. See the [two-five gap bounds](twoseven/gap-count.md) for the distinction between counting exceptions and ruling out a single one.

**Control provenance.** The original three suffixes are omitted. This edition tests three explicitly constructed synthetic centres of matching length, weight and separation. Both investigations excluded all 406,786 endings in their respective neighbourhoods, counting the centres. The sets differ. The public replay verifies its own set. No whole-composition or general proof depends on the choice of those centres.

## Replay

Use a 64-bit Linux machine with Python 3.10 or later, g++ with C++17 and unsigned 128-bit support, and the GNU Multiple Precision Arithmetic Library development package with C++ bindings. Python needs only its standard library. Keep assertions enabled. Allow several minutes for the larger compiled searches. The commands run from the directory containing this file.

```sh
sha256sum -c SHA256SUMS
python3 replay.py --only switches twoseven structure twonine
python3 replay.py
```

On macOS use `shasum -a 256 -c SHA256SUMS` for the digest check. The compiled searches were tested on 64-bit Linux. The second command is a shorter start. The third runs all nine groups in fresh temporary directories, skipping one optional historical input. To include the trillion-length archive replay, use the following instead of the third command. Replace the example path with a local copy of [the original repository archive](https://github.com/lukeroyle-beep/Mathematics/blob/0248a088cad9b3cf6589f806a7a32effaf289545/research/a398769/five-seven/prime-sum/evidence/trillion-evidence.zip). The input is not redistributed here. The script verifies the pinned digest before compiling its original scanner. No network access is used by replay.py.

```sh
python3 replay.py --archive /path/to/trillion-evidence.zip
```

The manifest uses SHA-256 (Secure Hash Algorithm with 256-bit output) and covers all files except itself. It detects accidental changes. The replays use exact file comparisons for deterministic tables, omit variable timing columns in checks and subsets, and rely on assertions in the analytical control programs. A passing replay checks finite computations. It cannot certify the unbounded arguments.

## Reading order and verification status

| Folder | What to read | Test during this investigation |
|---|---|---|
| full | MIXED.md and thin.md | Both searches and controls replayed to 47 digits. Length 48 is impossible by parity. This covers positive n below 10^48. |
| checks | exact.cpp, audit45.cpp and check.py | Additional computation through 35 and 39 respectively. Literal short-word controls. |
| history | METHODS.md, single.py and a1687.json | Two modes of the same no-seven code through 101 digits, the pinned original archive, adjacent two-five interval, 279 individual exponents and selected one-nine tests. |
| masks | NOTES.md and controls.json | Replayed lower lengths, neighbourhoods and signed differences. The public examples are synthetic. |
| subsets | verify.cpp and check.py | Ordered subset search at eight upper compositions and three lower overlaps. Timings are incidental. |
| switches | fourier.md, explicit.md and extension.py | Constants checked for the high-depth existence proofs, including each synthetic ending. Lower-depth constructions checked separately. No enumeration of the existential families. |
| structure | notes.md and radical.py | Direct finite screen through length 9,999 and analytical reductions. The application of Baker's explicit conjecture is conditional. |
| twoseven | gap-count.md and four-runs.md | Independent arithmetic controls, including all four illustrative points beyond the consecutive bound. |
| twonine | notes.md, subpower.md and wronskian.md | Moment, position, determinant and numerical threshold checks. The interpolation arguments are ordinary proof drafts. |

For standalone use, run scripts within their respective folders. Some standalone scripts write outputs there. The top-level launcher uses temporary copies. Mathematical notation is local to each chapter. The Markdown notes and source code here contain the derivations and explicit controls.

## Boundaries

The two general search programs use different enumeration designs and share a compiler and arithmetic library. The historical scanner is reused with an independent check of the retained pairs. The two no-seven passes share source code. No independent external reviewer, formal kernel run or priority check is implied. See [the ledger](REVIEW.md) for scope, provenance, failed inferences and suggested next tests.
