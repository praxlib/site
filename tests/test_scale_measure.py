"""A small run of tools/scale_measure.py, the measure of the build at scale
(contract, section 7). Skipped, and says so, when Pagefind is not installed."""
import json
import os
import subprocess
import sys

import pytest

from praxlib.check import check_folder
from praxlib.site.search import pagefind_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, 'tools', 'scale_measure.py')
SOURCE_WORDS = ('quote', 'conditions_as_written', 'limits_as_written', 'adds_as_written', 'changed_as_written')


def run(*args):
    env = dict(os.environ, PYTHONPATH=os.path.join(ROOT, 'src'))
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, encoding='utf-8',
                          errors='replace', env=env)


def test_bad_arguments_end_with_2():
    assert run().returncode == 2
    assert run('lots').returncode == 2
    assert run('100', '--runs', '0').returncode == 2


@pytest.mark.skipif(pagefind_program() is None, reason='Pagefind, the search tool, is not installed, so the site cannot be built')
def test_a_tiny_size(tmp_path):
    out = tmp_path / 'scale.json'
    r = run('--work', str(tmp_path / 'work'), '--keep', '--runs', '1', '--json', str(out), '40')
    assert r.returncode == 0, r.stdout + r.stderr
    assert 'files' in r.stdout
    result = json.loads(out.read_text(encoding='utf-8'))['results'][0]
    assert result['records']['lines'] == 40
    files = result['files']
    assert files['files'] == sum(files['by_kind'].values())
    assert files['by_kind']['line'] == 40
    assert files['by_kind']['version'] == result['records']['versions']
    assert files['by_kind']['method'] == result['records']['methods']
    assert result['search']['fixed_bytes'] > 0
    assert 0 < files['search_files_bytes'] < files['bytes']
    assert result['runs'][0]['total'] > 0

    records = tmp_path / 'work' / 'records-40'
    _, faults = check_folder(str(records), made_up=True)
    assert not faults
    _, faults = check_folder(str(records), made_up=False)
    assert faults, 'made-up records must fail praxlib check without --made-up'
    for name in os.listdir(records / 'lines'):
        line = json.loads((records / 'lines' / name).read_text(encoding='utf-8'))
        assert line['made_up'] is True
        for e in line['evidence']:
            assert all(e.get(k) is None for k in SOURCE_WORDS)
