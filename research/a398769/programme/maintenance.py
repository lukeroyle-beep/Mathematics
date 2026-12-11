"""Explicit bounded commissioning, never callable by a generated research spec."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import time
from common import atomic, require
import campaign
import runner
from exclusive import peer_guard
from monitor import resources, services, violation


def run(action, root=runner.DEFAULT_ROOT):
    start=time.monotonic()
    source=Path(__file__).resolve().parent
    tests=[str(p) for p in sorted(source.glob("test_*.py"))]
    commands={
      "tests":[runner.PYTHON,"-B","-m","pytest","-q",*tests,"-p","no:cacheprovider"],
      "optimized-tests":[runner.PYTHON,"-O","-B","-m","pytest","-q",*tests,"-p","no:cacheprovider"],
      "build-replay47":[runner.PYTHON,"-B",str(source/"replay47_build.py"),str(root)],
      "model-probe":[runner.PYTHON,"-B",str(source/"model_route.py")],
      "controls":[runner.PYTHON,"-B","-c","from verifiers import controls,check_increment; from experiments import increment; controls(); [check_increment(a,increment(a),lambda:None) for a in (37,43)]; print('controls and distinct increment arithmetic passed')"],
    }
    require(action in commands,"unregistered maintenance action")
    with runner.dispatcher_lock(root) as lock:
        require(lock is not None,"research dispatcher active")
        with peer_guard() as peer:
            require(peer,"peer active")
            db=runner.connect(root); campaign.schema(db)
            require(runner.control(db).get("paused")!="1","existing mathematics pause")
            require(not db.execute("select 1 from coordination where ended is null").fetchone(),"unreconciled maintenance reservation")
            require(runner.usage(db)+1800<=runner.LIMITS["worker_seconds_24h"],"rolling maintenance budget")
            with db:
                rid=db.execute("insert into coordination(started,charged_seconds,outcome) values (?,1800,?)",(time.time(),"maintenance:"+action)).lastrowid
            log=Path(root)/"logs"/("maintenance-"+str(rid)+".log")
            process=None; reason=None; peak=0
            try:
                obs,svc=resources(root),services()
                require(not violation(obs) and svc["healthy"],"maintenance preflight failed")
                peak=obs["rss_bytes"]
                with log.open("wb") as out:
                    process=subprocess.Popen(commands[action],cwd=source,env=dict(os.environ,**runner.THREAD_ENV,PYTHONDONTWRITEBYTECODE="1"),stdout=out,stderr=subprocess.STDOUT,start_new_session=True,pass_fds=(lock,*peer))
                    last_service=start
                    while process.poll() is None:
                        obs=resources(root,process.pid); peak=max(peak,obs["rss_bytes"])
                        if time.monotonic()-last_service>=60:
                            svc=services();last_service=time.monotonic()
                        reason=(violation(obs) or ("service failure" if not svc["healthy"] else None) or
                                ("timeout" if time.monotonic()-start>=1800 else None) or
                                ("operator pause" if runner.control(db).get("paused")=="1" else None))
                        if reason:
                            runner.set_control(db,paused=1,stop=1,reason=reason);break
                        atomic(Path(root)/"maintenance-heartbeat.json",{"action":action,"time":time.time(),"elapsed":time.monotonic()-start,"rss_bytes":peak})
                        time.sleep(1)
                    runner.terminate_group(process)
                obs,svc=resources(root),services()
                require(not violation(obs) and svc["healthy"],"maintenance postflight failed")
                with db:
                    db.execute("update coordination set ended=?,charged_seconds=?,outcome=? where id=?",(time.time(),time.monotonic()-start,"maintenance:"+action+":"+str(process.returncode),rid))
                result={"action":action,"returncode":process.returncode,"seconds":time.monotonic()-start,"peak_rss_bytes":peak,"pre_and_post_services_healthy":True,"log":str(log),"reason":reason}
                atomic(Path(root)/"acceptance"/("continuation-"+action+"-"+str(rid)+".json"),result)
                print(json.dumps(result))
                return process.returncode
            except BaseException:
                runner.set_control(db,paused=1,stop=1,reason="maintenance failure; reservation retained; inspect before resume")
                if process:runner.terminate_group(process)
                raise


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("action",choices=("tests","optimized-tests","model-probe","controls","build-replay47"))
    raise SystemExit(run(parser.parse_args().action))
