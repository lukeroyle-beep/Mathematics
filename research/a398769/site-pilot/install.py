"""Apply the reviewed publisher sources to a clean checkout of the existing private Site."""
import argparse
import getpass
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

BASE = Path(__file__).resolve().parent
PROJECT = 'appgprj_6b0fe2005e4c8191982e890b4127db58'


def install(site, email):
    site = site.resolve()
    config = json.loads((site / '.openai/hosting.json').read_text())
    if config.get('project_id') != PROJECT or config.get('static') != {'directory': 'dist'}:
        raise SystemExit('Expected the existing A398769 static Site')
    git = ['git', '-C', str(site)]
    if subprocess.check_output(git + ['status', '--porcelain']):
        raise SystemExit('Apply to a clean working copy')
    email = email.strip().lower()
    if not re.fullmatch(r'[^\s,@]+@[^\s,@]+', email):
        raise SystemExit('Enter the verified email from the sole native owner policy entry')
    patch = str(BASE / 'publisher.patch')
    subprocess.run(git + ['apply', '--check', patch], check=True)
    if any((site / name).exists() for name in ('dashboard', 'worker', '.openai/research-owner.sha256')):
        raise SystemExit('Unexpected existing pilot files')
    subprocess.run(git + ['apply', patch], check=True)
    (site / 'dist').rename(site / 'dashboard')
    shutil.copytree(BASE / 'source', site, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    (site / '.openai/research-owner.sha256').write_text(hashlib.sha256(email.encode()).hexdigest() + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site', type=Path)
    args = parser.parse_args()
    install(args.site, getpass.getpass('Verified sole Site owner email (hidden): '))
