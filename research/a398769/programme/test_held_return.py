"""Isolated release handoff. No installed ledger, worker dispatch or model use."""
import json
import sqlite3

import pytest

import held_return as held
import mixed_probe as probe
import probe_design as design
import result_wake as wake
import runner
import supervisor
from common import Discrepancy, atomic, digest, require


BASE = dict(head=4, outer=38, threes=4, seven=False, positions=[8,9])
REFUSED = dict(BASE, outer=37)
FRESH = dict(BASE, head=5, positions=[7])


def proposal(case):
    return dict(action="develop", program=case, reference=probe.job_id(BASE),
                reading=design.intent.reading(case), contrast=design.intent.contrast(BASE,case),
                prediction="exclude", if_excluded="carry", if_survives="extra_place", reason="ready")


@pytest.fixture
def fixture(tmp_path, monkeypatch):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    runner.schema(db)
    supervisor.schema(db)
    wake.schema(db)
    config = dict(revision="a"*40,source_hashes={},environment={})
    (tmp_path/"snapshots"/config["revision"]).mkdir(parents=True)
    atomic(tmp_path/"config.json",config)
    job = probe.job_id(BASE)
    spec = probe.make_spec(BASE,config)
    parent = dict(job=job,source_revision=config["revision"],certificate_sha256="cert",
                  specification_sha256=digest(spec),verification_sha256="verify")
    source = dict(program=BASE, intervals=1, partial=0, words=0, examples=[])
    history = [source]
    monkeypatch.setattr(design,"context",lambda *args:(source,history,parent))
    answer = proposal(REFUSED)
    decision = design.decision(answer,history,"input",config)
    checks = [dict(optimized=mode,checks=design.controls(decision["specification"])) for mode in (False,True)]
    reply = dict(accepted=False,objection="hold",decision_sha256=digest(decision),
                 reading=dict(answer["reading"],removed_factor=567),verdict="Fixture disagreement.")
    def call(role,start,prompt,schema,body):
        db.execute("insert into model_invocations values (?,?,?,?,?,?,?)",
                   ("old:"+role,role,start,start+2,"completed","fixture",wake.MECHANISM))
        return dict(session=role,pid=10,input_tokens=1,output_tokens=1,started=start+1,ended=start+2,
                    model="fixture",provider="chatgpt",exited=True,exit_code=0,reply=body,
                    prompt_sha256=digest(prompt),schema_sha256=digest(schema),response_sha256=digest(body))
    first = call("design",11,design.request_input(source,history,parent),design.DESIGN,answer)
    prompt = wake.BALLOT_GUIDE + wake.review_input(decision,source,checks,answer,parent,history)
    second = call("review",16,prompt,wake.ballot(decision),reply)
    detail = dict(parent=parent,design=first,reviewer=second,tests=checks,tests_started=14,
                  tests_ended=15,worker_ended=8,started=10,dispatcher_pid=9,failure="Discrepancy",
                  diagnostic="claimed divisor or physical positions differ from tested program")
    db.executescript("""
        insert into controller_runs values ('slot','scheduled',1,5,5,'completed',null,null,null,null);
        insert into controller_runs values ('old','result',10,19,19,'attention_required',null,null,null,null);
        insert into controller_runs values ('new','commissioning',21,21,null,'running',null,null,'thread','turn');
        insert into coordination values (99,10,19,9,'result:held');
        insert into result_preflights values ('old','input',99,9,'claimed');
    """)
    db.execute("insert into attempts values (106,?,6,8,2,'closed',null)",(job,))
    db.execute("insert into jobs(id,spec_id,spec_hash,role,state,result_hash) values (?,?,?,'compute','verified','cert')",
               (job,job,digest(spec)))
    db.execute("insert into jobs(id,spec_id,spec_hash,role,state,result_hash,dependency) values (?,?,?,'verify','verified','verify',?)",
               (job+'-verify',job,digest(spec),job))
    db.execute("insert into feedback_assignments values (?,'assignment','key',78)",(job,))
    admission = dict(id="assignment",source_revision=config["revision"],specification=spec)
    db.execute("insert into feedback_decisions values ('assignment','earlier','slot',?,'review',4,null)",
               (json.dumps(admission),))
    db.execute("insert into feedback_events values ('input','verified_result',?,?,9,'claimed','new',null)",
               (job,json.dumps(dict(parent,generation=78,parent_decision="assignment"))))
    db.execute("insert into result_wakes values ('input','old',?,106,99,'held',9,null,?)",
               (job,json.dumps(detail)))
    args = tmp_path,db,"new","old","input"
    # Synthetic data cannot satisfy the production pin.
    with pytest.raises(Discrepancy,match="evidence changed"):
        held.audit(*args,proposal(FRESH))
    monkeypatch.setattr(held,"PIN",held._evidence(db,"old","input")[2])
    yield args
    db.close()


def test_only_one_specific_different_comparison(fixture):
    root,db,*_ = fixture
    count = db.total_changes
    receipt = held.audit(*fixture,proposal(FRESH))
    require(receipt["prior_sessions"]==["design","review"] and receipt["native_turn_id"]=="turn"
            and receipt["proposal_sha256"]==digest(proposal(FRESH)), "wrong receipt")
    atomic(root/"config.json",dict(revision="b"*40,predecessor_revision="a"*40,environment={}))
    require(held.audit(*fixture,proposal(FRESH))==receipt and count==db.total_changes, "audit changed state")
    for case in (REFUSED,dict(FRESH,positions=[7,8]),dict(REFUSED,positions=[9]),dict(REFUSED,threes=5)):
        with pytest.raises(Discrepancy):
            held.audit(*fixture,proposal(case))
    (root/"snapshots"/("a"*40)/"extra").write_text("drift")
    with pytest.raises(Discrepancy,match="source drift"):
        held.audit(*fixture,proposal(FRESH))


@pytest.mark.parametrize("sql",[
    "update feedback_events set owner='old'",
    "update controller_runs set native_turn_id=null where id='new'",
    "update controller_runs set trigger='result' where id='new'",
    "update controller_runs set started=1 where id='new'",
    "update result_wakes set state='assigned'",
    "update result_wakes set model_group=123",
    "update feedback_assignments set generation=79",
    "update coordination set charged_seconds=0",
    "update model_invocations set state='failed' where role='review'",
    "delete from model_invocations where role='design'",
    "insert into attempts select 107,job,8,9,1,'closed',null from attempts",
    "update feedback_decisions set review_sha256='changed'",
    "update feedback_events set resolved_by='other'",
])
def test_migration_rejects_unowned_or_changed_evidence(fixture,sql):
    fixture[1].execute(sql)
    with pytest.raises(Discrepancy):
        held.audit(*fixture,proposal(FRESH))


@pytest.mark.parametrize("field",["accepted","objection","decision_sha256","reading","tests","session"])
def test_replay_requires_the_specific_refusal_even_in_a_matching_fixture(fixture,monkeypatch,field):
    db = fixture[1]
    detail = json.loads(db.execute("select detail from result_wakes").fetchone()[0])
    critic = detail["reviewer"]
    if field=="tests":
        detail["tests"].pop()
    elif field=="session":
        critic["session"]=detail["design"]["session"]
    else:
        critic["reply"][field]={"accepted":True,"objection":"redundant",
            "decision_sha256":"x"*64,"reading":design.intent.reading(REFUSED)}[field]
        critic["response_sha256"]=digest(critic["reply"])
    db.execute("update result_wakes set detail=?",(json.dumps(detail),))
    monkeypatch.setattr(held,"PIN",held._evidence(db,"old","input")[2])
    with pytest.raises(Discrepancy):
        held.audit(*fixture,proposal(FRESH))


def test_no_other_held_or_previously_declined_key(fixture):
    db = fixture[1]
    comparison = dict(design=dict(reply=proposal(dict(FRESH,positions=[8]))))
    for state, detail in (("held",comparison),("assigned",dict(declined=comparison))):
        db.execute("insert into result_wakes values ('other','other','other',105,98,?,9,null,?)",
                   (state,json.dumps(detail)))
        with pytest.raises(Discrepancy,match="prior vetoed worker key"):
            held.audit(*fixture,proposal(FRESH))
        db.execute("delete from result_wakes where event='other'")
