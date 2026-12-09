"""Check praxlib record files.

Two levels. One file is checked against the shape for its kind. A whole
records folder is also checked for things no single file can show: every
pointer leads to a record that exists, every id is in the ledger, and no id
is used twice.
"""
import json
import os
from importlib import resources

from jsonschema import Draft202012Validator

from .ids import LEDGER, PATTERN, read_ledger

KIND = {'m': 'method', 'p': 'problem', 'f': 'field', 's': 'source', 'l': 'line'}
FOLDER = {'method': 'methods', 'problem': 'problems', 'field': 'fields', 'source': 'sources', 'line': 'lines'}
# where one record points at another: key -> the kind it must point at
POINTERS = {
    'problem': {'broader': 'problem'},
    'field': {'broader': 'field'},
    'line': {'method': 'method', 'broader': 'method', 'on': 'method', 'problem': 'problem', 'field': 'field', 'of_field': 'field', 'source': 'source'},
}
# a name, term or label as the source writes it: six words at most
SHORT_WORDINGS = ('name_as_written', 'field_as_written', 'combined_with_as_written')
MOST_WORDS = 6
_validators = {}


def validator(kind):
    if kind not in _validators:
        text = resources.files('praxlib').joinpath('shapes', kind + '.schema.json').read_text(encoding='utf-8')
        _validators[kind] = Draft202012Validator(json.loads(text))
    return _validators[kind]


def check_file(path):
    """Return (record, faults) for one record file. `record` is None when the file cannot be read."""
    name = os.path.basename(path)
    try:
        with open(path, encoding='utf-8') as f:
            record = json.load(f)
    except (OSError, ValueError) as e:
        return None, ['cannot be read as JSON: ' + str(e)]
    if not isinstance(record, dict):
        return None, ['is not a JSON object']
    rid = record.get('id')
    if not isinstance(rid, str) or not PATTERN.match(rid):
        return record, ['has no valid id. An id looks like m-4k7q2x']
    faults = []
    if name != rid + '.json':
        faults.append('is named ' + name + ' but its id is ' + rid + '. The file must be named ' + rid + '.json')
    kind = KIND[rid[0]]
    for e in sorted(validator(kind).iter_errors(record), key=lambda e: list(map(str, e.path))):
        where = '/'.join(map(str, e.path)) or 'the record'
        faults.append(where + ': ' + e.message)
    if kind == 'line':
        faults.extend(long_wordings(record))
    return record, faults


def long_wordings(record):
    """Faults for a short source wording that runs past six words."""
    faults = []
    evidence = record.get('evidence')
    for n, e in enumerate(evidence if isinstance(evidence, list) else []):
        for key in SHORT_WORDINGS:
            value = e.get(key) if isinstance(e, dict) else None
            if isinstance(value, str) and len(value.split()) > MOST_WORDS:
                faults.append('evidence/' + str(n) + '/' + key + ': holds ' + str(len(value.split())) + ' words. A name, term or label from a source may be ' + str(MOST_WORDS) + ' words at most')
    return faults


def pointers(record):
    """Yield (where, id, kind it must be) for every pointer in a record."""
    kind = KIND[record['id'][0]]
    for key, target in POINTERS.get(kind, {}).items():
        if record.get(key) is not None:
            yield key, record[key], target
    if kind == 'line':
        if record.get('claim') in ('variant-of', 'agrees-with') and record.get('other') is not None:
            yield 'other', record['other'], 'method'
        for n, e in enumerate(record.get('evidence') or []):
            if isinstance(e, dict) and e.get('source') is not None:
                yield 'evidence/' + str(n) + '/source', e['source'], 'source'


def check_folder(records):
    """Check every record in a records folder. Return (count of files, {path: [faults]})."""
    faults = {}
    seen = {}
    good = {}
    count = 0
    for kind, folder in FOLDER.items():
        d = os.path.join(records, folder)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if not name.endswith('.json'):
                continue
            count += 1
            path = os.path.join(d, name)
            record, f = check_file(path)
            if record is not None and isinstance(record.get('id'), str) and PATTERN.match(record['id']):
                rid = record['id']
                if KIND[rid[0]] != kind:
                    f.append('is a ' + KIND[rid[0]] + ' by its id but sits in ' + folder)
                if rid in seen:
                    f.append('uses id ' + rid + ', which ' + seen[rid] + ' also uses')
                else:
                    seen[rid] = path
                    good[path] = record
            if f:
                faults[path] = f
    ledger = read_ledger(records)
    ledger_path = os.path.join(records, LEDGER)
    lf = []
    if len(set(ledger)) != len(ledger):
        lf.append('lists an id more than once')
    tails = [i[2:] for i in ledger]
    if len(set(tails)) != len(tails):
        lf.append('holds two ids with the same six characters')
    for i in ledger:
        if not PATTERN.match(i):
            lf.append('holds ' + i + ', which is not a valid id')
    if lf:
        faults[ledger_path] = lf
    given = set(ledger)
    for path, record in good.items():
        f = faults.setdefault(path, [])
        if record['id'] not in given:
            f.append('has id ' + record['id'] + ', which is not in ' + LEDGER)
        for where, target, kind in pointers(record):
            if not isinstance(target, str) or target not in seen:
                f.append(where + ': points at ' + str(target) + ', which is not a record here')
            elif KIND[target[0]] != kind:
                f.append(where + ': points at ' + target + ', which is a ' + KIND[target[0]] + ' and must be a ' + kind)
        if not f:
            del faults[path]
    return count, faults
