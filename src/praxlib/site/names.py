"""names.json: every recorded name. Written in full in the frame.

A list of {"name", "kind", "id", "field", "line"} (contract, section 2): the
shared name of every method and problem, with no field and no line, and every
name a line records for one, with the field that uses it (or null) and the
line that says so. Search reads it in the reader's browser, so other
capabilities depend on its shape: change it only with the contract.

A method's names come from `name` lines (`name`) and `same-as` lines (`other`,
a name with no record of its own). A problem's come from `problem-name` lines.
A `name` line with no method, which names a field (`of_field`), is left out:
names.json holds the names of methods and problems only.
"""
import json

from . import addresses


def entries(site):
    found = []
    for kind, records in (('method', site.methods), ('problem', site.problems)):
        for rid, r in records.items():
            found.append({'name': r['prefLabel'], 'kind': kind, 'id': rid, 'field': None, 'line': None})
    for lid, l in site.lines.items():
        claim = l['claim']
        if claim == 'name' and l.get('method'):
            found.append({'name': l['name'], 'kind': 'method', 'id': l['method'], 'field': l.get('field'), 'line': lid})
        elif claim == 'same-as':
            found.append({'name': l['other'], 'kind': 'method', 'id': l['method'], 'field': l.get('field'), 'line': lid})
        elif claim == 'problem-name':
            found.append({'name': l['name'], 'kind': 'problem', 'id': l['problem'], 'field': l.get('field'), 'line': lid})
    return sorted(found, key=lambda e: (e['kind'], e['id'], e['line'] or '', e['name']))


def files(site):
    text = json.dumps(entries(site), ensure_ascii=False, indent=1, sort_keys=False)
    yield addresses.NAMES, text + '\n'
