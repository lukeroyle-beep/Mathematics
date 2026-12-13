"""Two synthetic PCR-004 controls on the existing dispatcher. No study inputs."""
import json
import time

import feedback
import pdac_controls
import runner
import supervisor
from common import digest, read, require


GOALS = ("vote-order", "pair-identity")
RESERVE = 60  # Seconds. Even an interrupted check must leave room for Maths.


def history(db):
    """Verify the decision chain, including completions behind later holds."""
    last = {"state": "unassigned", "receipt": "initial"}
    completed = []
    for row in db.execute("select data,cycle from controller_events where kind='pdac' order by id"):
        item = json.loads(row[0])
        require(isinstance(item, dict) and item.get("cycle") == row[1]
                and item.get("parent") == last["receipt"], "broken PDAC history")
        receipt = item.pop("receipt")
        require(receipt == digest(item), "PDAC receipt changed")
        if item["state"] == "review":
            completed.append(item["goal"])
            require(tuple(completed) == GOALS[:len(completed)], "invalid PDAC completion order")
        last = dict(item, receipt=receipt)
    return last, completed


def latest(db):
    return history(db)[0]


def record(db, now, cycle, **item):
    item.update(cycle=cycle, recorded=now)
    item["receipt"] = digest(item)
    supervisor.event(db, now, cycle, "pdac", item)
    return item


def inbox(db, revision=None):
    try:
        item = latest(db)
        if item["state"] == "queued":
            if revision is not None and item["revision"] != revision:
                return dict(item, blocked="source revision changed; record hold before reassignment")
            owner = db.execute("select state from controller_runs where id=?", (item["cycle"],)).fetchone()
            if not owner or owner[0] not in ("completed", "running"):
                return dict(item, blocked="incomplete review; record hold before reassignment")
        return item
    except (ValueError, KeyError, TypeError):
        return {"state": "hold", "reason": "unreadable PDAC receipt"}


def decide(root, cycle, receipt, goal, summary):
    """The regular Codex review binds one decision to the exact previous return."""
    require(goal in (*GOALS, "hold"), "unsupported goal")
    require(supervisor.safe_text(summary, 600).strip(), "brief review required")
    with supervisor.session(root) as (db, p), db:
        db.execute("begin immediate")
        now = time.time()
        owner = supervisor.active_cycle(db, cycle, now, p)
        config = read(root / "config.json")
        require(p["enabled"] and p["feedback_required"] and config.get("result_loop") == 1
                and owner["trigger"] == "scheduled" and owner["native_turn_id"]
                and owner["native_thread_id"], "regular native review required")
        prior, completed = history(db)
        require(prior["receipt"] == receipt, "stale PDAC decision")
        if goal != "hold":
            require(prior["state"] in ("unassigned", "review", "hold"), "existing PDAC goal")
            require(len(completed) < len(GOALS) and goal == GOALS[len(completed)],
                    "completed goal or missing prerequisite")
            require(prior.get("goal") != goal, "reconcile failed attempt with an explicit hold first")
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
    # Only the successor of the callback that just finished may wait until the
    # next ordinary wake. No other producer or verifier can be bypassed.
    successor = None
    if state == "assigned":
        row = db.execute("""select j.id from result_wakes w join jobs j
            on j.id=json_extract(w.detail,'$.successor') where w.state='assigned'
            and w.rowid=(select max(rowid) from result_wakes)
            and j.state='queued' and j.attempts=0""").fetchone()
        if not row:
            return
        successor = row[0]

    def clear():
        spare = runner.LIMITS["worker_seconds_24h"] - runner.usage(db)
        return (spare >= 2 * runner.LIMITS["chunk_seconds"] + RESERVE
                and ready(db, config, p, time.time(), new_successor=successor)
                and not db.execute("""select 1 from jobs where role='verify'
                    and state in ('queued','running','incomplete','completed-unverified')
                    and not (dependency is ? and ? is not null and state='queued' and attempts=0)""",
                                   (successor, successor)).fetchone()
                and not feedback.pending(db)
                and not db.execute("""select 1 from feedback_assignments a join jobs j on j.id=a.job
                    where j.state='verified' and not exists (select 1 from feedback_events e
                    where e.source_key=j.id and e.kind='verified_result' and e.state='resolved')""").fetchone()
                and not db.execute("select 1 from reasoning_requests where state='awaiting_native_controller'").fetchone())

    if not clear():
        return
    start, clock = time.time(), time.monotonic()
    if runner.violation(runner.observe_resources(root)) or time.monotonic() - clock >= RESERVE - 5:
        return
    # Commit a conservative *closed* charge and a PDAC-only hold first. If the
    # process dies, Maths remains runnable and the goal cannot replay silently.
    with db:
        db.execute("begin immediate")
        if not clear() or latest(db) != item or read(root / "config.json") != config:
            return
        now = time.time()
        rid = db.execute("insert into coordination(started,ended,charged_seconds,outcome) values (?,?,?,?)",
                         (start, now, RESERVE, "pdac:interrupted")).lastrowid
        claim = record(db, now, item["cycle"], state="hold", goal=item["goal"], revision=config["revision"],
                       parent=item["receipt"], charge=rid, reason="attempt started without a confirmed return")
    with db:
        db.execute("begin immediate")
        if latest(db) != claim or runner.control(db).get("stop") == "1" or runner.control(db).get("paused") == "1":
            return
        try:
            result = pdac_controls.run(item["goal"])
            outcome = "review"
        except Exception as exc:
            result, outcome = {"error": type(exc).__name__}, "hold"
        end, elapsed = time.time(), time.monotonic() - clock
        db.execute("update coordination set ended=?,charged_seconds=?,outcome=? where id=?",
                   (end, elapsed, "pdac:"+outcome, rid))
        return record(db, end, item["cycle"], state=outcome, goal=item["goal"], charge=rid,
                      revision=config["revision"], parent=claim["receipt"], assignment=item["receipt"],
                      elapsed_seconds=elapsed, result=result)
