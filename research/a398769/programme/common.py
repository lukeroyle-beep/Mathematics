"""Small shared serialization and certificate boundary. No removable assertions."""
import hashlib
import json
import os
from pathlib import Path
import tempfile


class Discrepancy(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Discrepancy(message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".partial-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(encoded(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def envelope(payload):
    return {"payload": payload, "sha256": digest(payload)}


def unseal(value):
    require(set(value) == {"payload", "sha256"}, "invalid envelope")
    require(digest(value["payload"]) == value["sha256"], "certificate hash mismatch")
    return value["payload"]


def validate(spec):
    require(isinstance(spec, dict), "spec must be an object")
    if spec.get("type") == "mixed-projection":
        from mixed_probe import validate_spec
        return validate_spec(spec)
    if spec.get("type") in ("mixed-interval", "mixed-seven-dependence"):
        from mixed_intervals import validate_spec
        return validate_spec(spec)
    if spec.get("type") == "full-alphabet-replay":
        from replay47 import validate_spec
        return validate_spec(spec)
    if spec.get("type") in ("phase-map","prefix-compat"):
        from local_information import validate_spec
        return validate_spec(spec)
    if spec.get("type") == "increment":
        from campaign import validate_generated
        return validate_generated(spec)
    require(set(spec) == {"id", "type", "workstream", "obligation", "question", "parameters", "method", "verifier", "decision_rule", "limits"}, "unknown specification fields")
    require(isinstance(spec["id"], str) and spec["id"].isascii() and spec["id"].replace("-", "").isalnum(), "invalid id")
    domains = {"bound": (31, 1801), "overlap": (1, 9), "carry": (31, 1603), "suffix": (1, 9)}
    require(spec["type"] in domains, "unregistered job type")
    p = spec["parameters"]
    require(set(p) == {"values"}, "unknown parameters")
    xs = p["values"]
    lo, hi = domains[spec["type"]]
    require(isinstance(xs, list) and 1 <= len(xs) <= 300, "invalid finite domain")
    require(all(type(x) is int and lo <= x <= hi for x in xs), "parameter outside registered bounds")
    require(xs == sorted(set(xs)), "domain must be ordered and unique")
    if spec["type"] in ("bound", "carry"):
        require(all((x - 31) % 6 == 0 for x in xs), "not a=31+6u")
    if spec["type"] == "overlap":
        require(all(x % 2 for x in xs), "only declared odd lengths")
    require(spec["limits"] == {"seconds": 1800, "checkpoint_seconds": 60, "workers": 1}, "resource limits cannot be expanded by a spec")
    return spec


def original(n):
    """Original decimal predicate; full product, with nonzero guard."""
    if type(n) is not int or n <= 0:
        return {"qualifies": False, "counterexample": False}
    ds = [int(d) for d in str(n)]
    p = 1
    for d in ds:
        p *= d
    qualifies = bool(p and n % (p * sum(ds)) == 0)
    return {"qualifies": qualifies, "counterexample": bool(qualifies and n % 2 and 1 not in ds)}
