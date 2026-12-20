"""Local native review adapter. Never called by the dispatcher or a result session."""
import argparse
import contextlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import campaign_read as source
import request_channel as c
from request_channel import require

ROOT = Path.home() / "Research/runs/a398769"
RUNTIME = "1d7a5b0723dccde9d1d349b535d9fc6bc83d2fca"
MANIFEST = "06ef2109793d34b4674c1535fb35fd714969f81f6bcd75a9f7613580d45c5c4b"
AUTOMATION = "a398769-autonomous-research-and-site-updates"
KIND = "research_control_v1"
MATH = "mathematics"
CANCER = "pancreatic_cancer"
CANARY = source.CANARY
EDGES = {None: {"received"}, "received": {"accepted", "expired", "cancelled", "rejected"},
         "accepted": {"applied", "needs_reconciliation", "expired", "rejected"}}


def stamp():
    return c.clock(None).strftime("%Y-%m-%dT%H:%M:%SZ")


def snapshot():
    cfg = json.loads((ROOT / "config.json").read_bytes())
    path = ROOT / "snapshots" / RUNTIME
    require(cfg["revision"] == RUNTIME and cfg["source"] == str(path) and not path.is_symlink()
            and c.digest(cfg["source_hashes"]) == MANIFEST, "runtime needs compatibility review")
    require(all(not p.is_symlink() for p in path.iterdir())
            and {p.name: source.sha(p.read_bytes()) for p in path.iterdir() if p.is_file()}
            == cfg["source_hashes"], "snapshot changed")
    return cfg


@contextlib.contextmanager
def guarded(cycle):
    cfg = snapshot()
    sys.path.insert(0, cfg["source"])
    import exclusive
    import pdac
    import runner
    import supervisor
    with runner.dispatcher_lock(ROOT) as worker:
        require(worker is not None, "dispatcher busy")
        with exclusive.peer_guard() as peer:
            require(peer, "peer busy")
            with supervisor.session(ROOT) as (db, policy):
                require(snapshot() == cfg and runner.environment() == cfg["environment"],
                        "runtime changed")
                require(policy["enabled"] and policy["automation_id"] == AUTOMATION
                        and policy["feedback_required"] and policy["review_hours_local"] == [8, 20]
                        and policy["timezone"] == "Europe/London"
                        and cfg["campaign_generation_enabled"] is False, "incompatible policy")
                def owner():
                    row = supervisor.active_cycle(db, cycle, time.time(), policy)
                    require(row["trigger"] in ("scheduled", "commissioning")
                            and c.matches(row["native_thread_id"], c.UUID)
                            and c.matches(row["native_turn_id"], c.UUID), "native owner required")
                    return dict(cycle_id=cycle, thread_id=row["native_thread_id"],
                                turn_id=row["native_turn_id"])
                def state(project, pause):
                    require(owner() == native and snapshot() == cfg, "changed native owner or source")
                    return observe(db, project, pause, native, pdac.history(db)[0], cfg["revision"])
                native = owner()
                try:
                    yield db, native, state, supervisor.event
                finally:
                    db.rollback()


def observe(db, project, pause, native, pdac, revision):
    ctl = dict(db.execute("select key,value from control"))
    require(ctl["published_revision"] == revision and ctl["paused"] in ("0","1")
            and ctl["stop"] in ("0","1") and ctl["pause_kind"] in ("","operator","integrity","recoverable"),
            "unknown native controls")
    # The pinned runner uses INSERT OR REPLACE on the text-keyed stop row for
    # every stop, including a second stop with the same value. Never write it.
    generation, = db.execute("select rowid from control where key='stop'").fetchone()
    require(generation > 0 and ctl["stop"] == "0" and ctl["paused"] == "0"
            and ctl["pause_kind"] == "", "external stop, health or integrity hold")
    require(pdac["state"] in ("unassigned", "review", "hold", "queued"), "unknown secondary state")
    owner = [v[0] for v in db.execute("select id from controller_runs where ended is null")]
    busy = owner != [native["cycle_id"]] or bool(ctl["active_job"] or ctl.get("cleanup_group")
            or ("cleanup_groups" in ctl and json.loads(ctl["cleanup_groups"])))
    busy |= any(db.execute("select 1 from " + query + " limit 1").fetchone() is not None
                for query in ("controller_publication_claims where released is null",
                              "controller_publications where state='pending'",
                              "model_invocations where ended is null", "attempts where ended is null",
                              "coordination where ended is null", "jobs where state='running'",
                              "feedback_events e left join controller_runs r on e.owner=r.id "
                              "where e.state='claimed' and (r.id is null or "
                              "(r.ended is null and r.id!=(select id from controller_runs where ended is null limit 1)))"))
    failed = db.execute("select 1 from jobs where state='failed' limit 1").fetchone() is not None
    unresolved = db.execute("""select 1 from jobs j where state='blocked' and not exists
        (select 1 from campaign_dispositions a where a.job=j.spec_id and
         a.disposition='abandoned_uncomputed_after_three_chunks') limit 1""").fetchone() is not None
    if project == CANCER:
        unresolved |= pdac["state"] == "hold" and pdac["goal"] != "hold"
    result = dict(project=project, source_revision=revision, operator_paused=pause is not None,
                  pause_request_id=pause, stop_generation=generation, ownership_unresolved=busy,
                  integrity_hold=unresolved or ctl["pause_kind"] == "integrity", failed_verification=failed)
    c.validate_state(result)
    # A periodic reconsideration of this exact pause is controller bookkeeping.
    # It has no worker job and never releases another unresolved input.
    def unsettled():
        for kind, key in db.execute("select kind,source_key from feedback_events "
                                    "where state!='resolved' and kind!='cycle_review'"):
            if kind != "reconsideration" or not pause:
                return True
            row = db.execute("select payload from feedback_decisions where id=? and review_sha256!=''",
                             (key,)).fetchone()
            if not row:
                return True
            old = json.loads(row[0])
            if old["action"] != "defer" or old["rationale"] != "Operator pause " + pause:
                return True
        return False
    # Neither project may have autonomous work left when its review gate closes.
    idle = (pdac["state"] != "queued" if project == CANCER else not unsettled() and not any(
        db.execute("select 1 from " + query + " limit 1").fetchone() for query in (
            "jobs where state in ('queued','running','incomplete','completed-unverified')",
            "reasoning_requests where state='awaiting_native_controller'",
            "feedback_assignments a join jobs j on j.id=a.job where j.state='verified' and not exists "
            "(select 1 from feedback_events e where e.kind='verified_result' and e.source_key=j.id and e.state='resolved')")))
    return result, dict(idle=idle, paused_row=ctl["paused"], stop_row=ctl["stop"],
                        pdac_receipt=pdac["receipt"], active_owners=owner)


class Journal:
    """One hash-linked stream in the supervisor's existing append-only event log."""
    def __init__(self, db, native, state, emit, release):
        self.db, self.native, self.state, self.emit, self.release = db, native, state, emit, release
        self.last, self.effects, self.pauses = {}, {}, {}
        self.head, self.previous, self.confirmed = source.FIRST, None, False
        self.listed = {}
        self.replayed = False
        for row in db.execute("select cycle,data from controller_events where kind=? order by id", (KIND,)):
            record = json.loads(row[1])
            require(record["native"]["cycle_id"] == row[0], "cycle drift")
            self.consume(record)

    def consume(self, record):
        value = record["data"]
        require(record["sha256"] == c.digest(value) and value["previous"] == self.previous
                and record["native"] == value["native"], "broken control chain")
        self.head, self.previous = value["head"], record["sha256"]
        require(self.listed.items() <= value["listing"].items(), "request history drift")
        self.listed = value["listing"]
        ident, op = value["id"], value["op"]
        if op == "ack":
            old = self.last.get(ident)
            status = value["ack"]["status"]
            require(status in EDGES.get(old["ack"]["status"] if old else None, set())
                    and (not old or value["item"] == old["item"]), "invalid transition")
            self.last[ident] = value
        elif op == "effect":
            require(self.status(ident) == "accepted" and ident not in self.effects, "duplicate action")
            self.effects[ident] = value
            req = self.request(ident)
            if req["action"] == "pause_research":
                self.pauses[req["project"]] = ident
            elif req["action"] == "resume_research":
                require(self.pauses.pop(req["project"]) == req["parameters"]["pause_request_id"],
                        "resume drift")
        elif op == "replay":
            require(ident == CANARY and self.status(ident) == "applied" and
                    not self.replayed and value["binding"] == c.digest(self.last[ident]),
                    "invalid canary replay")
            self.replayed = True
        else:
            require(op == "confirm" and ident == CANARY and self.status(CANARY) == "applied"
                    and self.replayed and not self.confirmed, "invalid confirmation")
            self.confirmed = True

    def add(self, ident, op, **fields):
        data = dict(id=ident, op=op, previous=self.previous, native=self.native,
                    release=self.release, head=self.pin, listing=self.listing, **fields)
        row = dict(data=data, native=self.native, sha256=c.digest(data))
        self.emit(self.db, time.time(), self.native["cycle_id"], KIND, row)
        self.consume(row)

    def status(self, ident):
        return self.last[ident]["ack"]["status"] if ident in self.last else None

    def request(self, ident):
        return self.last[ident]["item"]["envelope"]["request"]

    def observe(self, project):
        # Read back the actual native event, including an uncommitted transition.
        latest = self.db.execute("""select data from controller_events where kind=?
            and json_extract(data,'$.data.op')='effect' and json_extract(data,'$.data.project')=?
            and json_extract(data,'$.data.action') in ('pause_research','resume_research')
            order by id desc limit 1""", (KIND,project)).fetchone()
        effect = json.loads(latest[0])["data"] if latest else None
        pause = effect["id"] if effect and effect["action"] == "pause_research" else None
        require(pause == self.pauses.get(project), "project gate readback mismatch")
        state, evidence = self.state(project, pause)
        require(not any(state[k] for k in ("ownership_unresolved","failed_verification","integrity_hold")),
                "protected native hold")
        return state, evidence

    def ack(self, ident, status, reason, before=None, **fields):
        item = self.batch[ident]
        env = item["envelope"]
        project = env["request"]["project"]
        after = self.observe(project)
        before = after if before is None else before
        ack = dict(schema_version=1, request_id=ident, request_sha256=env["sha256"],
                   project=project, native=self.native, status=status, recorded_at=stamp(),
                   before_state_sha256=c.digest(before[0]), after_state_sha256=c.digest(after[0]))
        observation = dict(native=self.native, observed_at=stamp(), request_sha256=env["sha256"],
                           status=status, before=before[0], after=after[0])
        c.validate_ack(ack, env, observation)
        self.add(ident, "ack", ack=ack, item=item, observation=observation,
                 guards=[before[1], after[1]], reason=reason, **fields)

    def begin(self):
        self.db.execute("begin immediate")
        last = self.db.execute("select data from controller_events where kind=? order by id desc limit 1",
                               (KIND,)).fetchone()
        require((json.loads(last[0])["sha256"] if last else None) == self.previous, "journal moved")

    def bind(self, pin, batch):
        self.pin, self.batch = pin, batch
        self.listing = {k:v["raw_sha256"] for k,v in batch.items()}
        require(self.listed.items() <= self.listing.items(), "missing or altered request")
        require(all(batch[k] == v["item"] for k,v in self.last.items()), "retained identity changed")

    def check_review(self, ident, review, confirm=False):
        c.fields(review, ("review_event","request_sha256","independent","accepted","reviewer","binding"))
        receipt = self.last[ident]
        require(review["independent"] is True and review["accepted"] is True
                and c.matches(review["reviewer"], c.IDENT)
                and review["request_sha256"] == receipt["ack"]["request_sha256"]
                and review["binding"] == c.digest(receipt), "review does not bind retained request")
        tag = "readback-" if confirm else "admit-"
        require(review["review_event"] == self.native["cycle_id"] + ":" + tag + ident,
                "reservation for another action")
        row = self.db.execute("""select mi.reserved,mi.ended from controller_reviews cr
            join model_invocations mi on mi.event=cr.event where cr.cycle=? and cr.event=?
            and mi.role='review' and mi.state='completed'""",
            (self.native["cycle_id"],review["review_event"])).fetchone()
        prior = self.db.execute("""select time from controller_events where kind=?
            and json_extract(data,'$.data.id')=? and json_extract(data,'$.data.op')=?
            order by id desc limit 1""", (KIND,ident,"replay" if confirm else "ack")).fetchone()
        require(prior and row and row[1] is not None and prior[0] <= row[0] <= row[1] <= time.time()
                and row[1]-row[0] <= 1200, "no completed review after required event")

    def reject_reason(self, req, before):
        state, evidence = before
        expected = req["expected"]
        if expected["source_revision"] != state["source_revision"]:
            return "stale source"
        if expected["state_sha256"] not in (None, c.digest(state)):
            return "stale state"
        action, params = req["action"], req["parameters"]
        if action == "cancel_request":
            target = params["target_request_id"]
            if (self.status(target) != "received" or self.request(target)["project"] != req["project"]
                    or target in self.effects or c.instant(self.request(target)["expires_at"]) <= c.clock(None)):
                return "target unavailable"
        elif action == "resume_research":
            prior = params["pause_request_id"]
            if (state["pause_request_id"] != prior or self.status(prior) != "applied"
                    or self.last[prior]["ack"]["after_state_sha256"] != c.digest(state)
                    or c.instant(req["created_at"]) <= c.instant(self.last[prior]["ack"]["recorded_at"])
                    or not evidence["idle"]):
                return "pause superseded or work pending"
        elif state["operator_paused"]:
            return "project paused"
        elif action == "pause_research" and not evidence["idle"]:
            return "project has unfinished work"
        return None

    def screen(self, ident):
        req = self.request(ident)
        before = self.observe(req["project"])
        if c.instant(req["expires_at"]) <= c.clock(None):
            self.ack(ident, "expired", "expiry reached")
        elif reason := self.reject_reason(req, before):
            self.ack(ident, "rejected", reason)
        else:
            return before
        return None

    def process(self, ident, operation, review=None):
        require(ident in self.batch and (self.confirmed or ident == CANARY), "canary first")
        self.begin()
        req = self.batch[ident]["envelope"]["request"]
        require(req["id"] == ident and operation in ("receive","apply","confirm"), "invalid selection")
        self.observe(req["project"])
        if self.status(ident) == "accepted":
            self.ack(ident, "needs_reconciliation", "interrupted after acceptance")
        elif (operation == "receive" and ident == CANARY and self.status(ident) == "applied"
              and not self.replayed):
            self.add(ident, "replay", binding=c.digest(self.last[ident]))
        elif operation == "confirm":
            require(ident == CANARY and self.status(ident) == "applied" and ident in self.effects and self.replayed,
                    "missing applied canary")
            if not self.confirmed:
                self.check_review(ident, review, confirm=True)
                self.add(ident, "confirm", review=review)
        elif operation == "receive" and self.status(ident) is None:
            self.ack(ident, "received", "pinned request recorded")
            self.screen(ident)
        elif operation == "apply" and self.status(ident) == "received":
            require(not any(self.status(i) in ("accepted","needs_reconciliation") for i in self.last),
                    "reconcile previous action")
            self.check_review(ident, review)
            if self.screen(ident):
                self.ack(ident, "accepted", "independent admission", review=review)
                self.db.commit()  # durable uncertainty boundary before any effect
                self.begin()
                if before := self.screen(ident):
                    if req["action"] == "cancel_request":
                        self.ack(req["parameters"]["target_request_id"], "cancelled", ident)
                    self.add(ident, "effect", action=req["action"], project=req["project"],
                             parameters=req["parameters"], review=review)
                    require(self.db.execute("select changes()").fetchone()[0] == 1, "effect not stored")
                    self.ack(ident, "applied", "recorded by native review", before, review=review)
        require(ident in self.last, "receive first")
        self.db.commit()
        return self.last[ident]

    def report(self):
        return dict(commit=self.pin, receiver=self.release, native=self.native, confirmed=self.confirmed,
                    states={k:self.state(k, self.pauses.get(k)) for k in sorted(c.PROJECTS)}, pauses=self.pauses,
                    requests={i:dict(envelope=v["envelope"], status=self.status(i),
                              binding=c.digest(self.last[i]) if i in self.last else None)
                              for i,v in self.batch.items()},
                    agenda=[dict(id=i, project=v["project"], action=v["action"], parameters=v["parameters"],
                                 applied=self.last[i]["ack"]["recorded_at"]) for i,v in self.effects.items()
                            if v["action"] in ("adopt_plan","investigate_blocker","review_priority")
                            and self.status(i) == "applied"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("cycle")
    parser.add_argument("operation", choices=("inspect","receive","apply","confirm"))
    parser.add_argument("id", nargs="?")
    args = parser.parse_args()
    release = HERE.name
    require(sys.platform == "darwin" and c.matches(release, c.REVISION), "installed Mac release required")
    review = source.parse(sys.stdin.buffer.read(c.MAX_BYTES+1)) if args.operation in ("apply","confirm") else None
    with guarded(args.cycle) as conn:
        initial = Journal(*conn, release)
    pin, batch = source.read(initial.head, release)
    with guarded(args.cycle) as conn:
        current = Journal(*conn, release)
        require(current.previous == initial.previous, "concurrent intake")
        current.bind(pin, batch)
        if args.operation == "inspect":
            current.begin()
            result = current.report()
        else:
            result = current.process(args.id, args.operation, review)
        print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
