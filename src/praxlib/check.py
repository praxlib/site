"""Check praxlib record files.

Two levels. One file is checked against the shape for its kind. A whole
records folder is also checked for things no single file can show: every
pointer leads to a record that exists, every id is in the ledger, and no id
is used twice.

Some rules are checked here because a shape alone cannot say them: a line's
versions run 1, 2, 3 with only the earlier ones holding `was`; a record
marked `made_up` fails unless made-up records are allowed; a real line holds
no report; a same-problem line names two different problems; and a used-with
line does not list its own method in `with`.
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
    'method': {'replaced_by': 'method'},
    'problem': {'broader': 'problem', 'replaced_by': 'problem'},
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


# the claims whose `other` is a record's id, and the kind it must be
OTHER = {'variant-of': 'method', 'agrees-with': 'method', 'same-problem': 'problem'}
MADE_UP = 'is marked made_up: a record made up for a test. Made-up records are checked only with --made-up'


def check_file(path, made_up=False):
    """Return (record, faults) for one record file. `record` is None when the file cannot be read.

    A record marked made_up is a fault unless `made_up` is true."""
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
        faults.extend(version_faults(record))
        faults.extend(statement_faults(record))
        if record.get('reports') and record.get('made_up') is not True:
            faults.append('reports: holds a report, but reporting is not open yet. Only a made-up line may hold one')
    if record.get('made_up') is True and not made_up:
        faults.append(MADE_UP)
    return record, faults


def statements(record):
    """Yield (where, statement) for a line as it stands and for each earlier wording it keeps in `was`."""
    yield '', record
    versions = record.get('versions')
    for n, v in enumerate(versions if isinstance(versions, list) else []):
        if isinstance(v, dict) and isinstance(v.get('was'), dict):
            yield 'versions/' + str(n) + '/was/', v['was']


def statement_faults(record):
    """Faults in what a line says, as it stands and in each earlier version, that its shape cannot show."""
    faults = []
    for at, s in statements(record):
        if s.get('claim') == 'same-problem' and s.get('problem') is not None and s.get('problem') == s.get('other'):
            faults.append(at + 'other: names the same problem as problem. A same-problem line links two different problems')
        if s.get('claim') == 'used-with' and isinstance(s.get('with'), list) and s.get('method') in s['with']:
            faults.append(at + "with: holds the line's own method " + str(s.get('method')) + '. It lists the other methods used with it')
    return faults


def version_faults(record):
    """Faults in a line's versions that its shape cannot show.

    The versions are numbered 1, 2, 3 and so on, oldest first. Every version
    but the last holds `was`, the line as it then stood. The last describes the
    line as it stands, so it holds no `was`. Only the first has no reason."""
    versions = record.get('versions')
    if not isinstance(versions, list):
        return []
    faults = []
    last = len(versions) - 1
    for n, v in enumerate(versions):
        if not isinstance(v, dict):
            continue
        where = 'versions/' + str(n) + ': '
        if v.get('n') != n + 1:
            faults.append(where + 'is numbered ' + str(v.get('n')) + ' but must be ' + str(n + 1) + '. Versions run 1, 2, 3, oldest first')
        if n < last and 'was' not in v:
            faults.append(where + 'is an earlier version, so it must hold was: the line as it then stood')
        if n == last and 'was' in v:
            faults.append(where + 'is the last version, which describes the line as it stands, so it must not hold was')
        if n == 0 and v.get('reason') is not None:
            faults.append(where + 'is the first version, so its reason must be null')
        if n > 0 and v.get('reason') is None:
            faults.append(where + 'replaced an earlier version, so it must give the reason')
    return faults


def long_wordings(record):
    """Faults for a short source wording that runs past six words."""
    faults = []
    for at, statement in statements(record):
        faults.extend(at + f for f in _long_wordings(statement.get('evidence')))
    return faults


def _long_wordings(evidence):
    faults = []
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
        for at, statement in statements(record):
            if at:
                for key, target in POINTERS['line'].items():
                    if statement.get(key) is not None:
                        yield at + key, statement[key], target
            if statement.get('claim') in OTHER and statement.get('other') is not None:
                yield at + 'other', statement['other'], OTHER[statement['claim']]
            if isinstance(statement.get('with'), list):
                for n, w in enumerate(statement['with']):
                    yield at + 'with/' + str(n), w, 'method'
            evidence = statement.get('evidence')
            for n, e in enumerate(evidence if isinstance(evidence, list) else []):
                if isinstance(e, dict) and e.get('source') is not None:
                    yield at + 'evidence/' + str(n) + '/source', e['source'], 'source'


def check_folder(records, made_up=False):
    """Check every record in a records folder. Return (count of files, {path: [faults]}).

    A record marked made_up is a fault unless `made_up` is true."""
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
            record, f = check_file(path, made_up)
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
            elif where == 'replaced_by' and target == record['id']:
                f.append(where + ': points at the record itself')
            elif KIND[target[0]] != kind:
                f.append(where + ': points at ' + target + ', which is a ' + KIND[target[0]] + ' and must be a ' + kind)
        if not f:
            del faults[path]
    return count, faults
