"""Only called by the pinned Snakefile. Cooperative checkpoints and lease guard."""
import argparse
import os
from pathlib import Path
import signal
import sqlite3
import time

from common import atomic, digest, envelope, read, require, unseal, validate

STOP = False


def stop_signal(signum, frame):
    global STOP
    STOP = True


class Interrupted(RuntimeError):
    pass


def execute(root, job_id, mode):
    from runner import connect, snapshot_check, environment, THREAD_ENV
    root = Path(root)
    config = read(root / "config.json")
    snapshot_check(config)
    require(environment() == config["environment"], "worker environment drift")
    require(all(os.environ.get(k) == v for k, v in THREAD_ENV.items()), "hidden library threading not limited")
    db = connect(root)
    row = db.execute("select * from jobs where id=?", (job_id,)).fetchone()
    require(row is not None, "unregistered job")
    spec = validate(read(root / "specs" / (row["spec_id"] + ".json")))
    require(digest(spec) == row["spec_hash"], "specification drift")
    if spec.get("template"):
        require(spec["provenance"] == {"revision": config["revision"],
                "source_manifest": digest(config["source_hashes"]),
                "environment": digest(config["environment"]), "template": spec["template"]},
                "generated specification source/environment drift")
    if spec["type"] == "full-alphabet-replay":
        require(all(config["source_hashes"].get(k) == v for k, v in spec["native_sha256"].items()),
                "native tools differ from reviewed specification")
    provenance = {"revision": config["revision"], "source_manifest": digest(config["source_hashes"]),
                  "environment": digest(config["environment"]), "specification": digest(spec)}
    checkpoint = root / "checkpoints" / (job_id + ".json")
    output = root / "results" / (job_id + ".json")
    signal.signal(signal.SIGTERM, stop_signal)
    signal.signal(signal.SIGINT, stop_signal)
    last_tick, last_checkpoint = 0.0, 0.0
    completed = []
    lease = os.environ.get("A398769_DISPATCH_LEASE")
    require(lease is not None and lease == dict(db.execute("select key,value from control")).get("lease"), "wrong dispatcher lease")

    def save():
        atomic(checkpoint, envelope({"spec": digest(spec), "provenance": provenance,
                                     "rows": completed, "complete": False}))

    def tick():
        nonlocal last_tick, last_checkpoint
        now = time.monotonic()
        if now - last_tick > 1 or STOP:
            last_tick = now
            control = dict(db.execute("select key,value from control"))
            heartbeat = float(control.get("heartbeat", "0"))
            if STOP or control.get("paused") == "1" or control.get("stop") == "1" or control.get("lease") != lease or time.time() - heartbeat > 15:
                if mode == "compute":
                    save()
                raise Interrupted("stop/pause/expired dispatcher lease")
        if mode == "compute" and now - last_checkpoint >= 60:
            save()
            last_checkpoint = now

    try:
        with db:
            if mode == "compute":
                require(row["state"] == "running", "compute not claimed")
            else:
                require(row["state"] in ("queued", "incomplete"), "verification not eligible")
                db.execute("update jobs set state='running' where id=?", (job_id,))
        if mode == "compute":
            from experiments import REGISTERED
            if checkpoint.exists():
                cp = unseal(read(checkpoint))
                require(cp["spec"] == digest(spec) and cp["provenance"] == provenance and cp["complete"] is False, "checkpoint provenance")
                completed = cp["rows"]
                require(len(completed) <= len(spec["parameters"]["values"]), "checkpoint beyond domain")
            tick()
            for value in spec["parameters"]["values"][len(completed):]:
                tick()
                completed.append(REGISTERED[spec["type"]](value, tick))
                save()
            result = envelope({"schema": 1, "complete": True, "spec": digest(spec),
                               "provenance": provenance, "rows": completed})
            atomic(output, result)
            with db:
                db.execute("update jobs set state='completed-unverified',result_hash=?,error=null where id=?", (digest(result), job_id))
        else:
            from verifiers import check_certificate, controls
            tick()
            source = root / "results" / (row["dependency"] + ".json")
            certificate = read(source)
            source_job = db.execute("select * from jobs where id=?", (row["dependency"],)).fetchone()
            require(source_job["state"] == "completed-unverified" and source_job["result_hash"] == digest(certificate), "producer result/provenance changed")
            result = check_certificate(certificate, spec, provenance, tick, checkpoint=checkpoint)
            result.update(provenance=provenance, controls=controls())
            atomic(output, envelope(result))
            with db:
                db.execute("update jobs set state='verified',result_hash=?,error=null where id=?", (digest(envelope(result)), job_id))
                db.execute("update jobs set state='verified' where id=?", (row["dependency"],))
    except Interrupted as exc:
        with db:
            db.execute("update jobs set state='incomplete',error=? where id=? and state='running'", (str(exc), job_id))
        raise SystemExit(75)
    except Exception as exc:
        with db:
            db.execute("update jobs set state='failed',error=? where id=?", (type(exc).__name__ + ": " + str(exc), job_id))
            db.execute("insert or replace into control values ('paused','1')")
            db.execute("insert or replace into control values ('reason',?)", ("mathematical/certificate/worker failure; no automatic retry: " + str(exc),))
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", required=True)
    parser.add_argument("--job", required=True)
    parser.add_argument("--mode", choices=("compute", "verify"), required=True)
    args = parser.parse_args()
    execute(args.runtime, args.job, args.mode)
