"""Exact single-nine controls for the 7 December morning proof review."""
import hashlib
import json
from itertools import combinations
import math


def check(condition, description):
    if not condition:
        raise ValueError(description)


def v3(value):
    if value == 0:
        raise ValueError("v3 input must be nonzero")
    value = abs(value)
    count = 0
    while value % 3 == 0:
        count += 1
        value //= 3
    return count


def decimal_control(digits):
    number = int(digits)
    entries = [int(d) for d in digits]
    digit_sum = sum(entries)
    product = math.prod(entries)
    return number, digit_sum, product, number % (digit_sum * product) == 0


def exponent_of_ten(target, precision):
    """Lift a single discrete logarithm from modulus 9."""
    root = 0
    check(target % 9 == 1, "principal unit required")
    for i in range(precision - 2):
        modulus = 3 ** (i + 3)
        children = [root + d * 3**i for d in range(3)]
        matches = [s for s in children if pow(10, s, modulus) == target % modulus]
        check(len(matches) == 1, "one child expected")
        root = matches[0]
    return root


def preliminary(a):
    power = 3**a
    modulus = 9 * power
    target = (11 - power) * pow(200, -1, modulus) % modulus
    return exponent_of_ten(target, a + 2)


def digit_word(a, s):
    length = 3**a - 2
    check(0 <= s < length, "physical units-based position")
    digits = "3" * (length - 1 - s) + "9" + "3" * s
    n, digit_sum, product, passes = decimal_control(digits)
    m = n // 3
    check(n == 3 * m and digits[::-1].index("9") == s, "decimal construction")
    check(9 * m == 10**length + 18 * 10**s - 1, "identity from decimal word")
    check(digit_sum == 3 ** (a + 1) and product == 3 ** (length + 1), "full divisor")
    check(passes == (m % (3 ** (length + 1 + a)) == 0), "reduced criterion")
    return {
        "a": a, "L": length, "s_from_units": s, "index_from_left": length - 1 - s,
        "decimal_word_sha256": hashlib.sha256(digits.encode("ascii")).hexdigest(),
        "digit_sum": digit_sum, "digit_product_v3": v3(product),
        "divisor_v3": v3(product * digit_sum), "n_v3": v3(n),
        "m_v3": v3(m), "m_quotient_unit_mod_3": (m // 3**v3(m)) % 3,
        "K": length + 1 + a, "full_divisor_pass": passes,
    }


def precision_control(a):
    """A fixed nonphysical lift tests the certificate at a nonvacuous input."""
    power = 3**a
    precision = 2 * a + 1
    modulus = 3**precision
    x = (10**power - 1) // 9
    target = (11 - x) * pow(200, -1, modulus) % modulus
    s = exponent_of_ten(target, precision)
    error = 200 * 10**s - 11 + x
    j = 11 * s + power // 9
    value = 200**11 * 10**j - 11**11
    check(v3(error) >= precision, "high precision precursor")
    check(v3(value) == 2 * a, "exact certificate")
    return {"a": a, "lifted_exponent": s, "L": power - 2, "in_word": s < power - 2,
            "v3_100m_polynomial": v3(error), "J": j, "certificate_v3": v3(value)}


def fixed_count_control(digits, exceptional_digit):
    length = len(digits)
    positions = [i for i, d in enumerate(reversed(digits)) if d == exceptional_digit]
    n, unused_sum, unused_product, passes = decimal_control(digits)
    if exceptional_digit == "9":
        coordinates = [10**length, *(18 * 10**s for s in positions), -1, -3 * n]
    else:
        coordinates = [10**length, *(-6 * 10**s for s in positions), -1, -n]
    check(sum(coordinates) == 0 and math.gcd(*coordinates) == 1, "primitive vanishing sum")
    for size in range(1, len(coordinates)):
        check(all(sum(part) for part in combinations(coordinates, size)), "nondegeneracy")
    height = max(map(abs, coordinates))
    outside = abs(math.prod(coordinates))
    for prime in [2, 3, 5]:
        while outside % prime == 0:
            outside //= prime
    last = abs(coordinates[-1])
    condition = last % (3**length) == 0
    check(height < 81**length, "height bound")
    if condition:
        check(outside * 3**length <= height and outside**4 <= height**3, "admissibility")
    return {"word": digits, "exceptional_digit": exceptional_digit, "tuple": coordinates,
            "height": height, "non_S_part_product": outside, "last_divisible_by_3_to_L": condition,
            "full_divisor_pass": passes}


def main():
    a = 6
    s = preliminary(a)
    check(s == 516, "named position")
    proof_control = digit_word(a, s)
    check(proof_control["m_v3"] == 8 and proof_control["K"] == 734, "named valuation control")
    mirror = digit_word(a, proof_control["index_from_left"])
    outside = preliminary(2)
    check(outside == 7, "excluded endpoint lies at L itself")
    check(preliminary(7) % 729 == (s - 10 * 3**4) % 729, "one step of recurrence")
    fixed_target = exponent_of_ten(11 * pow(200, -1, 3**8) % 3**8, 8)
    check((fixed_target - 5 * 3**4) % 729 == s, "fixed target shift")
    positive_n, positive_sum, positive_product, positive = decimal_control("135")
    check(positive and positive_sum * positive_product == positive_n, "positive full-divisor control")
    return {
        "scope": "Named controls and two synthetic exact-certificate fixtures. No exponent range searched.",
        "requested_original_digit_control": proof_control, "reversed_position_control": mirror,
        "boundary": {"a": 2, "L": 7, "canonical_s": outside, "in_word": False},
        "recurrence_control": {"s6": s, "b6": fixed_target, "s7": preliminary(7)},
        "full_divisor_positive_control": {"n": positive_n, "S": positive_sum, "P": positive_product,
                                          "full_divisor_pass": positive},
        "certificate_controls": [precision_control(2), precision_control(3)],
        "fixed_count_tuple_controls": [fixed_count_control("933", "9"), fixed_count_control("3993", "3"),
                                      fixed_count_control("333", "9"), fixed_count_control("999", "3")],
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2) + "\n", end="")
