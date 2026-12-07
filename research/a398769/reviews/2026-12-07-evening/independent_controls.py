"""Replay named exact controls for the 7 December evening proof."""

from fractions import Fraction
import json
from math import isqrt, prod


def require(condition, description):
    if not condition:
        raise ArithmeticError(description)


def valuation(number):
    if number == 0:
        raise ValueError("zero has no finite valuation")
    count = 0
    while number % 3 == 0:
        number //= 3
        count += 1
    return count


def digits_at(length, position):
    word = "3" * (length - 1 - position) + "9" + "3" * position
    digits = list(map(int, word))
    n = int(word)
    m = n // 3
    require(len(word) == length and word[-position - 1] == "9", "physical position")
    exact_divisor = prod(digits) * sum(digits)
    require(exact_divisor == 3 ** (length + 2) * (length + 2), "full digit divisor")
    d = length - 2 * position
    t = 10 ** position
    require(Fraction(10) ** d * t * t + 18 * t - 1 == 9 * m, "signed-offset identity")
    return {
        "length": length, "position": position, "left_index": length - 1 - position,
        "offset": d, "v3_m": valuation(m), "threshold_on_m": length + 1 + valuation(length + 2),
        "full_divisor_passes": n % exact_divisor == 0,
    }


def principal_exponent(target, precision):
    """Recover the least exponent from its successive ternary digits by division."""
    modulus = 3 ** precision
    target %= modulus
    require(target % 9 == 1, "target subgroup")
    exponent = 0
    for index in range(precision - 2):
        place = 3 ** index
        unit = pow(10, place, modulus)
        remainder = target * pow(10, -exponent, modulus) % modulus
        require((remainder - 1) % (9 * place) == 0, "previous digits")
        quotient = (remainder - 1) // (9 * place)
        multiplier = (unit - 1) // (9 * place)
        trit = quotient * pow(multiplier, -1, 3) % 3
        exponent += trit * place
    require(pow(10, exponent, modulus) == target, "final exponent")
    return exponent


def signed_target(a, s, precision=20):
    A = 3 ** a
    modulus = 3 ** precision
    x = (pow(10, A, 9 * modulus) - 1) // 9
    u = (200 * pow(10, s, modulus) - 11 + x) % modulus
    position_index = 11 * s + A // 9
    w = pow(200 * pow(11, -1, modulus), 11, modulus) * pow(10, position_index, modulus) % modulus
    w_curve = pow(10, A // 9, modulus) * pow(1 - x * pow(11, -1, modulus), 11, modulus) % modulus
    require(valuation(u) == valuation((w - w_curve) % modulus), "all-precision isometry")
    signed_residue = (1 + 2 * 3 ** (2 * a)) % (3 ** (2 * a + 1))
    require((valuation(u) > 2 * a) == (w % (3 ** (2 * a + 1)) == signed_residue), "required sign")
    return {
        "a": a, "position": s, "physical": 0 <= s < A - 2,
        "identity_valuation": valuation(u), "index": position_index,
        "target_valuation": valuation(w - 1),
        "target_unit_mod_3": (w - 1) // (3 ** valuation(w - 1)) % 3,
    }


def centered_certificate():
    precision = 24
    modulus = 3 ** precision
    square_root = 1
    correct_digits = 1
    while correct_digits < precision:
        correct_digits = min(2 * correct_digits, precision)
        lifted_modulus = 3 ** correct_digits
        square_root = (square_root - (square_root * square_root - 91)
                       * pow(2 * square_root, -1, lifted_modulus)) % lifted_modulus
    require(square_root ** 2 % modulus == 91 and square_root % 3 == 1, "Hensel square root")
    alpha = (square_root - 9) * pow(10, -1, modulus) % modulus
    beta = (-square_root - 9) * pow(10, -1, modulus) % modulus
    s = principal_exponent(alpha, precision)
    period = 3 ** (precision - 2)
    require(0 <= s < period and s > (10 ** 9 - 1) // 2, "middle-length exclusion")
    require((10 * alpha ** 2 + 18 * alpha - 1) % modulus == 0 and beta % 3 == 2, "two roots")
    require(pow(10, period, modulus) == 1 and pow(10, period // 3, modulus) != 1, "exact order")
    return {"precision": precision, "positive_branch_sqrt91": square_root,
            "principal_root": alpha, "other_root_mod_3": beta % 3, "least_exponent": s, "period": period}


def fixed_interval(a):
    A = 3 ** a
    modulus = 3 ** (2 * a + 1)
    target = (1 + 2 * 3 ** (2 * a)) * pow(11 * pow(200, -1, modulus), 11, modulus)
    e = principal_exponent(target, 2 * a + 1)
    step = 3 ** (2 * a - 1)
    lower = A // 9
    upper = lower + 11 * (A - 3)
    j = e + step * ((lower - e) * pow(step, -1, 11) % 11)
    require(j % 11 == lower % 11 and j % step == e and 0 <= j < 11 * step, "CRT")
    require(upper - lower < 11 * step, "finite interval")
    return {"a": a, "raw_exponent_mod_order": e, "least_CRT_index": j,
            "physical_interval": [lower, upper], "CRT_period": 11 * step,
            "physical_survivor": lower <= j <= upper}


def common_fixed_window():
    precision = 32
    modulus = 3 ** precision
    root = principal_exponent(pow(11 * pow(200, -1, modulus), 11, modulus), precision)
    largest_index = 3 ** 24 + 11 * (3 ** 26 - 3)
    require(2 * 16 >= precision and largest_index < root < 3 ** 30, "shared fixed-target interval")
    return {"precision": precision, "root": root, "period": 3 ** 30,
            "smallest_a": 16, "largest_a": 26, "largest_possible_index": largest_index}


def rational_slope(a, s, q, p):
    A = 3 ** a
    d = q * s - p * A
    modulus = 3 ** 22
    c = pow(200 * pow(11, -1, modulus), q, modulus) * pow(10, d, modulus) % modulus
    require((c - 1) % A == 0, "slope divisibility")
    return {"a": a, "s": s, "q": q, "p": p, "d": d, "q_plus_99p": q + 99 * p,
            "fixed_rational_valuation": valuation(c - 1)}


def polynomial_control(length, position, p, q):
    v = 10 ** position
    u = 10 ** length
    d = q * position - p * length
    value = v ** q - Fraction(10) ** d * (1 - 18 * v) ** p
    decimal_f = 9 * int("1" * (length - 1 - position) + "3" + "1" * position)
    require(decimal_f == u + 18 * v - 1, "source word n/3")
    vg = valuation(value.numerator) - valuation(value.denominator)
    require(vg == valuation(decimal_f) + valuation(p), "LTE for the rational slope polynomial")
    return {"length": length, "position": position, "p": p, "q": q, "offset": d,
            "v3_F": valuation(decimal_f), "v3_p": valuation(p), "v3_G": vg}


def main():
    words = [digits_at(7, 3), digits_at(727, 516), digits_at(727, 210), digits_at(79, 39),
             digits_at(10, 4), digits_at(10, 5), digits_at(10, 7)]
    require([word["v3_m"] for word in words[:3]] == [2, 8, 4], "retained digit controls")
    require([word["threshold_on_m"] for word in words[:2]] == [10, 734], "inclusive thresholds")
    require(135 % (1 * 3 * 5 * (1 + 3 + 5)) == 0, "original predicate positive control")
    signs = [signed_target(6, s) for s in (516, 4161, 4161 + 3 ** 10)]
    require([(v["target_valuation"], v["target_unit_mod_3"], v["identity_valuation"]) for v in signs[1:]]
            == [(12, 2, 13), (12, 1, 12)], "opposite exact-valuation branches")
    small = principal_exponent((11 - 9) * pow(200, -1, 81), 4)
    require(small == 7, "a=2 excluded upper endpoint")
    centered_coefficient = 432 * 2 ** 3 * 3 ** valuation(2) * (1 + 1 + 1)
    require(centered_coefficient == 10368, "explicit centered Corollary 2 coefficient")
    require(centered_coefficient * 22 ** 2 < 10 ** 9, "analytic center cutoff")
    length = 1728
    theta_position = (isqrt(5 * length ** 2) - length) // 2
    require(theta_position == 1067 and 12 ** 3 == length, "golden-ratio physical control")
    slopes = [rational_slope(6, 516, 1, 1), rational_slope(6, 516, 3, 2),
              rational_slope(6, 4161, 99, -1)]
    require([row["fixed_rational_valuation"] for row in slopes] == [6, 7, 14], "signed slopes")
    print(json.dumps({
        "original_predicate_positive_control": 135, "a2_preliminary_root_outside": small, "decimal_words": words,
        "centered": centered_certificate(), "centered_band_coefficient": centered_coefficient,
        "analytic_upper_bound_at_one_billion": centered_coefficient * 22 ** 2,
        "golden_ratio_control": {"length": length, "position": theta_position},
        "fixed_signed_branches": signs, "fixed_CRT": [fixed_interval(a) for a in (2, 6)],
        "one_residue_window": common_fixed_window(),
        "signed_rational_slope_controls": slopes,
        "polynomial_controls": [polynomial_control(*o) for o in
                                ((10, 4, 2, 5), (7, 3, 1, 2), (10, 7, 3, 4), (10, 7, 1, 2))],
    }, indent=2))


if __name__ == "__main__":
    main()
