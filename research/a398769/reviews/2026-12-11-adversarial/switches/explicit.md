# A direct construction of false positives

This is a deterministic complement to the stronger existence proof in fourier.md. It constructs actual arrangements without searching for an orientation by trial and error. It does not use an unproved conjecture.

Use m≥3, A=3^(4m−1), L=2A+1 and H=(m+1)^2. For the mixed version put a 5 in position zero and a 7 in position three and choose b=(A−3)/2 nines. For the other version take b=(A−1)/2 nines and no 5 or 7. All unassigned digits are threes. In both cases S=9A=3^(4m+1), and n≡S modulo 27 because the 3 and 9 digits multiply powers of ten equal to one modulo nine and 10^3 is one modulo 27.

A switch exchanges the threes and nines on two disjoint sets of equal cardinality. Reserve all sets and assign all remaining nines before making any switch. Two pairs (1,2),(4,5), initially with a nine at the lower place, allow the next ternary digit to be adjusted, since each adds 54·10^i, or 2 modulo 3 after division by 27. Use zero, one or both to reach 81 divisibility. In the mixed version also reserve pairs (6j,6j+3) for 1≤j≤6. Each adds a multiple of 81 and changes n by 2 modulo 7. Thus 7 divisibility can be imposed without spoiling the previous step.

For each h from 4 to H, write h−1 as a sum of z integers r_j between 3 and m+2, with z≤m. This is possible because the integer intervals [3z,(m+2)z] cover 3 through m(m+2) without gaps. Put d_j=2^j·3^(r_j−2) for 1≤j≤z. Their subset sums are distinct, by the least differing binary valuation. In a fresh interval starting at i use the switch with change

    Δn=6·10^i·product_j (10^d_j−1).

Expansion gives exactly 2^z distinct positions with equal numbers of positive and negative coefficients. Start with nines at the negative positions and threes at the positive ones, and exchange them to add Δn. Every d_j is divisible by six. Each factor has three-adic valuation 2+v3(d_j)=r_j by binomial lifting. Thus Δn is divisible by seven and has three-adic valuation h exactly. Use two disjoint translated copies of this switch. Their changes after division by 3^h agree and are nonzero modulo three. For h<H choose zero, one or two changes to reach the next power of three. For h=H choose residue one to force exact valuation H.

Each copy uses at most 1+(2^(m+1)−2)3^m < 2·6^m positions. The first 64 positions plus all allocated intervals occupy fewer than 64+4m(m+2)6^m places. This is below b at m=3, and increases by less than a factor ten per step while b increases by more than 81. Both threes and nines are therefore available in sufficient numbers, with ample space to put the remaining nines. The two filler choices in construct.py put them at opposite ends of the remaining interval.

The resulting quotient n/S has exactly m(m−2) factors of three and all required non-three product factors. It lacks the remaining powers of three. These words are deliberately invalid. For m=3 and 4 the program rebuilds each full decimal string and recomputes the residues in 400-digit chunks. Larger examples use the exact sparse representation. SHA-256 denotes the Secure Hash Algorithm with 256-bit output applied to the decimal digits with no line ending.
