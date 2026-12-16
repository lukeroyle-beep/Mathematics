import copy
import datetime as dt
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("request_channel", Path(__file__).with_name("request_channel.py"))
c = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(c)
NOW = dt.datetime(2026, 12, 16, 16, 0, tzinfo=dt.timezone.utc)


def request(action="adopt_plan", project="mathematics"):
    params = {
        "adopt_plan": {"document": {"repository": c.REPOSITORY, "commit": "a" * 40,
                                    "path": "research/a398769/programme/SUNDAY_PLAN.md", "sha256": "b" * 64}},
        "investigate_blocker": {"document": {"repository": c.REPOSITORY, "commit": "a" * 40,
                                             "path": "research/a398769/reviews/2026-12-16/blocker.md", "sha256": "b" * 64}},
        "review_priority": {"focus": "independent_verification", "priority": "next_available"},
        "pause_research": {}, "resume_research": {"pause_request_id": "pause-research-001"},
        "cancel_request": {"target_request_id": "adopt-plan-001"},
    }
    body = dict(schema_version=1, id="research-request-001", project=project, action=action,
                created_at="2026-12-16T15:00:00Z", expires_at="2026-12-20T23:59:59Z",
                expected={"source_revision": "a" * 40, "state_sha256": "b" * 64 if action == "resume_research" else None},
                parameters=params[action])
    return {"request": body, "sha256": c.digest(body)}


def reseal(envelope):
    envelope["sha256"] = c.digest(envelope["request"])
    return envelope


def acknowledgement(action="adopt_plan", status="applied"):
    env = request(action)
    before = dict(project="mathematics", source_revision="a" * 40, operator_paused=action == "resume_research",
                  integrity_hold=False, failed_verification=False, ownership_unresolved=False,
                  stop_generation=4, pause_request_id="pause-research-001" if action == "resume_research" else None)
    after = dict(before)
    if action == "resume_research":
        env["request"]["expected"]["state_sha256"] = c.digest(before)
        reseal(env)
        after["operator_paused"] = False
    if action == "pause_research":
        after["operator_paused"] = True
        after["pause_request_id"] = env["request"]["id"]
    native = dict(cycle_id="controller-" + "1" * 32, thread_id="11111111-1111-1111-1111-111111111111",
                  turn_id="22222222-2222-2222-2222-222222222222")
    ack = dict(schema_version=1, request_id=env["request"]["id"], request_sha256=env["sha256"], project="mathematics",
               status=status, recorded_at="2026-12-16T15:30:00Z", native=native,
               before_state_sha256=c.digest(before), after_state_sha256=c.digest(after))
    observation = dict(native=copy.deepcopy(native), observed_at="2026-12-16T15:35:00Z", request_sha256=env["sha256"],
                       status=status, before=before, after=after)
    return env, ack, observation


class RequestTests(unittest.TestCase):
    def test_all_supported_actions_and_projects(self):
        for project in c.PROJECTS:
            for action in c.ACTIONS:
                with self.subTest(project=project, action=action):
                    c.validate_request(request(action, project), NOW)

    def test_expiry_boundary_and_invalid_lifetime(self):
        env = request()
        c.validate_request(env, c.instant(env["request"]["expires_at"]) - dt.timedelta(seconds=1))
        with self.assertRaises(c.InvalidRequest):
            c.validate_request(env, c.instant(env["request"]["expires_at"]))
        for value in ("2026-12-16T15:00:00Z", "2027-01-01T00:00:00Z", "2026-02-30T00:00:00Z"):
            env = request(); env["request"]["expires_at"] = value
            with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)

    def test_future_and_naive_time(self):
        env = request(); env["request"]["created_at"] = "2026-12-16T16:02:01Z"
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)
        with self.assertRaises(c.InvalidRequest): c.validate_request(request(), NOW.replace(tzinfo=None))

    def test_duplicate_key_and_nonfinite_json(self):
        for raw in ('{"request":1,"request":2}', '{"x": NaN}'):
            with tempfile.TemporaryDirectory() as root:
                p = Path(root) / "request.json"; p.write_text(raw)
                with self.assertRaises(c.InvalidRequest): c.read_json(p)

    def test_byte_limit(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / "request.json"; p.write_bytes(b" " * (c.MAX_BYTES + 1))
            with self.assertRaises(c.InvalidRequest): c.read_json(p)

    def test_no_commands_unknown_fields_or_new_actions(self):
        for location in ("request", "parameters", "expected"):
            env = request()
            target = env["request"] if location == "request" else env["request"][location]
            target["command"] = "touch /tmp/unwanted"
            with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)
        env = request(); env["request"]["action"] = "execute_shell"
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)

    def test_paths_and_repository_are_restricted(self):
        for path in ("/tmp/plan.md", "research/a398769/programme/../plan.md", "research/a398769/programme/.hidden.md",
                     "research/a398769/programme/a.py", "https://example.com/plan.md",
                     "research/a398769/programme/a%2Fb.md", "research/a398769/programme//a.md"):
            env = request(); env["request"]["parameters"]["document"]["path"] = path
            with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)
        env = request(); env["request"]["parameters"]["document"]["repository"] = "attacker/Mathematics"
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)

    def test_unpinned_document_and_digest_tampering(self):
        env = request(); env["request"]["parameters"]["document"]["commit"] = "main"
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)
        env = request(); env["request"]["expires_at"] = "2026-12-19T00:00:00Z"
        with self.assertRaises(c.InvalidRequest): c.validate_request(env, NOW)

    def test_scope_and_boolean_version(self):
        env = request("review_priority", "pancreatic_cancer")
        env["request"]["parameters"]["focus"] = "full_conjecture"
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)
        env = request(); env["request"]["schema_version"] = True
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)

    def test_resume_requires_observed_state(self):
        env = request("resume_research"); env["request"]["expected"]["state_sha256"] = None
        with self.assertRaises(c.InvalidRequest): c.validate_request(reseal(env), NOW)

    def test_deduplication_and_changed_identity(self):
        env = request(); prior = {env["request"]["id"]: env["sha256"]}
        self.assertEqual(c.validate_batch([env, copy.deepcopy(env)], now=NOW), [env])
        self.assertEqual(c.validate_batch([env], seen=prior, now=NOW), [])
        changed = copy.deepcopy(env); changed["request"]["expires_at"] = "2026-12-19T00:00:00Z"
        with self.assertRaises(c.InvalidRequest): c.validate_batch([env, reseal(changed)], now=NOW)
        with self.assertRaises(c.InvalidRequest): c.validate_batch([changed], seen=prior, now=NOW)
        self.assertEqual(prior, {env["request"]["id"]: env["sha256"]})

    def test_known_expired_repeat_is_not_replayed(self):
        env = request(); prior = {env["request"]["id"]: env["sha256"]}
        later = NOW + dt.timedelta(days=6)
        self.assertEqual(c.validate_batch([env], seen=prior, now=later), [])
        with self.assertRaises(c.InvalidRequest): c.validate_batch([env], now=later)


class AckTests(unittest.TestCase):
    def test_independent_observation_is_required(self):
        env, ack, observed = acknowledgement()
        result = c.validate_ack(ack, env, observed, NOW)
        self.assertFalse(result["authenticity_established_by_validator"])
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, {}, NOW)
        observed["native"]["turn_id"] = "33333333-3333-3333-3333-333333333333"
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_receipt_request_and_state_mismatch(self):
        for target, key, value in (("ack", "request_sha256", "0" * 64), ("ack", "before_state_sha256", "0" * 64),
                                   ("observed", "status", "received")):
            env, ack, observed = acknowledgement()
            (ack if target == "ack" else observed)[key] = value
            with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_source_conflict(self):
        env, ack, observed = acknowledgement()
        observed["before"]["source_revision"] = "c" * 40
        ack["before_state_sha256"] = c.digest(observed["before"])
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_resume_protected_holds(self):
        for flag in ("integrity_hold", "failed_verification", "ownership_unresolved"):
            for phase in ("before", "after"):
                env, ack, observed = acknowledgement("resume_research")
                observed[phase][flag] = True
                ack[phase + "_state_sha256"] = c.digest(observed[phase])
                env["request"]["expected"]["state_sha256"] = c.digest(observed["before"])
                reseal(env); ack["request_sha256"] = observed["request_sha256"] = env["sha256"]
                with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_resume_rejects_new_stop_or_other_pause(self):
        for phase, key, value in (("after", "stop_generation", 5), ("before", "pause_request_id", "another-pause-001")):
            env, ack, observed = acknowledgement("resume_research")
            observed[phase][key] = value
            ack[phase + "_state_sha256"] = c.digest(observed[phase])
            env["request"]["expected"]["state_sha256"] = c.digest(observed["before"])
            reseal(env); ack["request_sha256"] = observed["request_sha256"] = env["sha256"]
            with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_pause_and_resume_observations(self):
        for action in ("pause_research", "resume_research"):
            env, ack, observed = acknowledgement(action)
            c.validate_ack(ack, env, observed, NOW)
            observed["after"]["operator_paused"] = action != "pause_research"
            ack["after_state_sha256"] = c.digest(observed["after"])
            with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_stale_state_blocks_application(self):
        env, ack, observed = acknowledgement("resume_research")
        env["request"]["expected"]["state_sha256"] = "0" * 64
        reseal(env); ack["request_sha256"] = observed["request_sha256"] = env["sha256"]
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_pause_preserves_holds_and_resume_preserves_source(self):
        env, ack, observed = acknowledgement("pause_research")
        observed["before"]["integrity_hold"] = True
        ack["before_state_sha256"] = c.digest(observed["before"])
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)
        observed["after"]["integrity_hold"] = True
        ack["after_state_sha256"] = c.digest(observed["after"])
        c.validate_ack(ack, env, observed, NOW)
        env, ack, observed = acknowledgement("resume_research")
        observed["after"]["source_revision"] = "d" * 40
        ack["after_state_sha256"] = c.digest(observed["after"])
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW)

    def test_expired_request_not_applied(self):
        env, ack, observed = acknowledgement()
        ack["recorded_at"] = observed["observed_at"] = env["request"]["expires_at"]
        with self.assertRaises(c.InvalidRequest): c.validate_ack(ack, env, observed, NOW + dt.timedelta(days=6))


if __name__ == "__main__":
    unittest.main()
