"""Literal decimal check, independent of the binary mask projection."""
from bisect import bisect_left
from itertools import product
from math import comb, gcd, prod

from common import encoded, require

# The old complete enumeration at 155 is the calibration, not a prediction for 157.
CALIBRATION = (16777216, 107801604682176811844064421003985237000, 0)


def decimals(width):
    for digits in product("39", repeat=width):
        yield "".join(digits)


def admissible(middle, width, count):
    if not 0 <= count <= width or middle % 6 != 3:
        return False
    least = int("3" * (width - count) + "9" * count)
    greatest = int("9" * count + "3" * (width - count))
    return least <= middle <= greatest


def stop_on_full_hit(word):
    """An unexpected hit belongs in the durable worker error, even on a different traversal."""
    digits = list(map(int, word))
    divisor = prod(digits) * sum(digits)
    require(int(word) % divisor != 0,
            "possible full-divisor witness, stop for immediate independent review: " + word)
    return divisor


def literal_blocks(tail, width, period, tick):
    """Split unknown low digits differently. Combine the head with the units side."""
    last = (tail - 12) // 2
    scale = 10**(tail + 4) // 625
    inverse = pow(scale, -1, period)
    ends = [(s, -(int(s + "9375") // 625) * inverse % period) for s in decimals(last)]
    table = []
    for index, head in enumerate(decimals(12)):
        if index % 32 == 0:
            tick()
        leading = int(head) * 10**width
        for end, residue in ends:
            table.append(((residue - leading) % period, head, end))
    table.sort()
    tick()
    low, high = int("3" * width), int("9" * width)
    require(high < period and len(table) == 2**(last + 12), "bad literal partition")
    scale_left = 10**(last + 4) // 625
    count = 0
    for index, front in enumerate(decimals(tail - last)):
        if index % 1024 == 0:
            tick()
        offset = -(int(front) * scale_left) * inverse % period
        # Both summands lie in [0,period). A possible middle is their sum
        # or the sum minus the period. Test both closed intervals.
        for shift in (offset, offset - period):
            first = bisect_left(table, (low - shift,))
            stop = bisect_left(table, (high - shift + 1,))
            for j in range(first, stop):
                part, head, end = table[j]
                yield head, part + shift, front + end
        count += 1
    require(count == 2**(tail - last) and count * len(table) == 2**(tail + 12),
            "literal pair inventory incomplete")


def check_interval(length, row, tick, *, removed=1):
    require(length in (155, 157), "wrong literal length")
    require(removed == 1 or (length == 157 and removed == 7), "wrong comparison divisor")
    require([s for s in map("".join, product("3579", repeat=4)) if int(s) % 625 == 0] == ["9375"],
            "forced suffix mismatch")
    require(admissible(339, 3, 1) and admissible(933, 3, 1)
            and not admissible(333, 3, 1) and not admissible(934, 3, 1), "literal interval controls")
    nines, tail = {155: (109, 24), 157: (108, 26)}[length]
    digits = list(map(int, "9" * (nines - 1) + "3" * (length - nines - 3) + "9375"))
    divisor = sum(digits) * prod(digits)
    require(len(digits) == length and sum(digits) == 1125 and gcd(10**(4 + tail), divisor) == 625,
            "original inventory mismatch")
    width = length - tail - 16
    universe = sum(comb(tail, i) * comb(width + 12, nines - 1 - i) for i in range(tail + 1))
    require(universe == comb(length - 4, nines - 1), "low-weight inventory mismatch")
    survivors = []
    for head, middle, low in literal_blocks(tail, width, divisor // (625 * removed), tick):
        remaining = nines - 1 - head.count("9") - low.count("9")
        if not admissible(middle, width, remaining):
            continue
        word = head + str(middle) + low + "9375"
        require(len(word) == length and int(word) % (divisor // removed) == 0, "literal residue mismatch")
        if set(str(middle)) <= {"3", "9"} and word.count("9") == nines:
            actual = stop_on_full_hit(word)
            require(sum(map(int, word)) == 1125 and actual == divisor, "literal candidate inventory mismatch")
        trans = str.maketrans("39", "01")
        mask = str((middle - int("3" * width)) // 6).zfill(width)
        survivors.append({"prefix": head.translate(trans), "low": low.translate(trans),
                          "middle": mask, "literal_hit": False})
        # A single confirmed example suffices. Producer and verifier have
        # different traversal orders, so match the exact submitted example.
        if length == 157 and survivors[-1:] == row.get("survivors"):
            survivors = survivors[-1:]
            break
    if length == 155:
        require((2**tail, universe, sum(s["literal_hit"] for s in survivors)) == CALIBRATION,
                "155 calibration differs from the retained full enumeration")
    require(length == 155 or len(survivors) <= 1, "wrong stopping witness")
    expected = {"length": length, "nines": nines, "high_width": length - tail - 4,
                "divisor_removed": removed,
                "tail_width": tail, "low_masks": 2**tail, "prefixes": 4096,
                "composition_size": str(universe), "exhaustive": length == 155 or not survivors,
                "survivors": sorted(survivors, key=lambda s: (s["prefix"], s["low"])),
                "outcome": ("calibration" if length == 155 else "interval_survives" if survivors else
                            "independent_of_seven" if removed == 7 else "composition_excluded")}
    require(encoded(row) == encoded(expected), "mixed interval certificate disagrees with literal computation")


def check_seven_factor(length, row, tick):
    check_interval(length, row, tick, removed=7)
