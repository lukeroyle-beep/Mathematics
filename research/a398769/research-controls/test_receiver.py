"""Isolated journals and pinned Git trees. No live control or network."""
import datetime as dt
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

import campaign_read as s
import receiver as r
import request_channel as c

NATIVE = dict(cycle_id="controller-"+"2"*32, thread_id="33333333-3333-3333-3333-333333333333",
              turn_id="44444444-4444-4444-4444-444444444444")
NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
C = s.CANARY
A = "priority-review"
B = "other-project"
F = "cancel-pending"


def fmt(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def item(ident=A, project=r.MATH, action="review_priority", params=None, state=None, expired=False):
    if params is None:
        params = dict(priority="normal",focus="operational_review")
    req = dict(schema_version=1, id=ident, project=project, action=action,
               created_at=fmt(NOW-dt.timedelta(hours=2)), expires_at=fmt(NOW+dt.timedelta(hours=-1 if expired else 2)),
               expected=dict(source_revision=r.RUNTIME,state_sha256=state), parameters=params)
    return seal(req)


def seal(req):
    env = dict(request=req,sha256=c.digest(req))
    c.validate_request(env,allow_expired=True)
    return dict(raw_sha256=s.sha(c.canonical(env)),envelope=env)


def emit(db, when, cycle, kind, data):
    db.execute("insert into controller_events(time,cycle,kind,data) values (?,?,?,?)",
               (when,cycle,kind,json.dumps(data)))


class JournalTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
         create table controller_events(id integer primary key,time,cycle,kind,data);
         create table controller_reviews(event,cycle);
         create table model_invocations(event,reserved,ended,role,state);
         create table control(key text primary key, value text not null);
         insert into control values ('paused','0'),('stop','0'),('pause_kind',''),('active_job','');
         create table controller_runs(id,ended);
         create table controller_publication_claims(released);
         create table controller_publications(state);
         create table attempts(ended);
         create table coordination(ended);
         create table jobs(id,state,spec_id);
         create table feedback_events(kind,state,owner,source_key);
         create table feedback_assignments(job);
         create table feedback_decisions(id,payload,review_sha256);
         create table reasoning_requests(state);
         create table campaign_dispositions(job,disposition);
        """)
        self.db.execute("insert into controller_runs values (?,null)", (NATIVE["cycle_id"],))
        self.db.execute("insert into control values ('published_revision',?)", (r.RUNTIME,))
        self.db.commit()
        self.cancer = dict(state="hold",goal="hold",receipt="7"*64)
        self.batch = {C:item(C)}
        self.fault = None

    def state(self, project, pause):
        return r.observe(self.db,project,pause,NATIVE,self.cancer,r.RUNTIME)

    def open(self):
        def insert(*args):
            emit(*args)
            if self.fault == args[-1]["data"]["op"]:
                raise RuntimeError("interrupted")
        self.j = r.Journal(self.db,NATIVE,self.state,insert,"a"*40)
        self.j.bind("b"*40,self.batch)

    def do(self, ident, op="receive", review=None):
        self.open()
        return self.j.process(ident,op,review)

    def review(self, ident, confirm=False):
        event=NATIVE["cycle_id"]+(":readback-" if confirm else ":admit-")+ident
        self.db.execute("insert into controller_reviews values (?,?)",(event,NATIVE["cycle_id"]))
        self.db.execute("insert into model_invocations values (?,?,?,'review','completed')",
                        (event,time.time(),time.time()))
        self.db.commit()
        return dict(review_event=event,independent=True,accepted=True,reviewer="review-test",
                    request_sha256=self.batch[ident]["envelope"]["sha256"],
                    binding=c.digest(self.j.last[ident]))

    def apply(self, ident):
        self.do(ident)
        return self.do(ident,"apply",self.review(ident))

    def bootstrap(self):
        first = self.apply(C)
        self.assertEqual(self.do(C),first)
        self.do(C,"confirm",self.review(C,True))
        self.assertTrue(self.j.confirmed)

    def test_bootstrap_order_and_replay(self):
        self.batch[A]=item()
        with self.assertRaises(c.InvalidRequest): self.do(A)
        self.apply(C)
        with self.assertRaises(c.InvalidRequest): self.do(C,"confirm",None)
        self.db.rollback()
        with self.assertRaises(c.InvalidRequest): self.do(A)
        self.do(C)
        self.do(C,"confirm",self.review(C,True))
        old=self.do(C)
        self.assertEqual(self.do(C),old)
        self.assertEqual(len(self.j.effects),1)
        self.assertEqual(len(self.j.report()["agenda"]),1)

    def test_early_readback_cannot_confirm(self):
        self.apply(C)
        premature=self.review(C,True)
        self.do(C)
        with self.assertRaisesRegex(c.InvalidRequest,"after required event"):
            self.do(C,"confirm",premature)
        self.db.rollback()
        self.assertFalse(self.j.confirmed)

    def test_reconsider_only_this_operator_pause(self):
        self.bootstrap()
        self.batch[A]=item(A,r.MATH,"pause_research",{})
        self.apply(A)
        self.db.execute("insert into feedback_events values ('reconsideration','pending',null,'held')")
        self.assertFalse(self.j.observe(r.MATH)[1]["idle"])
        for key in [B,A]:
            d=json.dumps(dict(action="defer",rationale="Operator pause "+key))
            self.db.execute("insert or replace into feedback_decisions(rowid,id,payload,review_sha256) values (1,'held',?,'checked')",(d,))
            self.assertEqual(self.j.observe(r.MATH)[1]["idle"],key==A)
        self.db.execute("insert into feedback_events values ('verified_result','pending',null,'return')")
        self.assertFalse(self.j.observe(r.MATH)[1]["idle"])

    def test_failed_secondary_goal_only_holds_that_project(self):
        self.bootstrap()
        self.cancer["goal"]="vote-order"
        self.assertTrue(self.j.report()["states"][r.CANCER][0]["integrity_hold"])
        self.assertFalse(self.j.report()["states"][r.MATH][0]["integrity_hold"])
        with self.assertRaises(c.InvalidRequest):self.j.observe(r.CANCER)

    def test_crash_after_acceptance(self):
        self.bootstrap()
        self.batch[A]=item()
        self.fault="effect"
        with self.assertRaises(RuntimeError): self.apply(A)
        self.db.rollback()
        self.assertEqual(self.do(A)["ack"]["status"],"needs_reconciliation")
        self.assertEqual(self.do(A,"apply")["ack"]["status"],"needs_reconciliation")
        self.assertNotIn(A,self.j.effects)

    def test_no_retained_edit_removal_or_corruption(self):
        self.bootstrap()
        original=self.batch.pop(C)
        with self.assertRaises(c.InvalidRequest):self.open()
        self.batch[C]=dict(original,raw_sha256="4"*64)
        with self.assertRaises(c.InvalidRequest):self.open()
        self.batch[C]=original
        self.db.execute("update controller_events set data=replace(data,'received','expired') where id=1")
        with self.assertRaises(c.InvalidRequest):self.open()

    def test_expired_and_stale(self):
        self.bootstrap()
        self.batch[A]=item(expired=True)
        self.assertEqual(self.do(A)["ack"]["status"],"expired")
        self.batch[B]=item(B,state="1"*64)
        self.assertEqual(self.do(B)["reason"],"stale state")
        self.batch[F]=item(F)
        q=self.batch[F]["envelope"]["request"]
        q["expected"]["source_revision"]="f"*40
        self.batch[F]=seal(q)
        self.assertEqual(self.do(F)["reason"],"stale source")

    def test_expiry_after_intake(self):
        self.bootstrap()
        self.batch[A]=item()
        self.do(A)
        later=NOW+dt.timedelta(hours=2)
        with patch.object(c,"clock",lambda t:t or later):
            self.assertEqual(self.do(A,"apply",self.review(A))["ack"]["status"],"expired")

    def test_cancel_only_unstarted_same_project(self):
        self.bootstrap()
        self.batch[A]=item()
        self.do(A)
        for key,proj,target in [(B,r.CANCER,A),("cancel-applied",r.MATH,C),(F,r.MATH,A)]:
            self.batch[key]=item(key,proj,"cancel_request",dict(target_request_id=target))
            self.assertEqual(self.apply(key)["ack"]["status"],"applied" if key==F else "rejected")
        self.assertEqual(self.do(A,"apply")["ack"]["status"],"cancelled")
        self.assertNotIn(A,self.j.effects)

    def test_documents_and_priorities(self):
        self.bootstrap()
        for p in (r.MATH,r.CANCER):
            for act in ("adopt_plan","review_priority","investigate_blocker"):
                name=(p+"-"+act).replace("_","-")
                doc=dict(document=dict(commit="1"*40,path="research/a398769/reviews/a.md",
                                       sha256="7"*64,repository=c.REPOSITORY))
                self.batch[name]=item(name,p,act,None if act=="review_priority" else doc)
                self.assertEqual(self.apply(name)["ack"]["status"],"applied")
        self.assertEqual(len(self.j.report()["agenda"]),7)

    def test_scope_and_exact_resume(self):
        self.bootstrap()
        for key,p in ((A,r.MATH),(B,r.CANCER)):
            self.batch[key]=item(key,p,"pause_research",{})
            paused=self.apply(key)
            self.assertEqual(self.j.pauses,{p:key})
            self.assertEqual(self.j.report()["states"][p][0]["pause_request_id"],key)
            for named in ("wrong-identity",key):
                name="resume-"+key+"-"+named
                req=item(name,p,"resume_research",dict(pause_request_id=named),
                         paused["ack"]["after_state_sha256"])["envelope"]["request"]
                req["created_at"]=fmt(NOW+dt.timedelta(seconds=2))
                self.batch[name]=seal(req)
                # Advance the synthetic wall clock through creation.
                with patch.object(c,"clock",lambda t:t or NOW+dt.timedelta(seconds=3)), patch.object(time,"time",return_value=NOW.timestamp()+3):
                    self.assertEqual(self.apply(name)["ack"]["status"],"applied" if named==key else "rejected")
            self.assertFalse(self.j.pauses)
            self.assertEqual(self.cancer["state"],"hold")

    def test_external_stop_and_changed_generation(self):
        self.bootstrap()
        self.batch[A]=item(A,r.MATH,"pause_research",{})
        pause=self.apply(A)
        self.db.execute("insert or replace into control values ('stop','1')")
        self.db.commit()
        with self.assertRaises(c.InvalidRequest):self.do(A)
        self.db.rollback()
        self.db.execute("insert or replace into control values ('stop','0')")
        self.db.commit()
        self.batch[B]=item(B,r.MATH,"resume_research",dict(pause_request_id=A),
                           pause["ack"]["after_state_sha256"])
        self.assertEqual(self.do(B)["reason"],"stale state")
        self.assertEqual(self.j.pauses,{r.MATH:A})

    def test_busy_and_protected_holds(self):
        self.bootstrap()
        self.batch[A]=item(A,r.MATH,"pause_research",{})
        self.db.execute("insert into jobs values ('old','queued','old')")
        self.db.commit()
        self.assertEqual(self.do(A)["ack"]["status"],"rejected")
        self.cancer["state"]="queued"
        self.batch[B]=item(B,r.CANCER,"pause_research",{})
        self.assertEqual(self.do(B)["ack"]["status"],"rejected")
        for sql in ("insert into jobs values ('failed','failed','x')",
                    "insert into attempts values (null)",
                    "insert into jobs values ('held','blocked','x')",
                    "update control set value='integrity' where key='pause_kind'",
                    "delete from control where key='stop'"):
            self.db.execute(sql)
            with self.assertRaises((c.InvalidRequest,KeyError)): self.j.observe(r.MATH)
            self.db.rollback()

    def test_review_binding(self):
        self.do(C)
        review=self.review(C)
        for field in ("binding","review_event","request_sha256","independent"):
            with self.assertRaises(c.InvalidRequest): self.do(C,"apply",dict(review,**{field:None}))
            self.db.rollback()


class SourceTests(unittest.TestCase):
    def test_malformed_data(self):
        for data in (b'{"x":1,"x":2}',b'{"x": NaN}',b' '*65537):
            with self.assertRaises(ValueError): s.parse(data)

    def test_designated_branch(self):
        with patch.object(s,"run",return_value=b'{"ref":"refs/heads/main"}'):
            with self.assertRaises(c.InvalidRequest):s.tip()

    def test_pinned_listing(self):
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                return subprocess.check_output(["git","-c","user.name=fixture","-c","user.email=test@example.invalid",*args],
                                               cwd=d,stderr=subprocess.DEVNULL)
            git("init","-q")
            root=Path(d)/s.DIRECTORY
            requests=root/"requests"
            requests.mkdir(parents=True)
            for f in ("receiver.py","campaign_read.py","request_channel.py"):
                (root/f).write_bytes(Path(__file__).with_name(f).read_bytes())
            doc=root/"brief.md"
            doc.write_text("untrusted data")
            def commit():
                git("add",".")
                git("commit","-qm","fixture")
                return git("rev-parse","HEAD").decode().strip()
            first=commit()
            ref=dict(repository=c.REPOSITORY,commit=first,path=s.DIRECTORY+"/brief.md",sha256=s.sha(doc.read_bytes()))
            def write(name,entry):
                (requests/(name+".json")).write_bytes(c.canonical(entry["envelope"]))
            write(A,item(A,r.MATH,"adopt_plan",dict(document=ref)))
            release=commit()
            with patch.object(s,"FIRST",first),patch.object(s,"ORIGINAL",{}):
                self.assertEqual(list(s.listing(git,release,first,release)),[A])
                write(B,item(B,r.MATH,"investigate_blocker",dict(document=dict(ref,sha256="9"*64))))
                with self.assertRaises(c.InvalidRequest):s.listing(git,commit(),release,release)
                write(B,item(B))
                with self.assertRaises(c.InvalidRequest):s.listing(git,commit(),release,release)
                with patch.object(s,"FIRST",git("rev-parse","HEAD").decode().strip()):
                    (requests/"bad-link.json").symlink_to(doc)
                    with self.assertRaises(c.InvalidRequest):s.listing(git,commit(),release,release)
                    for i in range(100):write("long-name-"+str(i),item("long-name-"+str(i)))
                    with self.assertRaisesRegex(c.InvalidRequest,"excessive"):s.listing(git,commit(),release,release)


if __name__ == "__main__":
    unittest.main()
