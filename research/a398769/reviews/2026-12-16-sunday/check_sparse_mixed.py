#!/usr/bin/env python3
"""Finite controls for sparse_mixed_extension.md; no infinite proof by search."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import prod


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def valuation(number, prime):
    require(number > 0, "valuation requires positive input")
    value = 0
    while number % prime == 0:
        number //= prime
        value += 1
    return value


def literal(length, position):
    require(0 < position < length, "position outside physical word")
    digits = ["7"] * length
    digits[-1] = "5"
    digits[-position - 1] = "9"
    word = "".join(digits)
    counts = Counter(word)
    require(counts == {"7": length - 2, "5": 1, "9": 1}, "wrong inventory")
    return int(word), sum(int(d) for d in word), counts


def predicted_positions(length):
    a = valuation(length, 3)
    m = length // 3**a
    if a == 2:
        return set()
    require(a >= 3, "length outside stated domain")
    return {3**(a-2) * u for u in range(1, 9*m)
            if u % 2 == 0 and (u-m) % 9 == 0}


def original_predicate(number):
    digits = [int(d) for d in str(number)]
    product = prod(digits)
    digit_sum = sum(digits)
    return product > 0 and number % (product * digit_sum) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-length", type=int, default=999)
    args = parser.parse_args()
    require(9 <= args.max_length <= 2000, "finite control ceiling is 2000")
    digest = sha256()
    length_count = position_count = excluded_lengths = local_count = 0
    square_count = 0
    for length in range(9, args.max_length + 1, 18):
        expected = predicted_positions(length)
        observed = set()
        a = valuation(length, 3)
        length_count += 1
        for position in range(1, length):
            number, digit_sum, counts = literal(length, position)
            require(digit_sum == 7 * length, "literal digit sum mismatch")
            # Derive the required three power from literal product and sum.
            required_three = 2 * counts["9"] + valuation(digit_sum, 3)
            local = number % (7 * 3**required_three) == 0
            if local:
                observed.add(position)
                local_count += 1
            # The square equivalence requires the already proved 6|position.
            if position % 6 == 0:
                require((number % 49 == 0) == (position % 42 == 24),
                        f"seven-square mismatch at {(length, position)}")
                square_count += 1
            digest.update(f"{length},{position},{int(local)},{number % 49}\n".encode())
            position_count += 1
        require(observed == expected, f"local-position mismatch at {length}")
        if a == 2:
            require(not observed, f"excluded length {length} survived")
            excluded_lengths += 1

    controls = []
    for length, position, expected_v3, expected_v7 in [(135, 42, 5, 1), (1215, 864, 7, 2)]:
        number, digit_sum, counts = literal(length, position)
        product = prod(int(d) ** count for d, count in counts.items())
        require(number % digit_sum == 0, "positive local control lost full sum")
        require(valuation(number, 3) == expected_v3, "three control changed")
        require(valuation(number, 7) == expected_v7, "seven control changed")
        require(not original_predicate(number), "local control became full witness")
        require(valuation(product * digit_sum, 7) == length - 1,
                "full seven threshold changed")
        controls.append({"length": length, "position": position,
                         "passes_digit_sum": True, "v3_number": expected_v3,
                         "v7_number": expected_v7, "required_v7": length - 1,
                         "passes_full_product_times_sum": False})

    require(original_predicate(135), "original predicate positive control failed")
    trap = 357937935933375
    trap_digits = [int(d) for d in str(trap)]
    require(trap % prod(trap_digits) == 0 and trap % sum(trap_digits) == 0,
            "separate-divisor control failed")
    require(not original_predicate(trap), "separate factors incorrectly imply product")
    print(json.dumps({"claim_status": "finite_controls_passed",
                      "infinite_scope_requires_the_written_proof": True,
                      "min_length": 9, "max_length": args.max_length,
                      "length_step": 18, "lengths": length_count,
                      "physical_positions": position_count,
                      "excluded_v3_length_two": excluded_lengths,
                      "local_survivors": local_count,
                      "seven_square_equivalence_positions": square_count,
                      "ordered_records_sha256": digest.hexdigest(),
                      "controls": controls}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
