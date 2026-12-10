"""Tests of how search matches the words typed (contract, section 2): an
exact match, a short form, a slip of one letter, a name recorded for more than
one method, and nearby problems.

The rules are in src/praxlib/site/match.mjs, the file the reader's browser
runs. These tests run that same file under Node, with no browser. They are
skipped, and say so, when Node is not on this machine."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

MATCH = Path(__file__).resolve().parent.parent / 'src' / 'praxlib' / 'site' / 'match.mjs'


def node():
    found = shutil.which('node')
    if found:
        return found
    for path in (r'C:\Program Files\nodejs\node.exe',):
        if os.path.isfile(path):
            return path
    return None


NODE = node()
pytestmark = pytest.mark.skipif(NODE is None, reason='Node is not on this machine, so match.mjs cannot be run')

RECORDS = {
    'fields': {'f-1': 'Harbour Studies', 'f-2': 'Bell Studies', 'f-3': 'Orchard Studies'},
    'methods': {
        'm-1': {'label': 'tide smoothing', 'tile': ''},
        'm-2': {'label': 'running average', 'tile': ''},
        'm-3': {'label': 'smoothing', 'tile': ''},
        'm-4': {'label': 'bell sorting', 'tile': ''},
        'm-5': {'label': 'quick bell sorting', 'tile': ''},
        'm-6': {'label': 'Sum-product algorithm', 'tile': ''},
        'm-7': {'label': 'kit', 'tile': ''},
        'm-8': {'label': 'kits', 'tile': ''},
    },
    'problems': {
        'p-1': {'label': "Guess tomorrow's tide", 'tile': '', 'broader': 'p-2'},
        'p-2': {'label': 'Guess a changing level', 'tile': '', 'broader': None},
        'p-3': {'label': 'Count the bells in a tower', 'tile': '', 'broader': None},
    },
}


def entry(name, kind, id_, field=None, line=None):
    return {'name': name, 'kind': kind, 'id': id_, 'field': field, 'line': line}


NAMES = [entry(r['label'], 'method', i) for i, r in RECORDS['methods'].items()] + \
        [entry(r['label'], 'problem', i) for i, r in RECORDS['problems'].items()] + [
    entry('ripple averaging', 'method', 'm-1', 'f-3', 'l-1'),
    entry('RunAvg', 'method', 'm-2', 'f-1', 'l-2'),
    entry('bell order', 'method', 'm-4', 'f-1', 'l-3'),
    entry('bell order', 'method', 'm-5', 'f-2', 'l-4'),
    entry('the swell guess', 'problem', 'p-1', 'f-3', 'l-5'),
    entry('the tower bell count', 'problem', 'p-3', 'f-2', 'l-6'),
]

HARNESS = '''
import {search, how} from %s;
const input = JSON.parse(await new Promise(done => { let s = ''; process.stdin.on('data', d => s += d); process.stdin.on('end', () => done(s)); }));
const out = input.queries.map(q => ({how: input.names.map(n => how(q, n)), search: search(q, input.data.names, input.data.records)}));
process.stdout.write(JSON.stringify(out));
'''


def run(queries, names_for_how=()):
    script = HARNESS % json.dumps(MATCH.as_uri())
    done = subprocess.run([NODE, '--input-type=module', '-e', script], capture_output=True, text=True, encoding='utf-8',
                          input=json.dumps({'queries': queries, 'names': list(names_for_how),
                                            'data': {'names': NAMES, 'records': RECORDS}}))
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def how(typed, name):
    return run([typed], [name])[0]['how'][0]


def found(typed):
    """{(kind, id): how} of everything search shows for the words typed, clashes included."""
    s = run([typed])[0]['search']
    got = {(m['kind'], m['id']): m['how'] for m in s['found']}
    for c in s['clashes']:
        got.update({(m['kind'], m['id']): m['how'] for m in c['methods']})
    return got


# -- an exact match -------------------------------------------------------------

@pytest.mark.parametrize('typed', ['tide smoothing', 'Tide Smoothing', 'TIDE-SMOOTHING', 'tidesmoothing',
                                   '  tide   smoothing ', 'tide - smoothing'])
def test_an_exact_match_ignores_capitals_hyphens_and_spacing(typed):
    assert how(typed, 'tide smoothing') == 'exact'


@pytest.mark.parametrize('typed', ['tide smoothings', 'tide.smoothing', 'tide_smoothing', 'smoothing tide'])
def test_anything_else_is_not_an_exact_match(typed):
    assert how(typed, 'tide smoothing') != 'exact'


def test_nothing_typed_matches_nothing():
    assert how('', 'tide smoothing') is None
    assert how('  - ', 'tide smoothing') is None


# -- a short form ----------------------------------------------------------------

def test_a_short_form_recorded_as_a_name_is_found_as_that_name():
    assert found('RunAvg')[('method', 'm-2')] == 'exact'
    assert found('runavg')[('method', 'm-2')] == 'exact'


def test_the_first_letters_of_the_words_of_a_recorded_name_find_it():
    got = found('RA')
    assert got[('method', 'm-1')] == 'short'    # ripple averaging, a name a field gives it
    assert got[('method', 'm-2')] == 'short'    # running average, its shared name
    assert how('r a', 'ripple averaging') == 'short'
    assert how('TS', 'tide smoothing') == 'short'


def test_a_hyphen_parts_words_for_their_first_letters():
    assert how('SPA', 'Sum-product algorithm') == 'short'


def test_letters_that_are_not_the_first_of_each_word_are_no_short_form():
    assert how('RV', 'ripple averaging') is None
    assert how('R', 'ripple averaging') is None
    assert how('RAX', 'ripple averaging') is None


def test_a_name_of_one_word_has_no_short_form():
    assert how('s', 'smoothing') is None


# -- a slip of one letter -----------------------------------------------------------

@pytest.mark.parametrize('typed,why', [('smoothimg', 'one wrong'), ('smoothng', 'one missing'), ('smoothinng', 'one added'),
                                        ('xmoothing', 'the first wrong'), ('moothing', 'the first missing'),
                                        ('smoothingg', 'one added at the end')])
def test_a_slip_of_one_letter_finds_a_name(typed, why):
    assert how(typed, 'smoothing') == 'slip', why
    assert found(typed)[('method', 'm-3')] == 'slip', why


@pytest.mark.parametrize('typed', ['smoothimgs', 'smthing', 'smoohting'])
def test_two_slips_find_nothing(typed):
    # 'smoohting' swaps two letters: two letters wrong, not one
    assert how(typed, 'smoothing') is None


def test_a_slip_finds_a_name_of_four_letters_or_more_and_no_shorter():
    assert how('kitz', 'kits') == 'slip'     # four letters
    assert how('kat', 'kit') is None         # three letters
    assert how('ki', 'kit') is None
    assert how('kits', 'kit') is None
    assert ('method', 'm-7') not in found('kat')


def test_a_slip_counts_letters_and_ignores_spacing_and_hyphens():
    assert how('tide smoothimg', 'tide smoothing') == 'slip'
    assert how('tide-smothing', 'tide smoothing') == 'slip'


# -- each record once, by its best match ------------------------------------------------

def test_each_record_is_found_once_by_its_best_match():
    s = run(['smoothing'])[0]['search']
    ids = [(m['kind'], m['id']) for m in s['found']]
    assert len(ids) == len(set(ids))
    best = {(m['kind'], m['id']): m for m in s['found']}
    assert best[('method', 'm-3')]['how'] == 'exact' and best[('method', 'm-3')]['shared'] is True


def test_a_match_on_a_name_a_field_gives_says_which_name_and_which_field():
    s = run(['the swell guess'])[0]['search']
    m = [m for m in s['found'] if m['id'] == 'p-1'][0]
    assert (m['name'], m['field'], m['shared'], m['how']) == ('the swell guess', 'f-3', False, 'exact')


# -- a name recorded for more than one method ---------------------------------------------

def test_a_name_recorded_for_two_methods_is_a_clash_holding_both_with_their_fields():
    s = run(['bell order'])[0]['search']
    assert len(s['clashes']) == 1
    c = s['clashes'][0]
    assert sorted((m['id'], m['field']) for m in c['methods']) == [('m-4', 'f-1'), ('m-5', 'f-2')]
    assert not [m for m in s['found'] if m['kind'] == 'method' and m['id'] in ('m-4', 'm-5')]


def test_a_name_of_one_method_is_no_clash():
    assert run(['RunAvg'])[0]['search']['clashes'] == []


# -- nearby problems ---------------------------------------------------------------------

def test_with_no_exact_problem_the_problems_sharing_a_word_and_their_broader_ones_are_near():
    s = run(['tide forecast'])[0]['search']
    assert s['exactProblem'] is False
    assert s['nearby'] == [{'id': 'p-1', 'why': 'word', 'words': ['tide']},
                           {'id': 'p-2', 'why': 'broader', 'of': 'p-1'}]


def test_a_word_shared_with_any_name_of_a_problem_counts():
    near = run(['swell forecast'])[0]['search']['nearby']
    assert [n['id'] for n in near] == ['p-1', 'p-2']


def test_words_of_three_letters_or_fewer_do_not_count():
    assert run(['the tide'])[0]['search']['nearby'] == [{'id': 'p-1', 'why': 'word', 'words': ['tide']},
                                                         {'id': 'p-2', 'why': 'broader', 'of': 'p-1'}]
    assert run(['the a in'])[0]['search']['nearby'] == []
    assert run(['bel tow'])[0]['search']['nearby'] == []


def test_when_none_is_near_the_list_is_empty_so_the_page_says_nothing_near_was_found():
    s = run(['zebra migration'])[0]['search']
    assert s['nearby'] == [] and s['found'] == [] and s['clashes'] == []


def test_an_exact_problem_shows_no_nearby_problems():
    s = run(["guess tomorrow's tide"])[0]['search']
    assert s['exactProblem'] is True and s['nearby'] is None
    # but a problem found only by a slip is not an exact match
    assert run(["guess tomorow's tide"])[0]['search']['nearby'] is not None


def test_a_plain_description_reaches_the_problem_through_nearby():
    near = run(['how many bells are in a tower'])[0]['search']['nearby']
    assert {'id': 'p-3', 'why': 'word', 'words': ['bells', 'tower']} in near
