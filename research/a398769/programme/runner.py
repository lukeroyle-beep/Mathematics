#!/usr/bin/env python3
"""Bounded local A398769 dispatcher. No network or household-service dependencies.

Numerical dispatch never invokes Git, a model, or generated code. After the
worker lease closes, the separately guarded result callback may request a
read-only Codex design and review. It cannot execute model text.
"""
import argparse
import contextlib
import datetime as dt
import errno
import fcntl
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import signal
import sqlite3
import subprocess
import sys
import time
import uuid
from zoneinfo import ZoneInfo

from common import atomic, digest, file_hash, read, require, unseal, validate
from monitor import LIMITS, resources, services, service_fingerprints, violation, observe_health, HealthObservationError

PYTHON = "/Users/lukesmacminim41/Research/environments/phase1/bin/python"
SNAKEMAKE = "/Users/lukesmacminim41/Research/environments/phase1/bin/snakemake"
DEFAULT_ROOT = Path("/Users/lukesmacminim41/Research/runs/a398769")
PHASE_RECORD = Path("/Users/lukesmacminim41/Research/phase1-validation-20261129")
THREAD_ENV = {k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}


def environment():
    return {"python": sys.version, "executable": sys.executable, "prefix": sys.prefix,
            "interpreter_sha256": file_hash(Path(sys.executable).resolve()),
            "packages": sorted([d.metadata["Name"].lower(), d.version] for d in importlib.metadata.distributions()),
            "sqlite": sqlite3.sqlite_version, "architecture": platform.machine(),
            "macos": platform.mac_ver()[0], "thread_policy": THREAD_ENV,
            "dependency_lock_sha256": file_hash(PHASE_RECORD / "requirements.lock")}


def connect(root):
    db = sqlite3.connect(Path(root) / "state.sqlite3", timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("pragma journal_mode=WAL")
    db.execute("pragma synchronous=FULL")
    db.execute("pragma foreign_keys=ON")
    return db


def schema(db):
    db.executescript("""
      create table if not exists control(key text primary key, value text not null);
      create table if not exists jobs(
        id text primary key, spec_id text not null, spec_hash text not null,
        role text not null, dependency text references jobs(id),
        state text not null check(state in ('queued','running','completed-unverified','verified','incomplete','failed','blocked')),
        attempts integer not null default 0, transient_retries integer not null default 0,
        result_hash text, error text);
      create table if not exists attempts(
        id integer primary key, job text not null references jobs(id),
        started real not null, ended real, charged_seconds real not null,
        outcome text not null, process_group integer);
      create table if not exists events(
        id integer primary key, time real not null, kind text not null, data text not null);
    """)


def set_control(db, **values):
    with db:
        db.executemany("insert or replace into control values (?,?)", [(k, str(v)) for k, v in values.items()])


def control(db):
    return dict(db.execute("select key,value from control"))


def pause(db, kind, reason):
    """A health deferral cannot erase an operator stop or an integrity hold."""
    require(kind in ("operator","integrity","recoverable"),"unknown pause kind")
    db.execute("begin immediate")
    try:
        ctl=control(db)
        if kind=="recoverable":
            if db.execute("select 1 from jobs where state='failed'").fetchone():
                kind="integrity";reason="failed scientific/worker job requires reviewed remediation; "+reason
            elif ctl.get("stop")=="1" or (ctl.get("paused")=="1" and ctl.get("pause_kind")!="recoverable"):
                db.commit();return
        values={"paused":"1","pause_kind":kind,"reason":reason,
                "stop":"0" if kind=="recoverable" else "1"}
        db.executemany("insert or replace into control values (?,?)",values.items());db.commit()
    except BaseException:
        db.rollback();raise


def recover_health_pause(db):
    """Caller has fresh healthy observations; a concurrent operator stop wins."""
    db.execute("begin immediate")
    try:
        ctl=control(db)
        if ctl.get("paused")=="1" and ctl.get("pause_kind")=="recoverable" and ctl.get("stop")!="1":
            require(not db.execute("select 1 from jobs where state='failed'").fetchone(),"failed job cannot recover as health")
            db.executemany("insert or replace into control values (?,?)",
                           {"paused":"0","pause_kind":"","reason":"health recovered; normal admission still required",
                            "health_recovered_at":str(time.time())}.items())
        db.commit()
    except BaseException:
        db.rollback();raise


def observe_resources(root, group=None):
    observation=observe_health("resource sample",resources,root,group)
    observe_health("resource thresholds",violation,observation)
    return observation


def observe_services():
    observation=observe_health("service sample",services)
    if not isinstance(observation,dict) or type(observation.get("healthy")) is not bool:
        raise HealthObservationError("service sample: missing boolean healthy measurement")
    return observation


def event(db, kind, data):
    with db:
        db.execute("insert into events(time,kind,data) values (?,?,?)", (time.time(), kind, json.dumps(data, sort_keys=True)))


def usage(db, now=None):
    now = time.time() if now is None else now
    # Charge an entire attempt if ANY of it overlaps the window. Unclosed attempts
    # retain their full 1800-second reservation after a crash or reboot.
    total = db.execute("select coalesce(sum(charged_seconds),0) from attempts where coalesce(ended,started+charged_seconds)>?",
                      (now - 86400,)).fetchone()[0]
    if db.execute("select 1 from sqlite_master where name='coordination'").fetchone():
        total += db.execute("select coalesce(sum(charged_seconds),0) from coordination where ended is null or ended>?", (now-86400,)).fetchone()[0]
    return total


@contextlib.contextmanager
def dispatcher_lock(root):
    with open(Path(root) / "dispatcher.lock", "a+") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield None
            return
        try:
            yield stream.fileno()
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def snapshot_check(config):
    source = Path(config["source"])
    require(source == Path(__file__).resolve().parent, "dispatcher is not the pinned snapshot")
    require(config["limits"] == LIMITS, "runtime limits changed")
    require(config["python"] == PYTHON and sys.executable == PYTHON, "wrong isolated interpreter")
    actual = {p.name: file_hash(p) for p in source.iterdir() if p.is_file()}
    require(actual == config["source_hashes"], "code snapshot changed")


def status(root, db=None):
    db = connect(root) if db is None else db
    ctl = control(db)
    fmt = lambda ts: dt.datetime.fromtimestamp(float(ts), ZoneInfo("Europe/London")).strftime("%Y-%m-%d %H:%M:%S %Z")
    config = read(Path(root) / "config.json")
    jobs = [dict(r) for r in db.execute("select id,role,state,attempts,error from jobs order by rowid")]
    pending = any(j["state"] in ("queued", "incomplete", "completed-unverified") for j in jobs)
    result = {"observed": fmt(time.time()), "revision": config["revision"], "runtime": str(root),
            "paused": ctl.get("paused") == "1", "reason": ctl.get("reason"),
            "pause_kind": (ctl.get("pause_kind") or "integrity") if ctl.get("paused")=="1" else None,
            "queue": "actionable" if pending else "exhausted_or_requires_reasoning",
            "published_revision": ctl.get("published_revision"), "last_dispatch": fmt(ctl["last_dispatch"]) if "last_dispatch" in ctl else None,
            "dispatch_schedule": "user LaunchAgent every 900 seconds; actual next launchd time is not exposed",
            "worker_seconds_charged_in_24h": usage(db), "limits": LIMITS, "jobs": jobs,
            "latest_health": read(Path(root) / "health.json") if (Path(root) / "health.json").exists() else None}
    if config.get("campaign_enabled"):
        import campaign
        result["campaign"] = campaign.summary(db, root)
        result["next_action"] = ("next scheduled wake rechecks health before automatic recovery" if result["paused"] and result["pause_kind"]=="recoverable" and ctl.get("stop")!="1" else
                                 "explicit resume or reviewed remediation required" if result["paused"] else
                                 "next existing LaunchAgent wake: deterministic assessment, refill, admission, one verified batch" if pending else
                                 "deterministic refill if useful; otherwise deduplicated request for next native Codex review")
    return result


def report(root, db):
    value = status(root, db)
    atomic(Path(root) / "status.json", value)
    if "campaign" in value:
        atomic(Path(root)/"reasoning-handoff.json", value["campaign"])
        # Local weekly digest only; no unsolicited notifications or model call.
        last = float(control(db).get("last_assessment", "0"))
        if time.time()-last >= 604800:
            atomic(Path(root)/"assessments"/(str(int(time.time()))+".json"), value)
            set_control(db,last_assessment=time.time())
    elif value["queue"] != "actionable":
        atomic(Path(root) / "reasoning-handoff.json", {
            "state": "awaiting_user_initiated_reasoning", "revision": value["revision"],
            "question": "Do the verified carry, denominator, overlap or suffix diagnostics justify a NEW specified lemma or finite job?",
            "evidence": "results/*.json plus status.json; only verified jobs count as checked evidence",
            "failure_record": "source FAILED_APPROACHES.md; fixed depth never implies the growing L-2 threshold",
            "next_decision": "Review ledger obligations O1-O5; do not extend ranges or promote theorem status automatically",
            "model_calls": 0})
    return value


def recover(db, root):
    """Reconcile a dead dispatch conservatively; no fabricated completion."""
    stale = db.execute("select * from attempts where ended is null").fetchall()
    if not stale:
        return False
    groups = sorted({r["process_group"] for r in stale if r["process_group"] is not None})
    if groups:
        # Preserve ownership after leader death and after attempts are closed.
        # Recovery never infers that a group's descendants have exited.
        retained = json.loads(control(db).get("cleanup_groups", "[]"))
        set_control(db, cleanup_groups=json.dumps(sorted(set(retained+groups))))
    with db:
        db.execute("update attempts set ended=started+charged_seconds,outcome='interrupted-reserved' where ended is null")
        for row in db.execute("select * from jobs where state='running'").fetchall():
            path = Path(root) / "results" / (row["id"] + ".json")
            if path.exists():
                # A worker may die between atomic output and its DB transaction.
                # Retain it as unverified only; verification is always rerun.
                result = read(path)
                unseal(result)
                if row["role"] == "compute":
                    db.execute("update jobs set state='completed-unverified',result_hash=? where id=?", (digest(result), row["id"]))
                else:
                    quarantine = Path(root) / "quarantine" / (str(time.time_ns()) + "-" + path.name)
                    quarantine.parent.mkdir(exist_ok=True)
                    path.rename(quarantine)
                    db.execute("update jobs set state='incomplete' where id=?", (row["id"],))
            else:
                db.execute("update jobs set state='incomplete' where id=?", (row["id"],))
    pause(db,"integrity","interrupted dispatcher recovered; reservation retained; resume explicitly")
    event(db, "recovery", {"attempts": len(stale)})
    return True


def claim(db, selected=None):
    db.execute("begin immediate")
    try:
        ctl=control(db)
        if ctl.get("paused")=="1" or ctl.get("stop")=="1":
            db.commit();return None
        sql = "select * from jobs where role='compute' and state in ('queued','incomplete','completed-unverified')"
        args = ()
        if selected:
            sql += " and id=?"
            args = (selected,)
        row = db.execute(sql + " order by rowid limit 1", args).fetchone()
        if row is None:
            db.commit()
            return None
        if row["attempts"] >= 3:
            db.execute("update jobs set state='blocked',error='three chunks exhausted; reasoning/recovery review required' where id=?", (row["id"],))
            db.execute("update jobs set state='blocked' where dependency=? and state!='verified'", (row["id"],))
            db.commit()
            return None
        state = "running" if row["state"] != "completed-unverified" else row["state"]
        db.execute("update jobs set state=?,attempts=attempts+1 where id=?", (state, row["id"]))
        aid = db.execute("insert into attempts(job,started,charged_seconds,outcome) values (?,?,?,'reserved')",
                         (row["id"], time.time(), LIMITS["chunk_seconds"])).lastrowid
        db.commit()
        return dict(row), aid
    except BaseException:
        db.rollback()
        raise


def group_alive(group):
    rows = subprocess.check_output(["/bin/ps", "-axo", "pgid=,stat="], text=True, timeout=5)
    return any(int(parts[0]) == group and not parts[1].startswith("Z")
               for line in rows.splitlines() if len(parts := line.split()) == 2)


def terminate_group(process, grace_seconds=10):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        process.poll()
        return
    deadline = time.monotonic() + grace_seconds
    while group_alive(process.pid) and time.monotonic() < deadline:
        process.poll()  # Reap the leader; children must still be checked.
        time.sleep(.1)
    if group_alive(process.pid):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 10
        while group_alive(process.pid) and time.monotonic() < deadline:
            process.poll()
            time.sleep(.1)
    process.wait(timeout=10)
    require(not group_alive(process.pid), "programme process group still alive after KILL; keep paused")


def dispatch(root, selected=None, pilot=False):
    root = Path(root).resolve()
    db = connect(root)
    with dispatcher_lock(root) as lockfd:
        if lockfd is None:
            return {"outcome": "already_active"}
        config = read(root / "config.json")
        process = None
        attempt = None
        started = None
        previous_handlers = {}
        peer_stack = contextlib.ExitStack()
        peer_fds = ()
        coordinator = None
        dispatch_started = time.monotonic()
        try:
            snapshot_check(config)
            require(environment() == config["environment"], "environment/package drift")
            cleanup_group = control(db).get("cleanup_group", "")
            if cleanup_group:
                require(not group_alive(int(cleanup_group)), "previous group cleanup unconfirmed; keep paused")
                set_control(db, cleanup_group="")
            cleanup_groups = json.loads(control(db).get("cleanup_groups", "[]"))
            if cleanup_groups:
                require(all(not group_alive(int(g)) for g in cleanup_groups), "recovered descendant ownership unresolved; keep paused")
                set_control(db, cleanup_groups="[]")
            if recover(db, root):
                return report(root, db)
            ctl = control(db)
            set_control(db, last_dispatch=time.time())
            if db.execute("select 1 from jobs where state='failed'").fetchone():
                pause(db,"integrity","failed scientific/worker job requires reviewed remediation; no automatic retry")
                return report(root,db)
            if ctl.get("paused") == "1":
                if ctl.get("pause_kind")!="recoverable" or ctl.get("stop")=="1":
                    return report(root, db)
                obs,svc=observe_resources(root),observe_services()
                atomic(root/"health.json",{"resources":obs,"services":svc})
                reason=violation(obs) or (None if svc["healthy"] else "research admission health failure")
                if reason:
                    pause(db,"recoverable",reason);return report(root,db)
                require(service_fingerprints()==config["service_fingerprints"],"relevant service configuration changed; review required")
                recover_health_pause(db)
                ctl=control(db)
                if ctl.get("paused")=="1" or ctl.get("stop")=="1":return report(root,db)
            if ctl.get("stop")=="1":
                pause(db,"operator",ctl.get("reason","operator stop retained"));return report(root,db)
            if not pilot and ctl.get("published_revision") != config["revision"]:
                pause(db,"integrity","publication required before unattended work")
                return report(root, db)
            if pilot:
                require(selected is not None, "pilot must name one bounded batch")
                require(ctl.get("pilot_used") != "1", "one pre-publication pilot already used")
            if config.get("campaign_enabled"):
                import campaign
                from exclusive import peer_guard
                campaign.schema(db)
                # A dead model owner must be reconciled before the normal
                # coordination check. Only the return ledger owns this charge.
                if config.get("result_loop")==1 and db.execute(
                        "select 1 from coordination where ended is null and outcome='result:reserved'").fetchone():
                    set_control(db,reason="reconcile interrupted return before new dispatch")
                    return report(root,db)
                require(not db.execute("select 1 from coordination where ended is null").fetchone(), "unreconciled coordination reservation; explicit recovery required")
                if usage(db)+2*LIMITS["chunk_seconds"] > LIMITS["worker_seconds_24h"]:
                    set_control(db, reason="rolling budget exhausted; automatic reconsideration next dispatch")
                    return report(root,db)
                peer_fds = peer_stack.enter_context(peer_guard())
                if not peer_fds:
                    set_control(db,reason="exclusive peer busy; wait for next dispatch")
                    return report(root,db)
                with db:
                    coordinator=db.execute("insert into coordination(started,charged_seconds,outcome) values (?,?,'reserved')", (time.time(),LIMITS["chunk_seconds"])).lastrowid
                campaign.replenish(root,db,config)
            actionable = db.execute("select count(*) from jobs where role='compute' and state in ('queued','incomplete','completed-unverified')").fetchone()[0]
            if not actionable:
                set_control(db, reason="approved finite queue exhausted; awaiting reasoning")
                return report(root, db)
            if usage(db) + LIMITS["chunk_seconds"] > LIMITS["worker_seconds_24h"]:
                set_control(db, reason="rolling budget exhausted; automatic reconsideration next dispatch")
                return report(root, db)
            obs, svc = observe_resources(root), observe_services()
            atomic(root / "health.json", {"resources": obs, "services": svc})
            reason = violation(obs)
            if reason or not svc["healthy"]:
                pause(db,"recoverable",reason or "research admission health failure")
                return report(root, db)
            require(service_fingerprints() == config["service_fingerprints"], "relevant service configuration changed; review required")
            claimed = claim(db, selected)
            if not claimed:
                return report(root, db)
            row, attempt = claimed
            started = time.monotonic()
            if pilot:
                set_control(db, pilot_used=1)
            lease = str(uuid.uuid4())
            set_control(db, heartbeat=time.time(), lease=lease, active_job=row["id"],reason="running bounded batch")
            def stop(signum, frame):
                pause(db,"operator","dispatcher shutdown requested")
            for sig in (signal.SIGTERM, signal.SIGINT):
                previous_handlers[sig] = signal.signal(sig, stop)
            env = dict(os.environ, **THREAD_ENV, PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1", A398769_DISPATCH_LEASE=lease)
            env.pop("PYTHONPATH", None)
            env["PATH"] = str(Path(PYTHON).parent) + ":/usr/bin:/bin:/usr/sbin:/sbin"
            argv = [SNAKEMAKE, "--snakefile", str(Path(config["source"]) / "Snakefile"),
                    "--directory", str(root / "workflow"), "--cores", "1", "--scheduler", "greedy",
                    "--rerun-incomplete", "--rerun-triggers", "mtime", "--config",
                    "runtime=" + str(root), "source=" + config["source"], "python=" + PYTHON, "job=" + row["id"]]
            log = root / "logs" / (str(attempt) + ".log")
            with log.open("wb") as stream:
                try:
                    process = subprocess.Popen(argv, cwd=root / "workflow", env=env, stdout=stream, stderr=subprocess.STDOUT,
                                               start_new_session=True, pass_fds=(lockfd,*peer_fds))
                except OSError as exc:
                    # Only EAGAIN is certified transient here. Never retry a math error.
                    if exc.errno == errno.EAGAIN and row["transient_retries"] < 1:
                        with db:
                            db.execute("update jobs set state=?,transient_retries=transient_retries+1,error='spawn EAGAIN; one retry permitted' where id=?", (row["state"], row["id"]))
                        event(db, "transient_spawn", {"job": row["id"], "retry": 1})
                        return report(root, db)
                    raise
                with db:
                    db.execute("update attempts set process_group=? where id=?", (process.pid, attempt))
                last_service = time.monotonic()
                peak = obs["rss_bytes"]
                reason = None
                while process.poll() is None:
                    set_control(db, heartbeat=time.time())
                    ctl = control(db)
                    elapsed = time.monotonic() - (dispatch_started if coordinator else started)
                    obs = observe_resources(root, process.pid)
                    peak = max(peak, obs["rss_bytes"])
                    if time.monotonic() - last_service >= LIMITS["service_poll_seconds"]:
                        svc = observe_services()
                        last_service = time.monotonic()
                    atomic(root / "health.json", {"resources": obs, "services": svc, "peak_rss_bytes": peak})
                    reason = (ctl.get("reason") or "user pause/stop" if ctl.get("paused") == "1" or ctl.get("stop") == "1" else
                              "execution chunk timed out" if elapsed >= LIMITS["chunk_seconds"] else
                              violation(obs) or (None if svc["healthy"] else "service health deteriorated"))
                    if reason:
                        kind=(ctl.get("pause_kind") or "integrity") if ctl.get("paused")=="1" else ("operator" if ctl.get("stop")=="1" else "recoverable")
                        pause(db,kind,reason)
                        terminate_group(process)
                        break
                    time.sleep(LIMITS["poll_seconds"])
                rc = process.wait()
            if rc != 0:
                with db:
                    db.execute("update jobs set state='incomplete',error=? where state='running'", (reason or "workflow interrupted/failed",))
                if reason is None:
                    pause(db,"integrity","workflow failed; inspect log; no automatic retry")
            else:
                states = [r[0] for r in db.execute("select state from jobs where id=? or dependency=?", (row["id"], row["id"]))]
                require(len(states) == 2 and all(s == "verified" for s in states), "workflow ended without verified database states")
            # Close the health interval even for jobs shorter than the poll interval.
            # Classify workflow failure first: a later probe error cannot hide it.
            obs, svc = observe_resources(root), observe_services()
            atomic(root / "health.json", {"resources": obs, "services": svc, "peak_rss_bytes": peak})
            if violation(obs) or not svc["healthy"]:
                pause(db,"recoverable",violation(obs) or "post-job service failure")
            if rc==0:
                if control(db).get("paused") != "1":
                    set_control(db, reason="batch independently verified; waiting for next dispatch")
                if config.get("campaign_enabled"):
                    campaign.replenish(root,db,config)
            event(db, "dispatch", {"job": row["id"], "exit": rc, "elapsed_seconds": time.monotonic() - started,
                                    "peak_rss_bytes": peak, "reason": reason})
        except Exception as exc:
            kind="recoverable" if isinstance(exc,HealthObservationError) else "integrity"
            pause(db,kind,type(exc).__name__ + ": " + str(exc))
            if isinstance(exc,HealthObservationError):
                atomic(root/"health.json",{"observed":time.time(),"healthy":False,"probe_error":str(exc)})
            # The finally block owns termination and cleanup proof, including
            # failures of the cleanup measurement itself.
            with db:
                db.execute("update jobs set state='incomplete',error=? where state='running'", (str(exc),))
            event(db, "pause_error", {"error": str(exc), "type": type(exc).__name__,
                                      "pause_kind":control(db).get("pause_kind") or "integrity"})
        finally:
            cleanup_ok = True
            set_control(db, heartbeat=0, lease="expired")
            if process is not None:
                # Normal leader exit is not proof that every descendant exited.
                try:
                    terminate_group(process)
                except Exception as exc:
                    cleanup_ok = False
                    pause(db,"integrity","cleanup/monitor failure; full reservation retained: " + str(exc))
                    set_control(db, cleanup_group=process.pid)
                    event(db, "cleanup_failure", {"group": process.pid, "error": str(exc)})
            if attempt is not None:
                elapsed = time.monotonic() - started
                if cleanup_ok:
                    with db:
                        db.execute("update attempts set ended=?,charged_seconds=?,outcome='closed' where id=?",
                                   (time.time(), elapsed, attempt))
                else:
                    with db:
                        db.execute("update attempts set charged_seconds=max(charged_seconds,?),outcome='cleanup-unconfirmed' where id=?", (elapsed, attempt))
            for sig, handler in previous_handlers.items():
                signal.signal(sig, handler)
            if cleanup_ok:
                set_control(db, active_job="")
            if coordinator is not None:
                # Attempts already charge workflow/verification. Add all coordinator
                # overhead, retaining its full reservation on unconfirmed cleanup.
                overhead=max(0,time.monotonic()-dispatch_started-(elapsed if attempt is not None else 0))
                if cleanup_ok:
                    with db:
                        db.execute("update coordination set ended=?,charged_seconds=?,outcome='closed' where id=?", (time.time(),overhead,coordinator))
            peer_stack.close()
        return report(root, db)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("command", choices=("status", "dispatch", "pause", "resume", "stop", "published"))
    parser.add_argument("--job")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--revision")
    args = parser.parse_args()
    db = connect(args.runtime)
    if args.command == "dispatch":
        dispatch(args.runtime, args.job, args.pilot)
        db.close()
        if not args.job and not args.pilot:
            from result_wake import after_dispatch
            after_dispatch(args.runtime)
        return
    if args.command in ("pause", "stop"):
        pause(db,"operator","user " + args.command)
    elif args.command == "resume":
        require(not db.execute("select 1 from jobs where state='failed'").fetchone(), "failed certificate requires reviewed remediation, not resume")
        set_control(db, paused=0, stop=0, pause_kind="",reason="user resumed; health and budget admission still required")
    elif args.command == "published":
        require(args.revision == read(args.runtime / "config.json")["revision"], "publication must match exact runtime revision")
        set_control(db, published_revision=args.revision)
    print(json.dumps(report(args.runtime, db), indent=2))


if __name__ == "__main__":
    main()
