"""Independent named original-digit controls, without a word or length scan.

The modular lift constructs one specified t=5 identity control; it does not
search a window or certify any new whole-length exclusion. No producer or
runtime method is imported. Assertions remain active under Python -O.
"""
import hashlib
import json
from math import comb, prod
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def v3(n):
    require(n > 0, 'positive valuation argument')
    value = 0
    while n % 3 == 0:
        n //= 3
        value += 1
    return value


def coefficients_from_digits(word):
    digits = [int(c) for c in word[::-1]]
    return [sum(digits[i] * comb(i, j) for i in range(j, len(digits)))
            for j in range(len(digits))]


def carry_test(coefficients, K):
    carry = coefficients[0]
    trace = []
    for j in range(K // 2):
        trace.append({'j': j, 'carry': carry, 'required_modulus': 9,
                      'residue': carry % 9})
        if carry % 9:
            return False, trace
        carry = carry // 9 + (coefficients[j + 1]
                             if j + 1 < len(coefficients) else 0)
    if K % 2:
        trace.append({'j': K // 2, 'carry': carry, 'required_modulus': 3,
                      'residue': carry % 3})
        return carry % 3 == 0, trace
    return True, trace


def subset_with_sum(L, b, target):
    minimum = b * (b - 1) // 2
    width = b * (L - b)
    offset = target - minimum
    require(0 <= offset <= width and 1 <= b <= L, 'subset sum domain')
    quotient, remainder = divmod(offset, b)
    positions = [i + quotient + (i >= b - remainder) for i in range(b)]
    require(len(set(positions)) == b and 0 <= min(positions) <= max(positions) < L,
            'constructed positions domain')
    require(sum(positions) == target, 'constructed sum differs')
    return positions


first_carry_controls = []
for L, b in ((11, 8), (13, 7), (25, 1)):
    w = L + 2 * b
    require(w % 9 == 0 and b * (L - b) >= 8, 'first carry theorem hypotheses')
    minimum = b * (b - 1) // 2
    maximum = b * (2 * L - b - 1) // 2
    target_residue = (-(w // 9 + comb(L, 2)) * 5) % 9
    target = minimum + (target_residue - minimum) % 9
    positions = subset_with_sum(L, b, target)
    for endpoint in (minimum, maximum):
        subset_with_sum(L, b, endpoint)
    word = ''.join('3' if i in positions else '1' for i in reversed(range(L)))
    m = int(word)
    B = coefficients_from_digits(word)
    require(word.count('3') == b and B[0] == w, 'actual word count differs')
    C1 = w // 9 + comb(L, 2) + 2 * sum(positions)
    require(C1 == w // 9 + B[1] and C1 % 9 == 0, 'first carry congruence')
    require(m % 81 == 0 and sum(9 ** j * value for j, value in enumerate(B)) == m,
            'original word fails first two carries')
    n = int(''.join(str(3 * int(c)) for c in word))
    digits = list(map(int, str(n)))
    P, S = prod(digits), sum(digits)
    K = L + b + v3(w)
    require(n == 3 * m and P == 3 ** (L + b) and S == 3 * w,
            'original digit formulas differ')
    require((n % (P * S) == 0) == (m % (3 ** (L + b) * w) == 0),
            'full divisor reduction differs')
    first_carry_controls.append(dict(L=L, b=b, positions=positions, sum_positions=sum(positions),
        minimum_sum=minimum, maximum_sum=maximum, target_residue=target_residue,
        m=word, C1=C1, v3_m=v3(m), K=K, original_full_divisor_pass=n % (P*S) == 0))

moment_twins = []
for missing, expected_word, expected_C2, expected_valuation in (
        ((2, 9, 10), '11333333133', 345, 5),
        ((4, 7, 10), '13313313333', 365, 4),
        ((4, 8, 9), '31133313333', 369, 6)):
    L, b = 11, 8
    positions = [i for i in range(L) if i not in missing]
    word = ''.join('3' if i in positions else '1' for i in reversed(range(L)))
    B = coefficients_from_digits(word)
    C0 = B[0]
    C1 = C0 // 9 + B[1]
    C2 = C1 // 9 + B[2]
    require(word == expected_word and sum(positions) == 34,
            'specified moment twin positions differ')
    require(C0 == 27 and C1 == 126 and C2 == expected_C2,
            'moment twin carries differ')
    require(v3(int(word)) == expected_valuation, 'moment twin valuation differs')
    n = int(''.join(str(3 * int(c)) for c in word))
    ds = list(map(int, str(n)))
    require(n % (prod(ds) * sum(ds)) != 0, 'moment twin must not be a witness')
    moment_twins.append(dict(L=L, b=b, missing_positions=missing, reduced_word=word,
        sum_positions=sum(positions), C0=C0, C1=C1, C2=C2, v3_m=expected_valuation,
        K=L+b+v3(C0), original_full_divisor_pass=False))

# Direct small identity fixes the exact digit-sum valuation for every t>=4.
require(pow(10, 52, 729) == (-17) % 729 == 712, 'fixed root modulo729')
require((52 + 2) % 81 == 54 and v3(54) == 3, 'fixed sum valuation')

# One Hensel-style exponent digit lift, with three algebraic children per digit.
t = 5
residue = 0
lift_trace = []
for precision in range(1, t + 1):
    step = 3 ** (precision - 1)
    modulus = 3 ** (precision + 2)
    children = [residue + digit * step for digit in range(3)
                if (pow(10, residue + digit * step, modulus) + 17) % modulus == 0]
    require(len(children) == 1, 'unique exponent lift child')
    residue = children[0]
    lift_trace.append(dict(precision=precision, exponent_residue=residue, modulus=modulus))
L = residue if residue % 2 else residue + 3 ** t
while L <= 1:
    L += 2 * 3 ** t
require(residue == 52 and L == 295, 'specified t5 exponent control')
word = '1' * (L - 1) + '3'
m = int(word)
nword = '3' * (L - 1) + '9'
n = int(nword)
digits = list(map(int, nword))
P, S = prod(digits), sum(digits)
w = L + 2
K = L + 1 + v3(w)
require(n == 3 * m and m == (10 ** L - 1) // 9 + 2, 'original word construction')
require(n % 2 == 1 and 1 not in digits and P > 0, 'original counterexample domain')
require(word.count('3') == 1 and v3(w) == 3 and v3(m) == 5,
        'unbounded-excess named control')
require(v3(m) > v3(w) + 1, 'proposed C=1 bound not refuted')
require(P == 3 ** (L + 1) and S == 3 * w and K == 299,
        'full divisor exponent differs')
require(n % (P * S) != 0 and m % (3 ** (L + 1) * w) != 0,
        'named control must not be a witness')
require(m % (w // 3 ** v3(w)) == 3, 'prime-to-three remainder differs')
B = coefficients_from_digits(word)
require(sum(9 ** j * value for j, value in enumerate(B)) == m,
        'original digit coefficient expansion')
carry_controls = []
for threshold in (0, 1, 4, 5, 6, K):
    passed, trace = carry_test(B, threshold)
    require(passed == (m % 3 ** threshold == 0), 'carry threshold differs')
    carry_controls.append(dict(K=threshold, passed=passed, trace=trace))

# A nonzero positive full-divisor control has a digit1, so is not a counterexample.
predicate_controls = []
for number, expected in ((135, True), (357937935933375, False)):
    digits = list(map(int, str(number)))
    product, total = prod(digits), sum(digits)
    require(number % product == 0 and number % total == 0,
            'separate divisor control differs')
    passed = number % (product * total) == 0
    require(passed == expected, 'full divisor control differs')
    predicate_controls.append(dict(number=number, product=product, digit_sum=total,
        full_divisor_pass=passed, contains_one=1 in digits))

print(json.dumps(dict(independent=True,
    scope='Named algebra controls only; no word/length window search, full witness, whole-length exclusion, or milestone.',
    first_carry_controls=first_carry_controls, moment_twins=moment_twins,
    fixed_root=dict(modulus=729, exponent=52, power_residue=712, sum_residue_mod81=54),
    t5_control=dict(t=t, lift_trace=lift_trace, least_exponent=residue, odd_length=L,
        reduced_word_pattern='294 ones followed by one three', original_word_pattern='294 threes followed by one nine',
        b=1, w=w, v3_w=v3(w), v3_m=v3(m), K=K, W=w//3**v3(w), m_mod_W=m%(w//3**v3(w)),
        primitive_reason='A nontrivial repeated block would repeat its number of threes, which is exactly one.',
        original_full_divisor_pass=False, carry_controls=carry_controls),
    predicate_controls=predicate_controls,
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
