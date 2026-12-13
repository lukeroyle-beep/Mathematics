"""Supported Codex status protocol only. This file cannot request a model turn."""
import json
import os
from pathlib import Path
import selectors
import subprocess
import tempfile
import time

METHODS={"initialize","account/read","model/list","account/rateLimits/read"}
STATUS_SECONDS=60


def probe(executable=None,*,guard=None):
    result={"state":"status_only_native_controller_owns_reasoning", "model_invocations":0,
            "invocation_route":"native Codex app heartbeat; this CLI adapter only reads account status",
            "reserve_percent":0,"reserve_required":False,"enforceable_allocation":False,
            "note":"This probe is status-only. Separate verified-result calls have their own controller ledger.",
            "output_token_cap":"not established; do not equate context window with output cap"}
    executable=Path.home()/".local/bin/codex" if executable is None else Path(executable)
    started=time.monotonic()
    deadline=started+STATUS_SECONDS
    with tempfile.TemporaryDirectory(prefix="math-codex-status-") as scratch:
        env={k:os.environ[k] for k in ("HOME","USER","LOGNAME","PATH","TMPDIR","LANG") if k in os.environ}
        p=subprocess.Popen([str(executable),"app-server","--stdio","-c",'forced_login_method="chatgpt"',
                            "-c",'model_provider="openai"',"-c","sqlite_home="+json.dumps(scratch),
                            "-c","log_dir="+json.dumps(scratch),"-c","analytics.enabled=false"],
                           stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env,cwd=scratch)
        buffer=bytearray(); received=0;seq=0
        checking_guard=False
        def request(method,params):
            nonlocal seq,received,checking_guard
            if method not in METHODS:raise ValueError("status-only protocol")
            seq+=1;p.stdin.write((json.dumps({"id":seq,"method":method,"params":params})+"\n").encode());p.stdin.flush()
            with selectors.DefaultSelector() as selector:
                selector.register(p.stdout,selectors.EVENT_READ)
                while time.monotonic()<deadline:
                    if guard is not None:
                        # The caller owns pause and resource exceptions, even
                        # if they subclass a status parser error such as ValueError.
                        checking_guard=True
                        guard()
                        checking_guard=False
                    if b"\n" in buffer:
                        line,_,rest=buffer.partition(b"\n");buffer[:]=rest
                        value=json.loads(line)
                        if value.get("id")==seq:
                            if "error" in value:raise ValueError("status request rejected")
                            return value["result"]
                    elif selector.select(min(1,max(0,deadline-time.monotonic()))):
                        data=os.read(p.stdout.fileno(),8192);received+=len(data)
                        if not data or received>1_000_000:raise ValueError("status stream bound")
                        buffer.extend(data)
                raise TimeoutError("status timeout")
        try:
            result["telemetry"]="initialize"
            request("initialize",{"clientInfo":{"name":"a398769_status","version":"1"}})
            p.stdin.write(b'{"method":"initialized"}\n');p.stdin.flush()
            result["telemetry"]="account"
            account=request("account/read",{"refreshToken":False}).get("account")
            result["chatgpt_login"]=isinstance(account,dict) and account.get("type")=="chatgpt"
            if not result["chatgpt_login"]:
                raise ValueError("ordinary ChatGPT login required")
            result["telemetry"]="catalog"
            catalog=request("model/list",{"includeHidden":False,"limit":100})
            result["visible_model_ids"]=[m.get("id") for m in catalog.get("data",[]) if m.get("hidden") is False]
            result["catalog_complete"]=catalog.get("nextCursor") is None
            if not result["catalog_complete"] or not result["visible_model_ids"]:
                raise ValueError("complete visible model catalog required")
            result["telemetry"]="allowance"
            quota=request("account/rateLimits/read",{})
            windows=[]
            buckets=quota.get("rateLimitsByLimitId",{})
            if not buckets and isinstance(quota.get("rateLimits"),dict):buckets={"legacy":quota["rateLimits"]}
            current=buckets.get("codex") or quota.get("rateLimits") or {}
            active=[current[k] for k in ("primary","secondary") if current.get(k) is not None]
            result["ordinary_usage"]=(bool(active) and quota.get("ordinaryUsageAllowed",True) is True and
                    current.get("spendControlReached",False) is False and not current.get("rateLimitReachedType") and
                    all(isinstance(w,dict) and type(w.get("usedPercent")) is int and 0<=w["usedPercent"]<100
                        for w in active))
            for bucket in (current,):
                for key in ("primary","secondary"):
                    win=bucket.get(key)
                    if isinstance(win,dict) and win.get("windowDurationMins")==10080 and type(win.get("usedPercent")) is int:
                        windows.append({"remaining_percent":100-win["usedPercent"],"resets_at":win.get("resetsAt")})
            result["weekly_observations"]=windows
            result["telemetry"]="read_complete"
        except (OSError,ValueError,TimeoutError,KeyError) as exc:
            if checking_guard:
                raise
            result["error"]=type(exc).__name__+": "+str(exc)
            if type(exc) is TimeoutError and str(exc)=="status timeout":
                result["status_timeout"]=True
        finally:
            # Stay in the maintenance process group so interruption of this
            # caller cannot strand a separate app-server group.
            p.terminate()
            try:p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                p.kill();p.wait(timeout=2)
            p.stdin.close();p.stdout.close()
    result["observed_at"]=time.time()
    result["elapsed_seconds"]=time.monotonic()-started
    return result


if __name__=="__main__":
    print(json.dumps(probe(),sort_keys=True))
