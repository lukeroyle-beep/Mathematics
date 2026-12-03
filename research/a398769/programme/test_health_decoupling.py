"""Retirement cutover preserves evidence, numerical limits and explicit stops."""
import copy
import json
from pathlib import Path

import pytest
import activate
import campaign
import health_decoupling as h
import monitor
import runner
from common import atomic, digest, envelope, read, require, Discrepancy
from test_policy_activation import migration, fake_activation, table


@pytest.fixture
def retirement(migration, monkeypatch):
    root, db, old, source = migration
    db.execute("delete from campaign_assignments where assessed=0")
    db.execute("delete from jobs where role='verify' and state='queued'")
    db.execute("delete from jobs where state='queued'")
    for p in (root/'specs').glob('*.json'):
        if p.stem != 'increment-1609': p.unlink()
    old['revision'] = h.PREDECESSOR
    old['model_lane'] = 'native_codex_heartbeat'
    old['limits'] = dict(runner.LIMITS, collector_max_age_seconds=180)
    monkeypatch.setattr(h, 'MANIFEST', digest(old['source_hashes']))
    atomic(root/'config.json', old)
    for a in (1687, 1693, 1699):
        spec = campaign.make_spec(a, old); ident = spec['id']
        atomic(root/'specs'/(ident+'.json'), spec)
        for role in ('compute', 'verify'):
            job = ident + ('-verify' if role == 'verify' else '')
            error = ('three chunks exhausted; reasoning/recovery review required' if role == 'compute' else None) if a == 1687 else h.RETIREMENT
            db.execute('insert into jobs(id,spec_id,spec_hash,role,dependency,state,attempts,error) values(?,?,?,?,?,?,?,?)',
                       (job,ident,digest(spec),role,ident if role=='verify' else None,'blocked',3 if a==1687 and role=='compute' else 0,error))
        db.execute('insert into campaign_assignments values(?,?,?,?,0)',(campaign.scientific_key(a),ident,campaign.TEMPLATE,a))
    for aid in (23,24,25):
        db.execute("insert into attempts values(?,?,?,?,?,?,?)",(aid,'increment-1687',aid*10,aid*10+5,5,'closed',aid+100))
    spec = read(root/'specs/increment-1687.json')
    cp = envelope({'rows': [], 'complete': False, 'spec': digest(spec), 'provenance': spec['provenance']})
    atomic(root/'checkpoints/increment-1687.json',cp);monkeypatch.setattr(h,'CHECKPOINT',cp['sha256'])
    campaign.put(db,'plateau',10);campaign.put(db,'retired',h.RETIREMENT)
    db.commit()
    return root,db,old,source


def test_no_household_observation(monkeypatch):
    def forbidden(*a,**kw): raise AssertionError('household probe attempted')
    monkeypatch.setattr(monitor.subprocess,'run',forbidden)
    monkeypatch.setattr(Path,'open',forbidden)
    observation=monitor.services()
    require(observation['required'] is False and observation['scope']=='research_host_resources_and_peer_exclusion','scope not explicit')
    require(monitor.service_fingerprints()=={},'household fingerprints retained as admission')
    require(monitor.LIMITS['rss_bytes']==4_000_000_000 and monitor.LIMITS['worker_seconds_24h']==28800,'resource limits changed')


@pytest.mark.parametrize('change',['predecessor','manifest','snapshot','arithmetic','domain'])
def test_source_drift_rejected(retirement,change):
    root,db,old,source=retirement
    h.source_check(old,source)
    if change=='predecessor':old['revision']='c'*40
    elif change=='manifest':old['source_hashes']['extra']='c'*64
    elif change=='snapshot':(Path(old['source'])/'README.md').write_text('changed')
    elif change=='arithmetic':(source/'experiments.py').write_text('changed')
    else:
        p=source/'campaign.py';p.write_text(p.read_text().replace('DOMAIN = (1609, 1801, 6)','DOMAIN = (1609, 1807, 6)'))
    with pytest.raises(Discrepancy):h.source_check(old,source)


@pytest.mark.parametrize('change',['plateau','reason','disposition','tail_attempt','tail_retry','tail_record','verifier_attempt','active_attempt','active_coordination','result','checkpoint','spec','assessed','failed','extra_blocked'])
def test_changed_retirement_rejected(retirement,change):
    root,db,old,_=retirement
    h.plan(root,db,old)
    if change=='plateau':campaign.put(db,'plateau',11)
    elif change=='reason':campaign.put(db,'retired','different failure')
    elif change=='disposition':db.execute("insert into campaign_dispositions values('increment-1687','old',1,'{}')")
    elif change=='tail_attempt':db.execute("update jobs set attempts=1 where id='increment-1693'")
    elif change=='tail_retry':db.execute("update jobs set transient_retries=1 where id='increment-1693'")
    elif change=='tail_record':db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values('increment-1693',1,2,1,'closed')")
    elif change=='verifier_attempt':db.execute("update jobs set attempts=1 where id='increment-1687-verify'")
    elif change=='active_attempt':db.execute('update attempts set ended=null where id=23')
    elif change=='active_coordination':db.execute("insert into coordination(started,charged_seconds,outcome) values(1,1800,'reserved')")
    elif change=='result':atomic(root/'results/increment-1687.json',{})
    elif change=='checkpoint':atomic(root/'checkpoints/increment-1687.json',envelope({'rows':[1],'complete':False,'spec':'c'*64}))
    elif change=='spec':atomic(root/'specs/increment-1693.json',{})
    elif change=='assessed':db.execute("update campaign_assignments set assessed=1 where job='increment-1687'")
    elif change=='failed':db.execute("update jobs set state='failed' where id='increment-1687'")
    else:db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values('extra','extra','x','compute','blocked')")
    db.commit()
    with pytest.raises(Discrepancy):h.plan(root,db,old)


@pytest.mark.parametrize('kind',['operator','integrity','none'])
def test_exact_cutover_preserves_history_and_stops(retirement,monkeypatch,kind):
    root,db,old,source=retirement
    if kind!='none':runner.pause(db,kind,'retained '+kind+' hold')
    else:runner.set_control(db,paused=0,stop=0,reason='finite queue exhausted')
    decision=h.plan(root,db,old)
    retained={p.relative_to(root):p.read_bytes() for folder in ('results','checkpoints') for p in (root/folder).iterdir()}
    retained[Path('specs/increment-1687.json')]=(root/'specs/increment-1687.json').read_bytes()
    before={name:table(db,name) for name in ('attempts','campaign_assignments','model_invocations','reasoning_requests','control')}
    review,models,launches=fake_activation(retirement,monkeypatch)
    payload=read(review);payload['health_remediation_plan_sha256']=digest(decision);atomic(review,payload)
    activate.activate(review,models,root,decouple_household=True)
    config=read(root/'config.json')
    require(config['limits']==runner.LIMITS,'obsolete service limit breaks pinned snapshot admission')
    require(config['campaign_generation_enabled'] is False and config['household_dependencies'] is False and config['service_fingerprints']=={},'decoupling policy missing')
    for name in ('attempts','campaign_assignments','model_invocations','reasoning_requests'):
        require(table(db,name)==before[name],'retained history changed '+name)
    for key in ('paused','stop','reason','pause_kind'):
        require(runner.control(db).get(key)==dict((r['key'],r['value']) for r in before['control']).get(key),'stop control changed')
    for path,data in retained.items():require((root/path).read_bytes()==data,'attempted bytes changed')
    for a in (1693,1699):
        ident='increment-'+str(a);spec=read(root/'specs'/(ident+'.json'))
        require(spec==campaign.make_spec(a,config),'tail provenance not rebound')
        rows=list(db.execute('select * from jobs where spec_id=?',(ident,)))
        require(all(r['state']=='queued' and r['attempts']==0 and r['spec_hash']==digest(spec) for r in rows),'tail not untouched')
    require(campaign.values(db)['plateau']=='10' and not campaign.values(db).get('retired'),'novelty/retirement wrong')
    disposition=dict(db.execute('select * from campaign_dispositions').fetchone())
    require(disposition['job']=='increment-1687' and json.loads(disposition['evidence'])['scientific_result'] is False,'gap became scientific evidence')
    # Even accidental requeue cannot grant a fourth chunk to the abandoned input.
    runner.set_control(db,paused=0,stop=0)
    db.execute("update jobs set state='queued' where id='increment-1687'");db.commit()
    require(runner.claim(db,'increment-1687') is None,'fourth chunk admitted')
    require(table(db,'attempts')==before['attempts'],'attempt history reset')
    with pytest.raises(Discrepancy):h.plan(root,db,old)


def test_tail_does_not_refill_or_reassess_gap(retirement):
    root,db,old,_=retirement;decision=h.plan(root,db,old)
    config=dict(old,revision='b'*40,campaign_enabled=True,campaign_generation_enabled=False)
    h.apply(root,db,decision,config,'c'*64)
    # Simulate the first tail member already assessed: one queued job remains.
    db.execute("update jobs set state='verified' where spec_id='increment-1693'")
    db.execute("update campaign_assignments set assessed=1 where job='increment-1693'")
    campaign.put(db,'plateau',11);db.commit()
    before=table(db,'campaign_assignments')
    require(campaign.replenish(root,db,config)==[],'tail refilled')
    require(table(db,'campaign_assignments')==before and campaign.values(db)['plateau']=='11','gap reassessed or novelty reset')
    require(not campaign.values(db).get('retired'),'disposed gap retired the tail')


def test_wrong_plan_review_refused(retirement,monkeypatch):
    root,db,old,_=retirement;review,models,launches=fake_activation(retirement,monkeypatch)
    with pytest.raises(Discrepancy,match='exact retirement plan'):
        activate.activate(review,models,root,decouple_household=True)
    require(not launches and read(root/'config.json')==old,'unreviewed plan mutated runtime')


def test_partial_tail_failure_stays_stopped(retirement,monkeypatch):
    root,db,old,_=retirement;decision=h.plan(root,db,old)
    review,models,launches=fake_activation(retirement,monkeypatch)
    payload=read(review);payload['health_remediation_plan_sha256']=digest(decision);atomic(review,payload)
    before=table(db,'jobs');real= h.atomic
    def fail(path,value):
        if Path(path)==root/'specs/increment-1699.json':raise OSError('second tail failure')
        return real(path,value)
    monkeypatch.setattr(h,'atomic',fail)
    with pytest.raises(OSError,match='second tail failure'):
        activate.activate(review,models,root,decouple_household=True)
    require(table(db,'jobs')==before and not table(db,'campaign_dispositions'),'partial cutover committed ledger')
    require(runner.control(db)['paused']=='1' and runner.control(db)['stop']=='1','partial migration resumed')
    require(read(root/'config.json')==old and [x[1] for x in launches]==['bootout'],'failed migration started')
    backup=next((root/'migrations').iterdir())
    require(read(backup/'journal.json')['phase']=='incomplete' and (backup/'specs-before/increment-1699.json').exists(),'recovery evidence missing')
