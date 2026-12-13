"""Offer reviewed numerical work to the native controller. Never launch a job here."""
import json
from pathlib import Path

from common import digest, read, require, unseal
import mixed_intervals as mixed
import mixed_probe

DESIGN_FIELDS = ("candidate", "domain", "predictions", "controls", "verifier", "stop_rule",
                 "blocker", "next_step")
LIVE_STATES = ("queued", "running", "incomplete", "completed-unverified")


def outstanding(db):
    return [r["id"] for r in db.execute("select id, state from jobs where role='compute' order by rowid")
            if r["state"] in LIVE_STATES]


def hold(db):
    failed = db.execute("""
        select j.id, j.state from feedback_assignments a join jobs j on j.spec_id=a.job
        where j.state in ('failed','blocked') order by j.rowid limit 1""").fetchone()
    if failed:
        return {"state": "hold", "kind": failed["state"], "job": failed["id"]}
    control = dict(db.execute("select key, value from control"))
    if control.get("paused") == "1" or control.get("stop") == "1":
        return {"state": "hold", "kind": control.get("pause_kind") or "stop"}
    return None


def last_design(db):
    for row in db.execute("select payload from feedback_decisions order by created desc, rowid desc"):
        value = json.loads(row["payload"])
        if value["action"] == "assign":
            return None
        if "numerical_blocker" in value:
            return value["numerical_blocker"]
    return None


def verified_interval(root, db, job):
    from feedback import result_payload
    evidence = result_payload(root, db, job)
    spec = mixed.validate_spec(read(Path(root) / "specs" / (job + ".json")))
    result = unseal(read(Path(root) / "results" / (job + ".json")))
    receipt = unseal(read(Path(root) / "results" / (job + "-verify.json")))
    provenance = dict(spec["provenance"], specification=digest(spec))
    del provenance["template"]
    require(len(result["rows"]) == 1 and receipt["cases"] == 1 and result["provenance"] == provenance and
            receipt["theorem_promotion"] is False and spec["id"] == job, "incomplete interval certificate")
    return evidence, result["rows"][0]


def calibrated(root, db):
    evidence, row = verified_interval(root, db, mixed.job_id(155))
    require(row["length"] == 155 and row["outcome"] == "calibration" and row["exhaustive"] is True
            and row["divisor_removed"] == 1
            and row["low_masks"] == 16777216 and row["prefixes"] == 4096
            and row["composition_size"] == "107801604682176811844064421003985237000"
            and not any(s["literal_hit"] for s in row["survivors"]), "calibration mismatch")
    return evidence


def plan(root, db, config):
    """A proposal is never a queued task. Recompute inside the admission transaction."""
    held = hold(db)
    if held:
        return held
    jobs = outstanding(db)
    if jobs:
        return {"state": "in_flight", "jobs": jobs}
    for length in mixed.LENGTHS:
        job = mixed.job_id(length)
        prior = db.execute("select state from jobs where id=?", (job,)).fetchone()
        if prior is None:
            parent = calibrated(root, db) if length == 157 else None
            return {"state": "ready", "specification": mixed.make_spec(length, config), "parent": parent}
        if prior["state"] != "verified":
            return {"state": "hold", "job": job, "kind": prior["state"]}
    # Test a different implication at the SAME length only after an empty
    # full-divisor certificate. A single survivor retires this shortcut.
    target = mixed.job_id(157)
    parent, row = verified_interval(root, db, target)
    if row["outcome"] == "composition_excluded":
        require(row["exhaustive"] is True and row["length"] == 157 and row["divisor_removed"] == 1
                and row["survivors"] == [] and row["low_masks"] == 67108864 and row["prefixes"] == 4096,
                "incomplete 157 parent")
        control_spec = mixed.make_spec(157, config, omit_seven=True)
        previous = db.execute("select state from jobs where id=?", (control_spec["id"],)).fetchone()
        if not previous:
            return {"state": "ready", "specification": control_spec, "parent": parent}
        if previous["state"] != "verified":
            return {"state": "hold", "job": control_spec["id"], "kind": previous["state"]}
        if config.get("result_loop")==1:
            control, example=verified_interval(root,db,mixed_probe.PARENT)
            seed=mixed_probe.make_spec(mixed_probe.SEED,config)
            if not db.execute("select 1 from jobs where id=?",(seed["id"],)).fetchone():
                require(example["outcome"]=="interval_survives" and example["divisor_removed"]==7
                        and len(example["survivors"])==1 and tuple(example["survivors"][0][k]
                        for k in ("prefix","middle","low"))==mixed_probe.EXAMPLE,"wrong D/7 parent")
                return {"state":"ready","specification":seed,"parent":control}
    else:
        require(row["outcome"] == "interval_survives" and len(row["survivors"]) == 1,
                "unexpected 157 disposition")
    # Never auto-increment a bound. The next mathematical design belongs to Codex.
    return {"state": "develop", "required_fields": list(DESIGN_FIELDS), "previous": last_design(db)}


def draft(event, offer):
    spec = offer["specification"]
    revision = spec["provenance"]["revision"]
    folder = f"https://github.com/lukeroyle-beep/Mathematics/blob/{revision}/research/a398769/"
    parent = offer["parent"]
    if spec["type"]==mixed_probe.KIND:
        return {"id":"assign-"+spec["id"],"event":event,"action":"assign",
                "rationale":"The first relaxed interval failed digit membership. Count every interval and test the exact inventory to decide whether any actual word passes D/7.",
                "source_revision":revision,"specification":spec,"finding":None,"wait_for":[],
                "evidence":[{"label":"Full projection census and bounded successor rules","url":folder+"programme/RESULT_DRIVEN.md"}],
                "next_question":"With zero complete words, which sparse digit obstruction persists under a weaker divisor? With a surviving word, which constraint isolates the effect of seven after full digit membership?"}
    if spec["type"] == mixed.DEPENDENCE:
        rationale = ("The full-divisor interval test excluded the 157-digit composition. "
                     "Determine whether removing seven admits even one interval at this same split.")
        question = ("If seven was essential here, isolate the residue classes provided by seven. "
                    "Otherwise seek a three-adic obstruction with a forced suffix. Keep the full divisor for any witness.")
    elif parent is None:
        rationale = "Calibrate the interval method against the retained complete 155-digit result before using 157."
        question = "Use the verified calibration to decide whether to assign the 157-digit test."
    else:
        rationale = ("The independent 155-digit calibration passed. Test the first open composition. "
                     "Stop at one surviving interval. A surviving interval need not encode a word.")
        question = ("Retire the shortcut on a surviving interval. If empty, test whether the factor seven "
                    "is essential to the same twelve-place exclusion.")
    return {"id": "assign-" + spec["id"], "event": event, "action": "assign",
            "rationale": rationale, "source_revision": revision,
            "evidence": [{"label": "Exact projection and finite controls", "url": folder + "programme/NUMERICAL_WORK.md"},
                         {"label": "Retained calibration", "url": folder + "reviews/2026-12-11-adversarial/masks/low.csv"}],
            "specification": spec, "finding": None, "wait_for": [],
            "next_question": question}


def offer_for_inbox(root, db, cycle, events, now):
    from feedback import add, evidence_ancestor, pending
    offer = plan(root, db, read(Path(root) / "config.json"))
    if offer["state"] == "hold" and not events:
        # A stop may have arrived after the last healthy wait or assignment.
        decisions = [json.loads(r[0]) for r in db.execute(
            "select payload from feedback_decisions where cycle=? order by created,rowid", (cycle,))]
        if decisions and not any(d.get("numerical_blocker") for d in decisions):
            last = decisions[-1]
            origin = db.execute("select payload from feedback_events where id=?", (last["event"],)).fetchone()
            assigned = db.execute("select generation from feedback_assignments where decision=?", (last["id"],)).fetchone()
            extra = {"cycle": cycle, "previous_decision": last["id"],
                     "generation": assigned[0] if assigned else json.loads(origin[0]).get("generation", 0),
                     "next_question": "Diagnose the worker hold and preserve its controls."}
            add(db, "cycle_review", cycle + ":hold", extra, now)
            events[:] = pending(db)
    if offer["state"] == "ready":
        for event in events:
            if offer["parent"]:
                ancestor = evidence_ancestor(db, event)
                if ancestor["kind"] != "verified_result" or ancestor["source_key"] != offer["parent"]["job"]:
                    continue
            offer["draft"] = draft(event["id"], offer)
            break
        if events and "draft" not in offer and offer["parent"]:
            # Other returns can displace the quiet-cycle cursor. Restore the
            # verified lineage instead of attributing a successor to a different job.
            parent = db.execute("""
                select resolved_by, payload from feedback_events
                where kind='verified_result' and source_key=? and state='resolved'
                """, (offer["parent"]["job"],)).fetchone()
            require(parent, "missing verified predecessor disposition")
            extra = {"cycle": cycle, "previous_decision": parent["resolved_by"],
                     "generation": json.loads(parent["payload"])["generation"],
                     "next_question": offer["specification"]["question"]}
            ident = add(db, "cycle_review", cycle + ":numerical", extra, now)
            events[:] = pending(db)
            if any(e["id"] == ident for e in events):
                offer["draft"] = draft(ident, offer)
    return offer


def check_design(design):
    from supervisor import safe_text
    require(isinstance(design, dict) and set(design) == set(DESIGN_FIELDS), "incomplete numerical blocker")
    for field in DESIGN_FIELDS:
        safe_text(design[field], 800)
        require(len(design[field].strip()) >= 12, "missing numerical design detail")


def admission(root, db, config, cycle, value, review, ancestor, now):
    """An assignment needs fresh review, exact provenance and the correct input."""
    action = value["action"]
    if action == "wait":
        require(not hold(db), "cannot wait on held or failed work")
        return
    recorded = db.execute("""
        select mi.reserved, mi.ended from controller_reviews cr
        join model_invocations mi on mi.event=cr.event
        where cr.cycle=? and cr.event=? and mi.state='completed' and mi.role='review'
        """, (cycle, review.get("review_event"))).fetchone()
    require(recorded and recorded["ended"] is not None and recorded["reserved"] <= recorded["ended"] <= now
            and recorded["ended"] - recorded["reserved"] <= 1200,
            "completed independent review for this cycle required")
    trigger = db.execute("select trigger from controller_runs where id=?", (cycle,)).fetchone()[0]
    scheduled = trigger == "scheduled"
    offer = plan(root, db, config)
    if action == "assign":
        require(offer["state"] not in ("hold", "in_flight"), "worker held or already assigned")
        spec = value["specification"]
        result_owner=trigger=="result"
        if result_owner or spec["type"]==mixed_probe.KIND:
            require(config.get("result_loop")==1 and spec["type"]==mixed_probe.KIND,"wrong callback template")
            if result_owner:
                from result_wake import bind
                bind(root,db,cycle,value,review,ancestor,config)
            elif trigger in ("scheduled","commissioning") and offer["state"]=="develop":
                from result_wake import scheduled_bind, verify_repair
                if trigger=="commissioning":
                    verify_repair(db,cycle,value,review,ancestor,root=root)
                scheduled_bind(root,db,value,review,ancestor,config)
            else:
                require(offer.get("specification")==spec and spec["parameters"]["values"]==[mixed_probe.SEED],
                        "only the verified census is the initial projection")
        if offer["state"] == "ready" or spec["type"] in (mixed.KIND, mixed.DEPENDENCE):
            require(offer.get("specification") == spec, "assignment differs from eligible experiment")
        if offer.get("parent"):
            require(ancestor["kind"] == "verified_result" and ancestor["source_key"] == offer["parent"]["job"],
                    "assignment requires its exact verified parent")
        return
    if not scheduled or offer["state"] == "in_flight":
        return
    if offer["state"] == "ready":
        # Unrelated simultaneous returns may be resolved before admitting the ready method.
        source = offer["parent"]
        if source and ancestor["source_key"] != source["job"]:
            return
        require(action == "defer", "assign the ready experiment or record a reviewed admission blocker")
    check_design(value.get("numerical_blocker"))
    if offer["state"] == "develop":
        require(value["numerical_blocker"] != offer["previous"], "repeated idle design requires a new test or diagnosis")


def finish(db, cycle):
    if db.execute("select trigger from controller_runs where id=?", (cycle,)).fetchone()[0] != "scheduled":
        return
    held = hold(db)
    if outstanding(db) and not held:
        return
    decisions = [json.loads(r[0]) for r in db.execute("select payload from feedback_decisions where cycle=?", (cycle,))]
    require(any((d["action"] == "assign" and not held) or d.get("numerical_blocker") for d in decisions),
            "an idle scheduled cycle needs an independently reviewed numerical disposition")
