# An almost linear depth obstruction for the same decimal word

**Proposed elementary theorem.** There are infinitely many actual odd words on each of two supports, exactly \(\{3,9\}\) and exactly \(\{3,5,7,9\}\), with the full digit sum dividing the number and all non-three factors of the digit product dividing the quotient. The quotient also contains a growing number of factors of three, asymptotic to \(L/(50\log L)\), where \(L\) is length. Their exact three-adic valuation still falls far short of the product requirement. This obstructs tests requiring only a fixed power, any fixed power of the logarithm, or any depth \(o(L/\log L)\) at three, even if all other factors are retained. It does not obstruct additional restrictions on positions or a test at the true linear depth.

## Two compositions

For each integer \(m\ge3\), put \(A=3^{4m-1}\) and \(L=2A+1\). Count positions from the units at zero.

* Mixed case. Place 5 at zero, 7 at three and \(b=(A-3)/2\) nines. The remaining digits are threes.
* Two-digit case. Place \(b=(A-1)/2\) nines, using threes elsewhere.

The sum is \(S=9A=3^{4m+1}\) in both cases. Also \(n\equiv S\pmod{27}\), since both 3 and 9 multiply powers of ten equal to one modulo nine, and the exceptional 7 is at position three with \(10^3\equiv1\pmod{27}\). Define
\[
 B=b-2,\qquad r=\lceil25\log(20B)\rceil,\qquad H=2\lfloor B/r\rfloor,\qquad
 d=(A+3)/2,\qquad N=7\cdot3^{H-3}.
\]
All unsubscripted logarithms are natural. At \(m=3\), the two values of \(B\) are 88,570 and 88,571, with \(r=360\) and \(H=492\) in each case. As \(m\) increases by one, \(B\) grows by a factor between 81 and 82, so \(r\) grows by less than a factor two. Thus \(H\ge492\) and \(H>4m+1\) persist. The mixed digit product is \(35\cdot3^{L-2+b}\), and the two-digit product is \(3^{L+b}\).

## Independent changes

Reserve two pairs of positions \((1,2)\) and \((4,5)\). Use the other \(B\) pairs
\[
 (i,i+d),\qquad i=6,7,\ldots,b+3 .
\]
The two ranges of indices do not overlap since \(d>B\), and the largest index is at most \(A+4<L\). Each pair contains one 9 and one 3. Initially put each 9 at the lower position. All remaining ordinary positions are threes. Each of the first two switches changes the number by \(54\cdot10^i\) for its lower index \(i\), giving a change of two modulo three after division by 27. Switching zero, one or both therefore makes the resulting number \(n_0\) divisible by 81.

In the remaining pairs \(d\equiv6\pmod9\) and \(d\) is odd, so \(d\equiv3\pmod6\). Thus
\[
 c=6(10^d-1)/81
\]
is an integer coprime to 21. Indeed \(v_3(10^d-1)=2+v_3(d)=3\), while \(10^d\equiv-1\pmod7\). The resulting numbers are exactly
\[
 n=n_0+81c\sum_{i=6}^{b+3} e_i10^i,\qquad e_i\in\{0,1\}.
\]
Each is a word with the required composition. It suffices to realise a specified residue of this binary subset sum modulo \(N\), since we can require
\[
 n/81\equiv3^{H-4}\pmod{3^{H-3}},\qquad n/81\equiv0\pmod7
\]
simultaneously by the Chinese remainder theorem. The second condition is optional in the two-digit case. The first forces \(v_3(n)=H\) exactly.

## Every residue occurs

Choose the \(e_i\) independently with equal probabilities and write \(Z=\sum e_i10^i\). For each \(1\le t<N\) its characteristic function at that frequency has magnitude
\[
 \left|\mathbf E\exp(2\pi\mathrm{i}t Z/N)\right|
 =\prod_i\left|\cos(\pi t10^i/N)\right|.
\]
Let \(k\) be the smallest positive integer such that \(10^k>N\). Then \(k+1\le H/2\), since
\[
 N<3^H=9^{H/2}<10^{H/2-1}.
\]
The last strict inequality follows from \((9/10)^{22}<1/10\) and \(H/2\ge22\). In particular \(r(k+1)\le B\), so we can keep \(r\) disjoint blocks of \(k+1\) consecutive factors and bound any leftover factors by one.

For residues \(t\) modulo \(N\), set
\[
 F(t)=\prod_{j=0}^k |\cos(\pi t10^j/N)|.
\]
Each block product is \(F(10^a t)\) for its starting position \(a\). Multiplication by \(10^a\) permutes the nonzero residues, because \(N\) is coprime to ten. Hölder's inequality over the \(r\) blocks gives
\[
 \sum_{t=1}^{N-1}\left|\mathbf E\exp(2\pi\mathrm{i}tZ/N)\right|
 \le\prod_{a}\left(\sum_{t=1}^{N-1} F(10^a t)^r\right)^{1/r}
 =\sum_{t=1}^{N-1} F(t)^r,
\]
with the product over the selected starting positions.

For each \(0\le t<N\), let \(y_j\) be the representative of \(t10^j/N\) modulo one in \((-1/2,1/2)\), unique since \(N\) is odd. Set
\[
 w_j=10y_j-y_{j+1}\in\{-5,-4,\ldots,5\},\quad 0\le j<k.
\]
The vector \(w\) determines \(t\). Indeed two identical vectors would force the difference of the two final \(y_k\) values to be \(10^k\) times the difference of the initial values. Distinct residues have initial difference at least \(1/N\) in absolute value, so their final difference would exceed one. In particular only \(t=0\) can yield the zero vector.

The Euclidean triangle inequality gives \(\sum_j w_j^2\le121\sum_j y_j^2\). For \(|x|<\pi/2\), \(\log\cos x\le-x^2/2\), by integrating \(-\tan x\le-x\) on the positive half and using symmetry. Consequently
\[
 F(t)^r \le \exp\!\left(-\frac{\pi^2r}{242}\sum_j w_j^2\right)
 \le \exp\!\left(-\frac r{25}\sum_j w_j^2\right).
\]
Sum over the distinct nonzero vectors, enlarging to the whole nonzero integer box. As \(r\ge25\log(20B)\) and \(k\le B\),
\[
 \sum_{t=1}^{N-1} F(t)^r
 \le\left(1+2\sum_{q=1}^5 e^{-rq^2/25}\right)^k-1
 \le (1+10e^{-r/25})^k-1
 \le e^{1/2}-1<1.
\]
For every residue \(z\), finite Fourier inversion therefore gives
\[
 \Pr(Z\equiv z\bmod N)\ge \frac{2-e^{1/2}}{N}>0.
\]
This proves that the required orientation exists on one and the same decimal word. Multiplying the probability bound by \(2^B\) gives a lower bound on the number of orientations for the specified residue. At \(m=3\), \(k=235\) and the blocks use 84,960 of the available switches. The proof is existential and does not output a list of the switched positions.

## A stronger numerical instance

The uniform choice of \(H\) is conservative. The proof needs only \(H>4m+1\), \(r(k+1)\le B\) and \(r\ge25\log(20k)\) in the Fourier estimate. Here \(k\) must be recalculated from \(N=7\cdot3^{H-3}\). Indeed the last inequality gives \(10ke^{-r/25}\le1/2\) directly.

At \(m=3\), take \(H=800\), so \(N=7\cdot3^{797}\) and \(k=382\). With \(r=224\), we have \(r(k+1)=85{,}792\) and \(25\log(20k)<224\). For either support this gives more than \(10^{26{,}280}\) different words of length 354,295 with \(v_3(n)=800\) and \(v_3(n/S)=787\). For instance, the lower bound \(2^{88{,}570}/(3N)>10^{26{,}280}\) follows by integer comparison, using \(2-e^{1/2}>1/3\). Distinct orientations change the locations of the nines, so the words are distinct. These are existence counts, with no exhaustive enumeration implied.

**Spread can also be required.** In this example require a nine at position \(L-1\). Remove the last of the \(B\) long pairs, put threes in its two places, and put its nine at \(L-1\) instead. Set the two short switches anew to make the base divisible by 81. The \(B-1\) remaining long pairs are still consecutive in their lower indices. The same proof works because \(85{,}792\le 88{,}569\) and \(2^{88{,}569}>3N\cdot10^{26{,}280}\). Each word has a nine at position 1 or 2 as well as the leading nine. Their positions differ by at least \(L-3\). The count bound therefore still holds with this constraint. This does not impose the specific ending 9375 of the separate sum-1125 problem.

## What follows

In the mixed case the units digit enforces divisibility by 5, and 7 was imposed on this same word. Since \(S\) is a power of three, \(35\mid n/S\). In both families \(v_3(n/S)=H-4m-1\sim L/(50\log L)\), while the needed three-adic valuation of the quotient is \(L-2+b\) or \(L+b\). These are counterexamples to shallow-test exclusions and fail the original test by construction. No inference about a true counterexample follows.

The method fixes only the specified low-position digits in the mixed case. It does not imply that preselected compositions or the existing short diagnostic words have this depth.

## An extension retaining prescribed endings, with a growing seven factor

**Claim.** Fix any ending of between 4 and 98 digits of the form 9375 preceded solely by threes and nines. This includes all three synthetic endings in the public examples. There are infinitely many words with this exact ending that pass the whole digit sum, the entire non-three part of the digit product and order \(L/\log L\) powers of three in the quotient. The number of sevens may be one or may itself grow on the scale \(L/\log L\). The lengths and sums change. In particular the claim does not reopen any of the excluded cases at sum 1125.

Start again with integers
\[
 h\ge4,\quad A=125\cdot7^h,\quad L=2A+1,\quad
 U=\left\lfloor\frac{A}{800\log A}\right\rfloor,\quad 0\le t\le U.
\]
Use one five at the units, one seven at position 1, and \(3t\) further sevens at distinct multiples of three in \([\lceil7A/4\rceil,2A)\). Put
\[
 b=(A-3)/2-2t
\]
nines in total, including the prescribed ones and a leading nine. All other digits are threes. The sum is
\[
 S=3L+2+4(1+3t)+6b=9A=1125\cdot7^h.
\]
Since \(A\equiv2\pmod3\), the expansion \(10^i\equiv1+9i\pmod{27}\) gives \(n\equiv S+9\equiv0\pmod{27}\). The full factor at five is 625, ensured by 9375. The full factor at seven is \(7^{h+1+3t}\).

Let \(w\) count nines in the fixed suffix. Put a nine in each short pair \((100,101),(102,103)\), and in each of
\[
 B=b-w-3,\qquad (i,i+d),\qquad i=104,\ldots,103+B,
\]
where \(d\) is the least integer at least \(A\) congruent to 3 modulo 18. Each partner is a three. This uses exactly the required number of nines. To check space, \(A\ge300125\), \(\log A>12\), \(t\le A/9600\), and \(w\le98\). Thus \(0.49A<B<A/2\). The long pairs are disjoint and end before \(7A/4\), since their greatest index is at most \(103+A/2+A+17\). At least \(A/12-2\) multiples of three are available at the upper end, more than \(3t\).

The short switches set divisibility by 81 exactly as before. For the long switches \(v_3(d)=1\) and \(d\equiv3\pmod6\). Hence \(6(10^d-1)/81\) remains a unit at both primes. Use
\[
 H=12U,\quad N=7^{h+1+3t}3^{H-3},\quad r=\lceil25\log(20A)\rceil.
\]
Here \(U\ge h+1\). At \(h=4\) we have \(U=29\), and the quantity before flooring grows by a factor exceeding five at each step, since \(\log 7<2\) and \(\log A>12\). As \(7^4 3^{12}<10^{10}\), the number \(k\) of decimal digits of \(N\) is at most \(10U\). We have \(r\le32\log A\) from \(\log20<3\), hence
\[
 r(k+1)\le352U\log A\le0.44A<B.
\]
Also \(k\le A\), so \(r\ge25\log(20k)\). The Fourier argument applies unchanged, specifying \(n/81\) to be zero modulo \(7^{h+1+3t}\) and \(3^{H-4}\) modulo \(3^{H-3}\). Since 81 is a unit at seven, we get the full seven requirement and \(v_3(n)=H\). Consequently \(v_3(n/S)=H-2\sim 3L/(400\log L)\), far below the required \(L-2-3t+b\). These words fail the original condition.

**Numerical instance with the three synthetic endings.** For \(h=4,t=U=29\), take the stronger \(H=1060\) and \(r=240\). Then \(L=600251\), \(S=2701125\), \(b=150003\), and the word contains 88 sevens. The modulus \(7^{92}3^{1057}\) has \(k=583\) digits. Here \(25\log(20k)<240\) and \(r(k+1)=140160\le149902\le B\). All \(B\) switches vary. The 140,160 selected factors suffice to bound the error, and each leftover factor has absolute value at most one. Since \(2^{149902}>3N\cdot10^{44500}\), each permitted fixed ending individually has more than \(10^{44500}\) distinct completions meeting the relaxed conditions. Each has exactly 1060 factors of three against 750167 needed in \(n\). The count is per ending and need not be summed. The calculation in extension.py checks the parameters, placement, modular units, and lower bound. It does not enumerate the orientations.
