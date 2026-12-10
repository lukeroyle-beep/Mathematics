# What the signed lift can decide about one nine

**Scheduled review, 9 December 2026 at 20:00 UK.** On three of the four physical moves of the nine, the selector already requires the first cancellation sign. Following the higher digits gives an exact pattern after a hypothetical exceptional word. The local equations also admit a formal state at the full passing threshold on the actual positions 66, 57 and 516. The missing input is the value fixed by the original decimal digits. Using those digits in ordinary size as well as modular arithmetic gives a second test: at any single-nine length, at most three possible whole-number quotients need to be examined.

## Normalize the actual lift

Put \(A=3^a,\ a\ge4,\ L_a=A-2\), with threes except for the nine at the unique preliminary position \(0\le s_a<L_a\), counted from the units digit. Write \(m_a=n_a/3,\ K_a=L_a+1+a\). Passing the original digit-product-times-digit-sum divisor \(3^{K_a+1}\) means \(v_3(m_a)\ge K_a\), including equality. The preliminary congruence is \(200\,10^{s_a}\equiv11-A\bmod 9A\). It gives \(3\mid s_a\) by reducing modulo 27, since 10 has order three there. Write \(Y=10^{A/9}\). The preceding review gives \(s_{a+1}=s_a+j A/9\), with \(j=-1,8,17,26\), and
\[
 R_a=900m_a=Y^9+1800\,10^{s_a}-100,\qquad
 R_{a+1}=Y^jR_a+G_j,\quad G_j=Y^{27}+(100-Y^9)Y^j-100 .
\]
The initial state \(u_a=R_a/(81A)=100m_a/(9A)\) is an integer: \(10^A\equiv1+9A\bmod81A\) by successive cubing and the preliminary congruence supplies the other term. In particular \(v_3(m_a)=a+2+v_3(u_a)\). With \(g_j=G_j/(81A)\) the exact update is \(3u_{a+1}=Y^ju_a+g_j\). A negative power of \(Y\) is a 3-adic unit. [Original signed lift, with its quadratic remainder](https://github.com/lukeroyle-beep/Mathematics/blob/7b595625f3709bf4340bde58327bf5499c3842b3/research/a398769/reviews/2026-12-09/REDUCED_SUM.md)

The linear term \(9(2+11j)(Y-1)\) in \(G_j\) gives \(g_j\equiv(2+11j)/9\bmod3\), as \((Y-1)/A\equiv1\bmod3\). The quadratic and higher terms disappear at this precision. For \(j=17\), \(v_3(g_j)=1\). The selector follows from integrality of the child:

| \(u_a\bmod3\) | \(j\) | Physical choice |
|---|---:|---|
| 0 | 17 | unique |
| 2 | 8 | unique |
| 1 | −1 | \(s_a\ge A/9\) |
| 1 | 26 | \(s_a<A/9\) |

The two last choices differ by the full child period \(3A\). The indicated choice is in \([0,3A)\). It is a multiple of three, so it also lies at or below the last permitted position \(3A-3\). For \(j=-1,8,26\) the selector forces the tie and the first opposite unit; these tests alone give no extra exclusion. On branch 17 it only forces \(3\mid u_a\).

## All higher terminal digits are possible in the local equations

On a branch already selected at a fixed physical position, \(u\mapsto(Y^ju+g_j)/3\) maps its entire admissible residue class bijectively onto \(\mathbf Z_3\). The inverse sends \(v\) to \(Y^{-j}(3v-g_j)\). Consequently any finite physical path allowed by the table admits any prescribed terminal state *as a system of local equations*. Relative to an actual path of length \(h\), an initial change \(3^h t\) preserves every selected branch and position and changes the final state by \(10^{s_{a+h}-s_a}t\). This follows by iterating the difference equation, losing just one power of three per step. The multiplier is always a 3-adic unit.

At the actual positions \(s_4=66,s_5=57,s_6=516\), the two moves are \(-1,17\). The literal decimal words give \(v_3(m_4),v_3(m_5),v_3(m_6)=6,8,8\). At length 727 the required valuation is 734. Vary \(u_4\) by \(9\cdot100\cdot10^{16}t\) with a nonnegative integer \(t\). Each induced change in \(m\) is integral and preserves seven final decimal places, including across the negative branch. The terminal increment in \(u_6\) is \(100\cdot10^{16}\cdot10^{450}t\), a unit times \(t\) at three. A linear congruence therefore realizes the three exact terminal valuations \(733,734,735\) of the formal \(m_6\) while preserving both selectors. At the altered predecessor the two terms have the opposite leading units required for extra cancellation. In the actual move from 57 to 516 their normalized residues are 1 and 7 modulo 9, giving no extra cancellation. The formal examples preserve the selectors and the applicable local sign rules, while changing this observed parent unit. These changed seeds are not the prescribed decimal words. This falsifies a uniform upper bound inferred solely from those rules and suffix data. It leaves the genuine integer fixed by the complete word as the unresolved case.

## What a deeply divisible actual word would force

Use the reviewed 3-adic constants \(\ell=\log10,\ \lambda=\ell/9,\ \eta=11\log(11/200)/\ell,\ C=50\lambda/11\) and the physical \(J_a=11s_a+A/9\). Set \(Z_a=(J_a-\eta)/A\), \(x_a=s_a/A\). Here \(Z_a\in\mathbf Z_3\): take logarithms of the preliminary congruence on principal units to get \(\ell(11s_a-\eta)\equiv-A\bmod9A\), and use \(\lambda\equiv1\bmod9\). Directly,
\[
 3 Z_{a+1}=Z_a+r_j,\quad r_j=(2+11j)/9\in\{-1,10,21,32\},\qquad x_{a+1}=x_a/3+j/27 .
\]
Integrality and the physical interval therefore give the same selector using \(Z_a\bmod3\). The earlier exact logarithmic target \(T_a=10^{A/9}(1-(10^A-1)/99)^{11}\) gives \(v_3(m_a)=a+2+v_3(Z_a-\log(T_a)/(A\ell))\). The correction has order \(a-2\) and leading coefficient \(-C\equiv-1\bmod3\) after that power is removed. Thus \(v_3(m_a)>2a\) exactly when \(Z_a/3^{a-2}\equiv-1\bmod3\), with integrality understood. If \(v_3(m_a)\ge3a-1\), the stronger condition is \(Z_a/3^{a-2}\equiv-C\bmod3^{a-1}\). [Exact target and first two precision thresholds](https://github.com/lukeroyle-beep/Mathematics/blob/1f683de9bde0c5e5119bc119d7c0475b3dbffc2d/research/a398769/reviews/2026-12-08/CANDIDATE_GAPS.md)

Start the same selector at the same \(x_a\), but with the ordinary integer \(t_0=0\) replacing \(Z_a\); put \(3t_{h+1}=t_h+r_j\). The first move is 17 and the subsequent moves repeat \((-1,8,-1,26,8)\). The integer states after the first step cycle through \(7,2,4,1,11\). Indeed iteration gives
\[
 t_h=11x_{a+h}+1/9-(11x_a+1/9)3^{-h}
\]
along this comparison path. For \(t_h=7,4\) it places \(x_{a+h}\) above \(1/9\), selecting \(-1\). For \(t_h=1\) we have \(h\ge4\); the last term in magnitude is below \(1/3\), placing \(x_{a+h}<1/9\) and selecting 26. The other cases have only one branch.

Write \(H=a-2\). An actual word with \(v_3(m_a)>2a\) follows the comparison path for exactly its first \(H\) moves and then departs: while the paths agree, \(Z_{a+h}-t_h=Z_a/3^h\). At \(h=H\) the state trit is \(t_H-1\bmod3\), so the next move differs. Conversely the initial \(H\) moves and this specified exit trit recover \(Z_a/3^H\equiv-1\bmod3\), an exact test at the original position. For \(1\le h<H\) each comparison state is a unit, hence \(v_3(m_{a+h})=a+h+2\) exactly.

If the initial word reaches \(3a-1\), put \(b=2a-2\). Now \(Z_b\equiv t_H-C\bmod3^{a-1}\). The log series gives \(\lambda\equiv64\bmod81\) from \(1-9/2+27\), and \(C\equiv70\bmod81\). For \(H\bmod5=1,2,3,4,0\) the orders of \(t_H-C\) are respectively \(2,0,1,1,0\). Each lies below \(a-1\) and \(b-2\), so \(v_3(m_b)=b+2\) plus that listed order. These are consequences for actual future words if an exceptional word exists. They do not eliminate an isolated exception.

## A full-divisor test with at most three quotients, at every length

Return to any length \(L\ge1\), \(0\le s<L\), and one nine among threes. The sum is \(3(L+2)\) and the product is \(3^{L+1}\). Let \(D=3^{L+3}(L+2)\), \(B=10^L-1\). The exact original condition is \(Dq=B+18\cdot10^s=3n\) for a positive integer \(q\). A factor 2 or 5 in \(L+2\) excludes the word immediately by its last digit. Otherwise \(D\) is invertible modulo every power of ten.

Split the position interval into consecutive bands of at most \(\lceil L/3\rceil\) positions. Each band \([l,h]\) satisfies \(h-l<L/3\), with at most three bands total. Its possible quotient lies in the **closed** interval
\[
 (B+18\cdot10^l)/D\ \le q\le\ (B+18\cdot10^h)/D,\qquad q\equiv-D^{-1}\pmod{10^l}.
\]
The congruence is vacuous for \(l=0\). The interval width is strictly smaller than \(10^l\), since \(18(10^{h-l}-1)<D\) by \(10^{L/3}<3^L\) and \(18<27(L+2)\). There is at most one candidate for the band. Take the first integer in its congruence class at or above the lower endpoint. If it also meets the upper endpoint, the remaining necessary and sufficient test is \(Dq-B=18\cdot10^s\) with the exponent in the band. This retains equality, all positions and the factor of \(L+2\), including its prime-to-three part. It reduces an arbitrary length to three quotient tests but supplies no last length to test. All three closed intervals at the already known \(L=727\) contain no integer of their required residue class. [Exact interval gaps and original words](controls.json)

## An effective exclusion near each rational fraction of the length

The height parameters in Bugeaud and Laurent's logarithm estimate may be enlarged. Choosing one proportional to \(L\) makes the logarithmic factor bounded at a fixed rational fraction. This strengthens the earlier \(L/(\ln L)^2\) position bands to a positive fraction of \(L\). Put \(F=B+18\cdot10^s=3n\) as above, so a full pass requires \(v_3(F)\ge L+3+v_3(L+2)\). All logarithms in the estimates below are ordinary natural logarithms. [Bugeaud and Laurent, Corollary 2, printed p. 5, and definition of \(b'\) on p. 4](https://irma.math.unistra.fr/~bugeaud/travaux/logpadicdef.pdf)

**Either end.** If \(s+1\le L/50000\) or \(L-s+1\le L/50000\), the single-nine word fails the full divisor. For the first inequality apply the corollary to \(10^L-(1-18\cdot10^s)\). For the second write \(d=L-s\ge1\) and apply it to \(10^s-1/(10^d+18)\); multiplication by \(10^d+18\) preserves the valuation. Both pairs are principal 3-adic units in the rational field, with field parameter 1. The second base in each pair has zero 5-adic valuation and absolute value different from one, proving multiplicative independence from 10. The rational heights of the second bases are respectively at most \(3(s+1)\) and \(3(d+1)\), by their displayed numerators and denominators. The exponents are positive in both applications, including the first when \(s=0\).

Choose log heights \(3\) and \(3L/50000\). These dominate the required heights and \(\ln3\). The weighted exponent \(b'\) is at most \(50000/3+1/3\). The theorem's maximum of \(\ln b'+\ln\ln 3+0.4,\ 10\ln3,\ 10\) is at most 12. Thus \(v_3(F)<324\cdot144 L/50000<L\), as \(\ln3>1\). This is an explicit exclusion for all lengths satisfying either displayed inequality.

**Interior.** Fix \(1\le p<q,\ 0<s<L\), and write \(d=qs-pL,\ B_0=|d|+p+1,\ H=q^3 3^{v_3(q)},\ C_q=100000H^2\). If
\[
 |qs-pL|+p+1\ \le\ L/C_q ,
\]
then the word fails. We use the previous polynomial argument for \(G(X)=X^q-10^d(1-18X)^p\): \(v_3(G(10^s))=v_3(F)+v_3(p)\), and only \(3^{v_3(q)}\) roots, counted with multiplicity, contribute. Each contributing root \(\alpha\) is a principal unit multiplicatively independent of 10, with field parameter \(1\le D_\alpha\le q\) and \(D_\alpha h(\alpha)<4B_0\). These facts cover negative offsets and reducible polynomials. [Reviewed root and height proof](https://github.com/lukeroyle-beep/Mathematics/blob/9d9dee5f725770c9d2cb6a4fe46485bb95165793/research/a398769/reviews/2026-12-07-evening/FIXED_INDEX.md)

In the corollary choose \(\log A_1=3,\ \log A_2=4L/(C_qD_\alpha)\). The second parameter is at least \(4B_0/D_\alpha\). Now \(b'=sC_q/(4L)+1/(3D_\alpha)\le C_q\). The maximum in the estimate is at most \(13+2\ln H\le13\sqrt H\); the last inequality follows at 1 and by differentiation for \(H\ge1\). The coefficient before this squared maximum is at most \(432q^3 L/(C_q(\ln3)^4)\) for each root. Summing yields \(v_3(F)<432\cdot169\,H^2 L/C_q<L\), as claimed. For example at \(L\ge 2(p+1)C_q\) the entire fixed interval \(|s/L-p/q|\le1/(2qC_q)\) is excluded. The offset inequality alone should be used at its finite endpoints. These are effective position restrictions; they leave uncovered positions and do not imply a last exceptional length.

## Next proof target for an isolated word

The local lift determines why the highest branch has an especially restrictive ordinary-size test. Write \(N=3^{a-2}\), so the child length is \(27N-2\), and \(M_N=D_{\rm child}=81N\,3^{27N}\). On branch \(j=26\) the physical exponent is \(s_{a+1}=26N+d\). In fact \(0\le d=s_a<N\), and \(3\mid s_a\) gives \(d\le N-3\). Dividing the full congruence by the unit \(10^{26N}\) gives the following exact equality at the selected position:
\[
 I_N=[10^{-26N}]_{M_N}=10^{N-2}+18\cdot10^d .
\]
Brackets denote the least nonnegative residue. The right side is positive and below \(M_N\), so the congruence has no wraparound in ordinary size. Conversely equality at the same \(d\) implies the full pass. A proof that \(I_N\) escapes the inclusive interval \([10^{N-2}+18,\ 10^{N-2}+18\cdot10^{N-3}]\) is sufficient. A value in the interval would still need the exact power-of-ten difference at the selected position.

There is a recurrence on this single inverse with no unknown word position. Put \(z=10^{26N}I_N-1\), a multiple of \(M_N\). Since \(M_{3N}\mid M_N^3\),
\[
 I_{3N}=\big[I_N^3(1-3z+6z^2)\big]_{M_{3N}} .
\]
Multiplication by \(10^{78N}\) verifies it by \((1+z)^3(1-3z+6z^2)\equiv1\bmod z^3\). At \(N=9,27\) the inverse has respectively 119 and 351 decimal digits; the interval permits at most 8 and 26. These two controls address the inverse's arithmetic, independently of which branch these actual transitions take.

The next assignment is to use this cubic lift and the ordinary interval to prove escape on the highest branch, or to establish a bound on a genuinely selected position when an inverse enters the interval. Keep the least-residue reduction and the exact power-of-ten condition together. A proof for this branch would still leave the other three moves, other length families, and words with several nines. The separate \(\{5,7\}\) obligations and PR #36 retain their earlier status. One of five milestones is earned.
