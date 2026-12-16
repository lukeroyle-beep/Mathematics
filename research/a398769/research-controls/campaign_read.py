"""Authenticated review-time reads. No checkout, request-selected ref or code loading."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import request_channel as c
from request_channel import require

BRANCH = "refs/heads/research/a398769-continuing-campaign"
FIRST = "711918a8683d162d1fc7b915e634f4b182087c00"
DIRECTORY = "research/a398769/research-controls"
REQUESTS = DIRECTORY + "/requests"
CANARY = "research-canary-20261216"
ORIGINAL = {
    CANARY: "45461f26993aa522a411ebfa9d1064054c07fd0c152e7ed1abf98cb50d0de15d",
    "adopt-sunday-plan-20261216": "73347e24f92ec5a799836de8d6d8b25ceba79432010bca3184b60873a8b14f15",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    require(len(data) <= c.MAX_BYTES, "oversize data")
    return json.loads(data.decode("utf8"), object_pairs_hook=c.unique_object,
                      parse_constant=lambda _: require(False, "invalid number"))


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, timeout=90, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout


def tip():
    ref = parse(run(["/opt/homebrew/bin/gh", "api", "--hostname", "github.com",
                     "repos/" + c.REPOSITORY + "/git/ref/" + BRANCH[5:]]))
    require(ref["ref"] == BRANCH and ref["object"]["type"] == "commit", "wrong ref")
    revision = ref["object"]["sha"]
    require(c.matches(revision, c.REVISION), "missing commit")
    return revision


def listing(git, head, anchor, release):
    # Local Git walks the complete pinned tree, without API pagination or truncation.
    def ancestor(commit):
        require(c.matches(commit, c.REVISION), "invalid revision")
        git("merge-base", "--is-ancestor", commit, head)

    def entries(commit, path):
        raw = git("ls-tree", "-lz", commit, "--", path)
        require(raw.endswith(b"\0"), "missing tree entry")
        return raw[:-1].split(b"\0")

    def blob(line, path, limit):
        meta, name = line.split(b"\t", 1)
        mode, kind, oid, size = meta.split()
        require(mode == b"100644" and kind == b"blob" and name.decode() == path
                and int(size) <= limit, "not a bounded regular file")
        data = git("cat-file", "blob", oid.decode())
        require(len(data) == int(size), "short blob")
        return data

    def single(commit, path, limit):
        line, = entries(commit, path)
        return blob(line, path, limit)

    for commit in (FIRST, anchor, release):
        ancestor(commit)
    for name in ("campaign_read.py", "receiver.py", "request_channel.py"):
        require(single(release, DIRECTORY + "/" + name, c.MAX_BYTES) ==
                Path(__file__).with_name(name).read_bytes(), "receiver differs from release")
    # Reject edits, removals, type changes and restored edits even between reviews.
    changes = git("log", "--full-history", "-m", "--no-renames", "--diff-filter=MDT",
                  "--format=%H", FIRST + ".." + head, "--", REQUESTS)
    require(not changes, "request history changed")
    lines = entries(head, REQUESTS + "/")
    require(0 < len(lines) <= 100, "incomplete or excessive listing")
    result = {}
    for line in lines:
        path = line.split(b"\t", 1)[1].decode()
        ident = path.removeprefix(REQUESTS + "/").removesuffix(".json")
        require(c.matches(ident, c.IDENT) and path == REQUESTS + "/" + ident + ".json"
                and ident not in result, "invalid request entry")
        data = blob(line, path, c.MAX_BYTES)
        env = parse(data)
        request = c.validate_request(env, allow_expired=True)
        require(request["id"] == ident, "filename mismatch")
        doc = request["parameters"].get("document")
        if doc:
            ancestor(doc["commit"])
            require(sha(single(doc["commit"], doc["path"], 262144)) == doc["sha256"],
                    "pinned document mismatch")
        result[ident] = dict(envelope=env, raw_sha256=sha(data))
    require(all(result[k]["raw_sha256"] == v for k, v in ORIGINAL.items()), "bootstrap changed")
    return result


def read(anchor, release):
    head = tip()
    with tempfile.TemporaryDirectory() as folder:
        def git(*args):
            return run(["/usr/bin/git", "--no-replace-objects", *args], folder)
        git("init", "-q", "--bare")
        git("fetch", "-q", "--no-tags", "--no-recurse-submodules",
            "https://github.com/" + c.REPOSITORY + ".git", BRANCH)
        require(git("rev-parse", "FETCH_HEAD").decode().strip() == head, "branch moved")
        batch = listing(git, head, anchor, release)
    require(tip() == head, "branch moved during intake")
    return head, batch
