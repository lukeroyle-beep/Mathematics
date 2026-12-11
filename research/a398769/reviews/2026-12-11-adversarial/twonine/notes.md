# Two nines, centred moments and a determinant bound

These are proposed ordinary proofs and independent small computational checks. They have no formal verification or research milestone status. The starting point is the [Stage 4 reduction](https://github.com/lukeroyle-beep/Mathematics/blob/0248a088cad9b3cf6589f806a7a32effaf289545/research/a398769/stage4/README.md). The position of the units digit is zero. Write \(v_3\) for the exponent of three and interpret congruences with denominators prime to three using modular inverses.

## Exact obligation

Suppose the odd length is \(L\), the positions of the \(b\) nines are \(I\), and all other digits are threes. Put
\[
 R=(10^L-1)/9,\quad m=n/3=R+2\sum_{i\in I}10^i,\quad s=L+2b.
\]
The original condition is precisely \(3^{L+b}s\mid m\). In particular a high power of three in \(m\) alone need not suffice. The notation \(s\) here denotes the sum of the digits of \(m\), one third of the sum for \(n\).

## A restriction on the sum of the positions

Set \(h=(L-1)/2\), \(B=\sum_{i\in I}(i-h)\), \(C=\sum_{i\in I}(i-h)^2\). For every such word,
\[
 10^{-h}m\equiv s+18B+81\left(\frac{L(L^2-1)}{24}+C-B\right)\pmod{243}.
\]
Indeed \(10^r\equiv1+9r+81r(r-1)/2\pmod{243}\) for all integral \(r\), including negative values by the binomial series or multiplying the inverse. The baseline terms with indices from \(-h\) to \(h\) sum to the stated constant and quadratic terms, since \(\sum r=0\) and \(\sum r^2=L(L^2-1)/12\).

For a witness with \(L+b\ge5\), if \(27\mid B\), then \(81\mid s\). If also \(243\mid s\), then
\[
 C\equiv -L(L^2-1)/24\equiv b(4b^2-1)/12\pmod3.
\]
The substitution \(L\equiv-2b\pmod{243}\) is made before cancelling the single factor three in 24. For \(b=2\) the last residue is \(5/2\equiv1\). But the two offsets have opposite residues modulo three, so their squared sum is zero or two. This is impossible.

**Consequence for exactly two nines at positions \(i<j\).** If \(27\mid i+j-L+1\), the only possible case has \(v_3(L+4)=4\). Conversely, whenever \(243\mid L+4\), the first congruence modulo 81 forces \(9\mid B\). Thus every witness in that length class requires \(v_3(i+j-L+1)=2\). For \(L+4=3^a\), all positions satisfying \(i+j\equiv L-1\pmod{27}\) fail. Only \(a=4\) needed a finite test after the congruences. At \(L=77\), of the 110 pairs in this position class, the respective counts with \(v_3(m)=4,5,6,7,8\) are 76, 23, 6, 4, 1, far below the required 83. These include the 38 reflected pairs. No length smaller than five supports two nines and \(L+4=3^a\).

**Consequence with an unbounded number of nines.** If all nine positions belong to one residue class modulo three, \(27\mid B\) and \(243\mid s\), then \(C\equiv0\pmod3\) because all offsets are equal modulo three and their sum is zero modulo three. The formula requires \(9\mid L(L^2-1)\), hence \(L\equiv0,1,-1\pmod9\) since only one of three consecutive integers is divisible by three. As \(L\equiv-2b\pmod9\), only \(b\equiv0,4,5\pmod9\) can pass this filter. This removes an infinite family even with both digit counts growing. For example, take positive even \(b\equiv2\pmod9\), \(s=3^a\) sufficiently large that \(L=s-2b\ge3b+1\), and place the nines at the symmetric offsets \(\pm3,\pm6,\ldots,\pm3b/2\).

## A discriminant test for exactly two nines

Let \(L\ge5\), \(H=\lfloor\log_3(L-1)\rfloor\), \(K=2H+5\). Then \(K\le L+2\), by checking \(H=1\) and using \(2H+5\le3^H+3\) for \(H\ge2\). For all nonzero integers \(w\),
\[
 v_3(10^w-1)=2+v_3(w).
\]
This follows by cubing a unit equal to one modulo nine, which raises the valuation of its difference from one by exactly one. Raising to an exponent coprime to three preserves that valuation by factoring a difference of powers. Negative powers introduce only unit denominators.

Set \(t=i+j\), \(d=v_3(j-i)\). A necessary test \(3^K\mid m\) yields
\[
 R^2-16\cdot10^t\equiv4(10^i-10^j)^2\equiv3^{4+2d}\pmod{3^{5+2d}}.
\]
For each \(0\le d\le H\) this fixes at most one class of \(t\) modulo \(3^{3+2d}\) by the valuation formula. For each \(t\), there can be at most one unordered pair. If \(i<i'\) and both pairs have this sum, the difference of their contributions to \(m\) is \(2(10^i-10^{i'})(1-10^{j-i'})\), of valuation at most \(4+2H<K\). Counting possible \(t\) from 1 to \(2L-3\) and using \(\sum_{d\ge0}3^{-3-2d}=1/24\) gives at most \((2L-3)/24+H+1\) surviving pairs. This bound is useful for modest lengths.

## A sublinear bound uniform in the target

Let \(L\ge2\), with \(H,K\) as above, and let \(D\) be the smallest nonnegative integer with \(3^{3D+2}>(L-1)^2\). For any fixed residue \(T\), at most \(3^D\) unordered pairs \(0\le i<j<L\) satisfy
\[
 10^i+10^j\equiv T\pmod{3^K}.
\]
In particular the bound is \(O(L^{2/3})\). This applies to two nines with \(T=-R/2\), or any fixed background with two identical, interchangeable digit changes after dividing out their common coefficient. If this coefficient has positive valuation, the original divisor must provide \(K\) powers of three **after** that cancellation and the fixed term must also permit cancellation.

### Proof by a three-point determinant

Count each pair in both orders. Two distinct ordered solutions cannot share the first coordinate, since \(v_3(10^j-10^{j'})\le H+2<K\). Take any three with \(i_0<i_1<i_2\) and put
\[
 h_r=i_r-i_0,\quad k_r=j_r-j_0\quad(r=1,2),\qquad
 u=10^{i_0-j_0},\qquad U_a(z)=1-u((1+z)^a-1).
\]
The congruences imply \(10^{k_r}\equiv U_{h_r}(9)\pmod{3^K}\). Write \(d_r=v_3(h_r)\), \(d_{12}=v_3(h_2-h_1)\), and \(w=d_1+d_2+d_{12}\). Then
\[
 10^{k_1h_2}-10^{k_2h_1}\equiv G(9)\pmod{3^{K+\min(d_1,d_2)}},
 \qquad G(z)=U_{h_1}(z)^{h_2}-U_{h_2}(z)^{h_1}.
\]
Here both bases in each comparison are units, and cubing a ratio equal to one modulo \(3^K\) gains one power of three.

The constant and linear coefficients of \(G\) vanish. Its quadratic coefficient is \(u(1+u)h_1h_2(h_2-h_1)/2\). The factor \(u(1+u)/2\) is a unit. For each \(r\ge3\), \(r![z^r]G\) is an integral polynomial in \(h_1,h_2,u\) divisible in that polynomial ring by \(h_1h_2(h_2-h_1)\). To see integrality, expand
\[
 r![z^r]U_a(z)^b=
 \sum_{q=0}^r\binom bq(-u)^q
 \sum_{t=0}^q(-1)^{q-t}\binom qt(at)_{\underline r},
\]
where the subscript denotes the falling factorial. The inner sum is divisible coefficientwise by \(q!\), since on each monomial \(t^e\) the alternating sum counts surjections onto a labelled \(q\)-element set, a multiple of \(q!\). This cancels the denominator of \(\binom bq\). Antisymmetry and vanishing on either coordinate axis give the three polynomial factors. Since \(2r-v_3(r!)\ge5\) for \(r\ge3\), all terms of degree at least three evaluated at nine have valuation at least \(5+w\). The quadratic term therefore gives \(v_3(G(9))=4+w\).

As \(4+w\le4+2H+\min(d_1,d_2)<K+\min(d_1,d_2)\), the original difference of powers is nonzero with the same valuation. Applying the valuation formula once more gives
\[
 \Delta=h_1k_2-h_2k_1\ne0,\qquad
 v_3(\Delta)=2+d_1+d_2+d_{12}.
\]
If the three first coordinates lay in the same class modulo \(3^D\), then \(|\Delta|\ge3^{2+3D}>(L-1)^2\). Yet \(|\Delta|\) is twice the area of a triangle in a square of side \(L-1\), at most \((L-1)^2\). Equivalently the determinant is separately affine in each coordinate and its largest absolute value on the box occurs at a choice of corners. Thus each class contains at most two ordered solutions. Dividing by two proves the claim.

### Scope and controls

For \(b\ge2\), freezing \(b-2\) nine positions and counting each word once per choice of its two unfrozen nines bounds the number of surviving words by
\[
 \binom L{b-2}3^D/\binom b2
\]
whenever the original condition forces \(3^K\mid m\). The same argument can use two threes against a background of nines. The bound remains large when both counts grow, and one possible pair can suffice to defeat the conjecture.

The companion script checks the moment identity on 174,762 words of odd length through 17. It tests 2,283,872 pairs for odd lengths 5 through 301. Only \((L,i,j)=(185,103,174)\) survives \(3^K\mid m\), with \(v_3(m)=13\) against the required 190. It also fails the factor seven since \(m\equiv3\pmod7\). This is a check of a filter with a real survivor.

For the uniform determinant test the script groups 298,386 pairs by target at lengths 9, 27, 81, 243 and 729. It checks 106,744 triples of ordered points, including the determinant valuation, the quadratic term and the difference of powers. At length 81, \((0,15),(10,50),(13,74)\) have the same target 84,458 modulo \(3^{11}\). Their determinant is 135 of valuation three. These are genuine coincidences of the pair sums for an arbitrary target, distinct from the special target \(-R/2\) required by the two-nine problem.
