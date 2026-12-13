"""Small exact controls. No production investigation is launched by these tests."""
import copy
from itertools import product
from pathlib import Path
import csv

import pytest

from common import Discrepancy, require, validate
from experiments import REGISTERED
from verifiers import CHECKERS
import mixed_intervals as m
import mixed_interval_verifier as literal


def tick():
    pass


def test_wrapped_join_matches_all_subsets_and_closed_intervals():
    m.interval_controls(tick)
    steps = [6, 9, 50, 11, 6]
    # Repeated sums, negative starts, both endpoints, impossible inventories.
    for target in range(113):
        for weight in range(9):
            expected = set()
            for rank in range(32):
                remainder = (target - sum(x for i, x in enumerate(steps) if rank & 2**i)) % 113
                inventory = [int("".join(s)) for s in product("01", repeat=3)
                             if s.count("1") + rank.bit_count() == weight]
                if inventory and min(inventory) <= remainder <= max(inventory):
                    expected.add((rank, remainder))
            found = list(m.matches(steps, target, 113, 3, weight, tick))
            require(sorted(found) == sorted(expected), "circular interval or multiplicity error")


def test_literal_nonzero_and_empty_controls():
    head, tail = "3" * 12, "3" * 12
    n = int(head + "39" + tail + "9375")
    require(list(literal.literal_blocks(12, 2, n // 625, tick)) == [(head, 39, tail)], "planted literal")
    require(not list(literal.literal_blocks(12, 2, 10**30 + 1, tick)), "empty literal")
    require(literal.admissible(39, 2, 1) and literal.admissible(93, 2, 1), "closed literal endpoints")
    require(not literal.admissible(40, 2, 1), "middle must be three modulo six")
    require(not literal.admissible(39, 2, -1), "impossible weight")


@pytest.mark.parametrize("implementation", [m, literal])
def test_unexpected_full_hit_is_retained_immediately(implementation):
    # Unrestricted positive control. The production caller first checks the
    # literal alphabet and counts. A later example must never erase a hit.
    with pytest.raises(Discrepancy, match="immediate independent review: 111$"):
        implementation.stop_on_full_hit("111")
    implementation.stop_on_full_hit("357937935933375")


@pytest.mark.parametrize("length,relaxed", [(155, False), (157, False), (157, True)])
def test_spec_boundaries(length, relaxed):
    spec = m.make_spec(length, {"revision": "a"*40, "environment": {}, "source_hashes": {}}, omit_seven=relaxed)
    require(validate(spec) == spec and spec["type"] in REGISTERED and spec["type"] in CHECKERS,
            "missing normal worker route")
    for key, value in (("id", "other"), ("leading_places", 13), ("parameters", {"values": [length + 2]}),
                       ("reservation_seconds", 1800.0), ("template", "other"), ("decision", "scan")):
        with pytest.raises(Discrepancy):
            validate(dict(spec, **{key: value}))
    wrong = copy.deepcopy(spec)
    wrong["provenance"]["revision"] = "a" * 39
    with pytest.raises(Discrepancy):
        validate(wrong)


def test_retained_and_literal_controls(monkeypatch):
    csv_path = Path(__file__).parent.parent / "reviews/2026-12-11-adversarial/masks/low.csv"
    with csv_path.open() as data:
        previous, = (x for x in csv.DictReader(data) if x["length"] == "155")
    require(tuple(int(previous[k]) for k in ("low_masks", "words", "hits")) == literal.CALIBRATION,
            "historical certificate changed")
    monkeypatch.setattr(literal, "literal_blocks", lambda *args: iter(()))
    row = {"length": 155, "nines": 109, "tail_width": 24, "high_width": 127,
           "divisor_removed": 1, "low_masks": 2**24, "prefixes": 4096,
           "composition_size": previous["words"], "outcome": "calibration", "exhaustive": True, "survivors": []}
    literal.check_interval(155, row, tick)
    for key, value in (("tail_width", 23), ("divisor_removed", 7), ("exhaustive", 1), ("survivors", [{}])):
        with pytest.raises(Discrepancy):
            literal.check_interval(155, dict(row, **{key: value}), tick)


def test_cancel_in_join():
    def interrupt():
        raise InterruptedError()
    with pytest.raises(InterruptedError):
        list(m.matches([1, 5], 0, 101, 2, 0, interrupt))
    with pytest.raises(InterruptedError):
        list(literal.literal_blocks(12, 2, 101, interrupt))
