"""Independent exact controls for the scheduled proof brief; no search extension.

No runtime or producer imports. Decimal words are evaluated by their repunit
identity modulo the requested divisor; the one retained a=37 prefix is lifted
from that identity. Synthetic lower valuation thresholds are labelled controls.
"""
import hashlib
import json
from math import comb, gcd, isqrt
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def nmod(L, s, modulus):
    # Seven-filled word with fives at positions zero and s.
    residue = pow(10, L, 9 * modulus)
    require(residue % 9 == 1, 'repunit division must be exact')
    return (7 * ((residue - 1) // 9) - 2 - 2 * pow(10, s, modulus)) % modulus


def odd_prefix(L, precision):
    s = 3
    require(nmod(L, s, 27) == 0, 'base odd class')
    for p in range(2, precision + 1):
        step = 2 * 3 ** (p - 1)
        children = [s + digit * step for digit in range(3)
                    if nmod(L, s + digit * step, 3 ** (p + 2)) == 0]
        require(len(children) == 1, 'unique odd ternary child')
        s = children[0]
    require(s % 2 == 1 and 0 <= s < 2 * 3 ** precision, 'odd prefix range')
    return s


def v3(n):
    require(n > 0, 'positive valuation argument')
    result = 0
    while n % 3 == 0:
        result += 1
        n //= 3
    return result


def exact_carry(coefficients, K):
    q, odd = divmod(K, 2)
    carry = coefficients[0]
    trace = []
    for j in range(q):
        trace.append({'j': j, 'carry': carry, 'modulus': 9, 'residue': carry % 9})
        if carry % 9:
            return False, trace
        carry = carry // 9 + (coefficients[j + 1] if j + 1 < len(coefficients) else 0)
    if odd:
        trace.append({'j': q, 'carry': carry, 'modulus': 3, 'residue': carry % 3})
        if carry % 3:
            return False, trace
    return True, trace


require(pow(10, 6, 49) == 8 and pow(10, 3, 49) == 20, 'base mod49 values')
mod49 = []
for h in range(7):
    s = 3 + 6 * h
    F = (7 * pow(10, 1, 49) - 18 * pow(10, s, 49) - 25) % 49
    require(F == (-21 * (1 + h)) % 49, 'mod49 formula')
    require((F == 0) == (h == 6), 'unique depth-two h class')
    mod49.append({'h': h, 's_mod7': s % 7, 'F_mod49': F})

primes = []
candidate = 5
while len(primes) < 44:
    if candidate != 7 and all(candidate % d for d in range(2, isqrt(candidate) + 1)):
        primes.append(candidate)
    candidate += 1
terms = [(1280 + p - 1) // p for p in primes]
require(sum(terms) == 1276, 'union-bound sum')

# Named retained a=37 controls only, not a scan of new exponents or positions.
a = 37
L = (3 ** a + 4) // 7
p = a - 16
P0 = 3 ** p
r = odd_prefix(L, p)
actual_s = odd_prefix(L, a - 2)
actual_U = (actual_s - r) // (2 * P0)
H = (L - 1 - r) // (2 * P0)
roots = [U for U in range(2401) if nmod(L, r + 2 * P0 * U, 7 ** 5) == 0]
require(len(roots) == 1, 'unique depth-five U residue')
q = roots[0]
require((r, q, actual_U) == (19661902413, 183, 966655), 'retained control identities')
require(H == 3074764, 'retained range bound')
controls = []
for k in (88, 353):
    least_u0 = (q - 6561 * k) % 2401
    row = {'k_coarse_increment': k, 'least_u0': least_u0, 'completions': []}
    for addition in (0, 2401):
        u0 = least_u0 + addition
        U = u0 + 6561 * k
        s = r + 2 * P0 * U
        partial_divisor = 25 * 3 ** (a - 14) * 7 ** 5
        require(0 <= u0 < 6561 and 0 <= U <= H and 3 <= s < L, 'word range')
        require(nmod(L, s, partial_divisor) == 0, 'original word partial divisor')
        full_sum_residue = nmod(L, s, 25 * 3 ** a)
        require(full_sum_residue != 0, 'control must fail actual full sum condition')
        g = gcd(L, s)
        require(g == (181 if addition == 0 else 1), 'named gcd rescue')
        require(s != actual_s, 'partial completion must not be actual representative')
        row['completions'].append({'addition_to_u0': addition, 'u0': u0, 'U': U,
            'position': s, 'gcd_L_s': g, 'partial_divisor': partial_divisor,
            'partial_residue': 0, 'full_sum_residue_mod_25_times_3a': full_sum_residue,
            'same_as_actual_position': False})
    controls.append(row)

# Original-digit controls for the proposed {3,9} carry formulation. The K used
# by the conjecture is tested, and synthetic lower thresholds supply nonzero
# passing controls for the carry checker without pretending these are witnesses.
carry_controls = []
for word in ('3', '9', '333', '999', '393', '333333333', '3939393'):
    digits = [int(c) for c in reversed(word)]
    n = int(word)
    Lw = len(digits)
    b = digits.count(9)
    m = n // 3
    w = Lw + 2 * b
    A = [i for i, digit in enumerate(digits) if digit == 9]
    B = [comb(Lw, j + 1) + 2 * sum(comb(i, j) for i in A if i >= j)
         for j in range(Lw)]
    require(B[0] == w and sum(9 ** j * B[j] for j in range(Lw)) == m, 'binomial identity')
    P = 1
    for d in digits:
        P *= d
    S = sum(digits)
    require(P == 3 ** (Lw + b) and S == 3 * w, 'original digit P and S')
    require((n % (P * S) == 0) == (m % (3 ** (Lw + b) * w) == 0), 'full reduction')
    K = Lw + b + v3(w)
    carries = []
    for threshold in sorted(set((1, 2, 3, K, v3(m), v3(m) + 1))):
        passes, trace = exact_carry(B, threshold)
        require(passes == (m % (3 ** threshold) == 0), 'carry divisibility equivalence')
        carries.append({'threshold': threshold, 'is_full_required_threshold': threshold == K,
                        'passes': passes, 'trace': trace})
    carry_controls.append({'word': word, 'L': Lw, 'b': b, 'm': m, 'w': w,
                           'K': K, 'prime_to_three_w': w // 3 ** v3(w),
                           'B': B, 'checks': carries, 'full_original_predicate': n % (P * S) == 0})
require(any(c['passes'] and c['threshold'] > 0 for row in carry_controls for c in row['checks']), 'nonzero positive carry control')

out = {'independent': True,
       'scope': 'Named retained controls and exact finite identities only; no new exponent scan, exclusion coverage, full witness or milestone.',
       'mod49': mod49,
       'union_bound': {'prime_count': 44, 'primes': primes, 'ceil_terms': terms,
                       'sum': sum(terms), 'consecutive_indices': 1280, 'guaranteed_coprime_partial_completions': 4},
       'a37': {'L': L, 'r': r, 'q': q, 'H': H, 'actual_s': actual_s,
               'actual_U': actual_U, 'actual_depth_five': nmod(L, actual_s, 7 ** 5) == 0,
               'coarse_increment_controls': controls},
       'three_nine_carry_controls': carry_controls,
       'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
print(json.dumps(out, indent=2))
