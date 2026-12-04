# Full-divisor rotation spacing and the queued Left to Solve review

Item: A398769-LTS-161498-full-divisor. This item is assessed within the existing
4 December morning review, not a separate automation, controller cycle or
numerical job. Its disposition is source review plus an independently checked
ordinary refinement; a fresh Lean kernel build remains unperformed.

The pinned external claim is
[Left to Solve PR 161498](https://github.com/lefttosolve2/open-math-agents/pull/161498),
head bea11731b5214842beab9754a4f001b552c820ae. The pinned proof is
[oeis-a398769.R1.H2.R1.H1.lean](https://github.com/lefttosolve2/open-math-agents/blob/bea11731b5214842beab9754a4f001b552c820ae/proofs/oeis-a398769.R1.H2.R1.H1.lean).
Exact source identities, dependency retrieval and inspection limits are recorded
in pinned-source-assessment.json. Inspection of source is not an independently
rebuilt Lean proof, and the author's checker claim is not substituted for one.

## Ordinary full-divisor lemma

Let N be a positive decimal word of length L with all digits nonzero, and let
D be any positive integer constant across its rotations. In the original
problem D=P*S, since both digit product and sum are rotation-invariant. Put

    Q=10^L-1, h=gcd(D,Q), M=D/h.

For a gap 1<=g<=L write N=B*10^(L-g)+C and N'=C*10^g+B. This includes the
full-turn gap g=L, where B=N and C=0. Direct subtraction gives

    10^g*N-N'=B*Q.

Conditional on D dividing N, it follows that

    D divides N'  iff D divides B*Q  iff M divides B.

The last equivalence uses D=hM, Q=hq and gcd(M,q)=1. No cancellation of a power
of ten is used, so gcd(D,10)=1 is not required. Because the prefix has nonzero
leading digit, 0<B<10^g. If M divides B then M<=B, and therefore

    g >= digits(M).

List all passing starting positions around the entire circle. If there are
k>=2, every successive gap, including the wraparound, obeys this lower bound;
the gaps sum to L. If k=1, use the full-turn gap L and the same lemma. If k=0,
the bound is immediate. Thus

    number of passing starts <= floor(L/digits(M)).

This counts starting positions even when two rotations have the same numeric
value. The proof needs neither primitivity nor distinct rotation values.

When 9 divides S, 9P divides D=P*S, so the 9P test is only a necessary filter.
Replacing D by 9P is valid for bounding filter starts, not for claiming a full
witness. The argument above retains the complete original divisor.

## Exact supplied length-63 control

For digit counts (59,0,3,1) of (3,5,7,9):

    S=207,
    P=3^61*7^3=43620501865197473416208971763829,
    D=P*S=9029443886095876997155257155112603,
    gcd(D,10^63-1)=gcd(9P,10^63-1)=81,
    D/81=111474615877726876508089594507563 (33 digits),
    9P/81=4846722429466385935134330195981 (31 digits).

Their quotient ratio is 23. Consequently the full-divisor spacing bound is
floor(63/33)=1, whereas its 9P-filter counterpart is floor(63/31)=2.
The exact integer comparison P^2 < 63^2*10^63 shows that the external
sufficient high-product criterion does not apply to this control.

This is a statement about what any passing starts could satisfy. No arrangement
of the multiset, passing rotation or full witness has been established. No
rotation enumeration or new search coverage is credited. Small positive,
negative, repeated-word, singleton and noncoprime-to-ten controls check the
ordinary identity and counting argument separately in the retained review.

## Relation to the standing unresolved problem

Even an upper bound of one start does not imply zero. The refinement therefore
does not close the two-five moving-position deadline or the original conjecture.
The retained whole-length endpoint is 1,000,002,000,000 inclusive. The inherited
actual-block question in MISSING_DIGITS.md remains the next mathematical target.
