"""Full feedback fixtures. No model network, live database or scheduler."""
import json
import time
import sys

import pytest

from common import Discrepancy, atomic, digest, envelope, read, require, unseal
import codex_return as client
import feedback
import mixed_probe as probe
import probe_design as design
import result_wake as wake
import runner
import supervisor as s
from test_supervisor import runtime, begin
from test_feedback import live
from test_numerical_work import enabled, assign, return_result


def register(root,job,row):
    spec=read(root/"specs"/(job+".json"))
    provenance=dict(spec["provenance"],specification=digest(spec))
    del provenance["template"]
    producer=envelope(dict(complete=True,spec=digest(spec),rows=[row],provenance=provenance))
    verifier=envelope(dict(verified=True,cases=1,theorem_promotion=False,
                           provenance=provenance,certificate_sha256=producer["sha256"]))
    db=runner.connect(root)
    with db:
        for ident,data in [(job,producer),(job+"-verify",verifier)]:
            atomic(root/"results"/(ident+".json"),data)
            db.execute("update jobs set state='verified',result_hash=? where id=?",(digest(data),ident))
    db.close()


def returned(root,job):
    case,=read(root/"specs"/(job+".json"))["parameters"]["values"]
    record=probe.classify(*probe.EXAMPLE,[]) if case==probe.SEED else None
    n=int(bool(record))
    register(root,job,dict(length=157,exhaustive=True,program=case,outer_pairs=1<<case["outer"],
        inventory="2972767729433245774204223922769186567200",intervals=n,residues=[0]*6+[n],
        partial=n,words=0,records_sha256=digest([record] if record else []),examples=[record] if record else []))
    db=runner.connect(root)
    now=time.time()
    with db:
        db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values (?,?,?,?,?)",
                   (job,now-.0001,now,.0001,"closed"))
        db.execute("insert into events(time,kind,data) values (?,?,?)",
                   (now,"dispatch",json.dumps({"job":job,"exit":0,"reason":None})))
    db.close()


def proposed():
    return dict(action="develop",program=dict(head=11,outer=38,seven=True,threes=3,positions=[2,7]),
        hypothesis="Two sparse mask tests will exclude every candidate.",
        alternative="A relaxed residue still meets both tests.",
        rationale="Check the explanation by changing the omitted factor.",
        on_empty="Test the obstruction with a carry argument.",
        on_survival="Try the surviving residue at the next digit.")


def available():
    return dict(chatgpt_login=True,telemetry="read_complete",catalog_complete=True,visible_model_ids=["fixture"],
                weekly_observations=[dict(remaining_percent=1)],ordinary_usage=True)


@pytest.fixture
def ledger(enabled,monkeypatch):
    root=enabled
    for t in (1000,2000):
        return_result(root,assign(root,t))
    control=assign(root,3000)
    return_result(root,control,True)
    row=unseal(read(root/"results"/(control+".json")))["rows"][0]
    row["survivors"][0].update(dict(zip(("prefix","middle","low"),probe.EXAMPLE)))
    register(root,control,row)
    cfg=dict(read(root/"config.json"),result_loop=1,result_lane=wake.MECHANISM)
    atomic(root/"config.json",cfg)
    job=assign(root,4000)
    require(job==probe.job_id(probe.SEED),"wrong initial experiment")
    returned(root,job)
    db=runner.connect(root)
    runner.set_control(db,published_revision=cfg["revision"])
    monkeypatch.setattr(runner,"observe_resources",lambda *args:{})
    monkeypatch.setattr(runner,"violation",lambda obs:None)
    monkeypatch.setattr(runner,"PYTHON",sys.executable)
    calls=[]
    def invoke(prompt,schema,model,watch,inherited):
        calls.append(prompt)
        check="accepted" in schema["properties"]
        reply=(dict(accepted=True,decision_sha256=schema["properties"]["decision_sha256"]["enum"][0],
                    verdict="Independent controls support this bounded comparison.") if check else proposed())
        return dict(session="fixture-"+str(len(calls)),input_tokens=32,output_tokens=11,started=time.time(),
                    ended=time.time(),reply=reply,model=model,provider="chatgpt",exited=True,pid=len(calls)+10,exit_code=0,
                    schema_sha256=digest(schema),prompt_sha256=digest(prompt),response_sha256=digest(reply))
    monkeypatch.setattr(client,"probe",available)
    monkeypatch.setattr(client,"invoke",invoke)
    yield root,db,cfg,s.policy(root),calls
    db.close()


def test_result_restarts_after_closed_sessions(ledger,monkeypatch):
    root,db,cfg,p,calls=ledger
    previous=s.observation(db,p)
    state=wake.run(root,db,cfg,p)
    item=db.execute("select * from result_wakes").fetchone()
    require(state=="assigned" and len(calls)==2,str(dict(item) if item else state))
    info=json.loads(item["detail"])
    require(info["design"]["ended"]<=info["tests_started"]<=info["tests_ended"]<=info["reviewer"]["started"]
            and info["reviewer"]["session"]!=info["design"]["session"] and
            [t["optimized"] for t in info["tests"]]==[False,True],"order or isolated modes")
    require(wake.run(root,db,cfg,p)=="idle" and len(calls)==2,"duplicate callback")
    require(s.observation(db,p)==previous,"changed regular review")
    require(len(wake.since_review(db))==1 and wake.since_review(db)[0]["successor"]==info["successor"],
            "review did not see the intervening assignment")
    require(not db.execute("select * from controller_publication_claims where released is null").fetchone(),
            "result cannot own Site")
    returned(root,info["successor"])
    original=proposed
    def next_model():
        v=original()
        v["program"]["head"]=10
        return v
    monkeypatch.setattr(sys.modules[__name__],"proposed",next_model)
    with s.session(root) as (newdb,newp):
        require(wake.run(root,newdb,cfg,newp)=="assigned" and len(calls)==4,"second cold wake")
        require([x[0] for x in newdb.execute("select state from result_wakes")]==["assigned","assigned"],
                "two separate wake receipts")
        require(len(list(newdb.execute("select * from jobs where state='queued' and role='compute'")))==1,
                "one computational successor")
        require(not newdb.execute("select 1 from coordination where ended is null").fetchone(),"leaked budget")


@pytest.mark.parametrize("reason",["held","review","unverified","unfinished","publication","disabled","early",
                                  "drift","time","budget","operator","uncertain","other"])
def test_no_false_start(ledger,reason):
    root,db,cfg,p,calls=ledger
    job=probe.job_id(probe.SEED)
    if reason=="review":
        begin(root,now=8000)
    if reason=="publication":
        with db:
            db.execute("update controller_publication_claims set released=null where acquired= "
                       "(select max(acquired) from controller_publication_claims)")
    if reason=="disabled":
        cfg["result_loop"]=0
    with db:
        if reason=="unverified":db.execute("update jobs set state='queued' where id=?",(job+"-verify",))
        if reason=="unfinished":db.execute("update attempts set ended=null")
        if reason=="early":db.execute("update attempts set outcome='not-closed'")
        if reason=="uncertain":db.execute("delete from events where kind='dispatch'")
        if reason=="other":db.execute("update jobs set state='queued' where id='seed'")
        if reason=="drift":db.execute("update jobs set result_hash=? where id=?",("8"*64,job))
        if reason=="budget":db.execute("update attempts set charged_seconds=28800")
        if reason=="held":runner.set_control(db,paused=1)
        if reason=="operator":runner.set_control(db,stop=1)
    if reason=="time":
        from datetime import datetime
        from zoneinfo import ZoneInfo
        for month in (1,7):
            for hour in (8,20):
                slot=datetime(2026,month,13,hour,tzinfo=ZoneInfo("Europe/London")).timestamp()
                policy=dict(p,review_hours_local=[8,20])
                for delta in (-420,0,80):
                    require(not wake.ready(db,cfg,policy,slot+delta),"overlap at review")
                require(wake.ready(db,cfg,policy,slot+180),"failed to reopen after review")
        return
    if reason in ("drift","early","uncertain"):
        with pytest.raises(Discrepancy):
            wake.run(root,db,cfg,p)
    else:
        require(wake.run(root,db,cfg,p)=="idle","unexpected intake "+reason)
    require(not calls,"model invoked without clean return")

@pytest.mark.parametrize("defect",["duplicate","stop","quota","bad-hash","wrong-mode","shared","refuse",
                                   "lost","timeout","credentials","drift","operator"])
def test_held_result_goes_back_to_scheduled_inbox(ledger,defect,monkeypatch):
    root,db,cfg,p,calls=ledger
    real=client.invoke
    def fake(prompt,schema,*args):
        receipt=real(prompt,schema,*args)
        reply=receipt["reply"]
        if defect=="timeout":
            raise TimeoutError()
        if defect=="duplicate":
            reply["program"]=dict(probe.SEED,positions=[1])
        if defect=="stop":
            reply["action"]="stop"
        if defect=="lost":
            receipt["exited"]=False
        if "accepted" in reply:
            if defect=="bad-hash":
                reply["decision_sha256"]="f"*64
            if defect=="shared":
                receipt["session"]="fixture-1"
            if defect=="refuse":
                reply["accepted"]=False
            if defect=="drift":
                atomic(root/"config.json",dict(cfg,result_loop=0))
            if defect=="operator":
                runner.set_control(db,stop=1)
        receipt["response_sha256"]=digest(reply)
        return receipt
    if defect=="quota":
        monkeypatch.setattr(client,"probe",lambda:dict(available(),ordinary_usage=False))
    if defect=="credentials":
        monkeypatch.setattr(client,"probe",lambda:dict(available(),chatgpt_login=False))
    if defect=="wrong-mode":
        original=wake.tests
        monkeypatch.setattr(wake,"tests",lambda spec,watch:original(spec,watch)[:1]*2)
    monkeypatch.setattr(client,"invoke",fake)
    state=wake.run(root,db,cfg,p)
    require(state==("stopped" if defect=="stop" else "held"),"unsafe acceptance "+defect)
    require(not db.execute("select * from jobs where state='queued'").fetchone(),"unreviewed job")
    require(not db.execute("select * from model_invocations where ended is null").fetchone(),"leaked model")
    require(wake.run(root,db,cfg,p)=="idle","unexpected retry")
    if defect not in ("drift","operator"):
        cycle=begin(root,now=time.time()+1)["cycle_id"]
        e,=s.feedback_action(root,cycle,"inbox",now=time.time()+2)["events"]
        feedback.claim(db,cycle,e["id"],time.time()+3)
        db.commit()


def test_interruption_preserves_charge_and_never_replays(ledger,monkeypatch):
    root,db,cfg,p,calls=ledger
    wake.schema(db)
    entry=wake.eligible(root,db,cfg,p,time.time())
    cycle,_=wake.start(db,cfg,p,entry)
    wake.campaign.reserve_model(db,cycle+":design","design","fixture",wake.MECHANISM)
    with pytest.raises(Discrepancy,match="still present"):
        wake.reclaim(db)
    import psutil
    monkeypatch.setattr(psutil,"pid_exists",lambda pid:False)
    require(wake.run(root,db,cfg,p)=="idle" and not calls,"replayed orphan")
    c=db.execute("select * from coordination where outcome='result:interrupted'").fetchone()
    require(c and c["charged_seconds"]>=wake.RESERVATION and c["ended"] and
            db.execute("select state from model_invocations where event=?",(cycle+":design",)).fetchone()[0]
            =="interrupted","lost conservative charge")


@pytest.mark.parametrize("mutation",[dict(positions=[115]),dict(head=0),dict(outer=39),dict(threes=7),
                                      dict(positions=[5,2]),dict(head=True),dict(seven=False),
                                      dict(positions=[1,1]),dict(command="shell")])
def test_only_finite_data(mutation):
    with pytest.raises(Discrepancy):
        probe.shape(dict(probe.SEED,**mutation))


def test_census_decides_word_membership_instead_of_known_interval(ledger):
    root,db,cfg,p,calls=ledger
    job=probe.job_id(probe.SEED)
    spec=read(root/"specs"/(job+".json"))
    require(spec["predictions"]==["No complete word survives the D/7 test.",
              "At least one complete word survives D/7 and fails the full divisor."] and
            "With no words" in spec["decision"] and "With a word" in spec["decision"],"seed scope")
    _,row=design.report(root,db,job)
    require(row["partial"]==row["intervals"]==1 and row["words"]==0,"confused intervals and words")
    trial=probe.make_spec(proposed()["program"],cfg)
    require("selected mask places" in trial["predictions"][0],"missing projection outcome")
    with pytest.raises(Discrepancy):
        probe.validate_spec(dict(spec,predictions=trial["predictions"]))


def test_native_can_handle_an_eligible_return_at_review_time(ledger):
    root,db,cfg,p,calls=ledger
    now=time.time()
    cycle=begin(root,now=now)["cycle_id"]
    event,=s.feedback_action(root,cycle,"inbox",now=now+1)["events"]
    s.feedback_action(root,cycle,"claim",event_id=event["id"],now=now+2)
    _,history,parent=design.context(root,db,event["source_key"])
    value=design.decision(proposed(),history,event["id"],cfg)
    key=cycle+":admission"
    s.reserve_review(root,cycle,key,"fixture",now=now+3)
    s.finish_review(root,cycle,key,"completed",now=now+4)
    review=dict(accepted=True,independent=True,reviewer="fresh-review",decision_sha256=digest(value),
                source_revision=cfg["revision"],source_manifest_sha256=digest(cfg["source_hashes"]),
                parent=parent,proposal=proposed(),review_event=key)
    with pytest.raises(Discrepancy,match="both pre-assignment"):
        s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+5)
    review["tests_sha256"]=digest(wake.tests(value["specification"],lambda:None))
    assigned=s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+6)
    require(assigned["successor"]==value["specification"]["id"] and not calls,"lost native handoff")


def test_duplicate_verifier_is_ambiguous(ledger):
    root,db,cfg,p,calls=ledger
    job=probe.job_id(probe.SEED)
    with db:
        db.execute("""insert into jobs(id,spec_id,spec_hash,role,state,dependency)
            select 'false-verifier',spec_id,spec_hash,role,'queued',dependency from jobs where id=?""",(job+"-verify",))
    with pytest.raises(Discrepancy,match="unique verifier"):
        wake.run(root,db,cfg,p)
    require(not calls,"ambiguous evidence invoked the model")


def test_literal_join_controls_cover_domain_corners(ledger):
    root,db,cfg,p,calls=ledger
    for h in (1,16):
        for outer in (36,37,38):
            for remove in (False,True):
                for powers in (0,6):
                    case=dict(head=h,outer=outer,seven=remove,threes=powers,positions=[0,152-outer])
                    check=design.controls(probe.make_spec(case,cfg))
                    require(check["planted_pairs"]>=32,"incomplete endpoint test")
    require(not calls,"offline controls started a model")


def test_command_stream_is_bound_and_read_only(tmp_path):
    cmd=client.args(tmp_path,"fixture")
    require("--ephemeral" in cmd and "read-only" in cmd and "features.shell_tool=false" in cmd and
            "--ignore-user-config" in cmd and "features.apps=false" in cmd,"unsafe model transport")
    events=[dict(type="thread.started",thread_id="fresh-session"),dict(type="turn.started"),
            dict(type="item.completed",item=dict(type="agent_message",text='{"answer":1}')),
            dict(type="turn.completed",usage=dict(input_tokens=5,output_tokens=3))]
    def parse(stream):return client.decode("\n".join(map(json.dumps,stream)).encode())
    require(parse(events)["reply"]=={"answer":1},"lost final response")
    for stream in (events[:-1],events[:2]+events[2:3]+events[2:],events+[dict(type="error")],
                   events[:2]+[dict(type="item.started",item=dict(type="command_execution"))]+events[2:]):
        with pytest.raises(Discrepancy):
            parse(stream)
