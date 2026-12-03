"""Read-only macOS health observations. Fail closed on missing measurements."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import time


LIMITS = {"rss_bytes": 4_000_000_000, "free_bytes": 30_000_000_000,
          "output_bytes": 2_000_000_000, "worker_seconds_24h": 8 * 3600,
          "chunk_seconds": 1800, "workers": 1, "poll_seconds": 2,
          "service_poll_seconds": 60, "available_percent_min": 35}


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
    """No external service is an A398769 dependency.

    Host resources are sampled separately; peer_guard owns research exclusion.
    This is an explicit absence of service requirements, not an HA health claim.
    """
    return {"time": time.time(), "required": False,
            "scope": "research_host_resources_and_peer_exclusion", "healthy": True}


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
    """Household configuration is outside this research programme's scope."""
    return {}
