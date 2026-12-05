"""Independent named controls, not an enumeration or coverage extension.

No producer imports; all checks remain active with Python -O.
"""
from fractions import Fraction
import json
from math import comb, factorial, gcd, prod


def require(ok, why):
    if not ok:
        raise ValueError(why)


def valuation(n, p=3):
    require(n != 0, "zero has no finite valuation")
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def moments(digits, upto):
    return [sum(d * comb(i, j) for i, d in enumerate(digits) if i >= j)
            for j in range(upto + 1)]


def value(digits):
    return sum(d * 10**i for i, d in enumerate(digits))


def original_control(n):
    digits = [int(c) for c in str(n)]
    p, s = prod(digits), sum(digits)
    return {"n": str(n), "P": str(p), "S": s,
            "P_divides": n % p == 0, "S_divides": n % s == 0,
            "PS_divides": n % (p*s) == 0}


def carry_test(B, threshold):
    carry = B[0]
    for j in range(threshold//2):
        if carry % 9:
            return False
        carry = carry//9 + (B[j+1] if j+1 < len(B) else 0)
    return threshold % 2 == 0 or carry % 3 == 0


def reduced_control(ds):
    m, length, b = value(ds), len(ds), ds.count(3)
    w = length + 2*b
    v = valuation(w)
    W, K = w // 3**v, length + b + v
    original = original_control(3*m)
    require(original["PS_divides"] == (m % (3**K*W) == 0), "full divisor mismatch")
    B = moments(ds, length - 1)
    require(sum(B[j]*9**j for j in range(length)) == m, "Taylor identity")
    low_controls = {}
    for threshold in (0, 1, 2, 3, 4, 5, 6, K):
        passed = carry_test(B, threshold)
        require(passed == (m % 3**threshold == 0), "even/odd carry endpoint")
        low_controls[str(threshold)] = passed
    require(set(str(3*m)) <= {"3", "9"}, "original alphabet")
    return {"m": str(m), "L": length, "b": b, "w": w,
            "W": W, "K": K, "v3_m": valuation(m),
            "carry_controls": low_controls,
            "original": original}


def main():
    pairs = []
    for r in (0, 1, 2, 3, 4, 7):
        # Coefficient product constructed independently by sparse multiplication.
        coefficients = {0: 1}
        for k in range(r+1):
            next_coefficients = {}
            for i, c in coefficients.items():
                next_coefficients[i] = next_coefficients.get(i, 0) - c
                j = i + 2**k
                next_coefficients[j] = next_coefficients.get(j, 0) + c
            coefficients = next_coefficients
        N = 2**(r+1)
        require(set(coefficients) == set(range(N)), "Prouhet support")
        require(set(coefficients.values()) == {-1, 1}, "Prouhet coefficients")
        left = [2+coefficients[i] for i in range(N)] + [1]
        right = [2-coefficients[i] for i in range(N)] + [1]
        B, D = moments(left, r+1), moments(right, r+1)
        require(B[:r+1] == D[:r+1], "equal prefix moments")
        difference = B[r+1] - D[r+1]
        require(difference == 2**(1+r*(r+1)//2), "first unequal coefficient")
        require(value(left)-value(right) == 2*prod(10**(2**k)-1 for k in range(r+1)), "exact polynomial difference")
        require(valuation(value(left)-value(right)) == 2*(r+1), "difference valuation")
        require(gcd(len(left), left.count(3)) == 1, "primitive via count gcd")
        require(len(left) == len(right) and left.count(3) == right.count(3), "same L,b")
        if r % 6 == 1:
            w = len(left) + 2*left.count(3)
            require(w % 9 == 0 and w % 5 in (3, 4), "filtered subsequence")
        for ds in (left, right):
            before = moments(ds, r+1)
            for digit in (1, 3):
                after = moments([digit]+ds, r+1)
                expected = [before[0]+digit] + [before[j]+before[j-1] for j in range(1, r+2)]
                require(after == expected, "append-digit moment transition closure")
                recovered = [after[0]-digit]
                for j in range(1, r+2):
                    recovered.append(after[j]-recovered[j-1])
                require(recovered == before, "known-last-digit removal transition closure")
        pairs.append({"r": r, "same_moments_through": r,
                      "first_difference": difference,
                      "left": reduced_control(left), "right": reduced_control(right)})

    # Original-digit twins and one named terminal word inherited from morning.
    inherited = [11333333133, 13313313333, 31133313333]
    named_controls = [reduced_control([int(c) for c in str(m)[::-1]]) for m in inherited]
    named_controls.append(reduced_control([3]+[1]*294))
    require([row["v3_m"] for row in named_controls] == [5, 4, 6, 5], "inherited exact valuations")
    positive = original_control(135)
    overlap = original_control(357937935933375)
    require(positive["PS_divides"], "nonzero full arithmetic positive control")
    require(overlap["P_divides"] and overlap["S_divides"] and not overlap["PS_divides"], "separate divisibilities must not replace product")

    # Pure rational certificates for constants used in the analytic proof.
    def partial_exp(x, n):
        return sum((x**k/Fraction(factorial(k)) for k in range(n+1)), Fraction(0))
    e_upper = partial_exp(Fraction(1), 4) + Fraction(1, factorial(5))*Fraction(6, 5)
    require(e_upper < 3, "e<3 with geometric factorial tail")
    e_six_fifths_lower = partial_exp(Fraction(6, 5), 6)
    e_three_lower = partial_exp(Fraction(3), 6)
    e_five_halves_lower = partial_exp(Fraction(5, 2), 6)
    require(e_six_fifths_lower > 3, "log3<6/5")
    require(e_three_lower > 17, "log17<3")
    require(e_five_halves_lower > 10, "log10<5/2")
    # Corollary2 exact prefactor before (log3)^(-4), not the looser972.
    exact_prefactor = Fraction(24*3, 3-1)*3*3
    require(exact_prefactor == 324 and exact_prefactor < 972, "source coefficient")
    length_cutoff, log_cutoff_upper = 10**6, 6*Fraction(5, 2)
    endpoint_upper = 972*(log_cutoff_upper+1)**2
    require(endpoint_upper == 248832 and endpoint_upper < length_cutoff, "inclusive analytic endpoint")
    require(972*12**2 < length_cutoff, "constant max branch endpoint")
    return {"accepted": True, "scope": "Named exact controls only; no new search coverage or all-family closure",
            "prouhet_pairs": pairs, "inherited_named_controls": named_controls,
            "full_positive_arithmetic_control": positive,
            "positive_control_limit": "135 contains digit1 and is not an A398769 counterexample",
            "separate_divisibility_negative_control": overlap,
            "rational_bound_checks": {"e_upper": str(e_upper),
                "exp_6_over_5_lower": str(e_six_fifths_lower),
                "exp_3_lower": str(e_three_lower),
                "exp_5_over_2_lower": str(e_five_halves_lower),
                "exact_source_prefactor": str(exact_prefactor),
                "loose_prefactor": 972, "cutoff": length_cutoff,
                "strict_endpoint_upper": str(endpoint_upper)},
            "analytic_limit": "Rational constants checked here; monotonicity and theorem hypotheses reviewed in source. The cutoff applies only to a single terminal three, with smaller lengths still requiring resolution.",
            "moment_limit": "Transition closure holds. Prefix moments fail to recover the next exact coefficient; no upper-bound invariant is ruled out."}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
