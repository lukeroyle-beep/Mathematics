"""Read-only macOS health observations. Fail closed on missing measurements."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from common import file_hash

LIMITS = {"rss_bytes": 4_000_000_000, "free_bytes": 30_000_000_000,
          "output_bytes": 2_000_000_000, "worker_seconds_24h": 8 * 3600,
          "chunk_seconds": 1800, "workers": 1, "poll_seconds": 2,
          "service_poll_seconds": 60, "available_percent_min": 35,
          "collector_max_age_seconds": 180}
COLLECTOR = Path.home() / "Library/Application Support/HomeGreenhouseCollector/collector.log"
VBOX = "/Applications/VirtualBox.app/Contents/MacOS/VBoxManage"


class HealthObservationError(RuntimeError):
    """A bounded health sample failed; it never constitutes a healthy reading."""


class OwnershipObservationError(RuntimeError):
    """Research process ownership is inconsistent and requires inspection."""


def observe_health(label, probe, *args):
    """Classify failures only within an explicitly designated health probe."""
    try:
        return probe(*args)
    except OwnershipObservationError:
        raise
    except Exception as exc:
        raise HealthObservationError(label+": "+type(exc).__name__+": "+str(exc)) from exc


def command(argv, timeout=10):
    result = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=True)
    return result.stdout


def output_size(root):
    # Logical bytes including the SQLite journal, all snapshots, logs and hidden partials.
    return sum(p.stat().st_size for p in Path(root).rglob("*") if p.is_file())


def process_memory(root_pid, group=None):
    rows = {}
    for line in command(["/bin/ps", "-axo", "pid=,ppid=,pgid=,rss="]).splitlines():
        pid, parent, pgid, rss = map(int, line.split())
        rows[pid] = (parent, pgid, rss)
    if root_pid not in rows:
        raise OwnershipObservationError("dispatcher absent from process measurement")
    included = {root_pid}
    if group:
        included.update(pid for pid, (_, pgid, _) in rows.items() if pgid == group)
    while True:
        more = {pid for pid, (parent, _, _) in rows.items() if parent in included}
        if more <= included:
            break
        included.update(more)
    return sum(rows[pid][2] * 1024 for pid in included), sorted(included)


def resources(root, group=None):
    pressure = int(command(["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"]).strip())
    if pressure not in (1, 2, 4):
        raise RuntimeError("unknown macOS pressure level")
    available = re.search(r"System-wide memory free percentage:\s*(\d+)%", command(["/usr/bin/memory_pressure", "-Q"]))
    if not available:
        raise RuntimeError("available-memory indicator missing")
    rss, pids = process_memory(os.getpid(), group)
    return {"time": time.time(), "free_bytes": shutil.disk_usage(root).free,
            "pressure": pressure, "available_percent": int(available[1]),
            "rss_bytes": rss, "research_pids": pids, "output_bytes": output_size(root)}


def services():
    html = subprocess.run(["/usr/bin/curl", "--max-time", "8", "--fail", "--silent", "--show-error",
                           "http://homeassistant.local/"], capture_output=True, timeout=10, check=True).stdout
    import hashlib
    marker = b"home-assistant" in html.lower()
    vms = command([VBOX, "list", "runningvms"])
    vm = '"Home Assistant" {bed2196f-e139-45aa-8c78-c5885b358106}' in vms
    with COLLECTOR.open("rb") as stream:
        stream.seek(max(0, COLLECTOR.stat().st_size - 16384))
        lines = stream.read().decode().splitlines()
    # Inspect the latest completed JSON record, not merely an older success.
    records = []
    for line in lines:
        try:
            value = json.loads(line)
            if isinstance(value, dict) and "status" in value:
                records.append(value)
        except ValueError:
            continue
    if not records:
        raise RuntimeError("collector records unavailable")
    last = records[-1]
    age = time.time() - dt.datetime.fromisoformat(last["completedAt"].replace("Z", "+00:00")).timestamp()
    delivered = (last.get("status") == "completed" and last.get("queuedBatches", 0) > 0
                 and last.get("deliveredBatches") == last.get("queuedBatches") and 0 <= age <= 180)
    return {"time": time.time(), "ha_marker": marker, "ha_body_sha256": hashlib.sha256(html).hexdigest(),
            "vm_running": vm, "collector_ok": delivered, "collector_age_seconds": age,
            "healthy": marker and vm and delivered}


def violation(observation):
    if observation["rss_bytes"] >= LIMITS["rss_bytes"]:
        return "research RSS reached 4 decimal GB"
    if observation["free_bytes"] < LIMITS["free_bytes"]:
        return "free storage below 30 decimal GB"
    if observation["output_bytes"] >= LIMITS["output_bytes"]:
        return "programme output reached 2 decimal GB"
    if observation["pressure"] >= 4 or observation["available_percent"] < 35:
        return "unsafe host memory pressure or available indicator below 35%"
    return None


def service_fingerprints():
    files = [Path.home() / "Library/LaunchAgents/com.homegreenhouse.collector.plist",
             Path.home() / "Library/LaunchAgents/com.homegreenhouse.controls.plist",
             Path.home() / "Library/LaunchAgents/ai.home-assistant-after-login.plist",
             Path.home() / "Library/Application Support/HomeGreenhouseCollector/config.json"]
    return {str(p): file_hash(p) for p in files if p.is_file()}
