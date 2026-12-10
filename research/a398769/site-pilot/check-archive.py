"""Exercise the private Worker extracted from the normal Sites package, without a deployment."""
import argparse
import getpass
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('site', type=Path)
parser.add_argument('archive', type=Path)
args = parser.parse_args()
with tempfile.TemporaryDirectory() as scratch, tarfile.open(args.archive, 'r:gz') as archive:
    members = archive.getmembers()
    expected = {'dist/server/index.js', 'dist/.openai/hosting.json'}
    files = [entry.name for entry in members if entry.isfile()]
    if sorted(files) != sorted(expected) or any(not (e.isdir() or e.isfile()) for e in members):
        raise SystemExit('Unexpected contents in deployment archive')
    manifest = json.loads(archive.extractfile('dist/.openai/hosting.json').read())
    source = json.loads((args.site/'.openai/hosting.json').read_text())
    if source != manifest or manifest.get('capabilities') != ['mcp'] or 'static' in manifest:
        raise SystemExit('Deployment manifest differs from the reviewed MCP declaration')
    entry = Path(scratch)/'site.mjs'
    entry.write_bytes(archive.extractfile('dist/server/index.js').read())
    if entry.read_bytes() != (args.site/'dist/server/index.js').read_bytes():
        raise SystemExit('Packaged Worker differs from publisher build')
    email = getpass.getpass('Verified sole Site owner email (hidden): ')
    subprocess.run(['node', str(Path(__file__).with_name('check-readback.mjs')), str(entry), str(args.site.resolve())],
                   input=email.encode(), check=True)
