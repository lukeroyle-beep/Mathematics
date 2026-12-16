"""Validate research requests as data. No network, runtime writes or execution.

Acknowledgement checks establish consistency with a separately obtained native
observation. They cannot authenticate observations supplied by the caller.
"""
import argparse
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

REPOSITORY = "lukeroyle-beep/Mathematics"
PROJECTS = {"mathematics", "pancreatic_cancer"}
ACTIONS = {"adopt_plan", "review_priority", "investigate_blocker",
           "pause_research", "resume_research", "cancel_request"}
FOCUS = {
    "mathematics": {"full_conjecture", "three_nine", "five_seven", "mixed_digits",
                    "independent_verification", "operational_review"},
    "pancreatic_cancer": {"drug_combinations", "independent_verification", "operational_review"},
}
STATUSES = {"received", "accepted", "applied", "rejected", "expired", "cancelled",
            "needs_reconciliation"}
IDENT = re.compile(r"[a-z][a-z0-9-]{7,79}\Z")
SHA = re.compile(r"[0-9a-f]{64}\Z")
REVISION = re.compile(r"[0-9a-f]{40}\Z")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
MAX_BYTES = 65536
MAX_LIFETIME = dt.timedelta(days=7)
CLOCK_SKEW = dt.timedelta(seconds=120)


class InvalidRequest(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidRequest(message)


def fields(value, keys):
    require(type(value) is dict and set(value) == set(keys), "unexpected or missing fields")


def matches(value, pattern):
    return type(value) is str and pattern.fullmatch(value) is not None


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read_json(path):
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    require(len(data) <= MAX_BYTES, "input exceeds byte limit")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(InvalidRequest("nonfinite JSON number")))


def instant(value):
    require(type(value) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value),
            "timestamp must be whole seconds in UTC (GMT), ending Z")
    try:
        return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise InvalidRequest("invalid calendar timestamp") from exc


def clock(now):
    now = now or dt.datetime.now(dt.timezone.utc)
    require(isinstance(now, dt.datetime) and now.utcoffset() is not None, "aware current time required")
    return now.astimezone(dt.timezone.utc)


def document(value):
    fields(value, {"repository", "commit", "path", "sha256"})
    require(value["repository"] == REPOSITORY, "document is outside designated repository")
    require(matches(value["commit"], REVISION) and matches(value["sha256"], SHA), "invalid document identity")
    path = value["path"]
    require(type(path) is str and len(path) <= 240, "invalid document path")
    require(re.fullmatch(r"research/a398769/(programme|reviews|research-controls)/[A-Za-z0-9_./-]+\.(md|json)", path)
            and all(part not in ("", ".", "..") and not part.startswith(".") for part in path.split("/")),
            "document path is outside the data allowlist")


def validate_request(envelope, now=None, *, allow_expired=False):
    fields(envelope, {"request", "sha256"})
    request = envelope["request"]
    fields(request, {"schema_version", "id", "project", "action", "created_at", "expires_at", "expected", "parameters"})
    require(type(request["schema_version"]) is int and request["schema_version"] == 1, "unsupported version")
    require(matches(request["id"], IDENT), "invalid request id")
    require(type(request["project"]) is str and request["project"] in PROJECTS, "unsupported project")
    require(type(request["action"]) is str and request["action"] in ACTIONS, "unsupported action")
    created, expires, current = instant(request["created_at"]), instant(request["expires_at"]), clock(now)
    require(dt.timedelta(0) < expires - created <= MAX_LIFETIME, "invalid request lifetime")
    require(created <= current + CLOCK_SKEW, "request is from the future")
    require(allow_expired or current < expires, "request expired")
    expected = request["expected"]
    fields(expected, {"source_revision", "state_sha256"})
    require(matches(expected["source_revision"], REVISION), "invalid expected source")
    require(expected["state_sha256"] is None or matches(expected["state_sha256"], SHA), "invalid expected state")
    params, action = request["parameters"], request["action"]
    if action in {"adopt_plan", "investigate_blocker"}:
        fields(params, {"document"})
        document(params["document"])
    elif action == "review_priority":
        fields(params, {"focus", "priority"})
        require(type(params["focus"]) is str and params["focus"] in FOCUS[request["project"]], "invalid focus")
        require(params["priority"] in ("next_available", "normal"), "invalid review priority")
    elif action == "pause_research":
        fields(params, set())
    elif action == "resume_research":
        fields(params, {"pause_request_id"})
        require(matches(params["pause_request_id"], IDENT), "resume needs the prior pause request")
        require(params["pause_request_id"] != request["id"], "resume cannot refer to itself")
        require(expected["state_sha256"] is not None, "resume requires a fresh observed state digest")
    else:
        fields(params, {"target_request_id"})
        require(matches(params["target_request_id"], IDENT) and params["target_request_id"] != request["id"],
                "invalid cancellation target")
    require(matches(envelope["sha256"], SHA) and envelope["sha256"] == digest(request), "request digest mismatch")
    require(len(canonical(envelope)) <= MAX_BYTES, "request exceeds byte limit")
    return request


def validate_batch(envelopes, seen=None, now=None):
    """Return novel requests; exact repeats are harmless, altered IDs fail closed.

    The caller must retain `seen` durably and supply a complete bounded listing.
    Validation does not write an intake ledger or acknowledge delivery.
    """
    require(type(envelopes) is list and len(envelopes) <= 100, "batch must contain at most 100 requests")
    seen = {} if seen is None else seen
    require(type(seen) is dict and all(matches(k, IDENT) and matches(v, SHA) for k, v in seen.items()), "invalid seen ledger")
    identities, novel = dict(seen), []
    for envelope in envelopes:
        request = validate_request(envelope, now, allow_expired=True)
        ident, checksum = request["id"], envelope["sha256"]
        if ident in identities:
            require(identities[ident] == checksum, "request id changed after publication")
        else:
            validate_request(envelope, now)
            identities[ident] = checksum
            novel.append(envelope)
    return novel


def validate_state(value):
    fields(value, {"project", "source_revision", "operator_paused", "integrity_hold", "failed_verification",
                   "ownership_unresolved", "stop_generation", "pause_request_id"})
    require(type(value["project"]) is str and value["project"] in PROJECTS
            and matches(value["source_revision"], REVISION), "invalid observed state identity")
    require(all(type(value[k]) is bool for k in ("operator_paused", "integrity_hold", "failed_verification", "ownership_unresolved")),
            "state guard values must be booleans")
    require(type(value["stop_generation"]) is int and value["stop_generation"] >= 0, "invalid stop generation")
    require(value["pause_request_id"] is None or matches(value["pause_request_id"], IDENT), "invalid observed pause identity")


def validate_ack(ack, envelope, observed_native, now=None):
    """Match an acknowledgement to INDEPENDENTLY OBTAINED native evidence.

    Do not construct observed_native from the acknowledgement. This function
    verifies structure and consistency, not authenticity or actual execution.
    """
    request = validate_request(envelope, now, allow_expired=True)
    fields(ack, {"schema_version", "request_id", "request_sha256", "project", "status", "recorded_at", "native",
                 "before_state_sha256", "after_state_sha256"})
    require(type(ack["schema_version"]) is int and ack["schema_version"] == 1, "unsupported acknowledgement version")
    require(ack["request_id"] == request["id"] and ack["request_sha256"] == envelope["sha256"] and ack["project"] == request["project"],
            "acknowledgement belongs to another request")
    require(type(ack["status"]) is str and ack["status"] in STATUSES, "unsupported acknowledgement status")
    fields(ack["native"], {"cycle_id", "thread_id", "turn_id"})
    require(type(ack["native"]["cycle_id"]) is str and re.fullmatch(r"controller-[0-9a-f]{32}", ack["native"]["cycle_id"]), "invalid native cycle")
    require(all(matches(ack["native"][k], UUID) for k in ("thread_id", "turn_id")), "invalid native turn identity")
    fields(observed_native, {"native", "observed_at", "request_sha256", "status", "before", "after"})
    require(observed_native["native"] == ack["native"] and observed_native["request_sha256"] == envelope["sha256"]
            and observed_native["status"] == ack["status"], "acknowledgement differs from native observation")
    recorded, observed, current = instant(ack["recorded_at"]), instant(observed_native["observed_at"]), clock(now)
    require(instant(request["created_at"]) <= recorded <= observed <= current + CLOCK_SKEW, "invalid acknowledgement chronology")
    before, after = observed_native["before"], observed_native["after"]
    for state in (before, after):
        validate_state(state)
        require(state["project"] == request["project"], "native state belongs to another project")
    require(ack["before_state_sha256"] == digest(before) and ack["after_state_sha256"] == digest(after), "state receipt mismatch")
    if ack["status"] == "applied":
        require(recorded < instant(request["expires_at"]), "expired request cannot be applied")
        require(before["source_revision"] == request["expected"]["source_revision"], "source changed before application")
        expected_state = request["expected"]["state_sha256"]
        require(expected_state is None or expected_state == digest(before), "state changed before application")
        if request["action"] == "resume_research":
            require(after["source_revision"] == before["source_revision"], "resume cannot change executable source")
            require(before["operator_paused"] and not after["operator_paused"], "resume lacks a paused-to-resumed observation")
            require(before["pause_request_id"] == request["parameters"]["pause_request_id"], "a different pause superseded the request")
            require(before["stop_generation"] == after["stop_generation"], "stop generation changed")
            require(not any(state[k] for state in (before, after) for k in ("integrity_hold", "failed_verification", "ownership_unresolved")),
                    "resume must not override a protected hold")
        elif request["action"] == "pause_research":
            require(after["operator_paused"] and after["pause_request_id"] == request["id"], "pause lacks a matching native observation")
            require(after["source_revision"] == before["source_revision"] and after["stop_generation"] >= before["stop_generation"],
                    "pause changed source or reversed stop history")
            require(all(not before[k] or after[k] for k in ("integrity_hold", "failed_verification", "ownership_unresolved")),
                    "pause must preserve protected holds")
    elif ack["status"] == "expired":
        require(recorded >= instant(request["expires_at"]), "request was not expired")
    return {"request_id": request["id"], "status": ack["status"], "matches_supplied_observation": True,
            "authenticity_established_by_validator": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="local request JSON files; validation only")
    parser.add_argument("--seen", help="previously retained id-to-digest map")
    parser.add_argument("--now", help="explicit UTC timestamp for reproducible validation")
    args = parser.parse_args()
    novel = validate_batch([read_json(p) for p in args.files], read_json(args.seen) if args.seen else None,
                           instant(args.now) if args.now else None)
    print(json.dumps({"valid": True, "novel_request_ids": [e["request"]["id"] for e in novel],
                      "runtime_actions_executed": 0, "mac_delivery_confirmed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
