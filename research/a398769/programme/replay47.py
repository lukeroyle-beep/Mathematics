"""Closed full-divisor replay of the two published C++ searches through 47."""
import csv
import hashlib
import io
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess

from common import atomic, digest, envelope, file_hash, original, read, require, unseal

KIND = "full-alphabet-replay"
TEMPLATE = "full-alphabet-47-v1"
SOURCE_REVISION = "563a474d546daf2b5195ba8b8248d0b40c2c343b"
NATIVE = {"front": "replay47-front", "back": "replay47-back"}
GROUPS = {39: 1, 45: 41, 47: 47}
# SHA-256 of the exact retained CSV header and rows for each independent view.
ARCHIVE_HASHES = {'front': {'control': '1e46cacdc9abd4c3a684a6c40d44d814ccbbafe23ddb3d46e4e5fe3824a7e84f',
           39: 'ee918d1a416d3a21b503e60748dd9f67429d61e7e7ac7b907a5081becdb35392',
           45: 'b2b69870f858ffdadbca272aa9f77facb5a43989832fd89312b9f2caa945ce4e',
           47: '00cfd7b8d7c08e0a41cd51a5e29f64cb96d74694b4d93c9508ba6a8c9c38e61b'},
 'back': {'control': '33369120613d2642daa3f2d94424f9e3082cad5d4d0c9130e0f01d2d7d42b074',
          39: '74bd571354a732fbb08ba3d22710af2bd9174f88b2c6d79ac297c5c6d6c92acb',
          45: '3a68d0e1d0ba8d4f119df4dd7f03d33d917f0f98306023447a57f84543f8f51c',
          47: '9fbfc627a8111243c1790b9e743bb7dbceb3603cbee625a238c5980bcdc93ba4'}}


def make_spec(config):
    inputs = {name: config["source_hashes"][name] for name in NATIVE.values()}
    return {"id": "full-alphabet-replay-47", "type": KIND, "template": TEMPLATE,
            "obligation": "O0/V1", "parameters": {"values": list(GROUPS)},
            "question": "Do both published algorithms reproduce the exhaustive odd-digit exclusion through 47?",
            "decision": "A mismatch stops acceptance and reopens the exact affected group. Agreement validates the finite comparison only.",
            "scope": "Same-word product times sum, odd lengths 1 through 47 with digits 3, 5, 7 and 9.",
            "limits": {"seconds": 1800, "checkpoint_seconds": 60, "workers": 1}, "reservation_seconds": 1800,
            "scientific_key": digest({"method": TEMPLATE, "evidence_revision": SOURCE_REVISION}),
            "native_sha256": inputs,
            "provenance": {"revision": config["revision"], "source_manifest": digest(config["source_hashes"]),
                           "environment": digest(config["environment"]), "template": TEMPLATE}}


def validate_spec(spec):
    prov = spec.get("provenance")
    native = spec.get("native_sha256")
    require(isinstance(prov, dict) and set(prov) == {"revision", "source_manifest", "environment", "template"},
            "invalid replay provenance")
    require(isinstance(native, dict) and set(native) == set(NATIVE.values()), "missing native replay inputs")
    for value, size in [(prov["revision"], 40), (prov["source_manifest"], 64), (prov["environment"], 64),
                        *[(v, 64) for v in native.values()]]:
        require(isinstance(value, str) and len(value) == size and set(value) <= set("0123456789abcdef"),
                "bad replay identity")
    expected = make_spec({"revision": prov["revision"], "source_hashes": native, "environment": {}})
    expected["provenance"] = prov
    require(prov["template"] == TEMPLATE and spec == expected, "unreviewed replay specification")
    return spec


def checked_output(side, group, raw):
    require(hashlib.sha256(raw.encode("ascii")).hexdigest() == ARCHIVE_HASHES[side][group],
            f"{side} {group} output differs from published evidence: {raw[:4096]}")
    rows = list(csv.DictReader(io.StringIO(raw)))
    totals = [(int(r["digits"]), int(r["bags"]), int(r["hits"])) for r in rows]
    if group == "control":
        require(totals == [(1,5,1),(3,35,2),(5,126,1),(7,330,3),(9,715,6),(23,1,10)],
                "nonzero original-predicate controls")
    else:
        require(totals == [(length, comb(length+3, 3), 0) for length in range(GROUPS[group], group+1, 2)],
                "length, inventory or hit count mismatch")
    return totals


def execute(side, group, tick):
    # The two fixed native tools have no children and inherit the worker's process group.
    binary = Path(__file__).with_name(NATIVE[side])
    argv = [str(binary), "control"] if group == "control" else [str(binary), str(GROUPS[group]), str(group)]
    tick()
    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as child:
        try:
            while True:
                try:
                    raw, _ = child.communicate(timeout=0.5)
                    break
                except subprocess.TimeoutExpired:
                    tick()
            require(child.returncode == 0, f"{side} {group} failed: {raw[:4096]!r}")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()
    tick()
    result = raw.decode("ascii")
    checked_output(side, group, result)
    return result


def run_group(side, group, tick):
    row = {"last": group, "source": SOURCE_REVISION, "binary_sha256": file_hash(Path(__file__).with_name(NATIVE[side]))}
    if group == min(GROUPS):
        row["positive_control_csv"] = execute(side, "control", tick)
    row["csv"] = execute(side, group, tick)
    return row


def forward(group, tick):
    return run_group("front", group, tick)


def check_pair(group, row, back):
    expected = {"last", "source", "binary_sha256", "csv"}
    if group == min(GROUPS):
        expected.add("positive_control_csv")
    require(set(row) == expected and row["last"] == group and row["source"] == SOURCE_REVISION,
            "producer row identity")
    require(row["binary_sha256"] == file_hash(Path(__file__).with_name(NATIVE["front"])), "producer tool identity")
    require(set(back) == expected and back["last"] == group and back["source"] == SOURCE_REVISION,
            "quotient row identity")
    require(back["binary_sha256"] == file_hash(Path(__file__).with_name(NATIVE["back"])), "quotient tool identity")
    require(checked_output("front", group, row["csv"]) == checked_output("back", group, back["csv"]),
            "independent search counts disagree")
    if group == min(GROUPS):
        require(checked_output("front", "control", row["positive_control_csv"]) ==
                checked_output("back", "control", back["positive_control_csv"]), "independent control counts disagree")
        hits = sum(original(int("".join("3" if i in sites else "1" for i in range(23))))["qualifies"]
                   for sites in combinations(range(23), 2))
        require(hits == 10 and not original(333)["qualifies"], "literal full-divisor positive and negative controls")


def verify_groups(cases, certificate_hash, provenance, checkpoint, tick):
    identity = {"certificate_sha256": certificate_hash, "provenance": provenance}
    done = []
    if checkpoint is not None and checkpoint.exists():
        saved = unseal(read(checkpoint))
        require(set(saved) == {"identity", "rows"} and saved["identity"] == identity,
                "quotient checkpoint belongs to a different certificate or source")
        done = saved["rows"]
        require(isinstance(done, list) and len(done) <= len(cases), "invalid quotient checkpoint length")
    for index, (group, front) in enumerate(cases):
        tick()
        restored = index < len(done)
        back = done[index] if restored else run_group("back", group, tick)
        check_pair(group, front, back)
        if not restored:
            done.append(back)
            if checkpoint is not None:
                atomic(checkpoint, envelope({"identity": identity, "rows": done}))
    return done
