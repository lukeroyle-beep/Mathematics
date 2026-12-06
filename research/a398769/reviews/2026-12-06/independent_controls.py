#!/usr/bin/env python3
"""Independent short congruence certificate and original-digit controls.

No parent implementation or runtime is imported. Fourteen p-adic exponent
corrections replace any enumeration of decimal lengths. This is a source
certificate for a symbolic subfamily proof, not a numerical worker job.
"""
import json
from fractions import Fraction
from math import factorial, prod


def check(condition, message):
    if not condition:
        raise ValueError(message)


def modular_power(base, exponent, modulus):
    """Repeated squaring, independently implemented rather than built-in pow."""
    out = 1
    while exponent:
        if exponent & 1:
            out = (out * base) % modulus
        base = (base * base) % modulus
        exponent //= 2
    return out


def valuation(number):
    check(number != 0, 'valuation requires a nonzero integer')
    number = abs(number)
    count = 0
    while number % 3 == 0:
        number //= 3
        count += 1
    return count


def original(number):
    digits = [int(c) for c in str(number)]
    product, total = prod(digits), sum(digits)
    check(product > 0, 'original nonzero product')
    return {'n': str(number), 'P': str(product), 'S': total,
            'P_divides': number % product == 0,
            'S_divides': number % total == 0,
            'PS_divides': number % (product * total) == 0}


def terminal_control(length):
    # Construct from the original decimal digits, not the reduced formula.
    n = int('3' * (length - 1) + '9')
    m, rem = divmod(n, 3)
    check(rem == 0, 'digitwise division')
    check(str(m) == '1' * (length - 1) + '3', 'reduced digits')
    check(9 * m == 10 ** length + 17, 'terminal numerator')
    w = length + 2
    v = valuation(w)
    K, W = length + 1 + v, w // 3 ** v
    direct = original(n)
    check(int(direct['P']) * direct['S'] == 3 ** (K + 1) * W,
          'full divisor multiplicity')
    check(direct['PS_divides'] == (m % (3 ** K * W) == 0),
          'combined-divisor equivalence')
    return {'L': length, 'm': str(m), 'K': K, 'W': W,
            'v3_m': valuation(m), 'original': direct}


def main():
    residue = 0
    rows = []
    for old_depth in range(14):
        old_period = 3 ** old_depth
        denominator = 3 ** (old_depth + 2)
        modulus = 3 * denominator
        residue_value = modular_power(10, residue, modulus)
        step_value = modular_power(10, old_period, modulus)
        check((residue_value + 17) % denominator == 0, 'prior root')
        check((step_value - 1) % denominator == 0, 'principal step')
        error = ((residue_value + 17) // denominator) % 3
        unit = ((step_value - 1) // denominator) % 3
        check(unit in (1, 2), 'nonzero derivative modulo three')
        # In F_3 both nonzero elements are their own inverse.
        digit = (-error * unit) % 3
        residue += digit * old_period
        root_value = modular_power(10, residue, modulus)
        check((root_value + 17) % modulus == 0, 'lifted root')
        check(0 <= residue < 3 * old_period, 'canonical exponent')
        rows.append({'depth': old_depth + 1, 'error_mod3': error,
                     'unit_mod3': unit, 'digit': digit, 'residue': residue,
                     'period': 3 * old_period, 'modulus': modulus,
                     'root_value': root_value})
    check(residue == 2360554, 'final root')
    check(rows[-1]['period'] == 4782969, 'final period')
    check(rows[-1]['modulus'] == 43046721, 'final modulus')
    check(rows[-1]['root_value'] == 43046704, 'minus seventeen residue')
    check(residue > 1000000, 'no canonical exponent below cutoff')
    # Every exponent in the residue class is r+z*period. The preceding value
    # is negative, so this certificate excludes every positive L below 1e6
    # from having v3(m)>=14 without checking any of those lengths separately.
    check(residue - rows[-1]['period'] < 0, 'previous representative negative')
    check(rows[2]['residue'] == 25 and rows[2]['period'] == 27,
          'independent low-precision crosscheck')
    deep_control = rows[12]['residue']
    check((modular_power(10, deep_control, 3 ** 15) + 17) % 3 ** 15 == 0,
          'nonzero depth-thirteen modular control')
    check((modular_power(10, deep_control, 3 ** 16) + 17) % 3 ** 16 != 0,
          'depth-thirteen control fails depth fourteen')

    controls = [terminal_control(L) for L in (1, 7, 13, 14, 295)]
    low = next(c for c in controls if c['L'] == 7)
    check(low['m'] == '1111113' and low['v3_m'] == 2 and low['K'] == 10,
          'only count-filter survivor below fourteen fails')
    check(low['W'] == 1 and not low['original']['PS_divides'], 'low full divisor')
    check(all(not c['original']['PS_divides'] for c in controls),
          'named original controls fail full divisor')

    # Exact rational certificates for the inherited analytic envelope.
    exp_lower = lambda q: sum((q ** k / factorial(k) for k in range(12)), Fraction())
    check(exp_lower(Fraction(6, 5)) > 3, 'log3 upper')
    check(exp_lower(Fraction(3)) > 18, 'position-dependent height bound')
    exp3_seven_terms = sum((Fraction(3) ** k / factorial(k) for k in range(7)), Fraction())
    check(exp3_seven_terms == Fraction(1553, 80) and exp3_seven_terms > 18,
          'short rational exponential certificate')
    check(exp_lower(Fraction(5, 2)) > 10, 'log10 upper')
    e_upper = sum(Fraction(1, factorial(k)) for k in range(7)) + Fraction(1, factorial(7)) * Fraction(8, 7)
    check(e_upper < 3, 'log3 lower')
    check(972 * 16 ** 2 < 10 ** 6 and 972 * 12 ** 2 < 10 ** 6,
          'analytic cutoff endpoint')
    check(Fraction(24 * 3 * 3 * 3, 3 - 1) == 324, 'source coefficient')

    positive = original(135)
    negative = original(357937935933375)
    check(positive['PS_divides'], 'nonzero positive arithmetic control')
    check(negative['P_divides'] and negative['S_divides'] and not negative['PS_divides'],
          'separate tests are insufficient')
    print(json.dumps({'accepted': True, 'method': 'Fourteen independent p-adic correction steps with custom modular exponentiation',
                      'root_certificate': rows, 'finite_interval': {'lower_inclusive': 14, 'upper_exclusive': 1000000,
                      'necessary_v3_m_at_least': 14, 'surviving_lengths': 0,
                      'proof': 'Unique exponent class has canonical representative above interval and prior representative negative; no length enumeration.'},
                      'low_case': {'assumptions': 'For 1<=L<14 full divisor implies 9|m, hence L+2=0 modulo9.',
                                   'sole_count_candidate': 7, 'v3_m': 2, 'required_K': 10},
                      'deep_modular_positive_control': {'length': deep_control, 'v3_m_exact': 13,
                      'full_witness': False, 'decimal_word_constructed': False},
                      'named_original_controls': controls, 'positive_arithmetic_control': positive,
                      'positive_control_limit': '135 contains digit1 and is not an A398769 witness.',
                      'separate_divisibility_negative_control': negative,
                      'analytic_constants': {'exact_prefactor_numerator': 324, 'loose_prefactor': 972,
                      'cutoff': 1000000, 'strict_variable_endpoint_upper': 248832, 'constant_upper': 139968,
                      'e_upper': str(e_upper), 'exp3_lower_for_arbitrary_positions': str(exp3_seven_terms)},
                      'scope': 'All-length exclusion only for words with one terminal9 and all other digits3; no unrestricted {3,9} or milestone closure.',
                      'milestone_percent': 20}, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
