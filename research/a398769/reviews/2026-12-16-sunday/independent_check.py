"""Independent bounded checks of the sparse mixed local-position formulas.

This program checks examples. The universal conclusions rely on the proof.
"""
import hashlib
import json
import math
from pathlib import Path


def valuation(n, prime):
    if n <= 0:
        raise ValueError("valuation requires a positive integer")
    count = 0
    while n % prime == 0:
        n //= prime
        count += 1
    return count


def run():
    lengths = positions = local_passes = seven_square_positions = 0
    for length in range(9, 2000, 18):
        exponent = valuation(length, 3)
        cofactor = length // 3**exponent
        modulus = 7 * 3 ** (exponent + 2)
        # Modular Horner construction of the all-seven word, then two
        # physical digit replacements. No division by a repunit denominator.
        residue = 0
        for _ in range(length):
            residue = (10 * residue + 7) % modulus
        base = (residue - 2) % modulus
        ten_power = 1
        for place in range(1, length):
            ten_power = 10 * ten_power % modulus
            actual = (base + 2 * ten_power) % modulus == 0
            scale = 3 ** (exponent - 2)
            predicted = (
                exponent >= 3
                and place % scale == 0
                and (place // scale) % 9 == cofactor % 9
                and (place // scale) % 2 == 0
            )
            if actual != predicted:
                raise ValueError(("local mismatch", length, place))
            positions += 1
            local_passes += actual
            if place % 6 == 0:
                residue49 = 0
                for digit_place in range(length - 1, -1, -1):
                    digit = 5 if digit_place == 0 else 9 if digit_place == place else 7
                    residue49 = (10 * residue49 + digit) % 49
                if (residue49 == 0) != (place % 42 == 24):
                    raise ValueError(("seven-square mismatch", length, place))
                seven_square_positions += 1
        lengths += 1

    controls = []
    for length, place in ((135, 42), (1215, 864)):
        digits = [7] * length
        digits[-1] = 5
        digits[length - 1 - place] = 9
        number = int("".join(map(str, digits)))
        reconstructed = []
        remaining = number
        while remaining:
            remaining, digit = divmod(remaining, 10)
            reconstructed.append(digit)
        product = math.prod(reconstructed)
        digit_sum = sum(reconstructed)
        controls.append({
            "L": length,
            "j": place,
            "digit_sum": digit_sum,
            "sum_pass": number % digit_sum == 0,
            "v3_n": valuation(number, 3),
            "v7_n": valuation(number, 7),
            "v7_PS": valuation(product * digit_sum, 7),
            "full_pass": number % (product * digit_sum) == 0,
        })
    return {
        "lengths": lengths,
        "positions": positions,
        "local_passes": local_passes,
        "seven_square_positions": seven_square_positions,
        "controls": controls,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
