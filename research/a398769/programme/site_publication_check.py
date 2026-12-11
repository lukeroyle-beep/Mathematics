"""Compare independently collected expected and authenticated live Site receipts.

This checker does not fetch, deploy, refresh timestamps, or infer evidence.
Exit 0 is only a match of the supplied observations; see SITE_PUBLICATION_CHECK.md.
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

STRANDS = {"analytical", "wider", "alternative", "computational", "verification"}


def instant(value):
    if not isinstance(value, str):
        raise ValueError("missing timestamp")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("timestamp requires a timezone")
    return t


def check(expected, live):
    failures = []
    for key in ("projectId", "deploymentId", "sourceCommit"):
        if not expected.get(key) or expected[key] != live.get(key):
            failures.append("native release mismatch: " + key)
    if type(expected.get("version")) is not int or expected["version"] < 1 or expected["version"] != live.get("version"):
        failures.append("native release mismatch: version")
    if live.get("deploymentStatus") != "succeeded":
        failures.append("native deployment is not successful")
    for key in ("ownerOnly", "mcpReadOnly", "authenticatedRenderedReadback"):
        if live.get(key) is not True:
            failures.append("not verified: " + key)
    for key in ("completedRun", "verifiedReview"):
        if key not in expected or key not in live or expected[key] != live[key]:
            failures.append("live MCP mismatch: " + key)
    if expected.get("completedRun") is None:
        failures.append("no canonical completed run")
    count = expected.get("milestoneCount")
    if type(count) is not int or not 0 <= count <= 5 or count != live.get("milestoneCount"):
        failures.append("verified milestone count mismatch")

    try:
        at = instant(live.get("checkedAt"))
        if at < instant(expected.get("scheduledReview")):
            failures.append("readback predates scheduled review")
        finished = instant(expected.get("completedRun", {}).get("completedAt"))
        if not instant(expected.get("scheduledReview")) <= finished <= at:
            failures.append("completed run is not from the current scheduled review")
        allocation = expected.get("plan")
        active = bool(allocation and instant(allocation["startsAt"]) <= at < instant(allocation["endsAt"]))
        presented = live.get("plan")
        if not active:
            if presented is not None:
                failures.append("expired or absent allocation shown as current")
        else:
            total = allocation["total"]
            slots = allocation["slots"]
            if (type(total) is not int or total < 1 or set(slots) != STRANDS
                    or any(type(v) is not int or v < 0 for v in slots.values()) or sum(slots.values()) != total):
                raise ValueError("invalid expected slot allocation")
            rounded = {k: (200*v + total)//(2*total) for k, v in slots.items()}
            if presented != {"label": "Planned review slots", "cards": rounded,
                             "summary": rounded, "endsAt": allocation["endsAt"]}:
                failures.append("cards and summary do not match the dated slot allocation")
    except (AttributeError, KeyError, OverflowError, TypeError, ValueError):
        failures.append("invalid timestamps or plan receipt")

    want, seen = expected.get("strands"), live.get("strands")
    if not isinstance(want, dict) or not isinstance(seen, dict) or set(want) != STRANDS or set(seen) != STRANDS:
        failures.append("all five strand receipts are required")
    else:
        for strand in sorted(STRANDS):
            a, b = want[strand], seen[strand]
            if not isinstance(a, dict) or set(a) != {"advance", "date", "evidence"}:
                failures.append("invalid canonical strand: " + strand)
            elif a != {"advance": None, "date": None, "evidence": None} and (
                    not a["advance"] or not a["date"] or not isinstance(a["evidence"], str)
                    or not a["evidence"].startswith("https://")):
                failures.append("unbound canonical strand: " + strand)
            elif a != b:
                failures.append("rendered verified finding does not match: " + strand)
    return failures


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected", type=Path, required=True)
    p.add_argument("--live", type=Path, required=True)
    a = p.parse_args()
    try:
        expected = json.loads(a.expected.read_text())
        live = json.loads(a.live.read_text())
        if not isinstance(expected, dict) or not isinstance(live, dict):
            raise ValueError("expected JSON objects")
        failures = check(expected, live)
    except (ValueError, OSError) as exc:
        failures = ["cannot read acceptance receipts: " + str(exc)]
    print(json.dumps({"passed": not failures, "failures": failures}, sort_keys=True))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
