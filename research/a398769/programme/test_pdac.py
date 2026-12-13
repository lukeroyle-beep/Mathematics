"""Exercise the Mathematics worker and controller on temporary ledgers only."""
import contextlib
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

import pdac
import pdac_controls
import result_wake as wake
import runner
import supervisor
from common import Discrepancy


class SharedWorker(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = dict(result_loop=1, result_lane=wake.MECHANISM, revision="fixture",
                           feedback_protocol=1, numerical_pipeline=1, environment={},
                           autonomy_policy=dict(enabled=True, automation_id="fixture"))
        (self.root / "config.json").write_text(json.dumps(self.config))
        self.db = runner.connect(self.root)
        self.addCleanup(self.db.close)
        runner.schema(self.db)
        supervisor.schema(self.db)
        wake.schema(self.db)
        runner.set_control(self.db, published_revision="fixture", paused=0, stop=0)
        self.p = supervisor.policy(self.root)
        for m in (patch.object(supervisor, "next_review", side_effect=lambda t,p:t+4000),
                  patch.object(runner, "observe_resources", return_value={}),
                  patch.object(runner, "violation", return_value=None)):
            m.start()
            self.addCleanup(m.stop)

    def review(self, cycle="first", goal="vote-order", receipt="initial", complete=True):
        now = time.time()
        with self.db:
            self.db.execute("insert into controller_runs values(?, 'scheduled', ?, ?, null, 'running', null, null, 'thread', ?)",
                            (cycle, now, now, cycle))
        value = pdac.decide(self.root, cycle, receipt, goal, "Synthetic test only")
        if complete:
            with self.db:
                self.db.execute("update controller_runs set state='completed',ended=? where id=?", (time.time(),cycle))
        return value

    def tail(self, state="idle"):
        return pdac.tail(self.root,self.db,self.config,self.p,state,wake.ready)

    def dispatch(self):
        with patch.object(runner,"DEFAULT_ROOT",self.root), patch.object(runner,"snapshot_check"), \
             patch.object(runner,"environment",return_value={}), \
             patch.object(wake,"peer_guard",return_value=contextlib.nullcontext((7,))), \
             patch.object(wake,"status_check",side_effect=AssertionError("extra model check")):
            return wake.after_dispatch(self.root)

    def test_no_goal_no_work(self):
        self.assertEqual(self.dispatch(), "idle")
        self.assertEqual(pdac.inbox(self.db)["state"],"unassigned")
        self.assertEqual(runner.usage(self.db),0)

    def test_one_result_per_decision_and_review_binding(self):
        first = self.review()
        self.assertEqual(self.dispatch(),"idle")
        a = pdac.inbox(self.db)
        self.assertEqual(a["assignment"], first["receipt"])
        self.assertEqual(a["result"]["disagreements"],2896)
        self.assertGreater(runner.usage(self.db),0)
        self.assertEqual(self.dispatch(),"idle")
        self.assertEqual(a,pdac.inbox(self.db))
        second = self.review("second","pair-identity",a["receipt"])
        self.assertEqual(second["parent"],a["receipt"])
        self.dispatch()
        b = pdac.inbox(self.db)
        self.assertEqual(b["result"]["identity_rejections"],12)
        self.assertEqual(self.db.execute("select count(*) from jobs").fetchone()[0],0)
        self.review("third","hold",b["receipt"])
        self.assertIsNone(self.tail())

    def test_regular_inbox_keeps_research_separate(self):
        self.review()
        self.dispatch()
        now = time.time()
        with self.db:
            self.db.execute("insert into controller_runs values('next','scheduled',?,?,null,'running',null,null,'t','y')", (now,now))
        with patch.object(wake.numerical_work, 'offer_for_inbox', return_value={"state":"fixture"}):
            inbox = supervisor.feedback_action(self.root, "next", "inbox")
        self.assertEqual(inbox["pdac"]["state"], "review")
        self.assertEqual(inbox["pdac"]["result"]["disagreements"], 2896)
        self.assertEqual(inbox["automatic_returns"], [])
        self.assertNotIn("vote-order",json.dumps(inbox["events"]))
        with self.assertRaises(Discrepancy):
            pdac.decide(self.root,"next",inbox["pdac"]["receipt"],"vote-order","No repeats")

    def test_bad_or_repeated_decisions(self):
        self.review(complete=False)
        self.assertIsNone(self.tail())
        for receipt, goal in [("initial","hold"),(pdac.latest(self.db)["receipt"],"pair-identity"),
                              ("initial","run-file")]:
            with self.assertRaises(Discrepancy):
                pdac.decide(self.root,"first",receipt,goal,"unsupported")

    def test_protected_wakes(self):
        self.review()
        for state in ("stopped","held","pending","deferred"):
            self.assertIsNone(self.tail(state))
        with runner.dispatcher_lock(self.root):
            self.assertIsNone(self.dispatch())
        with patch.object(runner,"violation",return_value="pressure"):
            self.assertIsNone(self.tail())
        with patch.object(supervisor,"next_review",side_effect=lambda t,p:t+10):
            self.assertIsNone(self.tail())
        with patch.object(runner,"usage",return_value=runner.LIMITS["worker_seconds_24h"]):
            self.assertIsNone(self.tail())
        with patch.object(runner,"usage",return_value=runner.LIMITS["worker_seconds_24h"]-3600):
            self.assertIsNone(self.tail())
        for key, bad, good in [("stop","1","0"),("paused","1","0"),("cleanup_group","11",""),
                               ("published_revision","stale","fixture")]:
            runner.set_control(self.db,**{key:bad})
            self.assertIsNone(self.tail())
            runner.set_control(self.db,**{key:good})
        with self.db:
            self.db.execute("insert into feedback_events values ('p','verified_result','m','{}',1,'pending',null,null)")
        self.assertIsNone(self.tail())
        self.assertEqual(pdac.latest(self.db)["state"], "queued")

    def test_maths_first(self):
        self.review()
        with self.db:
            self.db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values ('m','m','x','compute','queued')")
        self.assertIsNone(self.tail())
        self.assertIsNone(self.tail("assigned"))
        with self.db:
            self.db.execute("insert into jobs(id,spec_id,spec_hash,role,state,dependency) values ('mv','m','x','verify','queued','m')")
        before = tuple(self.db.execute("select * from jobs where id='m'").fetchone())
        # Existing callback recorded its exact successor before returning.
        with self.db:
            self.db.execute("insert into feedback_events values('e','verified_result','old','{}',1,'resolved',null,'x')")
            self.db.execute("insert into coordination values(1,1,2,1,'result:assigned')")
            self.db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values ('old','old','x','compute','verified')")
            self.db.execute("insert into attempts(id,job,started,ended,charged_seconds,outcome) values (1,'old',1,2,1,'closed')")
            self.db.execute("insert into result_wakes values ('e','first','old',1,1,'assigned',1,null,?)",
                            (json.dumps({"successor":"m"}),))
        self.assertEqual(self.tail("assigned")["state"],"review")
        self.assertEqual(tuple(self.db.execute("select * from jobs where id='m'").fetchone()),before)

    def test_failure_does_not_pause_maths(self):
        self.review()
        with patch.object(pdac_controls,"run",side_effect=ValueError("fixture")):
            self.dispatch()
        self.assertEqual(pdac.latest(self.db)["state"],"hold")
        self.assertEqual(runner.control(self.db)["paused"],"0")
        self.assertIsNone(self.tail())

    def test_missed_review_and_recovery(self):
        a = self.review()
        with self.db:
            self.db.execute("update controller_runs set state='interrupted' where id='first'")
        self.assertIsNone(self.tail())
        b = self.review("second", "hold", a["receipt"])
        self.review("third", "vote-order", b["receipt"])
        self.assertEqual(self.tail()["state"], "review")

    def test_control_input_and_receipt_integrity(self):
        for a,b in [([],[]),([("x",2)],[("x",1)])]:
            with self.assertRaises(ValueError):
                pdac_controls._score(a,b)
        with self.assertRaises(ValueError):
            pdac_controls.run("real")
        self.review()
        with self.db:
            self.db.execute("update controller_events set data='null' where kind='pdac'")
        self.assertEqual(self.dispatch(),"idle")
        self.assertEqual(pdac.inbox(self.db)["state"],"hold")
        self.assertEqual(runner.usage(self.db),0)

    def test_only_ordered_goals_after_verified_history(self):
        with self.assertRaises(Discrepancy):
            self.review(goal="pair-identity")
        with self.assertRaises(Discrepancy):
            pdac.decide(self.root,"first","initial","vote-order","/private/tmp/no")
        pdac.decide(self.root,"first","initial","vote-order","Check voting.")
        with self.db:
            self.db.execute("update controller_runs set state='completed'")
        self.dispatch()
        prior = self.review("second","hold",pdac.latest(self.db)["receipt"])
        with self.assertRaises(Discrepancy):
            self.review("third","vote-order",prior["receipt"])
        with self.db:
            self.db.execute("""update controller_events set data=json_set(data,'$.result.disagreements',1)
                               where kind='pdac' and json_extract(data,'$.state')='review'""")
        self.assertEqual(pdac.inbox(self.db)["state"],"hold")
        with self.assertRaises(Discrepancy):
            pdac.decide(self.root,"third",prior["receipt"],"pair-identity","Check matching.")

    def test_interruption_leaves_paid_hold_without_open_maths_reservation(self):
        assignment = self.review()
        with patch.object(pdac_controls,"run",side_effect=SystemExit):
            with self.assertRaises(SystemExit):
                self.dispatch()
        held = pdac.inbox(self.db)
        self.assertEqual((held["state"],held["parent"]),("hold",assignment["receipt"]))
        self.assertEqual(runner.usage(self.db),pdac.RESERVE)
        self.assertTrue(wake.ready(self.db,self.config,self.p,time.time()))
        self.assertIsNone(self.tail())
        with self.assertRaises(Discrepancy):
            self.review("second","pair-identity",held["receipt"])
        with self.assertRaises(Discrepancy):
            pdac.decide(self.root,"second",held["receipt"],"vote-order","Retry without reconciliation")

    def test_orphan_verifier_and_busy_peer_defer(self):
        self.review()
        with patch.object(wake,"peer_guard",return_value=contextlib.nullcontext(None)), \
             patch.object(runner,"DEFAULT_ROOT",self.root), patch.object(runner,"snapshot_check"), \
             patch.object(runner,"environment",return_value={}):
            self.assertIsNone(wake.after_dispatch(self.root))
        with self.db:
            self.db.execute("insert into jobs(id,spec_id,spec_hash,role,state) values ('v','x','x','verify','queued')")
        self.assertIsNone(self.tail())
        self.assertEqual(pdac.latest(self.db)["state"],"queued")
        self.assertEqual(runner.usage(self.db),0)

    def test_equal_length_duplicate_and_swapped_roles(self):
        a,b = (1,"A","B",1),(2,"A","B",1)
        for other in ([(a,1),(a,1)],[(a,1),((2,"B","A",1),0)]):
            with self.assertRaises(ValueError):
                pdac_controls._score([(a,1),(b,0)],other)

    def test_protected_capacity_and_stale_revision(self):
        self.review()
        self.assertIn("blocked",pdac.inbox(self.db,"later"))
        self.assertIsNone(pdac.tail(self.root,self.db,dict(self.config,revision="later"),
                                    self.p,"idle",wake.ready))
        with patch.object(runner,"usage",return_value=runner.LIMITS["worker_seconds_24h"]-3659):
            self.assertIsNone(self.tail())
        with self.db:
            self.db.execute("insert into controller_publication_claims(cycle,acquired,updated) values ('first',1,1)")
        self.assertIsNone(self.tail())
        self.assertEqual(pdac.latest(self.db)["state"],"queued")
