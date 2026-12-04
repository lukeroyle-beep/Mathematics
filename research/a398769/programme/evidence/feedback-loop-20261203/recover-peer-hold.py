"""One-time exact peer-deferral recovery; never dispatch or rewrite scientific state."""
import argparse, datetime as dt, hashlib, json, sqlite3, sys
from pathlib import Path
root=Path('/Users/lukesmacminim41/Research/runs/a398769')
out=Path('/private/tmp/a398769-complete-loop')
config=json.loads((root/'config.json').read_text());sys.path.insert(0,config['source'])
import runner
from common import require, digest, validate, read
from exclusive import peer_guard
parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
expected={'paused':'1','stop':'1','pause_kind':'integrity','reason':'Discrepancy: PDAC process/descendant ownership unresolved; exclusive dispatch refused'}
require(config['revision']=='b7e2dc92d1a5c65f70a6eebedad03e0a3712ee74','unexpected installed revision')
runner.snapshot_check(config);require(runner.environment()==config['environment'],'environment drift')
if args.apply:
    review=json.loads((out/'peer-recovery-review.json').read_text())
    require(review.get('accepted') is True and review.get('independent') is True,'independent review absent')
    require(review.get('script_sha256')==hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'recovery script changed after review')
with runner.dispatcher_lock(root) as lock:
    require(lock is not None,'dispatcher active')
    with peer_guard() as peer:
        require(bool(peer),'peer remains active')
        db=runner.connect(root)
        def preserved():
            names=[r[0] for r in db.execute("select name from sqlite_master where type='table' and name!='control' order by name")]
            return digest({n:[list(r) for r in db.execute('select * from "'+n.replace('"','""')+'" order by rowid')] for n in names})
        db.execute('begin immediate')
        try:
            ctl=runner.control(db)
            require(all(ctl.get(k)==v for k,v in expected.items()),'hold changed; no adoption')
            require(not ctl.get('cleanup_group') and ctl.get('cleanup_groups','[]') in ('','[]'),'cleanup unresolved')
            require(not db.execute('select 1 from attempts where ended is null').fetchone(),'attempt still open')
            require(not db.execute('select 1 from coordination where ended is null').fetchone(),'coordination still open')
            require(not db.execute("select 1 from jobs where state in ('running','failed','incomplete','completed-unverified')").fetchone(),'other unresolved work')
            job=dict(db.execute("select * from jobs where id='prefix-compat-343'").fetchone())
            require(job['state']=='queued' and job['attempts']==0 and job['spec_hash']=='79b44cd36794b854e0d8645e179e7b5ec849981d6322ba4fd2cdabbe8a352a6b','queued assignment changed')
            spec=read(root/'specs'/'prefix-compat-343.json');validate(spec)
            require(digest(spec)==job['spec_hash'],'queued specification bytes changed')
            require(spec['provenance']=={'revision':config['revision'],'source_manifest':digest(config['source_hashes']),'environment':digest(config['environment']),'template':spec['template']},'queued provenance changed')
            require(not any(p.name.startswith('prefix-compat-343') for folder in ('results','checkpoints') for p in (root/folder).iterdir()),'orphan output at zero attempts')
            verify=db.execute("select state,attempts from jobs where dependency='prefix-compat-343'").fetchall()
            require(len(verify)==1 and tuple(verify[0])==('queued',0),'verification job changed')
            before=preserved()
            receipt={'observed_at':dt.datetime.now(dt.timezone.utc).isoformat(),'applied':args.apply,'revision':config['revision'],'before_control':{k:ctl.get(k) for k in expected},'preserved_tables_sha256':before,'job':{k:job[k] for k in ('id','state','attempts','spec_hash')},'peer_absent_under_locks':True,'no_manual_dispatch':True}
            if args.apply:
                backup=out/'peer-recovery-state-before.sqlite3'
                require(not backup.exists(),'recovery backup already exists')
                read_db=sqlite3.connect('file:'+str(root/'state.sqlite3')+'?mode=ro',uri=True)
                backup_db=sqlite3.connect(backup);read_db.backup(backup_db);backup_db.close();read_db.close()
                values={'paused':'1','stop':'0','pause_kind':'recoverable','reason':'Reviewed transient peer hold; next scheduled wake must pass health and exclusive admission'}
                db.executemany('insert or replace into control values (?,?)',values.items())
                require(preserved()==before,'scientific or controller records changed')
                require({k:v for k,v in runner.control(db).items() if k not in expected}=={k:v for k,v in ctl.items() if k not in expected},'unrelated controls changed')
                receipt['after_control']=values
                db.commit()
            else:db.rollback()
            (out/('peer-recovery-applied.json' if args.apply else 'peer-recovery-preflight.json')).write_text(json.dumps(receipt,indent=2)+'\n')
            print(json.dumps(receipt,indent=2))
        except BaseException:db.rollback();raise
        finally:db.close()
