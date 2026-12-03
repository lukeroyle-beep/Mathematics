"""Continuation fault tests; checks use explicit exceptions, including python -O."""
import copy
import time
from pathlib import Path
import pytest
import campaign
import runner
from common import atomic,digest,envelope,read,require,Discrepancy
from test_programme import runtime,stub_monitor


def enable(root,db):
    config=read(root/"config.json");config["revision"]="a"*40
    config["campaign_enabled"]=True
    atomic(root/"config.json",config);campaign.schema(db)
    with db:db.execute("update jobs set state='verified'")
    return config


def finish(root,db,job,*,actual=False,coprime=True,obstruction="class_miss",depth=None,root5=2000,k=600):
    # Fixture of already verified pair: scheduler test, not mathematical acceptance.
    row={"a":int(job.split('-')[-1]),"actual":actual,"coprime":coprime,"obstruction":obstruction,"first_failed_depth":depth,"root5":root5,"k":k,
         "outcome":"unresolved_depth_cap" if actual and depth is None else "excluded" if actual else "class_miss"}
    cert=envelope({"rows":[row]});receipt=envelope({"certificate_sha256":cert["sha256"]})
    atomic(root/"results"/(job+".json"),cert);atomic(root/"results"/(job+"-verify.json"),receipt)
    with db:
        db.execute("update jobs set state='verified',result_hash=? where id=?",(digest(cert),job))
        db.execute("update jobs set state='verified',result_hash=? where dependency=?",(digest(receipt),job))


def test_successive_refill_and_restart(runtime):
    root,db,_=runtime;config=enable(root,db)
    first=campaign.replenish(root,db,config)
    require(len(first)==6,"initial refill")
    require(campaign.replenish(root,db,config)==[],"duplicate wake")
    for job in first[:4]:finish(root,db,job)
    require(campaign.replenish(root,db,config)==[],"refilled before fewer than two")
    finish(root,db,first[4]);db.close();db=runner.connect(root)
    second=campaign.replenish(root,db,config)
    require(len(second)==5 and not set(first)&set(second),"successive refill")
    require(db.execute("select count(distinct fingerprint) from campaign_assignments").fetchone()[0]==11,"spec dedup")
    require(db.execute("select count(*) from jobs where role='verify' and state='queued'").fetchone()[0]==6,"verification dependencies")


def test_orphan_spec_and_tamper(runtime):
    root,db,_=runtime;config=enable(root,db)
    spec=campaign.make_spec(1609,config);atomic(root/"specs"/(spec["id"]+".json"),spec)
    require(len(campaign.replenish(root,db,config))==6,"recover orphan")
    for field,value in (("command","rm -rf x"),("reservation_seconds",1),("template","other"),("parameters",{"values":[1610]}),("id","renamed")):
        bad=copy.deepcopy(spec);bad[field]=value
        with pytest.raises(Discrepancy):campaign.validate_generated(bad)


def test_verification_required_and_false_receipt(runtime):
    root,db,_=runtime;config=enable(root,db);jobs=campaign.replenish(root,db,config)
    with db:db.execute("update jobs set state='completed-unverified' where id=?",(jobs[0],))
    campaign.replenish(root,db,config)
    require(db.execute("select assessed from campaign_assignments where job=?",(jobs[0],)).fetchone()[0]==0,"unverified assessed")
    finish(root,db,jobs[0]);atomic(root/"results"/(jobs[0]+"-verify.json"),envelope({"certificate_sha256":"fake"}))
    with pytest.raises(Discrepancy):campaign.replenish(root,db,config)


def test_agreement_retires_and_trigger_deduplicates(runtime):
    root,db,_=runtime;config=enable(root,db);jobs=campaign.replenish(root,db,config)
    finish(root,db,jobs[0],actual=True,obstruction="depth_five_agreement",root5=10,k=10)
    campaign.replenish(root,db,config)
    for _ in range(4):campaign.replenish(root,db,config)
    require(db.execute("select count(*) from reasoning_requests").fetchone()[0]==1,"duplicate model request")
    require(db.execute("select count(*) from jobs where state='queued'").fetchone()[0]==0,"obsolete pending work executed")


def test_novelty_plateau_stops(runtime):
    root,db,_=runtime;config=enable(root,db)
    for _ in range(14):
        campaign.replenish(root,db,config)
        row=db.execute("select j.id from jobs j join campaign_assignments a on a.job=j.id where j.state='queued' order by a.input limit 1").fetchone()
        if row:finish(root,db,row[0])
    campaign.replenish(root,db,config)
    require("twelve" in campaign.values(db)["retired"],"plateau not retired")


def test_pauses_preserved(runtime,monkeypatch):
    root,db,_=runtime;enable(root,db);stub_monitor(monkeypatch)
    runner.set_control(db,paused=1,reason="operator or health hold")
    result=runner.dispatch(root)
    require(result["paused"] and result["reason"]=="operator or health hold","pause cleared")
    require(db.execute("select count(*) from campaign_assignments").fetchone()[0]==0,"refilled while paused")


def test_native_review_accounting_and_launch_boundary(runtime):
    root,db,_=runtime;enable(root,db);now=time.time()
    require(campaign.MODEL_LIMITS["weekly_account_reserve_percent"] == 0, "waived reserve retained")
    require("native Codex controller: not_observed" == campaign.summary(db)["reasoning"], "misleading model status")
    with pytest.raises(Discrepancy,match="unsupported model launch"):
        campaign.reserve_model(db,"background","design","observed-model","codex exec",now=now)
    campaign.reserve_model(db,"one","design","observed-model","interactive subagent",interactive=True,now=now)
    with pytest.raises(Discrepancy):campaign.reserve_model(db,"two","review","m","x",interactive=True,now=now)
    with db:db.execute("update model_invocations set ended=?,state='completed' where event='one'",(now+1,))
    db.close();db=runner.connect(root)
    with pytest.raises(Discrepancy):campaign.reserve_model(db,"one","design","m","x",interactive=True,now=now+2)
    campaign.reserve_model(db,"two","review","m","x",interactive=True,now=now+2)
    with db:db.execute("update model_invocations set ended=?,state='failed' where event='two'",(now+3,))
    # Native standing review is not trapped behind the superseded 2/day,4/week cap.
    for index in range(3,8):
        event="native-"+str(index)
        campaign.reserve_model(db,event,"review","m","native_codex_heartbeat_review",now=now+index*2)
        with db:db.execute("update model_invocations set ended=?,state='completed' where event=?",(now+index*2+1,event))
    require(db.execute("select count(*) from model_invocations").fetchone()[0]==7,"review history missing")


def test_unreconciled_review_and_compute_reservations(runtime):
    root,db,_=runtime;enable(root,db);now=time.time()
    with db:
        db.execute("insert into model_invocations values ('unresolved','review',?,null,'reserved','m','native_codex_heartbeat_review')",(now-90000,))
        db.execute("insert into coordination(started,charged_seconds,outcome) values (?,1800,'crashed')",(now-90000,))
    with pytest.raises(Discrepancy,match="unreconciled"):campaign.reserve_model(db,"new","review","m","native_codex_heartbeat_review",now=now)
    require(runner.usage(db,now)==1800,"unclosed coordination reservation expired")


def test_increment_independent_arithmetic_and_forgery():
    from experiments import increment
    from verifiers import check_increment
    for a in (37,43):
        row=increment(a);check_increment(a,row,lambda:None)
        bad=copy.deepcopy(row);bad["k"]+=1
        with pytest.raises(Discrepancy):check_increment(a,bad,lambda:None)


def test_retained_deep_and_wrong_increment_controls(monkeypatch):
    import experiments,verifiers
    # Reuse independently certified representatives: this checks the NEW root
    # arithmetic without repeating their costly ternary construction.
    path=Path(__file__).parents[1]/"five-seven/power-three-carry/certificates.json"
    rows=read(path)["rows"]
    for retained in (r for r in rows if r["a"] in (1231,1579)):
        positions={retained["a"]:retained["s_a"],retained["b"]:retained["s_b"]}
        monkeypatch.setattr(experiments,"representative",lambda a,t:positions[a])
        monkeypatch.setattr(verifiers,"recover_from_blocks",lambda a,t:positions[a])
        row=experiments.increment(retained["a"])
        verifiers.check_increment(retained["a"],row,lambda:None)
        require(row["root5"]==retained["j_5"] and row["k"]==retained["k"]
                and row["first_failed_depth"]==retained["first_fail_depth"],"retained deep control changed")


def test_immutable_source_enforced(runtime):
    root,db,_=runtime;config=read(root/"config.json")
    config["source_hashes"]["runner.py"]="0"*64
    with pytest.raises(Discrepancy,match="snapshot"):runner.snapshot_check(config)


def test_review_activation_gate(tmp_path):
    import activate
    (tmp_path/"runner.py").write_text("# fixture\n")
    review={"accepted":True,"independent":True,"tests_passed":True,"optimized_tests_passed":True,
            "executable_manifest":activate.executable_manifest(tmp_path)}
    activate.validate_review(review,tmp_path)
    (tmp_path/"runner.py").write_text("# changed\n")
    with pytest.raises(Discrepancy,match="exact executable"):activate.validate_review(review,tmp_path)
    review["executable_manifest"]=activate.executable_manifest(tmp_path);review["independent"]=False
    with pytest.raises(Discrepancy,match="independent"):activate.validate_review(review,tmp_path)


def test_peer_lock_and_orphan_ownership(tmp_path,monkeypatch):
    import exclusive,fcntl
    base=tmp_path/"peer";root=base/"pdac-standing-v2";root.mkdir(parents=True)
    lock=root/"cycle.lock";lock.write_text("")
    for name in ("dispatcher.lock","worker.lock"):(root/name).write_text("")
    monkeypatch.setattr(exclusive,"peer_processes",lambda base:[])
    with lock.open("r") as held:
        fcntl.flock(held,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with exclusive.peer_guard(base) as available:require(not available,"peer lock ignored")
    monkeypatch.setattr(exclusive,"peer_processes",lambda base:[12345])
    with exclusive.peer_guard(base) as available:
        require(available is None,"live peer process admitted work")
    monkeypatch.setattr(exclusive,"peer_processes",lambda base:[])
    with exclusive.peer_guard(base) as available:
        require(bool(available),"exited peer prevented later admission")
    def unknown(base):raise Discrepancy("unmeasurable same-user process ownership")
    monkeypatch.setattr(exclusive,"peer_processes",unknown)
    with pytest.raises(Discrepancy,match="unmeasurable"):
        with exclusive.peer_guard(base):pass


def test_queued_provenance_blocks_cutover(runtime):
    import activate
    root,db,_=runtime
    with pytest.raises(Discrepancy,match="queued"):activate.validate_pending(db)
    config=enable(root,db);activate.validate_pending(db)
    campaign.replenish(root,db,config)
    with pytest.raises(Discrepancy,match="queued"):activate.validate_pending(db)


def test_recovered_group_survives_leader_exit(runtime,monkeypatch):
    root,db,_=runtime
    _,attempt=runner.claim(db)
    with db:db.execute("update attempts set process_group=123456 where id=?",(attempt,))
    require(runner.recover(db,root),"stale attempt not recovered")
    require("123456" in runner.control(db)["cleanup_groups"],"ownership forgotten")
    runner.set_control(db,paused=0,stop=0)  # an explicit resume is not cleanup proof
    stub_monitor(monkeypatch)
    monkeypatch.setattr(runner,"group_alive",lambda group: group==123456)
    result=runner.dispatch(root)
    require(result["paused"] and "descendant ownership" in result["reason"],"orphan admitted after resume")


def test_peer_lock_inherited_after_parent_exit(tmp_path):
    import fcntl,subprocess,sys,os,signal
    base=tmp_path/"peer";root=base/"pdac-standing-v2";root.mkdir(parents=True)
    for name in ("cycle.lock","dispatcher.lock","worker.lock"):(root/name).write_text("")
    # Intermediate parent exits with os._exit, leaving only its child holding
    # the inherited file descriptions. No production processes are involved.
    code="""import exclusive,subprocess,sys,os
from pathlib import Path
exclusive.peer_processes=lambda base:[]
with exclusive.peer_guard(Path(sys.argv[1])) as fds:
 p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(10)'],pass_fds=fds,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 Path(sys.argv[2]).write_text(str(p.pid))
 os._exit(0)
"""
    pidfile=tmp_path/"child.pid"
    subprocess.run([sys.executable,"-B","-c",code,str(base),str(pidfile)],cwd=Path(__file__).parent,check=True,timeout=5)
    pid=int(pidfile.read_text())
    try:
        with (root/"cycle.lock").open("r") as stream:
            with pytest.raises(BlockingIOError):fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
    finally:
        os.killpg(pid,signal.SIGTERM)
        deadline=time.monotonic()+5
        while runner.group_alive(pid) and time.monotonic()<deadline:time.sleep(.01)
        require(not runner.group_alive(pid),"fixture descendant survived cleanup")


def test_domain_exhaustion_is_not_endpoint_extension(runtime):
    root,db,_=runtime;config=enable(root,db)
    with db:
        for a in range(1609,1802,6):
            spec=campaign.make_spec(a,config)
            db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values (?,?,?,'compute','verified')",(spec["id"],spec["id"],digest(spec)))
            db.execute("insert into campaign_assignments values (?,?,?,?,1)",(campaign.scientific_key(a),spec["id"],campaign.TEMPLATE,a))
    require(campaign.replenish(root,db,config)==[],"domain extended")
    require("domain exhausted" in campaign.values(db)["retired"],"no domain blocker")


def test_status_probe_interruption_cleans_descendant(tmp_path):
    import subprocess,sys,os,signal
    fake=tmp_path/"fake-codex";pidfile=tmp_path/"probe-child.pid"
    fake.write_text("#!"+sys.executable+"\nfrom pathlib import Path\nimport os,time\nPath("+repr(str(pidfile))+").write_text(str(os.getpid()))\ntime.sleep(30)\n")
    fake.chmod(0o700)
    code="import model_route; model_route.probe("+repr(str(fake))+")"
    parent=subprocess.Popen([sys.executable,"-B","-c",code],cwd=Path(__file__).parent,start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    child=None
    try:
        deadline=time.monotonic()+5
        while not pidfile.exists() and time.monotonic()<deadline:time.sleep(.01)
        require(pidfile.exists(),"probe fixture failed to start")
        child=int(pidfile.read_text())
        require(os.getpgid(child)==parent.pid,"probe escaped supervising group")
        runner.terminate_group(parent)
        require(not runner.group_alive(parent.pid),"probe descendant survived parent interruption")
    finally:
        if child:
            try:os.kill(child,signal.SIGKILL)
            except ProcessLookupError:pass
        if parent.poll() is None:runner.terminate_group(parent)


def test_status_reports_only_verified_linked_science(runtime):
    root,db,_=runtime;config=enable(root,db);jobs=campaign.replenish(root,db,config)
    require(campaign.summary(db,root)["verified_results"]==[],"unverified result reported")
    finish(root,db,jobs[0],actual=True,root5=10,k=10,obstruction="depth_five_agreement")
    results=campaign.summary(db,root)["verified_results"]
    require(len(results)==1 and results[0]["a"]==1609 and results[0]["outcome"]=="unresolved_depth_cap","unresolved status promoted")
    atomic(root/"results"/(jobs[0]+"-verify.json"),envelope({"certificate_sha256":"false"}))
    with pytest.raises(Discrepancy,match="integrity"):campaign.summary(db,root)
