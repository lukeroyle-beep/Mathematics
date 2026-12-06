#!/usr/bin/env python3
"""Independent arithmetic for the 6 December evening same-position proof review."""
from fractions import Fraction
from math import factorial, prod
import json


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def v3(n):
    check(n != 0, "valuation of zero")
    value = 0
    while n % 3 == 0:
        n //= 3
        value += 1
    return value


def power10(exponent, modulus):
    result, base = 1, 10
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        exponent //= 2
        base = base * base % modulus
    return result


def lift_root(depth, target):
    """Solve 10^x = target, correcting the old exponent by one ternary digit."""
    residue = 0
    rows = []
    for j in range(depth):
        period = 3**j
        previous_modulus = 9 * period
        modulus = 3 * previous_modulus
        old_value = power10(residue, modulus)
        error, remainder = divmod(old_value - target, previous_modulus)
        check(remainder == 0, "previous exponent root")
        unit, remainder = divmod(power10(period, modulus) - 1, previous_modulus)
        check(remainder == 0 and unit % 3 == 1, "unit of exponent increment")
        # The old value and unit are both 1 modulo 3, so the correction slope is 1.
        digit = -error % 3
        residue += digit * period
        check(power10(residue, modulus) == target % modulus, "new exponent root")
        rows.append({"depth": j + 1, "digit": digit, "exponent": residue})
    return residue, rows


def length_root(position, depth):
    modulus = 3**(depth + 2)
    target = (1 - 18 * power10(position, modulus)) % modulus
    return lift_root(depth, target)[0]


def position_root(length, depth):
    check(depth >= 2 and length % 9 == 7, "inverse position prerequisites")
    modulus = 3**(depth + 2)
    power = power10(length, modulus)
    reduced_target = ((1 - power) // 9) * pow(2, -1, 3**depth)
    return lift_root(depth - 2, reduced_target)[0]


def original(length, position):
    word = "3" * (length - position - 1) + "9" + "3" * position
    n = int(word)
    m = n // 3
    total = sum(int(c) for c in word)
    product = prod(int(c) for c in word)
    w = length + 2
    prime_free = w // 3**v3(w)
    threshold = length + 1 + v3(w)
    check(9 * m == 10**length + 18 * 10**position - 1, "same-position numerator")
    check(product * total == 3**(threshold + 1) * prime_free, "exact digit divisor")
    check((n % (product * total) == 0) == (m % (3**threshold * prime_free) == 0),
          "full divisor equivalence")
    return {"L": length, "s": position, "K": threshold, "W": prime_free,
            "v3_m": v3(m), "m_mod_W": m % prime_free, "PS_divides_n": n % (product * total) == 0}


def main():
    modulus = 3**16
    target = pow(28, -1, modulus)
    lead, rows = lift_root(14, target)
    check(lead == 1558464 and lead - 3**14 < 0 and lead > 999999, "leading certificate interval")
    check(power10(lead, modulus) == 29210275, "leading direct certificate")
    check(28 * power10(lead, modulus) % modulus == 1, "rational target cleared")
    check(Fraction(24*3*3*4, 3-1) == 432, "leading-height coefficient")
    exp_four_lower = sum((Fraction(4)**i / factorial(i) for i in range(7)), Fraction())
    check(exp_four_lower > 28, "log height of 1/28 below four")
    check(972*16**2 < 10**6 and 972*12**2 < 10**6, "inclusive analytic endpoint")

    distances = []
    for depth, first, second in [(2,1,2), (3,4,5), (5,4,7), (5,4,13), (5,4,31), (6,4,85)]:
        difference = length_root(first, depth) - length_root(second, depth)
        left = depth if difference == 0 else min(depth, v3(difference))
        right = min(depth, 2 + v3(first - second))
        check(left == right, "truncated valuation identity")
        distances.append({"t": depth, "s": first, "other_s": second, "truncated_valuation": left})

    lift_checks = []
    for depth, position in [(2,0), (3,2), (4,5), (6,19)]:
        length = length_root(position, depth)
        carry = ((10**length + 18*10**position - 1) // 3**(depth + 2)) % 3
        for h in (0,1,2):
            lifted_position = position + h * 3**(depth-2)
            k = (h - carry) % 3
            lifted_length = length + k * 3**depth
            check(length_root(lifted_position, depth+1) == lifted_length, "paired ternary lift")
            check(position_root(lifted_length, depth+1) == lifted_position % 3**(depth-1),
                  "inverse actual-position congruence")
            lift_checks.append({"t": depth, "s": position, "h": h, "E": carry, "k": k})

    control = [original(length, position) for length, position in
               [(1,0), (7,6), (13,12), (14,13), (61,1), (61,2)]]
    check(control[1]["K"] == 10 and control[1]["v3_m"] == 2, "sole short leading survivor")
    check(control[-2]["W"] == 7 and control[-2]["m_mod_W"] == 0 and control[-2]["v3_m"] == 3,
          "same-position positive cofactor control")
    check(control[-1]["m_mod_W"] == 5 and control[-1]["v3_m"] == 2, "cofactor miss")

    depth, a = 5, 6
    length = 3**a - 2
    step = 3**(depth-2)
    first = (length+2)//3
    cls = position_root(length, depth)
    position = first + ((cls - first) % step)
    interior = original(length, position)
    check(3*position >= length and 3*position <= 2*length, "actual middle third")
    check(interior["v3_m"] >= depth and interior["W"] == 1, "fixed-depth and cofactor gates")
    check(interior["v3_m"] < interior["K"], "named control below moving threshold")

    inverse_a = position_root(length, a)
    check((200*power10(inverse_a,3**a)-11) % 3**a == 0, "necessary length-power subcase")
    next_position = position_root(length, a+1)
    next_modulus = 3**(a+1)
    check((200*power10(next_position, next_modulus) - 11 + 3**a) % next_modulus == 0,
          "cancellation against the unit of the length-power summand")
    unique_position = position_root(length, a+2)
    two_more_modulus = 3**(a+2)
    check(3**a == length+2 and 0 <= unique_position < 3**a, "unique physical candidate bound")
    check((200*power10(unique_position,two_more_modulus)-11+3**a) % two_more_modulus == 0,
          "two further trits and unique residue")
    check((power10(3**a, 3**(a+4))-1)//two_more_modulus % 9 == 1, "length-power unit modulo nine")
    cofactor_controls = []
    for named_length, prime, order, expected_target in [(97,11,2,5),(331,37,3,18)]:
        subgroup = [power10(j, prime) for j in range(order)]
        check(len(set(subgroup)) == order and power10(order,prime) == 1, "prime order")
        target_mod_prime = (1-power10(named_length,prime)) * pow(18,-1,prime) % prime
        check(target_mod_prime == expected_target and target_mod_prime not in subgroup,
              "cofactor obstruction for every position")
        sample = original(named_length, named_length//2)
        check(sample["W"]%prime == 0 and sample["m_mod_W"]%prime != 0, "original prime control")
        cofactor_controls.append({"prime":prime, "subgroup":subgroup, "target":target_mod_prime,
                                  "original_digit_control":sample})
    positive = 135
    digits = [int(d) for d in str(positive)]
    check(positive%(prod(digits)*sum(digits)) == 0, "positive arithmetic predicate")
    negative = 357937935933375
    digits = [int(d) for d in str(negative)]
    check(negative%prod(digits)==0 and negative%sum(digits)==0 and negative%(prod(digits)*sum(digits))!=0,
          "separate tests lose multiplicity")
    print(json.dumps({"accepted": True, "scope":"Fixed original-digit fixtures and symbolic proof certificates",
                      "leading_exponent_lifts": rows, "leading_exponent":lead,
                      "leading_target":target, "leading_modulus":modulus, "leading_period":3**14,
                      "truncated_valuations":distances, "paired_lift_digits":lift_checks,
                      "original_word_controls":control,"interior_W_one_control":interior,
                      "interior_depth":depth, "inverse_subcase_depth":a, "inverse_subcase_residue": inverse_a,
                      "next_inverse_subcase_residue":next_position, "cofactor_obstructions":cofactor_controls,
                      "two_more_trit_position":unique_position, "two_more_trit_period":3**a,
                      "positive_arithmetic_control_with_digit_one":positive,
                      "separate_divisibility_control":negative,"exp_four_lower":str(exp_four_lower)},
                     indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
