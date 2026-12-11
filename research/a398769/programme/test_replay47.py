from copy import deepcopy
import csv
import io
from pathlib import Path
import pytest

import activate
from common import Discrepancy, file_hash, require, validate
import replay47


def test_reviewed_csv_blocks_and_rejections():
    root = Path(__file__).resolve().parent.parent / "reviews/2026-12-11-adversarial/full"
    for side in replay47.NATIVE:
        controls = (root / (side + "_control.csv")).read_text()
        replay47.checked_output(side, "control", controls)
        lines = (root / (side + ".csv")).read_text().splitlines(keepends=True)
        coverage = []
        for end, start in replay47.GROUPS.items():
            block = lines[0] + "".join(line for line in lines[1:] if start <= int(line.split(",")[0]) <= end)
            coverage.extend(replay47.checked_output(side, end, block))
            with pytest.raises(Discrepancy):
                replay47.checked_output(side, end, lines[0])
        require([x[0] for x in coverage] == list(range(1,48,2)) and sum(x[1] for x in coverage)==130000,
                "registered groups must cover the entire multiset inventory")


def test_native_cutover_and_closed_spec(tmp_path):
    for name in replay47.NATIVE.values():
        (tmp_path/name).write_bytes(name.encode())
    hashes = {name:file_hash(tmp_path/name) for name in replay47.NATIVE.values()}
    review = {"replay47_native_sha256": hashes}
    payload = activate.native_replay_payload(tmp_path, review)
    require(set(payload)==set(hashes), "missing native tools")
    (tmp_path/"replay47-back").write_bytes(b"changed")
    with pytest.raises(Discrepancy):
        activate.native_replay_payload(tmp_path, review)
    spec = replay47.make_spec({"revision":"a"*40, "source_hashes":hashes, "environment":{}})
    validate(spec)
    wrong = deepcopy(spec)
    wrong["parameters"]["values"] = [39,45]
    with pytest.raises(Discrepancy):
        validate(wrong)
