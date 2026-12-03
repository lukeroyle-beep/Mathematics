import sys,fcntl,sqlite3,time
from pathlib import Path
ROOT=Path('/Users/lukesmacminim41/Research/runs/a398769')
REV='f6e687f65bd114b4e8128329b36394fe9c05d910'
SOURCE=ROOT/'snapshots'/REV
sys.path.insert(0,str(SOURCE))
import runner,activate
from common import read,require,atomic,digest,file_hash
from exclusive import peer_guard
review=read('/private/tmp/a398769-heartbeat-20261202-2000/independent-health-review.json')
activate.validate_review(review,SOURCE)
with runner.dispatcher_lock(ROOT) as lock:
 require(lock is not None,'dispatcher active')
 with peer_guard() as peer:
  require(peer,'research peer active')
  with (ROOT/'controller.lock').open('a+') as ctrl:
   fcntl.flock(ctrl,fcntl.LOCK_EX|fcntl.LOCK_NB)
   db=runner.connect(ROOT);before=runner.control(db);old=read(ROOT/'config.json')
   require(old['revision']==REV and old['source']==str(SOURCE),'wrong installed source')
   require(before.get('paused')=='1' and before.get('stop')=='1' and before.get('pause_kind')=='integrity' and before.get('reason')=='Discrepancy: runtime limits changed','hold differs')
   require(not db.execute('select 1 from attempts where ended is null').fetchone() and not db.execute('select 1 from coordination where ended is null').fetchone(),'unfinished accounting')
   require(old['limits']==dict(runner.LIMITS,collector_max_age_seconds=180),'difference exceeds obsolete collector field')
   require(old.get('household_dependencies') is False and old.get('service_fingerprints')=={},'decoupling absent')
   fixed=dict(old,limits=dict(runner.LIMITS))
   runner.snapshot_check(fixed)
   require(runner.environment()==fixed['environment'],'environment drift')
   backup=ROOT/'migrations'/('held-config-'+str(time.time_ns()));backup.mkdir()
   atomic(backup/'config-before.json',old);atomic(backup/'control-before.json',before)
   copy=sqlite3.connect(backup/'state-before.sqlite3');db.backup(copy);copy.close()
   receipt={'scope':'Align only the obsolete collector field with independently reviewed installed monitor; integrity stop retained pending new review','revision':REV,'before_sha256':digest(old),'after_sha256':digest(fixed),'removed_key':'collector_max_age_seconds','removed_value':180,'accepted_source_review_sha256':file_hash('/private/tmp/a398769-heartbeat-20261202-2000/independent-health-review.json'),'controls_changed':False}
   atomic(backup/'journal.json',dict(receipt,phase='prepared'))
   atomic(ROOT/'config.json',fixed)
   require(runner.control(db)==before,'stop controls changed')
   runner.snapshot_check(read(ROOT/'config.json'))
   atomic(backup/'journal.json',dict(receipt,phase='configuration_aligned_still_held'))
   atomic('/private/tmp/a398769-heartbeat-20261203-0800/held-config-repair.json',dict(receipt,backup=str(backup)))
   print('Configuration aligned; exact integrity stop retained; backup '+str(backup))
