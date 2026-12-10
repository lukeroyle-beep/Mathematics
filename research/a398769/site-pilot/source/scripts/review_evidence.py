"""Publisher-only joins. Read exact receipts from existing archives and the closed ledger."""
import datetime as dt
import hashlib
import json
import re
import sqlite3
import subprocess

PROJECT = 'appgprj_6b0fe2005e4c8191982e890b4127db58'
ORIGIN = 'https://a398769-research.luke-royle.chatgpt.site'
REPO = 'https://github.com/lukeroyle-beep/Mathematics/blob/'


def receipt_digest(value):
    raw = (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()
    return hashlib.sha256(raw).hexdigest()


def candidates(archives, name, read):
    for folder in archives:
        path = folder / name
        if not path.is_file() or path.is_symlink():
            continue
        try:
            value = json.loads(read(path))
        except (ValueError, OSError):
            continue
        if isinstance(value, dict):
            yield folder, value


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('Missing receipt time')
    when = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if when.tzinfo is None:
        raise ValueError('Missing time zone')
    return when


def git_blob(repository, revision, name):
    result = subprocess.run(['git', '-C', str(repository), 'cat-file', 'blob', f'{revision}:{name}'],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return result.stdout if result.returncode == 0 else None


def private_proof(folder, decision_review, event, dist, read, repository):
    # The decision receipt anchors the proof commit and bytes. Only expose links
    # whose served bytes also match the independent mathematical review.
    revision = decision_review.get('local_successor_source_revision')
    proof_hash = decision_review.get('local_successor_source_sha256')
    if not revision or not re.fullmatch(r'[0-9a-f]{40}', revision):
        return None
    for path in sorted((dist / 'reviews').glob('*/update.json')):
        slug = path.parent.name
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:-[a-z0-9-]+)?', slug):
            continue
        update = json.loads(read(path))
        if update.get('source_revision') != revision or update.get('source_sha256') != proof_hash:
            continue
        raw = read(folder / 'independent-review.json')
        independent = json.loads(raw)
        if not (raw == git_blob(repository, revision, f'research/a398769/reviews/{slug}/independent-review.json')
                and hashlib.sha256(raw).hexdigest() == update.get('mathematical_review_sha256')
                and independent.get('accepted') is True and independent.get('independent') is True
                and independent.get('review_event') == event
                and proof_hash in independent['files_sha256'].values()):
            continue
        if hashlib.sha256(read(path.parent / 'proof.txt')).hexdigest() != proof_hash:
            continue
        controls = 'independent-controls.json'
        if hashlib.sha256(read(path.parent / controls)).hexdigest() != independent['files_sha256'].get(controls):
            continue
        prefix = f'{ORIGIN}/reviews/{slug}/'
        return {'sourceCommit': revision, 'proofLinks': [prefix + 'proof.txt', prefix + controls]}
    return None


def review(db, snapshot, archives, dist, read, repository):
    # A running review cannot hide or advance the last completed review.
    row = db.execute("""
        SELECT cr.cycle, cr.event, mi.reserved, mi.ended, run.ended AS finished
        FROM controller_reviews cr JOIN model_invocations mi ON mi.event = cr.event
        JOIN controller_runs run ON run.id = cr.cycle
        WHERE mi.role = 'review' AND mi.state = 'completed' AND mi.ended IS NOT NULL
          AND run.state = 'completed' AND run.ended IS NOT NULL
        ORDER BY mi.ended DESC, cr.event DESC LIMIT 1
    """).fetchone()
    if not row:
        return None
    decisions = dict(db.execute('SELECT review_sha256, payload FROM feedback_decisions WHERE cycle=?',
                                (row['cycle'],)))
    valid = []
    for folder, evidence in candidates(archives, 'decision-review.json', read):
        payload = decisions.get(receipt_digest(evidence))
        if not payload or evidence.get('accepted') is not True or evidence.get('independent') is not True:
            continue
        decision = json.loads(payload)
        when = timestamp(evidence.get('reviewed_at'))
        if not (evidence.get('review_event') == row['event'] and evidence.get('cycle') == row['cycle']
                and evidence.get('decision_sha256') == receipt_digest(decision)
                and row['reserved'] <= when.timestamp() <= row['ended'] <= row['finished']):
            continue
        finding = next((f for f in (snapshot.get('autonomy') or {}).get('findings', [])
                        if f['id'] == decision.get('finding') and f['status'] == 'reviewed'), None)
        if not finding:
            continue
        revision = finding['sourceRevision']
        record = db.execute('SELECT payload, payload_sha256, review_sha256 FROM controller_findings WHERE id=?',
                            (finding['id'],)).fetchone()
        if not record or not record['review_sha256']:
            continue
        original = json.loads(record['payload'])
        if not (evidence.get('finding_sha256') == record['payload_sha256'] == receipt_digest(original)
                and original['source_revision'] == revision == decision['source_revision'] == evidence['source_revision']
                and original['evidence'] == finding['evidence'] == decision['evidence']):
            continue
        prefix = REPO + revision + '/research/a398769/'
        links = [item['url'] for item in finding['evidence']
                 if item['url'].startswith(prefix) and re.fullmatch(r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*/[A-Za-z0-9_-]+\.(?:md|json|lean)', item['url'][len(prefix):])]
        if not links:
            continue
        # The ledger binds the review to the exact public proof tree, even when
        # the working branch is now ahead. Never follow a branch or fetch a URL.
        root = REPO + revision + '/'
        blobs = {link: git_blob(repository, revision, link[len(root):]) for link in links}
        if not all(blobs.values()) or not any(
                link.endswith('/independent-review.json') and hashlib.sha256(blob).hexdigest() == evidence.get('mathematical_review_sha256')
                for link, blob in blobs.items()):
            continue
        result = {'findingId': finding['id'], 'sourceCommit': revision, 'proofLinks': links,
                  'completedAt': when.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z')}
        try:
            result['supplement'] = private_proof(folder, evidence, row['event'], dist, read, repository)
        except (ValueError, KeyError, TypeError, OSError):
            result['supplement'] = None
        valid.append((when, result))
    return max(valid, key=lambda item: item[0])[1] if valid else None


def publication(db, archives, read):
    row = db.execute("""
        SELECT * FROM controller_publications WHERE site_id=? AND state='succeeded'
        ORDER BY version DESC, updated DESC LIMIT 1
    """, (PROJECT,)).fetchone()
    if not row:
        return None
    for _, receipt in candidates(archives, 'publication-receipt.json', read):
        if receipt_digest(receipt) != row['receipt_sha256']:
            continue
        native, saved = receipt['native_deployment'], receipt['saved_version']
        if not (native['project_id'] == saved['project_id'] == receipt['project_id'] == PROJECT
                and receipt['status'] == native['status'] == 'succeeded' and native['type'] == 'publish'
                and native['id'] == receipt['deployment_id'] == saved['deployment_id'] == row['deployment_id']
                and saved['version_number'] == receipt['version'] == row['version']
                and native['version_id'] == saved['id'] and native['url'] == ORIGIN
                and saved['source']['commit_sha'] == receipt['source_commit']
                and receipt['data_revision'] == row['data_revision']
                and receipt['content_sha256'] == row['content_sha256']):
            return None
        when = timestamp(native['updated_at'])
        if when.timestamp() > row['updated']:
            return None
        return {'publishedAt': when.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z'),
                'version': row['version']}
    return None


def attach(snapshot, objects, importer, archives, dist):
    snapshot.update(verifiedReview=None, verifiedPublication=None)
    for_ref = next((x['href'] for x in snapshot['evidence'] if x['label'] == 'Sanitised Mac observation'), None)
    if for_ref:
        observation = json.loads(objects[for_ref.removeprefix('evidence/')])
        path = importer.ROOT / 'state.sqlite3'
        wal = path.with_name(path.name + '-wal')
        expected = observation.get('databaseSha256')
        if expected and not wal.exists():
            def check_ledger():
                importer.require(not wal.exists() and importer.sha(importer.read_bytes(path)) == expected,
                                 'Receipt ledger changed during snapshot preparation')
            check_ledger()
            db = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
            db.row_factory = sqlite3.Row
            try:
                for key, reader in [('verifiedReview', lambda: review(db, snapshot, archives, dist, importer.read_bytes, importer.BASE.parent / 'a398769-campaign')),
                                    ('verifiedPublication', lambda: publication(db, archives, importer.read_bytes))]:
                    try:
                        snapshot[key] = reader()
                    except (KeyError, TypeError, ValueError):
                        snapshot[key] = None
            finally:
                db.close()
            check_ledger()
    snapshot['dataRevision'] = importer.digest({k: v for k, v in snapshot.items()
                                                if k not in {'importedAt', 'dataRevision'}})


def receipt_dirs(workspace, current=None):
    # A controller can supply its current receipt directory before archival.
    roots = [workspace / 'a398769-private-evidence',
             workspace / 'a398769-campaign/research/a398769/reviews']
    return ([current] if current else []) + [
        path for root in roots for path in sorted(root.glob('20??-??-??*'), reverse=True)
        if path.is_dir() and not path.is_symlink()]
