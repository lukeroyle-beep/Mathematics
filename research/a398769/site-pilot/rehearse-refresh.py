"""Exercise private Site preparation, packaging and native receipt bookkeeping entirely in staging."""
import argparse
from contextlib import closing
import datetime as dt
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

from install import install

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'programme'))
import runner
import supervisor
from common import digest, require

OWNER = 'fixture-owner@example.invalid'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def write(path, value):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(value))


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), '-c', 'user.name=Fixture',
                                    '-c', 'user.email=fixture@example.invalid', *args], text=True).strip()


def cycle(db, name, state, at):
    db.execute('INSERT INTO controller_runs (id,trigger,started,updated,ended,state) VALUES (?,?,?,?,?,?)',
               (name, 'staging', at-20, at, at, state))


def claim(db, name, at):
    # Fixture for ownership normally held after the supervisor finishes a turn.
    # A deferred run creates ledger bookkeeping only; no new research observation.
    cycle(db, name, 'deferred', at)
    db.execute('INSERT INTO controller_publication_claims(cycle,acquired,updated) VALUES (?,?,?)',(name,at,at))


def seed(work, site, runtime, at):
    source = work/'a398769-campaign'
    source.mkdir()
    git(source,'init','--quiet')
    proof = 'research/a398769/reviews/fixture/independent-review.json'
    write(source/proof, {'independent':True,'accepted':True,'fixture':True})
    git(source,'add','.')
    git(source,'commit','--quiet','-m','Reviewed staging evidence')
    commit = git(source,'rev-parse','HEAD')
    refs = [{'label':'Independent review','url':f'https://github.com/lukeroyle-beep/Mathematics/blob/{commit}/{proof}'}]
    finding = dict(id='fixture-finding',title='Staging finding',summary='Staging evidence only.',
                   status='reviewed',source_revision=commit,evidence=refs)
    decision = dict(finding=finding['id'],source_revision=commit,evidence=refs)
    completed = supervisor.iso(at-10)
    receipt = dict(accepted=True,independent=True,cycle='prior',review_event='prior:review',
                   reviewed_at=completed, decision_sha256=digest(decision),finding_sha256=digest(finding),
                   source_revision=commit,mathematical_review_sha256=hashlib.sha256((source/proof).read_bytes()).hexdigest())
    write(work/'a398769-private-evidence/2000-01-01-fixture/decision-review.json', receipt)
    runtime.mkdir()
    fixtures = site/'tests/fixtures'
    status = json.loads((fixtures/'status.json').read_text())
    status['observed'] = dt.datetime.fromtimestamp(at, ZoneInfo('Europe/London')).strftime('%Y-%m-%d %H:%M:%S %Z')
    write(runtime/'status.json',status)
    write(runtime/'autonomy.json',dict(schema_version=1,state='scheduled',cadence_seconds=43200,observed_at=supervisor.iso(at),
          last_started_at=supervisor.iso(at-20),last_completed_at=supervisor.iso(at),next_review_at=None,findings=[finding]))
    for folder in ('specs','results'):
        (runtime/folder).mkdir()
    shutil.copyfile(fixtures/'overlap-small-spec.json',runtime/'specs/overlap-small.json')
    for name in ('overlap-small.json','overlap-small-verify.json'):
        shutil.copyfile(site/'dashboard/evidence'/name,runtime/'results'/name)
    write(runtime/'config.json',{})
    db = runner.connect(runtime)
    try:
        runner.schema(db)
        supervisor.schema(db)
        with db:
            cycle(db, 'prior', 'completed', at)
            db.execute("INSERT INTO model_invocations VALUES ('prior:review','review',?,?,'completed','fixture','fixture')",(at-19,at-4))
            db.execute("INSERT INTO controller_reviews VALUES ('prior:review','prior',?)",(at-19,))
            db.execute('INSERT INTO controller_findings VALUES (?,?,?,?,?,?)',
                       (finding['id'],json.dumps(finding),digest(finding),digest(receipt),at-5,at))
            db.execute("INSERT INTO feedback_events (id,kind,source_key,payload,created,state) VALUES ('event','fixture','fixture','{}',?,'done')",(at,))
            db.execute("INSERT INTO feedback_decisions VALUES ('decision','event','prior',?,?,?,NULL)",
                       (json.dumps(decision),digest(receipt),at))
            claim(db,'publish-one',at+1)
    finally:
        db.close()
    return {'findingId':finding['id'],'sourceCommit':commit,'completedAt':completed,
            'proofLinks':[refs[0]['url']],'supplement':None}


def simulate(work, site, runtime, checker, packager, prepared, cycle_id, version):
    require(prepared['publicationDecision']=='publish','Unexpected publication')
    git(site,'add','-A')
    git(site,'commit','--quiet','-m',f'Simulated release {version}')
    archive = work/f'staging-{version}.tar.gz'
    subprocess.run(['node',str(packager),str(site),str(archive)],env={**os.environ,'COPYFILE_DISABLE':'1'},check=True,stdout=sys.stderr)
    archive_sha, worker = checker.inspect_archive(site,archive)
    entry = work/'extracted.mjs'
    entry.write_bytes(worker)
    check = subprocess.run(['node',str(HERE/'check-readback.mjs'),str(entry),str(site)],input=OWNER,
                           capture_output=True,text=True,check=True)
    output = json.loads(check.stdout.splitlines()[0])['ownerReadback']
    now = time.time()
    deployment = f'staging-deployment-{version}'
    saved = dict(id=f'staging-version-{version}',project_id=supervisor.SITE_ID,version_number=version,
                 deployment_id=deployment,source={'commit_sha':git(site,'rev-parse','HEAD')})
    native = dict(id=deployment,project_id=supervisor.SITE_ID,version_id=saved['id'],url=supervisor.SITE_URL,
                  type='publish',status='succeeded',has_mcp=True,updated_at=supervisor.iso(now))
    receipt = dict(status='succeeded',project_id=supervisor.SITE_ID,url=supervisor.SITE_URL,version=version,
                   deployment_id=deployment,source_commit=saved['source']['commit_sha'],native_deployment=native,
                   saved_version=saved,archive_sha256=archive_sha,content_sha256=prepared['contentSha256'],data_revision=prepared['dataRevision'])
    checker.check_record(site,archive,receipt,prepared)
    for bad in [dict(receipt, archive_sha256='0'*64),dict(receipt,native_deployment=dict(native,id='wrong'))]:
        try:
            checker.check_record(site,archive,bad,prepared)
        except ValueError:
            continue
        raise AssertionError('Invalid receipt accepted')
    write(work/f'a398769-private-evidence/2000-02-01-release-{version}/publication-receipt.json',receipt)
    supervisor.record_publication(runtime,cycle_id,supervisor.SITE_ID,prepared['dataRevision'],prepared['contentSha256'],
                                  version,deployment,supervisor.SITE_URL,'succeeded',receipt=receipt)
    supervisor.close_publication(runtime,cycle_id,'succeeded',prepared['dataRevision'],prepared['contentSha256'])
    return archive_sha, output


def rehearse(work, baseline, packager):
    site, runtime = work/'site', work/'runtime'
    subprocess.run(['git','clone','--quiet','--no-hardlinks',str(baseline),str(site)],check=True)
    install(site,OWNER)
    sys.path.insert(0,str(site/'scripts'))
    publisher = module('staged_publisher',site/'scripts/prepare-update.py')
    checker = module('archive_check',HERE/'check-archive.py')
    at = int(time.time())-60
    expected = seed(work,site,runtime,at)
    # Start this synthetic dataset without the unrelated private baseline pointer.
    pointer = site/'dashboard/data/mac-snapshot.json'
    pointer.unlink()
    def prepare():
        return publisher.prepare(runtime)
    def identity(report):
        return (report['dataRevision'],report['contentSha256'])
    first = prepare()
    sha1, output = simulate(work,site,runtime,checker,packager,first,'publish-one',101)
    require(output['lastVerifiedReview']==expected and output['latestCompletedRun']['reviewStatus']=='verified','Verified baseline mismatch')
    snapshot1 = pointer.read_bytes()
    second = prepare()
    require(second['publicationDecision']=='no_change' and identity(second)==identity(first)
            and second['acknowledgedArchiveSha256']==sha1 and pointer.read_bytes()==snapshot1,'Receipt triggered publication')

    with closing(sqlite3.connect(runtime/'state.sqlite3')) as db, db:
        claim(db,'publish-ui',at+2)
    unchanged = prepare()
    require(unchanged['publicationDecision']=='no_change','Ownership changed the publication decision')
    supervisor.close_publication(runtime,'publish-ui','no_change',*identity(unchanged))
    with closing(sqlite3.connect(runtime/'state.sqlite3')) as db, db:
        claim(db,'publish-css',at+3)
    with (site/'dashboard/styles.css').open('a') as css:
        css.write('\na:focus-visible { outline-offset: 4px; }\n')
    third = prepare()
    require(identity(third)[1]!=identity(first)[1],'UI change was ignored')
    retry = prepare()
    require(retry['publicationDecision']=='publish' and identity(retry)==identity(third),'Local prepare counted as a publish')
    sha2, output = simulate(work,site,runtime,checker,packager,third,'publish-css',102)
    require(output['latestVerifiedSitePublication']['version']==101,'Genuine release omitted the prior publication')
    fourth = prepare()
    require(fourth['publicationDecision']=='no_change' and identity(fourth)==identity(third)
            and fourth['acknowledgedArchiveSha256']==sha2 and sha1!=sha2,'UI change published twice')

    with closing(sqlite3.connect(runtime/'state.sqlite3')) as db, db:
        count = db.execute("SELECT count(*) FROM controller_publications WHERE state='succeeded'").fetchone()[0]
        cycle(db,'newer','completed',at+10)
        db.execute("INSERT INTO model_invocations VALUES ('newer:review','review',?,?,'completed','fixture','fixture')",(at+3,at+9))
        db.execute("INSERT INTO controller_reviews VALUES ('newer:review','newer',?)",(at+3,))
    require(count==2,'Unexpected successful publication count')
    newer = prepare()
    require(newer['publicationDecision']=='publish','Completed run not reflected in prepared data')
    run_check = subprocess.run(['node',str(HERE/'check-readback.mjs'),str(site/'dist/server/index.js'),str(site)],
                               input=OWNER,text=True,capture_output=True,check=True)
    status = json.loads(run_check.stdout.splitlines()[0])['ownerReadback']
    require(status['latestCompletedRun']=={'completedAt':supervisor.iso(at+10),'reviewStatus':'unverified'}
            and status['lastVerifiedReview']==expected,'Unverified run displaced or advanced verified evidence')
    return {'simulatedPublications':count,'preparations':[first,second,third,fourth],'archiveSha256':[sha1,sha2],
            'latestCompletedRun':status['latestCompletedRun'],'retainedReview':status['lastVerifiedReview']}


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private_static_checkout',type=Path)
    p.add_argument('sites_packager',type=Path)
    p.add_argument('--evidence',type=Path,help='Create a private directory containing the tested archives and results')
    args=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='a398769-refresh-') as scratch:
        work = Path(scratch)
        result = rehearse(work,args.private_static_checkout.resolve(),args.sites_packager.resolve())
        if args.evidence:
            args.evidence.mkdir(mode=0o700,parents=True,exist_ok=False)
            for archive in work.glob('staging-*.tar.gz'):
                shutil.copyfile(archive,args.evidence/archive.name)
            write(args.evidence/'refresh-results.json',result)
        print(json.dumps(result,indent=2))
