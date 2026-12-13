"""Separate arithmetic/enumeration. Does not import producer implementations."""
import math
from common import require, unseal, digest, validate, original


def cube_floor(n):
    lo, hi = 0, 1 << ((n.bit_length() + 2) // 3)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid**3 <= n:
            lo = mid
        else:
            hi = mid - 1
    return lo


def check_bound(a, row, tick):
    length = (pow(3, a) + 4) // 7
    b = 312000 * (a * a + 40 * a + 400)
    q = cube_floor((length - 2) // b)
    require(b * q**3 <= length - 2 < b * (q + 1)**3, "cube endpoints")
    require(row == {"a": a, "L": length, "q_cap": q,
                    "coprime_excluded_by_bound": b * length**3 <= length - 2,
                    "corollary_large_comparison": pow(3, a) > 7 * 624000**61 * (a + 20)**122}, "bound table mismatch")


def word_from_rank(rank, width, alphabet):
    digits = []
    for _ in range(width):
        rank, index = divmod(rank, len(alphabet))
        digits.append(alphabet[index])
    return "".join(reversed(digits))


def check_overlap(length, row, tick):
    counts = dict(words=4**length, separate=0, full=0, spurious=0,
                  three_nine=0, three_nine_full=0)
    histogram, first = {}, None
    for rank in range(4**length):
        if rank % 4096 == 0:
            tick()
        word = word_from_rank(rank, length, "3579")
        n = int(word)
        total = sum(int(c) for c in word)
        product = math.prod(int(c) for c in word)
        quotient, remainder = divmod(n, product)
        full = remainder == 0 and quotient % total == 0
        counts["full"] += full
        only39 = set(word) <= {"3", "9"}
        counts["three_nine"] += only39
        counts["three_nine_full"] += only39 and full
        if only39:
            b = word.count("9")
            m = int(word.translate(str.maketrans("39", "13")))
            require(n == 3 * m and full == (m % (3**(length + b) * (length + 2 * b)) == 0), "Stage4 same-word identity")
        if remainder == 0 and n % total == 0:
            counts["separate"] += 1
            if not full:
                counts["spurious"] += 1
                missing = total // math.gcd(quotient, total)
                histogram[str(missing)] = histogram.get(str(missing), 0) + 1
                if first is None:
                    first = n
    require(row == {"length": length, **counts, "missing_factors": histogram,
                    "first_spurious": first}, "original decimal overlap mismatch")


def join(left, right, modulus):
    a, ap = left
    b, bp = right
    return ((a * bp + b) % modulus, ap * bp % modulus)


def repeated(digit, length, modulus):
    require(length >= 0 and modulus > 0, "invalid decimal block")
    result, block = (0, 1), (digit, 10)
    while length:
        if length & 1:
            result = join(result, block, modulus)
        block = join(block, block, modulus)
        length >>= 1
    return result


def decimal_word(length, s, modulus):
    require(0 < s < length, "not an actual word")
    result = repeated(7, length - s - 1, modulus)
    for block in ((5, 10), repeated(7, s - 1, modulus), (5, 10)):
        result = join(result, block, modulus)
    return result[0]


def recover_from_blocks(a, tick):
    total = 3**a
    length = (total + 4) // 7
    target = (repeated(7, length, total)[0] - 2) * pow(2, -1, total) % total
    position, order, value, shift, modulus = 0, 1, 1, 10, 9
    require(target % 9 == 1, "block target")
    while modulus < total:
        tick()
        modulus *= 3
        children = [j for j in (0, 1, 2) if (value * shift**j - target) % modulus == 0]
        require(len(children) == 1, "block child uniqueness")
        c = children[0]
        position += c * order
        value = value * pow(shift, c, total) % total
        order *= 3
        shift = pow(shift, 3, total)
    require(order == 3**(a - 2) and pow(10, order, total) == 1 and
            pow(10, order // 3, total) != 1, "exact order")
    return position if position % 2 else position + order


def check_carry(a, row, tick):
    total, length = 3**a, (3**a + 4) // 7
    s = recover_from_blocks(a, tick)
    actual = 3 <= s < length
    expected = {"a": a, "L": length, "s": s, "actual": actual, "sum_F_residue": 0,
                "q": length // math.gcd(length, s), "valuation": None,
                "first_failed_depth": None, "original_n_residue": None,
                "outcome": "class_miss" if not actual else "unresolved_depth_cap"}
    if actual:
        require(decimal_word(length, s, 25 * total) == 0, "original non-seven divisor")
        for depth in range(1, 65):
            tick()
            residue = decimal_word(length, s, 7**depth)
            if residue:
                expected.update(valuation=depth - 1, first_failed_depth=depth,
                                original_n_residue=residue,
                                outcome="excluded" if depth <= length - 2 else "requires_full_predicate_review")
                break
    require(row == expected, "independent original-block carry mismatch")


def check_suffix(width, row, tick):
    survivors = []
    for rank in range(4**width):
        if rank % 4096 == 0:
            tick()
        word = word_from_rank(rank, width, "3579")
        if int(word) % 5**width == 0:
            survivors.append({"word": word, "sum_mod9": sum(map(int, word)) % 9,
                              "sevens": word.count("7"), "fives": word.count("5")})
    require(row == {"width": width, "survivors": survivors}, "suffix enumeration mismatch")


CHECKERS = {"bound": check_bound, "overlap": check_overlap, "carry": check_carry, "suffix": check_suffix}


def check_increment(a, row, tick):
    """Independent exhaustive residue-class test using original decimal blocks.

    Algebraic positions outside the word use the repeated-seven sum minus two
    powers. They are never treated as literal eligible words.
    """
    length, total = (3**a+4)//7, 3**a
    s = recover_from_blocks(a,tick)
    previous = recover_from_blocks(a-6,tick)
    d = 3**(a-8)
    k = (s-previous)//(2*d)
    cap = (length-1-previous)//(2*d)
    require(s == previous+2*d*k and 0 <= k <= 728 and 0 <= cap <= 468, "independent increment")
    modulus = 7**5
    base = (repeated(7,length,modulus)[0]-2-2*pow(10,previous,modulus))%modulus
    power, ratio = pow(10,previous,modulus), pow(10,2*d,modulus)
    all_values = []
    current = power
    rep = repeated(7,length,modulus)[0]
    for j in range(2401):
        if j % 32 == 0: tick()
        all_values.append((rep-2-2*current)%modulus)
        current = current*ratio%modulus
    roots = []
    for depth in range(1,6):
        candidates = [j for j in range(7**(depth-1)) if all_values[j] % (7**depth) == 0]
        require(len(candidates)==1,"independent root uniqueness")
        roots.append(candidates[0])
    children=[]
    for depth in range(1,5):
        # Producer lists F/7^m; reconstruct n blocks, then multiply by nine.
        children.append([((9*all_values[roots[depth-1]+c*7**(depth-1)])%(7**(depth+1)))//(7**depth) for c in range(7)])
    actual = 3<=s<length
    require(actual == (k<=cap) and s%6==3,"independent actual domain")
    if actual:
        require(decimal_word(length,s,25*total)==0,"original full non-seven predicate")
    failure = next((m for m in range(1,6) if decimal_word(length,s,7**m)),None) if actual else None
    root=roots[-1]
    obstruction="class_miss" if not actual else "root_outside" if root>cap else "wrong_increment" if root!=k else "depth_five_agreement"
    expected={"a":a,"L":length,"s":s,"previous":previous,"k":k,"K":cap,"actual":actual,
              "coprime":math.gcd(length,s)==1,"roots":roots,"children":children,"root5":root,
              "obstruction":obstruction,"first_failed_depth":failure,
              "outcome":"unresolved_depth_cap" if actual and failure is None else "excluded" if actual and failure<=length-2 else "class_miss"}
    require(row==expected,"independent increment/block mismatch")


CHECKERS["increment"] = check_increment


def check_certificate(certificate, spec, provenance, tick=lambda: None, *, checkpoint=None):
    validate(spec)
    payload = unseal(certificate)
    require(set(payload) == {"schema", "complete", "spec", "provenance", "rows"}, "unexpected certificate fields")
    require(payload["schema"] == 1 and payload["complete"] is True, "partial certificate")
    require(payload["spec"] == digest(spec), "wrong experiment/input")
    require(payload["provenance"] == provenance, "wrong revision/environment")
    values = spec["parameters"]["values"]
    require(len(payload["rows"]) == len(values), "missing or duplicate cases")
    result = {"verified": True, "cases": len(values), "certificate_sha256": certificate["sha256"],
              "kind": "independently_verified_finite_computation", "theorem_promotion": False}
    cases = zip(values, payload["rows"])
    if spec["type"] == "full-alphabet-replay":
        from replay47 import verify_groups
        result["quotient_replay"] = verify_groups(list(cases), certificate["sha256"], provenance, checkpoint, tick)
    else:
        for value, row in cases:
            CHECKERS[spec["type"]](value, row, tick)
    return result


def controls():
    require(original(111)["qualifies"] and not original(111)["counterexample"], "nonzero positive control")
    require(original(111111111111111117111)["qualifies"], "large positive control")
    for n in (0, 5, 35, 101, 357937935933375):
        require(not original(n)["qualifies"], "negative original predicate control")
    trap = 357937935933375
    ds = list(map(int, str(trap)))
    p, s = math.prod(ds), sum(ds)
    require(trap % p == 0 and trap % s == 0 and trap % (p * s) != 0, "separate-divisor trap")
    for length in range(5, 66, 2):
        for pos in range(3, length, 6):
            word = ["7"] * length
            word[-1] = word[-1 - pos] = "5"
            n = int("".join(word))
            total, product = sum(map(int, word)), math.prod(map(int, word))
            f = 7 * 10**length - 18 * 10**pos - 25
            require(total == 7 * length - 4 and product == 25 * 7**(length - 2), "literal S/P identity")
            require(f == 9 * n and (n % (total * product) == 0) == (f % (225 * total * 7**(length - 2)) == 0), "full F equivalence")
            for modulus in (49, 9 * total, 225 * total):
                require(decimal_word(length, pos, modulus) == n % modulus, "block representation control")
    # Modulo S alone loses the two factors of three from F=9n.
    length, pos = 313, 51
    total = 7 * length - 4
    f = 7 * 10**length - 18 * 10**pos - 25
    require(f % total == 0 and f % (9 * total) != 0, "factor-nine negative control")
    require(decimal_word((3**25 + 4)//7, recover_from_blocks(25, lambda: None), 49) == 0, "nonzero depth-two control")
    return {"positive": [111, 111111111111111117111], "negative": [0, 5, 35, 101, trap],
            "factor_nine_trap": [313, 51], "block_and_full_divisor_checks": "passed"}

from local_information_verifier import check_phase, check_prefix
CHECKERS.update({"phase-map":check_phase,"prefix-compat":check_prefix})

from mixed_interval_verifier import check_interval, check_seven_factor
CHECKERS["mixed-interval"] = check_interval
CHECKERS["mixed-seven-dependence"] = check_seven_factor
from probe_decimal import check as check_projection
CHECKERS["mixed-projection"] = check_projection
