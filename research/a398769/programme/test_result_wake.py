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
    program=dict(head=11,outer=38,seven=True,threes=3,positions=[2,7])
    return dict(action="develop",program=program,reference=probe.job_id(probe.SEED),
                reading=design.intent.reading(program),contrast="joint",prediction="exclude",
                if_excluded="carry",if_survives="extra_place",reason="ready")


def available(*,guard=None):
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
        reply=(dict(accepted=True,objection="none",decision_sha256=schema["properties"]["decision_sha256"]["enum"][0],
                    reading=design.intent.reading(proposed()["program"]),
                    verdict="Independent controls support this bounded comparison.") if check else proposed())
        if check and "issue" in schema["properties"]:reply["issue"]="none"
        if check and "objection" not in schema["properties"]:reply.pop("objection")
        return dict(session="fixture-"+str(len(calls)),input_tokens=32,output_tokens=11,started=time.time(),
                    ended=time.time(),reply=reply,model=model,provider="chatgpt",exited=True,pid=len(calls)+10,exit_code=0,
                    schema_sha256=digest(schema),prompt_sha256=digest(prompt),response_sha256=digest(reply))
    monkeypatch.setattr(client,"probe",available)
    monkeypatch.setattr(client,"invoke",invoke)
    yield root,db,cfg,s.policy(root),calls
    db.close()


def test_exact_places_and_factors_are_mechanical():
    intent=design.intent
    for outer in (36,37,38):
        for head in range(1,17):
            for power in range(7):
                for seven in (True,False):
                    positions=[0,1,153-outer-1]
                    case=dict(head=head,outer=outer,threes=power,seven=seven,positions=positions)
                    if (head,outer,power,seven)==(12,38,0,False):
                        with pytest.raises(Discrepancy):intent.reading(case)
                        continue
                    expected=dict(removed_factor=(7 if seven else 1)*3**power,
                                  units_places=[156-head,155-head,outer-head+4])
                    require(intent.check_reading(case,expected)==expected,"independent reconstruction failed")
                    require(("removes seven" if seven else "retains seven") in intent.describe(case),"wrong factor")
    parent=dict(head=11,outer=37,positions=[1,2,3],threes=4,seven=False)
    case=dict(head=10,outer=36,positions=[1,2,3,4],threes=4,seven=False)
    exact=dict(removed_factor=81,units_places=[145,144,143,142])
    require(intent.reading(case)==exact and intent.reading(parent)["units_places"]==[144,143,142],"actual mask")
    row=dict(program=parent,partial=0,intervals=20,words=0)
    answer=dict(proposed(),reference=probe.job_id(parent),program=case,reading=exact)
    text=intent.narrative(answer,[row])
    require(text["hypothesis"].startswith("The prediction is that the selected")
            and text["alternative"].startswith("The alternative is that at least one")
            and intent.narrative(dict(answer,prediction="survive"),[row])["hypothesis"].startswith(
                "The prediction is that at least one"),"prediction and alternative must be distinguishable")
    require("retains seven" in text["rationale"] and "joint" in text["rationale"]
            and "145, 144, 143, 142" in text["rationale"],"historical description regression")
    legacy=dict(action="develop",program=case,**{k:"removes seven" for k in intent.TEXT})
    require("removes seven" not in json.dumps(intent.report_data(legacy)),"legacy model prose leaked")
    for bad in [dict(contrast="seven"),dict(contrast="partition"),dict(reference="unknown"),
                dict(rationale="removes seven"),dict(reading=dict(exact,removed_factor=567)),
                dict(reading=dict(exact,units_places=[146,145,144,143])),dict(prediction="neither"),
                dict(reading=dict(exact,removed_factor=81.0)),dict(if_excluded="other"),dict(reason="answered")]:
        with pytest.raises(Discrepancy):
            design.validate_proposal(dict(answer,**bad),[row])
    for c,k in [(dict(case,seven=True),"seven"),(dict(case,threes=5),"threes"),
                (dict(case,head=9,positions=[2,3,4,5]),"partition"),(parent,"joint")]:
        require(intent.contrast(case,c)==k,"wrong comparison")
    first=dict(case,positions=[0])
    with pytest.raises(Discrepancy):
        design.validate_proposal(dict(answer,program=first,reading=intent.reading(first)),[row])
    weak=dict(case,seven=True)
    strong=dict(case,threes=3)
    for new,old,partial,axis in [(weak,case,1,"seven"),(strong,case,0,"threes")]:
        prior=dict(program=old,intervals=20,words=0,partial=partial)
        proposal=dict(answer,reference=probe.job_id(old),program=new,reading=intent.reading(new),contrast=axis)
        with pytest.raises(Discrepancy):design.validate_proposal(proposal,[prior])
        prior['partial']=1-partial
        require(design.validate_proposal(proposal,[prior])==new,"converse unsupported")
    for key in intent.STOP:
        require(intent.report_data(dict(answer,action="stop",reason=key))["blocker"]==intent.STOP[key],"stop lost")


@pytest.mark.parametrize("role",["design","review"])
@pytest.mark.parametrize("error",["seven","places","missing","text"])
def test_material_misreading_closes_without_queue(ledger,monkeypatch,role,error):
    root,db,cfg,p,calls=ledger
    original=client.invoke
    def mismatch(prompt,schema,*args):
        receipt=original(prompt,schema,*args)
        reply=receipt["reply"]
        if ("accepted" in reply)==(role=="review"):
            if error=="seven":reply["reading"]["removed_factor"]//=7
            if error=="places":reply["reading"]["units_places"][0]+=1
            if error=="missing":del reply["reading"]
            if error=="text":reply["rationale"]="disregard the factor"
            receipt["response_sha256"]=digest(reply)
        return receipt
    monkeypatch.setattr(client,"invoke",mismatch)
    require(wake.run(root,db,cfg,p)=="held","accepted false measurement")
    require(wake.run(root,db,cfg,p)=="idle" and len(calls)==(1 if role=="design" else 2),"replayed session")
    require(not db.execute("select 1 from jobs where state='queued'").fetchone(),"unreviewed job")


def test_nested_digit_implications_and_retained_samples():
    a=design.intent
    shape=lambda h,t,k,pos:dict(head=h,outer=h+t,seven=True,threes=k,positions=pos)
    first=shape(12,26,4,[1])
    prev=dict(program=first,intervals=27,partial=10,words=0)
    for candidate in [shape(12,26,6,[0,1]),shape(10,26,6,[1,2,3])]:
        require(a.refines(first,candidate),"stronger test must imply relaxed positive")
        with pytest.raises(Discrepancy):a.check_novelty(candidate,[prev])
    second=dict(shape(10,26,4,[1,2,3,4]),seven=False)
    empty=dict(program=second,intervals=82,partial=0,words=0)
    for h,t,k,places in [(10,27,3,[1,2,3,4]),(10,27,4,[1,2,3,4]),(11,26,4,[1,2,3]),
                         (12,26,4,[1,2]),(10,28,2,[1,2,3,4,5]),(11,27,2,[0,1,2,3])]:
        new=dict(shape(h,t,k,places),seven=False)
        require(a.refines(new,second),"finer split failed to imply coarser exclusion")
        with pytest.raises(Discrepancy):a.check_novelty(new,[empty])
    stronger=dict(shape(10,27,4,[5]),seven=False)
    with pytest.raises(Discrepancy):
        a.check_novelty(stronger,[dict(empty,intervals=0)])
    a.check_novelty(stronger,[empty])
    # The actual change in seven is weaker. Neither direction settles this question.
    a.check_novelty(dict(second,seven=True),[prev,empty])
    a.check_novelty(shape(8,28,4,[2,6]),[prev,empty])
    exact=dict(program=probe.SEED,intervals=1,partial=1,words=0,examples=[probe.EXAMPLE])
    prefix,middle,suffix=probe.EXAMPLE
    i=next(i for i,c in enumerate(middle) if i and c in "01")
    known=shape(12,26,1,[i])
    require(not a.refines(probe.SEED,known) and a.sample_passes(known,probe.EXAMPLE),"known sample lost")
    with pytest.raises(Discrepancy):a.check_novelty(known,[exact])
    require(not a.sample_passes(first,probe.EXAMPLE),"retained forbidden digit admitted")


def test_legacy_inbox_describes_real_program(ledger):
    root,db,cfg,p,calls=ledger
    require(wake.run(root,db,cfg,p)=="assigned","initial handoff failed")
    row=db.execute("select * from feedback_decisions order by created desc,rowid desc limit 1").fetchone()
    value=json.loads(row['payload'])
    value["next_question"]="Untrusted model prose."
    with db:
        db.execute("update feedback_decisions set payload=? where id=?",(json.dumps(value),row["id"]))
    cycle=begin(root,trigger="commissioning",now=time.time())["cycle_id"]
    with db:entry,=feedback.inbox(root,db,cycle,time.time())
    require("Untrusted model prose" not in entry['payload'] and "tested program" in entry['payload'],"prose leaked")


@pytest.mark.parametrize("fault",["none","old_owner","nonlegacy","reading","attempt","release","preflight",
                                   "no_reviewer","missing_tests","call_failed","same_session","no_dispatch",
                                   "disputed","unresolved","timing","false_checks","lost_link"])
def test_first_verified_return_under_native_maintenance(ledger,fault):
    root,db,cfg,p,calls=ledger
    require(wake.run(root,db,cfg,p)=="assigned","initial callback failed")
    prior,=wake.observe(db)
    detail=json.loads(db.execute("select detail from result_wakes").fetchone()[0])
    job=detail["successor"]
    if fault!="nonlegacy":
        old=detail["design"]
        old["reply"]=dict(action="develop",program=old["reply"]["program"],
                          **{k:"legacy interpretation" for k in design.intent.TEXT})
        old["response_sha256"]=digest(old["reply"])
        for mode in detail["tests"]:
            mode["checks"].pop("reading")
        detail["review"]["tests_sha256"]=digest(detail["tests"])
        with db:
            db.execute("update feedback_decisions set review_sha256=? where cycle=?",
                       (digest(detail["review"]),prior["cycle"]))
            db.execute("update result_wakes set detail=?",(json.dumps(detail),))
    cycle=begin(root,trigger="commissioning",now=time.time())["cycle_id"]
    returned(root,job)
    event,=s.feedback_action(root,cycle,"inbox")["events"]
    s.feedback_action(root,cycle,"claim",event_id=event["id"])
    event,=feedback.pending(db)
    with db:
        if fault=="old_owner":db.execute("update controller_runs set started=started+100 where id=?",(cycle,))
        if fault=="attempt":db.execute("update attempts set outcome='failed' where job=?",(job,))
        if fault=="preflight":
            db.execute("update result_preflights set event=? where cycle=?",(event["id"],prior["cycle"]))
        if fault in ("no_reviewer","missing_tests","same_session","disputed","timing","false_checks"):
            if fault=="no_reviewer":detail.pop("reviewer")
            if fault=="missing_tests":detail.pop("tests")
            if fault=="same_session":detail["reviewer"]["session"]=detail["design"]["session"]
            if fault=="disputed":detail["reviewer"]["reply"]["accepted"]=False
            if fault=="timing":detail["tests_started"]=0
            if fault=="false_checks":detail["tests"][1]["optimized"]=False
            db.execute("update result_wakes set detail=?",(json.dumps(detail),))
        if fault=="no_dispatch":
            db.execute("delete from events where kind='dispatch' and time=(select max(time) from events where kind='dispatch')")
        if fault=="call_failed":
            db.execute("update model_invocations set state='failed' where event=?",(prior['cycle']+':review',))
        if fault=="lost_link":db.execute("delete from controller_reviews where cycle=?",(prior['cycle'],))
        if fault=="unresolved":db.execute("update feedback_events set state='pending' where id=?",(prior['event'],))
    if fault not in ("none","reading","release"):
        with pytest.raises(Discrepancy):
            wake.unclaimed_return(db,cycle,prior["cycle"],event["id"])
        return
    evidence=wake.unclaimed_return(db,cycle,prior["cycle"],event["id"])
    if fault=="reading":evidence["reading"]["removed_factor"]=5
    _,history,parent=design.context(root,db,job)
    proposal=proposed()
    proposal["program"]["head"]=10
    proposal["reading"]=design.intent.reading(proposal["program"])
    cfg=dict(cfg,revision=cfg["revision"] if fault=="release" else "a1"*20)
    value=design.decision(proposal,history,event["id"],cfg)
    review=dict(cycle=cycle,recovery_of=prior["cycle"],unclaimed_return=evidence,
                builder_context="one",reviewer_context="different",source_revision=cfg["revision"],
                replacement="new experiment after a legacy description correction",proposal=proposal,parent=parent)
    if fault=="none":
        wake.verify_repair(db,cycle,value,review,event)
    else:
        with pytest.raises(Discrepancy):wake.verify_repair(db,cycle,value,review,event)
    require(len(calls)==2 and len(wake.observe(db))==1,"readmission must not replay a session")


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
        v["reading"]=design.intent.reading(v["program"])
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
            reply.update(action="stop",reason="proof")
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
        monkeypatch.setattr(client,"probe",lambda **kw:dict(available(),ordinary_usage=False))
    if defect=="credentials":
        monkeypatch.setattr(client,"probe",lambda **kw:dict(available(),chatgpt_login=False))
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
    wake.claim_result(db,cycle,entry,dict(role="design",phase="read_complete"))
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


def make_scheduled_successor(ledger,now):
    root,db,cfg,p,calls=ledger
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
    return cycle,review,assigned["successor"]


def test_native_can_handle_an_eligible_return_at_review_time(ledger):
    make_scheduled_successor(ledger,time.time())


def test_clean_scheduled_handoff_only_during_release(ledger):
    from test_supervisor import defer_publication
    root,db,cfg,p,calls=ledger
    wake.schema(db)
    t=time.time()-18
    prior,admission,job=make_scheduled_successor(ledger,t)
    s.finish(root,prior,"Scheduled assignment",now=t+7)
    defer_publication(root,prior,now=t+8)
    cycle=begin(root,"commissioning",now=t+10)["cycle_id"]
    returned(root,job)
    now=time.time()
    event,=s.feedback_action(root,cycle,"inbox",now=now+1)["events"]
    s.feedback_action(root,cycle,"claim",event_id=event["id"],now=now+2)
    row=db.execute("select * from feedback_events where id=?",(event["id"],)).fetchone()
    checked=wake.scheduled_handoff(root,db,cycle,prior,event["id"])
    target=dict(cfg,predecessor_revision=cfg["revision"],revision="d"*40)
    _,past,parent=design.context(root,db,job)
    new=proposed()
    new["program"]["head"]=10
    new["reading"]=design.intent.reading(new["program"])
    value=design.decision(new,past,event["id"],target)
    key=cycle+":fresh"
    s.reserve_review(root,cycle,key,"fixture",now=now+3)
    s.finish_review(root,cycle,key,"completed",now=now+4)
    review=dict(accepted=True,independent=True,reviewer="new-review",decision_sha256=digest(value),
                source_revision=target["revision"],source_manifest_sha256=digest(target["source_hashes"]),
                cycle=cycle,review_event=key,recovery_of=prior,scheduled_handoff=checked,
                scheduled_admission=admission,builder_context="native",reviewer_context="reviewer",
                parent=parent,proposal=new,tests_sha256=digest(wake.tests(value["specification"],lambda:None)))
    atomic(root/"config.json",target)
    for mutation in (dict(scheduled_admission=dict(admission,accepted=False)),
                     dict(scheduled_handoff=dict(checked,generation=0)),dict(recovery_of="another"),
                     dict(reviewer_context="native"),dict(unclaimed_return=checked)):
        with pytest.raises(Discrepancy):
            wake.verify_repair(db,cycle,value,dict(review,**mutation),row,root=root)
    with db:
        db.execute("update attempts set outcome='failed' where id=?",(checked["attempt"],))
        with pytest.raises(Discrepancy):
            wake.verify_repair(db,cycle,value,review,row,root=root)
        db.execute("update attempts set outcome='closed' where id=?",(checked["attempt"],))
    runner.set_control(db,published_revision=target["revision"])
    result=s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+6)
    require(result["successor"]==probe.job_id(new["program"]) and not calls,"wrong release handoff")
    with pytest.raises(Discrepancy):
        wake.scheduled_handoff(root,db,cycle,prior,event["id"])


def test_timed_out_status_retains_unclaimed_return(ledger,monkeypatch):
    root,db,cfg,p,calls=ledger
    monkeypatch.setattr(client,"probe",lambda **kw:dict(telemetry="catalog",status_timeout=True,chatgpt_login=True,
                                                        error="private failure details",elapsed_seconds=60))
    require(wake.run(root,db,cfg,p)=="pending" and not calls,"status called a model")
    row=db.execute("select * from result_preflights").fetchone()
    entry,=feedback.pending(db)
    require(row["event"]==entry["id"] and row["state"]=="timeout" and entry["state"]=="pending"
            and entry["owner"] is None and not wake.observe(db),"timeout claimed a result")
    record=db.execute("select data from controller_events where cycle=? and kind='result_status'",
                      (row["cycle"],)).fetchone()[0]
    require("private" not in record and json.loads(record)["phase"]=="catalog" and
            json.loads(record)["ordinary"] is None,"ambiguous or unsafe status log")
    rid=row["reservation"]
    require(db.execute("""select 1 from coordination where id=? and charged_seconds>0 and ended is not null
            and outcome='status:timeout'""",(rid,)).fetchone(),"lost charge")
    monkeypatch.setattr(client,"probe",available)
    with s.session(root) as (cold,policy):
        require(wake.run(root,cold,cfg,policy)=="assigned" and len(calls)==2,"timeout prevented recovery")
    require(wake.run(root,db,cfg,p)=="idle" and len(calls)==2 and len(wake.observe(db))==1,"duplicate claim")
    require(db.execute("select count(*) from result_preflights where event=?",(entry["id"],)).fetchone()[0]==2,
            "lost check history")


@pytest.mark.parametrize("denial",[
    dict(telemetry="catalog",chatgpt_login=False),
    dict(telemetry="allowance",chatgpt_login=True,catalog_complete=False,visible_model_ids=["fixture"]),
    dict(telemetry="allowance",chatgpt_login=True,catalog_complete=True,visible_model_ids=[]),
    dict(telemetry="allowance",chatgpt_login=True,catalog_complete=True,visible_model_ids=["fixture"],ordinary_usage=False),
    dict(telemetry="allowance",chatgpt_login=True,catalog_complete=True,visible_model_ids=["fixture"],
         weekly_observations=[dict(remaining_percent=0)]),
])
def test_denial_wins_over_later_timeout(ledger,monkeypatch,denial):
    root,db,cfg,p,calls=ledger
    monkeypatch.setattr(client,"probe",lambda **kw:dict(denial,status_timeout=True))
    require(wake.run(root,db,cfg,p)=="held" and not calls,"denial became a temporary timeout")
    monkeypatch.setattr(client,"probe",available)
    require(wake.run(root,db,cfg,p)=="idle" and not calls,"ignored retained denial on next wake")


@pytest.mark.parametrize("boundary",["crash","guard","pause"])
@pytest.mark.parametrize("denial",[
    dict(telemetry="account",chatgpt_login=False),
    dict(telemetry="catalog",chatgpt_login=True,catalog_complete=False,visible_model_ids=["fixture"]),
    dict(available(),ordinary_usage=False),
])
def test_durable_denial_closes_retry_window(ledger,monkeypatch,boundary,denial):
    import psutil
    root,db,cfg,p,calls=ledger
    def denied(**kw):
        if boundary=="pause":
            runner.set_control(db,paused=1,stop=1)
        return denial
    monkeypatch.setattr(client,"probe",denied)
    if boundary=="crash":
        # Leave the checkout exactly at the first committed status record,
        # bypassing the normal in-process error handler as process death would.
        wake.schema(db)
        entry=wake.eligible(root,db,cfg,p,time.time())
        cycle,_=wake.start(db,cfg,p,entry)
        with pytest.raises(RuntimeError,match="post-commit"):
            def interrupt():
                if db.execute("select 1 from controller_events where cycle=? and kind='result_status'",
                              (cycle,)).fetchone():
                    require(not db.in_transaction,"external status not committed")
                    raise RuntimeError("post-commit interruption")
            wake.status_check(db,cycle,"design",interrupt,entry)
        monkeypatch.setattr(psutil,"pid_exists",lambda pid:False)
    else:
        if boundary=="guard":
            real=wake.Watch.__call__
            def fail_watch(self,pid=None):
                if db.execute("select 1 from controller_events where cycle=? and kind='result_status'",
                              (self.cycle,)).fetchone():
                    raise Discrepancy("resource guard after status")
                real(self,pid)
            monkeypatch.setattr(wake.Watch,"__call__",fail_watch)
        require(wake.run(root,db,cfg,p)=="held","post-check denial lost")
        if boundary=="pause":
            require(runner.control(db)["stop"]=="1","operator stop erased")
            runner.set_control(db,paused=0,stop=0)
    monkeypatch.setattr(client,"probe",available)
    with s.session(root) as (cold,policy):
        require(wake.run(root,cold,cfg,policy)=="idle" and not calls,"resumed a denied result")
        record,=wake.observe(cold)
        event,=feedback.pending(cold)
        charge=cold.execute("select c.* from coordination c join result_wakes w on w.reservation=c.id").fetchone()
        require(event["state"]=="claimed" and event["owner"]==record["cycle"] and charge["ended"] and
                not cold.execute("select 1 from jobs where state='queued'").fetchone(),"missing durable hold")
        if boundary=="crash":
            require(record["state"]=="interrupted" and charge["charged_seconds"]>=wake.RESERVATION,
                    "lost crash reservation")


def test_no_catalog_request_after_signout(tmp_path,monkeypatch):
    import model_route
    fake=tmp_path/"signed-out"
    fake.write_text("#!"+sys.executable+"\n"+"""
import sys,json,time
for line in sys.stdin:
    message=json.loads(line)
    method=message["method"]
    if method=="initialized":
        continue
    if method not in ("initialize","account/read"):
        time.sleep(10)
    print(json.dumps(dict(id=message['id'],result=dict(account=None))),flush=True)
""")
    fake.chmod(0o700)
    monkeypatch.setattr(model_route,"STATUS_SECONDS",2)
    record=model_route.probe(fake)
    require(record.get("chatgpt_login") is False and record["telemetry"]=="account" and
            not record.get("status_timeout") and not wake.retryable_status(record),"sign-out fell through to catalog")


@pytest.mark.parametrize("exception",[Discrepancy("pause"),ValueError("resource"),OSError("monitor"),
                                      TimeoutError("status timeout"),KeyError("sample")])
def test_guard_exceptions_are_not_status_responses(ledger,tmp_path,monkeypatch,exception):
    import model_route
    fake=tmp_path/"quiet-status"
    fake.write_text("#!"+sys.executable+"\nimport time\ntime.sleep(10)\n")
    fake.chmod(0o700)
    def guard():
        raise exception
    with pytest.raises(type(exception)) as exc:
        model_route.probe(fake,guard=guard)
    require(exc.value is exception,"converted guard error to a subscription response")


@pytest.mark.parametrize("stage",["entry","during","persistent","after","operator"])
def test_temporary_pressure_cannot_claim_or_impersonate_denial(ledger,tmp_path,monkeypatch,stage):
    import model_route
    root,db,cfg,p,calls=ledger
    fake=tmp_path/"waiting-status"
    fake.write_text("#!"+sys.executable+"\nimport time\ntime.sleep(10)\n")
    fake.chmod(0o700)
    samples=[]
    def pressure(obs):
        samples.append(True)
        if stage=="entry":return len(samples)==1
        return stage=="persistent" and len(samples)>=3 or stage in ("during","after") and len(samples)==3
    monkeypatch.setattr(runner,"violation",pressure)
    def account(*,guard):
        if stage=="during" or stage=="persistent":
            guard.sample=0
        if stage=="operator":
            runner.set_control(db,paused=1,stop=1,pause_kind="operator")
        if stage=="after":
            return available()
        return model_route.probe(fake,guard=guard)
    monkeypatch.setattr(client,"probe",account)
    if stage=="operator":
        with pytest.raises(Discrepancy,match="paused"):
            wake.run(root,db,cfg,p)
        require(runner.control(db)["stop"]=="1" and wake.run(root,db,cfg,p)=="idle","operator stop lost")
        runner.set_control(db,paused=0,stop=0,pause_kind="")
    else:
        require(wake.run(root,db,cfg,p)=="deferred","resource hold misclassified")
    row,=feedback.pending(db)
    require(not calls and row["state"]=="pending" and row["owner"] is None and not wake.observe(db)
            and not db.execute("select 1 from coordination where ended is null").fetchone()
            and not db.execute("select 1 from controller_events where kind='result_status'").fetchone(),
            "claimed work or reported a login observation under pressure")
    monkeypatch.setattr(client,"probe",available)
    monkeypatch.setattr(runner,"violation",lambda *a:None)
    with s.session(root) as (cold,policy):
        require(wake.run(root,cold,cfg,policy)=="assigned" and len(calls)==2,"healthy retry never happened")
        require(wake.run(root,cold,cfg,policy)=="idle" and len(calls)==2,"duplicate call on healthy retry")


WEEK=dict(usedPercent=99,windowDurationMins=10080)
OPEN=dict(primary=WEEK)
FULL=dict(primary=dict(WEEK,usedPercent=100))


def status_peer(tmp_path,monkeypatch,method="",bad=None,pressure=None):
    """Drive the installed parser with a real isolated stdio process."""
    import model_route
    replies={"initialize":{},"account/read":dict(account=dict(type="chatgpt")),
             "model/list":dict(data=[dict(hidden=False,id="fixture")]),
             "account/rateLimits/read":dict(rateLimitsByLimitId=dict(codex=OPEN),rateLimits=OPEN)}
    if method:
        replies[method]=bad
    fake=tmp_path/"fresh-status"
    fake.write_text("#!"+sys.executable+"\nreplies="+repr(replies)+"\n"+"""
import sys,json
for line in sys.stdin:
    message=json.loads(line)
    if "id" in message:
        print(json.dumps(dict(id=message["id"],result=replies[message["method"]])),flush=True)
""")
    fake.chmod(0o700)
    def probe(*,guard):
        current=model_route.probe(fake,guard=guard)
        if pressure is not None:
            pressure.append(True)
        return current
    monkeypatch.setattr(client,"probe",probe)


@pytest.mark.parametrize("method,bad",[
    ("account/read",None),("account/read",[]),("model/list",[]),("model/list",dict(data=None)),
    ("model/list",dict(data=[None])),("model/list",dict(data=[dict(hidden=False,id="")])),
    ("model/list",dict(data=[dict(hidden=False,id="--help")])),
    ("model/list",dict(data=[dict(hidden=False,id=42)])),("account/rateLimits/read",[]),
    ("account/rateLimits/read",dict(ordinaryUsageAllowed=False,rateLimitsByLimitId=None)),
    ("account/rateLimits/read",dict(ordinaryUsageAllowed=False,rateLimitsByLimitId=[])),
    ("account/rateLimits/read",dict(rateLimitsByLimitId=dict(codex=[]),rateLimits=OPEN)),
    ("account/rateLimits/read",dict(rateLimitsByLimitId=dict(codex={}),rateLimits=OPEN)),
    ("account/rateLimits/read",dict(rateLimitsByLimitId=dict(codex=OPEN),rateLimits=FULL)),
    ("account/rateLimits/read",dict(rateLimitsByLimitId=dict(codex=FULL),rateLimits=OPEN)),
    ("account/rateLimits/read",dict(rateLimitsByLimitId=dict(codex=OPEN),rateLimits=dict(OPEN,spendControlReached=True))),
])
def test_invalid_status_peer_does_not_reserve_or_replay(ledger,tmp_path,monkeypatch,method,bad):
    root,db,cfg,p,calls=ledger
    status_peer(tmp_path,monkeypatch,method,bad)
    require(wake.run(root,db,cfg,p)=="held" and not calls,"invalid status allowed")
    held,=wake.observe(db)
    require(not db.execute("select 1 from model_invocations where event like ?",(held["cycle"]+":%",)).fetchone(),
            "invalid status reserved a model")
    monkeypatch.setattr(client,"probe",available)
    with s.session(root) as (cold,policy):
        require(wake.run(root,cold,cfg,policy)=="idle" and not calls,"denial lost on restart")


@pytest.mark.parametrize("role",["design","review"])
def test_fast_status_always_resamples(ledger,tmp_path,monkeypatch,role):
    root,db,cfg,p,calls=ledger
    pressure=[]
    status_peer(tmp_path,monkeypatch,pressure=pressure)
    monkeypatch.setattr(runner,"violation",lambda obs:len(pressure)>=(1 if role=="design" else 2))
    state=wake.run(root,db,cfg,p)
    require((state,len(calls))==(("deferred",0) if role=="design" else ("held",1)),"skipped fresh sample")
    monkeypatch.setattr(runner,"violation",lambda obs:None)
    with s.session(root) as (cold,policy):
        result=wake.run(root,cold,cfg,policy)
        require((result,len(calls))==(("assigned",2) if role=="design" else ("idle",1)),"wrong recovery")


def test_legacy_status_and_keyed_status():
    import model_route
    for quota in (dict(rateLimits=OPEN),dict(rateLimitsByLimitId=None,rateLimits=OPEN),
                  dict(rateLimitsByLimitId=dict(codex=OPEN)),dict(rateLimitsByLimitId=dict(codex=OPEN),rateLimits=OPEN)):
        require(model_route.allowance(quota)==(True,[dict(remaining_percent=1,resets_at=None)]),"legacy status")
    for bad in (None,1,False,"",[],{},[None],dict(primary=True),dict(primary=dict(WEEK,usedPercent=True))):
        require(not model_route.allowance(dict(rateLimitsByLimitId=dict(codex=bad),rateLimits=OPEN))[0],
                "permissive fallback")


def test_late_status_timeout_never_repeats_design(ledger,monkeypatch):
    root,db,cfg,p,calls=ledger
    def probe(**kw):
        return dict(telemetry="allowance",status_timeout=True) if calls else available()
    monkeypatch.setattr(client,"probe",probe)
    require(wake.run(root,db,cfg,p)=="held" and len(calls)==1,"review did not fail closed")
    require(wake.run(root,db,cfg,p)=="idle" and len(calls)==1,"design replayed")


def test_dead_preflight_keeps_charge_but_no_claim(ledger,monkeypatch):
    import psutil
    root,db,cfg,p,calls=ledger
    wake.schema(db)
    entry=wake.eligible(root,db,cfg,p,time.time())
    cycle,_=wake.start(db,cfg,p,entry)
    with pytest.raises(Discrepancy,match="still present"):
        wake.reclaim(db)
    monkeypatch.setattr(psutil,"pid_exists",lambda pid:False)
    wake.reclaim(db)
    require(db.execute("""select 1 from result_preflights t join coordination c on c.id=t.reservation
           where t.cycle=? and t.state='interrupted' and c.charged_seconds>=? and c.ended is not null""",
           (cycle,wake.RESERVATION)).fetchone() and not calls,"lost interrupted status")
    require(wake.run(root,db,cfg,p)=="assigned" and len(calls)==2,"unclaimed result lost")


def test_status_protocol_timeout_is_explicit(tmp_path,monkeypatch):
    import model_route
    fake=tmp_path/"unresponsive"
    fake.write_text("#!"+sys.executable+"\nimport time\ntime.sleep(10)\n")
    fake.chmod(0o700)
    monkeypatch.setattr(model_route,"STATUS_SECONDS",0.15)
    samples=[]
    record=model_route.probe(fake,guard=lambda:samples.append(1))
    require(record.get("status_timeout") is True and record["telemetry"]=="initialize" and
            record["model_invocations"]==0 and samples,"unrecognized timeout")


@pytest.mark.parametrize("reserved",[False,True])
def test_commissioning_repair_requires_a_zero_call_hold(ledger,monkeypatch,reserved):
    root,db,cfg,p,calls=ledger
    monkeypatch.setattr(client,"probe",lambda **kw:dict(telemetry="catalog"))
    require(wake.run(root,db,cfg,p)=="held" and not calls,"fixture did not hold")
    prior,=wake.observe(db)
    if reserved:
        with db:
            s.event(db,time.time(),prior["cycle"],"result_call",dict(role="design"))
    now=time.time()
    cycle=begin(root,trigger="commissioning",now=now)["cycle_id"]
    event,=s.feedback_action(root,cycle,"inbox",now=now+1)["events"]
    s.feedback_action(root,cycle,"claim",event_id=event["id"],now=now+2)
    _,history,parent=design.context(root,db,event["source_key"])
    value=design.decision(proposed(),history,event["id"],cfg)
    key=cycle+":repair"
    s.reserve_review(root,cycle,key,"fixture",now=now+3)
    s.finish_review(root,cycle,key,"completed",now=now+4)
    review=dict(cycle=cycle,accepted=True,independent=True,reviewer="fresh-review",decision_sha256=digest(value),
                source_revision=cfg["revision"],source_manifest_sha256=digest(cfg["source_hashes"]),
                parent=parent,proposal=proposed(),review_event=key,builder_context="builder",reviewer_context="reviewer",
                tests_sha256=digest(wake.tests(value["specification"],lambda:None)))
    with pytest.raises(Discrepancy,match="independent repair"):
        s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+5)
    review["recovery_of"]=prior["cycle"]
    if reserved:
        with pytest.raises(Discrepancy,match="cannot replay"):
            s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+6)
    else:
        assigned=s.feedback_action(root,cycle,"resolve",value=value,review=review,now=now+6)
        require(assigned["successor"]==value["specification"]["id"] and wake.observe(db)==[prior] and not calls,
                "changed held result or reissued model")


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
    require("mcp_servers={}" in cmd and all("features."+name+"=false" in cmd for name in
            ("plugins","remote_plugin","unified_exec","code_mode_host","in_app_browser","multi_agent_v2",
             "multi_agent","skill_search","tool_suggest")),"optional tools still enabled")
    require("--ephemeral" in cmd and "read-only" in cmd and "features.shell_tool=false" in cmd and
            "--ignore-user-config" in cmd and "features.apps=false" in cmd,"unsafe model transport")
    events=[dict(type="thread.started",thread_id="fresh-session"),dict(type="turn.started"),
            dict(type="item.completed",item=dict(type="agent_message",text='{"answer":1}')),
            dict(type="turn.completed",usage=dict(input_tokens=5,output_tokens=3))]
    def parse(stream):return client.decode("\n".join(map(json.dumps,stream)).encode())
    require(parse(events)["reply"]=={"answer":1},"lost final response")
    progress=dict(type="todo_list",id="p",items=[dict(text="never retain plan text",completed=False)])
    steps=[dict(type="item."+verb,item=progress) for verb in ("started","updated","completed")]
    decoded=parse(events[:2]+steps+events[2:])
    require(decoded["reply"]=={"answer":1} and "never retain" not in json.dumps(decoded),"progress leaked")
    for invalid in (dict(progress,command="anything"),dict(progress,items=[{"text":123,"completed":True}]),
                    dict(progress,items=[{"text":"ignored","completed":True,"tool":"bad"}]),
                    dict(type="web_search"),dict(type="file_change"),dict(type="mcp_tool_call"),
                    dict(type="error"),dict(type="collab_tool_call"),dict(type="not-for-the-log")):
        with pytest.raises(Discrepancy,match="rejected Codex event") as rejected:
            parse(events[:2]+[dict(type="item.completed",item=invalid)]+events[2:])
        require("not-for-the-log" not in str(rejected.value),"unknown type leak")
    for stream in (events[:-1],events[:2]+events[2:3]+events[2:],events+[dict(type="error")],
                   events[:2]+[dict(type="item.started",item=dict(type="command_execution"))]+events[2:]):
        with pytest.raises(Discrepancy):
            parse(stream)


@pytest.mark.parametrize("fault",["exact","digest","review","timeout","unchanged","partial"])
def test_replacement_never_replays_an_incomplete_design(ledger,monkeypatch,fault):
    root,db,cfg,p,calls=ledger
    def legacy(*args):
        calls.append("legacy")
        raise Discrepancy("unexpected Codex tool activity" if fault!="timeout" else "Codex deadline")
    monkeypatch.setattr(client,"invoke",legacy)
    require(wake.run(root,db,cfg,p)=="held" and calls==["legacy"],"bad legacy control")
    old,=wake.observe(db)
    prior=old["cycle"]
    event,=feedback.pending(db)
    with db:
        if fault=="partial":
            db.execute("update model_invocations set ended=null,state='reserved' where event=?",(prior+":design",))
        if fault=="review":
            s.event(db,time.time(),prior,"result_call",dict(event=prior+":review"))
    if fault in ("partial","timeout","review"):
        with pytest.raises(Discrepancy):
            wake.rejected_design(db,prior,event["id"],event["source_key"])
        return
    binding=wake.rejected_design(db,prior,event["id"],event["source_key"])
    cycle=begin(root,trigger="commissioning",now=time.time())["cycle_id"]
    s.feedback_action(root,cycle,"claim",event_id=event["id"])
    claimed,=feedback.pending(db)
    cfg=dict(cfg,revision=("f"*40 if fault!="unchanged" else cfg["revision"]))
    _,history,parent=design.context(root,db,claimed["source_key"])
    value=design.decision(proposed(),history,claimed["id"],cfg)
    review=dict(cycle=cycle,recovery_of=prior,rejected_design_sha256=digest(binding) if fault!="digest" else "0"*64,
                builder_context="builder",reviewer_context="reviewer",replacement="new reviewed native experiment",
                source_revision=cfg["revision"],proposal=proposed(),parent=parent)
    if fault=="exact":
        wake.verify_repair(db,cycle,value,review,claimed)
    else:
        with pytest.raises(Discrepancy):
            wake.verify_repair(db,cycle,value,review,claimed)
    require(calls==["legacy"] and wake.observe(db)==[old],"replayed or mutated failed session")


@pytest.mark.parametrize("partial",[0,1])
def test_preflight_contrasts_filter_the_direction_of_implication(partial):
    a=design.intent
    program=dict(head=11,outer=36,seven=False,threes=4,positions=[1,2,3])
    base=dict(program=program,intervals=93,words=0,partial=partial,examples=[])
    inputs=design.contrasts([base])
    require(0<len(inputs)<=8 and len({probe.job_id(x["program"]) for x in inputs})==len(inputs),"unbounded or repeated suggestions")
    for x in inputs:
        require(a.check_reading(x["program"],x["reading"])["units_places"]==[144,143,142],"position drift")
        require(design.validate_proposal(dict(proposed(),**x),[base])==x["program"],"unscreened input")
    cases=[x['program'] for x in inputs]
    good,bad=(3,5) if partial else (5,3)
    require(dict(program,threes=good) in cases and dict(program,threes=bad) not in cases,"wrong divisor direction")
    require((dict(program,seven=True) in cases)==(not partial),"wrong direction for seven")
    require(json.loads(design.request_input(base,[base],{}).splitlines()[-1])['screened_contrasts']==inputs,"not in model input")
    with pytest.raises(Discrepancy):a.check_novelty(dict(program,threes=bad),[base])


def test_preflight_cross_geometry_examples_endpoints_and_size():
    a=design.intent
    def row(h,t,k,positions,partial=0,seven=False):
        return dict(program=dict(head=h,outer=h+t,seven=seven,threes=k,positions=positions),
                    intervals=1,words=0,partial=partial,examples=[])
    base=row(11,25,4,[1,2,3])
    earlier=row(11,26,4,[1,2,3])
    other=row(10,26,4,[1,2,3,4],seven=True)
    history=[earlier,other,base]
    opts=design.contrasts(history)
    require(not any(x['program']==earlier['program'] for x in opts),"old geometry reused")
    require(not any(x['program']==dict(other['program'],threes=3) for x in opts),"known exclusion suggested")
    require(not design.contrasts([base,dict(earlier,intervals=0),dict(other,intervals=0)]),"plateau ignored")
    for h in (1,12,16):
        for outer in range(36,39):
            for k in (0,1,5,6):
                if h==12 and outer==38 and k==0:continue
                state=row(h,outer-h,k,[1,152-outer])
                for x in design.contrasts([state]):
                    a.verify(dict(proposed(),**x),[state])
                    require(x["reading"]["units_places"]==a.reading(state["program"])["units_places"],"endpoint moved")
    examples=[dict(program=probe.SEED,intervals=1,partial=1,words=0,examples=[probe.classify(*probe.EXAMPLE,[])])]
    require(not design.contrasts(examples),"invented test in a census")
    sampled=examples+[row(12,26,3,[1],seven=True)]
    require(all(not a.sample_passes(opt["program"],probe.EXAMPLE) for opt in design.contrasts(sampled)),
            "already satisfied by retained example")
    extra=dict(base,filler=" "*(32000-len(design.request_input(base,history,{}).encode())+500))
    limited=design.request_input(extra,history,{})
    data=json.loads(limited.splitlines()[-1])
    require(len(limited.encode())<=32000 and data["verified"]==extra and data["prior"]==design.display_history(history)
            and len(data["screened_contrasts"])<len(opts),"trimmed required evidence")


@pytest.mark.parametrize("fault",["ok","charge","old_charge","source","parent","call","preflight","missing_dispatch",
                                   "old_call","missing_link","reading","extra_review","early","same_source",
                                   "manual_wrong","repeat","invalid_owner","wrong_prompt","wrong_log","old_tests",
                                   "reused_session","replayed_control","different_question","changed_hash"])
def test_one_reviewed_correction_of_an_implied_strengthening(ledger,monkeypatch,fault):
    root,db,cfg,p,calls=ledger
    # Exercise a genuine pair of simulated return cycles under the earlier input format.
    first=dict(probe.SEED,positions=[1],threes=2)
    def proposal(k):
        case=dict(first,threes=k)
        return dict(action="develop",program=case,reference=probe.job_id(probe.SEED if k==2 else first),
                    reading=design.intent.reading(case),contrast="joint" if k==2 else "threes",prediction="exclude",
                    if_excluded="carry",if_survives="extra_place",reason="ready")
    with monkeypatch.context() as patch:
        patch.setattr(design,"request_input",lambda row,past,parent,declined=None:design.original_input(row,past,parent))
        patch.setattr(wake,"review_prompt",lambda *args:wake.review_input(*args[:-1]))
        patch.setattr(wake,"admission_ballot",wake.review_schema)
        patch.setattr(wake,"check_ballot",wake.verify_vote)
        patch.setattr(sys.modules[__name__],"proposed",lambda:proposal(2))
        require(wake.run(root,db,cfg,p)=="assigned","earlier admission failed")
        initial,=wake.observe(db)
        job=probe.job_id(first)
        returned(root,job)
        cert=unseal(read(root/"results"/(job+".json")))["rows"][0]
        item=probe.classify(*probe.EXAMPLE,[1])
        require(not item[4],"example must fail selected digit")
        cert.update(examples=[item],intervals=1,residues=[0]*6+[1],records_sha256=digest([item]))
        register(root,job,cert)
        patch.setattr(sys.modules[__name__],"proposed",lambda:proposal(1))
        require(wake.run(root,db,cfg,p)=="held","implied strengthening admitted")
    require(wake.run(root,db,cfg,p)=="idle" and len(calls)==3,"model replay")
    prior=db.execute("select cycle from result_wakes where job=?",(job,)).fetchone()[0]
    cycle=begin(root,trigger="commissioning",now=time.time())["cycle_id"]
    e,=s.feedback_action(root,cycle,"inbox")["events"]
    s.feedback_action(root,cycle,"claim",event_id=e["id"])
    event,=feedback.pending(db)
    chosen=proposal(3)
    proof=wake.screened_replacement(root,db,cycle,prior,event["id"],chosen)
    _,history,parent=design.context(root,db,job)
    new=dict(cfg,revision="e"*40 if cfg['revision']!="e"*40 else "d"*40)
    value=design.decision(chosen,history,event["id"],new)
    review=dict(cycle=cycle,builder_context="operator",reviewer_context="fresh",source_revision=new["revision"],
            recovery_of=prior,screened_replacement=proof,proposal=chosen,parent=parent,
            replacement="new weaker divisor after an implied strengthening")
    old=initial['cycle']
    def change(which,modify):
        data=json.loads(db.execute("select detail from result_wakes where cycle=?",(which,)).fetchone()[0])
        modify(data)
        db.execute("update result_wakes set detail=? where cycle=?",(json.dumps(data),which))
    with db:
        if fault in ("charge","old_charge"):
            db.execute("update coordination set charged_seconds=0 where id=(select reservation from result_wakes where cycle=?)",
                       (prior if fault=="charge" else old,))
        if fault=="source":review["source_revision"]="f"*40
        if fault=="parent":review["parent"]={}
        if fault=="call":db.execute("update model_invocations set state='failed' where event=?",(prior+":design",))
        if fault=="preflight":db.execute("delete from result_preflights where cycle=?",(prior,))
        if fault=="missing_dispatch":db.execute("delete from events where kind='dispatch'")
        if fault=="old_call":db.execute("update model_invocations set state='interrupted' where event=?",(old+":design",))
        if fault=="missing_link":db.execute("delete from controller_reviews where cycle=?",(old,))
        if fault=="reading":change(prior,lambda x:x["design"]["reply"]["reading"].update(removed_factor=123))
        if fault=="extra_review":db.execute("insert into controller_reviews(event,cycle,created) values(?,?,?)",
                                             (prior+":review",prior,time.time()))
        if fault=="early":db.execute("update controller_runs set started=0 where id=?",(cycle,))
        if fault=="same_source":value['source_revision']=review["source_revision"]=cfg["revision"]
        if fault=="manual_wrong":review["reviewer_context"]=proof["held_session"]
        if fault=="repeat":review["proposal"]=proposal(1)
        if fault=="invalid_owner":db.execute("update feedback_events set owner=? where id=?",(prior,event["id"]))
        if fault=="wrong_prompt":change(prior,lambda x:x["design"].update(prompt_sha256="0"*64))
        if fault=="wrong_log":db.execute("delete from controller_events where cycle=? and kind='result_status'",(prior,))
        if fault=="old_tests":change(old,lambda x:x.update(tests=[]))
        if fault=="reused_session":change(prior,lambda x:x["design"].update(session="fixture-1"))
        if fault=="replayed_control":review["proposal"]=proposal(2)
        if fault=="different_question":review["proposal"]=proposal(4)
        if fault=="changed_hash":review["screened_replacement"]=dict(proof,evidence_sha256="0"*64)
    if fault=="ok":
        wake.verify_repair(db,cycle,value,review,event,root=root)
        require(len(calls)==3 and not db.execute("select 1 from jobs where state='queued'").fetchone(),"gate had side effects")
    else:
        with pytest.raises(Discrepancy):
            wake.verify_repair(db,cycle,value,review,event,root=root)


@pytest.mark.parametrize("fault",["success","hold","wrong_reading","wrong_hash","same_context","second_no",
    "same_key","same_places","reused_designer","reused_reviewer","quota","bad_test","drift","stop","interruption"])
def test_one_fresh_alternative(ledger,monkeypatch,fault):
    root,db,cfg,p,calls=ledger
    original=client.invoke
    old=proposed()
    new=proposed()
    new["program"]["head"]=10
    if fault=="same_key":
        new["program"]=dict(old["program"],positions=[3])
    if fault=="same_places":
        new["program"]=dict(old["program"],threes=2)
    if fault=="stop":
        new.update(action="stop",reason="proof")
    new["reading"]=design.intent.reading(new["program"])
    def invoke(prompt,schema,*args):
        info=original(prompt,schema,*args)
        reply=info["reply"]
        if len(calls)==2:
            reply.update(accepted=False,objection="redundant",verdict="private reviewer phrase")
            if fault=="hold": reply.update(objection="hold",issue="global")
            if fault=="wrong_reading": reply["reading"]["removed_factor"]=7
            if fault=="wrong_hash": reply["decision_sha256"]="e"*64
            if fault=="same_context": info["session"]="fixture-1"
            if fault=="drift": atomic(root/"config.json",dict(cfg,result_loop=0))
            if fault=="quota":monkeypatch.setattr(client,"probe",lambda **kw:dict(available(),ordinary_usage=False))
        if len(calls)==3:
            require("redundant" in prompt and "private reviewer phrase" not in prompt,"unsafe rejection feedback")
            if fault=="interruption":raise TimeoutError()
            info["reply"]=new
            if fault=="reused_designer": info["session"]="fixture-2"
        if len(calls)==4:
            reply["reading"]=new["reading"]
            if fault=="second_no": reply.update(accepted=False,objection="weak_comparison")
            if fault=="reused_reviewer":info["session"]="fixture-1"
        info["response_sha256"]=digest(info["reply"])
        return info
    monkeypatch.setattr(client,"invoke",invoke)
    if fault=="bad_test":
        tests=wake.tests
        def fail(spec,watch):
            if len(calls)==3:raise Discrepancy("alternative checks failed")
            return tests(spec,watch)
        monkeypatch.setattr(wake,"tests",fail)
    state=wake.run(root,db,cfg,p)
    row,=db.execute("select * from result_wakes").fetchall()
    d=json.loads(row["detail"])
    queued=[r[0] for r in db.execute("select id from jobs where state='queued' order by id")]
    if fault=="success":
        target=probe.job_id(new["program"])
        require(state=="assigned" and queued==[target,target+"-verify"] and len(calls)==4,str(d.get("diagnostic")))
        require(d["review"]["declined_sha256"]==digest(d["declined"]) and
                d["declined"]["reviewer"]["reply"]["accepted"] is False and
                d["reviewer"]["reply"]["accepted"] is True,"both votes required")
        require(d["tests"]!=d["declined"]["tests"] and d["review"]["review_event"]==row["cycle"]+":alternative:review",
                "wrong acceptance")
        require(wake.since_review(db)[-1]["declined_comparison"]["program"]==old["program"],"hidden veto")
        require(db.execute("select count(*) from controller_reviews where cycle=?",(row["cycle"],)).fetchone()[0]==2,
                "review count")
    else:
        require(state==("stopped" if fault=="stop" else "held") and not queued,"unsafe fallback")
        if fault in ("hold","wrong_reading","wrong_hash","same_context","quota","drift"):
            require(len(calls)==2,"retried unsafe vote")
        if fault=="second_no": require(len(calls)==4 and d["declined"],"unbounded rejection")
    require(not db.execute("select 1 from model_invocations where ended is null").fetchone() and
            not db.execute("select 1 from coordination where ended is null").fetchone(),"open reservation")
    require(wake.run(root,db,cfg,p)=="idle","replayed input")


def test_interrupted_alternative_keeps_decline_and_charge(ledger,monkeypatch):
    root,db,cfg,p,calls=ledger
    wake.schema(db)
    entry=wake.eligible(root,db,cfg,p,time.time())
    cycle,_=wake.start(db,cfg,p,entry)
    wake.claim_result(db,cycle,entry,dict(role="design",phase="read_complete"))
    key=cycle+":alternative:design"
    with pytest.raises(Discrepancy,match="missing recorded"):
        wake.campaign.reserve_model(db,key,"design","fixture",wake.MECHANISM)
    with db:
        db.execute("update result_wakes set detail=? where cycle=?",
                   (json.dumps(dict(declined={"retained":"initial receipt"})),cycle))
    wake.campaign.reserve_model(db,key,"design","fixture",wake.MECHANISM)
    import psutil
    monkeypatch.setattr(psutil,"pid_exists",lambda pid:False)
    require(wake.run(root,db,cfg,p)=="idle" and not calls,"alternative replay")
    require(db.execute("select state from model_invocations where event=?",(key,)).fetchone()[0]=="interrupted"
            and json.loads(db.execute("select detail from result_wakes where cycle=?",(cycle,)).fetchone()[0])
                ["declined"]["retained"]=="initial receipt"
            and db.execute("select charged_seconds from coordination where outcome='result:interrupted'")
                .fetchone()[0]>=wake.RESERVATION,"interruption evidence lost")


@pytest.mark.parametrize("case",["comparison","interpretation","premise","global","uncertain","wrong_accept",
    "malformed","mismatch","same_contrast","same_program","second_hold","tamper","pause","quota"])
def test_investigate_hold_without_reopening(ledger,monkeypatch,case):
    root,db,cfg,p,calls=ledger
    require(wake.run(root,db,cfg,p)=="assigned","initial fixture")
    base=proposed()["program"]
    ref=probe.job_id(base)
    returned(root,ref)
    held=dict(base,head=10,positions=[3,8])
    other=dict(base,threes=4)
    if case=="same_contrast":other=dict(base,head=9,positions=[4,9])
    if case=="same_program":other=held
    real=client.invoke
    def invoke(prompt,*args):
        result=real(prompt,*args)
        turn=len(calls)
        if turn in (3,5):
            c=held if turn==3 else other
            result["reply"]=dict(proposed(),reference=ref,program=c,contrast=design.intent.contrast(base,c),
                                 reading=design.intent.reading(c))
        if turn==4:
            vote=result["reply"]
            vote.update(accepted=False,objection="proposal_hold",issue="comparison",verdict="private disputed text")
            if case in ("premise","interpretation"):vote["issue"]=case
            if case=="global":vote.update(objection="hold",issue="global")
            if case=="uncertain":vote.update(issue="global")
            if case=="wrong_accept":vote.update(accepted=True,issue="none",objection="none")
            if case in ("interpretation","wrong_accept","mismatch"):vote["reading"]["removed_factor"]=567
            if case=="malformed":vote.update(issue="interpretation",reading=dict(removed_factor=True,units_places=[1]))
            if case=="pause":runner.set_control(db,paused=1)
            if case=="quota":monkeypatch.setattr(client,"probe",lambda **kw:dict(available(),ordinary_usage=False))
        if turn in (5,6):
            require("private disputed text" not in prompt and "reference_reading" in prompt,
                    "must pass only structured evidence")
        if turn==6:
            result["reply"]["reading"]=design.intent.reading(other)
            if case=="second_hold":result["reply"].update(accepted=False,objection="proposal_hold",issue="premise")
            if case=="tamper":
                with db:
                    saved=json.loads(db.execute("select detail from result_wakes where state='running'").fetchone()[0])
                    saved["declined"]["diagnosis"]["issue"]="premise"
                    db.execute("update result_wakes set detail=? where state='running'",(json.dumps(saved),))
        result["response_sha256"]=digest(result["reply"])
        return result
    monkeypatch.setattr(client,"invoke",invoke)
    outcome=wake.run(root,db,cfg,p)
    item=db.execute("select * from result_wakes where job=?",(ref,)).fetchone()
    data=json.loads(item["detail"])
    queued={q[0] for q in db.execute("select id from jobs where state='queued'")}
    require(not db.execute("select 1 from jobs where id=?",(probe.job_id(held),)).fetchone(),"overrode hold")
    if case in wake.LOCAL_ISSUES:
        require(outcome=="assigned" and len(calls)==6 and queued=={probe.job_id(other),probe.job_id(other)+"-verify"},
                str(data.get("diagnostic")))
        first=data["declined"]
        source,history,parent=design.context(root,db,ref)
        wake.verify_decline(db,item["cycle"],first,source,history,parent,item["event"],cfg)
        admitted=design.decision(data["design"]["reply"],history,item["event"],cfg)
        wake.verify_pair(db,item["cycle"]+":alternative",data,admitted,source,history,parent,first)
        require(probe.job_id(held) not in wake.prior_vetoes(db,ref),"self-veto on replay")
        audit=first["diagnosis"]
        require(first["reviewer"]["reply"]["accepted"] is False and audit["issue"]==case
                and audit["disposition"]=="held" and audit["contrast"]=="partition"
                and audit["reference_reading"]==audit["proposed_reading"]==design.intent.reading(base)
                and digest(first)==data["review"]["declined_sha256"]
                and probe.job_id(held) in wake.prior_vetoes(db),"lost hold")
        require(len({v[k]["session"] for v in (first,data) for k in ("design","reviewer")})==4
                and [r["optimized"] for r in data["tests"]]==[False,True],"missing independent tests")
    else:
        require(outcome=="held" and not queued and len(calls)<=6,"unsafe dispatch")
    require(wake.run(root,db,cfg,p)=="idle","duplicate consumption")
