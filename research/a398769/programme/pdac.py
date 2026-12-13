"""One synthetic drug-combination goal on the existing worker. No external inputs."""
import json
import time

import feedback
import pdac_controls
import runner
import supervisor
from common import digest, read, require


def latest(db):
    row = db.execute("select data from controller_events where kind='pdac' order by id desc limit 1").fetchone()
    if not row:
        return {"state": "unassigned", "receipt": "initial"}
    item = json.loads(row[0])
    require(isinstance(item, dict) and "receipt" in item, "invalid PDAC record")
    receipt = item.pop("receipt")
    require(receipt == digest(item), "PDAC receipt changed")
    return dict(item, receipt=receipt)


def record(db, now, cycle, **item):
    item.update(cycle=cycle, recorded=now)
    item["receipt"] = digest(item)
    supervisor.event(db, now, cycle, "pdac", item)
    return item


def inbox(db):
    try:
        return latest(db)
    except (ValueError, KeyError, TypeError):
        return {"state": "hold", "reason": "unreadable PDAC receipt"}


def decide(root, cycle, receipt, goal, summary):
    """The regular Codex review binds one decision to the exact previous return."""
    require(goal in ("vote-order", "pair-identity", "hold"), "unsupported goal")
    require(0 < len(summary.strip()) <= 600, "brief review required")
    with supervisor.session(root) as (db, p), db:
        db.execute("begin immediate")
        now = time.time()
        owner = supervisor.active_cycle(db, cycle, now, p)
        config = read(root / "config.json")
        require(p["enabled"] and p["feedback_required"] and config.get("result_loop") == 1
                and owner["trigger"] == "scheduled" and owner["native_turn_id"]
                and owner["native_thread_id"], "regular native review required")
        prior = latest(db)
        require(prior["receipt"] == receipt, "stale PDAC decision")
        if goal != "hold":
            require(prior["state"] in ("unassigned", "review", "hold"), "existing PDAC goal")
            require(not db.execute("""select 1 from controller_events where kind='pdac'
                and json_extract(data,'$.goal')=? and json_extract(data,'$.state')='review'""",
                                   (goal,)).fetchone(), "completed goal")
        return record(db, now, cycle, state="hold" if goal == "hold" else "queued",
                      goal=goal, summary=summary, revision=config["revision"], parent=receipt)


def tail(root, db, config, p, state, ready):
    # Called under dispatcher, peer and supervisor locks. No work on a held return.
    item = latest(db)
    if item["state"] != "queued" or item["revision"] != config["revision"] or state not in ("assigned", "idle"):
        return
    owner = db.execute("select state from controller_runs where id=?", (item["cycle"],)).fetchone()
    if not owner or owner[0] != "completed":
        return
    # A newly assigned Maths successor is due on the next ordinary wake.
    # No older queued, unverified or interrupted work may be bypassed.
    successor = None
    if state == "assigned":
        row = db.execute("""select j.id from result_wakes w join jobs j
            on j.id=json_extract(w.detail,'$.successor') where w.state='assigned'
            and j.state='queued' and j.attempts=0 order by w.rowid desc limit 1""").fetchone()
        if not row:
            return
        successor = row[0]
    def clear():
        # Preserve the next Maths dispatch reservation plus a full extra minute.
        spare = runner.LIMITS["worker_seconds_24h"] - runner.usage(db)
        return (spare >= 2 * runner.LIMITS["chunk_seconds"] + 60
                and ready(db, config, p, time.time(), new_successor=successor)
                and not feedback.pending(db)
                and not db.execute("""select 1 from feedback_assignments a join jobs j on j.id=a.job
                    where j.state='verified' and not exists (select 1 from feedback_events e
                    where e.source_key=j.id and e.kind='verified_result' and e.state='resolved')""").fetchone()
                and not db.execute("select 1 from reasoning_requests where state='awaiting_native_controller'").fetchone())
    if not clear():
        return
    start = time.time()
    if runner.violation(runner.observe_resources(root)) or time.time() - start >= 55:
        return
    with db:
        db.execute("begin immediate")
        if not clear() or latest(db) != item or read(root / "config.json") != config:
            return
        # Only pure finite arithmetic runs here. A crash rolls back all effects.
        try:
            result = pdac_controls.run(item["goal"])
            outcome = "review"
        except Exception as exc:
            result, outcome = {"error": type(exc).__name__}, "hold"
        end = time.time()
        db.execute("insert into coordination(started,ended,charged_seconds,outcome) values (?,?,?,?)",
                   (start, end, max(0, end-start), "pdac:"+outcome))
        return record(db, end, item["cycle"], state=outcome, goal=item["goal"],
                      revision=config["revision"], parent=item["receipt"], result=result)
