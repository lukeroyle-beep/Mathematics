"""Inexpensive integrity/coverage check, not a mathematical verifier replay."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGRAMME = HERE.parents[1]
FAMILY = PROGRAMME.parent / 'five-seven'


def read(path):
    return json.loads(path.read_text())


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256((json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()).hexdigest()


def check():
    record = read(HERE / 'six-batch-reconciliation.json')
    for item in record['files']:
        path = PROGRAMME / item['retained']
        need(path.stat().st_size == item['bytes'] and sha(path) == item['sha256'], 'retained file drift')
    provenance = read(HERE / 'six-batch-provenance.json')
    total = 0
    for batch in record['batches']:
        name = batch['id']
        spec = read(HERE / 'six-batch/specs' / (name + '.json'))
        result = read(HERE / 'six-batch/results' / (name + '.json'))
        receipt = read(HERE / 'six-batch/results' / (name + '-verify.json'))
        for obj in result, receipt:
            need(set(obj) == {'payload', 'sha256'} and digest(obj['payload']) == obj['sha256'], 'envelope drift')
        p, v = result['payload'], receipt['payload']
        expected = {'revision': provenance['revision'], 'source_manifest': digest(provenance['source_hashes']),
                    'environment': digest(provenance['environment']), 'specification': digest(spec)}
        need(p['provenance'] == v['provenance'] == expected == batch['provenance'], 'provenance mismatch')
        need(p['complete'] is True and p['spec'] == digest(spec), 'partial or changed input')
        need(v['verified'] is True and v['certificate_sha256'] == result['sha256'], 'verification dependency')
        need(len(p['rows']) == len(spec['parameters']['values']) == v['cases'] == batch['cases'], 'row count')
        need(spec['parameters']['values'] == batch['values'], 'input domain')
        total += len(p['rows'])
    need(total == record['total_cases'] == 335, 'six-batch case count')
    inv = read(HERE / 'named-family-inventory.json')
    for name, h in inv['source_sha256'].items():
        need(sha(FAMILY / name) == h, 'historical family source drift: ' + name)
    # Derive the union from actual row keys, rather than trusting a maximum.
    all_a = set(r['a'] for r in read(FAMILY / 'power-three/individuals.json')['cases'])
    all_a.add(read(FAMILY / 'power-three-pair/individual.json')['new_a1567']['a'])
    all_a.update(r['a'] for r in read(FAMILY / 'power-three-individual/independent_decimal.json')['rows'] if r['a'] >= 31)
    all_a.update(r['a'] for r in read(FAMILY / 'power-three-carry/certificates.json')['rows'])
    all_a.update(r['a'] for r in read(HERE / 'six-batch/results/carry-frontier.json')['payload']['rows'])
    need(sorted(all_a) == inv['exact_exponents'] == list(range(31, 1604, 6)), 'named-family union')
    need(len(all_a) == inv['count'] == 263, 'named-family count')
    need(inv['whole_length_endpoint_inclusive_unchanged'] == 1000002000000, 'whole-length endpoint')
    threshold = read(HERE / 'threshold-comparisons.json')
    for row in threshold['boundary_rows']:
        a = row['a']
        lhs = pow(3, a)
        rhs = 7 * pow(624000 * (a * a + 40 * a + 400), 61)
        need(str(lhs) == row['lhs'] and str(rhs) == row['rhs'], 'comparison sides')
        need(str(lhs-rhs) == row['difference'] and (lhs > rhs) == row['passes'], 'comparison verdict')
    mono = threshold['monotonicity']
    need(mono['start'] == 1561 and int(mono['lhs']) == 3 * 1581**122 > 1582**122 == int(mono['rhs']), 'monotonicity base')
    need(threshold['smaller_remainder'] == list(range(31, 1561, 6)), 'finite remainder')
    rows = read(HERE / 'six-batch/results/denominator-table.json')['payload']['rows']
    need(next(r['a'] for r in rows if r['corollary_large_comparison']) == 1561, 'sample first pass')
    print('PASS: retained six batches/335 rows; explicit263-member inventory; exact threshold arithmetic. No mathematical replay claimed.')


if __name__ == '__main__':
    check()
