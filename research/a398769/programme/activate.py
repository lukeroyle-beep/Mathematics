"""Explicit reviewed snapshot cutover. Reuses the one existing LaunchAgent."""
import argparse
import os
from pathlib import Path
import plistlib
import shutil
import sqlite3
import subprocess
import time
from common import atomic, file_hash, read, require
import campaign
import runner
from exclusive import peer_guard

LABEL="uk.lukeroyle.a398769.programme"
BRANCH="research/a398769-continuing-campaign"
SOURCE=Path(__file__).resolve().parent


def executable_manifest(source=SOURCE):
    return {p.name:file_hash(p) for p in source.iterdir() if p.is_file() and (p.suffix==".py" or p.name in ("Snakefile","specs.json"))}


def validate_review(review,source=SOURCE):
    require(review.get("accepted") is True and review.get("independent") is True,"independent review not accepted")
    require(review.get("executable_manifest")==executable_manifest(source),"review does not bind exact executable source")
    require(review.get("tests_passed") is True and review.get("optimized_tests_passed") is True,"required tests not passed")


def validate_pending(db):
    require(not db.execute("select 1 from jobs where state in ('queued','running','completed-unverified','incomplete')").fetchone(),
            "unfinished or queued work requires explicit provenance migration")


def activate(review_path,model_path,root=runner.DEFAULT_ROOT):
    require(SOURCE.parents[2].is_dir(),"repository path")
    review=read(review_path);validate_review(review)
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
            validate_pending(db)
            require(not db.execute("select 1 from attempts where ended is null").fetchone(),"unreconciled attempt")
            require(not db.execute("select 1 from coordination where ended is null").fetchone(),"unreconciled coordinator")
            old=read(root/"config.json");before=runner.control(db)
            require(not before.get("cleanup_group"),"unresolved mathematics process group")
            require(before.get("cleanup_groups","[]")=="[]","unresolved recovered process groups")
            require(runner.environment()==old["environment"],"environment drift")
            # No existing health/operator/usage pause is released here.
            backup=root/"migrations"/str(time.time_ns());backup.mkdir(parents=True)
            atomic(backup/"config-before.json",old);atomic(backup/"control-before.json",before)
            dst=sqlite3.connect(backup/"state-before.sqlite3");db.backup(dst);dst.close()
            for name in ("control",LABEL+".plist"):
                shutil.copy2(root/name,backup/name)
            launch=Path.home()/"Library/LaunchAgents"/(LABEL+".plist")
            shutil.copy2(launch,backup/"launchagent-before.plist")
            snapshot=root/"snapshots"/revision
            require(not snapshot.exists(),"snapshot already exists; inspect journal before retry")
            snapshot.mkdir()
            for p in SOURCE.iterdir():
                if p.is_file() and (p.suffix in (".py",".md",".json") or p.name=="Snakefile"):
                    shutil.copyfile(p,snapshot/p.name);(snapshot/p.name).chmod(0o444)
            hashes={p.name:file_hash(p) for p in snapshot.iterdir()};snapshot.chmod(0o555)
            config=dict(old,revision=revision,source=str(snapshot),source_hashes=hashes,campaign_enabled=True,
                        review_receipt_sha256=file_hash(review_path),predecessor_revision=old["revision"],
                        model_lane="paused_unprotected_subscription_reserve")
            atomic(backup/"journal.json",{"phase":"prepared","revision":revision,"old_revision":old["revision"],"pause_preserved":before})
            with db:
                campaign.seed_known_signatures(db)
                for call in read(model_path)["calls"]:
                    require(call.get("ended_at") is not None,"model invocation still active")
                    db.execute("insert or ignore into model_invocations values (?,?,?,?,?,?,?)",(call["event"],call["role"],call["reserved_at"],call["ended_at"],call["state"],call["model"],call["mechanism"]))
            # Stop registration, not a running worker: exclusive lock already held.
            domain="gui/"+str(os.getuid())
            subprocess.run(["launchctl","bootout",domain+"/"+LABEL],check=True,capture_output=True)
            try:
                atomic(root/"config.json",config)
                ctl=root/"control"
                text="#!/bin/sh\nexec '"+runner.PYTHON+"' -B '"+str(snapshot/"runner.py")+"' --runtime '"+str(root)+"' \"$@\"\n"
                temp=root/"control.next";temp.write_text(text);temp.chmod(0o700);os.replace(temp,ctl)
                plist=plistlib.loads((backup/(LABEL+".plist")).read_bytes())
                plist["ProgramArguments"]=[runner.PYTHON,"-B",str(snapshot/"runner.py"),"--runtime",str(root),"dispatch"]
                for target in (root/(LABEL+".plist"),launch):
                    tmp=target.with_suffix(".plist.next");tmp.write_bytes(plistlib.dumps(plist));os.replace(tmp,target)
                runner.set_control(db,published_revision=revision)
                require(all(runner.control(db).get(k)==before.get(k) for k in ("paused","stop","reason")),"cutover changed pause controls")
                subprocess.run(["launchctl","bootstrap",domain,str(launch)],check=True,capture_output=True)
                atomic(backup/"journal.json",{"phase":"registered","revision":revision,"old_revision":old["revision"],"pause_preserved":before,"scope":"configuration; actual dispatch must be separately observed"})
            except BaseException:
                runner.set_control(db,paused=1,stop=1,reason="migration incomplete; inspect retained journal; explicit recovery required")
                raise
    print(str(backup))


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--review",type=Path,required=True);p.add_argument("--models",type=Path,required=True)
    args=p.parse_args();activate(args.review,args.models)
