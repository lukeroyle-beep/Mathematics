#!/usr/bin/env python3
"""Explicit operator setup; not called by launchd. Never overwrites a runtime."""
import argparse
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys

from common import atomic, digest, file_hash, read, require, validate
from monitor import LIMITS, service_fingerprints
from runner import PYTHON, DEFAULT_ROOT, THREAD_ENV, connect, environment, schema, set_control

LABEL = "uk.lukeroyle.a398769.programme"
SOURCE = Path(__file__).resolve().parent


def install(root):
    root = Path(root).resolve()
    require(not root.exists(), "runtime exists; no overwrite or automatic upgrade")
    require(sys.executable == PYTHON, "reuse the validated Phase1 Python")
    repo = SOURCE.parents[2]
    git = lambda *args: subprocess.check_output(["/usr/bin/git", "-C", str(repo), *args], text=True).strip()
    require(not git("status", "--porcelain"), "commit validated source before snapshot installation")
    revision = git("rev-parse", "HEAD")
    specs = read(SOURCE / "specs.json")
    require(len(specs) == 6 and len({s["id"] for s in specs}) == 6, "expected reviewed finite seed queue")
    for spec in specs:
        validate(spec)
    env = environment()
    require(env["architecture"] == "arm64" and env["python"].startswith("3.13.15 "), "wrong validated platform")
    packages = dict(env["packages"])
    require(all(packages[k] == v for k, v in {"snakemake": "9.27.2", "sympy": "1.14.0", "pytest": "9.2.0"}.items()), "validated package mismatch")
    os.umask(0o077)
    root.mkdir(parents=True)
    snapshot = root / "snapshots" / revision
    snapshot.mkdir(parents=True)
    for path in SOURCE.iterdir():
        if path.is_file() and (path.suffix in (".py", ".json", ".md") or path.name == "Snakefile"):
            target = snapshot / path.name
            shutil.copyfile(path, target)
            target.chmod(0o444)
    hashes = {p.name: file_hash(p) for p in snapshot.iterdir()}
    snapshot.chmod(0o555)
    for name in ("specs", "results", "checkpoints", "logs", "workflow", "quarantine"):
        (root / name).mkdir()
    atomic(root / "config.json", {"revision": revision, "source": str(snapshot), "source_hashes": hashes,
                                  "python": PYTHON, "environment": env, "limits": LIMITS,
                                  "service_fingerprints": service_fingerprints()})
    db = connect(root)
    schema(db)
    with db:
        for spec in specs:
            atomic(root / "specs" / (spec["id"] + ".json"), spec)
            for role in ("compute", "verify"):
                ident = spec["id"] + ("-verify" if role == "verify" else "")
                db.execute("insert into jobs(id,spec_id,spec_hash,role,dependency,state) values (?,?,?,?,?,'queued')",
                           (ident, spec["id"], digest(spec), role, spec["id"] if role == "verify" else None))
        # Conservatively cover all short pre-activation acceptance computations
        # in the same rolling allowance, including verifier/test processes.
        import time
        now = time.time()
        db.execute("insert into attempts(job,started,ended,charged_seconds,outcome) values (?,?,?,?,?)",
                   (specs[0]["id"], now - 600, now, 600, "commissioning-conservative-reserve"))
    set_control(db, paused=1, stop=0, reason="installed paused pending acceptance and publication")
    # Stable local convenience script, fixed to this immutable revision.
    ctl = root / "control"
    ctl.write_text("#!/bin/sh\nexec '" + PYTHON + "' -B '" + str(snapshot / "runner.py") + "' --runtime '" + str(root) + "' \"$@\"\n")
    ctl.chmod(0o700)
    plist = {"Label": LABEL, "ProgramArguments": [PYTHON, "-B", str(snapshot / "runner.py"), "--runtime", str(root), "dispatch"],
             "WorkingDirectory": str(root), "StartInterval": 900, "RunAtLoad": True,
             "ThrottleInterval": 900, "ProcessType": "Background", "Nice": 10, "LowPriorityIO": True,
             "EnvironmentVariables": dict(THREAD_ENV, PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1"),
             "StandardOutPath": str(root / "launchd.stdout.log"), "StandardErrorPath": str(root / "launchd.stderr.log"), "Umask": 63}
    with (root / (LABEL + ".plist")).open("wb") as stream:
        plistlib.dump(plist, stream)
    subprocess.run(["/usr/bin/plutil", "-lint", str(root / (LABEL + ".plist"))], check=True)
    print(str(ctl))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    install(args.runtime)
