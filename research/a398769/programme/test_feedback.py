"""Atomic feedback, immutable evidence and native ownership regressions."""
import copy
import pytest
import runner
import supervisor as s
import feedback as f
from common import atomic,digest,envelope,read,require,Discrepancy
from local_information import make_spec
from test_supervisor import runtime,begin,recovery,defer_publication


@pytest.fixture
def live(runtime):
    c=read(runtime/'config.json');c.update(feedback_protocol=1,source_hashes={'feedback.py':'b'*64},environment={'fixture':1})
    atomic(runtime/'config.json',c)
    db=runner.connect(runtime);runner.set_control(db,paused=0,stop=0,reason='',pause_kind='');db.close()
    return runtime


def pending(root,cycle):
    return s.feedback_action(root,cycle,'inbox',now=1001)['events']


def decision(root,event,action='assign',ident='decision-1',kind='phase-map'):
    c=read(root/'config.json')
    return {'id':ident,'event':event,'action':action,'rationale':'Test a distinct local-information hypothesis with finite independent checks.',
            'source_revision':c['revision'],'evidence':[{'label':'Reviewed finite method','url':'https://github.com/lukeroyle-beep/Mathematics/blob/'+c['revision']+'/research/a398769/programme/LOCAL_INFORMATION.md'}],
            'specification':make_spec(kind,c) if action=='assign' else None,'finding':None,'wait_for':[],
            'next_question':'Use the verified result to select a distinct follow-up; preserve the universal deadline as open.'}


def review(root,value):
    return {'accepted':True,'independent':True,'reviewer':'fixture-independent','decision_sha256':digest(value),
            'source_revision':value['source_revision'],'source_manifest_sha256':digest(read(root/'config.json')['source_hashes'])}


def resolve(root,cycle,value,receipt=None,now=1003):
    return s.feedback_action(root,cycle,'resolve',value=value,review=receipt if receipt is not None else review(root,value),now=now)


def claim(root,cycle,event,now=1002):
    return s.feedback_action(root,cycle,'claim',event_id=event,now=now)


def verified(root,job):
    spec=read(root/'specs'/(job+'.json'));c=read(root/'config.json')
    prov={'revision':c['revision'],'source_manifest':digest(c['source_hashes']),'environment':digest(c['environment']),'specification':digest(spec)}
    cert=envelope({'schema':1,'complete':True,'spec':digest(spec),'provenance':prov,'rows':[{'phase':v,'outcome':'affine_bijection_no_phase_only_exclusion','root_count':2401,'safe_increment_count':468,'boundary_increment_count':469} for v in range(343)]})
    receipt=envelope({'verified':True,'provenance':prov,'certificate_sha256':cert['sha256']})
    atomic(root/'results'/(job+'.json'),cert);atomic(root/'results'/(job+'-verify.json'),receipt)
    db=runner.connect(root)
    with db:
        for name,body in ((job,cert),(job+'-verify',receipt)):
            db.execute("update jobs set state='verified',result_hash=? where id=?",(digest(body),name))
    db.close()


def test_no_finding_only_finish_and_exactly_once_assignment(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id']
    with pytest.raises(Discrepancy,match='unresolved research'):s.finish(live,cycle,'Only a status update',now=1002)
    value=decision(live,event)
    with pytest.raises(Discrepancy,match='claim'):resolve(live,cycle,value)
    claim(live,cycle,event);resolve(live,cycle,value)
    require(resolve(live,cycle,value)['unchanged'],'idempotent decision replay')
    db=runner.connect(live)
    require(db.execute('select count(*) from feedback_assignments').fetchone()[0]==1,'duplicate assignment')
    require(db.execute("select count(*) from jobs where spec_id='phase-map-343'").fetchone()[0]==2,'producer/verifier pair')
    db.close();s.finish(live,cycle,'Queued reviewed successor',now=1004)


def test_orphan_spec_recovery_and_transaction_failure(live,monkeypatch):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    value=decision(live,event);path=live/'specs'/'phase-map-343.json'
    real=f.atomic
    def fail_after_file(*args):real(*args);raise OSError('simulated crash after durable file')
    with monkeypatch.context() as m:
        m.setattr(f,'atomic',fail_after_file)
        with pytest.raises(OSError):resolve(live,cycle,value)
    require(path.exists(),'retained orphan missing')
    db=runner.connect(live);require(db.execute('select count(*) from feedback_decisions').fetchone()[0]==0,'partial decision committed');db.close()
    resolve(live,cycle,value)
    require(read(path)==value['specification'],'orphan specification rewritten')


def test_stop_rejects_assign_and_defer_retains_stop(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    db=runner.connect(live);runner.set_control(db,paused=1,stop=1,pause_kind='operator');db.close()
    with pytest.raises(Discrepancy,match='pause or stop'):resolve(live,cycle,decision(live,event))
    value=decision(live,event,'defer');resolve(live,cycle,value)
    s.finish(live,cycle,'Operator stop preserved; reconsider next cycle',outcome='deferred',now=1004)
    db=runner.connect(live);require(runner.control(db)['stop']=='1','operator stop cleared');db.close()


def test_finished_owner_reclaim_requires_native_recovery(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    db=runner.connect(live)
    with pytest.raises(Discrepancy,match='active native'):f.claim(db,'other',event,1004)
    db.close()
    s.recover_cycle(live,cycle,recovery(cycle,ended=1100,observed=1101),now=1101)
    next_cycle=begin(live,now=1102)['cycle_id'];claim(live,next_cycle,event,now=1103)
    resolve(live,next_cycle,decision(live,event),now=1104)


def test_result_chain_and_changed_method(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event));verified(live,'phase-map-343')
    with pytest.raises(Discrepancy,match='unresolved research'):s.finish(live,cycle,'Cannot skip returned evidence',now=1004)
    rows=s.feedback_action(live,cycle,'inbox',now=1005)['events'];require(len(rows)==1,'result not captured exactly once')
    returned=rows[0];require(returned['kind']=='verified_result','missing feedback result')
    claim(live,cycle,returned['id'],now=1006)
    value=decision(live,returned['id'],ident='decision-2',kind='prefix-compat');resolve(live,cycle,value,now=1007)
    status=s.status(live)['feedback'];require([x['generation'] for x in status['assignments']]==[1,2],'generation lineage lost')
    require(status['assignments'][1]['decision']=='decision-2','successor not linked')


def test_tampered_result_cannot_acknowledge(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event);resolve(live,cycle,decision(live,event));verified(live,'phase-map-343')
    event=s.feedback_action(live,cycle,'inbox',now=1004)['events'][0]['id'];claim(live,cycle,event,now=1005)
    atomic(live/'results'/'phase-map-343.json',envelope({'changed':True}))
    with pytest.raises(Discrepancy,match='hash drift'):resolve(live,cycle,decision(live,event,ident='decision-2',kind='prefix-compat'),now=1006)


def test_independent_review_exact_bytes_and_source(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event);value=decision(live,event)
    bad=review(live,value);bad['decision_sha256']='0'*64
    with pytest.raises(Discrepancy,match='exact decision'):resolve(live,cycle,value,bad)
    bad=review(live,value);bad['source_manifest_sha256']='0'*64
    with pytest.raises(Discrepancy,match='installed manifest'):resolve(live,cycle,value,bad)
    altered=copy.deepcopy(value);altered['specification']['parameters']['values'].append(343)
    with pytest.raises(Discrepancy,match='unreviewed'):resolve(live,cycle,altered)


def test_reconsideration_due_is_stable_and_request_resolves(live):
    cycle=begin(live)['cycle_id'];db=runner.connect(live)
    with db:db.execute("insert into reasoning_requests values ('req',1000,'Specific missing implication','awaiting_native_controller','{}')")
    db.close();event=pending(live,cycle)[0]['id'];claim(live,cycle,event);resolve(live,cycle,decision(live,event,'defer'))
    db=runner.connect(live)
    require(db.execute('select state from reasoning_requests').fetchone()[0]=='resolved','legacy request not acknowledged')
    with db:f.sync(live,db,4602)
    require(not f.pending(db),'reconsidered too early')
    with db:f.sync(live,db,4603);f.sync(live,db,4604)
    require(len(f.pending(db))==1 and f.pending(db)[0]['kind']=='reconsideration','duplicate or missing reconsideration')
    db.close()


def test_second_method_cannot_be_prequeued(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    with pytest.raises(Discrepancy,match='verified phase-map parent'):
        resolve(live,cycle,decision(live,event,kind='prefix-compat'))


def test_failed_then_blocked_are_distinct_retained_events(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event));db=runner.connect(live)
    with db:
        db.execute("update jobs set state='failed',attempts=3 where id='phase-map-343'")
        f.sync(live,db,1010)
    with db:
        db.execute("update jobs set state='blocked' where id='phase-map-343'")
        f.sync(live,db,1020);f.sync(live,db,1030)
    require(len(f.pending(db))==2,'terminal transition lost or duplicated')
    db.close()


def test_exact_replay_survives_source_upgrade(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    value=decision(live,event);receipt=review(live,value);resolve(live,cycle,value,receipt)
    c=read(live/'config.json');c['revision']='c'*40;c['source_hashes']={'feedback.py':'d'*64};atomic(live/'config.json',c)
    require(resolve(live,cycle,value,receipt)['unchanged'],'historical exact replay rejected after upgrade')


def test_reconsideration_preserves_generation(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event));verified(live,'phase-map-343')
    event=s.feedback_action(live,cycle,'inbox',now=1004)['events'][0]['id'];claim(live,cycle,event,now=1005)
    resolve(live,cycle,decision(live,event,'defer',ident='defer-result'),now=1006)
    db=runner.connect(live)
    with db:f.sync(live,db,4606)
    require(__import__('json').loads(f.pending(db)[0]['payload'])['generation']==1,'generation lost across reasoning deferral')
    db.close()


@pytest.mark.parametrize('tamper',[False,True])
def test_deferred_parent_still_qualifies_exact_successor(live,tamper):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event));verified(live,'phase-map-343')
    event=s.feedback_action(live,cycle,'inbox',now=1004)['events'][0]['id'];claim(live,cycle,event,now=1005)
    resolve(live,cycle,decision(live,event,'defer',ident='defer-parent'),now=1006)
    rows=s.feedback_action(live,cycle,'inbox',now=4606)['events'];event=rows[0]['id'];claim(live,cycle,event,now=4607)
    value=decision(live,event,ident='second-after-deferral',kind='prefix-compat')
    if tamper:
        atomic(live/'results'/'phase-map-343.json',envelope({'tampered':True}))
        with pytest.raises(Discrepancy,match='hash drift'):resolve(live,cycle,value,now=4608)
    else:
        resolve(live,cycle,value,now=4608)
        require(s.status(live)['feedback']['assignments'][-1]['generation']==2,'deferred successor lost generation')


def test_blocker_only_cycle_cannot_claim_completed(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event,'defer'))
    with pytest.raises(Discrepancy,match='blockers alone'):s.finish(live,cycle,'Only blocked',now=1004)


def test_reason_requires_fresh_artifact_and_exact_hash(live):
    from test_supervisor import find,review as finding_review
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    finding=find('reviewed');s.record_finding(live,cycle,finding,finding_review(finding),now=1003)
    value=decision(live,event,'reason');value['finding']=finding['id'];receipt=review(live,value);receipt['finding_sha256']=digest(finding)
    resolve(live,cycle,value,receipt,now=1004)
    s.finish(live,cycle,'Completed a concrete argument audit',now=1005);defer_publication(live,cycle,now=1006)
    other=begin(live,now=1007)['cycle_id'];event=s.feedback_action(live,other,'inbox',now=1008)['events'][0]['id'];claim(live,other,event,now=1009)
    value=decision(live,event,'reason',ident='stale-artifact');value['finding']=finding['id'];receipt=review(live,value);receipt['finding_sha256']=digest(finding)
    with pytest.raises(Discrepancy,match='fresh reviewed artifact'):resolve(live,other,value,receipt,now=1010)


def test_reconsideration_due_at_next_calendar_review_including_legacy(live):
    import datetime as dt
    c=read(live/'config.json');c['autonomy_policy']['cadence_seconds']=43200;atomic(live/'config.json',c)
    started=dt.datetime(2026,12,3,20,21,tzinfo=dt.timezone.utc).timestamp()
    cycle=begin(live,now=started)['cycle_id']
    event=s.feedback_action(live,cycle,'inbox',now=started+1)['events'][0]['id'];claim(live,cycle,event,now=started+2)
    result=resolve(live,cycle,decision(live,event,'defer'),now=started+3)
    expected=dt.datetime(2026,12,4,8,tzinfo=dt.timezone.utc).timestamp()
    require(result['reconsider_at']==expected,'calendar review skipped')
    db=runner.connect(live)
    with db:
        db.execute('update feedback_decisions set reconsider_at=?',(started+43200,))
        f.sync(live,db,expected)
    rows=f.pending(db);require(len(rows)==1,'legacy deferred question missed next review')
    require(__import__('json').loads(rows[0]['payload'])['reconsider_at']==expected,'legacy due time not aligned')
    db.close()


def test_already_captured_legacy_reconsideration_identity_is_preserved(live):
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event,'defer'))
    db=runner.connect(live)
    payload={'decision':'decision-1','next_question':'Retained legacy question','reconsider_at':9999,'generation':0}
    with db:ident=f.add(db,'reconsideration','decision-1',payload,9999)
    with db:f.sync(live,db,10000)
    row=f.pending(db)[0]
    require(row['id']==ident and __import__('json').loads(row['payload'])==payload,'captured legacy identity rewritten')
    db.close()


def test_reason_closes_input_and_next_cycle_carries_question(live):
    from test_supervisor import find,review as finding_review
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    finding=find('reviewed');s.record_finding(live,cycle,finding,finding_review(finding),now=1003)
    value=decision(live,event,'reason');value['finding']=finding['id'];receipt=review(live,value);receipt['finding_sha256']=digest(finding)
    result=resolve(live,cycle,value,receipt,now=1004);require(result['reconsider_at'] is None,'completed reasoning made a recurring task')
    s.finish(live,cycle,'Completed argument',now=1005);defer_publication(live,cycle,now=1006)
    db=runner.connect(live)
    with db:db.execute('update feedback_decisions set reconsider_at=4604')
    db.close()
    other=begin(live,now=4605)['cycle_id'];events=s.feedback_action(live,other,'inbox',now=4606)['events']
    require(len(events)==1 and events[0]['kind']=='cycle_review','legacy completed reasoning reopened')
    payload=__import__('json').loads(events[0]['payload'])
    require(payload['next_question']==value['next_question'] and payload['previous_decision']==value['id'],'next scientific goal lost')


@pytest.mark.parametrize('tamper',[False,True])
def test_quiet_cycle_preserves_verified_reason_ancestor(live,tamper):
    from test_supervisor import find,review as finding_review
    cycle=begin(live)['cycle_id'];event=pending(live,cycle)[0]['id'];claim(live,cycle,event)
    resolve(live,cycle,decision(live,event));verified(live,'phase-map-343')
    event=s.feedback_action(live,cycle,'inbox',now=1004)['events'][0]['id'];claim(live,cycle,event,now=1005)
    finding=find('reviewed');s.record_finding(live,cycle,finding,finding_review(finding),now=1006)
    value=decision(live,event,'reason',ident='phase-reason');value['finding']=finding['id'];receipt=review(live,value);receipt['finding_sha256']=digest(finding)
    resolve(live,cycle,value,receipt,now=1007);s.finish(live,cycle,'Reasoned from verified phase map',now=1008);defer_publication(live,cycle,now=1009)
    other=begin(live,now=1010)['cycle_id'];event=s.feedback_action(live,other,'inbox',now=1011)['events'][0]['id'];claim(live,other,event,now=1012)
    value=decision(live,event,ident='next-cycle-prefix',kind='prefix-compat')
    if tamper:
        atomic(live/'results'/'phase-map-343.json',envelope({'tampered':True}))
        with pytest.raises(Discrepancy,match='hash drift'):resolve(live,other,value,now=1013)
    else:
        resolve(live,other,value,now=1013)
        require(s.status(live)['feedback']['assignments'][-1]['generation']==2,'quiet-cycle successor lost generation')
