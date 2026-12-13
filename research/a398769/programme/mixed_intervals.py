"""Exact leading-interval test for one five, one seven and digit sum 1125."""
from bisect import bisect_left
from math import comb, gcd
import re

from common import digest, encoded, original, require

KIND = "mixed-interval"
TEMPLATE = "mixed-1125-interval-v1"
DEPENDENCE = "mixed-seven-dependence"
DEPENDENCE_TEMPLATE = "mixed-1125-without-seven-v1"
PREFIX = 12
LENGTHS = (155, 157)


def job_id(length, *, omit_seven=False):
    require(type(length) is int and length in LENGTHS, "unsupported mixed length")
    if omit_seven:
        require(length == 157, "factor control requires the 157-digit exclusion")
        return "mixed-1125-without-seven-157"
    return f"mixed-1125-interval-{length}"


def make_spec(length, config, *, omit_seven=False):
    calibration = length == 155
    template = DEPENDENCE_TEMPLATE if omit_seven else TEMPLATE
    spec = {
        "id": job_id(length, omit_seven=omit_seven), "type": DEPENDENCE if omit_seven else KIND,
        "template": template, "obligation": "O5",
        "parameters": {"values": [length]}, "leading_places": PREFIX,
        "question": ("Can the projection reproduce the complete 155-digit zero-hit control?"
                     if calibration else "Can twelve leading places exclude the 157-digit composition?"),
        "scope": "One five, one seven, sum 1125, forced 9375 suffix. Full product times sum on the same word.",
        "predictions": (["The calibrated count and zero hits agree.", "A disagreement blocks the method."]
                        if calibration else ["All weighted intervals miss.", "At least one interval survives."]),
        "controls": ["inclusive_endpoints", "empty_interval", "literal_product_times_sum",
                     "retained_155_zero_hits"],
        "verifier": "Independent literal decimal prefixes and suffixes modulo the original divisor divided by 625.",
        "decision": ("Stop on any discrepancy in the known coverage or literal hits. Agreement licenses the 157 test."
                     if calibration else "Stop at one surviving interval. Only an exhaustive empty result excludes this composition."),
        "limits": {"seconds": 1800, "checkpoint_seconds": 60, "workers": 1},
        "reservation_seconds": 1800,
        "scientific_key": digest({"method": template, "length": length, "leading_places": PREFIX}),
        "provenance": {"revision": config["revision"], "source_manifest": digest(config["source_hashes"]),
                       "environment": digest(config["environment"]), "template": template},
    }
    if omit_seven:
        spec.update(question="Does the same twelve-place exclusion still hold after removing the factor seven?",
                    scope="Necessary filter only. Keep the 157-digit inventory, suffix and split. Test the divisor divided by seven.",
                    predictions=["The interval proof needs seven.", "The weaker modulus already excludes the composition."],
                    verifier="Independent literal residue modulo the original divisor divided by 4375 after suffix reduction.",
                    decision="One surviving interval shows dependence on seven for this test alone. Otherwise seek a three-adic explanation.")
    return spec


def validate_spec(spec):
    prov = spec.get("provenance")
    require(isinstance(prov, dict) and set(prov) == {"revision", "source_manifest", "environment", "template"},
            "mixed provenance fields")
    for key in ("revision", "source_manifest", "environment"):
        size = 40 if key == "revision" else 64
        require(isinstance(prov[key], str) and re.fullmatch(f"[0-9a-f]{{{size}}}", prov[key]),
                "mixed provenance digest")
    omit_seven = spec.get("type") == DEPENDENCE
    require(spec.get("id") in {job_id(155), job_id(157), job_id(157, omit_seven=True)}, "unregistered mixed job")
    expected = make_spec(int(spec["id"].split("-")[-1]),
                         {"revision": prov["revision"], "source_hashes": {}, "environment": {}},
                         omit_seven=omit_seven)
    expected["provenance"] = prov
    require(prov["template"] == expected["template"] and encoded(spec) == encoded(expected), "unreviewed mixed specification")
    return spec


def repunit(width):
    return (10**width - 1) // 9


def contains(value, width, weight):
    if not 0 <= weight <= width:
        return False
    least = repunit(weight)
    return least <= value <= least * 10**(width - weight)


def subset_sums(steps, modulus, tick):
    """At rank i each set bit selects precisely the corresponding decimal place."""
    sums = [0]
    for step in steps:
        size = len(sums)
        for start in range(0, size, 4096):
            tick()
            sums.extend((x + step) % modulus for x in sums[start:min(size, start + 4096)])
    return sums


def matches(steps, target, modulus, width, nines, tick):
    """Join two halves on the circular interval [target - R_width, target]."""
    split = len(steps) // 2
    left = sorted((x, i) for i, x in enumerate(subset_sums(steps[:split], modulus, tick)))
    right = subset_sums(steps[split:], modulus, tick)
    require(len(left) * len(right) == 1 << len(steps), "missing mask ranks")
    radius = repunit(width)
    require(radius < modulus, "nonunique middle lift")
    for high, contribution in enumerate(right):
        if high % 1024 == 0:
            tick()
        end = (target - contribution) % modulus
        start = end - radius
        ranges = [(start, end)] if start >= 0 else [(start + modulus, modulus - 1), (0, end)]
        for lower, upper in ranges:
            index = bisect_left(left, (lower,))
            while index < len(left) and left[index][0] <= upper:
                residue, low = left[index]
                rank = low + (high << split)
                middle = (end - residue) % modulus
                if contains(middle, width, nines - rank.bit_count()):
                    yield rank, middle
                index += 1


def interval_controls(tick):
    # Modulo 101 the left entries are 0 and 97. The latter crosses zero.
    steps = [97, 41]
    for endpoint in (1, 10):
        require((0, endpoint) in list(matches(steps, endpoint, 101, 2, 1, tick)), "endpoint control")
    require((1, 10) in list(matches(steps, 6, 101, 2, 2, tick)), "wrap control")
    require(not list(matches(steps, 25, 101, 2, 1, tick)), "empty control")


def stop_on_full_hit(word):
    require(not original(int(word))["qualifies"],
            "possible full-divisor witness, stop for immediate independent review: " + word)


def investigate(length, tick, *, omit_seven=False):
    job_id(length, omit_seven=omit_seven)
    interval_controls(tick)
    nines = (373 - length) // 2
    divisor = 4375 * 3**(length + nines)
    base = 30000 * repunit(length - 4) + 9375
    require(gcd(60000, divisor) == 1875 and base % 1875 == 0, "mask reduction")
    full_modulus = divisor // 1875
    modulus = full_modulus // 7 if omit_seven else full_modulus
    target = (-base // 1875 * pow(32, -1, modulus)) % modulus
    high_width = len(str(9 * full_modulus)) - 1
    tail = length - 4 - high_width
    middle_width = high_width - PREFIX
    require(high_width == 127 and repunit(high_width) < full_modulus, "nonunique full-modulus high mask")
    inverse = pow(10, -tail, modulus)
    steps = [10**i * inverse % modulus for i in range(tail)]
    steps += [10**(middle_width + i) % modulus for i in range(PREFIX)]
    survivors = []
    for rank, middle in matches(steps, target * inverse, modulus, middle_width, nines - 1, tick):
        prefix = format(rank >> tail, f"0{PREFIX}b")
        low = format(rank % (1 << tail), f"0{tail}b")
        candidate = str(middle).zfill(middle_width)
        if set(candidate) <= {"0", "1"} and candidate.count("1") == nines - 1 - rank.bit_count():
            word = (prefix + candidate + low).translate(str.maketrans("01", "39")) + "9375"
            stop_on_full_hit(word)
            require(int(word) % (divisor // 7 if omit_seven else divisor) == 0, "literal residue mismatch")
        survivors.append({"prefix": prefix, "low": low, "middle": candidate, "literal_hit": False})
        if length == 157:
            break
    complete = length == 155 or not survivors
    return {"length": length, "nines": nines, "high_width": high_width, "tail_width": tail,
            "divisor_removed": 7 if omit_seven else 1,
            "low_masks": 1 << tail, "prefixes": 1 << PREFIX,
            "composition_size": str(comb(length - 4, nines - 1)), "exhaustive": complete,
            "survivors": sorted(survivors, key=lambda s: (s["prefix"], s["low"])),
            "outcome": ("calibration" if length == 155 else "interval_survives" if survivors else
                        "independent_of_seven" if omit_seven else "composition_excluded")}


def test_seven_factor(length, tick):
    return investigate(length, tick, omit_seven=True)
