"""Convert the seed records from YAML to JSON, one file for each record.

Run once, during setup. It needs PyYAML. Nothing else in praxlib does.

Usage: python tools/convert_legacy.py <legacy records dir> <records dir>

What it does:
- Gives every record a permanent id (see src/praxlib/ids.py) and names its file by it.
- Keeps the old name-based id as a name: `slug` on methods, problems and
  lines, `openalex` on fields, `key` on sources.
- Rewrites every pointer from one record to another to use the new ids.
- Splits the field tree into one file for each field.
- Leaves every other value as it was. The five fields for a source's own
  words were empty in the seed records and stay empty.
"""
import glob
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from praxlib.ids import mint  # noqa: E402

SOURCE_WORDS = ('quote', 'conditions_as_written', 'limits_as_written', 'adds_as_written', 'changed_as_written')


def load(path):
    with open(path, encoding='utf-8') as f:
        return yaml.safe_load(f)


def write(records, folder, record):
    os.makedirs(os.path.join(records, folder), exist_ok=True)
    path = os.path.join(records, folder, record['id'] + '.json')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main(legacy, records):
    methods = [load(p) for p in sorted(glob.glob(os.path.join(legacy, 'methods', '*.yml')))]
    problems = [load(p) for p in sorted(glob.glob(os.path.join(legacy, 'problems', '*.yml')))]
    sources = [load(p) for p in sorted(glob.glob(os.path.join(legacy, 'sources', '*', '*.yml')))]
    fields = load(glob.glob(os.path.join(legacy, 'fields', '*.yml'))[0])
    lines = []
    for p in sorted(glob.glob(os.path.join(legacy, 'claims', '**', '*.yml'), recursive=True)):
        key = os.path.relpath(p, os.path.join(legacy, 'claims'))[:-4]
        lines.append((re.sub(r'[^A-Za-z0-9-]+', '-', key), load(p)))

    def ids_for(kind, old):
        return dict(zip(old, mint(records, kind, len(old))))

    mid = ids_for('method', [m['id'] for m in methods])
    pid = ids_for('problem', [p['id'] for p in problems])
    fid = ids_for('field', [f['id'] for f in fields])
    sid = ids_for('source', [s['id'] for s in sources])
    lid = ids_for('line', [slug for slug, _ in lines])

    for m in methods:
        old = m.pop('id')
        write(records, 'methods', {'id': mid[old], 'slug': old, **m})
    for p in problems:
        old = p.pop('id')
        if p.get('broader') is not None:
            p['broader'] = pid[p['broader']]
        write(records, 'problems', {'id': pid[old], 'slug': old, **p})
    for f in fields:
        old = f.pop('id')
        if f.get('broader') is not None:
            f['broader'] = fid[f['broader']]
        write(records, 'fields', {'id': fid[old], 'openalex': old, **f})
    for s in sources:
        old = s.pop('id')
        write(records, 'sources', {'id': sid[old], 'key': old, **s})
    for slug, c in lines:
        for k, pool in (('method', mid), ('broader', mid), ('on', mid), ('problem', pid), ('field', fid), ('of_field', fid), ('source', sid)):
            if c.get(k) is not None:
                c[k] = pool[c[k]]
        # `other` points at a method in these two kinds. In a same-as line it is a name that has no record.
        if c['claim'] in ('variant-of', 'agrees-with'):
            c['other'] = mid[c['other']]
        for e in c.get('evidence', []):
            e['source'] = sid[e['source']]
            for k in SOURCE_WORDS:
                assert e.get(k) is None, (slug, k)
        for k in SOURCE_WORDS:
            assert c.get(k) is None, (slug, k)
        write(records, 'lines', {'id': lid[slug], 'slug': slug, **c})
    print('wrote', len(methods), 'methods;', len(problems), 'problems;', len(fields), 'fields;', len(sources), 'sources;', len(lines), 'lines')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
