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


def increment(a, tick=lambda: None):
    """Test the stronger depth-five obstruction, not the universal deadline."""
    require(type(a) is int and 37 <= a <= 1801 and (a-31) % 6 == 0, "increment domain")
    total = 3**a
    length = (total + 4)//7
    s, previous = representative(a, tick), representative(a-6, tick)
    d = 3**(a-8)
    k, remainder = divmod(s-previous, 2*d)
    cap = (length-1-previous)//(2*d)
    require(remainder == 0 and 0 <= k <= 728 and 0 <= cap <= 468, "increment bounds")
    root, period, modulus = 0, 1, 7
    roots, children = [0], []
    for depth in range(1,5):
        tick()
        residues = [fmod(length,previous+2*d*(root+c*period),modulus*7)//modulus for c in range(7)]
        require(all(fmod(length,previous+2*d*(root+c*period),modulus*7) % modulus == 0 for c in range(7)), "nonintegral lift")
        require(residues == [(residues[0]+2*c)%7 for c in range(7)], "lift coefficient")
        root += residues.index(0)*period
        roots.append(root); children.append(residues)
        modulus *= 7; period *= 7
    actual = 3 <= s < length
    require(actual == (k <= cap) and s % 6 == 3 and fmod(length,s,9*total) == 0, "same actual position")
    if actual:
        require(fmod(length,s,225*total) == 0, "full non-seven condition")
    failure = next((m for m in range(1,6) if fmod(length,s,7**m)), None) if actual else None
    obstruction = ("class_miss" if not actual else "root_outside" if root > cap else
                   "wrong_increment" if root != k else "depth_five_agreement")
    return {"a":a,"L":length,"s":s,"previous":previous,"k":k,"K":cap,
            "actual":actual,"coprime":math.gcd(length,s)==1,"roots":roots,"children":children,
            "root5":root,"obstruction":obstruction,"first_failed_depth":failure,
            "outcome":"unresolved_depth_cap" if actual and failure is None else
                      "excluded" if actual and failure <= length-2 else "class_miss"}


REGISTERED["increment"] = increment

from replay47 import KIND as REPLAY47, forward as replay47_forward
REGISTERED[REPLAY47] = replay47_forward

from local_information import phase_map, prefix_compat
REGISTERED.update({"phase-map":phase_map,"prefix-compat":prefix_compat})

from mixed_intervals import KIND as MIXED_INTERVAL, DEPENDENCE, investigate, test_seven_factor
REGISTERED[MIXED_INTERVAL] = investigate
REGISTERED[DEPENDENCE] = test_seven_factor
from mixed_probe import KIND as PROJECTION, compute as compute_projection
REGISTERED[PROJECTION] = compute_projection
