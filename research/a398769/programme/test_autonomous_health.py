"""Automatic health recovery with isolated SQLite and simulated workflow processes."""
import subprocess
import time

import pytest
import runner
from monitor import HealthObservationError,OwnershipObservationError,observe_health
from common import atomic,read,require
from test_programme import runtime,healthy,stub_monitor


def fake_workflow(monkeypatch,db,*,complete=True,failed=False):
    launched=[]
    class Process:
        pid=987654321
        def __init__(self):
            self.rc=0 if complete else None
            if complete:
                with db:db.execute("update jobs set state='verified'")
            if failed:
                self.rc=1
                with db:db.execute("update jobs set state='failed',error='certificate discrepancy' where role='compute'")
        def poll(self):return self.rc
        def wait(self,**kwargs):return self.rc
    def launch(*args,**kwargs):
        process=Process();launched.append(process);return process
    def stop(process,*args,**kwargs):
        if process.rc is None:process.rc=75
    monkeypatch.setattr(runner.subprocess,"Popen",launch)
    monkeypatch.setattr(runner,"terminate_group",stop)
    return launched


@pytest.mark.parametrize("problem",["service_false","service_timeout","resource_missing","resource_threshold"])
def test_transient_preflight_defers_then_recovers(runtime,monkeypatch,problem):
    root,db,_=runtime;stub_monitor(monkeypatch)
    launched=fake_workflow(monkeypatch,db)
    if problem=="service_false":monkeypatch.setattr(runner,"services",lambda:{"healthy":False})
    elif problem=="service_timeout":
        def unavailable():raise subprocess.TimeoutExpired(["VBoxManage","list","runningvms"],10)
        monkeypatch.setattr(runner,"services",unavailable)
    elif problem=="resource_missing":
        def unavailable(*args):raise RuntimeError("measurement unavailable")
        monkeypatch.setattr(runner,"resources",unavailable)
    else:monkeypatch.setattr(runner,"resources",lambda *args:dict(healthy(),rss_bytes=4_000_000_000))
    first=runner.dispatch(root)
    require(first["paused"] and first["pause_kind"]=="recoverable" and not launched,"bad health admitted work")
    require(first["jobs"][0]["attempts"]==0 and runner.control(db)["stop"]=="0","preflight consumed job or latched stop")
    stub_monitor(monkeypatch)
    second=runner.dispatch(root)
    require(not second["paused"] and len(launched)==1,"healthy next wake did not recover")
    require(second["jobs"][0]["state"]=="verified" and runner.control(db).get("health_recovered_at"),"recovery missing")


@pytest.mark.parametrize("kind",["operator","integrity","legacy"])
def test_manual_and_integrity_holds_never_auto_recover(runtime,monkeypatch,kind):
    root,db,_=runtime;stub_monitor(monkeypatch)
    if kind=="legacy":runner.set_control(db,paused=1,stop=1,reason="TimeoutExpired: historical VBoxManage pause")
    else:runner.pause(db,kind,"retained "+kind+" hold")
    before=runner.control(db)
    def forbidden(*args):raise AssertionError("held work must not probe or launch")
    monkeypatch.setattr(runner,"resources",forbidden);monkeypatch.setattr(runner.subprocess,"Popen",forbidden)
    result=runner.dispatch(root)
    require(result["paused"] and result["reason"]==before["reason"],"persistent hold altered")
    require(result["jobs"][0]["attempts"]==0,"persistent hold claimed work")


def test_operator_stop_wins_during_healthy_recovery(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch);runner.pause(db,"recoverable","transient service failure")
    def observed():
        runner.pause(db,"operator","user stop")
        return {"healthy":True}
    monkeypatch.setattr(runner,"services",observed)
    result=runner.dispatch(root)
    require(result["paused"] and result["pause_kind"]=="operator" and result["reason"]=="user stop","concurrent stop erased")
    require(result["jobs"][0]["attempts"]==0,"concurrent stop admitted work")


def test_claim_rechecks_operator_pause_transactionally(runtime):
    root,db,_=runtime;runner.pause(db,"operator","stop after health observation")
    require(runner.claim(db) is None,"claim ignored concurrent operator pause")
    require(db.execute("select count(*) from attempts").fetchone()[0]==0,"pause created an attempt")


@pytest.mark.parametrize("problem",["probe","threshold","service_probe"])
def test_inflight_health_stop_retains_checkpoint_and_charge(runtime,monkeypatch,problem):
    root,db,spec=runtime;stub_monitor(monkeypatch)
    checkpoint=root/"checkpoints"/(spec["id"]+".json");atomic(checkpoint,{"retained":"checkpoint bytes"})
    saved=checkpoint.read_bytes();launched=fake_workflow(monkeypatch,db,complete=False)
    count=0
    def sampled(*args):
        nonlocal count
        count+=1
        if count==2 and problem!="service_probe":
            if problem=="probe":raise subprocess.TimeoutExpired(["memory_pressure","-Q"],10)
            return dict(healthy(),available_percent=34)
        return healthy()
    monkeypatch.setattr(runner,"resources",sampled)
    if problem=="service_probe":
        calls=0
        def service_sample():
            nonlocal calls
            calls+=1
            if calls==2:raise subprocess.TimeoutExpired(["VBoxManage","list","runningvms"],10)
            return {"healthy":True}
        monkeypatch.setattr(runner,"services",service_sample)
        monkeypatch.setitem(runner.LIMITS,"service_poll_seconds",0)
    first=runner.dispatch(root)
    require(first["paused"] and first["pause_kind"]=="recoverable","inflight failure not recoverable")
    require(first["jobs"][0]["state"]=="incomplete" and first["jobs"][0]["attempts"]==1,"interruption lost job state")
    attempt=dict(db.execute("select * from attempts").fetchone())
    require(attempt["ended"] is not None and attempt["charged_seconds"]>0 and checkpoint.read_bytes()==saved,"interruption lost checkpoint or charge")
    require(launched[0].rc==75,"workflow not terminated")
    stub_monitor(monkeypatch);completed=fake_workflow(monkeypatch,db)
    second=runner.dispatch(root)
    require(not second["paused"] and len(completed)==1 and second["jobs"][0]["attempts"]==2,"checkpoint work did not resume on healthy wake")
    require(dict(db.execute("select * from attempts where id=?",(attempt["id"],)).fetchone())==attempt,"retry rewrote old charge")


def test_postflight_failure_does_not_repeat_verified_work(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch);launched=fake_workflow(monkeypatch,db)
    count=0
    def observed():
        nonlocal count
        count+=1
        if count==2:raise RuntimeError("postflight service probe unavailable")
        return {"healthy":True}
    monkeypatch.setattr(runner,"services",observed)
    first=runner.dispatch(root)
    require(first["paused"] and first["pause_kind"]=="recoverable" and first["jobs"][0]["state"]=="verified","postflight lost verified work")
    second=runner.dispatch(root)
    require(not second["paused"] and len(launched)==1,"recovery repeated verified work")


def test_certificate_failure_never_becomes_health_retry(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch);launched=fake_workflow(monkeypatch,db,failed=True)
    count=0
    def observed():
        nonlocal count
        count+=1
        if count>1:raise RuntimeError("also a postflight outage")
        return {"healthy":True}
    monkeypatch.setattr(runner,"services",observed)
    first=runner.dispatch(root)
    require(first["paused"] and first["pause_kind"]=="integrity" and first["jobs"][0]["state"]=="failed","certificate failure downgraded")
    stub_monitor(monkeypatch)
    second=runner.dispatch(root)
    require(second["paused"] and second["pause_kind"]=="integrity" and len(launched)==1,"failed certificate automatically retried")


def test_health_recovery_preserves_budget_and_configuration_guards(runtime,monkeypatch):
    root,db,spec=runtime;stub_monitor(monkeypatch);runner.pause(db,"recoverable","resource deferral")
    now=time.time()
    with db:db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values (?,?,?,?,?)",
                       (spec["id"],now-1,now,28800,"retained usage"))
    result=runner.dispatch(root)
    require(not result["paused"] and "budget exhausted" in result["reason"] and result["jobs"][0]["attempts"]==0,"recovery skipped budget")
    runner.pause(db,"recoverable","another resource deferral")
    monkeypatch.setattr(runner,"service_fingerprints",lambda:{"changed":"config"})
    result=runner.dispatch(root)
    require(result["paused"] and result["pause_kind"]=="integrity" and "configuration changed" in result["reason"],"configuration drift treated as transient")


def test_ownership_measurement_never_recovers_as_health(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch)
    def ownership(*args):raise OwnershipObservationError("dispatcher absent from process measurement")
    monkeypatch.setattr(runner,"resources",ownership)
    result=runner.dispatch(root)
    require(result["paused"] and result["pause_kind"]=="integrity","ownership failure downgraded")
    with pytest.raises(OwnershipObservationError):observe_health("resource",ownership)


def test_inflight_probe_with_unconfirmed_cleanup_keeps_full_reservation(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch);fake_workflow(monkeypatch,db,complete=False)
    calls=0
    def sample(*args):
        nonlocal calls
        calls+=1
        if calls>1:raise RuntimeError("sample unavailable")
        return healthy()
    def cleanup(*args):raise RuntimeError("ownership measurement unavailable")
    monkeypatch.setattr(runner,"resources",sample);monkeypatch.setattr(runner,"terminate_group",cleanup)
    result=runner.dispatch(root)
    require(result["paused"] and result["pause_kind"]=="integrity" and "full reservation retained" in result["reason"],"cleanup failure became recoverable")
    require(runner.usage(db)>=1800 and db.execute("select ended from attempts").fetchone()[0] is None,"cleanup lost reservation")
    require(runner.control(db)["lease"]=="expired" and runner.control(db)["cleanup_group"],"cleanup lost ownership guard")


def test_failed_probe_is_explicitly_not_healthy(runtime,monkeypatch):
    root,db,_=runtime;stub_monitor(monkeypatch)
    monkeypatch.setattr(runner,"services",lambda:{"unexpected":"shape"})
    result=runner.dispatch(root);health=read(root/"health.json")
    require(result["pause_kind"]=="recoverable" and health["healthy"] is False and "missing boolean" in health["probe_error"],"missing probe assumed healthy")
