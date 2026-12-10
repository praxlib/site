"""Tests of the record shapes of section 1 of contracts/slice-1.md, and of the
checker's rules for what a shape alone cannot say.

Every record here is made up for the test.
"""
import copy
import json
import os
import subprocess
import sys

import pytest

from praxlib import cli
from praxlib.check import check_file, check_folder
from praxlib.ids import PATTERN, read_ledger

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_SET = os.path.join(ROOT, 'checks', 'records')
DAY = '2026-12-09'
AI = {'kind': 'ai-run', 'tool': 'Claude', 'model': None, 'note': 'in a planning session', 'name': None}
# fixed ids for records made up here, in a ledger of their own
IDS = {'m1': 'm-2a2a2a', 'm2': 'm-2b2b2b', 'm3': 'm-2c2c2c', 'p1': 'p-3a3a3a', 'p2': 'p-3b3b3b',
       'f1': 'f-4a4a4a', 's1': 's-5a5a5a', 'l1': 'l-6a6a6a'}


def put(records, folder, record):
    os.makedirs(os.path.join(records, folder), exist_ok=True)
    path = os.path.join(records, folder, record['id'] + '.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(record, f)
    return path


def evidence(**more):
    e = {'source': IDS['s1'], 'where': 'Section 1', 'support': 'stated', 'quote': None, 'runs': [], 'quote_found': None, 'reviewed_by': None}
    e.update(more)
    return e


def a_line(**body):
    line = {'id': IDS['l1'], 'slug': 'made-up-line', 'claim': 'used-in', 'method': IDS['m1'], 'field': IDS['f1'], 'problem': IDS['p1'],
            'evidence': [evidence()], 'author': dict(AI), 'written': DAY, 'entered': DAY,
            'versions': [{'n': 1, 'date': DAY, 'author': dict(AI), 'reason': None}], 'checks': [], 'reports': []}
    line.update(body)
    return line


def a_method(key, **more):
    m = {'id': IDS[key], 'slug': 'made-up-' + key, 'symbol': 'Mu', 'level': 'method', 'prefLabel': 'made-up method ' + key,
         'definition': 'A method made up for a test.', 'carried_out_by': 'calculation'}
    m.update(more)
    return m


def a_problem(key, **more):
    p = {'id': IDS[key], 'slug': 'made-up-' + key, 'prefLabel': 'A made-up problem', 'given': 'Nothing.', 'wanted': 'Nothing.', 'aim': 'check'}
    p.update(more)
    return p


def records(tmp, line=None, methods=None, problems=None):
    """A small records folder. Returns the path of the line."""
    tmp = str(tmp)
    os.makedirs(tmp, exist_ok=True)
    with open(os.path.join(tmp, 'ids.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(IDS.values()) + '\n')
    for m in methods or [a_method('m1'), a_method('m2'), a_method('m3')]:
        put(tmp, 'methods', m)
    for p in problems or [a_problem('p1'), a_problem('p2')]:
        put(tmp, 'problems', p)
    put(tmp, 'fields', {'id': IDS['f1'], 'openalex': 'fields/0', 'prefLabel': 'Made-up Studies'})
    put(tmp, 'sources', {'id': IDS['s1'], 'key': 'url:https://example.org/made-up', 'kind': 'guide', 'title': 'A made-up guide',
                         'authors': 'Nobody', 'year': 2026, 'link': 'https://example.org/made-up'})
    return put(tmp, 'lines', line or a_line())


def line_faults(tmp, line, made_up=False):
    """Every fault the checker finds in the line, alone and in a folder."""
    path = records(tmp, line)
    _, faults = check_folder(str(tmp), made_up)
    return faults.get(path, [])


def test_a_right_set_in_the_new_shape_has_no_faults(tmp_path):
    records(tmp_path)
    assert check_folder(str(tmp_path)) == (8, {})


# Line: state removed; author, written, entered, versions, checks and reports required

@pytest.mark.parametrize('key', ['author', 'written', 'entered', 'versions', 'checks', 'reports'])
def test_a_line_without_each_new_key_is_a_fault(tmp_path, key):
    line = a_line()
    del line[key]
    assert any(key in f for f in line_faults(tmp_path, line))


def test_a_line_with_a_state_is_a_fault(tmp_path):
    assert any('state' in f for f in line_faults(tmp_path, a_line(state='unchecked')))


@pytest.mark.parametrize('key,value', [('runs', [{'run': 1}]), ('quote_found', True), ('reviewed_by', 'Someone')])
def test_the_older_evidence_keys_stay_in_the_shape_but_empty(tmp_path, key, value):
    assert line_faults(tmp_path / 'empty', a_line()) == []
    line = a_line(evidence=[evidence(**{key: value})])
    assert any(key in f for f in line_faults(tmp_path / 'full', line))


@pytest.mark.parametrize('kind', ['ai-run', 'person-with-ai', 'person-in-field'])
def test_each_kind_of_author_is_allowed(tmp_path, kind):
    author = {'kind': kind, 'tool': None, 'model': None, 'note': None, 'name': 'A made-up person'}
    assert line_faults(tmp_path, a_line(author=author)) == []


def test_an_author_of_another_kind_or_missing_a_key_is_a_fault(tmp_path):
    assert line_faults(tmp_path / 'kind', a_line(author=dict(AI, kind='person'))) != []
    author = dict(AI)
    del author['name']
    assert any('name' in f for f in line_faults(tmp_path / 'key', a_line(author=author)))


@pytest.mark.parametrize('date', ['9 December 2026', '2026-12-9', '2026-13-01', '20261209'])
def test_a_date_not_written_as_2026_12_09_is_a_fault(tmp_path, date):
    assert any('written' in f for f in line_faults(tmp_path, a_line(written=date)))


def test_versions_are_never_empty(tmp_path):
    assert any('versions' in f for f in line_faults(tmp_path, a_line(versions=[])))


def two_versions():
    line = a_line()
    was = {k: copy.deepcopy(v) for k, v in line.items() if k not in ('id', 'slug', 'author', 'written', 'entered', 'versions', 'checks', 'reports')}
    was['evidence'] = [evidence(where='Section 9')]
    line['versions'] = [{'n': 1, 'date': '2026-12-01', 'author': dict(AI), 'reason': None, 'was': was},
                        {'n': 2, 'date': DAY, 'author': dict(AI), 'reason': 'A better place in the source.'}]
    return line


def test_a_line_with_two_versions_is_right(tmp_path):
    assert line_faults(tmp_path, two_versions()) == []


def test_versions_run_1_2_3(tmp_path):
    line = two_versions()
    line['versions'][1]['n'] = 3
    assert any('numbered 3 but must be 2' in f for f in line_faults(tmp_path / 'gap', line))
    line = a_line()
    line['versions'][0]['n'] = 2
    assert any('numbered 2 but must be 1' in f for f in line_faults(tmp_path / 'start', line))


def test_only_the_earlier_versions_hold_was(tmp_path):
    line = two_versions()
    del line['versions'][0]['was']
    assert any('earlier version' in f for f in line_faults(tmp_path / 'missing', line))
    line = two_versions()
    line['versions'][1]['was'] = copy.deepcopy(line['versions'][0]['was'])
    assert any('last version' in f for f in line_faults(tmp_path / 'last', line))


def test_only_the_first_version_has_no_reason(tmp_path):
    line = two_versions()
    line['versions'][0]['reason'] = 'There was nothing before it.'
    assert any('first version' in f for f in line_faults(tmp_path / 'first', line))
    line = two_versions()
    line['versions'][1]['reason'] = None
    assert any('give the reason' in f for f in line_faults(tmp_path / 'later', line))


@pytest.mark.parametrize('key', ['id', 'slug', 'author', 'written', 'entered', 'versions', 'checks', 'reports', 'state'])
def test_was_holds_no_key_outside_the_line_as_it_stood(tmp_path, key):
    line = two_versions()
    line['versions'][0]['was'][key] = copy.deepcopy(line.get(key, 'unchecked'))
    assert any(key in f for f in line_faults(tmp_path, line))


def test_was_keeps_the_claim_and_the_evidence(tmp_path):
    for key in ('claim', 'evidence'):
        line = two_versions()
        del line['versions'][0]['was'][key]
        assert any(key in f for f in line_faults(tmp_path / key, line)), key


def test_the_pointers_and_source_words_in_was_are_checked(tmp_path):
    line = two_versions()
    line['versions'][0]['was']['method'] = 'm-9z9z9z'
    assert any('versions/0/was/method' in f and 'm-9z9z9z' in f for f in line_faults(tmp_path / 'pointer', line))
    line = two_versions()
    line['versions'][0]['was']['evidence'][0]['quote'] = 'words that stand in for a source'
    assert any('quote' in f for f in line_faults(tmp_path / 'quote', line))
    line = two_versions()
    line['versions'][0]['was']['evidence'][0]['name_as_written'] = 'one two three four five six seven'
    assert any('versions/0/was/evidence/0/name_as_written' in f for f in line_faults(tmp_path / 'words', line))


@pytest.mark.parametrize('kind', ['ai-runs-agree', 'source-words-found', 'person-in-field', 'kept-after-challenge'])
def test_each_kind_of_check_is_allowed(tmp_path, kind):
    check = {'kind': kind, 'date': DAY, 'by': None, 'note': None}
    assert line_faults(tmp_path / 'none', a_line(checks=[check])) == []
    check['by'] = {'kind': 'person-in-field', 'tool': None, 'model': None, 'note': None, 'name': 'A made-up person'}
    assert line_faults(tmp_path / 'by', a_line(checks=[check])) == []


def test_a_check_of_another_kind_or_missing_a_key_is_a_fault(tmp_path):
    assert line_faults(tmp_path / 'kind', a_line(checks=[{'kind': 'looked-at', 'date': DAY, 'by': None, 'note': None}])) != []
    assert any('by' in f for f in line_faults(tmp_path / 'key', a_line(checks=[{'kind': 'ai-runs-agree', 'date': DAY, 'note': None}])))


@pytest.mark.parametrize('kind', ['unclear', 'wrong'])
def test_each_kind_of_report_is_allowed_on_a_made_up_line(tmp_path, kind):
    line = a_line(made_up=True, reports=[{'kind': kind, 'date': DAY, 'reason': 'Made up for a test.'}])
    assert line_faults(tmp_path, line, made_up=True) == []


def test_a_report_of_another_kind_is_a_fault(tmp_path):
    line = a_line(made_up=True, reports=[{'kind': 'liked', 'date': DAY, 'reason': None}])
    assert line_faults(tmp_path, line, made_up=True) != []


@pytest.mark.parametrize('kind', ['unclear', 'wrong'])
def test_a_real_line_with_a_report_is_a_fault(tmp_path, kind):
    """The contract: reports is empty on every real line."""
    line = a_line(reports=[{'kind': kind, 'date': DAY, 'reason': 'Made up for a test.'}])
    assert any(f.startswith('reports:') for f in line_faults(tmp_path / 'plain', line))
    assert any(f.startswith('reports:') for f in line_faults(tmp_path / 'flag', line, made_up=True))
    assert line_faults(tmp_path / 'empty', a_line(reports=[])) == []


# The three new claims

def test_a_problem_name_line(tmp_path):
    line = a_line(claim='problem-name', name='the made-up guess')
    del line['method']
    assert line_faults(tmp_path / 'right', line) == []
    for key in ('problem', 'field', 'name'):
        wrong = dict(line)
        del wrong[key]
        assert any(key in f for f in line_faults(tmp_path / key, wrong)), key
    assert any('field' in f for f in line_faults(tmp_path / 'null', dict(line, field=None)))


def test_a_same_problem_line_points_at_another_problem(tmp_path):
    line = a_line(claim='same-problem', other=IDS['p2'])
    for key in ('method', 'field'):
        del line[key]
    assert line_faults(tmp_path / 'right', line) == []
    assert line_faults(tmp_path / 'method', dict(line, other=IDS['m2'])) != []
    assert any('other' in f and 'p-9z9z9z' in f for f in line_faults(tmp_path / 'none', dict(line, other='p-9z9z9z')))
    wrong = dict(line)
    del wrong['other']
    assert any('other' in f for f in line_faults(tmp_path / 'missing', wrong))


def test_a_same_problem_line_does_not_name_the_same_problem_twice(tmp_path):
    line = a_line(claim='same-problem', other=IDS['p1'])
    for key in ('method', 'field'):
        del line[key]
    assert any('same problem' in f for f in line_faults(tmp_path / 'now', line))
    line = two_versions()
    was = line['versions'][0]['was']
    was.update(claim='same-problem', other=was['problem'])
    for key in ('method', 'field'):
        del was[key]
    assert any(f.startswith('versions/0/was/other') for f in line_faults(tmp_path / 'was', line))


def test_a_used_with_line_points_at_every_method_in_with(tmp_path):
    line = a_line(claim='used-with', **{'with': [IDS['m2'], IDS['m3']]})
    assert line_faults(tmp_path / 'right', line) == []
    assert line_faults(tmp_path / 'empty', dict(line, **{'with': []})) != []
    assert line_faults(tmp_path / 'kind', dict(line, **{'with': [IDS['p2']]})) != []
    assert any('with/1' in f and 'm-9z9z9z' in f for f in line_faults(tmp_path / 'none', dict(line, **{'with': [IDS['m2'], 'm-9z9z9z']})))
    for key in ('method', 'with', 'problem', 'field'):
        wrong = dict(line)
        del wrong[key]
        assert any(key in f for f in line_faults(tmp_path / key, wrong)), key
    assert any('field' in f for f in line_faults(tmp_path / 'null', dict(line, field=None)))


def test_a_used_with_line_does_not_list_its_own_method_in_with(tmp_path):
    line = a_line(claim='used-with', **{'with': [IDS['m2'], IDS['m1']]})
    assert any(f.startswith('with:') and IDS['m1'] in f for f in line_faults(tmp_path, line))


def test_combined_with_stays_beside_used_with(tmp_path):
    line = a_line(evidence=[evidence(combined_with='another made-up method', combined_with_as_written='another method')])
    assert line_faults(tmp_path, line) == []


@pytest.mark.parametrize('field', ['quote', 'conditions_as_written', 'limits_as_written', 'adds_as_written', 'changed_as_written'])
def test_the_source_word_fields_hold_no_value(tmp_path, field):
    assert any(field in f for f in line_faults(tmp_path, a_line(evidence=[evidence(**{field: 'words that stand in for a source'})])))


# Method and problem: replaced_by

@pytest.mark.parametrize('kind,other', [('m', 'm2'), ('p', 'p2')])
def test_replaced_by_is_null_or_points_at_a_record_of_the_same_kind(tmp_path, kind, other):
    def faults(name, value):
        folder = tmp_path / name
        if kind == 'm':
            path = os.path.join(str(folder), 'methods', IDS['m1'] + '.json')
            records(folder, methods=[a_method('m1', replaced_by=value), a_method('m2'), a_method('m3')])
        else:
            path = os.path.join(str(folder), 'problems', IDS['p1'] + '.json')
            records(folder, problems=[a_problem('p1', replaced_by=value), a_problem('p2')])
        return check_folder(str(folder))[1].get(path, [])
    assert faults('null', None) == []
    assert faults('other', IDS[other]) == []
    assert any('replaced_by' in f for f in faults('none', kind + '-9z9z9z'))
    assert any('replaced_by' in f for f in faults('kind', IDS['f1']))
    assert any('itself' in f for f in faults('self', IDS[kind + '1']))


# Made-up records

def test_a_made_up_record_fails_unless_made_up_records_are_allowed(tmp_path, capsys):
    path = records(tmp_path, a_line(made_up=True))
    assert any('made_up' in f for f in check_file(path)[1])
    assert check_file(path, made_up=True)[1] == []
    assert path in check_folder(str(tmp_path))[1]
    assert check_folder(str(tmp_path), made_up=True) == (8, {})
    assert cli.main(['check', str(tmp_path)]) == 1
    assert cli.main(['check', '--made-up', str(tmp_path)]) == 0
    assert cli.main(['check', str(tmp_path), '--made-up']) == 0
    assert '8 records checked; 0 faults' in capsys.readouterr().out


@pytest.mark.parametrize('folder,record', [
    ('methods', lambda: a_method('m1', made_up=True)),
    ('problems', lambda: a_problem('p1', made_up=True)),
    ('fields', lambda: {'id': IDS['f1'], 'openalex': 'fields/0', 'prefLabel': 'Made-up Studies', 'made_up': True}),
    ('sources', lambda: {'id': IDS['s1'], 'key': 'x', 'kind': 'guide', 'title': 'Made up', 'authors': 'Nobody', 'year': 2026, 'link': 'https://example.org/', 'made_up': True}),
])
def test_every_kind_of_record_may_be_marked_made_up(tmp_path, folder, record):
    path = put(str(tmp_path), folder, record())
    assert check_file(path, made_up=True)[1] == []
    assert any('made_up' in f for f in check_file(path)[1])


# The test set in checks/records

def load_test_set():
    out = {}
    for folder in ('methods', 'problems', 'fields', 'sources', 'lines'):
        for name in sorted(os.listdir(os.path.join(TEST_SET, folder))):
            with open(os.path.join(TEST_SET, folder, name), encoding='utf-8') as f:
                r = json.load(f)
            out[r['id']] = r
    return out


def test_the_test_set_has_no_faults_with_made_up_and_fails_without():
    count, faults = check_folder(TEST_SET, made_up=True)
    assert count > 0 and faults == {}
    _, faults = check_folder(TEST_SET)
    assert len(faults) == count


def test_every_record_in_the_test_set_is_made_up_and_its_id_was_minted():
    rs = load_test_set()
    assert all(r.get('made_up') is True for r in rs.values())
    ledger = read_ledger(TEST_SET)
    assert set(rs) <= set(ledger) and all(PATTERN.match(i) for i in ledger)


def test_the_test_set_holds_what_the_contract_lists():
    rs = load_test_set()
    lines = [r for r in rs.values() if r['id'][0] == 'l']
    claims = lambda c: [l for l in lines if l['claim'] == c]  # noqa: E731
    # lines: two versions, a person in the field, a person with AI, a report, each kind of check
    assert any(len(l['versions']) == 2 for l in lines)
    assert any(l['author']['kind'] == 'person-in-field' for l in lines)
    assert any(l['author']['kind'] == 'person-with-ai' for l in lines)
    assert any(l['reports'] for l in lines)
    kinds = {'ai-runs-agree', 'source-words-found', 'person-in-field', 'kept-after-challenge'}
    assert any({c['kind'] for c in l['checks']} == kinds for l in lines)
    # problems: two linked as the same, one with a broader problem, one with four methods two of which are variants
    assert claims('same-problem')
    assert any(r.get('broader') for r in rs.values() if r['id'][0] == 'p')
    variants = {frozenset((l['method'], l['other'])) for l in claims('variant-of')}
    uses = {}
    for l in claims('used-in'):
        uses.setdefault(l['problem'], set()).add(l['method'])
    assert any(len(ms) >= 4 and any(v <= ms for v in variants) for ms in uses.values())
    # names: three names in three fields with a short form; one name for two methods; a problem named by two fields
    names = {}
    for l in claims('name'):
        names.setdefault(l['method'], {})[l['field']] = l['name']

    def short(a, b):
        return a.replace(' ', '').upper() == ''.join(w[0] for w in b.split()).upper()
    assert any(len(by_field) >= 3 and any(short(a, b) for a in by_field.values() for b in by_field.values() if a != b) for by_field in names.values())
    by_name = {}
    for l in claims('name'):
        by_name.setdefault(l['name'].lower(), set()).add(l['method'])
    assert any(len(ms) >= 2 for ms in by_name.values())
    pnames = {}
    for l in claims('problem-name'):
        pnames.setdefault(l['problem'], {})[l['field']] = l['name']
    assert any(len(set(f)) >= 2 and len(set(f.values())) >= 2 for f in pnames.values())
    # uses: a method used for problems in two fields, with a limit on one use, and a use with two sources of different years
    by_method = {}
    for l in claims('used-in'):
        by_method.setdefault(l['method'], []).append(l)

    def limited(l):
        return l.get('conditions_plain') or any(e.get('limits_plain') for e in l['evidence'])

    def years(l):
        return {rs[e['source']]['year'] for e in l['evidence']}
    assert any(len({l['field'] for l in ls}) >= 2 and any(limited(l) for l in ls) and any(len(years(l)) >= 2 for l in ls)
               for ls in by_method.values())
    # links of two kinds; two explanations under different names; a method with none
    link_kinds = {}
    for l in lines:
        if l['claim'] in ('broader', 'built-on', 'variant-of', 'agrees-with'):
            link_kinds.setdefault(l['method'], set()).add(l['claim'])
    assert any(len(k) >= 2 for k in link_kinds.values())
    explained = {}
    for l in claims('explained-in'):
        explained.setdefault(l['method'], set()).add(l.get('name'))
    assert any(len(n - {None}) >= 2 for n in explained.values())
    assert any(i not in explained for i in rs if i[0] == 'm')


# Moving the seed lines

def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=ROOT)


def test_the_move_gives_every_seed_line_what_the_contract_says_and_changes_nothing_else(tmp_path):
    old = a_line(state='unchecked', evidence=[evidence(name_as_written='made-up name')])
    for key in ('author', 'written', 'entered', 'versions', 'checks', 'reports'):
        del old[key]
    path = records(tmp_path, old)
    assert run('tools/move_lines.py', str(tmp_path)).returncode == 0
    with open(path, encoding='utf-8') as f:
        new = json.load(f)
    seed_author = {'kind': 'ai-run', 'tool': 'Claude', 'model': None, 'note': 'in a planning session', 'name': None}
    assert new['author'] == seed_author
    assert new['written'] == new['entered'] == '2026-12-09'
    assert new['versions'] == [{'n': 1, 'date': '2026-12-09', 'author': seed_author, 'reason': None}]
    assert new['checks'] == [] and new['reports'] == []
    assert {k: v for k, v in new.items() if k in old} == {k: v for k, v in old.items() if k != 'state'}
    assert 'state' not in new
    assert check_folder(str(tmp_path)) == (8, {})
    with open(path, 'rb') as f:
        once = f.read()
    assert run('tools/move_lines.py', str(tmp_path)).returncode == 0
    with open(path, 'rb') as f:
        assert f.read() == once


def test_the_move_stops_on_a_line_in_any_other_state(tmp_path):
    old = a_line(state='disputed')
    for key in ('author', 'written', 'entered', 'versions', 'checks', 'reports'):
        del old[key]
    path = records(tmp_path, old)
    with open(path, 'rb') as f:
        before = f.read()
    assert run('tools/move_lines.py', str(tmp_path)).returncode != 0
    with open(path, 'rb') as f:
        assert f.read() == before


# The scale set

def test_the_scale_script_writes_made_up_lines_some_with_several_versions(tmp_path):
    out = tmp_path / 'scale'
    assert run('tools/scale.py', str(out), '300').returncode == 0
    count, faults = check_folder(str(out), made_up=True)
    assert faults == {}
    lines = os.listdir(out / 'lines')
    assert len(lines) == 300
    several = 0
    for name in lines:
        with open(out / 'lines' / name, encoding='utf-8') as f:
            several += len(json.load(f)['versions']) > 1
    assert several > 0
    assert len(check_folder(str(out))[1]) == count
    assert run('tools/scale.py', str(out), '10').returncode != 0


# The old working page

def test_the_old_page_shows_a_line_with_no_checks_as_unchecked_and_refuses_made_up_records(tmp_path):
    records(tmp_path / 'r')
    out = tmp_path / 'index.html'
    build = ('-I', 'build/build.py', str(tmp_path / 'r'), 'build/site_template.html', str(out))
    assert run(*build).returncode == 0
    page = out.read_text(encoding='utf-8')
    assert '"state":"unchecked"' in page and 'Made-up test records' not in page
    records(tmp_path / 'r', a_line(made_up=True))
    assert run(*build).returncode != 0
    assert run('-I', 'build/build.py', '--made-up', *build[2:]).returncode == 0
    assert 'Made-up test records' in out.read_text(encoding='utf-8')


def test_the_old_page_stops_when_a_line_holds_a_check(tmp_path):
    """The old page has no way to show what has checked a line, and no "checked" label."""
    check = {'kind': 'ai-runs-agree', 'date': DAY, 'by': None, 'note': None}
    records(tmp_path / 'r', a_line(checks=[check]))
    out = tmp_path / 'index.html'
    result = run('-I', 'build/build.py', str(tmp_path / 'r'), 'build/site_template.html', str(out))
    assert result.returncode != 0
    assert 'cannot show what has checked a line' in result.stderr
    assert not out.exists()
