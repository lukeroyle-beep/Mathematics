# A398769 • Full alphabet, through 47 digits

This is a finite computation with an ordinary proof of the search reductions. It is not formal verification. The search works directly over all four digits, including zero occurrences of any digit. It does not depend on any prior search archive or on any claim about a particular digit support.

## Exact claim and prerequisites

For a positive odd decimal integer with no digit 1, let P and S be its digit product and sum. If PS divides n, zero digits are impossible, and all digits are odd. Thus the alphabet is contained in {3,5,7,9}. Since S divides an odd number, the length L must be odd. A complete search for odd L from 1 through 47 therefore covers every n below 10^48, including length 48 by parity. It leaves length 49 and higher odd lengths open.

Each length has exactly binomial(L+3,3) digit multisets. The two searches generate them independently, one from counts and one from nondecreasing words. Two elementary facts permit early rejection.

* If 3 or 9 occurs, then 3 divides n and S. Consequently 9 divides PS and n, so 9 divides S. Equivalently one can test whether gcd(PS,9) divides S.
* Put D=PS=5^k M with M prime to 10. For k≤L, the final k digits must make an odd-digit multiple of 5^k. There is exactly one such suffix over {1,3,5,7,9}. To extend j places by one, the five possible added digits are distinct modulo 5 and the leading coefficient after division by 5^j is 2^j, a unit. The successive suffixes are 5, 75, 375, 9375, 59375, 359375, 3359375, 93359375, 193359375. The ninth is inadmissible. For k≥L, test the forced L places directly. The reverse implementation enumerates multiples of 5^min(k,L,9) explicitly and checks the available counts, independently of the forward recurrence.

## Forward proof

Write r for the forced suffix as an integer, m=L−k, and R_m=(10^m−1)/9. For k<L the number is uniquely
n = 10^k (3R_m + 2X) + r.
The m digits of X, padded on the left, lie in {0,1,2,3}, with prescribed counts after removing r. Since 2×10^k is invertible modulo M, X must lie in a single residue class modulo M. Let t be maximal subject to t≤m and 3R_t<M. For each available prefix of length m−t, subtract its contribution modulo M. The final t places are determined uniquely, because their value is at most 3R_t. Reject an impossible residue or any incorrect digit count. Decoding in four-digit chunks retains leading zeroes.

The small positive controls allow digit 1. Their offset is R_m in place of 3R_m and the largest lifted digit is 4.

## Reverse proof

Let A and B be the smallest and largest possible integer quotients, obtained by rounding the least (increasing digits) and greatest (decreasing digits) word divided by D inward. Skip A>B. Put h≥k as small as possible with Q=2×10^h / 5^k > B−A. For h<L, every suffix s of length h leaves an odd nonempty head, so
Dq ≡ s + 10^h (mod 2×10^h).
After cancellation of 5^k, M is invertible modulo Q, giving exactly one representative q=A+u with 0≤u<Q. If u>B−A the suffix is impossible. The search checks the next four digits where the unassigned head has at least four positions. It then recomputes Dq in full precision and checks length, all decimal counts, and the original divisibility test. Every surviving suffix contributes at most one quotient to the interval. The case h≥L would stop the program with an error unless k≥L was already handled directly.

The four-digit filter is maintained incrementally. For an added suffix value Δs, the least residue Δu is computed modulo Q. The head increases by (DΔu−Δs)/10^h, with a correction of −2M exactly when u+Δu wraps modulo Q. All head updates are stored modulo 10,000. Intermediate partially assigned suffixes always reserve the same h places. This filter is an optimisation of an exact congruence.

## Arithmetic and independence

Both programs use the GNU Multiple Precision Arithmetic Library for large integers. The forward program optionally stores residues in unsigned 128-bit integers when M fits. Subtraction adds no value beyond M−1. The reverse program enforces Q<2^127 and uses unsigned 128-bit quantities only for differences and modular additions. It enumerates at most 512 forced-suffix multiples, each smaller than 10^9. Other critical products are arbitrary precision. The independent Python script checks population counts by binomial interleaving and separately computes all control hits by direct division. It does not independently re-evaluate billions of divisibility decisions. All three paths share the mathematical definition and the decimal restrictions. The two compiled implementations also share a compiler and big-integer library.

## Reproduce

Use a C++17 compiler supporting unsigned 128-bit integers, GNU Multiple Precision development libraries, and Python 3.9 or later. In a working copy of this folder, run the following. The included outputs combine the 1–45 run and the length-47 run, with a single header each.

```sh
set -e
g++ -O3 -Wall -Wextra -std=c++17 mixed_front.cpp -lgmpxx -lgmp -o front
g++ -O3 -Wall -Wextra -std=c++17 mixed_quotients.cpp -lgmpxx -lgmp -o back
./front control > test_front_control.csv
./back control > test_back_control.csv
./front 1 47 > test_front.csv
./back 1 47 > test_back.csv
for part in front_control back_control front back
do
  cmp "test_${part}.csv" "${part}.csv"
done
python3 check_mixed.py
```

Counter definitions differ. Front probes count completed prefix choices and back suffixes count completed trailing choices. Neither counts individual integers tested by direct division. The two searches need only agree on the multiset population and the final hit count. Positive controls use the alphabet {1,3,5,7,9} through nine digits, then a 23-digit word with 21 ones and two threes. The latter has exactly ten hits in 253 placements.

## An independent all-length observation

Suppose L=3^a with a≥1 and exactly one digit e is 3 or 9. Write b for the number of fives. Four or more fives force suffix 9375, contradicting uniqueness of e. Since S=7L−2b+e−7 is divisible by 3, b≡1 modulo 3. Thus b=1 and it is the terminal digit. If a=1 the sum is 15 or 21, which fails divisibility by 9. For a≥2, 9 divides S only when e=9.

Let j be the position of that 9, counting from zero at the right. Then n=7R_L+2(10^j−1) and S=7L. Reducing modulo 7 forces 6 to divide j, because 10 has order 6 modulo 7. For x≥1, the power of 3 dividing 10^x−1 has exponent 2+v₃(x), as follows from the binomial expansion of (1+9)^x. In fact 10^x−1≡9x modulo 3^(4+v₃(x)), since each term of index u≥2 has valuation at least 2u+v₃(x)−v₃(u)≥4+v₃(x).

As 3^(a+2) divides n, cancellation of its two summands requires 2+v₃(j)=a. The sharper congruence then gives 0≡7L+18j modulo 3^(a+2). Divide by 9 and solve to obtain j≡L/9 modulo 3^a. As 0<j<L, only the odd position L/9 is possible, a contradiction. This excludes all power-of-three lengths with exactly one digit in {3,9}. It does not exclude arbitrary mixed words.
