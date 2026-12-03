"""Read-only PDAC ownership checks; reuse its existing locks, never alter its state."""
import contextlib
import fcntl
import os
from pathlib import Path
import psutil
from common import require

PDAC = Path.home()/"Documents/ChatGPT/Pancreatic Cancer Research/runtime"


def peer_processes(base=PDAC):
    found=[]
    prefix=str(base.resolve())+"/"
    for proc in psutil.process_iter(["pid","status","cmdline"]):
        try:
            if proc.pid == os.getpid() or proc.info["status"] == psutil.STATUS_ZOMBIE:
                continue
            args=proc.info["cmdline"] or []
            # Match path arguments, not inline -c text or this tool's scripts.
            path_match=any(a.startswith(prefix) for a in args)
            cwd_match=False
            try:
                cwd_match=(proc.cwd()+"/").startswith(prefix)
            except psutil.AccessDenied:
                # System/other-user tasks are not research ownership evidence.
                require(proc.username()!=psutil.Process().username(), "unmeasurable same-user process ownership")
            if path_match or cwd_match:
                found.append(proc.pid)
        except psutil.NoSuchProcess:
            continue
    return found


@contextlib.contextmanager
def peer_guard(base=PDAC):
    """Nonblocking locks avoid lock-order deadlock with PDAC's math-lock acquisition."""
    require(base.is_dir(), "PDAC runtime ownership path unavailable")
    with contextlib.ExitStack() as stack:
        inherited=[]
        roots=[p for p in base.iterdir() if p.is_dir() and p.name in ("pdac","pdac-standing-v1","pdac-standing-v2")]
        require(any(p.name=="pdac-standing-v2" for p in roots), "current PDAC runtime missing")
        for root in sorted(roots):
            for name in ("cycle.lock","dispatcher.lock","worker.lock"):
                path=root/name
                if root.name=="pdac-standing-v2":
                    require(path.is_file(),"current PDAC ownership lock missing")
                if path.exists():
                    stream=stack.enter_context(path.open("r"))
                    try:
                        fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    except BlockingIOError:
                        yield None
                        return
                    inherited.append(stream.fileno())
        # A known live peer remains exclusive even if it has released its locks.
        # Defer until it exits; an observation failure still raises and holds.
        if peer_processes(base):
            yield None
            return
        yield tuple(inherited)
