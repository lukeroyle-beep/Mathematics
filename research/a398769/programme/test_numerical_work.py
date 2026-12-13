"""Scheduled admission, return and interruption tests using isolated ledgers."""
import pytest

from common import Discrepancy, atomic, digest, envelope, read, require
import mixed_intervals as mixed
import numerical_work
import runner
import supervisor as s
from test_supervisor import runtime, begin, defer_publication
from test_feedback import live, review, resolve, claim


@pytest.fixture
def enabled(live):
    config = read(live / "config.json")
    atomic(live / "config.json", dict(config, numerical_pipeline=1))
    db = runner.connect(live)
    with db:
        db.execute("update jobs set state='verified' where id='seed'")
    db.close()
    return live


def intake(root, t):
    cycle = begin(root, now=t)["cycle_id"]
    response = s.feedback_action(root, cycle, "inbox", now=t+1)
    event, = response["events"]
    claim(root, cycle, event["id"], now=t+2)
    return cycle, event, response["numerical"]


def receipt(root, cycle, decision, t):
    key = cycle + ":fixture"
    s.reserve_review(root, cycle, key, "fixture", now=t+3)
    s.finish_review(root, cycle, key, "completed", now=t+4)
    return dict(review(root, decision), review_event=key)


def assign(root, t):
    cycle, event, offer = intake(root, t)
    draft = offer["draft"]
    require(draft["event"] == event["id"] and offer["state"] == "ready", "wrong proposal")
    checked = receipt(root, cycle, draft, t)
    assigned = resolve(root, cycle, draft, checked, now=t+5)
    require(assigned["successor"] == draft["specification"]["id"], "assignment missing")
    require(resolve(root, cycle, draft, checked, now=t+6)["unchanged"], "duplicate insertion")
    reread = s.feedback_action(root, cycle, "inbox", now=t+7)
    require(not reread["events"] and reread["numerical"]["state"] == "in_flight", "duplicate proposal")
    s.finish(root, cycle, "Fixture assignment complete", now=t+8)
    defer_publication(root, cycle, now=t+9)
    return assigned["successor"]


def return_result(root, job, survives=False):
    spec = read(root / "specs" / (job + ".json"))
    provenance = {**spec["provenance"], "specification": digest(spec)}
    del provenance["template"]
    length, = spec["parameters"]["values"]
    removed = 7 if spec["type"] == mixed.DEPENDENCE else 1
    row = {"length": length, "divisor_removed": removed, "exhaustive": not survives,
           "prefixes": 4096, "low_masks": 2**(24 if length == 155 else 26),
           "composition_size": ("107801604682176811844064421003985237000" if length == 155
                                else "2972767729433245774204223922769186567200"),
           "survivors": [{"literal_hit": False}] if survives else [],
           "outcome": ("interval_survives" if survives else "calibration" if length == 155 else
                       "composition_excluded" if removed == 1 else "independent_of_seven")}
    producer = envelope({"complete": True, "spec": digest(spec), "rows": [row], "provenance": provenance})
    verifier = envelope({"verified": True, "cases": 1, "theorem_promotion": False,
                         "provenance": provenance, "certificate_sha256": producer["sha256"]})
    db = runner.connect(root)
    with db:
        for ident, data in ((job, producer), (job+"-verify", verifier)):
            atomic(root / "results" / (ident + ".json"), data)
            db.execute("update jobs set state='verified',result_hash=? where id=?", (digest(data), ident))
    db.close()


@pytest.mark.parametrize("survives", [True, False])
def test_live_paths_reconsider_only_useful_work(enabled, survives):
    first = assign(enabled, 1000)
    require(first == mixed.job_id(155), "wrong initial assignment")
    return_result(enabled, first)
    second = assign(enabled, 2000)
    require(second == mixed.job_id(157), "lost calibration")
    return_result(enabled, second, survives)
    if not survives:
        third = assign(enabled, 3000)
        require(third == mixed.job_id(157, omit_seven=True), "wrong dependency")
        return_result(enabled, third)
    cycle, event, offer = intake(enabled, 4000)
    require(offer["state"] == "develop" and "draft" not in offer, "unjustified further scan")
    prior = s.status(enabled)["feedback"]["decisions"][0]["decision"]
    decision = dict(prior, id="fresh-design", action="defer", specification=None, event=event["id"])
    check = receipt(enabled, cycle, decision, 4000)
    with pytest.raises(Discrepancy, match="numerical blocker"):
        resolve(enabled, cycle, decision, check, now=4005)
    design = {key: "A distinct proposed test for " + key for key in numerical_work.DESIGN_FIELDS}
    decision["numerical_blocker"] = design
    check["decision_sha256"] = digest(decision)
    resolve(enabled, cycle, decision, check, now=4006)
    s.finish(enabled, cycle, "Specific development blocker", "deferred", now=4007)
    defer_publication(enabled, cycle, now=4008)
    nxt, event, offer = intake(enabled, 8000)
    require(offer["previous"] == design and event["kind"] == "reconsideration", "lost development plan")
    assignments = s.status(enabled)["feedback"]["assignments"]
    require([a["generation"] for a in assignments] == ([1, 2] if survives else [1, 2, 3]), "generation lineage")


def test_unreviewed_proof_only_or_out_of_order_admission_refused(enabled):
    cycle, event, offer = intake(enabled, 1000)
    value = offer["draft"]
    with pytest.raises(Discrepancy, match="completed independent"):
        resolve(enabled, cycle, value, now=1003)
    checked = receipt(enabled, cycle, value, 1000)
    for attempt in (dict(value, action="reason", finding="note", specification=None),
                    dict(value, action="defer", specification=None),
                    dict(value, specification=mixed.make_spec(157, read(enabled / "config.json")))):
        with pytest.raises(Discrepancy, match="ready experiment|numerical blocker|eligible experiment"):
            resolve(enabled, cycle, attempt, dict(checked, decision_sha256=digest(attempt)), now=1005)
    require(not s.status(enabled)["feedback"]["assignments"], "invalid admission")
    db = runner.connect(enabled)
    runner.set_control(db, paused=1, stop=1, pause_kind="operator")
    db.close()
    with pytest.raises(Discrepancy, match="worker held"):
        resolve(enabled, cycle, value, checked, now=1006)
    require(s.status(enabled)["worker_paused"], "stop released")


def test_tampered_parent_rejected_at_admission(enabled):
    job = assign(enabled, 1000)
    return_result(enabled, job)
    cycle, event, offer = intake(enabled, 2000)
    draft = offer["draft"]
    checked = receipt(enabled, cycle, draft, 2000)
    atomic(enabled / "results" / (job + ".json"), envelope({"tampered": True}))
    with pytest.raises(Discrepancy, match="hash drift"):
        resolve(enabled, cycle, draft, checked, now=2005)
    require(len(s.status(enabled)["feedback"]["assignments"]) == 1, "drift allowed assignment")
