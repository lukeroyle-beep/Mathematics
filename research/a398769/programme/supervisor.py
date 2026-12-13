#!/usr/bin/env python3
"""Bookkeeping for the native Codex heartbeat, never a model or research launcher.

The app owns turn scheduling. Its turns cannot be hard time-limited by this
module. Leases prevent duplicate controller ownership and retain interrupted
turns; they are not proof that a native turn has terminated. Only lifecycle
changes refresh autonomy.json. Recording publication cannot generate another
Site publication by changing the input observation.
"""
import argparse
import contextlib
import datetime as dt
import fcntl
import json
from pathlib import Path
import re
import time
from urllib.parse import urlparse
import uuid
from zoneinfo import ZoneInfo

from common import Discrepancy, atomic, digest, read, require
import runner

SITE_ID = "appgprj_6b0fe2005e4c8191982e890b4127db58"
SITE_URL = "https://a398769-research.luke-royle.chatgpt.site"
SHA = re.compile(r"^[0-9a-f]{64}$")
REVISION = re.compile(r"^[0-9a-f]{40}$")
IDENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,159}$")
FINDING_IDENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
FILESYSTEM_PATH = re.compile(r'(?<![\w/])/(?![/\s])[^\s/]+|(?<![\w:/])//[^\s/]+/|(?<!\w)~(?:[\w.-]+)?[/\\]|(?<!\w)[a-zA-Z]:[/\\]|(?<!\\)\\\\[^\\\s]+\\')
FINISH_STATES = {"completed", "deferred", "attention_required"}
FINDING_STATES = {"proposed", "under_review", "reviewed", "rejected"}
TRANSITIONS = {"proposed": {"under_review", "reviewed", "rejected"},
               "under_review": {"reviewed", "rejected"}, "reviewed": set(), "rejected": set()}


def iso(value):
    return None if value is None else dt.datetime.fromtimestamp(value, dt.timezone.utc).isoformat().replace("+00:00", "Z")


def safe_text(value, limit=500):
    require(isinstance(value, str) and 0 < len(value) <= limit, "invalid bounded text")
    require(all(ord(c) >= 32 and ord(c)!=127 for c in value), "control characters in text")
    require(not FILESYSTEM_PATH.search(value) and not re.search(r"(?i)(file://|https?://|[\w.+-]+@[\w.-]+\.[A-Z]{2,}|Bearer\s+\S+|BEGIN .*PRIVATE KEY|sk[-_][\w-]{10,}|(?:password|secret|api[_ -]?key|access[_ -]?token|authorization)\s*[:=])", value), "private path, credential or unstructured link in text")
    return value


def safe_evidence(value,revision):
    require(isinstance(value, list) and 1 <= len(value) <= 12, "invalid evidence list")
    out=[]
    for item in value:
        require(isinstance(item, dict) and set(item)=={"label", "url"}, "unknown evidence fields")
        safe_text(item["label"],120)
        url=item["url"]
        require(isinstance(url,str) and len(url)<=1200, "invalid evidence URL")
        p=urlparse(url)
        require(p.scheme=="https" and not p.username and not p.password and not p.query and p.port is None,
                "unsafe evidence URL")
        require(p.netloc=="github.com" and re.fullmatch(r"/lukeroyle-beep/Mathematics/blob/"+revision+r"/research/[A-Za-z0-9_./-]+",p.path)
                and ".." not in p.path.split("/") and not p.fragment,
                "evidence must use a pinned mathematics source URL")
        out.append(dict(item))
    require(len({x["url"] for x in out})==len(out), "duplicate evidence URL")
    return out


def finding_payload(value):
    require(isinstance(value,dict) and set(value)=={"id","title","status","summary","source_revision","evidence"}, "unknown finding fields")
    require(isinstance(value["id"],str) and FINDING_IDENT.fullmatch(value["id"]), "invalid finding identity")
    require(value["status"] in FINDING_STATES, "model findings cannot claim verified finite computation or theorem promotion")
    safe_text(value["title"],160);safe_text(value["summary"],2000)
    require(isinstance(value["source_revision"],str) and REVISION.fullmatch(value["source_revision"]), "invalid finding source revision")
    safe_evidence(value["evidence"],value["source_revision"])
    return value


def policy(root):
    config=read(Path(root)/"config.json")
    p=config.get("autonomy_policy",{})
    require(isinstance(p,dict), "invalid autonomy policy")
    cadence=p.get("cadence_seconds",43200)
    lease=p.get("lease_seconds",7200)
    require(type(cadence) is int and 900<=cadence<=86400, "invalid controller cadence")
    require(type(lease) is int and 300<=lease<=86400, "invalid controller lease")
    automation=p.get("automation_id")
    require(automation is None or isinstance(automation,str) and IDENT.fullmatch(automation), "invalid automation identity")
    hours=p.get("review_hours_local",[8,20] if cadence==43200 else [])
    require(isinstance(hours,list) and all(type(x) is int and 0<=x<=23 for x in hours) and hours==sorted(set(hours)), "invalid review hours")
    timezone=p.get("timezone","Europe/London")
    require(timezone=="Europe/London", "unsupported controller timezone")
    return {"enabled":p.get("enabled") is True,"cadence_seconds":cadence,"lease_seconds":lease,"automation_id":automation,"review_hours_local":hours,"timezone":timezone,"feedback_required":config.get("feedback_protocol")==1}


def next_review(now,p):
    if not p["review_hours_local"]: return now+p["cadence_seconds"]
    zone=ZoneInfo(p["timezone"])
    current=dt.datetime.fromtimestamp(now,zone)
    for days in range(3):
        date=current.date()+dt.timedelta(days=days)
        for hour in p["review_hours_local"]:
            target=dt.datetime.combine(date,dt.time(hour),zone).timestamp()
            if target>now: return target
    raise Discrepancy("next scheduled review unavailable")


def schema(db):
    db.executescript("""
      create table if not exists controller_runs(
        id text primary key, trigger text not null, started real not null,
        updated real not null, ended real, state text not null, summary text,
        next_review real, native_thread_id text, native_turn_id text);
      create unique index if not exists controller_one_running on controller_runs(state) where state='running';
      create table if not exists controller_events(
        id integer primary key, time real not null, cycle text, kind text not null, data text not null);
      create table if not exists controller_findings(
        id text primary key, payload text not null, payload_sha256 text not null,
        review_sha256 text, created real not null, updated real not null);
      create table if not exists controller_reviews(
        event text primary key, cycle text not null references controller_runs(id), created real not null);
      create table if not exists controller_publication_claims(
        cycle text primary key references controller_runs(id), acquired real not null, updated real not null,
        released real, outcome text, receipt_sha256 text);
      create unique index if not exists controller_one_publication_claim
        on controller_publication_claims((1)) where released is null;
      create table if not exists controller_publications(
        id integer primary key, cycle text not null references controller_runs(id),
        site_id text not null, data_revision text not null, content_sha256 text not null, attempt integer not null,
        version integer not null, deployment_id text not null unique, url text not null,
        state text not null, receipt_sha256 text, created real not null, updated real not null,
        unique(site_id,data_revision,content_sha256,attempt));
    """)
    # Additive compatibility only; historical receipts remain intact. Legacy
    # publication rows without content identity cannot satisfy a new no-op check.
    columns={r[1] for r in db.execute("pragma table_info(controller_runs)")}
    for name in ("native_thread_id","native_turn_id"):
        if name not in columns:db.execute("alter table controller_runs add column "+name+" text")
    columns={r[1] for r in db.execute("pragma table_info(controller_publications)")}
    if "content_sha256" not in columns:db.execute("alter table controller_publications add column content_sha256 text")
    columns={r[1] for r in db.execute("pragma table_info(controller_publication_claims)")}
    if "updated" not in columns:
        db.execute("alter table controller_publication_claims add column updated real")
        db.execute("update controller_publication_claims set updated=acquired")
    db.execute("create unique index if not exists controller_native_turn on controller_runs(native_thread_id,native_turn_id) where native_thread_id is not null and native_turn_id is not null")
    import campaign, feedback
    campaign.schema(db);feedback.schema(db)
    db.commit()


def event(db,now,cycle,kind,data):
    db.execute("insert into controller_events(time,cycle,kind,data) values (?,?,?,?)",
               (now,cycle,kind,json.dumps(data,sort_keys=True)))


@contextlib.contextmanager
def session(root):
    root=Path(root)
    require((root/"state.sqlite3").is_file() and (root/"config.json").is_file(), "existing mathematics runtime required")
    if root.resolve()==runner.DEFAULT_ROOT.resolve():
        runner.snapshot_check(read(root/"config.json"))
    with (root/"controller.lock").open("a+") as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise Discrepancy("controller bookkeeping busy; retry later")
        db=runner.connect(root)
        try:
            schema(db)
            yield db,policy(root)
        finally:
            db.close();fcntl.flock(lock,fcntl.LOCK_UN)


def active_cycle(db,cycle,now,p,allow_finished=False):
    require(isinstance(cycle,str) and IDENT.fullmatch(cycle), "invalid controller cycle")
    row=db.execute("select * from controller_runs where id=?",(cycle,)).fetchone()
    require(row is not None, "unknown controller cycle")
    if not allow_finished:
        require(row["state"]=="running", "controller cycle is not running")
        require(row["updated"]<=now and now-row["updated"]<=p["lease_seconds"], "controller lease expired; reconcile before continuing")
    return row


def unresolved_reviews(db):
    if not db.execute("select 1 from sqlite_master where type='table' and name='model_invocations'").fetchone(): return []
    return [dict(r) for r in db.execute("select m.event,l.cycle,m.state from model_invocations m left join controller_reviews l using(event) where m.ended is null and m.mechanism='native_codex_heartbeat_review'")]


def observation(db,p):
    # A numerical return has a separate receipt. It cannot refresh a Site review.
    row=db.execute("select * from controller_runs where trigger!='result' order by started desc,rowid desc limit 1").fetchone()
    completed=db.execute("select max(ended) from controller_runs where state='completed' and trigger!='result'").fetchone()[0]
    findings=[json.loads(x[0]) for x in db.execute("select payload from (select payload,created,id from controller_findings order by created desc,id desc limit 100) order by created,id")]
    changed=db.execute("select max(updated) from controller_findings").fetchone()[0]
    observed=max([x for x in [row["updated"] if row else None,changed] if x is not None],default=None)
    state="stopped" if not p["enabled"] else "scheduled"
    if row and p["enabled"]:
        state="commissioning" if row["state"]=="running" and row["trigger"]=="commissioning" else (
            "running" if row["state"]=="running" else "scheduled" if row["state"]=="completed" else
            "attention_required" if row["state"] in ("attention_required","interrupted") else "deferred")
    return {"schema_version":1,"observed_at":iso(observed),"state":state,
            "cadence_seconds":p["cadence_seconds"],"automation_id":p["automation_id"],
            "last_started_at":iso(row["started"]) if row else None,
            "last_completed_at":iso(completed),"next_review_at":iso(row["next_review"]) if row else None,
            "findings":findings}


def export(root,db,p):
    result=observation(db,p)
    # No fabricated observation before the first controller run.
    if result["observed_at"] is not None: atomic(Path(root)/"autonomy.json",result)
    return result


def job_summary(db):
    counts={r[0]:r[1] for r in db.execute("select state,count(*) from jobs where role='compute' group by state")}
    ctl=dict(db.execute("select key,value from control"))
    return {"compute_counts":counts,"worker_paused":ctl.get("paused")=="1",
            "worker_pause_kind":ctl.get("pause_kind","unknown")}


def begin(root,trigger="scheduled",now=None,*,native_thread_id=None,native_turn_id=None):
    now=time.time() if now is None else now
    require(trigger in ("scheduled","commissioning"), "invalid controller trigger")
    require((native_thread_id is None)==(native_turn_id is None), "native thread and turn identity must be supplied together")
    require(native_thread_id is None or all(isinstance(x,str) and IDENT.fullmatch(x) for x in (native_thread_id,native_turn_id)), "invalid native turn identity")
    with session(root) as (db,p):
        require(p["enabled"], "autonomous controller is disabled")
        if trigger=="scheduled":
            require(p["automation_id"] is not None and native_thread_id is not None, "scheduled controller needs saved automation and native turn identities")
        if native_thread_id is not None:
            duplicate=db.execute("select * from controller_runs where native_thread_id=? and native_turn_id=?",(native_thread_id,native_turn_id)).fetchone()
            if duplicate:
                require(duplicate["state"]=="running" and 0<=now-duplicate["updated"]<=p["lease_seconds"], "native turn already recorded; reconcile its retained cycle")
                return {"cycle_id":duplicate["id"],"recovered_cycle":None,"unchanged":True,"autonomy":observation(db,p),**job_summary(db)}
        require(not unresolved_reviews(db), "review outcome unresolved; reconcile the recorded event before another cycle")
        require(not db.execute("select 1 from controller_publication_claims where released is null").fetchone(),
                "publication ownership unresolved; close-publication or recover the ended native turn")
        recovered=None
        db.execute("begin immediate")
        try:
            prior=db.execute("select * from controller_runs where state='running'").fetchone()
            if prior:
                require(now>=prior["updated"], "controller clock moved backwards")
                require(now-prior["updated"]>p["lease_seconds"], "another controller cycle holds the lease")
                raise Discrepancy("expired controller lease requires native ended-turn evidence; recover-cycle before beginning")
            cycle="controller-"+uuid.uuid4().hex
            db.execute("insert into controller_runs(id,trigger,started,updated,ended,state,summary,next_review,native_thread_id,native_turn_id) values (?,?,?,?,?,?,?,?,?,?)",(cycle,trigger,now,now,None,"running",None,None,native_thread_id,native_turn_id))
            event(db,now,cycle,"begin",{"trigger":trigger,"native_turn_runtime_limit_enforced":False})
            db.commit()
        except BaseException: db.rollback();raise
        return {"cycle_id":cycle,"recovered_cycle":recovered,"autonomy":export(root,db,p),**job_summary(db)}


def receipt_time(value):
    require(isinstance(value,str) and re.search(r"(?:Z|[+-]\d\d:\d\d)$",value), "native receipt timestamp required")
    try:
        parsed=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
        require(parsed.tzinfo is not None,"native receipt timezone required")
        return parsed.timestamp()
    except (ValueError,OverflowError): raise Discrepancy("invalid native receipt timestamp") from None


def recover_cycle(root,cycle,receipt,now=None):
    """Reconcile an ended native turn; elapsed lease time never establishes this."""
    now=time.time() if now is None else now
    require(isinstance(receipt,dict) and set(receipt)=={"cycle_id","native_thread_id","native_turn_id","native_turn_state","ended_at","observed_at","source","native_evidence"}, "unknown native recovery receipt fields")
    require(receipt["cycle_id"]==cycle and receipt["source"]=="codex_app.read_thread", "native recovery receipt identity mismatch")
    require(receipt["native_turn_state"] in ("completed","interrupted","failed"), "native turn is not confirmed ended")
    evidence=receipt["native_evidence"]
    require(isinstance(evidence,dict) and set(evidence)=={"schemaVersion","thread","turns"} and evidence["schemaVersion"]==1, "bounded native metadata response required")
    thread=evidence["thread"]
    require(isinstance(thread,dict) and set(thread)=={"id","hostId","status"} and thread["id"]==receipt["native_thread_id"]
            and isinstance(thread["hostId"],str) and IDENT.fullmatch(thread["hostId"]), "native metadata thread mismatch")
    require(isinstance(thread["status"],dict) and set(thread["status"])=={"type"}
            and isinstance(thread["status"]["type"],str) and IDENT.fullmatch(thread["status"]["type"]), "invalid native thread status")
    turns=evidence["turns"]
    require(isinstance(turns,list) and len(turns)==1 and isinstance(turns[0],dict)
            and set(turns[0])=={"id","status","startedAt","completedAt"}, "exact originating turn metadata required")
    turn=turns[0]
    require(turn["id"]==receipt["native_turn_id"] and turn["status"]==receipt["native_turn_state"], "native metadata turn mismatch")
    require(type(turn["startedAt"]) in (int,float) and type(turn["completedAt"]) in (int,float)
            and 0<=turn["startedAt"]<=turn["completedAt"]<float("inf"), "native metadata lacks end time")
    ended=receipt_time(receipt["ended_at"]);observed=receipt_time(receipt["observed_at"])
    require(abs(turn["completedAt"]-ended)<0.001,"native completedAt differs from ended-turn receipt")
    require(ended<=observed<=now+60,"native ended-turn observation timing invalid")
    with session(root) as (db,p):
        row=active_cycle(db,cycle,now,p,allow_finished=True)
        require(row["native_thread_id"] is not None and row["native_turn_id"] is not None,
                "originating native turn identity was not recorded; cannot infer safe takeover")
        require(receipt["native_thread_id"]==row["native_thread_id"] and receipt["native_turn_id"]==row["native_turn_id"],
                "receipt refers to another native turn")
        previous=db.execute("select data from controller_events where cycle=? and kind='native_turn_recovered' order by id desc limit 1",(cycle,)).fetchone()
        if previous:
            require(json.loads(previous[0])["receipt_sha256"]==digest(receipt),"controller already reconciled with a different recovery receipt")
            return {"unchanged":True,"cycle_id":cycle,"autonomy":observation(db,p)}
        claim=db.execute("select * from controller_publication_claims where cycle=? and released is null",(cycle,)).fetchone()
        last_work=max(row["updated"],claim["updated"] if claim else row["updated"])
        require(turn["startedAt"]<=row["started"]<=ended and ended>=last_work and observed>=last_work, "receipt predates controller work")
        if row["state"]!="running" and claim is None:
            raise Discrepancy("controller is already terminal without outstanding publication ownership")
        require(not [r for r in unresolved_reviews(db) if r["cycle"]==cycle or r["event"].startswith(cycle+":")],
                "cannot recover with an unreconciled review")
        with db:
            if row["state"]=="running":
                db.execute("update controller_runs set state='interrupted',ended=?,updated=?,summary=?,next_review=? where id=?",
                           (ended,now,"Ended native turn recovered; incomplete controller work retained",next_review(now,p),cycle))
            if claim is not None:
                db.execute("update controller_publication_claims set released=?,outcome='native_ended',receipt_sha256=? where cycle=?",(now,digest(receipt),cycle))
            event(db,now,cycle,"native_turn_recovered",{"receipt_sha256":digest(receipt),"native_turn_state":receipt["native_turn_state"],"source":receipt["source"],"native_receipt":receipt,"worker_controls_changed":False})
        return {"unchanged":False,"cycle_id":cycle,"autonomy":export(root,db,p) if row["state"]=="running" else observation(db,p)}


def heartbeat(root,cycle,now=None):
    now=time.time() if now is None else now
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p)
        with db: db.execute("update controller_runs set updated=? where id=?",(now,cycle))
        return export(root,db,p)


def finish(root,cycle,summary,outcome="completed",now=None):
    now=time.time() if now is None else now
    safe_text(summary,500);require(outcome in FINISH_STATES,"invalid controller outcome")
    with session(root) as (db,p):
        row=active_cycle(db,cycle,now,p,allow_finished=True)
        if row["state"]!= "running":
            require(row["state"]==outcome and row["summary"]==summary,"finished controller outcome conflicts")
            return {"unchanged":True,"autonomy":observation(db,p)}
        active_cycle(db,cycle,now,p)
        require(not [r for r in unresolved_reviews(db) if r["cycle"]==cycle or r["event"].startswith(cycle+":")], "cannot finish with an unreconciled review")
        with db:
            db.execute("begin immediate")
            if p["feedback_required"]:
                import feedback
                feedback.finish_guard(root,db,cycle,now,outcome)
            db.execute("update controller_runs set updated=?,ended=?,state=?,summary=?,next_review=? where id=?",
                       (now,now,outcome,summary,next_review(now,p),cycle))
            db.execute("insert into controller_publication_claims(cycle,acquired,updated) values (?,?,?)",(cycle,now,now))
            event(db,now,cycle,"finish",{"outcome":outcome})
        return {"unchanged":False,"autonomy":export(root,db,p)}


def record_finding(root,cycle,value,review=None,now=None):
    now=time.time() if now is None else now
    value=finding_payload(value)
    reviewed=value["status"]=="reviewed"
    if reviewed:
        require(isinstance(review,dict), "reviewed finding requires an independent receipt")
        require(review.get("accepted") is True and review.get("independent") is True,
                "independent review was not accepted")
        require(review.get("finding_sha256")==digest(value) and review.get("source_revision")==value["source_revision"]
                and review.get("evidence_sha256")==digest(value["evidence"]), "review does not bind exact finding and evidence")
        require(isinstance(review.get("reviewer"),str) and IDENT.fullmatch(review["reviewer"]),"reviewer identity missing")
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p)
        before=db.execute("select * from controller_findings where id=?",(value["id"],)).fetchone()
        if before:
            old=json.loads(before["payload"])
            if old==value:
                require(not reviewed or before["review_sha256"]==digest(review), "review receipt changed on replay")
                return {"unchanged":True,"finding_id":value["id"]}
            require({k:v for k,v in old.items() if k!="status"}=={k:v for k,v in value.items() if k!="status"},
                    "finding identity collision; new scientific content needs a new identity")
            require(value["status"] in TRANSITIONS[old["status"]], "invalid finding status transition")
        with db:
            db.execute("insert into controller_findings values (?,?,?,?,?,?) on conflict(id) do update set payload=excluded.payload,payload_sha256=excluded.payload_sha256,review_sha256=excluded.review_sha256,updated=excluded.updated",
                       (value["id"],json.dumps(value,sort_keys=True),digest(value),digest(review) if reviewed else None,now,now))
            db.execute("update controller_runs set updated=? where id=?",(now,cycle))
            event(db,now,cycle,"finding",{"id":value["id"],"status":value["status"],"sha256":digest(value)})
        export(root,db,p)
        return {"unchanged":False,"finding_id":value["id"]}


def reserve_review(root,cycle,review_event,model,now=None):
    now=time.time() if now is None else now
    require(isinstance(review_event,str) and IDENT.fullmatch(review_event) and review_event.startswith(cycle+":"), "review event must be namespaced by its controller cycle")
    require(isinstance(model,str) and IDENT.fullmatch(model), "invalid observed model")
    import campaign
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p);campaign.schema(db)
        require(not db.execute("select 1 from controller_reviews where event=?",(review_event,)).fetchone(), "review event already recorded")
        campaign.reserve_model(db,review_event,"review",model,"native_codex_heartbeat_review",interactive=True,now=now)
        # If bookkeeping is interrupted after reservation, the model ledger stays
        # unclosed and blocks further calls. No model is launched by this command.
        with db:
            db.execute("insert into controller_reviews values (?,?,?)",(review_event,cycle,now))
            db.execute("update controller_runs set updated=? where id=?",(now,cycle))
            event(db,now,cycle,"review_reserved",{"event":review_event,"model":model})
        export(root,db,p)
        return {"event":review_event,"state":"reserved","model_launched":False}


def finish_review(root,cycle,review_event,outcome,now=None):
    now=time.time() if now is None else now
    require(outcome in ("completed","failed","interrupted"),"invalid review outcome")
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p,allow_finished=True)
        link=db.execute("select * from controller_reviews where event=? and cycle=?",(review_event,cycle)).fetchone()
        row=db.execute("select * from model_invocations where event=?",(review_event,)).fetchone()
        require(row is not None and row["mechanism"]=="native_codex_heartbeat_review","review reservation changed")
        require(link is not None or review_event.startswith(cycle+":"), "review does not belong to this controller cycle")
        if row["ended"] is not None:
            require(row["state"]==outcome,"review outcome conflicts with retained receipt")
            return {"unchanged":True,"event":review_event,"state":outcome}
        require(now>=row["reserved"],"review clock moved backwards")
        with db:
            if link is None:
                db.execute("insert into controller_reviews values (?,?,?)",(review_event,cycle,row["reserved"]))
                event(db,now,cycle,"review_link_recovered",{"event":review_event,"outcome_supplied_by_controller":True})
            db.execute("update model_invocations set ended=?,state=? where event=?",(now,outcome,review_event))
            db.execute("update controller_runs set updated=? where id=? and state='running' and updated>=?",(now,cycle,now-p["lease_seconds"]))
            event(db,now,cycle,"review_finished",{"event":review_event,"outcome":outcome})
        export(root,db,p)
        return {"unchanged":False,"event":review_event,"state":outcome}


def record_publication(root,cycle,site_id,data_revision,content_sha256,version,deployment_id,url,state,receipt=None,now=None):
    now=time.time() if now is None else now
    require(site_id==SITE_ID and url==SITE_URL,"publication must target the existing private Site")
    require(isinstance(data_revision,str) and SHA.fullmatch(data_revision),"invalid publication data revision")
    require(isinstance(content_sha256,str) and SHA.fullmatch(content_sha256),"invalid publication content digest")
    require(type(version) is int and version>0,"invalid saved Site version")
    require(isinstance(deployment_id,str) and IDENT.fullmatch(deployment_id),"invalid deployment identity")
    require(state in ("pending","succeeded","failed"),"invalid deployment state")
    if state in ("succeeded","failed"):
        require(isinstance(receipt,dict) and all(receipt.get(k)==v for k,v in {
            "project_id":site_id,"data_revision":data_revision,"content_sha256":content_sha256,"version":version,"deployment_id":deployment_id,"url":url,"status":state}.items()),
            "terminal publication requires matching native deployment receipt")
    with session(root) as (db,p):
        row=active_cycle(db,cycle,now,p,allow_finished=True)
        claim=db.execute("select * from controller_publication_claims where cycle=? and released is null",(cycle,)).fetchone()
        require(now>=row["updated"] and (claim is None or now>=claim["updated"]),"publication clock moved backwards")
        previous=db.execute("select * from controller_publications where site_id=? and data_revision=? and content_sha256=? order by attempt desc limit 1",(site_id,data_revision,content_sha256)).fetchone()
        require(previous is None or now>=previous["updated"],"publication receipt clock moved backwards")
        pending=db.execute("select * from controller_publications where site_id=? and state='pending'",(site_id,)).fetchone()
        same=lambda r: r and r["version"]==version and r["deployment_id"]==deployment_id and r["url"]==url
        if pending:
            require(pending["data_revision"]==data_revision and pending["content_sha256"]==content_sha256 and same(pending), "pending publication must be reconciled before another deployment")
        if previous and previous["state"]=="succeeded":
            require(state=="succeeded" and same(previous), "data and content already published; retain prior successful deployment")
            return {"unchanged":True,"publication":dict(previous)}
        if previous and same(previous):
            require(previous["state"]=="pending" or previous["state"]==state,"terminal deployment outcome conflicts")
            if previous["state"]==state: return {"unchanged":True,"publication":dict(previous)}
            with db:
                db.execute("update controller_publications set state=?,receipt_sha256=?,updated=? where id=?",(state,digest(receipt),now,previous["id"]))
                db.execute("update controller_publication_claims set updated=? where cycle=? and released is null",(now,cycle))
                event(db,now,cycle,"publication_reconciled",{"deployment_id":deployment_id,"status":state})
            result=db.execute("select * from controller_publications where id=?",(previous["id"],)).fetchone()
        else:
            latest=db.execute("select id,state from controller_runs order by started desc,rowid desc limit 1").fetchone()
            require(latest["id"]==cycle and latest["state"]!="interrupted", "only the latest non-interrupted controller can record a new deployment")
            require(db.execute("select 1 from controller_publication_claims where cycle=? and released is null",(cycle,)).fetchone(),
                    "finish the observation and retain publication ownership before any Site mutation")
            require(previous is None or previous["state"]=="failed", "publication state must be reconciled before retry")
            attempt=db.execute("select coalesce(max(attempt),0)+1 from controller_publications where site_id=? and data_revision=?",(site_id,data_revision)).fetchone()[0]
            with db:
                cur=db.execute("insert into controller_publications(cycle,site_id,data_revision,content_sha256,attempt,version,deployment_id,url,state,receipt_sha256,created,updated) values (?,?,?,?,?,?,?,?,?,?,?,?)",
                               (cycle,site_id,data_revision,content_sha256,attempt,version,deployment_id,url,state,digest(receipt) if receipt is not None else None,now,now))
                db.execute("update controller_publication_claims set updated=? where cycle=? and released is null",(now,cycle))
                event(db,now,cycle,"publication_recorded",{"deployment_id":deployment_id,"status":state,"attempt":attempt})
            result=db.execute("select * from controller_publications where id=?",(cur.lastrowid,)).fetchone()
        # Deliberately no autonomy.json export or controller timestamp mutation.
        return {"unchanged":False,"publication":dict(result)}


def close_publication(root,cycle,outcome,data_revision=None,content_sha256=None,receipt=None,now=None):
    """Release Site ownership after exact terminal reconciliation or no mutation."""
    now=time.time() if now is None else now
    require(outcome in ("succeeded","failed","no_change","deferred"),"invalid publication closure outcome")
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p,allow_finished=True)
        claim=db.execute("select * from controller_publication_claims where cycle=?",(cycle,)).fetchone()
        require(claim is not None,"controller has no publication ownership")
        payload={"outcome":outcome,"data_revision":data_revision,"content_sha256":content_sha256,"receipt":receipt}
        if claim["released"] is not None:
            require(claim["outcome"]==outcome and claim["receipt_sha256"]==digest(payload),"publication ownership already released with another outcome")
            return {"unchanged":True,"cycle_id":cycle,"outcome":outcome}
        require(now>=claim["updated"],"publication clock moved backwards")
        require(not db.execute("select 1 from controller_publications where state='pending'").fetchone(),"pending publication must be reconciled before ownership release")
        if outcome=="deferred":
            require(data_revision is None and content_sha256 is None and isinstance(receipt,dict)
                    and set(receipt)=={"cycle_id","source","site_mutation_started","reason"}
                    and receipt["cycle_id"]==cycle and receipt["source"]=="controller_preflight"
                    and receipt["site_mutation_started"] is False,"deferred closure requires a no-mutation preflight receipt")
            safe_text(receipt["reason"],500)
            require(not db.execute("select 1 from controller_publications where cycle=?",(cycle,)).fetchone(),"deferred closure cannot discard a recorded publication attempt")
        else:
            require(isinstance(data_revision,str) and SHA.fullmatch(data_revision)
                    and isinstance(content_sha256,str) and SHA.fullmatch(content_sha256),"publication closure needs exact data and content digests")
            terminal=db.execute("select * from controller_publications where site_id=? and data_revision=? and content_sha256=? order by id desc limit 1",(SITE_ID,data_revision,content_sha256)).fetchone()
            expected="succeeded" if outcome=="no_change" else outcome
            require(terminal is not None and terminal["state"]==expected,"publication closure needs a matching terminal deployment receipt")
            require(outcome=="no_change" or terminal["cycle"]==cycle,"terminal publication belongs to another controller; use exact no_change if appropriate")
            require(receipt is None,"terminal closure uses the retained deployment receipt")
        with db:
            db.execute("update controller_publication_claims set released=?,outcome=?,receipt_sha256=? where cycle=?",(now,outcome,digest(payload),cycle))
            event(db,now,cycle,"publication_closed",payload)
        return {"unchanged":False,"cycle_id":cycle,"outcome":outcome}


def feedback_action(root,cycle,operation,event_id=None,value=None,review=None,now=None):
    import feedback
    now=time.time() if now is None else now
    with session(root) as (db,p):
        active_cycle(db,cycle,now,p)
        require(p["feedback_required"],"reviewed feedback protocol is not activated")
        with db:
            db.execute("begin immediate")
            if operation=="inbox":
                result={"events":feedback.inbox(root,db,cycle,now)}
                if read(Path(root)/"config.json").get("numerical_pipeline") == 1:
                    import numerical_work
                    result["numerical"] = numerical_work.offer_for_inbox(root, db, cycle, result["events"], now)
                    if read(Path(root)/"config.json").get("result_loop")==1:
                        from result_wake import since_review
                        result["automatic_returns"]=since_review(db)
                        import pdac
                        result["pdac"]=pdac.inbox(db,read(Path(root)/"config.json")["revision"])
            elif operation=="claim":result=feedback.claim(db,cycle,event_id,now)
            elif operation=="resolve":result=feedback.resolve(root,db,cycle,value,review,now,p)
            else:raise Discrepancy("unknown feedback operation")
            db.execute("update controller_runs set updated=? where id=?",(now,cycle))
            event(db,now,cycle,"feedback_"+operation,{k:v for k,v in result.items() if k not in ("events","payload","automatic_returns","pdac")})
        export(root,db,p)
        return result


def status(root):
    import feedback
    from result_wake import observe
    with session(root) as (db,p):
        counts={x[0]:x[1] for x in db.execute("select state,count(*) from controller_runs where trigger!='result' group by state")}
        pubs=[dict(x) for x in db.execute("select * from controller_publications order by id desc limit 10")]
        return {"autonomy":observation(db,p),"controller_accounting":{"recorded_native_turns":sum(counts.values()),"by_outcome":counts,"hard_runtime_limit_enforced":False},
                "result_wakes":observe(db),"feedback_required":p["feedback_required"],"feedback":feedback.status(db),"unresolved_reviews":unresolved_reviews(db),"publications":pubs,"publication_claims":[dict(x) for x in db.execute("select * from controller_publication_claims where released is null")],"active_cycles":[dict(x) for x in db.execute("select id,started,updated,state,native_thread_id,native_turn_id from controller_runs where state='running'")],**job_summary(db)}


def configure(root,automation_id,cadence_seconds,now=None):
    now=time.time() if now is None else now
    require(isinstance(automation_id,str) and IDENT.fullmatch(automation_id), "invalid automation identity")
    require(type(cadence_seconds) is int and 900<=cadence_seconds<=86400,"invalid controller cadence")
    with session(root) as (db,p):
        config=read(Path(root)/"config.json")
        revised=dict(config)
        revised["autonomy_policy"]=dict(config.get("autonomy_policy",{}),automation_id=automation_id,cadence_seconds=cadence_seconds)
        if revised==config:return {"unchanged":True,"autonomy":observation(db,p)}
        atomic(Path(root)/"config.json",revised)
        p=policy(root)
        with db:event(db,now,None,"configured",{"automation_id":automation_id,"cadence_seconds":cadence_seconds})
        return {"unchanged":False,"autonomy":export(root,db,p)}


def bounded_json(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=1_000_000,"invalid bounded JSON input")
    return read(path)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--runtime",type=Path,default=runner.DEFAULT_ROOT)
    sub=p.add_subparsers(dest="command",required=True)
    b=sub.add_parser("begin");b.add_argument("--trigger",choices=("scheduled","commissioning"),default="scheduled");b.add_argument("--native-thread-id");b.add_argument("--native-turn-id")
    h=sub.add_parser("heartbeat");h.add_argument("--cycle",required=True)
    r=sub.add_parser("recover-cycle");r.add_argument("--cycle",required=True);r.add_argument("--receipt",type=Path,required=True)
    f=sub.add_parser("finish");f.add_argument("--cycle",required=True);f.add_argument("--summary",required=True);f.add_argument("--outcome",choices=sorted(FINISH_STATES),default="completed")
    sub.add_parser("status")
    q=sub.add_parser("feedback-inbox");q.add_argument("--cycle",required=True)
    q=sub.add_parser("pdac-decision");q.add_argument("--cycle",required=True);q.add_argument("--receipt",required=True)
    q.add_argument("--goal",choices=("vote-order","pair-identity","hold"),required=True);q.add_argument("--summary",required=True)
    q=sub.add_parser("claim-feedback");q.add_argument("--cycle",required=True);q.add_argument("--event",required=True)
    q=sub.add_parser("resolve-feedback");q.add_argument("--cycle",required=True);q.add_argument("--decision",type=Path,required=True);q.add_argument("--review",type=Path)
    c=sub.add_parser("configure");c.add_argument("--automation-id",required=True);c.add_argument("--cadence-seconds",type=int,required=True)
    n=sub.add_parser("record-finding");n.add_argument("--cycle",required=True);n.add_argument("--finding",type=Path,required=True);n.add_argument("--review",type=Path)
    q=sub.add_parser("reserve-review");q.add_argument("--cycle",required=True);q.add_argument("--event",required=True);q.add_argument("--model",required=True)
    q=sub.add_parser("finish-review");q.add_argument("--cycle",required=True);q.add_argument("--event",required=True);q.add_argument("--outcome",choices=("completed","failed","interrupted"),required=True)
    q=sub.add_parser("close-publication");q.add_argument("--cycle",required=True);q.add_argument("--outcome",choices=("succeeded","failed","no_change","deferred"),required=True);q.add_argument("--data-revision");q.add_argument("--content-sha256");q.add_argument("--receipt",type=Path)
    v=sub.add_parser("record-publication");v.add_argument("--cycle",required=True);v.add_argument("--site-id",required=True);v.add_argument("--data-revision",required=True);v.add_argument("--content-sha256",required=True);v.add_argument("--version",type=int,required=True);v.add_argument("--deployment-id",required=True);v.add_argument("--url",required=True);v.add_argument("--status",choices=("pending","succeeded","failed"),required=True);v.add_argument("--receipt",type=Path)
    a=p.parse_args()
    if a.command=="begin":result=begin(a.runtime,a.trigger,native_thread_id=a.native_thread_id,native_turn_id=a.native_turn_id)
    elif a.command=="heartbeat":result=heartbeat(a.runtime,a.cycle)
    elif a.command=="recover-cycle":result=recover_cycle(a.runtime,a.cycle,bounded_json(a.receipt))
    elif a.command=="finish":result=finish(a.runtime,a.cycle,a.summary,a.outcome)
    elif a.command=="status":result=status(a.runtime)
    elif a.command=="feedback-inbox":result=feedback_action(a.runtime,a.cycle,"inbox")
    elif a.command=="pdac-decision":
        import pdac
        result=pdac.decide(a.runtime,a.cycle,a.receipt,a.goal,a.summary)
    elif a.command=="claim-feedback":result=feedback_action(a.runtime,a.cycle,"claim",event_id=a.event)
    elif a.command=="resolve-feedback":result=feedback_action(a.runtime,a.cycle,"resolve",value=bounded_json(a.decision),review=bounded_json(a.review) if a.review else None)
    elif a.command=="configure":result=configure(a.runtime,a.automation_id,a.cadence_seconds)
    elif a.command=="record-finding":result=record_finding(a.runtime,a.cycle,bounded_json(a.finding),bounded_json(a.review) if a.review else None)
    elif a.command=="reserve-review":result=reserve_review(a.runtime,a.cycle,a.event,a.model)
    elif a.command=="finish-review":result=finish_review(a.runtime,a.cycle,a.event,a.outcome)
    elif a.command=="close-publication":result=close_publication(a.runtime,a.cycle,a.outcome,a.data_revision,a.content_sha256,bounded_json(a.receipt) if a.receipt else None)
    else:result=record_publication(a.runtime,a.cycle,a.site_id,a.data_revision,a.content_sha256,a.version,a.deployment_id,a.url,a.status,bounded_json(a.receipt) if a.receipt else None)
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=="__main__":
    try: main()
    except Discrepancy as exc:
        print(json.dumps({"error":str(exc),"action":"reconcile recorded state; no research or publication launched"}));raise SystemExit(2)
