"""One native migration for the closed generation-78 reviewer arithmetic error.

Never changes a claim or a rejected proposal. The private ledger fingerprint
limits this path to the single reviewed case, including both original replies,
the two tests, the charge and the prior scheduled admission.
"""
import json
from pathlib import Path

from common import digest, encoded, file_hash, read, require
import mixed_probe as probe
import probe_design as design

PIN = "d71c3b8c4db0fb11965dc88aaa77162d0d47b03b1718c90f626f0ccd317a76ab"


def _evidence(db, prior, event):
    def records(sql, *args):
        return [dict(row) for row in db.execute(sql, args)]

    rows = records("""select w.*,r.started,r.ended,c.charged_seconds,t.started worker_start,
            t.ended worker_end,e.payload,e.created,a.generation,a.decision,j.spec_hash,
            j.result_hash,v.result_hash verifier,d.payload admission,d.review_sha256,d.cycle origin
        from result_wakes w
        join controller_runs r on r.id=w.cycle and r.trigger='result' and r.state='attention_required'
        join feedback_events e on e.id=w.event and e.source_key=w.job and e.kind='verified_result'
            and e.state='claimed' and e.resolved_by is null
        join coordination c on c.id=w.reservation and c.outcome='result:held'
            and c.started=r.started and c.ended=r.ended and c.charged_seconds=c.ended-c.started
        join result_preflights p on p.cycle=r.id and p.event=e.id and p.owner_pid=w.owner_pid
            and p.reservation=w.reservation and p.state='claimed'
        join attempts t on t.id=w.attempt and t.job=w.job and t.outcome='closed'
            and t.ended<=e.created and e.created<=r.started
        join feedback_assignments a on a.job=w.job and a.generation=78
        join jobs j on j.id=w.job and j.state='verified' and j.role='compute'
        join jobs v on v.dependency=j.id and v.role='verify' and v.state='verified' and v.spec_hash=j.spec_hash
        join feedback_decisions d on d.id=a.decision
        join controller_runs s on s.id=d.cycle and s.trigger='scheduled' and s.state='completed'
            and d.created<=s.ended and s.ended<=t.started
        where w.event=? and w.cycle=? and w.state='held' and w.model_group is null
        and not exists(select 1 from attempts other where other.job=w.job and other.id!=w.attempt)
        and not exists(select 1 from feedback_decisions where event=w.event)
        and not exists(select 1 from result_preflights other where other.event=e.id and other.cycle!=w.cycle)""",
        event, prior)
    require(len(rows)==1, "expected only the single closed generation-78 refusal")
    row = rows[0]
    calls = records("select * from model_invocations where instr(event,?)=1 order by reserved", prior+":")
    log = records("select * from controller_events where cycle=? order by time,rowid", prior)
    links = records("select * from controller_reviews where cycle=?", prior)
    dispatch = records("select * from events where kind='dispatch' and time between ? and ?",
                       row["worker_start"], row["worker_end"])
    approval = records("""select mi.* from controller_reviews cr join model_invocations mi using(event)
        where cr.cycle=? and mi.state='completed' and mi.role='review' and mi.ended<=? order by mi.event""",
        row["origin"], row["worker_start"])
    fingerprint = digest(dict(row=row, calls=calls, events=log, reviews=links,
                              dispatch=dispatch, approval=approval))
    return row, calls, fingerprint


def _replay(root, db, prior, event, row, calls):
    import result_wake as wake
    source, history, parent = design.context(root, db, row["job"])
    old = json.loads(row["admission"])
    spec = old["specification"]
    config = read(root/"config.json")
    revision = parent["source_revision"]
    directory = root/"snapshots"/revision
    hashes = {p.name:file_hash(p) for p in directory.iterdir() if p.is_file()}
    original = dict(config, source_hashes=hashes, revision=revision)
    require(revision in (config["revision"], config.get("predecessor_revision"))
            and spec==probe.make_spec(source["program"],original)
            and digest(spec)==parent["specification_sha256"]==row["spec_hash"]
            and old["source_revision"]==revision and old["id"]==row["decision"]
            and json.loads(row["payload"])==dict(parent, generation=78, parent_decision=old["id"])
            and parent["certificate_sha256"]==row["result_hash"]
            and parent["verification_sha256"]==row["verifier"], "held return source drift")

    detail = json.loads(row["detail"])
    author, critic = detail["design"], detail["reviewer"]
    answer, vote = author["reply"], critic["reply"]
    require(detail["parent"]==parent and detail["failure"]=="Discrepancy"
            and detail["diagnostic"]=="claimed divisor or physical positions differ from tested program"
            and detail["started"]==row["started"] and detail["worker_ended"]==row["worker_end"]
            and detail["dispatcher_pid"]==row["owner_pid"]
            and 0<row["charged_seconds"]<=wake.RESERVATION
            and [x["event"] for x in calls]==[prior+":design", prior+":review"]
            and row["started"]<=calls[0]["reserved"]<=calls[0]["ended"]<=detail["tests_started"]
            <=detail["tests_ended"]<=calls[1]["reserved"]<=calls[1]["ended"]<=row["ended"]
            and author["session"] and critic["session"] and author["session"]!=critic["session"],
            "held call sequence changed")
    decision = design.decision(answer, history, event, original)
    checks = [dict(optimized=mode,checks=design.controls(decision["specification"])) for mode in (False,True)]
    require(encoded(detail["tests"])==encoded(checks), "held dual-mode controls changed")
    wake.validate_run(db,prior,author,"design",design.request_input(source,history,parent),digest(design.DESIGN))
    prompt = wake.BALLOT_GUIDE + wake.review_input(decision,source,checks,answer,parent,history)
    wake.validate_run(db,prior,critic,"review",prompt,digest(wake.ballot(decision)))
    _verify_disagreement(decision, answer, vote)
    return parent, history, answer["program"], [author["session"], critic["session"]], digest(decision)


def _verify_disagreement(decision, answer, vote):
    # The divisor keeps seven. The critic's 567 cannot become an approval.
    case = answer["program"]
    actual = design.intent.reading(case)
    require(case==dict(head=4,outer=37,positions=[8,9],seven=False,threes=4)
            and actual==dict(removed_factor=81,units_places=[144,143])
            and answer["reading"]==actual and vote["accepted"] is False
            and vote["objection"]=="hold" and vote["decision_sha256"]==digest(decision)
            and vote["reading"]==dict(actual,removed_factor=567),
            "not the reviewed factor disagreement")


def audit(root, db, cycle, prior, event, proposal):
    """Read only, before release and again inside admission of the new decision."""
    row, calls, fingerprint = _evidence(db, prior, event)
    require(fingerprint==PIN, "generation-78 evidence changed")
    owner = db.execute("""select n.native_thread_id,n.native_turn_id from controller_runs n
        join feedback_events e on e.owner=n.id and e.id=?
        where n.id=? and n.trigger='commissioning' and n.state='running' and n.ended is null
        and n.started>=?""", (event,cycle,row["ended"])).fetchone()
    require(owner and owner["native_thread_id"] and owner["native_turn_id"],
            "native commissioning must own the unrepeated return")
    parent, history, refused, sessions, rejected = _replay(Path(root),db,prior,event,row,calls)
    replacement = design.validate_proposal(proposal,history)
    require(replacement is not None and proposal["contrast"]!="partition"
            and design.new_comparison(replacement, refused)
            and owner["native_turn_id"] not in sessions, "require a new independent comparison")
    for state, raw in db.execute("select state,detail from result_wakes"):
        detail = json.loads(raw)
        for record in (detail if state=="held" else {}, detail.get("declined",{})):
            previous = record.get("design",{}).get("reply",{}).get("program")
            if previous:
                require(probe.key(replacement)!=probe.key(previous), "prior vetoed worker key")
    return dict(parent=parent, prior_sessions=sessions, native_turn_id=owner["native_turn_id"],
                native_thread_id=owner["native_thread_id"], proposal_sha256=digest(proposal),
                evidence_sha256=PIN, held_decision_sha256=rejected, attempt=row["attempt"])
