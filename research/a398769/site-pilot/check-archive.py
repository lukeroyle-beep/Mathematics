"""Check the normal Sites archive before publication, or bind the terminal native receipt before recording."""
import argparse
import getpass
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time

sys.path.insert(0, str(Path(__file__).parent/'source/scripts'))
from review_evidence import receipt_digest, validate_publication


def inspect_archive(site, archive_path):
    raw = archive_path.read_bytes()
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        members = archive.getmembers()
        expected = {'dist/server/index.js', 'dist/.openai/hosting.json'}
        files = [entry.name for entry in members if entry.isfile()]
        if sorted(files) != sorted(expected) or any(not (e.isdir() or e.isfile()) for e in members):
            raise ValueError('Unexpected contents in deployment archive')
        manifest = json.loads(archive.extractfile('dist/.openai/hosting.json').read())
        source = json.loads((site/'.openai/hosting.json').read_text())
        if source != manifest or manifest.get('capabilities') != ['mcp'] or 'static' in manifest:
            raise ValueError('Deployment manifest differs from the reviewed MCP declaration')
        worker = archive.extractfile('dist/server/index.js').read()
        if worker != (site/'dist/server/index.js').read_bytes():
            raise ValueError('Packaged Worker differs from publisher build')
    return hashlib.sha256(raw).hexdigest(), worker


def check_record(site, archive, receipt, prepared):
    digest, worker = inspect_archive(site, archive)
    content = receipt_digest({'server/index.js': hashlib.sha256(worker).hexdigest(),
                              '.openai/hosting.json': hashlib.sha256((site/'.openai/hosting.json').read_bytes()).hexdigest()})
    snapshot = json.loads((site/'dashboard/data/mac-snapshot.json').read_text())
    if prepared['contentSha256'] != content or prepared['dataRevision'] != snapshot['dataRevision']:
        raise ValueError('Checked bundle or snapshot differs from the preparation')
    if receipt.get('archive_sha256') != digest:
        raise ValueError('Receipt does not identify these exact archive bytes')
    if not prepared['testsPassed'] or prepared['publicationDecision'] != 'publish':
        raise ValueError('Preparation did not authorize a publication')
    # The source helper saves the exact prepared private checkout before upload.
    head = subprocess.check_output(['git','-C',str(site),'rev-parse','HEAD'], text=True).strip()
    if receipt.get('source_commit') != head or receipt['native_deployment'].get('has_mcp') is not True:
        raise ValueError('Receipt does not identify the prepared MCP source')
    expected = dict(deployment_id=receipt['deployment_id'], version=receipt['version'], updated=time.time(),
                    data_revision=prepared['dataRevision'], content_sha256=prepared['contentSha256'])
    return validate_publication(receipt, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--prepared', type=Path)
    args = parser.parse_args()
    if bool(args.receipt) != bool(args.prepared):
        parser.error('--receipt and --prepared must be supplied together')
    if args.receipt:
        result = check_record(args.site, args.archive, json.loads(args.receipt.read_text()), json.loads(args.prepared.read_text()))
        print(json.dumps(result))
        return
    digest, worker = inspect_archive(args.site, args.archive)
    with tempfile.TemporaryDirectory() as scratch:
        entry = Path(scratch)/'site.mjs'
        entry.write_bytes(worker)
        email = getpass.getpass('Verified sole Site owner email (hidden): ')
        subprocess.run(['node', str(Path(__file__).with_name('check-readback.mjs')), str(entry), str(args.site.resolve())],
                       input=email.encode(), check=True)
    print(json.dumps({'archiveSha256':digest}))


if __name__ == '__main__':
    main()
