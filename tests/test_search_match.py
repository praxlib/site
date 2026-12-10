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
import * as match from %s;
const input = JSON.parse(await new Promise(done => { let s = ''; process.stdin.on('data', d => s += d); process.stdin.on('end', () => done(s)); }));
const fix = v => v instanceof Set ? [...v] : v;
const out = input.calls.map(([fn, ...args]) => fix(match[fn](...args.map(a => a && a.__set__ ? new Set(a.__set__) : a))));
process.stdout.write(JSON.stringify(out));
'''


def call(*calls):
    """Run each (function name, argument, ...) in match.mjs under Node; return what each gives."""
    script = HARNESS % json.dumps(MATCH.as_uri())
    done = subprocess.run([NODE, '--input-type=module', '-e', script], capture_output=True, text=True, encoding='utf-8',
                          input=json.dumps({'calls': [list(c) for c in calls]}))
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def run(queries, names_for_how=()):
    calls = [('search', q, NAMES, RECORDS) for q in queries]
    got = call(*calls)
    hows = call(*[('how', q, n) for q in queries for n in names_for_how]) if names_for_how else []
    return [{'search': g, 'how': hows[i * len(names_for_how):(i + 1) * len(names_for_how)]} for i, g in enumerate(got)]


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


# -- the words on pages ----------------------------------------------------------------

def page(kind, id_, content):
    return {'kind': kind, 'id': id_, 'content': content}


PAGES = [
    page('method', 'm-1', 'M1tide smoothing. The tide guess. Sources from 2001.'),
    page('method', 'm-6', 'Sp Sum-product algorithm. Used for decoding in Harbour Studies.'),
    page('method', 'm-2', 'M6 running average. An algorithm for the weather.'),
    page('problem', 'p-3', 'Count the bells in a tower. The weather near the tower.'),
]


def matches(typed, shown=(), pages=PAGES):
    got = call(('pageMatches', typed, pages, {'__set__': list(shown)}, RECORDS))[0]
    return [(p['kind'], p['id'], p['words']) for p in got]


def test_common_words_and_words_of_three_letters_or_fewer_do_not_count_on_pages():
    assert call(('meaningful', 'predict the weather'), ('meaningful', 'how many bells are in a tower'),
                ('meaningful', 'the a of with which'))[:3] == [['predict', 'weather'], ['bells', 'tower'], []]


def test_a_page_is_found_only_when_it_holds_every_meaningful_word():
    assert matches('predict the weather') == []          # no page holds "predict"
    assert matches('the tower weather') == [('problem', 'p-3', ['tower', 'weather'])]


def test_with_no_meaningful_word_nothing_is_found_on_pages():
    assert matches('the') == []
    assert matches('with them') == []
    assert matches('min sum') == []


def test_a_page_shown_above_is_not_shown_again():
    assert matches('the weather', shown=['problem p-3']) == [('method', 'm-2', ['weather'])]


def test_tile_letters_run_into_a_name_are_no_word_of_it():
    # the page text runs the tile into the name ("M1tide"), so "tide" is found only where the page says it apart
    assert matches('tide guess') == [('method', 'm-1', ['tide', 'guess'])]


def view(typed, pages=(), **options):
    return call(('view', typed, NAMES, RECORDS, list(pages), options))[0]


def shown_ids(v):
    ids = []
    for c in v['clashes']:
        ids += [(r['kind'], r['id']) for r in c['results']]
    for part in ('found', 'nearby', 'onPages'):
        if v[part]:
            ids += [(r['kind'], r['id']) for r in v[part]['results']]
    return ids


# 1. In no order of rank: A to Z by shared name, whatever order the search tool gives
def test_page_results_are_listed_a_to_z_by_name_and_say_so():
    for pages in (PAGES, list(reversed(PAGES))):
        assert matches('the weather', pages=pages) == [('problem', 'p-3', ['weather']), ('method', 'm-2', ['weather'])]
    v = view('the weather', list(reversed(PAGES)))
    assert [r['id'] for r in v['onPages']['results']] == ['p-3', 'm-2']   # Count the bells..., running average
    assert 'A to Z by name, in no order of rank' in v['onPages']['says']
    assert all('“weather”' in r['sub'] for r in v['onPages']['results'])


# 2. Words left out of the search of page words are named
def test_words_left_out_of_the_page_search_are_named_in_the_heading_and_why():
    v = view('sum product', PAGES)
    assert v['onPages']['heading'] == 'Found in the words on pages, for “product” only'
    assert '“sum” has three letters or fewer' in v['onPages']['says']
    assert 'It was not searched for in the words on pages, only in names.' in v['onPages']['says']
    v = view('the weather', PAGES)
    assert '“the”' in v['onPages']['says'] and v['onPages']['heading'].endswith('only')
    v = view('tower', PAGES)
    assert not v['onPages']
    v = view('weather', PAGES)
    assert v['onPages']['heading'] == 'Found in the words on pages' and 'only in names' not in v['onPages']['says']


def test_the_none_part_says_when_no_word_was_searched_on_pages():
    v = view('min sum', PAGES)
    assert v['none'] and 'Nothing near' in v['none']['strong']
    said = v['none']['says']
    assert '“min” and “sum” have three letters or fewer' in said
    assert 'Neither word was searched for in the words on pages' in said and 'does not mean no method exists' in said
    assert '“which” is a common word' in view('which', PAGES)['none']['says']


# 3. A word in the record's own name is said so, and those come first
def test_a_word_in_the_records_own_name_is_said_so_and_listed_first():
    got = call(('pageMatches', 'algorithm', PAGES, {'__set__': []}, RECORDS))[0]
    assert [(p['id'], p['inName']) for p in got] == [('m-6', True), ('m-2', False)]
    v = view('algorithm', PAGES)
    subs = {r['id']: r['sub'] for r in v['onPages']['results']}
    assert subs['m-6'].startswith('Its name holds the word') and subs['m-2'].startswith('Its page holds the word')
    assert 'come first' in v['onPages']['says']


# 4. Hyphens part words as spacing does, and words are shown as typed
def test_a_hyphenated_search_finds_what_the_spaced_one_does_and_shows_the_words_as_typed():
    assert [m[:2] for m in matches('Tide-Smoothing guess')] == [m[:2] for m in matches('tide smoothing guess')]
    assert matches('Tide-Guess') == [('method', 'm-1', ['Tide', 'Guess'])]
    assert matches('sum-product decoding') == [('method', 'm-6', ['product', 'decoding'])]
    assert call(('meaningful', 'differences-in-differences'))[0] == ['differences']


# 5. More found than read
def test_when_more_pages_were_found_than_read_it_says_so():
    assert 'More pages were found than are listed here' in view('weather', PAGES, more=True)['onPages']['says']
    assert 'More pages' not in view('weather', PAGES)['onPages']['says']


# 6. When the page search cannot run
def test_when_the_page_search_cannot_run_it_says_only_names_were_searched():
    v = view('zebra migration', PAGES, failed=True)
    assert 'Nothing near' not in v['none']['strong']
    assert v['pagesSearch']['state'] == 'failed' and 'only names were searched' in v['pagesSearch']['says']
    v = view('smoothing', PAGES, failed=True)
    assert v['found'] and not v['onPages'] and 'only names were searched' in v['pagesSearch']['says']
    assert view('smoothing', PAGES)['pagesSearch'] is None


# -- how the search of the words on pages stands: searching, arrived, failed --------------------

def test_while_the_page_search_is_still_going_it_says_so_and_nothing_claims_nothing_was_found():
    for typed in ('zebra migration', 'smoothing', 'the weather'):
        v = view(typed, PAGES, state='searching')
        assert v['finished'] is False
        assert v['none'] is None, typed + ': the none part shows while the search is unfinished'
        assert v['onPages'] is None
        assert v['pagesSearch']['state'] == 'searching'
        assert v['pagesSearch']['says'].startswith('Still searching the words on pages for')
        assert 'retry' not in v['pagesSearch']
    # results found by name are there at once
    assert view('smoothing', PAGES, state='searching')['found']


def test_when_the_page_search_arrives_its_results_replace_the_searching_words():
    v = view('the weather', PAGES, state='done')
    assert v['finished'] is True and v['pagesSearch'] is None
    assert [r['id'] for r in v['onPages']['results']] == ['p-3', 'm-2']
    v = view('zebra migration', PAGES, state='done')
    assert v['none']['strong'].startswith('Nothing near') and v['pagesSearch'] is None


def test_when_the_page_search_fails_after_its_tries_it_says_so_and_offers_to_try_again():
    v = view('zebra migration', PAGES, state='failed')
    assert v['finished'] is True
    assert v['pagesSearch'] == {'state': 'failed', 'heading': 'The words on pages', 'retry': 'Try again',
                                'says': 'The words on pages could not be searched, so only names were searched.'}
    assert v['none']['strong'] == 'Nothing was found by name for “zebra migration”.'
    assert 'does not mean no method exists' in v['none']['says']


def test_when_no_word_is_searched_on_pages_there_is_nothing_to_wait_for():
    v = view('min sum', PAGES, state='searching')
    assert v['finished'] is True and v['pagesSearch'] is None
    assert v['none'] and 'Neither word was searched for' in v['none']['says']


RETRY = """
import {withRetries, RETRY_WAITS} from %s;
const waited = [];
const sleep = ms => { waited.push(ms); return Promise.resolve(); };
const failing = n => { let i = 0; return async () => { if (i++ < n) throw new Error('piece ' + i + ' did not load'); return 'answer'; }; };
const out = {waits: RETRY_WAITS};
for (const n of [0, 1, 3, RETRY_WAITS.length, RETRY_WAITS.length + 1]) {
  waited.length = 0;
  const got = await withRetries(failing(n), sleep);
  out[n] = {got, waited: [...waited]};
}
process.stdout.write(JSON.stringify(out));
"""


def test_a_piece_that_fails_to_load_is_tried_again_after_short_growing_waits():
    done = subprocess.run([NODE, '--input-type=module', '-e', RETRY % json.dumps(MATCH.as_uri())],
                          capture_output=True, text=True, encoding='utf-8')
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    waits = out['waits']
    assert len(waits) >= 2 and waits == sorted(waits) and waits[0] < waits[-1] and sum(waits) <= 15000
    assert out['0'] == {'got': {'ok': True, 'value': 'answer', 'tries': 1}, 'waited': []}
    assert out['1'] == {'got': {'ok': True, 'value': 'answer', 'tries': 2}, 'waited': waits[:1]}
    assert out['3']['got']['ok'] is True and out['3']['waited'] == waits[:3]
    n = str(len(waits))
    assert out[n]['got']['ok'] is True and out[n]['waited'] == waits
    failed = out[str(len(waits) + 1)]
    assert failed['got']['ok'] is False and failed['got']['tries'] == len(waits) + 1 and failed['waited'] == waits
    assert 'did not load' in failed['got']['error']


def test_a_page_found_by_name_or_nearby_is_not_listed_again_under_page_words():
    v = view('tower', PAGES)    # p-3 is near by the word "tower" and its page holds it
    ids = shown_ids(v)
    assert len(ids) == len(set(ids)) and ('problem', 'p-3') in ids
    assert not v['onPages']


# -- the none part ----------------------------------------------------------------------

def test_none_is_shown_only_when_nothing_at_all_is_shown():
    v = view('zebra migration', PAGES)
    assert v['none'] and 'does not mean no method exists' in v['none']['says']
    assert not v['clashes'] and not v['found'] and not v['nearby'] and not v['onPages']
    for typed in ('smoothing', 'RunAvg', 'bell order', 'tide forecast', 'the weather'):
        v = view(typed, PAGES)
        assert shown_ids(v), typed
        assert v['none'] is None, typed + ' shows results and the none part'


# -- found problems are not nearby ----------------------------------------------------------

def test_a_problem_found_by_a_name_is_not_listed_again_as_nearby():
    s = run(["guess tomorrows tide"])[0]["search"]       # a slip of one letter: no apostrophe
    assert [m['id'] for m in s['found'] if m['kind'] == 'problem'] == ['p-1']
    assert 'p-1' not in [n['id'] for n in s['nearby']]
    v = view("guess tomorrows tide")
    ids = shown_ids(v)
    assert len(ids) == len(set(ids))


# -- the words of a match ---------------------------------------------------------------------

def found_words(m, typed='x'):
    return call(('foundWords', m, typed, RECORDS['fields']))[0]


def test_an_exact_match_on_a_name_with_no_field_says_no_field_is_recorded():
    said = found_words({'how': 'exact', 'name': 'min-sum algorithm', 'field': None, 'line': 'l-9', 'shared': False})
    assert said['matched'] is True
    assert '\u201cmin-sum algorithm\u201d' in said['words'] and 'no field recorded' in said['words']
    assert 'Also called' not in said['words']


def test_the_words_of_a_match_name_the_name_and_its_field():
    said = found_words({'how': 'exact', 'name': 'the swell guess', 'field': 'f-3', 'line': 'l-5', 'shared': False})
    assert said == {'words': 'Called \u201cthe swell guess\u201d in Orchard Studies. Found by that name.', 'matched': True}
    said = found_words({'how': 'short', 'name': 'ripple averaging', 'field': 'f-3', 'line': 'l-1', 'shared': False}, 'RA')
    assert said['matched'] and 'Orchard Studies' in said['words'] and '\u201cRA\u201d' in said['words']
    said = found_words({'how': 'slip', 'name': 'smoothing', 'field': None, 'line': None, 'shared': True})
    assert said['matched'] is False


# -- the note under the results ------------------------------------------------------------------

def test_the_note_on_lines_says_what_the_records_hold():
    all_ai = call(('linesNote', {'lines': 30, 'by': {'ai-run': 30}, 'checked': 0}))[0]
    assert 'Every one of the 30 lines so far was written by an AI run.' in all_ai
    assert 'Nothing has checked any of them yet.' in all_ai
    mixed = call(('linesNote', {'lines': 28, 'by': {'ai-run': 26, 'person-in-field': 1, 'person-with-ai': 1}, 'checked': 1}))[0]
    assert 'Of the 28 lines so far, 26 were written by an AI run' in mixed
    assert '1 was written by a person in the field' in mixed
    assert '1 of them has been checked' in mixed and 'Every one' not in mixed
    assert call(('linesNote', {'lines': 0, 'by': {}, 'checked': 0}))[0] is None


def test_the_note_is_shown_only_under_results():
    records = dict(RECORDS, lines={'lines': 2, 'by': {'ai-run': 2}, 'checked': 0})
    shown = call(('view', 'smoothing', NAMES, records, []))[0]
    assert shown['note'] and 'AI run' in shown['note']
    assert call(('view', 'zebra', NAMES, records, []))[0]['note'] is None
