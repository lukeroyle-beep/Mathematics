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


def test_interrupted_quotient_reuses_only_valid_bound_groups(tmp_path, monkeypatch):
    from common import atomic, envelope, read, unseal
    root = Path(__file__).resolve().parent.parent / "reviews/2026-12-11-adversarial/full"
    monkeypatch.setattr(replay47, "__file__", str(tmp_path/"replay47.py"))
    cases = []
    oracle = {}
    for side, name in replay47.NATIVE.items():
        (tmp_path/name).write_text(name)
        lines = (root/(side+".csv")).read_text().splitlines(keepends=True)
        for end, start in replay47.GROUPS.items():
            row = {"last":end, "source":replay47.SOURCE_REVISION, "binary_sha256":file_hash(tmp_path/name),
                   "csv":lines[0]+"".join(r for r in lines[1:] if start <= int(r.split(",")[0]) <= end)}
            if end == 39:
                row["positive_control_csv"] = (root/(side+"_control.csv")).read_text()
            if side == "front":
                cases.append((end,row))
            else:
                oracle[end] = row
    calls = []
    def run(side, end, tick):
        calls.append(end)
        if calls == [39,45]:
            raise InterruptedError
        return oracle[end]
    monkeypatch.setattr(replay47, "run_group", run)
    cp = tmp_path/"verifier.json"
    identity = {"specification":"bound-spec"}
    with pytest.raises(InterruptedError):
        replay47.verify_groups(cases, "original", identity, cp, lambda:None)
    with pytest.raises(Discrepancy):
        replay47.verify_groups(cases, "changed", identity, cp, lambda:None)
    with pytest.raises(Discrepancy):
        replay47.verify_groups(cases, "original", {}, cp, lambda:None)
    saved = unseal(read(cp))
    wrong = deepcopy(saved)
    wrong["rows"][0]["csv"] += "0"
    atomic(cp, envelope(wrong))
    with pytest.raises(Discrepancy):
        replay47.verify_groups(cases, "original", identity, cp, lambda:None)
    atomic(cp, envelope(saved))
    result = replay47.verify_groups(cases, "original", identity, cp, lambda:None)
    require(calls==[39,45,45,47] and result==list(oracle.values()), "failed to resume exact quotient prefix")
