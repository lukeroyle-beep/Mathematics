"""Short-lived, schema-only Codex calls. No generated code, shell access or API credential."""
from pathlib import Path
import json
import os
import re
import selectors
import signal
import subprocess
import tempfile
import time

from common import digest, encoded, require
from model_route import probe, visible_id

CLI = Path.home() / ".local/bin/codex"
CALL_SECONDS = 270
MAX_REPLY = 256_000


def obj(**fields):
    return dict(type="object", additionalProperties=False, properties=fields, required=list(fields))


STRING = {"type": "string"}
CHECK = obj(accepted={"type": "boolean"}, decision_sha256=STRING, verdict=STRING)


def available(status):
    ids=status.get("visible_model_ids")
    windows=status.get("weekly_observations")
    require(status.get("chatgpt_login") is True and status.get("telemetry") == "read_complete" and
            not status.get("status_timeout") and not status.get("error") and status.get("catalog_complete") is True and
            type(ids) is list and ids and all(visible_id(x) for x in ids)
            and type(windows) is list and windows and all(type(w) is dict and type(w.get("remaining_percent")) is int
            and 0<w["remaining_percent"]<=100 for w in windows)
            and status.get("ordinary_usage") is True, "ChatGPT subscription unavailable or usage exhausted")
    return ids[0]


def args(scratch, model):
    require(visible_id(model), "invalid catalog model")
    return [str(CLI), "exec", "--ephemeral", "--json", "--sandbox", "read-only",
            "--ignore-user-config", "--skip-git-repo-check", "--model", model,
            "-c", 'forced_login_method="chatgpt"', "-c", 'model_provider="openai"',
            "-c", "features.shell_tool=false", "-c", "features.apps=false",
            "-c", "features.multi_agent=false", "-c", "features.memories=false",
            "-c", 'web_search="disabled"', "-c", "analytics.enabled=false",
            "-c", "sqlite_home="+json.dumps(str(scratch)), "-c", "log_dir="+json.dumps(str(scratch)),
            "--output-schema", str(scratch / "reply.json"), "-"]


def decode(raw):
    """Never use a model assertion of success in lieu of the process event stream."""
    events = [json.loads(line) for line in raw.splitlines() if line.strip()]
    kinds = [e.get("type") for e in events]
    require(kinds[:2] == ["thread.started", "turn.started"] and kinds[-1:] == ["turn.completed"] and
            all(k in ("item.started","item.completed") for k in kinds[2:-1]), "incomplete or failed Codex stream")
    session = events[0].get("thread_id")
    require(isinstance(session, str) and re.fullmatch(r"[A-Za-z0-9_-]{8,100}", session), "missing Codex session")
    messages = []
    for e in events[2:-1]:
        item = e["item"]
        require(item["type"] in ("reasoning", "agent_message"), "unexpected Codex tool activity")
        if e["type"] == "item.completed" and item["type"] == "agent_message":
            messages.append(item["text"])
    usage = events[-1]["usage"]
    require(len(messages) == 1 and all(type(usage.get(k)) is int and usage[k] > 0
            for k in ("input_tokens", "output_tokens")), "incomplete Codex response")
    reply = json.loads(messages[0])
    require(type(reply) is dict, "Codex reply must be an object")
    return dict(session=session, input_tokens=usage["input_tokens"], output_tokens=usage["output_tokens"],
                reply=reply, response_sha256=digest(reply))


def close_group(proc):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        proc.poll()
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            proc.wait(timeout=3)
            return
        deadline=time.monotonic()+3
        while time.monotonic()<deadline:
            proc.poll()
            try:
                os.killpg(proc.pid,0)
            except ProcessLookupError:
                return
            time.sleep(.05)
    raise RuntimeError("Codex process group cleanup unconfirmed")


def invoke(prompt, schema, model, guard, inherited=()):
    """Use only local ChatGPT sign-in. Never receive executable model output."""
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "TMPDIR", "LANG") if k in os.environ}
    env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
    require(len(prompt.encode()) <= 32_000, "oversized research prompt")
    started=time.time()
    end=time.monotonic()+CALL_SECONDS
    with tempfile.TemporaryDirectory(prefix="a398769-return-") as folder:
        scratch=Path(folder)
        (scratch/"reply.json").write_bytes(encoded(schema))
        with (scratch/"input").open("w+b") as stream:
            stream.write(prompt.encode()); stream.seek(0)
            guard(None)
            proc=subprocess.Popen(args(scratch, model), cwd=scratch, env=env, stdin=stream,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True,
                                  pass_fds=tuple(inherited))
            raw=bytearray()
            try:
                with selectors.DefaultSelector() as poll:
                    poll.register(proc.stdout, selectors.EVENT_READ)
                    while True:
                        require(time.monotonic()<end,"Codex deadline")
                        guard(proc.pid)
                        if not poll.select(.5):
                            continue
                        chunk=os.read(proc.stdout.fileno(),16384)
                        if not chunk:
                            break
                        raw.extend(chunk)
                        require(len(raw)<=MAX_REPLY, "Codex response limit")
                require(proc.wait(timeout=5)==0, "Codex process failed")
            finally:
                close_group(proc)
                proc.stdout.close()
        finished=time.time()
        reply=decode(raw)
        return dict(reply, started=started, ended=finished, exited=True, pid=proc.pid, exit_code=proc.returncode,
                    provider="chatgpt",
                    model=model, prompt_sha256=digest(prompt), schema_sha256=digest(schema))
