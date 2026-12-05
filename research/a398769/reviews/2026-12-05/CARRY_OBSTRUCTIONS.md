# Limits of the first-moment carry route

Scheduled morning review, 5 December 2026. This continues the exact
[carry formulation](../2026-12-04-evening/PROOF_TARGETS.md), rather than
repeating either completed one-time brief. The results below are ordinary
algebra with independent original-digit controls. They do not settle {3,9}
or earn a solution milestone.

## Contract

Let m be an actual L-digit decimal word in {1,3}, with b threes at positions
A, counted from position zero. Put n=3m, w=L+2b, v=v3(w), W=w/3^v and
K=L+b+v. The original digit condition is exactly

    P(n)*S(n)|n iff 3^K*W|m.

With B_j=binom(L,j+1)+2*sum(i in A)binom(i,j), the prior identity gives
C_0=w and, after each exact division by nine,
C_(j+1)=C_j/9+B_(j+1). Testing 3^K|m requires floor(K/2) successful mod9
tests and, when K is odd, the final mod3 test. These are tests on the same
actual word. The prime-to-three factor W is never dropped from the full test.

## 1. Every interior count can pass the first arrangement test

For 0<b<L, the sums T=sum(A) over b-element subsets of {0,...,L-1}
attain every integer in the interval

    b(b-1)/2 <= T <= b(2L-b-1)/2.

Proof: subtract the lower endpoint and write the desired offset as bq+r,
0<=r<b. Take positions a_i=i+q, for i=0,...,b-1, and add one to the final
r positions. They are strictly increasing. If r=0 then q<=L-b; if r>0
then q<=L-b-1. Thus the final position is at most L-1, and the sum has
exactly the desired offset. This proves attainability, not merely a bound.

Suppose 9|w. The next carry is

    C_1 = w/9 + binom(L,2) + 2T.

If b(L-b)>=8, the interval contains nine consecutive integers, and hence
every residue modulo9. Since2 is invertible modulo9, some actual arrangement
has 9|C_1. Together with 9|C_0, it satisfies 81|m. In particular, for every
L>=9 and every interior b with 9|(L+2b), such an arrangement exists, because
b(L-b)>=L-1>=8. The statement also applies when the existing parity and
factor-five count filters are imposed; it does not assert those filters pass
for every L,b. Pure words b=0 or b=L are outside this interior-count theorem.

Consequently no argument asserting that the first arrangement-sensitive carry
always fails can close all these count cases. This does not show that the
arrangement passes the much larger exponent K, the factor W, or the full test.

## 2. Equal first moments do not determine later valuation

At L=11, b=8, w=27 and K=22, use the following missing-position triples;
A is their complement in {0,...,10}. All three have sum(A)=34, C_0=27
and C_1=126. Nevertheless their next carries and valuations differ:

| Missing positions | m | C_2 | v3(m) |
|---|---:|---:|---:|
| 2,9,10 | 11333333133 | 345 | 5 |
| 4,7,10 | 13313313333 | 365 | 4 |
| 4,8,9 | 31133313333 | 369 | 6 |

These are named controls inside the retained 75-digit coverage, not a new
enumeration. Direct original digits of n=3m confirm the full divisor fails
in each case. The examples refute determination of the later valuation from
L,b and the first position moment alone. They do not refute an upper-bound
invariant that also uses higher moments or other arrangement information.

## 3. A fixed carry allowance per nine is false even for primitive words

A tempting stronger shortcut would be a constant C with

    v3(m) <= v3(L+2b) + C*b

for every such word. This is false for every fixed real C, even with b=1
and odd L, and with nonperiodic mixed words.

Take m=R_L+2, where R_L=(10^L-1)/9. Its digits are L-1 ones and a single
terminal three, so b=1, and n has L-1 threes and a terminal nine. Then

    3^t|m iff 10^L = -17 mod3^(t+2).

The elementary identity v3(10^d-1)=2+v3(d) gives ten order3^t modulo
3^(t+2). Its powers are precisely the 3^t units congruent to1 modulo9.
Since -17 is such a unit, there is a unique exponent class L modulo3^t.
It contains infinitely many positive odd lengths: select the odd lift
modulo2*3^t and add multiples of that modulus.

For t>=4, reduce this class modulo81. Exact arithmetic gives
10^52=712=-17 modulo729; uniqueness of the order81 exponent class implies

    L=52 mod81,    w=L+2=54 mod81,    v3(w)=3.

Thus v3(m)>=t can be arbitrarily large while b=1 and v3(w)=3 remain fixed.
Taking t>3+C contradicts the proposed bound. A nontrivial repetition of a
shorter block would repeat its count of threes; that count is one, so these
words are primitive. The obstruction cannot be dismissed as a repeated-word
example already excluded by an inherited theorem.

For every t>=4 one can also force exact valuation t: among the three lifts of the root
class modulo3^(t+1), exactly one is the next root and the other two fail it.
Choose either nonroot lift and then an odd representative L>t. Adding
multiples of 2*3^(t+1) retains both conditions. This gives infinitely many
actual words with v3(m)=t, v3(w)=3 and K=L+4>t. They pass any preassigned
number of early carries but fail the full threshold. This is not a
counterexample to the intended all-length bound v3(m)<K. The progression step
2*3^(t+1) is coprime to5, so one may additionally choose infinitely many of
these lengths with 5 not dividing w; the construction does not depend on
failure of the existing factor-five filter.

## 4. A fixed, independently reproducible counterexample to C=1

Five ternary exponent lifts give L=52 modulo243. Its least positive odd
representative is L=295. For the word m=R_295+2 and n=3m, direct arithmetic
gives

    b=1, w=297=27*11, v3(w)=3, v3(m)=5, K=299,
    m=3 mod11.

Thus v3(m)=5 exceeds v3(w)+b=4. The actual word also fails the true
three-part threshold and the prime-to-three factor11; it is not a witness.
The control constructs one word from a proved exponent class. It does not
enumerate new lengths, extend the 75-digit search or establish coverage of
any length295 family. Its purpose is to falsify the proposed carry shortcut.

## 5. What remains and the next justified assignment

No universal invariant forcing failure by the moving threshold K has been
proved. The first-moment test has actual survivors, first-moment twins have
different later carries, and a fixed extra allowance per nine is impossible.
These conclusions narrow the proof requirements; they do not falsify the
stronger three-part target v3(m)<L+b+v3(L+2b).

The next scheduled review should investigate a genuinely length-dependent,
arrangement-sensitive valuation bound for primitive {1,3} words, retaining
the exact higher binomial moments. Test a proposed bound first against the
three moment twins and the terminal-three construction above. Determine
whether a finite state summary of higher moments can support induction with
a proven loss below L+b, or identify precisely why the proposed state fails
to retain the next required coefficient. If no justified invariant is found,
record that blocker and compare an effective bound for the one-three
exponent equation with the unrestricted many-three obligation; a one-three
result alone would not earn the full {3,9} milestone. No longer search window
or retired exponent scan is justified by this review.

The original full product-times-sum divisor, every endpoint, all other
residual digit families, the retained whole-length bound and the finite
75-digit scope remain unchanged. No runtime method, numerical job or schedule
is added. Both prior one-time briefs retain their completed dispositions.
The Site score remains one of five earned milestones, 20%, with no guarantee
of a second milestone by Sunday 6 December.
