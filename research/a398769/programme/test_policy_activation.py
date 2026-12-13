"""Policy cutover tests use isolated files/SQLite and a fake service manager."""
import contextlib
import copy
from pathlib import Path
import plistlib
import shutil
import sqlite3

import pytest
import activate
import campaign
import runner
from common import atomic,digest,file_hash,read,require,Discrepancy


@pytest.fixture
def migration(tmp_path,monkeypatch):
    root=tmp_path/"runtime";root.mkdir()
    for name in ("specs","results","checkpoints","migrations","snapshots"):(root/name).mkdir()
    source=tmp_path/"candidate";source.mkdir()
    previous=root/"snapshots"/activate.POLICY_PREDECESSOR;previous.mkdir()
    for name in activate.snapshot_files(activate.SOURCE):
        shutil.copyfile(activate.SOURCE/name,source/name)
        shutil.copyfile(activate.SOURCE/name,previous/name)
    old={"revision":activate.POLICY_PREDECESSOR,"source":str(previous),
         "source_hashes":activate.snapshot_files(previous),"environment":{"test":"isolated"},
         "model_lane":"blocked_launch_integration_unimplemented"}
    monkeypatch.setattr(activate,"POLICY_PREDECESSOR_MANIFEST",digest(old["source_hashes"]))
    atomic(root/"config.json",old)
    db=runner.connect(root);runner.schema(db);campaign.schema(db)
    for a,state in ((1609,"verified"),(1627,"queued"),(1633,"queued"),(1639,"queued")):
        spec=campaign.make_spec(a,old);atomic(root/"specs"/(spec["id"]+".json"),spec)
        for role in ("compute","verify"):
            ident=spec["id"]+("-verify" if role=="verify" else "")
            result_hash=None
            if state=="verified":
                result={"retained":"historical evidence", "job":ident}
                atomic(root/"results"/(ident+".json"),result);result_hash=digest(result)
            db.execute("insert into jobs(id,spec_id,spec_hash,role,dependency,state,attempts,result_hash) values (?,?,?,?,?,?,?,?)",
                       (ident,spec["id"],digest(spec),role,spec["id"] if role=="verify" else None,state,
                        1 if state=="verified" and role=="compute" else 0,result_hash))
        db.execute("insert into campaign_assignments values (?,?,?,?,?)",
                   (campaign.scientific_key(a),spec["id"],campaign.TEMPLATE,a,1 if state=="verified" else 0))
    db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values ('increment-1609',1,2,1,'closed')")
    db.execute("insert into model_invocations values ('retained','review',1,2,'completed','model','interactive')")
    db.execute("insert into reasoning_requests values ('retained-request',1,'finite question','paused_allowance_unprotected','retained evidence')")
    db.commit();runner.set_control(db,paused=1,stop=0,reason="existing health pause",published_revision=old["revision"])
    (root/"control").write_text("retained control\n")
    plist={"Label":activate.LABEL,"ProgramArguments":["old","dispatch"],"StartInterval":900}
    (root/(activate.LABEL+".plist")).write_bytes(plistlib.dumps(plist))
    home=tmp_path/"home";(home/"Library/LaunchAgents").mkdir(parents=True)
    shutil.copyfile(root/(activate.LABEL+".plist"),home/"Library/LaunchAgents"/(activate.LABEL+".plist"))
    monkeypatch.setattr(Path,"home",classmethod(lambda cls:home))
    return root,db,old,source


def table(db,name):
    return [dict(r) for r in db.execute("select * from "+name)]


def fake_activation(migration,monkeypatch,*,fail_spec=False):
    root,db,old,source=migration
    monkeypatch.setattr(activate,"SOURCE",source)
    original_review=activate.validate_review;original_source=activate.validate_policy_source
    monkeypatch.setattr(activate,"validate_review",lambda review:original_review(review,source))
    monkeypatch.setattr(activate,"validate_policy_source",lambda config:original_source(config,source))
    monkeypatch.setattr(activate,"peer_guard",lambda:contextlib.nullcontext(True))
    monkeypatch.setattr(runner,"environment",lambda:old["environment"])
    revision="b"*40
    def git(argv,**kwargs):
        args=argv[3:]
        return ({("status","--porcelain"):"",("rev-parse","HEAD"):revision,
                 ("branch","--show-current"):activate.BRANCH,
                 ("ls-remote","origin","refs/heads/"+activate.BRANCH):revision+"\tref"}[tuple(args)])
    monkeypatch.setattr(activate.subprocess,"check_output",git)
    launches=[]
    monkeypatch.setattr(activate.subprocess,"run",lambda argv,**kwargs:launches.append(argv))
    if fail_spec:
        real_atomic=activate.atomic
        def fail(path,value):
            if Path(path)==root/"specs/increment-1633.json":raise OSError("injected second spec write failure")
            return real_atomic(path,value)
        monkeypatch.setattr(activate,"atomic",fail)
    review=root/"review.json";models=root/"models.json"
    import mixed_intervals as mixed
    config=dict(old,revision=revision,source_hashes=activate.snapshot_files(source))
    specs=[mixed.make_spec(155,config),mixed.make_spec(157,config),mixed.make_spec(157,config,omit_seven=True)]
    atomic(review,{"accepted":True,"independent":True,"executable_manifest":activate.executable_manifest(source),
                   "source_revision":revision, "source_manifest_sha256":digest(config["source_hashes"]),
                   "interval_specs":{s["id"]:digest(s) for s in specs},
                   "result_contract":activate.result_contract(config),
                   "tests_passed":True,"optimized_tests_passed":True})
    atomic(models,{"calls":[]})
    return review,models,launches


@pytest.mark.parametrize("field", ["source_revision","source_manifest_sha256","interval_specs","replay47_native_sha256","result_contract"])
def test_activation_rejects_unbound_numerical_release(migration,monkeypatch,field):
    root,db,old,source=migration
    path,models,launches=fake_activation(migration,monkeypatch)
    atomic(path,dict(read(path),**{field:"changed"}))
    with pytest.raises(Discrepancy,match="review"):
        activate.activate(path,models,root,migrate_unstarted=True)
    require(not launches and read(root/"config.json")==old and not list((root/"migrations").iterdir()),
            "unreviewed migration attempted")


def test_default_still_rejects_queued(migration,monkeypatch):
    root,db,old,_=migration
    review,models,launches=fake_activation(migration,monkeypatch)
    with pytest.raises(Discrepancy,match="queued work"):
        activate.activate(review,models,root)
    require(not launches and read(root/"config.json")==old,"default activation mutated runtime")


@pytest.mark.parametrize("change",["worker","science","schema","predecessor","snapshot"])
def test_policy_migration_rejects_source_drift(migration,change):
    root,db,old,source=migration
    activate.validate_policy_source(old,source)
    if change=="worker":(source/"worker.py").write_text("raise RuntimeError('changed')\n")
    elif change in ("science","schema"):
        path=source/"campaign.py";text=path.read_text()
        text=text.replace("DOMAIN = (1609, 1801, 6)","DOMAIN = (1609, 1807, 6)") if change=="science" else text.replace("def schema(db):","def schema(db):\n    raise RuntimeError('changed')")
        path.write_text(text)
    elif change=="predecessor":old["revision"]="c"*40
    else:(Path(old["source"])/"README.md").write_text("altered predecessor")
    with pytest.raises(Discrepancy):activate.validate_policy_source(old,source)


@pytest.mark.parametrize("change",["running","incomplete","completed-unverified","attempt_count","retry","attempt_record",
                                  "checkpoint","result","hash","provenance","missing_verifier","assessed"])
def test_started_or_changed_pair_refused(migration,change):
    root,db,old,_=migration;ident="increment-1627"
    if change in ("running","incomplete","completed-unverified"):
        db.execute("update jobs set state=? where id=?",(change,ident))
    elif change=="attempt_count":db.execute("update jobs set attempts=1 where id=?",(ident,))
    elif change=="retry":db.execute("update jobs set transient_retries=1 where id=?",(ident,))
    elif change=="attempt_record":db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values (?,1,2,1,'closed')",(ident,))
    elif change in ("checkpoint","result"):atomic(root/({"checkpoint":"checkpoints","result":"results"}[change])/(ident+".json"),{})
    elif change=="hash":db.execute("update jobs set spec_hash='changed' where id=?",(ident,))
    elif change=="provenance":
        spec=read(root/"specs"/(ident+".json"));spec["provenance"]["revision"]="c"*40
        atomic(root/"specs"/(ident+".json"),spec)
        db.execute("update jobs set spec_hash=? where spec_id=?",(digest(spec),ident))
    elif change=="missing_verifier":db.execute("delete from jobs where id=?",(ident+"-verify",))
    else:db.execute("update campaign_assignments set assessed=1 where job=?",(ident,))
    db.commit()
    with pytest.raises(Discrepancy):activate.unstarted_plan(root,db,old)


def test_policy_activation_preserves_evidence_and_pauses(migration,monkeypatch):
    root,db,old,_=migration
    before={name:table(db,name) for name in ("jobs","attempts","model_invocations","campaign_assignments","control","reasoning_requests")}
    retained={p.relative_to(root):p.read_bytes() for p in (root/"results").iterdir()}
    retained[Path("specs/increment-1609.json")]=(root/"specs/increment-1609.json").read_bytes()
    specs={p.name:p.read_bytes() for p in (root/"specs").iterdir()}
    review,models,launches=fake_activation(migration,monkeypatch)
    activate.activate(review,models,root,migrate_unstarted=True)
    config=read(root/"config.json")
    require(config["subscription_reserve_percent"]==0 and config["model_lane"]=="native_codex_heartbeat","policy not applied")
    for name in ("attempts","model_invocations","campaign_assignments"):
        require(table(db,name)==before[name],"retained ledger changed: "+name)
    for path,content in retained.items():require((root/path).read_bytes()==content,"completed evidence changed")
    for row in table(db,"jobs"):
        expected=next(r for r in before["jobs"] if r["id"]==row["id"])
        if row["state"]=="queued":
            spec=read(root/"specs"/(row["spec_id"]+".json"))
            require(spec==campaign.make_spec(spec["parameters"]["values"][0],config),"queued provenance not rebound")
            expected=dict(expected,spec_hash=digest(spec))
        require(row==expected,"job history changed")
    for key in ("paused","stop","reason"):
        require(runner.control(db)[key]==next(x["value"] for x in before["control"] if x["key"]==key),"pause changed")
    require(table(db,"reasoning_requests")==[dict(before["reasoning_requests"][0],state="awaiting_native_controller")],"request identity or evidence changed")
    backup=next((root/"migrations").iterdir())
    require({p.name:p.read_bytes() for p in (backup/"specs-before").iterdir()}==specs,"spec backup incomplete")
    saved=sqlite3.connect(backup/"state-before.sqlite3");saved.row_factory=sqlite3.Row
    require(table(saved,"jobs")==before["jobs"] and table(saved,"model_invocations")==before["model_invocations"],"database backup changed")
    saved.close()
    require(read(backup/"journal.json")["phase"]=="registered" and [x[1] for x in launches]==["bootout","bootstrap"],"cutover registration missing")


def test_partial_spec_failure_pauses_and_retains_recovery(migration,monkeypatch):
    root,db,old,_=migration
    before={name:table(db,name) for name in ("jobs","attempts","model_invocations")}
    specs={p.name:p.read_bytes() for p in (root/"specs").iterdir()}
    review,models,launches=fake_activation(migration,monkeypatch,fail_spec=True)
    with pytest.raises(OSError,match="injected second spec"):
        activate.activate(review,models,root,migrate_unstarted=True)
    require([x[1] for x in launches]==["bootout"],"incomplete service restarted")
    require(runner.control(db)["paused"]=="1" and runner.control(db)["stop"]=="1","incomplete migration not held")
    for name,rows in before.items():require(table(db,name)==rows,"partial migration changed ledger")
    require(read(root/"config.json")==old,"configuration advanced after failed rebind")
    backup=next((root/"migrations").iterdir());journal=read(backup/"journal.json")
    require(journal["phase"]=="incomplete" and journal["recovery_required"] and len(journal["unstarted_rebind"])==3,"failure journal incomplete")
    require({p.name:p.read_bytes() for p in (backup/"specs-before").iterdir()}==specs,"rollback specs missing")
    require((root/"specs/increment-1627.json").read_bytes()!=specs["increment-1627.json"],"fault did not exercise partial file mutation")
    require((root/"specs/increment-1609.json").read_bytes()==specs["increment-1609.json"],"completed spec changed on failure")


def test_exact_legacy_timeout_adopted_without_bypassing_health(migration,monkeypatch):
    root,db,old,_=migration
    reason="TimeoutExpired: Command '['/Applications/VirtualBox.app/Contents/MacOS/VBoxManage', 'list', 'runningvms']' timed out after 10 seconds"
    runner.set_control(db,paused=1,stop=1,reason=reason)
    review,models,_=fake_activation(migration,monkeypatch)
    activate.activate(review,models,root,migrate_unstarted=True,adopt_recorded_health_hold=True)
    ctl=runner.control(db)
    require(ctl['paused']=='1' and ctl['stop']=='0' and ctl['pause_kind']=='recoverable', 'timeout was resumed without health admission')
    require(ctl['reason']==reason,'original timeout lost')


@pytest.mark.parametrize('kind',['operator','integrity'])
def test_explicit_stops_cannot_be_adopted_as_health(migration,monkeypatch,kind):
    root,db,old,_=migration
    reason="TimeoutExpired: Command '['/Applications/VirtualBox.app/Contents/MacOS/VBoxManage', 'list', 'runningvms']' timed out after 10 seconds"
    runner.set_control(db,paused=1,stop=1,pause_kind=kind,reason=reason)
    review,models,launches=fake_activation(migration,monkeypatch)
    with pytest.raises(Discrepancy,match='recorded legacy'):
        activate.activate(review,models,root,migrate_unstarted=True,adopt_recorded_health_hold=True)
    require(not launches and read(root/'config.json')==old,'explicit stop overridden')
