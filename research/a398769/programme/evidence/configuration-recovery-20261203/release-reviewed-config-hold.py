import sys,sqlite3,time
from pathlib import Path
ROOT=Path('/Users/lukesmacminim41/Research/runs/a398769')
REV='f6e687f65bd114b4e8128329b36394fe9c05d910'
sys.path.insert(0,str(ROOT/'snapshots'/REV))
import runner
from exclusive import peer_guard
from common import read,require,atomic,digest,file_hash
repair=read('/private/tmp/a398769-heartbeat-20261203-0800/held-config-repair.json')
review=read(sys.argv[1])
require(review.get('accepted') is True and review.get('independent') is True,'independent repair acceptance missing')
require(review.get('release_script_sha256')==file_hash(__file__) and review.get('repaired_config_sha256')==repair['after_sha256'],'review identity mismatch')
with runner.dispatcher_lock(ROOT) as lock:
 require(lock is not None,'dispatcher active')
 with peer_guard() as peer:
  require(peer,'research peer active')
  config=read(ROOT/'config.json');runner.snapshot_check(config)
  require(config['revision']==REV and digest(config)==repair['after_sha256'],'reviewed configuration changed')
  require(runner.environment()==config['environment'],'environment drift')
  db=runner.connect(ROOT);db.execute('begin immediate')
  try:
   ctl=runner.control(db)
   require(ctl.get('paused')=='1' and ctl.get('stop')=='1' and ctl.get('pause_kind')=='integrity' and ctl.get('reason')=='Discrepancy: runtime limits changed','exact diagnosed hold no longer present')
   require(not ctl.get('active_job') and not ctl.get('cleanup_group') and ctl.get('cleanup_groups','[]')=='[]','process ownership unresolved')
   require(not db.execute("select 1 from jobs where state in ('running','incomplete','completed-unverified','failed')").fetchone(),'unfinished or failed scientific job')
   require(not db.execute('select 1 from attempts where ended is null').fetchone() and not db.execute('select 1 from coordination where ended is null').fetchone(),'unfinished accounting')
   require(db.execute("select state,attempts from jobs where id='increment-1687'").fetchone()[:] == ('blocked',3),'abandoned attempt history changed')
   before_jobs=[dict(r) for r in db.execute('select * from jobs order by id')]
   before_attempts=[dict(r) for r in db.execute('select * from attempts order by id')]
   values={'paused':'1','stop':'0','pause_kind':'recoverable','reason':'reviewed obsolete collector configuration repaired; fresh host admission required'}
   db.executemany('insert or replace into control values(?,?)',values.items())
   data={'review_sha256':file_hash(sys.argv[1]),'config_sha256':digest(config),'before':ctl,'after':values,'scientific_jobs_changed':False,'fresh_dispatch_admission_required':True}
   db.execute('insert into events(time,kind,data) values(?,?,?)',(time.time(),'reviewed_config_hold_adoption',__import__('json').dumps(data,sort_keys=True)))
   require([dict(r) for r in db.execute('select * from jobs order by id')]==before_jobs and [dict(r) for r in db.execute('select * from attempts order by id')]==before_attempts,'scientific history changed')
   db.commit()
  except BaseException:
   db.rollback();raise
  atomic('/private/tmp/a398769-heartbeat-20261203-0800/hold-adoption.json',data)
  print('Exact diagnosed hold adopted as recoverable; fresh scheduled host admission required.')
