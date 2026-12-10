"""Write a large set of made-up records, to measure the build at scale.

Usage: python tools/scale.py <folder> [lines]

Writes about 100,000 made-up lines by default into <folder>, which must be
empty or not yet exist, with the methods, problems, fields and sources they
point at, and the ledger of ids. About one line in five has two or three
versions. Every record is marked made up, so `praxlib check --made-up
<folder>` checks it, and `praxlib check <folder>` refuses it.

The set is generated, never stored: do not commit it.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))
from praxlib.ids import mint  # noqa: E402

DAY = '2026-12-09'
EARLIER = ('2026-12-01', '2026-12-05')
AUTHORS = (
    {'kind': 'ai-run', 'tool': 'Made-up tool', 'model': None, 'note': 'made up for a scale test', 'name': None},
    {'kind': 'person-in-field', 'tool': None, 'model': None, 'note': None, 'name': 'A made-up person'},
    {'kind': 'person-with-ai', 'tool': 'Made-up tool', 'model': None, 'note': None, 'name': 'A made-up person'},
)
WORDS = ('tide', 'bell', 'orchard', 'harbour', 'ripple', 'lantern', 'meadow', 'copper', 'signal', 'river', 'hollow', 'beacon', 'thistle', 'cinder', 'quarry', 'willow')
OUTCOMES = ('works', 'works-within-limits', 'falls-short', 'not-stated')
UPTAKES = ('common', 'some', 'one-off', 'not-stated')


def words(rng, n):
    return ' '.join(rng.choice(WORDS) for _ in range(n))


def write(folder, kind_folder, record):
    record['made_up'] = True
    with open(os.path.join(folder, kind_folder, record['id'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(record, indent=2, ensure_ascii=False) + '\n')


def main(folder, count):
    if os.path.isdir(folder) and os.listdir(folder):
        sys.exit(folder + ' is not empty. Give an empty or new folder.')
    for d in ('methods', 'problems', 'fields', 'sources', 'lines'):
        os.makedirs(os.path.join(folder, d), exist_ok=True)
    rng = random.Random(1)
    n_methods, n_problems, n_fields, n_sources = max(2, count // 20), max(2, count // 50), max(2, min(250, count // 400)), max(2, count // 10)
    fields = mint(folder, 'field', n_fields)
    methods = mint(folder, 'method', n_methods)
    problems = mint(folder, 'problem', n_problems)
    sources = mint(folder, 'source', n_sources)
    lines = mint(folder, 'line', count)
    for n, i in enumerate(fields):
        write(folder, 'fields', {'id': i, 'openalex': 'fields/' + str(90000 + n), 'prefLabel': 'Made-up ' + words(rng, 2).title() + ' Studies'})
    for i in methods:
        label = words(rng, 3)
        write(folder, 'methods', {'id': i, 'slug': 'made-up-' + i, 'symbol': label[:2].title(), 'level': 'method', 'prefLabel': label,
                                  'definition': 'A method made up for a test.', 'steps': [], 'carried_out_by': 'calculation', 'exactMatch': [], 'replaced_by': None})
    for n, i in enumerate(problems):
        write(folder, 'problems', {'id': i, 'slug': 'made-up-' + i, 'prefLabel': 'Made-up problem of ' + words(rng, 3),
                                   'given': 'Something made up for a test.', 'wanted': 'Something made up for a test.', 'aim': 'estimate',
                                   'broader': problems[n - 1] if n % 7 == 1 else None, 'placed_by': [], 'replaced_by': None})
    for i in sources:
        write(folder, 'sources', {'id': i, 'key': 'url:https://example.org/made-up/' + i, 'kind': 'paper', 'title': 'A made-up paper',
                                  'authors': 'Made-up Author', 'year': rng.randint(1950, 2026), 'link': 'https://example.org/made-up/' + i})
    several = 0
    for i in lines:
        kind = rng.random()
        if kind < 0.6:
            body = {'claim': 'used-in', 'method': rng.choice(methods), 'field': rng.choice(fields), 'problem': rng.choice(problems)}
        elif kind < 0.85:
            body = {'claim': 'name', 'method': rng.choice(methods), 'field': rng.choice(fields), 'name': words(rng, 2)}
        elif kind < 0.92:
            body = {'claim': 'problem-name', 'problem': rng.choice(problems), 'field': rng.choice(fields), 'name': words(rng, 2)}
        elif kind < 0.97:
            a, b = rng.sample(methods, 2)
            body = {'claim': 'variant-of', 'method': a, 'other': b, 'changed': 'Made up for a test.'}
        else:
            a, b = rng.sample(problems, 2)
            body = {'claim': 'same-problem', 'problem': a, 'other': b}

        def evidence():
            e = {'source': rng.choice(sources), 'where': 'Section ' + str(rng.randint(1, 12)), 'quote': None, 'support': 'stated',
                 'runs': [], 'quote_found': None, 'reviewed_by': None}
            if body['claim'] == 'used-in':
                e['outcome'] = rng.choice(OUTCOMES)
                e['uptake'] = rng.choice(UPTAKES)
            return e

        author = rng.choice(AUTHORS)
        record = {'id': i, 'slug': 'made-up-' + i}
        record.update(body)
        record['evidence'] = [evidence() for _ in range(rng.randint(1, 2))]
        n_versions = 1 if rng.random() < 0.8 else rng.randint(2, 3)
        if n_versions > 1:
            several += 1
        dates = list(EARLIER[3 - n_versions:]) + [DAY]
        versions = []
        for v in range(n_versions):
            entry = {'n': v + 1, 'date': dates[v], 'author': author, 'reason': None if v == 0 else 'Made up for a test: a better source was found.'}
            if v < n_versions - 1:
                entry['was'] = dict(body, evidence=[evidence()], made_up=True)
            versions.append(entry)
        record.update({'author': author, 'written': dates[0], 'entered': dates[0], 'versions': versions, 'checks': [], 'reports': []})
        write(folder, 'lines', record)
    total = len(fields) + len(methods) + len(problems) + len(sources) + len(lines)
    print('wrote', total, 'made-up records to', folder + ':', len(lines), 'lines,', several, 'of them with several versions')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) == 3 else 100000)
