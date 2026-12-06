# All lengths excluded for one terminal nine

Scheduled morning review, 6 December 2026. This completes the terminal-position
subfamily left open in the [previous review](../2026-12-05-evening/MOMENTS_AND_TERMINAL_BOUND.md).
It does not complete the full {3,9} milestone. The argument combines a short
exact congruence certificate with the independently reviewed analytic cutoff.
No length interval is enumerated and no numerical worker job is added.

## 1. Statement and full divisor

For every positive integer L, let n be the decimal word consisting of L-1
threes followed by one nine (n=9 when L=1). Then P(n)*S(n) does not divide n.

Indeed m=n/3=(10^L+17)/9 has L-1 ones followed by one three. Its reduced
sum is w=L+2. Write v=v3(w), W=w/3^v and K=L+1+v. The exact original test is

    P(n)*S(n) | n  iff  3^K*W | m.

Failure of its three-part suffices to disprove the full test. No converse
from a three-part success is used, and W is never discarded from the criterion.
The proof below covers all positive L, including the relevant interval endpoints.

## 2. Derive the certificate before calculating it

For t>=0, ten has exact multiplicative order3^t modulo3^(t+2). For d>0,

    v3(10^d-1)=2+v3(d).

An elementary proof writes d=3^u*q with3 not dividing q. Factoring10^q-1
gives valuation2, since the geometric sum is q modulo3. Each cubing adds
exactly one: for x=1 modulo3, x^2+x+1 has valuation1. This also proves the
asserted order. Its powers fill all3^t residues congruent to1 modulo9.
Since -17 is one of these residues, there is a unique r_t in[0,3^t) such that

    10^r_t = -17 mod3^(t+2),
    3^t | m  iff  L = r_t mod3^t.                         (2)

The previous review already proves v3(m)<L for L>=1,000,000. For the finite
complement, choose t=14 in advance: 3^14=4,782,969 exceeds one million.
Any candidate with14<=L<1,000,000 would require v3(m)>=K>=L+1>=15,
and therefore must lie in the single exponent class in(2). At most one
representative can lie in this interval. This is the finite candidate
condition; it is not a scan of the interval.

Starting at r_0=0, each root has exactly one lift among

    r_(t-1), r_(t-1)+3^(t-1), r_(t-1)+2*3^(t-1).

The certificate method was independently reviewed before its evaluation.
Fourteen such three-way steps require42 modular powers, with modulus at most
43,046,721. They take a fraction of a second and negligible memory; they do
not construct a million-digit integer. The independent verifier instead uses
the p-adic error coefficient and the unit correction to determine each digit,
with its own repeated-squaring implementation. It does not import the producer.

## 3. Exact certificate and interval exclusion

| t | r_t |
|---:|---:|
| 1 | 1 |
| 2 | 7 |
| 3 | 25 |
| 4 | 52 |
| 5 | 52 |
| 6 | 52 |
| 7 | 781 |
| 8 | 5,155 |
| 9 | 18,277 |
| 10 | 57,643 |
| 11 | 57,643 |
| 12 | 234,790 |
| 13 | 766,231 |
| 14 | 2,360,554 |

In particular, direct modular exponentiation checks

    10^2,360,554 mod43,046,721 = 43,046,704 = -17 mod43,046,721.

The order proof makes this certificate exhaustive for exponents, without
testing all exponents. Its canonical representative2,360,554 exceeds999,999;
subtracting its period4,782,969 is negative. Thus no positive L<1,000,000
satisfies3^14|m. Every L in[14,999999] consequently fails the required K.
The thirteen-stage root766,231 is a positive modular control: it satisfies
3^13|m but fails3^14|m. It is not a full witness, and no decimal integer of
that length is materialized.

For1<=L<14, the full divisor implies9|m since K>=2. Decimal digit sums
then imply9|(L+2), leaving only L=7. Here

    m=1,111,113=9*123,457,    123,457=1 mod3,
    v3(m)=2,    K=7+1+v3(9)=10,    W=1.

So this last case fails as well. This low-length argument is independent of
the inherited general search through75 digits; that existing coverage remains
valid and is not rerun or enlarged.

## 4. The analytic tail and theorem closure

The previous source-bound review applies Bugeaud-Laurent,
[Corollary2, printed page5](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf),
to bases10 and-17 at p=3, D=1, positive exponents L and1, with log A_i=3.
The bases are multiplicatively independent principal units. Its exact
coefficient is324/(log3)^4. The checked elementary envelope is

    v3(m) < 972*max(log L+1,12)^2 - 2 < L   (L>=1,000,000).

The source hypotheses, rational logarithm comparisons and monotonicity argument
were independently rechecked against the exact prior document and primary
source. At the cutoff the variable branch is below248,832 and the constant
branch139,968; each stays below L thereafter. This excludes the inclusive
tail[1000000,infinity). Together with Sections2-3, it proves the statement
for every L>=1. This is ordinary mathematics with independently replayed exact
arithmetic; no Lean formalization or kernel validation is claimed.

## 5. Why this does not close the single-nine or full milestone

At a general position0<=s<L, the reduced number is

    m=(10^L+18*10^s-1)/9,    beta_s=1-18*10^s.

The same order argument produces a root r_t(s), but its right-hand side now
varies with s. The terminal root2,360,554 cannot be reused at other positions.
Nor does rotating a hypothetical passing word to put its nine last preserve
divisibility by the full digit-product-times-sum divisor.

The same analytic theorem makes the dependence precise. Both10 and beta_s
are principal3-adic units. They are independent: |beta_s|>1 is odd and not
divisible by5, so it has a prime factor other than2 and5. Set
log A1=3 and log A2=3(s+1). These dominate the heights because
log(18*10^s-1)<log18+s*log10<3(s+1). The new coefficient is
324(s+1)/(log3)^4, and b'=L/(3(s+1))+1/3 <=(L+1)/3<L. Hence the same
generous comparison gives

    v3(m) < 972*(s+1)*max(log L+1,12)^2 - 2.               (3)

For every fixed s this eventually beats L; it is not a uniform loss for
s proportional to L. At s=L-1 the right side is much larger than K.
In particular, a fixed-position cutoff must not be mistaken for an
all-position cutoff. The rational bound exp3>18 used here follows from the
positive Taylor sum1553/80>18, and is retained in the controls.

Among these targets, the arbitrary-position single-nine route has only the
two linked variables L and s, and(3) identifies its precise current loss.
The many-three route must additionally control an unbounded set of positions;
the missing {5,7} block constraint still has no verified selection lemma.
We select the single-nine uniform estimate for the next review on that basis,
without assuming it is sufficient for the full milestone or will succeed.

The next justified proof task is to derive the exact lifting relation for
r_t(s) at the actual same position and seek a bound forcing a failure before
K=L+1+v3(L+2), uniformly for0<s<L. Compare its first missing estimate with
the unrestricted many-three carry bound v3(m)<L+b+v3(L+2b). Preserve the
prime-to-three factor whenever the three-part passes. A fixed-depth root
table or more fixed positions alone would not supply this uniform estimate.
Do not launch another residue scan or enlarge the retired exponent window.

The full {3,9} obligation still includes arbitrary single-nine positions and
multiple nines. The {5,7} route still needs a constraint selecting/excluding
the actual fourteen-digit block and a proof covering the complement of the
power-of-three sum subfamily. PR36 remains a distinct reviewed partial result.
There is no second milestone here: score20%, one of the original five gates.
The whole-length endpoint1,000,002,000,000 inclusive and full-conjecture bound
n<10^24 stay unchanged. Both one-time briefs retain completed dispositions.
No numerical queue, runtime snapshot, schedule, resource limit, sharing,
public submission or merge is changed by this work.
