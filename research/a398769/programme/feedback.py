"""Durable native-controller handoffs. No model, network or numerical launcher.

Only registered, source-bound specifications enter the sole worker queue. Claims
survive a crashed controller and can move only after its retained run has ended.
An event is resolved atomically with its decision and successor pair; an orphan
specification after a filesystem/SQLite interruption is reused only byte-for-byte.
"""
import json
from pathlib import Path
from common import atomic, digest, read, require, unseal, validate


def schema(db):
    db.executescript("""
      create table if not exists feedback_events(
        id text primary key, kind text not null, source_key text not null,
        payload text not null, created real not null, state text not null,
        owner text references controller_runs(id), resolved_by text,
        unique(kind,source_key));
      create table if not exists feedback_decisions(
        id text primary key, event text not null unique references feedback_events(id),
        cycle text not null references controller_runs(id), payload text not null,
        review_sha256 text, created real not null, reconsider_at real);
      create table if not exists feedback_assignments(
        job text primary key references jobs(id), decision text not null unique references feedback_decisions(id),
        scientific_key text not null unique, generation integer not null);
    """)


def add(db,kind,key,payload,now):
    ident=digest({'kind':kind,'source_key':key,'payload':payload})
    prior=db.execute('select id from feedback_events where kind=? and source_key=?',(kind,key)).fetchone()
    require(prior is None or prior[0]==ident,'feedback source changed after capture')
    db.execute("insert or ignore into feedback_events values (?,?,?,?,?,'pending',null,null)",
               (ident,kind,key,json.dumps(payload,sort_keys=True),now))
    return ident


def result_payload(root,db,job):
    producer=db.execute('select * from jobs where id=?',(job,)).fetchone()
    verifiers=db.execute("select * from jobs where dependency=? and role='verify'",(job,)).fetchall()
    require(len(verifiers)==1,'feedback requires a unique verifier')
    verifier=verifiers[0]
    require(producer and verifier and producer['state']==verifier['state']=='verified','feedback requires a verified producer and verifier')
    require(producer['role']=='compute' and producer['spec_id']==job and verifier['id']==job+'-verify'
            and producer['spec_hash']==verifier['spec_hash'] and verifier['spec_id']==job,
            'feedback verifier identity mismatch')
    cert=read(Path(root)/'results'/(job+'.json'))
    receipt=read(Path(root)/'results'/(verifier['id']+'.json'))
    body=unseal(cert); checked=unseal(receipt)
    require(digest(cert)==producer['result_hash'] and digest(receipt)==verifier['result_hash'], 'feedback evidence hash drift')
    require(checked.get('verified') is True and checked['certificate_sha256']==cert['sha256'],'feedback verifier does not bind producer')
    require(body['complete'] is True and body['spec']==producer['spec_hash'],'feedback producer specification drift')
    spec=validate(read(Path(root)/'specs'/(producer['spec_id']+'.json')))
    require(digest(spec)==producer['spec_hash'],'feedback retained specification drift')
    require(body['provenance']==checked['provenance'] and body['provenance']['specification']==producer['spec_hash'],'feedback provenance mismatch')
    return {'job':job,'specification_sha256':producer['spec_hash'],'certificate_sha256':producer['result_hash'],
            'verification_sha256':verifier['result_hash'],'source_revision':body['provenance']['revision']}


def sync(root,db,now):
    """Capture durable evidence, never treat incomplete work or mere text as a result."""
    for r in db.execute("select * from reasoning_requests where state='awaiting_native_controller'").fetchall():
        add(db,'research_request',r['event'],{'request':r['event'],'question':r['question'],'evidence_sha256':digest(json.loads(r['evidence']))},now)
    for r in db.execute('select a.*,j.state,j.attempts from feedback_assignments a join jobs j on j.id=a.job').fetchall():
        if r['state']=='verified':
            payload=result_payload(root,db,r['job'])
            payload.update(parent_decision=r['decision'],generation=r['generation'])
            add(db,'verified_result',r['job'],payload,now)
        elif r['state'] in ('failed','blocked'):
            add(db,'failed_result',r['job']+':'+r['state']+':'+str(r['attempts']),{'job':r['job'],'state':r['state'],'attempts':r['attempts'],'parent_decision':r['decision'],'generation':r['generation']},now)
    # Verification can fail with a completed-unverified producer. Record a
    # distinct incident, without crediting the producer or duplicating its failure.
    for r in db.execute("""
            select a.*,v.id,v.state,v.attempts from feedback_assignments a
            join jobs j on j.id=a.job join jobs v on v.dependency=j.id and v.role='verify'
            where j.state='completed-unverified' and v.state in ('failed','blocked')""").fetchall():
        add(db,'failed_result',r['id']+':'+r['state']+':'+str(r['attempts']),
            {'job':r['job'],'failed_job':r['id'],'state':r['state'],'attempts':r['attempts'],
             'parent_decision':r['decision'],'generation':r['generation']},now)
    from supervisor import next_review,policy
    schedule=policy(root)
    for r in db.execute('select * from feedback_decisions where reconsider_at is not null').fetchall():
        # A completed reasoning step closes its input. Its next question is the
        # quiet-cycle cursor, not an endless duplicate reconsideration task.
        if json.loads(r['payload'])['action']!='defer':continue
        if db.execute("select 1 from feedback_events where kind='reconsideration' and source_key=?",(r['id'],)).fetchone():continue
        due=min(r['reconsider_at'],next_review(r['created'],schedule))
        if due>now:continue
        value=json.loads(r['payload'])
        origin=db.execute('select payload from feedback_events where id=?',(r['event'],)).fetchone()
        generation=json.loads(origin[0]).get('generation',0)
        add(db,'reconsideration',r['id'],{'decision':r['id'],'next_question':value['next_question'],'reconsider_at':due,'generation':generation},now)


def pending(db):
    return [dict(r) for r in db.execute("select * from feedback_events where state!='resolved' order by created,id")]


def inbox(root,db,cycle,now):
    sync(root,db,now)
    # A quiet cycle still needs an accountable continuation, wait, or blocker.
    if not pending(db) and not db.execute('select 1 from feedback_decisions where cycle=?',(cycle,)).fetchone():
        payload={'cycle':cycle}
        previous=db.execute('select * from feedback_decisions order by created desc,rowid desc limit 1').fetchone()
        if previous:
            value=json.loads(previous['payload'])
            origin=db.execute('select payload from feedback_events where id=?',(previous['event'],)).fetchone()
            assignment=db.execute('select generation from feedback_assignments where decision=?',(previous['id'],)).fetchone()
            question=value['next_question']
            if db.execute("select 1 from controller_runs where id=? and trigger='result'",(previous['cycle'],)).fetchone():
                # Earlier result prose may misdescribe the divisor. The independent
                # program readback is in automatic_returns, including legacy jobs.
                question="Read the tested program and verified return before drawing a conclusion."
            payload.update(previous_decision=previous['id'],next_question=question,
                           generation=assignment[0] if assignment else json.loads(origin[0]).get('generation',0))
        add(db,'cycle_review',cycle,payload,now)
    return pending(db)


def claim(db,cycle,event,now):
    row=db.execute('select * from feedback_events where id=?',(event,)).fetchone()
    require(row is not None,'unknown feedback event')
    if row['state']=='resolved':return {'unchanged':True,'event':event,'state':'resolved','decision':row['resolved_by']}
    if row['owner'] and row['owner']!=cycle:
        prior=db.execute('select state from controller_runs where id=?',(row['owner'],)).fetchone()
        require(prior and prior[0]!='running','feedback owned by another active native turn')
    changed=row['owner']!=cycle or row['state']!='claimed'
    db.execute("update feedback_events set state='claimed',owner=? where id=?",(cycle,event))
    return {'unchanged':not changed,'event':event,'state':'claimed','payload':json.loads(row['payload']),'kind':row['kind']}


def validate_decision(value,review,config,now,p):
    from supervisor import safe_text,safe_evidence,IDENT,REVISION,SHA
    fields={'id','event','action','rationale','source_revision','evidence','specification','finding','wait_for','next_question'}
    if config.get("numerical_pipeline") == 1 and isinstance(value, dict) and "numerical_blocker" in value:
        from numerical_work import check_design
        require(value.get("action") in ("reason", "defer"), "unexpected numerical blocker")
        check_design(value["numerical_blocker"])
        fields.add("numerical_blocker")
    require(isinstance(value,dict) and set(value)==fields,'unknown feedback decision fields')
    require(isinstance(value['id'],str) and IDENT.fullmatch(value['id']),'invalid decision identity')
    require(isinstance(value['event'],str) and SHA.fullmatch(value['event']),'invalid decision event')
    require(value['action'] in ('assign','reason','defer','wait'),'invalid feedback action')
    safe_text(value['rationale'],2000);safe_text(value['next_question'],1000)
    require(isinstance(value['source_revision'],str) and REVISION.fullmatch(value['source_revision']),'invalid feedback source')
    safe_evidence(value['evidence'],value['source_revision'])
    require(isinstance(value['wait_for'],list) and len(value['wait_for'])<=20 and all(isinstance(x,str) and IDENT.fullmatch(x) for x in value['wait_for']),'invalid waiting jobs')
    require(value['wait_for']==sorted(set(value['wait_for'])),'duplicate waiting jobs')
    require(value['finding'] is None or isinstance(value['finding'],str) and IDENT.fullmatch(value['finding']),'invalid reasoning finding')
    if value['action']!='wait':
        require(isinstance(review,dict) and review.get('accepted') is True and review.get('independent') is True,'decision requires accepted independent review')
        require(review.get('decision_sha256')==digest(value) and review.get('source_revision')==value['source_revision'],'review does not bind exact decision')
        require(isinstance(review.get('reviewer'),str) and IDENT.fullmatch(review['reviewer']),'decision reviewer missing')
    if value['action']=='assign':
        spec=validate(value['specification'])
        require(spec.get('template') and spec.get('scientific_key'),'successor must be a registered reviewed template')
        if spec['type']=='full-alphabet-replay':
            require(all(config['source_hashes'].get(k)==v for k,v in spec['native_sha256'].items()),
                    'replay tools are absent or differ from installed manifest')
        require(value['source_revision']==config['revision'],'successor source is not installed')
        require(spec['provenance']=={'revision':config['revision'],'source_manifest':digest(config['source_hashes']),
                'environment':digest(config['environment']),'template':spec['template']},'successor provenance differs from installed source')
        require(review.get('source_manifest_sha256')==digest(config['source_hashes']),'decision review does not bind installed manifest')
    else:require(value['specification'] is None,'unexpected successor specification')
    if value["action"] != "assign" or config.get("numerical_pipeline") != 1:
        require((value['action']=='reason')==(value['finding'] is not None),'reasoning action requires one reviewed finding')
    require((value['action']=='wait')==bool(value['wait_for']),'wait requires existing unfinished jobs')


def evidence_ancestor(db,event):
    """Follow retained reconsiderations back to the evidence they deferred."""
    seen=set()
    while event['kind']=='reconsideration' or (event['kind']=='cycle_review' and 'previous_decision' in json.loads(event['payload'])):
        require(event['id'] not in seen and len(seen)<1000,'invalid reconsideration ancestry')
        seen.add(event['id'])
        payload=json.loads(event['payload'])
        parent=payload['decision'] if event['kind']=='reconsideration' else payload['previous_decision']
        decision=db.execute('select event from feedback_decisions where id=?',(parent,)).fetchone()
        require(decision is not None,'missing reconsideration decision')
        event=db.execute('select * from feedback_events where id=?',(decision[0],)).fetchone()
        require(event is not None,'missing reconsideration evidence')
    return event


def resolve(root,db,cycle,value,review,now,p):
    require(isinstance(value,dict) and isinstance(value.get('id'),str),'invalid decision identity')
    prior=db.execute('select * from feedback_decisions where id=?',(value['id'],)).fetchone()
    if prior:
        require(json.loads(prior['payload'])==value and prior['review_sha256']==(digest(review) if review else None),'decision identity collision')
        return {'unchanged':True,'decision':value['id']}
    config=read(Path(root)/'config.json')
    validate_decision(value,review,config,now,p)
    event=db.execute('select * from feedback_events where id=?',(value['event'],)).fetchone()
    require(event and event['state']=='claimed' and event['owner']==cycle,'claim feedback event before resolving')
    payload=json.loads(event['payload'])
    ancestor=evidence_ancestor(db,event)
    source=json.loads(ancestor['payload'])
    if ancestor['kind']=='verified_result':
        current=result_payload(root,db,source['job'])
        require(all(source[k]==v for k,v in current.items()),'claimed evidence changed')
    if event['kind']=='research_request':
        request=db.execute('select * from reasoning_requests where event=?',(payload['request'],)).fetchone()
        require(request and digest(json.loads(request['evidence']))==payload['evidence_sha256'],'claimed request changed')
    action=value['action'];spec=value['specification']
    if config.get("numerical_pipeline") == 1:
        import numerical_work
        numerical_work.admission(root, db, config, cycle, value, review, ancestor, now)
    if value['finding'] is not None:
        finding=db.execute('select * from controller_findings where id=?',(value['finding'],)).fetchone()
        require(finding and finding['review_sha256'] and json.loads(finding['payload'])['status']=='reviewed','reasoning finding not independently reviewed')
        require(json.loads(finding['payload'])['source_revision']==value['source_revision'],'reasoning finding source mismatch')
        require(review.get('finding_sha256')==finding['payload_sha256'],'decision does not bind actual reasoning artifact')
        recorded=[json.loads(r[0]) for r in db.execute("select data from controller_events where cycle=? and kind='finding'",(cycle,))]
        require(any(r.get('id')==value['finding'] and r.get('status')=='reviewed' and r.get('sha256')==finding['payload_sha256'] for r in recorded),
                'reasoning requires a fresh reviewed artifact in this cycle')
        require(not any(json.loads(r[0]).get('finding')==value['finding'] for r in db.execute('select payload from feedback_decisions')),
                'completed reasoning artifact already consumed')
    if action=='wait':
        require(event['kind']=='cycle_review','new evidence cannot be acknowledged merely by waiting')
        for job in value['wait_for']:
            r=db.execute('select j.state from jobs j join feedback_assignments a on a.job=j.id where j.id=?',(job,)).fetchone()
            require(r and r[0] in ('queued','running','incomplete','completed-unverified'),'waiting job is not a live feedback assignment')
    if action=='assign':
        if spec['type']=='prefix-compat':
            require(ancestor['kind']=='verified_result' and source['job']=='phase-map-343',
                    'prefix compatibility requires the verified phase-map parent')
            rows=unseal(read(Path(root)/'results'/'phase-map-343.json'))['rows']
            require(len(rows)==343 and [r.get('phase') for r in rows]==list(range(343))
                    and all(r.get('outcome')=='affine_bijection_no_phase_only_exclusion'
                            and r.get('root_count')==2401 and r.get('safe_increment_count')==468
                            and r.get('boundary_increment_count')==469 for r in rows),
                    'phase-map result does not justify prefix compatibility')
        if spec['type']=='increment':
            require(not db.execute("select 1 from campaign_state where key='retired'").fetchone(),
                    'retired increment experiment cannot be restarted by a feedback assignment')
            require(not db.execute('select 1 from campaign_assignments where fingerprint=?',(spec['scientific_key'],)).fetchone(),
                    'scientific assignment already exists in predecessor campaign')
        ctl=dict(db.execute('select key,value from control'))
        require(ctl.get('paused')!='1' and ctl.get('stop')!='1','research assignment held by worker pause or stop')
        require(not db.execute('select 1 from feedback_assignments where scientific_key=?',(spec['scientific_key'],)).fetchone(),'scientific assignment already exists')
        require(not db.execute('select 1 from jobs where id in (?,?)',(spec['id'],spec['id']+'-verify')).fetchone(),'successor job identity already exists')
        path=Path(root)/'specs'/(spec['id']+'.json')
        if path.exists():require(read(path)==spec,'orphan successor specification drift')
        else:atomic(path,spec)
    from supervisor import next_review
    reconsider=next_review(now,p) if action=='defer' else None
    db.execute('insert into feedback_decisions values (?,?,?,?,?,?,?)',(value['id'],value['event'],cycle,json.dumps(value,sort_keys=True),digest(review) if review else None,now,reconsider))
    if action=='assign':
        for role in ('compute','verify'):
            ident=spec['id']+('-verify' if role=='verify' else '')
            db.execute("insert into jobs(id,spec_id,spec_hash,role,dependency,state) values (?,?,?,?,?,'queued')",
                       (ident,spec['id'],digest(spec),role,spec['id'] if role=='verify' else None))
        generation=payload.get('generation',0)+1
        db.execute('insert into feedback_assignments values (?,?,?,?)',(spec['id'],value['id'],spec['scientific_key'],generation))
    db.execute("update feedback_events set state='resolved',resolved_by=? where id=?",(value['id'],value['event']))
    if event['kind']=='research_request':db.execute("update reasoning_requests set state='resolved' where event=?",(payload['request'],))
    return {'unchanged':False,'decision':value['id'],'action':action,'successor':spec['id'] if spec else None,'reconsider_at':reconsider}


def finish_guard(root,db,cycle,now,outcome):
    sync(root,db,now)
    require(not pending(db),'unresolved research handoff; claim and resolve every pending event before finishing')
    actions=[json.loads(r[0])['action'] for r in db.execute('select payload from feedback_decisions where cycle=?',(cycle,))]
    require(actions,'controller needs a concrete research disposition before finishing')
    require(outcome!='completed' or any(a!='defer' for a in actions),'blockers alone require a deferred or attention outcome')
    if read(Path(root) / "config.json").get("numerical_pipeline") == 1:
        from numerical_work import finish
        finish(db, cycle)


def status(db):
    return {'pending':[{'id':r['id'],'kind':r['kind'],'state':r['state'],'owner':r['owner'],'payload':json.loads(r['payload'])} for r in pending(db)],
            'decisions':[{'id':r['id'],'event':r['event'],'cycle':r['cycle'],'created':r['created'],'reconsider_at':r['reconsider_at'] if json.loads(r['payload'])['action']=='defer' else None,'decision':json.loads(r['payload'])} for r in db.execute('select * from feedback_decisions order by created desc limit 30')],
            'assignments':[dict(r) for r in db.execute('select a.*,j.state from feedback_assignments a join jobs j on j.id=a.job order by generation,job')]}
