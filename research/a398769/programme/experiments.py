"""Four registered finite experiments. These never assign theorem status."""
import itertools
import math
from common import require


def bound(a, tick=lambda: None):
    from sympy import integer_nthroot
    length = (3**a + 4) // 7
    coefficient = 312000 * (a + 20)**2
    cap = int(integer_nthroot((length - 2) // coefficient, 3)[0])
    return {"a": a, "L": length, "q_cap": cap,
            "coprime_excluded_by_bound": coefficient * length**3 <= length - 2,
            "corollary_large_comparison": 3**a > 7 * (624000 * (a + 20)**2)**61}


def overlap(length, tick=lambda: None):
    counts = {"words": 0, "separate": 0, "full": 0, "spurious": 0, "three_nine": 0,
              "three_nine_full": 0}
    deficits = {}
    first = None
    for ds in itertools.product((3, 5, 7, 9), repeat=length):
        if counts["words"] % 4096 == 0:
            tick()
        counts["words"] += 1
        n, product, total = 0, 1, sum(ds)
        for d in ds:
            n = n * 10 + d
            product *= d
        full = n % (product * total) == 0
        counts["full"] += full
        only39 = all(d in (3, 9) for d in ds)
        counts["three_nine"] += only39
        counts["three_nine_full"] += only39 and full
        if n % product == 0 and n % total == 0:
            counts["separate"] += 1
            g = math.gcd(product, total)
            missing = g // math.gcd(n // math.lcm(product, total), g)
            require(full == (missing == 1), "gcd quotient identity failed")
            if not full:
                counts["spurious"] += 1
                deficits[str(missing)] = deficits.get(str(missing), 0) + 1
                if first is None:
                    first = n
    return {"length": length, **counts, "missing_factors": deficits, "first_spurious": first}


def representative(a, tick=lambda: None):
    """Sparse F target; recover each ternary digit by direct powers."""
    total = 3**a
    length = (total + 4) // 7
    numerator = (7 * pow(10, length, 9 * total) - 25) % (9 * total)
    require(numerator % 9 == 0, "sparse target division")
    target = (numerator // 9) * pow(2, -1, total) % total
    require(target % 9 == 1, "principal unit required")
    position, period, modulus = 0, 1, 9
    while modulus < total:
        tick()
        modulus *= 3
        choices = [position + c * period for c in range(3)
                   if pow(10, position + c * period, modulus) == target % modulus]
        require(len(choices) == 1, "ternary choice not unique")
        position = choices[0]
        period *= 3
    return position if position % 2 else position + period


def fmod(length, position, modulus):
    return (7 * pow(10, length, modulus) - 18 * pow(10, position, modulus) - 25) % modulus


def carry(a, tick=lambda: None):
    total = 3**a
    length = (total + 4) // 7
    s = representative(a, tick)
    require(3 <= s < 2 * 3**(a - 2) and s % 6 == 3, "odd representative domain")
    require(fmod(length, s, 9 * total) == 0, "full same-position sum failed")
    actual = s < length
    row = {"a": a, "L": length, "s": s, "actual": actual, "sum_F_residue": 0,
           "q": length // math.gcd(length, s), "valuation": None,
           "first_failed_depth": None, "original_n_residue": None,
           "outcome": "class_miss" if not actual else "unresolved_depth_cap"}
    if actual:
        require(fmod(length, s, 225 * total) == 0, "complete non-seven divisor failed")
        for depth in range(1, 65):
            tick()
            modulus = 7**depth
            residue = fmod(length, s, modulus) * pow(9, -1, modulus) % modulus
            if residue:
                row.update(valuation=depth - 1, first_failed_depth=depth,
                           original_n_residue=residue,
                           outcome="excluded" if depth <= length - 2 else "requires_full_predicate_review")
                break
    return row


def suffix(width, tick=lambda: None):
    """Enumerate multiples, not words. Width includes leading zero places."""
    modulus = 5**width
    survivors = []
    for q in range(2**width):
        tick()
        word = str(modulus * q).zfill(width)
        if all(c in "3579" for c in word):
            survivors.append({"word": word, "sum_mod9": sum(map(int, word)) % 9,
                              "sevens": word.count("7"), "fives": word.count("5")})
    return {"width": width, "survivors": survivors}


REGISTERED = {"bound": bound, "overlap": overlap, "carry": carry, "suffix": suffix}
