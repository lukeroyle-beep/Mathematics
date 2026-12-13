"""Explicit reviewed snapshot cutover. Reuses the one existing LaunchAgent."""
import argparse
import ast
import os
from pathlib import Path
import plistlib
import shutil
import sqlite3
import subprocess
import time
from common import atomic, digest, file_hash, read, require
import campaign
import runner
from exclusive import peer_guard

LABEL="uk.lukeroyle.a398769.programme"
BRANCH="research/a398769-continuing-campaign"
SOURCE=Path(__file__).resolve().parent
POLICY_PREDECESSOR="f3bb051cc44f6fd129fd66ecce26737a1755ac1c"
POLICY_PREDECESSOR_MANIFEST="507ba365fc2ad4e4c41d2ad535fd3c675a40f79b70efab8c2e669ef67404f342"
POLICY_FILES={"campaign.py","model_route.py","activate.py","runner.py","monitor.py","supervisor.py",
              "test_campaign.py","test_policy_activation.py","test_autonomous_health.py","test_supervisor.py"}
SCIENCE_NODES={"TEMPLATE","DOMAIN","LIMITS","make_spec","validate_generated","replenish","assess","scientific_key"}
POLICY_NODES={"MODEL_LIMITS","request","reserve_model","summary"}


def executable_manifest(source=SOURCE):
    return {p.name:file_hash(p) for p in source.iterdir() if p.is_file() and (p.suffix==".py" or p.name in ("Snakefile","specs.json"))}


def validate_review(review,source=SOURCE):
    require(review.get("accepted") is True and review.get("independent") is True,"independent review not accepted")
    require(review.get("executable_manifest")==executable_manifest(source),"review does not bind exact executable source")
    require(review.get("tests_passed") is True and review.get("optimized_tests_passed") is True,"required tests not passed")


def validate_pending(db):
    require(not db.execute("select 1 from jobs where state in ('queued','running','completed-unverified','incomplete')").fetchone(),
            "unfinished or queued work requires explicit provenance migration")


def snapshot_files(source):
    return {p.name:file_hash(p) for p in Path(source).iterdir()
            if p.is_file() and (p.suffix in (".py",".md",".json") or p.name=="Snakefile")}


def science_ast(path):
    selected={};unchanged=[];policy=set()
    for node in ast.parse(Path(path).read_text()).body:
        names=[node.name] if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) else (
            [t.id for t in node.targets if isinstance(t,ast.Name)] if isinstance(node,ast.Assign) else [])
        for name in set(names)&SCIENCE_NODES:
            require(name not in selected,"duplicate scientific definition")
            selected[name]=ast.dump(node,include_attributes=False)
        if set(names)&POLICY_NODES:
            require(not policy.intersection(names),"duplicate policy definition")
            policy.update(set(names)&POLICY_NODES)
        else:
            unchanged.append(node)
    require(set(selected)==SCIENCE_NODES,"scientific definitions missing")
    require(policy==POLICY_NODES,"policy definitions missing")
    return selected,ast.dump(ast.Module(body=unchanged,type_ignores=[]),include_attributes=False)


def validate_policy_source(old,source=SOURCE):
    """Only the named predecessor may rebind untouched arithmetic to this policy update."""
    require(old["revision"]==POLICY_PREDECESSOR and old.get("model_lane")=="blocked_launch_integration_unimplemented" and
            digest(old["source_hashes"])==POLICY_PREDECESSOR_MANIFEST,
            "unrecognised policy predecessor")
    previous=Path(old["source"])
    require({p.name:file_hash(p) for p in previous.iterdir() if p.is_file()}==old["source_hashes"],
            "predecessor snapshot changed")
    current=snapshot_files(source)
    changed={name for name in set(current)|set(old["source_hashes"])
             if current.get(name)!=old["source_hashes"].get(name)}
    require(all(name in POLICY_FILES or Path(name).suffix==".md" for name in changed),
            "policy migration changes mathematical or workflow source")
    require(science_ast(previous/"campaign.py")==science_ast(Path(source)/"campaign.py"),
            "policy migration changes scientific assignment logic")


def unstarted_plan(root,db,old):
    """Return only complete, untouched generated pairs; do not mutate their evidence."""
    require(not db.execute("select 1 from jobs where state in ('running','completed-unverified','incomplete')").fetchone(),
            "started or unfinished work cannot migrate")
    pending=db.execute("select distinct spec_id from jobs where state='queued' order by spec_id").fetchall()
    plan=[]
    for item in pending:
        ident=item["spec_id"]
        require(isinstance(ident,str) and ident.startswith("increment-") and ident[10:].isdigit(),
                "only generated increment pairs may migrate")
        rows=db.execute("select * from jobs where spec_id=? order by role",(ident,)).fetchall()
        require(len(rows)==2 and [(r["id"],r["role"],r["dependency"]) for r in rows]==
                [(ident,"compute",None),(ident+"-verify","verify",ident)],"incomplete generated job pair")
        spec=read(Path(root)/"specs"/(ident+".json"));campaign.validate_generated(spec)
        a=spec["parameters"]["values"][0]
        require(spec==campaign.make_spec(a,old),"queued predecessor provenance changed")
        assignment=db.execute("select * from campaign_assignments where job=?",(ident,)).fetchone()
        require(assignment is not None and assignment["assessed"]==0 and assignment["input"]==a and
                assignment["template"]==campaign.TEMPLATE and assignment["fingerprint"]==campaign.scientific_key(a),
                "queued scientific identity changed")
        for row in rows:
            require(row["state"]=="queued" and row["attempts"]==0 and row["transient_retries"]==0 and
                    row["result_hash"] is None and row["error"] is None and row["spec_hash"]==digest(spec),
                    "queued job has execution history or changed hash")
            require(not db.execute("select 1 from attempts where job=?",(row["id"],)).fetchone(),
                    "queued job has attempt history")
            require(all(not (Path(root)/folder/(row["id"]+".json")).exists()
                        for folder in ("checkpoints","results")),"queued job has checkpoint or result")
        plan.append({"id":ident,"input":a,"before":spec})
    return plan


def rebind_unstarted(root,db,plan,config):
    """Caller holds dispatcher/peer locks and has a full DB/spec backup and journal."""
    with db:
        for item in plan:
            path=Path(root)/"specs"/(item["id"]+".json")
            require(read(path)==item["before"],"queued specification changed during cutover")
            replacement=campaign.make_spec(item["input"],config)
            atomic(path,replacement)
            changed=db.execute("update jobs set spec_hash=? where spec_id=? and spec_hash=? and state='queued' and attempts=0 and transient_retries=0",
                               (digest(replacement),item["id"],digest(item["before"]))).rowcount
            require(changed==2,"queued pair changed during cutover")


def native_replay_payload(bundle, review):
    if bundle is None:
        return {}
    from replay47 import NATIVE
    hashes = review.get("replay47_native_sha256")
    require(isinstance(hashes, dict) and set(hashes) == set(NATIVE.values()), "native tools lack independent receipt")
    payload = {name:(Path(bundle)/name).read_bytes() for name in NATIVE.values()}
    import hashlib
    require(all(hashlib.sha256(data).hexdigest()==hashes[name] for name,data in payload.items()),
            "native replay build changed after review")
    return payload


def result_contract(config):
    import codex_return
    import mixed_probe
    import result_wake
    return dict(version=1, mechanism=result_wake.MECHANISM, template=mixed_probe.TEMPLATE,
                seed_sha256=digest(mixed_probe.make_spec(mixed_probe.SEED,config)),
                model_seconds=codex_return.CALL_SECONDS, max_seconds=result_wake.RESERVATION,
                provider="chatgpt", roles=["design","review"], tests=["normal","optimized"],
                publishes=False, scheduled_reviews_unchanged=True)


def reviewed_snapshot(review, old, revision, source, native):
    """Bind all copied bytes and the resulting job identities before cutover."""
    import hashlib
    import mixed_intervals as mixed
    from replay47 import NATIVE
    tools = {name: hashlib.sha256(data).hexdigest() for name, data in native.items()}
    if set(NATIVE.values()) & set(old["source_hashes"]):
        require(set(tools) == set(NATIVE.values()), "keep both reviewed native replay tools")
    require(review.get("replay47_native_sha256", {}) == tools, "reviewed native payload differs")
    hashes = dict(snapshot_files(source), **tools)
    require(review.get("source_revision") == revision and review.get("source_manifest_sha256") == digest(hashes),
            "review must bind published revision and complete snapshot")
    config = dict(old, revision=revision, source_hashes=hashes)
    specs = [mixed.make_spec(length, config) for length in mixed.LENGTHS]
    specs.append(mixed.make_spec(157, config, omit_seven=True))
    require(review.get("interval_specs") == {s["id"]: digest(s) for s in specs},
            "review must bind exact numerical specifications")
    require("result_wake.py" in hashes and review.get("result_contract")==result_contract(config),
            "review must bind the verified-result callback and seed")
    return hashes


def activate(review_path,model_path,root=runner.DEFAULT_ROOT,*,migrate_unstarted=False,adopt_recorded_health_hold=False,decouple_household=False,replay47_bundle=None):
    root=Path(root)
    require(SOURCE.parents[2].is_dir(),"repository path")
    review=read(review_path);validate_review(review)
    native = native_replay_payload(replay47_bundle, review)
    git=lambda *args:subprocess.check_output(["git","-C",str(SOURCE.parents[2]),*args],text=True).strip()
    require(not git("status","--porcelain"),"commit reviewed source before activation")
    revision=git("rev-parse","HEAD")
    require(git("branch","--show-current")==BRANCH,"dedicated campaign branch required")
    remote=git("ls-remote","origin","refs/heads/"+BRANCH)
    require(remote.split()[0]==revision,"exact revision not published")
    with runner.dispatcher_lock(root) as fd:
        require(fd is not None,"dispatcher active")
        with peer_guard() as peer:
            require(peer,"PDAC active")
            db=runner.connect(root);campaign.schema(db)
            old=read(root/"config.json");before=runner.control(db)
            require(not (decouple_household and (migrate_unstarted or adopt_recorded_health_hold)), "conflicting migrations")
            health_plan=None
            if adopt_recorded_health_hold:
                require(migrate_unstarted and before.get("paused")=="1" and
                        before.get("reason")=="TimeoutExpired: Command '['/Applications/VirtualBox.app/Contents/MacOS/VBoxManage', 'list', 'runningvms']' timed out after 10 seconds" and
                        before.get("pause_kind") not in ("operator","integrity") and
                        not db.execute("select 1 from jobs where state='failed'").fetchone(),
                        "only the recorded legacy monitoring timeout may be adopted")
            if decouple_household:
                import health_decoupling
                health_decoupling.source_check(old,SOURCE)
                health_plan=health_decoupling.plan(root,db,old)
                require(review.get("health_remediation_plan_sha256")==digest(health_plan),"review does not bind exact retirement plan")
                require(not read(model_path)["calls"],"health cutover cannot import model calls")
                plan=health_plan["tail"]
            elif migrate_unstarted:
                validate_policy_source(old)
                plan=unstarted_plan(root,db,old)
                require(not read(model_path)["calls"],"policy migration cannot import model calls")
            else:
                validate_pending(db);plan=[]
            require(not db.execute("select 1 from attempts where ended is null").fetchone(),"unreconciled attempt")
            require(not db.execute("select 1 from coordination where ended is null").fetchone(),"unreconciled coordinator")
            require(not before.get("cleanup_group"),"unresolved mathematics process group")
            require(before.get("cleanup_groups","[]")=="[]","unresolved recovered process groups")
            require(runner.environment()==old["environment"],"environment drift")
            intended = reviewed_snapshot(review, old, revision, SOURCE, native)
            # No existing health/operator/usage pause is released here.
            backup=root/"migrations"/str(time.time_ns());backup.mkdir(parents=True)
            atomic(backup/"config-before.json",old);atomic(backup/"control-before.json",before)
            dst=sqlite3.connect(backup/"state-before.sqlite3");db.backup(dst);dst.close()
            if migrate_unstarted or decouple_household:
                shutil.copytree(root/"specs",backup/"specs-before")
            for name in ("control",LABEL+".plist"):
                shutil.copy2(root/name,backup/name)
            if (root/"supervisor").exists():shutil.copy2(root/"supervisor",backup/"supervisor-before")
            launch=Path.home()/"Library/LaunchAgents"/(LABEL+".plist")
            shutil.copy2(launch,backup/"launchagent-before.plist")
            snapshot=root/"snapshots"/revision
            require(not snapshot.exists(),"snapshot already exists; inspect journal before retry")
            snapshot.mkdir()
            for p in SOURCE.iterdir():
                if p.is_file() and (p.suffix in (".py",".md",".json") or p.name=="Snakefile"):
                    shutil.copyfile(p,snapshot/p.name);(snapshot/p.name).chmod(0o444)
            for name, data in native.items():
                (snapshot/name).write_bytes(data)
                (snapshot/name).chmod(0o555)
            hashes={p.name:file_hash(p) for p in snapshot.iterdir()};snapshot.chmod(0o555)
            require(hashes == intended and review == read(review_path), "candidate drift during snapshot copy")
            config=dict(old,revision=revision,source=str(snapshot),source_hashes=hashes,campaign_enabled=True,
                        review_receipt_sha256=file_hash(review_path),predecessor_revision=old["revision"],
                        model_lane="native_codex_heartbeat",subscription_reserve_percent=0,feedback_protocol=1,
                        numerical_pipeline=1,result_loop=1,result_lane="codex_verified_return",
                        autonomy_policy=old.get("autonomy_policy",{"enabled":True,"cadence_seconds":43200,"lease_seconds":7200}),
                        policy_authority="Luke standing autonomous research and Site publication instruction 2026-12-02")
            if decouple_household:
                config.update(service_fingerprints={},household_dependencies=False,campaign_generation_enabled=False,
                              limits=dict(runner.LIMITS))
                atomic(backup/"health-retirement-plan.json",health_plan)
            journal={"phase":"prepared","revision":revision,"old_revision":old["revision"],"pause_preserved":before,
                     "unstarted_rebind":[{"id":x["id"],"old_spec_hash":digest(x["before"]),
                                          "new_spec_hash":digest(campaign.make_spec(x["input"],config))} for x in plan],
                     "adopt_recorded_health_hold":adopt_recorded_health_hold,
                     "health_remediation_plan_sha256":digest(health_plan) if health_plan else None,
                     "recovery":"Inspect journal, config-before, state-before and specs-before under dispatcher lock; preserve later ledgers, never reset budgets."}
            atomic(backup/"journal.json",journal)
            # Stop registration, not a running worker: exclusive lock already held.
            domain="gui/"+str(os.getuid())
            try:
                subprocess.run(["launchctl","bootout",domain+"/"+LABEL],check=True,capture_output=True)
                if decouple_household:
                    health_decoupling.apply(root,db,health_plan,config,file_hash(review_path))
                    runner.event(db,"reviewed_health_retirement",{"plan_sha256":digest(health_plan),"review_sha256":file_hash(review_path),"attempted_job_preserved":True,"tail_only":True})
                    atomic(backup/"journal.json",dict(journal,phase="specifications_rebound"))
                elif migrate_unstarted:
                    rebind_unstarted(root,db,plan,config)
                    with db:
                        db.execute("update reasoning_requests set state='awaiting_native_controller' where state in ('paused_allowance_unprotected','blocked_launch_integration_unimplemented')")
                    atomic(backup/"journal.json",dict(journal,phase="specifications_rebound"))
                else:
                    with db:
                        campaign.seed_known_signatures(db)
                        for call in read(model_path)["calls"]:
                            require(call.get("ended_at") is not None,"model invocation still active")
                            db.execute("insert or ignore into model_invocations values (?,?,?,?,?,?,?)",(call["event"],call["role"],call["reserved_at"],call["ended_at"],call["state"],call["model"],call["mechanism"]))
                atomic(root/"config.json",config)
                ctl=root/"control"
                text="#!/bin/sh\nexec '"+runner.PYTHON+"' -B '"+str(snapshot/"runner.py")+"' --runtime '"+str(root)+"' \"$@\"\n"
                temp=root/"control.next";temp.write_text(text);temp.chmod(0o700);os.replace(temp,ctl)
                supervisor_text="#!/bin/sh\nexec '"+runner.PYTHON+"' -B '"+str(snapshot/"supervisor.py")+"' --runtime '"+str(root)+"' \"$@\"\n"
                temp=root/"supervisor.next";temp.write_text(supervisor_text);temp.chmod(0o700);os.replace(temp,root/"supervisor")
                plist=plistlib.loads((backup/(LABEL+".plist")).read_bytes())
                plist["ProgramArguments"]=[runner.PYTHON,"-B",str(snapshot/"runner.py"),"--runtime",str(root),"dispatch"]
                for target in (root/(LABEL+".plist"),launch):
                    tmp=target.with_suffix(".plist.next");tmp.write_bytes(plistlib.dumps(plist));os.replace(tmp,target)
                runner.set_control(db,published_revision=revision)
                require(all(runner.control(db).get(k)==before.get(k) for k in ("paused","stop","reason")),"cutover changed pause controls")
                if adopt_recorded_health_hold:
                    runner.set_control(db,paused=1,stop=0,pause_kind="recoverable")
                    runner.event(db,"autonomy_health_adoption",{"reason":before["reason"],"authority":"standing autonomous instruction 2026-12-02"})
                subprocess.run(["launchctl","bootstrap",domain,str(launch)],check=True,capture_output=True)
                atomic(backup/"journal.json",dict(journal,phase="registered",scope="configuration; actual dispatch must be separately observed"))
            except BaseException:
                runner.set_control(db,paused=1,stop=1,pause_kind="integrity",reason="migration incomplete; inspect retained journal; recovery required")
                atomic(backup/"journal.json",dict(journal,phase="incomplete",recovery_required=True))
                raise
    print(str(backup))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--review",type=Path,required=True);p.add_argument("--models",type=Path,required=True)
    p.add_argument("--migrate-unstarted",action="store_true",help="rebind never-started generated pairs for the named policy-only predecessor")
    p.add_argument("--adopt-recorded-health-hold",action="store_true",help="classify the exact inspected legacy timeout as automatically recoverable")
    p.add_argument("--decouple-household",action="store_true",help="reviewed retirement of1687 and migration of untouched1693/1699, with no household dependencies")
    p.add_argument("--replay47-bundle",type=Path,help="two native tools bound to the independent review")
    args=p.parse_args();activate(args.review,args.models,migrate_unstarted=args.migrate_unstarted,adopt_recorded_health_hold=args.adopt_recorded_health_hold,decouple_household=args.decouple_household,replay47_bundle=args.replay47_bundle)
