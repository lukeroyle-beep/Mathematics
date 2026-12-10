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


def checked_review(db, snapshot, folder, evidence, when, run, dist, read, repository):
    event = evidence.get('review_event')
    row = db.execute("""
        SELECT mi.reserved, mi.ended, fd.payload FROM controller_reviews cr
        JOIN model_invocations mi ON mi.event=cr.event
        JOIN feedback_decisions fd ON fd.cycle=cr.cycle
        WHERE cr.cycle=? AND cr.event=? AND mi.role='review' AND mi.state='completed'
          AND mi.ended IS NOT NULL AND fd.review_sha256=?
    """, (run['id'], event, receipt_digest(evidence))).fetchone()
    if not row or not row['reserved'] <= when.timestamp() <= row['ended'] <= run['ended']:
        return None
    decision = json.loads(row['payload'])
    if evidence.get('decision_sha256') != receipt_digest(decision):
        return None
    record = db.execute('SELECT payload, payload_sha256, review_sha256 FROM controller_findings WHERE id=?',
                        (decision['finding'],)).fetchone()
    if not record or not record['review_sha256']:
        return None
    finding = json.loads(record['payload'])
    ident, revision = finding['id'], finding['source_revision']
    if not (re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', ident) and re.fullmatch(r'[0-9a-f]{40}', revision)
            and finding['status'] == 'reviewed' and ident == decision['finding']
            and evidence.get('finding_sha256') == record['payload_sha256'] == receipt_digest(finding)
            and revision == decision['source_revision'] == evidence['source_revision']
            and finding['evidence'] == decision['evidence']):
        return None
    # The current supervisor export is bounded. Revalidate an older finding from
    # its signed-off ledger payload even when it has rolled out of the visible list.
    visible = next((f for f in (snapshot.get('autonomy') or {}).get('findings', []) if f['id'] == ident), None)
    if visible and (visible['status'], visible['sourceRevision'], visible['evidence']) != ('reviewed', revision, finding['evidence']):
        return None
    prefix = REPO + revision + '/research/a398769/'
    links = [item['url'] for item in finding['evidence']
             if item['url'].startswith(prefix) and re.fullmatch(r'[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*/[A-Za-z0-9_-]+\.(?:md|json|lean)', item['url'][len(prefix):])]
    root = REPO + revision + '/'
    blobs = {link: git_blob(repository, revision, link[len(root):]) for link in links}
    if not all(blobs.values()) or not any(
            link.endswith('/independent-review.json') and hashlib.sha256(blob).hexdigest() == evidence.get('mathematical_review_sha256')
            for link, blob in blobs.items()):
        return None
    try:
        supplement = private_proof(folder, evidence, event, dist, read, repository)
    except (ValueError, KeyError, TypeError, OSError):
        supplement = None
    return {'findingId': ident, 'sourceCommit': revision, 'proofLinks': links, 'supplement': supplement,
            'completedAt': when.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z')}


def reviews(db, snapshot, archives, dist, read, repository):
    by_cycle = {}
    for folder, evidence in candidates(archives, 'decision-review.json', read):
        if evidence.get('accepted') is True and evidence.get('independent') is True:
            try:
                when = timestamp(evidence.get('reviewed_at'))
                by_cycle.setdefault(evidence['cycle'], []).append((when, folder, evidence))
            except (KeyError, TypeError, ValueError):
                continue
    latest = None
    runs = db.execute("SELECT id, ended FROM controller_runs WHERE state='completed' AND ended IS NOT NULL ORDER BY ended DESC, id DESC")
    for run in runs:
        is_latest = latest is None
        if is_latest:
            ended = dt.datetime.fromtimestamp(run['ended'], dt.timezone.utc)
            latest = {'completedAt': ended.isoformat().replace('+00:00', 'Z'), 'reviewStatus': 'unverified'}
        for when, folder, evidence in sorted(by_cycle.get(run['id'], []), key=lambda item: item[0], reverse=True):
            try:
                verified = checked_review(db, snapshot, folder, evidence, when, run, dist, read, repository)
            except (ValueError, KeyError, TypeError, OSError):
                continue
            if verified:
                if is_latest:
                    latest['reviewStatus'] = 'verified'
                return verified, latest
    return None, latest


def validate_publication(receipt, row):
    native, saved = receipt['native_deployment'], receipt['saved_version']
    if not (native['project_id'] == saved['project_id'] == receipt['project_id'] == PROJECT
            and receipt['status'] == native['status'] == 'succeeded' and native['type'] == 'publish'
            and native['id'] == receipt['deployment_id'] == saved['deployment_id'] == row['deployment_id']
            and saved['version_number'] == receipt['version'] == row['version']
            and native['version_id'] == saved['id'] and receipt['url'] == native['url'] == ORIGIN
            and saved['source']['commit_sha'] == receipt['source_commit']
            and re.fullmatch(r'[0-9a-f]{40}', receipt['source_commit'])
            and receipt['data_revision'] == row['data_revision']
            and receipt['content_sha256'] == row['content_sha256']):
        raise ValueError('Native Site receipt does not match this release')
    when = timestamp(native['updated_at'])
    if when.timestamp() > row['updated']:
        raise ValueError('Native publication time is later than receipt observation')
    archive_hash = receipt.get('archive_sha256')
    if native.get('has_mcp') is True and not re.fullmatch(r'[0-9a-f]{64}', archive_hash or ''):
        raise ValueError('Missing exact MCP archive digest')
    return {'publishedAt': when.astimezone(dt.timezone.utc).isoformat().replace('+00:00', 'Z'),
            'version': row['version'], 'dataRevision': row['data_revision'],
            'contentSha256': row['content_sha256'], 'archiveSha256': archive_hash}


def publication(db, archives, read):
    row = db.execute("""
        SELECT * FROM controller_publications WHERE site_id=? AND state='succeeded'
        ORDER BY version DESC, updated DESC LIMIT 1
    """, (PROJECT,)).fetchone()
    if row:
        for _, receipt in candidates(archives, 'publication-receipt.json', read):
            if receipt_digest(receipt) == row['receipt_sha256']:
                try:
                    return validate_publication(receipt, row)
                except (ValueError, KeyError, TypeError):
                    return None
    return None


def attach(snapshot, importer, runtime, expected, archives, dist):
    snapshot.update(verifiedReview=None, latestCompletedRun=None, verifiedPublication=None)
    path = runtime / 'state.sqlite3'
    wal = path.with_name(path.name + '-wal')

    def check_ledger():
        importer.require(expected and not wal.exists() and importer.sha(importer.read_bytes(path)) == expected,
                         'Closed receipt ledger unavailable or changed during preparation')

    check_ledger()
    db = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
    db.row_factory = sqlite3.Row
    try:
        snapshot['verifiedReview'], snapshot['latestCompletedRun'] = reviews(
            db, snapshot, archives, dist, importer.read_bytes, importer.BASE.parent / 'a398769-campaign')
        importer.require(not db.execute("SELECT 1 FROM controller_publications WHERE site_id=? AND state='pending'", (PROJECT,)).fetchone(),
                         'Reconcile pending Site publication before preparing a release')
        acknowledged = publication(db, archives, importer.read_bytes)
        if acknowledged:
            snapshot['verifiedPublication'] = {k: acknowledged[k] for k in ('publishedAt', 'version')}
        elif db.execute("SELECT 1 FROM controller_publications WHERE site_id=? AND state='succeeded'", (PROJECT,)).fetchone():
            raise ValueError('Reconcile missing or invalid native publication receipt before publishing')
    finally:
        db.close()
    check_ledger()
    return acknowledged


def receipt_dirs(workspace, current=None):
    # A controller can supply its current receipt directory before archival.
    roots = [workspace / 'a398769-private-evidence',
             workspace / 'a398769-campaign/research/a398769/reviews']
    return ([current] if current else []) + [
        path for root in roots for path in sorted(root.glob('20??-??-??*'), reverse=True)
        if path.is_dir() and not path.is_symlink()]
