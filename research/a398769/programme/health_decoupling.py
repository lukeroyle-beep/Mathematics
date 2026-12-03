"""One reviewed cutover for the recorded unrelated-service retirement.

No new attempt allowance: 1687 stays blocked. Only untouched 1693/1699 move.
All callers must hold the dispatcher and peer locks and retain a full backup.
"""
import ast
import json
from pathlib import Path
import time

from common import atomic, digest, file_hash, read, require, unseal
import campaign

PREDECESSOR = "51180ccc02392af3ea6bce010d17e7cd631fb4bd"
MANIFEST = "bb177b9f4f1d39ba43947ff66273b01221e6c3a853216acbcc27aca060f567c0"
RETIREMENT = "failed assignment requires reviewed remediation"
CHECKPOINT = "0d8985b4ab6d766168a6c50996b3c7af974aed4a8c03513185ac2fa1bb57f226"
ALLOWED = {"monitor.py", "runner.py", "campaign.py", "activate.py",
           "health_decoupling.py", "test_health_decoupling.py", "maintenance.py"}


def source_check(old, source):
    require(old["revision"] == PREDECESSOR and digest(old["source_hashes"]) == MANIFEST,
            "unrecognised health retirement predecessor")
    previous = Path(old["source"])
    actual = {p.name: file_hash(p) for p in previous.iterdir() if p.is_file()}
    require(actual == old["source_hashes"], "health predecessor snapshot changed")
    current = {p.name: file_hash(p) for p in Path(source).iterdir()
               if p.is_file() and (p.suffix in (".py", ".md", ".json") or p.name == "Snakefile")}
    changed = {n for n in set(actual) | set(current) if actual.get(n) != current.get(n)}
    require(all(n in ALLOWED or n.endswith(".md") for n in changed),
            "health cutover changed arithmetic or workflow source")
    protected = {"TEMPLATE", "DOMAIN", "LIMITS", "make_spec", "validate_generated", "scientific_key"}
    def nodes(path):
        found = {}
        for node in ast.parse(path.read_text()).body:
            names = ([node.name] if isinstance(node, ast.FunctionDef) else
                     [t.id for t in node.targets if isinstance(t, ast.Name)] if isinstance(node, ast.Assign) else [])
            for name in set(names) & protected:
                require(name not in found, "duplicate scientific definition")
                found[name] = ast.dump(node, include_attributes=False)
        require(set(found) == protected, "missing scientific definition")
        return found
    require(nodes(previous / "campaign.py") == nodes(Path(source) / "campaign.py"),
            "health cutover changed scientific specifications")


def plan(root, db, old):
    root = Path(root)
    require(campaign.values(db).get("retired") == RETIREMENT and
            campaign.values(db).get("plateau") == "10", "retirement or novelty state changed")
    require(not db.execute("select 1 from campaign_dispositions").fetchone(), "retirement already disposed")
    require(not db.execute("select 1 from jobs where state in ('queued','running','incomplete','completed-unverified','failed')").fetchone(),
            "unfinished or failed work cannot undergo health retirement")
    require(not db.execute("select 1 from attempts where ended is null").fetchone() and
            not db.execute("select 1 from coordination where ended is null").fetchone(), "unfinished accounting")
    blocked = [r[0] for r in db.execute("select id from jobs where role='compute' and state='blocked' order by id")]
    require(blocked == ["increment-1687", "increment-1693", "increment-1699"], "unexpected blocked assignments")
    pairs = []
    for a in (1687, 1693, 1699):
        ident = "increment-" + str(a)
        spec = read(root / "specs" / (ident + ".json"))
        require(spec == campaign.make_spec(a, old), "retired specification changed")
        assignment = db.execute("select * from campaign_assignments where job=?", (ident,)).fetchone()
        require(assignment is not None and dict(assignment) == {
            "fingerprint": campaign.scientific_key(a), "job": ident, "template": campaign.TEMPLATE,
            "input": a, "assessed": 0}, "retired scientific assignment changed")
        rows = [dict(r) for r in db.execute("select * from jobs where spec_id=? order by role", (ident,))]
        require(len(rows) == 2, "retired pair missing")
        for row, role in zip(rows, ("compute", "verify")):
            require(row["id"] == ident + ("-verify" if role == "verify" else "") and row["role"] == role and
                    row["dependency"] == (ident if role == "verify" else None) and row["state"] == "blocked" and
                    row["spec_hash"] == digest(spec) and row["result_hash"] is None and row["transient_retries"] == 0 and
                    row["attempts"] == (3 if a == 1687 and role == "compute" else 0), "retired job history changed")
            require(not (root / "results" / (row["id"] + ".json")).exists(), "retired result exists")
            if a != 1687 or role == "verify":
                require(not (root / "checkpoints" / (row["id"] + ".json")).exists() and
                        not db.execute("select 1 from attempts where job=?", (row["id"],)).fetchone(), "untouched job has execution evidence")
        require(rows[0]["error"] == ("three chunks exhausted; reasoning/recovery review required" if a == 1687 else RETIREMENT),
                "retired error changed")
        pairs.append({"id": ident, "input": a, "before": spec, "jobs": rows})
    attempts = [dict(r) for r in db.execute("select * from attempts where job='increment-1687' order by id")]
    require([r["id"] for r in attempts] == [23, 24, 25] and all(
        r["ended"] is not None and r["ended"] >= r["started"] and r["charged_seconds"] > 0 and
        r["outcome"] == "closed" for r in attempts), "three closed attempts not retained")
    cp = read(root / "checkpoints/increment-1687.json")
    payload = unseal(cp)
    require(cp["sha256"] == CHECKPOINT and payload["rows"] == [] and payload["complete"] is False and
            payload["spec"] == digest(pairs[0]["before"]), "retired checkpoint changed")
    return {"predecessor": old["revision"], "retirement": RETIREMENT, "plateau": 10,
            "abandoned": pairs[0], "tail": pairs[1:], "attempts": attempts, "checkpoint": cp}


def apply(root, db, decision, config, review_hash):
    """Preserve attempted bytes/counters and append a reviewed non-result disposition."""
    root = Path(root)
    require(config.get("campaign_generation_enabled") is False, "tail-only generation policy missing")
    with db:
        for item in decision["tail"]:
            path = root / "specs" / (item["id"] + ".json")
            require(read(path) == item["before"], "untouched spec changed during cutover")
            replacement = campaign.make_spec(item["input"], config)
            atomic(path, replacement)
            count = db.execute("update jobs set spec_hash=?,state='queued',error=null where spec_id=? and spec_hash=? and state='blocked' and attempts=0 and transient_retries=0 and result_hash is null",
                               (digest(replacement), item["id"], digest(item["before"]))).rowcount
            require(count == 2, "untouched pair changed during cutover")
        db.execute("insert into campaign_dispositions values (?,?,?,?)", (
            "increment-1687", "abandoned_uncomputed_after_three_chunks", time.time(),
            json.dumps({"plan_sha256": digest(decision), "review_sha256": review_hash,
                        "spec_sha256": digest(decision["abandoned"]["before"]),
                        "attempts": decision["attempts"], "checkpoint_sha256": decision["checkpoint"]["sha256"],
                        "scientific_result": False}, sort_keys=True)))
        count = db.execute("delete from campaign_state where key='retired' and value=?", (RETIREMENT,)).rowcount
        require(count == 1 and campaign.values(db).get("plateau") == "10", "retirement changed during cutover")
