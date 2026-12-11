"""Build the two pinned native verifiers for review under maintenance supervision."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import hashlib
import os
import shutil
import subprocess

from common import file_hash, require
from replay47 import ARCHIVE_HASHES, NATIVE, SOURCE_REVISION

SOURCES = {"front": ("mixed_front.cpp", "32d89acf60055c007300dfaf94204bf7302edf5b4926e39d7004b9d3c1a782e4"),
           "back": ("mixed_quotients.cpp", "928d96e27fa17e63876ead200c38406f4e68af7b4d1df3b846e6c5a1c37eaad3")}


def build(runtime):
    original = Path(__file__).resolve().parent.parent / "reviews/2026-12-11-adversarial/full"
    parent = Path(runtime) / "staging"
    parent.mkdir(exist_ok=True)
    gmp = Path("/opt/homebrew/opt/gmp").resolve(strict=True)
    compiler = Path(subprocess.check_output(["/usr/bin/xcrun","--find","clang++"], text=True).strip())
    sdk = subprocess.check_output(["/usr/bin/xcrun","--show-sdk-path"], text=True).strip()
    with TemporaryDirectory(dir=parent) as work:
        work = Path(work)
        out = work / "tools"
        out.mkdir()
        for side, (name, sha) in SOURCES.items():
            source = work / name
            shutil.copyfile(original / name, source)
            require(file_hash(source) == sha, "public C++ source drift")
            subprocess.run([str(compiler), "-std=c++17", "-O3", "-isysroot", sdk,
                            "-I"+str(gmp/"include"), name, str(gmp/"lib/libgmpxx.a"), str(gmp/"lib/libgmp.a"),
                            "-o", str(out/NATIVE[side])], cwd=work, env=dict(os.environ, TMPDIR=str(work)), check=True)
            tool = out/NATIVE[side]
            usage = subprocess.run([str(tool)], cwd=work, capture_output=True, timeout=5)
            expected = b"digits,bags,eligible,probes,hits\n" if side == "front" else b""
            require(usage.returncode == 2 and usage.stdout == expected and not usage.stderr,
                    "native executable did not reach its usage branch")
            controls = subprocess.run([str(tool), "control"], cwd=work, capture_output=True, check=True, timeout=60)
            require(not controls.stderr and hashlib.sha256(controls.stdout).hexdigest() == ARCHIVE_HASHES[side]["control"],
                    "newly linked binary failed its published positive controls")
        hashes = {name:file_hash(out/name) for name in NATIVE.values()}
        identity = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
        destination = parent / ("replay47-" + SOURCE_REVISION + "-" + identity)
        if destination.exists():
            require(hashes == {name:file_hash(destination/name) for name in hashes}, "different retained native build")
        else:
            out.rename(destination)
        print(json.dumps({"binaries":hashes, "source_revision":SOURCE_REVISION, "compiler":str(compiler),
                          "sdk":sdk,"gmp":str(gmp),"bundle":str(destination)}))


if __name__ == "__main__":
    import sys
    build(sys.argv[1])
