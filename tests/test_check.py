"""Tests of the record checker. Every record here is made up for the test."""
import json
import os

from praxlib import cli
from praxlib.check import check_file, check_folder
from praxlib.ids import PATTERN, mint, read_ledger

SOURCE_WORDS = ('quote', 'conditions_as_written', 'limits_as_written', 'adds_as_written', 'changed_as_written')
AUTHOR = {'kind': 'ai-run', 'tool': 'Claude', 'model': None, 'note': 'in a planning session', 'name': None}


def put(records, folder, record):
    os.makedirs(os.path.join(records, folder), exist_ok=True)
    path = os.path.join(records, folder, record['id'] + '.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(record, f)
    return path


def made_up(records):
    """A tiny made-up set: one method, one problem, one field, one source, one line."""
    m, = mint(records, 'method')
    p, = mint(records, 'problem')
    f, = mint(records, 'field')
    s, = mint(records, 'source')
    l, = mint(records, 'line')
    put(records, 'methods', {'id': m, 'slug': 'made-up-method', 'symbol': 'Mu', 'level': 'method', 'prefLabel': 'made-up method', 'definition': 'A method made up for a test.', 'carried_out_by': 'calculation'})
    put(records, 'problems', {'id': p, 'slug': 'made-up-problem', 'prefLabel': 'A made-up problem', 'given': 'Nothing.', 'wanted': 'Nothing.', 'aim': 'check'})
    put(records, 'fields', {'id': f, 'openalex': 'fields/0', 'prefLabel': 'Made-up Studies'})
    put(records, 'sources', {'id': s, 'key': 'url:https://example.org/made-up', 'kind': 'guide', 'title': 'A made-up guide', 'authors': 'Nobody', 'year': 2026, 'link': 'https://example.org/made-up'})
    line = {'id': l, 'slug': 'made-up-line', 'claim': 'used-in', 'method': m, 'field': f, 'problem': p,
            'evidence': [{'source': s, 'where': 'Nowhere', 'support': 'stated', 'quote': None}],
            'author': dict(AUTHOR), 'written': '2026-12-09', 'entered': '2026-12-09',
            'versions': [{'n': 1, 'date': '2026-12-09', 'author': dict(AUTHOR), 'reason': None}], 'checks': [], 'reports': []}
    return put(records, 'lines', line), line


def test_ids_have_the_agreed_form_and_are_never_given_twice(tmp_path):
    ids = mint(str(tmp_path), 'method', 200) + mint(str(tmp_path), 'line', 200)
    assert all(PATTERN.match(i) for i in ids)
    assert len(set(ids)) == 400
    assert read_ledger(str(tmp_path)) == ids


def test_a_made_up_set_that_is_right_has_no_faults(tmp_path):
    made_up(str(tmp_path))
    count, faults = check_folder(str(tmp_path))
    assert (count, faults) == (5, {})


def test_one_file_is_checked_against_its_shape(tmp_path):
    path, line = made_up(str(tmp_path))
    assert check_file(path)[1] == []
    # the slice 1 shape has no state: any state is a fault
    line['state'] = 'unchecked'
    put(str(tmp_path), 'lines', line)
    assert any('state' in f for f in check_file(path)[1])


def test_a_source_word_field_with_a_value_is_a_fault(tmp_path):
    for field in SOURCE_WORDS:
        path, line = made_up(str(tmp_path / field))
        line['evidence'][0][field] = 'words that stand in for a source'
        put(str(tmp_path / field), 'lines', line)
        assert any(field in f for f in check_file(path)[1]), field


def test_a_pointer_to_no_record_is_a_fault(tmp_path):
    path, line = made_up(str(tmp_path))
    line['method'] = 'm-222222'
    put(str(tmp_path), 'lines', line)
    _, faults = check_folder(str(tmp_path))
    assert any('m-222222' in f for f in faults[path])


def test_a_pointer_to_the_wrong_kind_fails_the_shape(tmp_path):
    path, line = made_up(str(tmp_path))
    line['problem'] = line['method']
    put(str(tmp_path), 'lines', line)
    assert any('problem' in f for f in check_file(path)[1])


def test_an_id_that_is_not_in_the_ledger_is_a_fault(tmp_path):
    made_up(str(tmp_path))
    path = put(str(tmp_path), 'fields', {'id': 'f-222222', 'openalex': 'fields/1', 'prefLabel': 'Unlisted Studies'})
    _, faults = check_folder(str(tmp_path))
    assert any('ids.txt' in f for f in faults[path])


def test_a_file_not_named_by_its_id_is_a_fault(tmp_path):
    path, _ = made_up(str(tmp_path))
    other = os.path.join(os.path.dirname(path), 'made-up-line.json')
    os.rename(path, other)
    assert any('must be named' in f for f in check_file(other)[1])


def test_the_command_ends_with_1_on_a_fault_and_0_without(tmp_path, capsys):
    path, line = made_up(str(tmp_path))
    assert cli.main(['check', path]) == 0
    assert cli.main(['check', str(tmp_path)]) == 0
    assert '5 records checked; 0 faults' in capsys.readouterr().out
    line['evidence'][0]['quote'] = 'words that stand in for a source'
    put(str(tmp_path), 'lines', line)
    assert cli.main(['check', path]) == 1


def test_the_gate_report_says_when_the_checks_could_not_run(tmp_path):
    """A check file that cannot be loaded must not make its needs read as "no check yet"."""
    import shutil
    import subprocess
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ('tools', 'requirements'):
        shutil.copytree(os.path.join(root, name), tmp_path / name)
    os.makedirs(tmp_path / 'checks')
    (tmp_path / 'checks' / 'test_good.py').write_text('def test_P1_N01_made_up():\n    assert True\n', encoding='utf-8')
    gate = [sys.executable, str(tmp_path / 'tools' / 'gate.py'), '1']
    out = subprocess.run(gate, capture_output=True, text=True).stdout
    assert 'P1-N01  pass' in out and 'No check yet: 26' in out and 'COULD NOT' not in out
    (tmp_path / 'checks' / 'test_broken.py').write_text('import a_module_that_is_not_there\n', encoding='utf-8')
    run = subprocess.run(gate, capture_output=True, text=True)
    assert run.returncode == 2
    assert 'COULD NOT ALL BE RUN' in run.stdout
    assert 'no check yet' not in run.stdout
    # a fault in the report itself must also end with 2, never with 1
    (tmp_path / 'checks' / 'test_broken.py').unlink()
    (tmp_path / 'requirements' / 'needs.json').write_text('not json', encoding='utf-8')
    run = subprocess.run(gate, capture_output=True, text=True)
    assert run.returncode == 2
    assert 'COULD NOT BE MADE' in run.stdout


def test_a_short_wording_of_more_than_six_words_is_a_fault(tmp_path):
    for field in ('name_as_written', 'field_as_written', 'combined_with_as_written'):
        path, line = made_up(str(tmp_path / field))
        line['evidence'][0][field] = 'one two three four five six'
        put(str(tmp_path / field), 'lines', line)
        assert check_file(path)[1] == []
        line['evidence'][0][field] = 'one two three four five six seven'
        put(str(tmp_path / field), 'lines', line)
        faults = check_file(path)[1]
        assert len(faults) == 1 and field in faults[0] and '7 words' in faults[0]
