import hashlib
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from scripts import review_evidence as ev


class ReviewReceipts(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE controller_reviews (cycle, event);
            CREATE TABLE model_invocations (event, role, reserved, ended, state);
            CREATE TABLE controller_runs (id, state, ended);
            CREATE TABLE feedback_decisions (cycle, review_sha256, payload);
            CREATE TABLE controller_findings (id, payload, payload_sha256, review_sha256);
            CREATE TABLE controller_publications (site_id, state, version, updated, receipt_sha256, deployment_id, data_revision, content_sha256);
            INSERT INTO controller_reviews VALUES ('prior','prior:review');
            INSERT INTO model_invocations VALUES ('prior:review','review',0,100,'completed');
            INSERT INTO controller_runs VALUES ('prior','completed',130);
        """)
        self.revision = 'a' * 40
        self.url = ev.REPO + self.revision + '/research/a398769/reviews/day/independent-review.json'
        finding = {'id':'prior-finding','status':'reviewed','source_revision':self.revision,'evidence':[{'url':self.url}]}
        self.snapshot = {'autonomy':{'findings':[dict(id=finding['id'], sourceRevision=self.revision,
                                                    status='reviewed', evidence=finding['evidence'])]}}
        decision = {'finding':finding['id'],'source_revision':self.revision,'evidence':finding['evidence']}
        self.review = dict(accepted=True, independent=True, cycle='prior', review_event='prior:review',
                           reviewed_at='1970-01-01T00:01:20Z', decision_sha256=ev.receipt_digest(decision),
                           finding_sha256=ev.receipt_digest(finding), source_revision=self.revision,
                           mathematical_review_sha256=hashlib.sha256(b'verified bytes').hexdigest())
        self.db.execute('INSERT INTO controller_findings VALUES (?,?,?,?)',
                        (finding['id'], json.dumps(finding), ev.receipt_digest(finding), 'checked'))
        self.db.execute('INSERT INTO feedback_decisions VALUES (?,?,?)',
                        ('prior', ev.receipt_digest(self.review), json.dumps(decision)))
        self.path = self.folder / 'decision-review.json'
        self.path.write_text(json.dumps(self.review))

    def read_review(self, revision=None):
        def immutable_object(repo, commit, name):
            if commit == (revision or self.revision) and name.endswith('/independent-review.json'):
                return b'verified bytes'
        with patch.object(ev, 'git_blob', side_effect=immutable_object):
            return ev.reviews(self.db, self.snapshot, [self.folder], self.folder, Path.read_bytes, self.folder)

    def test_completion_is_receipt_time_during_active_successor(self):
        self.db.executescript("""
            INSERT INTO controller_runs VALUES ('active','running',null);
            INSERT INTO controller_reviews VALUES ('active','active:review');
            INSERT INTO model_invocations VALUES ('active:review','review',180,null,'reserved');
        """)
        self.snapshot['canonicalRevision'] = 'b' * 40
        result, run = self.read_review()
        self.assertEqual(run['reviewStatus'], 'verified')
        self.assertEqual(result['completedAt'],'1970-01-01T00:01:20Z')
        self.assertEqual(result['sourceCommit'],self.revision)
        self.assertEqual(result['proofLinks'],[self.url])

    def test_missing_malformed_tampered_and_unpinned_evidence(self):
        self.assertIsNone(self.read_review(revision='b'*40)[0])
        for data in ['{', json.dumps(dict(self.review, accepted=False)),
                     json.dumps(dict(self.review, reviewed_at='1970-01-01T00:01:21Z'))]:
            self.path.write_text(data)
            self.assertIsNone(self.read_review()[0])
        self.path.unlink()
        self.assertIsNone(self.read_review()[0])

    def test_reserved_or_unfinished_only_is_unknown(self):
        self.db.execute("UPDATE model_invocations SET state='reserved'")
        self.assertIsNone(self.read_review()[0])

    def test_completed_successor_without_accepted_receipt_keeps_valid_prior_proof(self):
        self.db.execute("INSERT INTO controller_runs VALUES ('new','completed',210)")
        for with_review in (False, True):
            if with_review:
                self.db.execute("INSERT INTO controller_reviews VALUES ('new','new:review')")
                self.db.execute("INSERT INTO model_invocations VALUES ('new:review','review',170,205,'completed')")
            verified, run = self.read_review()
            self.assertEqual(run, {'reviewStatus':'unverified','completedAt':'1970-01-01T00:03:30Z'})
            self.assertEqual(verified['completedAt'], '1970-01-01T00:01:20Z')
            self.assertEqual(verified['sourceCommit'], self.revision)
            self.assertEqual(verified['proofLinks'], [self.url])
        self.snapshot['autonomy']['findings'] = []
        self.assertEqual(self.read_review()[0], verified)
        self.assertIsNone(self.read_review(revision='b'*40)[0])

    def test_publication_requires_exact_native_success_for_this_site(self):
        native = dict(id='dep', version_id='ver', project_id=ev.PROJECT, type='publish', url=ev.ORIGIN,
                      status='succeeded', updated_at='1970-01-01T00:02:30Z')
        saved = dict(id='ver', deployment_id='dep', project_id=ev.PROJECT, version_number=7,
                     source={'commit_sha':'f'*40})
        receipt = dict(status='succeeded', url=ev.ORIGIN, project_id=ev.PROJECT, native_deployment=native, saved_version=saved,
                       data_revision='data',content_sha256='content',source_commit='f'*40,deployment_id='dep',version=7)
        path = self.folder/'publication-receipt.json'
        path.write_text(json.dumps(receipt))
        self.db.execute('INSERT INTO controller_publications VALUES (?,?,?,?,?,?,?,?)',
                        (ev.PROJECT, 'succeeded', 7, 160, ev.receipt_digest(receipt), 'dep','data','content'))
        read = lambda: ev.publication(self.db,[self.folder],Path.read_bytes)
        self.assertEqual(read(),{'version':7,'publishedAt':'1970-01-01T00:02:30Z','dataRevision':'data',
                                 'contentSha256':'content','archiveSha256':None})
        self.db.execute("UPDATE controller_publications SET state='pending'")
        self.assertIsNone(read())
        self.db.execute("UPDATE controller_publications SET state='succeeded'")
        for field,value in [('project_id','other'),('status','failed'),('id','wrong')]:
            altered=dict(receipt,native_deployment=dict(native,**{field:value}))
            path.write_text(json.dumps(altered))
            self.db.execute('UPDATE controller_publications SET receipt_sha256=?',(ev.receipt_digest(altered),))
            self.assertIsNone(read())
