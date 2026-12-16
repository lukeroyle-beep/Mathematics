# Sunday programme: first mathematical result

16 December 2026. Prepared in ChatGPT Work's cloud environment from campaign
`53c0b92fa03bc32126cde0481630278c2ba51d42`.

**Independently accepted ordinary proof:** a hypothetical A398769
counterexample with exactly one digit from {3,9} cannot have length divisible
by 9 but not 27. The proof also gives exact necessary local position classes
for the remaining 9-divisible lengths and a further modulo-49 restriction.

- [Proof](sparse-mixed.md), retained byte-for-byte at the reviewed digest.
  Its initial candidate label is historical; the separate audit records
  acceptance. There is no Lean kernel verification.
- [Independent mathematical audit](independent-audit.md).
- [First arithmetic checker](check_sparse_mixed.py) and [output](controls.json):
  28,168 physical positions, 56 lengths, 4,676 modulo-49 comparisons.
- [Independent checker](independent_check.py) and
  [output](independent-controls.json): 110,778 physical positions,
  111 lengths, 18,426 modulo-49 comparisons.

Both implementations pass under normal and optimised Python with identical
outputs within each implementation. They use different arithmetic enumeration
methods and different finite domains. Local survivors at lengths 135 and 1215
pass their full digit sums but fail the full product-times-sum divisor. These
positive local controls prevent a necessary condition being treated as sufficient.

The written argument establishes the infinite scope. Finite controls check its
arithmetic consistency. This result closes neither the unrestricted mixed
family nor the full conjecture and earns no whole-solution milestone. It does
not change any search endpoint or manufacture a Mac worker verification receipt.
No claim of priority over uninspected literature is made.

Run from this directory:

```sh
sha256sum -c SHA256SUMS
python3 check_sparse_mixed.py
python3 -O check_sparse_mixed.py
python3 independent_check.py
python3 -O independent_check.py
```

The [Sunday plan](../../programme/SUNDAY_PLAN_20261220.md) integrates this
result with the wider unresolved proof obligations. Mac adoption remains a
separate operational event requiring a genuine native acknowledgement.
