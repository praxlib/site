"""Move the seed lines to the record shape of the slice 1 contract.

Usage: python tools/move_lines.py <records dir>

Each line in <records dir>/lines loses `state` and gains who wrote it, when,
one version, no checks and no reports, as section 1 of
`contracts/slice-1.md` says for every seed line. No id and no other value
changes. A line that already has the new shape is left as it is, so the
script can be run twice.

The old page showed every seed line as "unchecked". The script stops, and
changes nothing, if a line holds any other state, because the new shape has
no place to keep it.
"""
import json
import os
import sys

DAY = '2026-12-09'
SEED_AUTHOR = {'kind': 'ai-run', 'tool': 'Claude', 'model': None, 'note': 'in a planning session', 'name': None}
NEW_KEYS = ('author', 'written', 'entered', 'versions', 'checks', 'reports')


def moved(line):
    """The seed line in the new shape. Every key it held keeps its value, apart from `state`, which goes."""
    new = {k: v for k, v in line.items() if k != 'state'}
    new['author'] = dict(SEED_AUTHOR)
    new['written'] = DAY
    new['entered'] = DAY
    new['versions'] = [{'n': 1, 'date': DAY, 'author': dict(SEED_AUTHOR), 'reason': None}]
    new['checks'] = []
    new['reports'] = []
    return new


def main(records):
    folder = os.path.join(records, 'lines')
    names = sorted(n for n in os.listdir(folder) if n.endswith('.json'))
    todo = {}
    for name in names:
        path = os.path.join(folder, name)
        with open(path, encoding='utf-8') as f:
            line = json.load(f)
        if all(k in line for k in NEW_KEYS) and 'state' not in line:
            continue
        if line.get('state') != 'unchecked' or any(k in line for k in NEW_KEYS):
            sys.exit(path + ': holds state ' + repr(line.get('state')) + ' or part of the new shape. Nothing was changed.')
        todo[path] = moved(line)
    for path, line in todo.items():
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(line, indent=2, ensure_ascii=False) + '\n')
    print('moved', len(todo), 'of', len(names), 'lines')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
