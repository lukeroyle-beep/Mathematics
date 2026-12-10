"""Validate the saved release inputs before compiling or rebuilding a private Worker."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'dashboard/data'


def check(data=DATA, audit=ROOT/'research-audit.json'):
    snapshot = json.loads((data/'mac-snapshot.json').read_bytes())
    fields = {k:v for k,v in snapshot.items() if k not in {'importedAt','dataRevision'}}
    encoded = (json.dumps(fields, sort_keys=True, separators=(',', ':')) + '\n').encode()
    if hashlib.sha256(encoded).hexdigest() != snapshot.get('dataRevision'):
        raise ValueError('Snapshot content does not match its publisher revision')
    research = json.loads((data/'research.json').read_bytes())
    reviewed = json.loads(audit.read_bytes())
    if any(research.get(k) != reviewed.get(k) for k in ('milestones','resolution','sourceRevision')):
        raise ValueError('Dashboard assessment differs from its reviewed source')


if __name__ == '__main__':
    check()
