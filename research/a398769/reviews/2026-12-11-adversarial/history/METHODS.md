# Independent A398769 audit • 11 December 2026

All display indices start at the units digit, numbered zero. Let P be the product and S the sum of the digits. These finite checks are reproducible mathematical computations. They do not certify an all-length theorem or a Lean proof.

## Every word over {3,9} through 101 digits

For L digits with b nines, write m = n/3 and D = 3^(L+b)(L+2b). The original condition is D | m since S = 3(L+2b) and P = 3^(L+b). Let R_j = (10^j−1)/9. The digits of m are ones and threes. Parity requires L odd. Its digit sum L+2b must be divisible by 9 when L+b ≥ 2, and by 3 otherwise. A factor 5 in D contradicts the final digit. Finally D must not exceed the largest arrangement R_L + 2R_b 10^(L−b). These tests reject 2,600, 2,351, 59 and 8 length/count pairs in that order, leaving 234 of 5,252.

In the first parametrisation m = R_L + 2X. The decimal digits of X are zeros and ones, including leading zeros, with b ones. In the second m = 3R_L − 2X with L−b ones. Since D is odd, X must be congruent modulo D to Q = −R_L/2 or Q = 3R_L/2 respectively, with division taken modulo D. Choose the largest k ≤ L with 2^t R_k < D. The first run uses t = 27, the second t = 29. Split the L−k higher positions between two groups, consecutive in the first run and interleaved in the second. For each high-digit assignment let A and B be its two decimal contributions. A valid lower part must equal exactly the least nonnegative residue z of Q−A−B modulo D, since 0 ≤ z ≤ R_k < D. The final test checks this bound, every one of its k decimal digits and the required count with the same higher assignment. Every accepted candidate is checked by the original decimal predicate as well.

To avoid iterating over every pair of half assignments, put W = 2^64. Scale the residue of Q and each selected negative high-place contribution modulo D by W/D. Use integer division rounding down in the first run, up in the second. There are at most 102 contributions, so the total error is strictly less than 128 units and is one-sided. Let U = floor(W R_k / D). In the circular range modulo W, a true lower part must give a rounded total in [−128,U] for rounding down, or [0,U+128] for rounding up. This includes wraparound and both endpoints. Unsigned 64-bit additions implement reduction modulo W exactly. The range is shorter than 2^41, so subtracting the second half's key leaves at most two of the 2^23 buckets, each covering 2^41 consecutive values. Enumerate every first-half entry in those buckets and check the rounded total, digit counts and unrounded congruence. No floating-point estimate is used. Bounds on the two half populations are checked independently by summing binomial coefficients.

Each run first checks all 770 small length/count/divisor controls by direct enumeration over lengths 1 through 11 and tests 604 positive controls at lengths 23, 39, 59, 75 and 101. The large controls set the test divisor to an extremal reduced word of each composition. A reduced word lies between R_L and 3R_L, so no other odd multiple of that divisor has the prescribed composition. Across all 1,374 controls each run finds 7,559 expected hits. Controls using an artificial divisor do not claim a solution to the original problem.

| Mode | Partial assignments | Exact pair rechecks | Full witnesses |
|---|---:|---:|---:|
| Consecutive groups, floor | 209,865,832 | 248,214 | 0 |
| Interleaved groups, ceiling | 245,803,088 | 154,474 | 0 |

The two modes share code. Their agreement reduces the risk of a splitting or rounding error. The Python coverage check recomputes exclusions, partitions, cumulative counts and conservative scaling errors, without replaying the pair search. The largest stored group contains 12,236,830 entries. The previously proved no-seven reduction extends the exclusion to all candidate words without a seven. Parity also rules out length 102.

Use a 64-bit Linux environment with Python 3.9 or later, a C++17 compiler and the GNU Multiple Precision Arithmetic Library development headers. In a working copy of this directory run

```sh
g++ -std=c++17 -O3 nine101.cpp -o nine101 -lgmpxx -lgmp
./nine101 > nine101-output.txt
g++ -std=c++17 -O3 -DCOMPLEMENT nine101.cpp -o comp101 -lgmpxx -lgmp
./comp101 > comp101-output.txt
python3 audit101.py
```

## Historical {5,7} interval

The historical source is [the archive at the reviewed revision](https://github.com/lukeroyle-beep/Mathematics/blob/0248a088cad9b3cf6589f806a7a32effaf289545/research/a398769/five-seven/prime-sum/evidence/trillion-evidence.zip). To reproduce the first command below, place that archive beside the script as `archive.zip`. Its expected SHA-256 (Secure Hash Algorithm, 256-bit) digest is `b657f158d6362c77c570b87c3c193fe54c6f3c385889379edf5bf79b71f05c0a`. The script checks that digest, all 27 internal digests and the candidate table. It rebuilds and runs the archived floor-sum scanner, then compares every produced pair with the archived table. This reuses one existing enumeration algorithm. The separate residue calculation constructs the decimal blocks independently by repunits, retains every original digit and checks all 74,601 retained pairs. All fail the sum and the largest exponent of 7 dividing any is 27. The 182 low-length cases through length 29 are checked separately.

For the adjacent interval the new code solves every position at depth 14 by a different representation. Let Q = 7^7 and T = 6·7^6. The order of ten modulo 7^m equals 6·7^(m−1), since it is six modulo 7 and 10^6−1 has exactly one factor 7. The target for 10^i is (7·10^L−25)/18. Its residue modulo 7 first forces i ≡ 3 modulo 6. A table gives the unique i₀ modulo T matching modulo Q. Write i = i₀+jT and 10^T ≡ 1+cQ modulo Q². The linear congruence 1+jcQ ≡ target·10^(−i₀) modulo Q² gives one j modulo Q, since 7 does not divide c. All resulting positions in [3,L) are visited and checked by exact repunits modulo 7^28. Across the next million odd lengths, 1,720,518 positions reach depth 14, including 246,147 at depth 15 or above. The maximum is 21. At every such length the actual requirement is L−2, far larger.

```sh
python3 history.py
python3 tail.py
```

## Named power-of-three digit sums

For a = 31,37,…,1699, let S = 3^a, L = (S+4)/7 and d = 3^(a−2). A full witness with fives at positions zero and i needs 10^i ≡ (7·10^L−25)/18 modulo S, with the division by 9 taken before reducing, and i ≡ 3 modulo 6. The order of ten modulo S is d. The unique odd exponent s in [0,2d) represents any admissible position because L < 2d. The final length at a = 1699 supplies a common target for ternary lifting, since for every earlier a the difference in lengths is divisible by 3^a and the order modulo 3^(a+2) is 3^a. The program then rechecks each representative directly using the corresponding length. Ninety lie outside the word. The other 189 all fail by the fifth power of seven at the latest. The data file for a = 1687 records s ≥ L as an explicit certificate, which can be checked independently using the following code.

```sh
python3 family.py
python3 - <<'PY'
import json
with open('a1687.json') as stream:
    r = json.load(stream)
a = r['a']
S = 3**a
L = (S+4)//7
s = int(r['s'])
assert a == 1687 and 7*L == S+4 and int(r['L']) == L
assert L <= s < 2*(S//9) and s%6 == 3
assert (7*pow(10,L,9*S)-18*pow(10,s,9*S)-25)%(9*S) == 0
print('Confirmed position outside the word')
PY
```

These independent checks leave the historical machine's dispatch and completion records untouched.
