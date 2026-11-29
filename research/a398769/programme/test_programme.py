"""Acceptance tests: explicit failures, real worker recovery, safe supervisor faults."""
import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import pytest

import runner
from common import Discrepancy, atomic, digest, envelope, file_hash, read, require, validate
from experiments import REGISTERED
from monitor import LIMITS, violation
from verifiers import check_certificate, controls

SOURCE = Path(__file__).parent.resolve()
SPECS = read(SOURCE / "specs.json")


def certificate(spec):
    return envelope({"schema": 1, "complete": True, "spec": digest(spec), "provenance": {"test": True},
                     "rows": [REGISTERED[spec["type"]](v) for v in spec["parameters"]["values"]]})


@pytest.fixture
def runtime(tmp_path):
    spec = copy.deepcopy(SPECS[0])
    for name in ("specs", "results", "checkpoints", "logs", "workflow"):
        (tmp_path / name).mkdir()
    config = {"source": str(SOURCE), "revision": "acceptance-source-manifest",
              "source_hashes": {p.name: file_hash(p) for p in SOURCE.iterdir() if p.is_file()},
              "python": runner.PYTHON, "environment": runner.environment(), "limits": dict(LIMITS),
              "service_fingerprints": {}}
    atomic(tmp_path / "config.json", config)
    atomic(tmp_path / "specs" / (spec["id"] + ".json"), spec)
    db = runner.connect(tmp_path)
    runner.schema(db)
    with db:
        for role in ("compute", "verify"):
            db.execute("insert into jobs(id,spec_id,spec_hash,role,dependency,state) values (?,?,?,?,?,'queued')",
                       (spec["id"] + ("-verify" if role == "verify" else ""), spec["id"], digest(spec), role,
                        spec["id"] if role == "verify" else None))
    runner.set_control(db, paused=0, stop=0, heartbeat=time.time(), lease="acceptance", published_revision=config["revision"])
    return tmp_path, db, spec


def test_original_controls():
    require(controls()["block_and_full_divisor_checks"] == "passed", "controls failed")


@pytest.mark.parametrize("kind,values", [("bound", [31, 1579, 1585, 1801]), ("overlap", [1, 3, 5]),
                                       ("carry", [31, 37]), ("suffix", [1, 2, 3, 9])])
def test_independent_methods(kind, values):
    spec = copy.deepcopy(next(s for s in SPECS if s["type"] == kind))
    spec["parameters"]["values"] = values
    require(check_certificate(certificate(spec), spec, {"test": True})["verified"], "independent check failed")


def test_corrupt_and_incomplete_rejected():
    spec = copy.deepcopy(SPECS[0]); spec["parameters"]["values"] = [31]
    valid = certificate(spec)
    cases = []
    damaged = copy.deepcopy(valid); damaged["payload"]["rows"][0]["q_cap"] += 1; cases.append(damaged)
    forged = envelope(damaged["payload"]); cases.append(forged)  # also reject rehashed mathematical corruption
    missing = copy.deepcopy(valid["payload"]); missing["rows"] = []; cases.append(envelope(missing))
    partial = copy.deepcopy(valid["payload"]); partial["complete"] = False; cases.append(envelope(partial))
    wrong = copy.deepcopy(valid["payload"]); wrong["provenance"] = {}; cases.append(envelope(wrong))
    for bad in cases:
        with pytest.raises(Discrepancy):
            check_certificate(bad, spec, {"test": True})


def test_optimized_checker():
    code = '''from test_programme import test_original_controls, test_corrupt_and_incomplete_rejected
test_original_controls()
test_corrupt_and_incomplete_rejected()
print("optimized checks active")
'''
    result = subprocess.run([sys.executable, "-O", "-B", "-c", code], cwd=SOURCE, capture_output=True, text=True)
    require(result.returncode == 0 and "optimized checks active" in result.stdout, result.stdout + result.stderr)


def test_bounds_and_registration():
    for spec in SPECS:
        validate(spec)
    for key, value in (("type", "shell"), ("parameters", {"values": [1807]}),
                       ("parameters", {"values": [31, 31]}), ("limits", {"workers": 5})):
        bad = copy.deepcopy(SPECS[0]); bad[key] = value
        with pytest.raises(Discrepancy):
            validate(bad)


def test_real_checkpoint_recovery(runtime):
    root, db, spec = runtime
    runner.claim(db)
    argv = [sys.executable, "-B", str(SOURCE / "worker.py"), "--runtime", str(root), "--job", spec["id"], "--mode", "compute"]
    env = dict(os.environ, **runner.THREAD_ENV, A398769_DISPATCH_LEASE="acceptance")
    process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    checkpoint = root / "checkpoints" / (spec["id"] + ".json")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if checkpoint.exists() and len(read(checkpoint)["payload"]["rows"]) > 0:
            process.send_signal(signal.SIGTERM)
            break
        if process.poll() is not None:
            break
        time.sleep(.002)
    stdout, stderr = process.communicate(timeout=10)
    require(process.returncode == 75, "controlled interruption did not occur: " + stderr.decode())
    saved = read(checkpoint)["payload"]["rows"]
    require(0 < len(saved) < len(spec["parameters"]["values"]), "must retain a partial real research result")
    with db:
        db.execute("update jobs set state='running' where role='compute'")
    runner.set_control(db, heartbeat=time.time())
    # A deterministic rerun would give the same prefix even if recovery were
    # broken. Refuse to compute ANY saved input, proving actual prefix reuse.
    skipped = spec["parameters"]["values"][:len(saved)]
    guarded = ("import experiments,worker; old=experiments.REGISTERED['bound']; "
               "saved=" + repr(skipped) + "; "
               "experiments.REGISTERED['bound']=lambda v,t: (_ for _ in ()).throw(RuntimeError('recomputed checkpoint')) if v in saved else old(v,t); "
               "worker.execute(" + repr(str(root)) + "," + repr(spec["id"]) + ",'compute')")
    result = subprocess.run([sys.executable, "-B", "-c", guarded], cwd=SOURCE, capture_output=True, timeout=15, env=env)
    require(result.returncode == 0, result.stderr.decode())
    full = read(root / "results" / (spec["id"] + ".json"))
    require(full["payload"]["rows"][:len(saved)] == saved, "checkpoint prefix lost")
    require(check_certificate(full, spec, full["payload"]["provenance"])["verified"], "recovered arithmetic invalid")


def test_duplicate_process_lock(runtime):
    root, db, spec = runtime
    with runner.dispatcher_lock(root) as fd:
        require(fd is not None, "first lock unavailable")
        code = "import runner; from pathlib import Path\nwith runner.dispatcher_lock(Path(" + repr(str(root)) + ")) as fd:\n print(fd is None)"
        other = subprocess.run([sys.executable, "-B", "-c", code], cwd=SOURCE, capture_output=True, text=True)
        require(other.returncode == 0 and other.stdout.strip() == "True", "duplicate process got dispatch lock")


def healthy():
    return dict(time=time.time(), free_bytes=40_000_000_000, output_bytes=1000, rss_bytes=100_000_000,
                pressure=2, available_percent=41, research_pids=[os.getpid()])


def stub_monitor(monkeypatch):
    monkeypatch.setattr(runner, "snapshot_check", lambda c: None)
    monkeypatch.setattr(runner, "resources", lambda *a: healthy())
    monkeypatch.setattr(runner, "services", lambda: {"healthy": True, "time": time.time()})
    monkeypatch.setattr(runner, "service_fingerprints", lambda: {})


@pytest.mark.parametrize("change", [dict(rss_bytes=4_000_000_000), dict(free_bytes=29_999_999_999),
                                    dict(output_bytes=2_000_000_000), dict(pressure=4), dict(available_percent=34)])
def test_resource_pause_thresholds(runtime, monkeypatch, change):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    monkeypatch.setattr(runner, "resources", lambda *a: dict(healthy(), **change))
    result = runner.dispatch(root)
    require(result["paused"] and result["jobs"][0]["attempts"] == 0, "unsafe dispatch was admitted")


@pytest.mark.parametrize("mode", ["monitor_missing", "service_failed"])
def test_health_failure_closed(runtime, monkeypatch, mode):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    if mode == "service_failed":
        monkeypatch.setattr(runner, "services", lambda: {"healthy": False})
    else:
        def broken(*args):
            raise RuntimeError("required measurement unavailable")
        monkeypatch.setattr(runner, "resources", broken)
    require(runner.dispatch(root)["paused"], "monitor failure did not pause")


def test_supervisor_timeout_and_stop(runtime, monkeypatch):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    sleeper = root / "harmless-sleeper"
    sleeper.write_text("#!" + sys.executable + "\nimport time\ntime.sleep(20)\n")
    sleeper.chmod(0o700)
    monkeypatch.setattr(runner, "SNAKEMAKE", str(sleeper))
    monkeypatch.setitem(runner.LIMITS, "chunk_seconds", .15)
    monkeypatch.setitem(runner.LIMITS, "poll_seconds", .02)
    result = runner.dispatch(root)
    require(result["paused"] and "timed out" in result["reason"], "timeout did not stop child")
    require(result["jobs"][0]["state"] == "incomplete", "timeout became completion")
    require(0 < runner.usage(db) < 10, "actual usage not retained")


def test_budget_crash_and_noop(runtime, monkeypatch):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    runner.claim(db)
    require(runner.usage(db) == 1800, "crash reservation absent")
    require(runner.recover(db, root), "crash not recovered")
    require(runner.usage(db) == 1800 and runner.control(db)["paused"] == "1", "crash erased budget or auto-resumed")
    with db:
        db.execute("update jobs set state='verified'")
    runner.set_control(db, paused=0, stop=0)
    attempts = db.execute("select count(*) from attempts").fetchone()[0]
    result = runner.dispatch(root)
    require(result["queue"] == "exhausted_or_requires_reasoning", "exhausted queue not idle")
    require(db.execute("select count(*) from attempts").fetchone()[0] == attempts, "no-op reran work")


def test_pause_resume_controls(runtime):
    root, db, spec = runtime
    for command, paused in (("pause", True), ("resume", False), ("stop", True)):
        result = subprocess.run([sys.executable, "-B", str(SOURCE / "runner.py"), "--runtime", str(root), command], capture_output=True, text=True)
        require(result.returncode == 0 and json.loads(result.stdout)["paused"] is paused, "control failed")


def test_inflight_resource_pause(runtime, monkeypatch):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    sleeper = root / "harmless-sleeper"
    sleeper.write_text("#!" + sys.executable + "\nimport time\ntime.sleep(20)\n")
    sleeper.chmod(0o700)
    monkeypatch.setattr(runner, "SNAKEMAKE", str(sleeper))
    calls = 0
    def observed(*args):
        nonlocal calls
        calls += 1
        return dict(healthy(), rss_bytes=4_000_000_000 if calls > 1 else 100_000_000)
    monkeypatch.setattr(runner, "resources", observed)
    result = runner.dispatch(root)
    require(result["paused"] and "RSS" in result["reason"], "in-flight resource breach not stopped")
    require(result["jobs"][0]["state"] == "incomplete", "resource pause became completion")


def test_rolling_budget_wait_and_expiry(runtime, monkeypatch):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    now = time.time()
    with db:
        db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values (?,?,?,?,?)",
                   (spec["id"], now-28000, now, 28000, "test-accounting"))
    result = runner.dispatch(root)
    require(not result["paused"] and "budget exhausted" in result["reason"], "budget wait became permanent pause")
    require(result["jobs"][0]["attempts"] == 0, "out-of-budget work claimed")
    require(runner.usage(db, now+86401) == 0, "rolling window did not expire")


def test_only_one_transient_spawn_retry(runtime, monkeypatch):
    import errno
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    def transient(*args, **kwargs):
        raise OSError(errno.EAGAIN, "safe simulated process table pressure")
    monkeypatch.setattr(runner.subprocess, "Popen", transient)
    runner.dispatch(root)
    require(db.execute("select transient_retries from jobs where role='compute'").fetchone()[0] == 1, "transient retry not counted")
    require(runner.control(db).get("paused") == "0", "first transient retry was not permitted")
    result = runner.dispatch(root)
    require(result["paused"], "second transient failure retried indefinitely")


def test_orphan_descendant_is_killed(tmp_path):
    pidfile = tmp_path / "child.pid"
    code = """import os,signal,time
child=os.fork()
if child==0:
 signal.signal(signal.SIGTERM,signal.SIG_IGN)
 open(PATH,'w').write(str(os.getpid()))
 time.sleep(30)
else:
 time.sleep(30)
""".replace("PATH", repr(str(pidfile)))
    leader = subprocess.Popen([sys.executable, "-c", code], start_new_session=True)
    try:
        deadline = time.monotonic() + 5
        while not pidfile.exists() and time.monotonic() < deadline:
            time.sleep(.01)
        require(pidfile.exists(), "orphan regression did not start")
        runner.terminate_group(leader, grace_seconds=.1)
        require(leader.poll() is not None and not runner.group_alive(leader.pid), "orphan process escaped shutdown")
    finally:
        try:
            os.killpg(leader.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        leader.wait(timeout=5)


def test_cleanup_monitor_failure_preserves_reservation(runtime, monkeypatch):
    root, db, spec = runtime
    stub_monitor(monkeypatch)
    immediate = root / "harmless-immediate"
    immediate.write_text("#!/bin/sh\nexit 1\n")
    immediate.chmod(0o700)
    monkeypatch.setattr(runner, "SNAKEMAKE", str(immediate))
    def broken_cleanup(*args):
        raise RuntimeError("simulated required cleanup monitor unavailable")
    monkeypatch.setattr(runner, "terminate_group", broken_cleanup)
    result = runner.dispatch(root)
    require(result["paused"] and "full reservation retained" in result["reason"], "cleanup failed open")
    require(runner.usage(db) >= 1800 and runner.control(db)["lease"] == "expired", "cleanup lost budget or lease")
    require(db.execute("select ended from attempts").fetchone()[0] is None, "unconfirmed cleanup falsely closed attempt")
