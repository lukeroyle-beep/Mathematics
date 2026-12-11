# Keeping the same composition while changing the suffix

This public replay uses three synthetic endings. Index the variable positions from zero just above 9375. At length 245 put nines at positions 0 through 26 for the first centre and at 0 through 4 and 27 through 46 for the second. At length 247 put nines at 0 through 24. Fill the remaining variable positions with threes. These choices reproduce the widths, weights and mutual separation of the two equal-length centres in the original experiment. The actual strings differ. Each neighbourhood is tested afresh. The signed difference test and the whole-composition checks are independent of these examples.

## A projection with no prefix weight fixed

Suppose there is one 5, one 7 and b nines, with all other digits 3. For S=1125 the sum is 3L+6+6b, so b=(373−L)/2. The required divisor is D=4375·3^(L+b). The factor 625 forces 9375, by extending the last four odd digits one by one, or by checking the 256 endings directly. In particular there is at least one 9 and one 3, so 127≤L≤371 and L is odd. This gives 123 compositions before further filtering.

Put R_j=(10^j−1)/9 and C=30000R_(L−4)+9375. For the remaining places let X be the decimal mask containing 1 for a nine and 0 for a three. Count leading zeroes in the width. Then n=C+60000X. The greatest common divisor of 60000 and D is 1875, which divides C. Consequently the exact test is

    X ≡ Y = −(C/1875) · 32^(-1)   modulo M = 7·3^(L+b−1).

Split X=U+10^t V, U the t variable low places immediately above 9375, V the d higher places. Choose d maximal with 10^d≤9M and d≤L−4, t=L−4−d. Then 0≤V≤R_d<M. Given U it suffices to decode the least nonnegative residue (Y−U)·10^(−t) modulo M and check its range, decimal alphabet and remaining weight. This uses the entire divisor. The test itself allows weight to move between U and V.

## Whole compositions

For L=127,129,…,155 we checked all 28,760,792 low masks in aggregate. The second calculation works with literal high prefixes between the all-three and all-nine words, examining every possible lift in that interval. It changes one digit at a time in Gray order. Both found zero witnesses. See low.csv and crosscheck.log.

For L=357,359,…,371 the search in ../subsets/verify.cpp writes the part above 9375 as a common digit plus substitutions at the minority positions. It enumerates each subset exactly once by splitting the sorted positions at the middle. When the first index of the upper half is p, a running hash table contains the sums for lower halves strictly below p. A filter rejects only absent keys, and the full modular keys are compared. The accumulated numbers of subsets must agree with binomial coefficients. No assignment even passed 3^37, a necessary factor. Lengths 127,129,131 are independent overlaps. The run covered 11 compositions, including these three overlaps. The smaller-modulus control re-enumerates the full lists of 161 and 122 surviving arrangements at lengths 129 and 365 respectively. The union is 23 compositions. The 100 odd lengths from 157 to 355 remain outside this whole-composition result. This is one fixed digit sum and one pair of counts for 5 and 7.

## Direct check around the three synthetic centres

At L=245 take (d,t)=(148,93). At L=247 take (149,94). Fix the last four digits. Around each of the three given low masks, toggle any zero to three of the t other digits. Change the prefix weight as required to preserve the original counts. For every resulting tail, project.py uses both the binary-mask congruence and ordinary decimal prefix intervals. Neither method finds a completion. The two centres of length 245 differ at 42 places, so the radius-three neighbourhoods are disjoint. A single move of a suffix nine changes two digits and is covered.

For a centre of weight w with f further nines required, the number of words at distance r is

    sum_i binomial(w,i)·binomial(t−w,r−i)·binomial(d,f+2i−r).

Here i is the number of nines removed. The code checks this identity against the sum over directly enumerated suffixes. The combined 406,786 suffixes represent 65,333,514,793,376,758,383,649,533,444,708,399,177,920 words. Even this covers less than 6×10^(−19) of each of the two suffix-compatible compositions. The denominator for each length is binomial(L−4,b−1).

## An obstruction applying to all tails at these two lengths

Suppose there are two distinct full witnesses of one composition. Let A be the difference of their U masks and B the difference of the corresponding V masks. Necessarily

    B ≡ −10^(−t) A  modulo M,   |B| ≤ R_d.

Both differences have decimal coefficients in {−1,0,1}. If A=0 uniqueness forces B=0, a contradiction. If their low strings differ in h places then A has h signed nonzero coefficients. Up to overall sign there are 2^(h−1)·binomial(t,h) choices. For each, check both possible representatives for B in the interval. Both representatives matter when 2R_d≥M. Signed decimal decoding is forced by the residue modulo 10. Repeated digits in {0,1,9} are replaced by coefficients 0,1,−1 respectively and subtracted before division. A valid d-place representation must finish at zero.

For h=1 through 4 the two lengths together give 48,826,613 signed patterns. The C++ recursion and a separate Python calculation with reversed indexing and a six-place preliminary filter agree that none has a permitted high difference. No tail or prefix weight assumption is needed in this difference calculation. Thus any two passing tails would differ at five or more places. Radius-two binary balls about passing tails are disjoint, so their number is at most

    floor(2^t / (1+t+binomial(t,2))).

This still allows a single isolated witness. These finite programs do not justify a distance bound at another length.

## A uniform extension with slack

The signed-block estimate in ../structure/notes.md yields an asymptotic statement across the whole alphabet. Write D0=3^(c3+2c9)·7^c7 for the part of the digit product coprime to ten. Fix ε>0 and positive integers j and h. For all sufficiently large L, two distinct passing words of the same composition cannot differ only within j intervals of total width at most log10(D0)−εL and at most h additional isolated positions. Indeed their difference is a nonzero multiple of D0 and can be grouped into at most j+h disjoint signed blocks of total width at most log10(D0)−εL+h. Every block of width w has coefficient of absolute value less than 10^w, by subtracting the two original substrings. This contradicts the stated estimate. Positions and composition may vary with L, but j,h,ε may not. No bound is supplied on the last exception. The finite checks above use an essentially maximal prefix, beyond what this positive-slack proof permits.
