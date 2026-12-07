"""Exact controls for the pure-power single-nine proof. Uses only the standard library."""
import json
from math import prod


def check(condition, label):
    if not condition:
        raise ValueError(label)


def valuation(n):
    if n == 0:
        raise ValueError("valuation of zero is infinite")
    value = 0
    while n % 3 == 0:
        n //= 3
        value += 1
    return value


def exponent_root(target, precision):
    """Canonical exponent for 200*10^s == target modulo 3^precision."""
    check(precision >= 2 and (200 - target) % 9 == 0, "initial residue")
    exponent = 0
    for digits in range(3, precision + 1):
        modulus = 3**digits
        step = 3**(digits - 3)
        lifts = [exponent + k * step for k in range(3)]
        hits = [s for s in lifts if (200 * pow(10, s, modulus) - target) % modulus == 0]
        check(len(hits) == 1, "unique lift")
        exponent = hits[0]
    return exponent


def preliminary(a):
    A = 3**a
    b = exponent_root(11, a + 2)
    s = exponent_root(11 - A, a + 2)
    check((b - 5 * (A // 9)) % A == s, "shift of fixed root")
    return s


def digit_test(word):
    digits = list(map(int, word))
    n = int(word)
    P, S = prod(digits), sum(digits)
    return n, P, S, n % (P * S) == 0


def named_word(a, s):
    A = 3**a
    L = A - 2
    check(0 <= s < L, "physical position")
    word = "3" * (L - s - 1) + "9" + "3" * s
    n, P, S, passes = digit_test(word)
    m = n // 3
    K = L + 1 + a
    x = (10**A - 1) // 9
    check(100 * m == 200 * 10**s - 11 + x, "word identity")
    check(P == 3**(L + 1) and S == 3 * A and n == 3 * m, "digit product and sum")
    check(passes == (m % 3**K == 0), "full divisor")
    v = valuation(m)
    return dict(a=a, length=L, units_position=s, leading_threes=L-s-1, trailing_threes=s,
                digit_sum=S, threshold=K, valuation=v, reduced_unit_mod_3=m // 3**v % 3,
                full_divisibility=passes)


def formal_fixed_target_control(a):
    """An unrestricted exponent exercising the implication outside the decimal word."""
    A = 3**a
    x = (10**A - 1) // 9
    s = exponent_root(11 - x, 2*a + 1)
    error = 200 * 10**s - 11 + x
    J = 11*s + A//9
    modulus = 3**(2*a + 1)
    residue = (200**11 * pow(10, J, modulus) - 11**11) % modulus
    check(s >= A-2 and valuation(error) > 2*a, "formal deep cancellation")
    check(valuation(residue) == 2*a, "fixed-target signature")
    return dict(a=a, exponent=s, length=A-2, cancellation_valuation=valuation(error),
                J=J, fixed_target_valuation=valuation(residue), physical=False)


def main():
    s2, s5, s6 = (preliminary(a) for a in (2, 5, 6))
    check(s2 == 7 and s6 == 516, "named preliminary roots")
    check((s6 - s5 + 10*3**3) % 3**5 == 0, "cross-exponent recurrence")
    named = named_word(6, s6)
    check(named["valuation"] == 8 and named["threshold"] == 734 and not named["full_divisibility"],
          "original length-727 control")
    check(digit_test("135")[-1], "nonzero arithmetic positive with digit one")
    n, P, S, passes = digit_test("357937935933375")
    check(n % P == n % S == 0 and not passes, "separate factors can pass")
    print(json.dumps(dict(named_word=named, preliminary_positions={"2":s2,"5":s5,"6":s6},
                          formal_only=formal_fixed_target_control(6),
                          arithmetic_positive_with_one=135, separate_factors_only=n),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
