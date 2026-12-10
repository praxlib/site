"""Tests of the frame of `praxlib build`: the command, the page shell, the
addresses, names.json and /rules/. Built from the made-up test set in
checks/records, and from copies of it changed for one test."""
import json
import os
import posixpath
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import pytest

from praxlib import cli
from praxlib.site import addresses, layout
from praxlib.site.build import MARKER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')
CONTRACT = os.path.join(ROOT, 'contracts', 'slice-1.md')
FOLDERS = ('methods', 'problems', 'fields', 'sources', 'lines')

SOURCE_WORDS = ("praxlib does not show a source's own words yet. Whether it can is waiting on advice about reusing "
                "other people's text. Until then every line names its source and the place in it, so you can check it there.")
SAME_METHOD = ('Two names are recorded as one method when a source says so or a person in the field confirms it. '
               'A dispute is settled by a source. Where sources disagree, both are shown and praxlib does not pick one.')


def records():
    found = {}
    for folder in FOLDERS:
        d = os.path.join(RECORDS, folder)
        for name in sorted(os.listdir(d)):
            with open(os.path.join(d, name), encoding='utf-8') as f:
                r = json.load(f)
            found[r['id']] = r
    return found


def kind_of(rid):
    return {'m': 'methods', 'p': 'problems', 'f': 'fields', 's': 'sources', 'l': 'lines'}[rid[0]]


def expected_pages():
    """{address: (data-page, data-id, heading)} for every page section 2 of the contract names."""
    rs = records()
    pages = {
        '/': ('home', '', 'praxlib'),
        '/search/': ('search', '', None),
        '/not/': ('not', '', None),
        '/rules/': ('rules', '', None),
    }
    for rid, r in rs.items():
        if rid.startswith('m-'):
            pages['/m/' + rid + '/'] = ('method', rid, r['prefLabel'])
        elif rid.startswith('p-'):
            pages['/p/' + rid + '/'] = ('problem', rid, r['prefLabel'])
        elif rid.startswith('l-'):
            pages['/l/' + rid + '/'] = ('line', rid, None)
            for v in r['versions']:
                pages['/l/' + rid + '/v/' + str(v['n']) + '/'] = ('version', rid, None)
    return pages


def run(*args):
    """Run the command as the checks do, as `python -m praxlib.cli`."""
    env = dict(os.environ)
    src = os.path.join(ROOT, 'src')
    env['PYTHONPATH'] = src + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    return subprocess.run([sys.executable, '-m', 'praxlib.cli', *args], cwd=ROOT, env=env, capture_output=True, text=True)


@pytest.fixture(scope='module')
def site(tmp_path_factory):
    out = str(tmp_path_factory.mktemp('site') / 'out')
    done = run('build', RECORDS, out, '--made-up')
    assert done.returncode == 0, done.stdout + done.stderr
    return out


def file_of(out, address):
    return os.path.join(out, *addresses.file(address).split('/'))


class Page(HTMLParser):
    """The parts of a built page these tests look at."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.mains = []
        self.links = []
        self.stylesheets = []
        self.navs = 0
        self.h1 = []
        self._in_h1 = False
        self.text = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'main':
            self.mains.append(a)
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if tag == 'link' and a.get('rel') == 'stylesheet':
            self.stylesheets.append(a['href'])
        if tag == 'nav':
            self.navs += 1
        if tag == 'h1':
            self._in_h1 = True
            self.h1.append('')
        if tag == 'script':
            self.links.append('script')

    def handle_endtag(self, tag):
        if tag == 'h1':
            self._in_h1 = False

    def handle_data(self, data):
        self.text.append(data)
        if self._in_h1:
            self.h1[-1] += data


def read_page(out, address):
    with open(file_of(out, address), encoding='utf-8') as f:
        return Page(f.read())


def all_files(out):
    found = {}
    for here, _, names in os.walk(out):
        for name in names:
            path = os.path.join(here, name)
            with open(path, 'rb') as f:
                found[os.path.relpath(path, out).replace(os.sep, '/')] = f.read()
    return found


# -- the command --------------------------------------------------------------

def test_build_writes_a_file_at_every_address_of_section_2(site):
    for address in list(expected_pages()) + ['/names.json']:
        assert os.path.isfile(file_of(site, address)), 'No file for ' + address
    assert os.path.isfile(os.path.join(site, 'style.css'))


def test_build_writes_nothing_but_those_files_the_stylesheet_and_its_mark(site):
    want = {addresses.file(a) for a in expected_pages()} | {'names.json', 'style.css', MARKER}
    assert set(all_files(site)) == want


def test_build_refuses_made_up_records_without_the_option(tmp_path):
    out = str(tmp_path / 'out')
    done = run('build', RECORDS, out)
    assert done.returncode not in (0, 1, 2), done.returncode
    assert 'made up' in done.stderr and '--made-up' in done.stderr
    assert not os.path.exists(out) or not os.listdir(out)


def copy_of_test_set(tmp_path, real=False):
    """A copy of the test set. With `real`, every made_up mark is taken off, and
    with it the one report, which only a made-up line may hold."""
    to = str(tmp_path / 'records')
    shutil.copytree(RECORDS, to)
    if real:
        for folder in FOLDERS:
            d = os.path.join(to, folder)
            for name in os.listdir(d):
                path = os.path.join(d, name)
                with open(path, encoding='utf-8') as f:
                    r = json.load(f)
                r.pop('made_up', None)
                if r.get('reports'):
                    r['reports'] = []
                for v in r.get('versions', []):
                    if isinstance(v.get('was'), dict):
                        v['was'].pop('made_up', None)
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(r, f)
    return to


def test_build_stops_when_the_records_do_not_pass_check(tmp_path):
    to = copy_of_test_set(tmp_path)
    path = os.path.join(to, 'lines', 'l-42vccj.json')
    with open(path, encoding='utf-8') as f:
        r = json.load(f)
    r['problem'] = 'p-222222'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(r, f)
    out = str(tmp_path / 'out')
    assert cli.main(['build', to, out, '--made-up']) not in (0, 1, 2)
    assert not os.path.exists(out) or not os.listdir(out)


def test_build_marks_every_page_made_up_only_when_built_from_made_up_records(tmp_path, site):
    for address in expected_pages():
        assert layout.MADE_UP_MARK in ''.join(read_page(site, address).text), address + ' has no made-up mark'
    to = copy_of_test_set(tmp_path, real=True)
    out = str(tmp_path / 'out')
    assert cli.main(['build', to, out]) == 0
    for address in expected_pages():
        assert layout.MADE_UP_MARK not in ''.join(read_page(out, address).text), address


def test_build_asks_for_its_two_folders(tmp_path):
    assert cli.main(['build']) == 2
    assert cli.main(['build', RECORDS]) == 2
    assert cli.main(['build', RECORDS, str(tmp_path / 'a'), str(tmp_path / 'b')]) == 2


def test_build_will_not_clear_a_folder_it_did_not_write(tmp_path):
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'keep.txt').write_text('mine')
    assert cli.main(['build', RECORDS, str(out), '--made-up']) not in (0, 1, 2)
    assert (out / 'keep.txt').read_text() == 'mine'
    assert os.listdir(out) == ['keep.txt']


def test_building_twice_gives_the_same_files(tmp_path, site):
    out = str(tmp_path / 'again')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    assert all_files(out) == all_files(site)
    # and again into the same folder, over the earlier build
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    assert all_files(out) == all_files(site)


# -- every page ---------------------------------------------------------------

def test_every_page_has_the_shell_with_its_data_page_and_data_id(site):
    for address, (kind, rid, heading) in expected_pages().items():
        page = read_page(site, address)
        assert len(page.mains) == 1, address
        assert page.mains[0].get('data-page') == kind, address
        assert page.mains[0].get('data-id') == rid, address
        assert page.navs == 1, address + ' has no menu'
        assert len(page.stylesheets) == 1, address
        assert posixpath.normpath(posixpath.join(address, page.stylesheets[0])) == '/style.css', address
        assert len(page.h1) == 1 and page.h1[0].strip(), address + ' has no heading'
        if heading:
            assert page.h1[0].strip() == heading, address
        assert 'script' not in page.links, address + ' holds a script'


def test_every_link_inside_the_site_leads_to_a_file_that_was_written(site):
    pages = expected_pages()
    for address in pages:
        page = read_page(site, address)
        for href in page.links + page.stylesheets:
            target = urlsplit(urljoin('https://site.invalid' + address, href))
            if target.netloc != 'site.invalid':
                continue
            assert os.path.isfile(file_of(site, target.path)), address + ' links to ' + href + ', which was not written'


def test_a_link_from_any_page_to_any_other_resolves_to_a_file_that_was_written(site):
    every = list(expected_pages()) + ['/names.json', '/style.css']
    for here in expected_pages():
        for there in every:
            href = addresses.link(here, there)
            assert not href.startswith('/'), href
            target = urlsplit(urljoin('https://site.invalid' + here, href)).path
            assert target == there, (here, there, href)
            assert os.path.isfile(file_of(site, target)), (here, there, href)


# -- names.json ---------------------------------------------------------------

def test_names_json_holds_every_label_and_recorded_name_with_its_field_and_line(site):
    with open(os.path.join(site, 'names.json'), encoding='utf-8') as f:
        names = json.load(f)
    assert all(set(e) == {'name', 'kind', 'id', 'field', 'line'} for e in names)
    got = {(e['name'], e['kind'], e['id'], e['field'], e['line']) for e in names}
    want = set()
    for rid, r in records().items():
        if rid.startswith('m-'):
            want.add((r['prefLabel'], 'method', rid, None, None))
        elif rid.startswith('p-'):
            want.add((r['prefLabel'], 'problem', rid, None, None))
        elif not rid.startswith('l-'):
            continue
        elif r['claim'] == 'name' and r.get('method'):
            want.add((r['name'], 'method', r['method'], r.get('field'), rid))
        elif r['claim'] == 'same-as':
            want.add((r['other'], 'method', r['method'], r.get('field'), rid))
        elif r['claim'] == 'problem-name':
            want.add((r['name'], 'problem', r['problem'], r['field'], rid))
    assert got == want
    # the test set's names of other fields are in it: a short form, one name for two methods, a problem's field name
    assert ('TS', 'method', 'm-2npvex', 'f-sxb46g', 'l-r3gapf') in got
    assert {e['id'] for e in names if e['name'] == 'bell order'} == {'m-dc3b9x', 'm-hrks7k'}
    assert ('the swell guess', 'problem', 'p-jymb29', 'f-yfhng4', 'l-axaey5') in got


# -- /rules/ ------------------------------------------------------------------

class Rules(HTMLParser):
    """The words inside each data-rule part of /rules/."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.rules = {}
        self.open = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('data-part') == 'rule':
            self.open.append([tag, a['data-rule'], 0])
            self.rules[a['data-rule']] = ''
        elif self.open and tag == self.open[-1][0]:
            self.open[-1][2] += 1

    def handle_endtag(self, tag):
        if self.open and tag == self.open[-1][0]:
            if self.open[-1][2]:
                self.open[-1][2] -= 1
            else:
                self.open.pop()

    def handle_data(self, data):
        for _, rule, _ in self.open:
            self.rules[rule] += data


def test_rules_holds_the_owners_two_rules_word_for_word(site):
    with open(CONTRACT, encoding='utf-8') as f:
        contract = f.read()
    for words in (SOURCE_WORDS, SAME_METHOD):
        assert '"' + words + '"' in contract, 'The rule is not word for word as the contract gives it: ' + words
    with open(file_of(site, '/rules/'), encoding='utf-8') as f:
        rules = Rules(f.read()).rules
    assert set(rules) == {'source-words', 'same-method'}
    assert SOURCE_WORDS in ' '.join(rules['source-words'].split())
    assert SAME_METHOD in ' '.join(rules['same-method'].split())


# -- the shared pieces --------------------------------------------------------

def test_author_words_follow_the_contract():
    seed = {'kind': 'ai-run', 'tool': 'Claude', 'model': None, 'note': 'in a planning session', 'name': None}
    assert layout.author_words(seed) == 'AI run: Claude, in a planning session. Model not recorded.'
    assert layout.author_words(dict(seed, note=None, model='m1')) == 'AI run: Claude. Model: m1.'
    assert layout.author_words(dict(seed, tool=None)) == 'AI run: not recorded, in a planning session. Model not recorded.'
    assert layout.author_words({'kind': 'person-in-field', 'name': 'A. Person'}) == 'A person in the field: A. Person.'
    assert layout.author_words({'kind': 'person-with-ai', 'name': None, 'tool': 'Claude'}) == 'A person with AI: not recorded, using Claude.'


def test_a_date_is_in_a_time_with_its_datetime():
    assert layout.date('2026-12-09') == '<time datetime="2026-12-09">9 December 2026</time>'


def test_a_source_links_to_its_records_link_and_shows_where():
    class S:
        def source(self, sid):
            return {'authors': 'A & B', 'year': 2001, 'title': 'T <1>', 'link': 'https://example.org/a?b=1&c=2'}
    part = layout.source(S(), 's-222222', 'Section 2')
    assert 'data-part="source"' in part and 'data-source="s-222222"' in part
    assert 'href="https://example.org/a?b=1&amp;c=2"' in part
    assert 'A &amp; B (2001). T &lt;1&gt;' in part and 'Section 2' in part


def test_checked_holds_a_check_for_each_check_or_the_words_for_none():
    line = {'checks': []}
    assert layout.NOTHING_CHECKED in layout.checked(line)
    assert layout.NOT_CHECKED_SHORT in layout.checked(line, short=True)
    assert 'data-part="none"' in layout.checked(line)
    line = {'checks': [{'kind': k, 'date': '2026-12-09', 'by': None, 'note': None} for k in layout.CHECK_WORDS]}
    part = layout.checked(line)
    assert part.count('data-part="check"') == 4 and 'data-part="none"' not in part
