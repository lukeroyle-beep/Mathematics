"""Verify the finite part of the conditional two-five argument in notes.md.

Run with Python 3.9 or later. No packages, network calls or files are needed.
The script checks only integer statements. It does not prove an abc inequality.
"""
from collections import defaultdict
from math import gcd


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def verify_constants():
    check(7**200 > 10**169, "logarithm of 7")
    check(70 * 21 * 7**4 < 10**7, "radical prefactor")
    check(6 * 4**256 < 5 * 10**155, "Baker prefactor")
    check(7 * 10_000 > 67_000, "length bound")
    check([gcd(7 * 10**6, 18 * 10**i + 25) for i in (1, 2)] == [5, 25],
          "short positions")


def screen():
    # For each fixed depth d, before testing length L, bucket r holds exactly
    # the positions 1 <= i < L satisfying 18 * 10**i == r modulo 7**d.
    buckets = defaultdict(list)
    old_depth = 0
    result = []
    pairs = 0
    for length in range(3, 10_000):
        depth = min(6, length - 2)
        modulus = 7**depth
        if depth != old_depth:
            buckets.clear()
            to_add = range(1, length)
            old_depth = depth
        else:
            to_add = (length - 1,)
        for i in to_add:
            buckets[18 * pow(10, i, modulus) % modulus].append(i)
        target = (7 * pow(10, length, modulus) - 25) % modulus
        result.extend((length, i) for i in buckets.get(target, ()))
        pairs += length - 1
    return pairs, result


def independent_screen():
    # Independent enumeration of all pairs. Iterate both powers by multiplication.
    result = []
    ten_to_length = 100
    for length in range(3, 10_000):
        ten_to_length *= 10
        modulus = 7**min(6, length - 2)
        target = (7 * ten_to_length - 25) % modulus
        position_term = 180 % modulus
        for i in range(1, length):
            if position_term == target:
                result.append((length, i))
            position_term = 10 * position_term % modulus
    return result


def main():
    verify_constants()
    count, retained = screen()
    check(count == 49_985_000, "pair count")
    check(retained == independent_screen(), "disagreement between prefilters")
    check(len(retained) == 464, "unexpected prefilter count")
    hits = []
    for length, i in retained:
        modulus = 7**(length - 2)
        f = 7 * 10**length - 18 * 10**i - 25
        word = (7 * ((10**length - 1) // 9) - 2 * (10**i + 1))
        check(f == 9 * word, "word identity")
        check(f % modulus == (7 * pow(10, length, modulus)
                              - 18 * pow(10, i, modulus) - 25) % modulus,
              "full remainder")
        if f % modulus == 0:
            hits.append((length, i))
    print("Lengths 3 through 9,999, including even lengths")
    print("Pairs checked", count)
    print("Retained by both prefilters", len(retained))
    print("Full seven-power hits", hits)
    check(not hits, "counterexample to finite seven-power exclusion")


if __name__ == "__main__":
    main()
