# Higher moments and an effective terminal-nine bound

Scheduled evening review, 5 December 2026. This continues the morning's
[carry investigation](../2026-12-05/CARRY_OBSTRUCTIONS.md). It adds an ordinary
symbolic result and a narrow effective bound; no numerical search is extended.

## Original condition

Let m be an actual L-digit word in {1,3}, with b threes. Set n=3m,
w=L+2b, v=v3(w), W=w/3^v and K=L+b+v. Multiplication by3 has no decimal
carries, and the original combined condition is exactly

    P(n)*S(n) | n  iff  3^K*W | m.

Write f(x)=sum d_i*x^i and f(1+y)=sum B_j*y^j. Then m=f(10)=sum B_j*9^j.
The actual-word carry recursion C_0=B_0=w, C_(j+1)=C_j/9+B_(j+1)
applies after each successful division by9. The threshold requires floor(K/2)
mod9 tests and, for odd K, the final mod3 test. W remains necessary throughout.

## 1. Truncated moment updates close exactly

Appending a decimal digit d in {1,3} at the units end gives f_new(x)=x*f(x)+d.
Consequently

    B'_0=B_0+d,    B'_j=B_j+B_(j-1)  (j>=1).

The prefix B_0,...,B_r therefore updates without higher coefficients. When
the removed units digit d is known, the reverse recursion is

    B_0=B'_0-d,    B_j=B'_j-B_(j-1).

These identities also hold at degrees beyond the old polynomial, with its
missing coefficients zero. Thus transition closure itself is not the missing
lemma. A fixed prefix does not, however, generally determine B_(r+1), which
is needed when carry precision grows. A summary of integer moments is also
not automatically a finite-cardinality state space.

## 2. Actual primitive words with identical fixed prefixes

For any integer r>=0 define

    Q_r(x)=product(k=0,...,r)(x^(2^k)-1),    D=2^(r+1).

Every exponent from0 to D-1 is a unique binary subset sum, so every
coefficient of Q_r is +1 or -1. There are D/2 of each because Q_r(1)=0.
Let A+ and A- be their respective positions. Form two words on positions
0,...,D-1 with baseline digit1 and digit3 at A+ or A-, and prepend the same
leading1 at positionD. The two polynomials differ by2Q_r. They have

    L=D+1 (odd),    b=D/2=2^r,    w=2^(r+2)+1.

Their first r+1 moments B_0,...,B_r coincide: Q_r has a zero of order r+1
at1. The next coefficient differs by

    2*product(k=0,...,r)2^k = 2^(1+r(r+1)/2),

which is nonzero. Moreover

    v3(m+ - m-) = sum(k=0,...,r)v3(10^(2^k)-1) = 2(r+1),

by the elementary identity v3(10^d-1)=2+v3(d). Both words are primitive:
a repetition multiplicity divides L and b, whose gcd is1.

For r=1 modulo6, w=0 modulo9 and w=3 or4 modulo5. Thus an arbitrarily long
subsequence also passes these count filters. More generally, for any fixed
moment order R, choose r>=R in this subsequence. Equal moments through r
still leave a later coefficient undetermined. To refute determination of the
*immediate* next coefficient at orderR without count filters, use r=R.

This proves a limitation of exact coefficient reconstruction from a fixed
prefix. It does not prove different valuations for every such pair, disprove
an upper-bound invariant, rule out other summaries, or exclude all possible
finite-state arguments. In particular it does not disprove v3(m)<K.

## 3. Effective bound for a single terminal nine

This subsection concerns only m=R_L+2=(10^L+17)/9, namely b=1 with its
three at position zero. The corresponding original word n has one terminal9
and all other digits3. Arbitrary positions of the single9 are not included.

The primary source is Bugeaud and Laurent,
[Formes lineaires de logarithmes p-adiques](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf),
Corollary2, printed page5, with definitions on pages2-4. For multiplicatively
independent principal p-adic units alpha1,alpha2, positive exponents b1,b2,
D=[Q(alpha1,alpha2):Q]/f and log A_i>=max(h(alpha_i),log p/D), it gives

    v_p(alpha1^b1-alpha2^b2)
      <= 24*p*D^4*log A1*log A2 / ((p-1)*(log p)^4)
         * max(log b' + log(log p) + 0.4, 10*log p/D, 10)^2,
    b'=b1/(D*log A2)+b2/(D*log A1).

Apply this with p=3, alpha1=10, alpha2=-17, b1=L,b2=1. Both bases are
1 modulo3; the local and global fields give e=f=D=1. They are
multiplicatively independent, as the valuations at2 and17 force both
exponents in any multiplicative relation to vanish. Their heights are log10
and log17. Choose log A1=log A2=3. The exact coefficient is
324/(log3)^4, and b'=(L+1)/3. The source inequality is non-strict.

For a deliberately generous elementary envelope, use

    v3(m) < 972*max(log L+1,12)^2 - 2.                       (1)

Indeed 1<log3<6/5, log17<3 and log10<5/2; log(log3)<1/5.
Also b'<L for every positive integer L, so the first maximum entry is
less than log L+3/5, and the second is less than12. The exact coefficient
is less than324 and hence less than972. Subtract2 because 9m=10^L+17.
All logarithms here are natural.

The rational inequalities used here require no floating-point assumptions.
The series for e gives e<3: n!>=2^(n-1) for n>=2, with strict inequality
eventually. Positive Taylor partial sums give exp(6/5)>3, exp3>17 and
exp(5/2)>10; exact fractions are retained in the controls.

For every real x>=10^6, the right side of (1) is less than x. At x=10^6,
log x=6log10<15, so 972*(log x+1)^2<972*16^2=248832<10^6;
the constant branch is 972*12^2=139968<10^6. Also
(log x+1)^2/x decreases when log x>1, since its derivative has the sign
of 1-log x. Both branches stay below x for all larger x. Therefore

    L>=1,000,000  implies  v3(m)<L<K.

This is an all-length exclusion *above a cutoff for the terminal-nine
subfamily*, using a published theorem plus the explicit derivation here.
Failure of the three-part already rules out the full P*S divisor; it does
not assert a separate W exclusion. The bound is compatible with arbitrarily
large valuations in the morning's family because those lengths also grow.

## 4. Remaining obligations and justified next target

The fixed-prefix moment identities do not provide a proven valuation loss
before K. The terminal-nine theorem has a finite remaining interval below
one million; the retained general coverage through75 digits handles its
initial portion. No new check of lengths76 through999999 was performed.
There is also no theorem here for the one-nine word at position s>0,
whose reduced numerator is 10^L+18*10^s-1, or for unrestricted b.

The next proof-first task should seek an exact exponent-lifting certificate
for the terminal case's finite remainder, deriving its finite candidate
conditions symbolically before proposing any computation. Compare the
resulting scope and cost with the first missing uniform estimate for
10^L+18*10^s-1 at arbitrary0<=s<L and with the general many-three
carry bound. Prefer a justified proof target; do not blindly enumerate the
million-length remainder, extend an exponent scan, or treat a subfamily as
the full {3,9} milestone. Any future computation needs the normal reviewed
method, original-digit controls, explicit domain and resource limits.

For {5,7}, the actual fourteen-digit block still lacks its same-position
selection/exclusion lemma. The complement of the power-of-three sum family
also remains necessary for the full milestone. The independently reviewed
PR36 partial result remains visible; neither it nor this terminal theorem
earns a second milestone. Score remains20%, one of the original five gates.
All retained endpoints, including1,000,002,000,000 inclusive for whole-length
coverage and n<10^24 for the finite full-conjecture exclusion, are unchanged.
Both one-time handoff briefs retain their completed dispositions. There is
no new numerical job, runtime activation, scheduler, public submission or merge.
