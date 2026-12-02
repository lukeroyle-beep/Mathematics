"""Isolated controller custody tests; no native turn, model, publication or worker launched."""
import copy
import datetime as dt
import json
from pathlib import Path
import pytest
import runner
import supervisor as s
from common import Discrepancy,atomic,digest,read,require


@pytest.fixture
def runtime(tmp_path):
    config={"revision":"a"*40,"limits":{"workers":1},"autonomy_policy":{"enabled":True,"cadence_seconds":3600,"lease_seconds":7200,"automation_id":"fixture-automation"}}
    atomic(tmp_path/"config.json",config)
    db=runner.connect(tmp_path);runner.schema(db)
    runner.set_control(db,paused=1,stop=1,reason="operator hold",pause_kind="operator")
    with db:
        db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values ('seed','seed',?,'compute','queued')",('a'*64,))
    db.close()
    return tmp_path


def find(status="proposed"):
    return {"id":"carry-deadline-1","title":"Candidate carry argument","status":status,
            "summary":"The finite evidence motivates a proposed lemma; the universal deadline remains unproved.",
            "source_revision":"a"*40,"evidence":[{"label":"Exact research source","url":"https://github.com/lukeroyle-beep/Mathematics/blob/"+'a'*40+"/research/a398769/programme/LEDGER.md"}]}


def review(value):
    return {"accepted":True,"independent":True,"finding_sha256":digest(value),"evidence_sha256":digest(value["evidence"]),
            "source_revision":value["source_revision"],"reviewer":"independent-reviewer"}


def begin(root,trigger="scheduled",now=1000):
    return s.begin(root,trigger,now,native_thread_id="fixture-thread",native_turn_id="turn-"+str(now))


def recovery(cycle,started=1000,ended=2000,observed=8201,state="completed"):
    return {"cycle_id":cycle,"native_thread_id":"fixture-thread","native_turn_id":"turn-"+str(started),
            "native_turn_state":state,"ended_at":s.iso(ended),"observed_at":s.iso(observed),"source":"codex_app.read_thread",
            "native_evidence":{"schemaVersion":1,"thread":{"id":"fixture-thread","hostId":"local","status":{"type":"idle"}},
                               "turns":[{"id":"turn-"+str(started),"status":state,"startedAt":started-1,"completedAt":ended}]}}


def native_receipt(state="succeeded",version=2,deployment="deployment-1",data="b"*64,content="c"*64):
    return {"project_id":s.SITE_ID,"data_revision":data,"content_sha256":content,"version":version,"deployment_id":deployment,"url":s.SITE_URL,"status":state}


def publication(root,cycle,state="pending",version=2,deployment="deployment-1",data="b"*64,content="c"*64,now=1050):
    receipt=None if state=="pending" else native_receipt(state,version,deployment,data,content)
    return s.record_publication(root,cycle,s.SITE_ID,data,content,version,deployment,s.SITE_URL,state,receipt,now)


def defer_publication(root,cycle,now=1100):
    return s.close_publication(root,cycle,"deferred",receipt={"cycle_id":cycle,"source":"controller_preflight","site_mutation_started":False,"reason":"Preflight unavailable"},now=now)


def test_lifecycle_retains_worker_controls_and_replays(runtime):
    db=runner.connect(runtime);before=runner.control(db);jobs=[dict(r) for r in db.execute("select * from jobs")];db.close()
    started=begin(runtime,now=1000);cycle=started['cycle_id']
    require(started['worker_paused'] and started['compute_counts']=={'queued':1},'job summary incorrect')
    s.heartbeat(runtime,cycle,now=1010)
    finished=s.finish(runtime,cycle,'Reviewed the current evidence',now=1020)
    require(finished['autonomy']['state']=='scheduled' and finished['autonomy']['next_review_at']==s.iso(4620),'finish schedule incorrect')
    bytes_before=(runtime/'autonomy.json').read_bytes()
    require(s.finish(runtime,cycle,'Reviewed the current evidence',now=1030)['unchanged'],'finish replay changed')
    s.status(runtime)
    require((runtime/'autonomy.json').read_bytes()==bytes_before,'status or replay refreshed observation')
    db=runner.connect(runtime)
    require(runner.control(db)==before and [dict(r) for r in db.execute('select * from jobs')]==jobs,'controller changed worker')
    db.close()


def test_live_lease_rejects_duplicate_and_backward_clock(runtime):
    cycle=begin(runtime,now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='holds the lease'):begin(runtime,now=1001)
    with pytest.raises(Discrepancy,match='backwards'):begin(runtime,now=999)
    with pytest.raises(Discrepancy,match='expired'):s.heartbeat(runtime,cycle,now=8201)
    require(s.status(runtime)['controller_accounting']['recorded_native_turns']==1,'duplicate run recorded')


def test_expired_lease_needs_native_ended_evidence_without_worker_resume(runtime):
    first=begin(runtime,now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='ended-turn evidence'):begin(runtime,now=8201)
    receipt=recovery(first)
    s.recover_cycle(runtime,first,receipt,now=8201)
    require(s.recover_cycle(runtime,first,receipt,now=8202)['unchanged'],'recovery replay changed')
    second=begin(runtime,now=8202)
    require(second['cycle_id']!=first,'stale run not recovered')
    db=runner.connect(runtime)
    require(db.execute("select state from controller_runs where id=?",(first,)).fetchone()[0]=='interrupted','history lost')
    event=json.loads(db.execute("select data from controller_events where kind='native_turn_recovered'").fetchone()[0])
    require(event['native_receipt']==receipt and runner.control(db)['paused']=='1','receipt lost or pause released')
    db.close()


def test_disabled_and_configure_preserves_authority(runtime):
    c=read(runtime/'config.json');c['autonomy_policy']['enabled']=False;atomic(runtime/'config.json',c)
    with pytest.raises(Discrepancy,match='disabled'):begin(runtime,now=1000)
    s.configure(runtime,'automation-1',43200,now=1000)
    updated=read(runtime/'config.json')
    require(updated['limits']==c['limits'] and updated['autonomy_policy']['enabled'] is False,'configure enabled or raised limits')
    require(s.configure(runtime,'automation-1',43200,now=1001)['unchanged'],'configure not idempotent')
    require(not (runtime/'autonomy.json').exists(),'fabricated unobserved status')


def test_twice_daily_schedule_tracks_london_daylight_time(runtime):
    c=read(runtime/'config.json');c['autonomy_policy'].pop('cadence_seconds');atomic(runtime/'config.json',c)
    policy=s.policy(runtime)
    require(policy['cadence_seconds']==43200,'twice daily default lost')
    current=dt.datetime(2026,7,1,7,30,tzinfo=dt.timezone.utc).timestamp()
    require(s.iso(s.next_review(current,policy))=='2026-07-01T19:00:00Z','London summer schedule incorrect')


def test_findings_deduplicate_and_preserve_scientific_identity(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];value=find()
    s.record_finding(runtime,cycle,value,now=1001);before=(runtime/'autonomy.json').read_bytes()
    require(s.record_finding(runtime,cycle,value,now=1002)['unchanged'],'duplicate finding not no-op')
    require((runtime/'autonomy.json').read_bytes()==before,'replay renewed observation')
    other=copy.deepcopy(value);other['summary']='A distinct unsupported claim'
    with pytest.raises(Discrepancy,match='identity collision'):s.record_finding(runtime,cycle,other,now=1003)
    value['status']='under_review';s.record_finding(runtime,cycle,value,now=1003)
    require(read(runtime/'autonomy.json')['findings'][0]['status']=='under_review','status transition missing')


def test_reviewed_finding_requires_exact_independent_receipt(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];value=find('reviewed')
    with pytest.raises(Discrepancy,match='requires'):s.record_finding(runtime,cycle,value,now=1001)
    receipt=review(value);receipt['finding_sha256']='b'*64
    with pytest.raises(Discrepancy,match='exact'):s.record_finding(runtime,cycle,value,receipt,now=1001)
    s.record_finding(runtime,cycle,value,review(value),now=1001)
    require(read(runtime/'autonomy.json')['findings'][0]==value,'reviewed finding changed')
    value['status']='proposed'
    with pytest.raises(Discrepancy,match='transition'):s.record_finding(runtime,cycle,value,now=1002)


@pytest.mark.parametrize('content',['Local /Users/person/private/file','Authorization: Bearer sensitive','Contact person@example.com','password=secret','File file:///tmp/private','https://unapproved.example/?secret=x'])
def test_private_text_is_rejected(runtime,content):
    cycle=begin(runtime,now=1000)['cycle_id'];value=find();value['summary']=content
    with pytest.raises(Discrepancy):s.record_finding(runtime,cycle,value,now=1001)
    require(read(runtime/'autonomy.json')['findings']==[],'unsafe finding escaped')


def test_model_cannot_claim_verified_finite_or_unpinned_evidence(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];value=find('verified_finite')
    with pytest.raises(Discrepancy,match='cannot claim'):s.record_finding(runtime,cycle,value,now=1001)
    value=find();value['evidence'][0]['url']='https://github.com/lukeroyle-beep/Mathematics/blob/main/research/claim.md'
    with pytest.raises(Discrepancy,match='pinned'):s.record_finding(runtime,cycle,value,now=1001)


def test_publication_reconciliation_and_finished_cycle_do_not_republish(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];s.finish(runtime,cycle,'Ready for Site publication',now=1010)
    before=(runtime/'autonomy.json').read_bytes()
    publication(runtime,cycle)
    with pytest.raises(Discrepancy,match='pending publication'):publication(runtime,cycle,deployment='different',data='c'*64)
    publication(runtime,cycle,state='succeeded',now=1060)
    require(publication(runtime,cycle,state='succeeded',now=1070)['unchanged'],'success replay changed')
    require((runtime/'autonomy.json').read_bytes()==before,'publication created another input generation')
    with pytest.raises(Discrepancy,match='already published'):publication(runtime,cycle,state='succeeded',deployment='different',now=1080)


def test_publication_requires_receipt_and_retains_failed_attempt(runtime):
    cycle=begin(runtime,now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='native deployment receipt'):
        s.record_publication(runtime,cycle,s.SITE_ID,'b'*64,'c'*64,2,'deployment-1',s.SITE_URL,'succeeded',None,1050)
    s.finish(runtime,cycle,'Ready for publication',now=1010)
    publication(runtime,cycle,state='failed')
    result=publication(runtime,cycle,version=3,deployment='deployment-2',now=1060)
    require(result['publication']['attempt']==2,'failed attempt overwritten')
    rows=s.status(runtime)['publications']
    require(len(rows)==2 and rows[-1]['state']=='failed','failure history lost')


def test_review_lifecycle_blocks_overlap_and_unreconciled_finish(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];event=cycle+':review-1'
    s.reserve_review(runtime,cycle,event,'observed-model',now=1001)
    with pytest.raises(Discrepancy,match='active or unreconciled'):s.reserve_review(runtime,cycle,cycle+':review-2','observed-model',now=1002)
    with pytest.raises(Discrepancy,match='unreconciled review'):s.finish(runtime,cycle,'Reviewed evidence',now=1003)
    with pytest.raises(Discrepancy,match='review outcome unresolved'):begin(runtime,now=9000)
    s.finish_review(runtime,cycle,event,'completed',now=1004)
    require(s.finish_review(runtime,cycle,event,'completed',now=1005)['unchanged'],'review replay changed')
    s.finish(runtime,cycle,'Reviewed evidence',now=1006)
    require(not s.status(runtime)['unresolved_reviews'],'review stayed unresolved')


def test_review_link_interruption_can_be_reconciled_only_by_own_cycle(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];event=cycle+':review-1'
    s.reserve_review(runtime,cycle,event,'observed-model',now=1001)
    db=runner.connect(runtime)
    with db:db.execute('delete from controller_reviews where event=?',(event,))
    db.close()
    with pytest.raises(Discrepancy,match='review outcome unresolved'):begin(runtime,now=9000)
    s.finish_review(runtime,cycle,event,'interrupted',now=9000)
    require(not s.status(runtime)['unresolved_reviews'],'orphan reservation stayed unresolved')
    with pytest.raises(Discrepancy,match='ended-turn evidence'):begin(runtime,now=9001)
    s.recover_cycle(runtime,cycle,recovery(cycle,observed=9001),now=9001)
    require(begin(runtime,now=9002)['cycle_id']!=cycle,'stale cycle not reconciled')


def test_review_event_requires_cycle_namespace(runtime):
    cycle=begin(runtime,now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='namespaced'):s.reserve_review(runtime,cycle,'anonymous','observed-model',now=1001)


def test_scheduled_begin_requires_saved_native_identity_and_is_idempotent(runtime):
    with pytest.raises(Discrepancy,match='saved automation'):s.begin(runtime,now=1000)
    c=read(runtime/'config.json');c['autonomy_policy'].pop('automation_id');atomic(runtime/'config.json',c)
    with pytest.raises(Discrepancy,match='saved automation'):begin(runtime,now=1000)
    c['autonomy_policy']['automation_id']='fixture-automation';atomic(runtime/'config.json',c)
    cycle=begin(runtime,now=1000)['cycle_id'];before=(runtime/'autonomy.json').read_bytes()
    replay=s.begin(runtime,now=1001,native_thread_id='fixture-thread',native_turn_id='turn-1000')
    require(replay['unchanged'] and replay['cycle_id']==cycle,'native turn counted twice')
    require((runtime/'autonomy.json').read_bytes()==before,'native replay changed input')


def test_unidentified_commissioning_cannot_be_recovered_by_guess(runtime):
    cycle=s.begin(runtime,'commissioning',now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='identity was not recorded'):s.recover_cycle(runtime,cycle,recovery(cycle),now=8201)


@pytest.mark.parametrize('fault',['turn','state','time','future','raw','missing'])
def test_recovery_rejects_unbound_or_unfinished_native_metadata(runtime,fault):
    cycle=begin(runtime,now=1000)['cycle_id'];r=recovery(cycle)
    if fault=='turn':r['native_turn_id']='another-turn'
    if fault=='state':r['native_turn_state']='inProgress'
    if fault=='time':r['native_evidence']['turns'][0]['completedAt']=1999
    if fault=='future':r['observed_at']=s.iso(9000)
    if fault=='raw':r['native_evidence']['turns'][0]['items']=['private output']
    if fault=='missing':r.pop('native_evidence')
    with pytest.raises(Discrepancy):s.recover_cycle(runtime,cycle,r,now=8201)
    require(s.status(runtime)['active_cycles'][0]['id']==cycle,'failed recovery changed ownership')


def test_recovery_rejects_unresolved_reviewer(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];s.reserve_review(runtime,cycle,cycle+':review','model',now=1001)
    with pytest.raises(Discrepancy,match='unreconciled review'):s.recover_cycle(runtime,cycle,recovery(cycle),now=8201)


@pytest.mark.parametrize('content',['/tmp/private-note','/Volumes/drive/private-note','~/.ssh/id','~user/.ssh/id',r'C:\private\note',r'\\host\share\note','Share //private-server/share/note.txt','path:/tmp/private-note','directory:/Users/person/private','control\x7ftext'])
def test_absolute_filesystem_and_control_text_rejected(content):
    with pytest.raises(Discrepancy):s.safe_text(content)


@pytest.mark.parametrize('content',['q/L','q / L','n/(P*S)','a²/b','proof / computation'])
def test_mathematical_divisions_are_not_private_paths(content):
    require(s.safe_text(content)==content,'mathematical text rejected')


@pytest.mark.parametrize('fault',['colon','long_id','thirteen_refs','wrong_revision','fragment','long_summary'])
def test_finding_contract_matches_site_bounds(fault):
    value=find()
    if fault=='colon':value['id']='id:part'
    if fault=='long_id':value['id']='a'*81
    if fault=='thirteen_refs':value['evidence']=[{'label':'Evidence','url':value['evidence'][0]['url']+str(i)} for i in range(13)]
    if fault=='wrong_revision':value['evidence'][0]['url']=value['evidence'][0]['url'].replace('a'*40,'b'*40)
    if fault=='fragment':value['evidence'][0]['url']+='#L1'
    if fault=='long_summary':value['summary']='a'*2001
    with pytest.raises(Discrepancy):s.finding_payload(value)


def test_publication_identity_includes_changed_source_content(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];s.finish(runtime,cycle,'Ready for publication',now=1010)
    publication(runtime,cycle,state='succeeded')
    changed=publication(runtime,cycle,state='succeeded',content='d'*64,version=3,deployment='deployment-2',now=1060)
    require(changed['publication']['attempt']==2,'changed content was suppressed')
    require(publication(runtime,cycle,state='succeeded',content='d'*64,version=3,deployment='deployment-2',now=1070)['unchanged'],'exact pair not a no-op')


def test_legacy_publication_constraint_survives_content_migration(runtime):
    db=runner.connect(runtime)
    db.executescript('''create table controller_publications(
      id integer primary key,cycle text not null,site_id text not null,data_revision text not null,
      attempt integer not null,version integer not null,deployment_id text not null unique,url text not null,
      state text not null,receipt_sha256 text,created real not null,updated real not null,
      unique(site_id,data_revision,attempt));''')
    with db:
        db.execute('insert into controller_publications values (?,?,?,?,?,?,?,?,?,?,?,?)',(1,'legacy',s.SITE_ID,'b'*64,1,1,'legacy-deployment',s.SITE_URL,'succeeded',None,900,900))
    db.close()
    cycle=begin(runtime,now=1000)['cycle_id'];s.finish(runtime,cycle,'Ready for publication',now=1010)
    result=publication(runtime,cycle,state='succeeded')
    require(result['publication']['attempt']==2,'legacy uniqueness collision')


def test_finished_cycle_holds_publication_ownership_until_explicit_close(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];s.finish(runtime,cycle,'Ready for publication',now=1010)
    before=(runtime/'autonomy.json').read_bytes()
    with pytest.raises(Discrepancy,match='publication ownership'):begin(runtime,now=8201)
    publication(runtime,cycle)
    with pytest.raises(Discrepancy,match='pending publication'):s.close_publication(runtime,cycle,'succeeded','b'*64,'c'*64,now=1060)
    publication(runtime,cycle,state='succeeded',now=1060)
    s.close_publication(runtime,cycle,'succeeded','b'*64,'c'*64,now=1070)
    require(s.close_publication(runtime,cycle,'succeeded','b'*64,'c'*64,now=1071)['unchanged'],'closure replay changed')
    s.finish(runtime,cycle,'Ready for publication',now=1080)
    require((runtime/'autonomy.json').read_bytes()==before,'publication closure changed input observation')
    require(not s.status(runtime)['publication_claims'],'finish replay reclaimed publication')
    next_cycle=begin(runtime,now=1100)['cycle_id'];s.finish(runtime,next_cycle,'Rechecked evidence',now=1110)
    with pytest.raises(Discrepancy,match='latest'):publication(runtime,cycle,content='d'*64,deployment='deployment-2',version=3,now=1120)
    s.close_publication(runtime,next_cycle,'no_change','b'*64,'c'*64,now=1130)


def test_publication_cannot_start_without_finished_claim(runtime):
    cycle=begin(runtime,now=1000)['cycle_id']
    with pytest.raises(Discrepancy,match='publication ownership'):publication(runtime,cycle)
    s.finish(runtime,cycle,'Preflight failed',outcome='deferred',now=1010)
    defer_publication(runtime,cycle,now=1020)
    with pytest.raises(Discrepancy,match='publication ownership'):publication(runtime,cycle)
    require(begin(runtime,now=1100)['cycle_id']!=cycle,'no-mutation release did not unblock')


def test_finished_native_recovery_releases_claim_but_retains_pending_outcome(runtime):
    cycle=begin(runtime,now=1000)['cycle_id'];s.finish(runtime,cycle,'Ready for publication',now=1010)
    before=(runtime/'autonomy.json').read_bytes();publication(runtime,cycle,now=1050)
    with pytest.raises(Discrepancy,match='predates'):s.recover_cycle(runtime,cycle,recovery(cycle,ended=1040),now=8201)
    s.recover_cycle(runtime,cycle,recovery(cycle),now=8201)
    require((runtime/'autonomy.json').read_bytes()==before,'claim recovery changed input generation')
    next_cycle=begin(runtime,now=8202)['cycle_id'];s.finish(runtime,next_cycle,'Reconciled predecessor',now=8210)
    with pytest.raises(Discrepancy,match='pending publication'):publication(runtime,next_cycle,version=3,deployment='deployment-2',content='d'*64,now=8220)
    publication(runtime,cycle,state='succeeded',now=8230)
    s.close_publication(runtime,next_cycle,'no_change','b'*64,'c'*64,now=8240)
    require(not s.status(runtime)['publication_claims'],'reconciled ownership retained')


def test_findings_history_retained_while_latest_hundred_exported(runtime):
    cycle=begin(runtime,now=1000)['cycle_id']
    for i in range(101):
        value=find();value['id']='finding-'+str(i)
        s.record_finding(runtime,cycle,value,now=1001+i)
    visible=read(runtime/'autonomy.json')['findings']
    require(len(visible)==100 and visible[0]['id']=='finding-1' and visible[-1]['id']=='finding-100','latest hundred findings not exported')
    value=find();value['id']='finding-0'
    require(s.record_finding(runtime,cycle,value,now=1200)['unchanged'],'older finding identity not retained')
    db=runner.connect(runtime)
    require(db.execute('select count(*) from controller_findings').fetchone()[0]==101,'durable history truncated')
    db.close()
