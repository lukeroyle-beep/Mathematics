"""Deterministic, bounded assignment qualification. No shell or model execution."""
from pathlib import Path
import json
import time
from common import atomic, digest, read, require, unseal

TEMPLATE = "coprime-increment-v1"
DOMAIN = (1609, 1801, 6)
LIMITS = {"seconds": 1800, "checkpoint_seconds": 60, "workers": 1}
MODEL_LIMITS = {"controller": "native_codex_heartbeat", "controller_cadence_seconds": 43200,
                "active_controllers": 1, "active_reviews": 1, "review_seconds": 1200,
                "native_turn_hard_timeout_enforced": False,
                "weekly_account_reserve_percent": 0, "paid_fallback": False}


def schema(db):
    db.executescript("""
    create table if not exists campaign_assignments(
      fingerprint text primary key, job text unique not null references jobs(id),
      template text not null, input integer not null, assessed integer not null default 0);
    create table if not exists campaign_dispositions(
      job text primary key references jobs(id), disposition text not null,
      recorded real not null, evidence text not null);
    create table if not exists campaign_state(key text primary key,value text not null);
    create table if not exists reasoning_requests(
      event text primary key, created real not null, question text not null,
      state text not null, evidence text not null);
    create table if not exists model_invocations(
      event text primary key, role text not null, reserved real not null,
      ended real, state text not null, model text not null, mechanism text not null);
    create table if not exists coordination(
      id integer primary key, started real not null, ended real,
      charged_seconds real not null, outcome text not null);
    """)


def values(db):
    return dict(db.execute("select key,value from campaign_state"))


def put(db, key, value):
    db.execute("insert or replace into campaign_state values (?,?)", (key, str(value)))


def scientific_key(a):
    return digest({"method": TEMPLATE, "a": a, "depth": 5})


def seed_known_signatures(db):
    # Exact ONE_STEP corpus, independently retained in PR31: a1231,1579,
    # 1585/1591,1597. Class-miss signatures are already known in paired rows.
    for actual,coprime,obstruction,depth in ((True,True,"root_outside",5),
        (True,True,"wrong_increment",2),(True,True,"root_outside",2),
        (True,True,"root_outside",3),(False,True,"class_miss",None),
        (False,False,"class_miss",None)):
        signature=digest(dict(actual=actual,coprime=coprime,obstruction=obstruction,first_failed_depth=depth))
        put(db,"signature:"+signature,1)


def make_spec(a, config):
    return {"id": "increment-" + str(a), "type": "increment", "template": TEMPLATE,
            "obligation": "O1/O2", "parameters": {"values": [a]},
            "hypothesis": "H: every actual coprime position has j5 != k; finite falsification only",
            "domain": "a=31+6u; L=(3^a+4)/7; actual 3<=s<L, s=3 mod6; same-position 225*S divisor",
            "decision": "actual j5=k: stop for reasoning, unresolved; discrepancy: pause; otherwise assess novelty, never infer H",
            "method": "sparse F and direct ternary lifting; seven children at each of four lifts",
            "verifier": "decimal block concatenation and incremental ternary powers; exhaustive j in [0,2401)",
            "limits": dict(LIMITS), "reservation_seconds": 1800,
            "provenance": {"revision": config["revision"], "source_manifest": digest(config["source_hashes"]),
                           "environment": digest(config["environment"]), "template": TEMPLATE},
            "scientific_key": scientific_key(a)}


def validate_generated(spec):
    require(isinstance(spec, dict) and isinstance(spec.get("provenance"), dict), "invalid generated specification")
    p = spec.get("parameters")
    require(isinstance(p, dict) and set(p) == {"values"} and isinstance(p["values"], list)
            and len(p["values"]) == 1, "increment requires exactly one exponent")
    a = p["values"][0]
    require(type(a) is int and DOMAIN[0] <= a <= DOMAIN[1] and (a-31) % 6 == 0, "increment domain")
    prov = spec["provenance"]
    require(set(prov) == {"revision", "source_manifest", "environment", "template"}, "generated provenance fields")
    require(all(isinstance(prov[k], str) and len(prov[k]) == n
                and all(c in "0123456789abcdef" for c in prov[k])
                for k,n in (("revision",40),("source_manifest",64),("environment",64))), "invalid provenance digest")
    expected = make_spec(a, {"revision": prov["revision"], "source_hashes": {}, "environment": {}})
    expected["provenance"] = prov
    require(prov["template"] == TEMPLATE and spec == expected, "unreviewed template fields or commands")
    return spec


def request(db, reason, evidence):
    # Evidence is finite scientific state, not wake time, health values or status mtime.
    manifest={"template":TEMPLATE,"reason":reason,"assessment":evidence,
              "hypothesis":"H: actual coprime positions have j5 != k; never used for pruning",
              "obligations":["O1","O2"],
              "question":"Does the finite evidence justify a distinct carry-deadline argument or a new reviewed template?",
              "permitted_response":"Propose a proof/method in isolated source; tests and independent review before activation. Do not repeat an unchanged scan.",
              "results":[dict(r) for r in db.execute("select j.id,j.state,j.spec_hash,j.result_hash,v.result_hash as verifier_hash from jobs j join campaign_assignments a on a.job=j.id left join jobs v on v.dependency=j.id order by a.input")]}
    key = digest(manifest)
    db.execute("insert or ignore into reasoning_requests values (?,?,?,? ,?)",
               (key, time.time(), reason, "awaiting_native_controller", json.dumps(manifest,sort_keys=True)))
    return key


def assess(root, db):
    """Consume each verified pair exactly once; failed/incomplete work is never evidence."""
    state = values(db)
    if state.get("retired"):
        return
    for item in db.execute("select a.*,j.state from campaign_assignments a join jobs j on j.id=a.job where assessed=0 and not exists (select 1 from campaign_dispositions d where d.job=a.job) order by input").fetchall():
        if item["state"] in ("failed", "blocked"):
            put(db, "retired", "failed assignment requires reviewed remediation")
            break
        if item["state"] != "verified":
            continue
        check = db.execute("select state,result_hash from jobs where dependency=?", (item["job"],)).fetchone()
        require(check and check["state"] == "verified", "verification dependency absent")
        cert = read(Path(root) / "results" / (item["job"] + ".json"))
        producer = db.execute("select result_hash from jobs where id=?", (item["job"],)).fetchone()[0]
        require(digest(cert) == producer, "assessed certificate drift")
        receipt = read(Path(root) / "results" / (item["job"] + "-verify.json"))
        require(digest(receipt) == check["result_hash"] and unseal(receipt)["certificate_sha256"] == cert["sha256"], "assessed receipt drift")
        row = unseal(cert)["rows"][0]
        if row["actual"] and row["root5"] == row["k"]:
            put(db, "retired", "actual depth-five agreement: unresolved candidate; review H and carry deadline")
        signature = digest({k: row[k] for k in ("actual", "coprime", "obstruction", "first_failed_depth")})
        seen = "signature:" + signature
        plateau = int(values(db).get("plateau", "0")) + 1 if seen in values(db) else 0
        put(db, seen, 1)
        put(db, "plateau", plateau)
        db.execute("update campaign_assignments set assessed=1 where fingerprint=?", (item["fingerprint"],))
        if plateau >= 12:
            put(db, "retired", "twelve verified batches without a new obstruction signature; no further scan justified")
        if values(db).get("retired"):
            break


def replenish(root, db, config):
    """Called only inside the existing dispatcher lock and its compute reservation."""
    if not config.get("campaign_enabled", False):
        return []
    db.execute("begin immediate")
    try:
        assess(root, db)
        state = values(db)
        if state.get("retired"):
            db.execute("update jobs set state='blocked',error=? where spec_id in (select job from campaign_assignments) and state='queued'", (state["retired"],))
            request(db, state["retired"], [(r[0],r[1]) for r in db.execute("select job,assessed from campaign_assignments order by input")])
            db.commit()
            return []
        count = db.execute("select count(*) from jobs where role='compute' and state in ('queued','incomplete','completed-unverified')").fetchone()[0]
        if count >= 2:
            db.commit()
            return []
        # A reviewed retirement can finish only its untouched tail. This does
        # not expand the domain, replenish after a skipped gap or reset novelty.
        if config.get("campaign_generation_enabled", True) is False:
            if count == 0:
                put(db, "retired", "reviewed remaining tail finished; distinct reasoning required")
                request(db, values(db)["retired"], [(r[0],r[1]) for r in db.execute("select job,assessed from campaign_assignments order by input")])
            db.commit()
            return []
        generated = []
        for a in range(* (DOMAIN[0], DOMAIN[1]+1, DOMAIN[2])):
            if count >= 6:
                break
            key = scientific_key(a)
            if db.execute("select 1 from campaign_assignments where fingerprint=?", (key,)).fetchone():
                continue
            spec = validate_generated(make_spec(a, config))
            path = Path(root) / "specs" / (spec["id"] + ".json")
            if path.exists():
                require(read(path) == spec, "orphan specification drift")
            else:
                atomic(path, spec)  # crash before commit: identical orphan is reusable
            for role in ("compute", "verify"):
                ident = spec["id"] + ("-verify" if role == "verify" else "")
                db.execute("insert into jobs(id,spec_id,spec_hash,role,dependency,state) values (?,?,?,?,?,'queued')",
                           (ident,spec["id"],digest(spec),role,spec["id"] if role == "verify" else None))
            db.execute("insert into campaign_assignments(fingerprint,job,template,input) values (?,?,?,?)", (key,spec["id"],TEMPLATE,a))
            generated.append(spec["id"])
            count += 1
        if count == 0:
            put(db, "retired", "reviewed parameter domain exhausted; finite negatives do not justify extension")
            request(db, values(db)["retired"], [(r[0],r[1]) for r in db.execute("select job,assessed from campaign_assignments order by input")])
        db.commit()
        return generated
    except BaseException:
        db.rollback()
        raise


def reserve_model(db, event, role, model, mechanism, *, interactive=False, now=None):
    """Account for one delegated review/design before the native app launches it.

    Twice-daily standing supervision replaces the former four-call weekly cap.
    Controller turns are recorded separately by supervisor.py. This function
    records delegation only; it never launches a CLI or a paid model fallback.
    """
    now = time.time() if now is None else now
    require(role in ("design", "implementation", "review"), "unknown model role")
    db.execute("begin immediate")
    try:
        require(not db.execute("select 1 from model_invocations where event=?", (event,)).fetchone(), "model event already reserved")
        require(not db.execute("select 1 from model_invocations where ended is null").fetchone(), "active or unreconciled model invocation")
        owner = event.rsplit(":",1)[0]
        if mechanism == "codex_verified_return" and owner.endswith(":alternative"):
            owner = owner.removesuffix(":alternative")
            veto = db.execute("select detail from result_wakes where cycle=? and state='running'",(owner,)).fetchone()
            require(veto and json.loads(veto[0]).get("declined"), "missing recorded scientific rejection")
        automated = (mechanism == "codex_verified_return" and role in ("review","design")
                     and event.endswith(":"+role) and db.execute(
                         "select 1 from controller_runs where id=? and trigger='result' and state='running'",
                         (owner,)).fetchone())
        require(interactive or mechanism == "native_codex_heartbeat_review" or automated, "unsupported model launch mechanism")
        db.execute("insert into model_invocations values (?,?,?,?,?,?,?)", (event,role,now,None,"reserved",model,mechanism))
        db.commit()
    except BaseException:
        db.rollback()
        raise


def summary(db, root=None):
    schema(db)
    verified=[]
    if root is not None:
        for item in db.execute("select j.id,j.result_hash,v.result_hash as verifier_hash from campaign_assignments a join jobs j on j.id=a.job join jobs v on v.dependency=j.id where j.state='verified' and v.state='verified' order by a.input"):
            cert=read(Path(root)/"results"/(item["id"]+".json"))
            receipt=read(Path(root)/"results"/(item["id"]+"-verify.json"))
            require(digest(cert)==item["result_hash"] and digest(receipt)==item["verifier_hash"],"status result integrity")
            require(unseal(receipt)["certificate_sha256"]==cert["sha256"],"status verifier linkage")
            row=unseal(cert)["rows"][0]
            verified.append({"job":item["id"],**{k:row[k] for k in ("a","actual","coprime","obstruction","first_failed_depth","outcome")}})
    autonomy = read(Path(root)/"autonomy.json") if root is not None and (Path(root)/"autonomy.json").is_file() else None
    controller_state = autonomy.get("state", "unknown") if isinstance(autonomy, dict) else "not_observed"
    model_limits = dict(MODEL_LIMITS)
    if isinstance(autonomy, dict):
        model_limits["controller_cadence_seconds"] = autonomy.get("cadence_seconds", 43200)
    return {"template": TEMPLATE, "state": values(db),
            "verified_results": verified,
            "reasoning": "native Codex controller: " + controller_state,
            "model_limits": model_limits,
            "model_invocations": [dict(r) for r in db.execute("select * from model_invocations order by reserved")],
            "requests": [dict(r) for r in db.execute("select * from reasoning_requests order by created")],
            "proof_obligations": ["O1", "O2"], "whole_length_endpoint": 1000002000000,
            "scientific_scope": "finite falsification of H, not the universal carry deadline or full conjecture"}
