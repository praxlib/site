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
from praxlib.site import build as frame
from praxlib.site.build import MARKER, Site, read_records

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
        self.scripts = []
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
            if a.get('src'):
                self.scripts.append(a['src'])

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
    # and the files search needs: its own, and the index Pagefind writes into its folder
    want = {addresses.file(a) for a in expected_pages()} | {'names.json', 'style.css', MARKER}
    want |= {addresses.file(a) for a in (addresses.SEARCH_SCRIPT, addresses.SEARCH_MATCH, addresses.SEARCH_RECORDS)}
    pagefind = addresses.file(addresses.PAGEFIND_SCRIPT).rsplit('/', 1)[0] + '/'
    written = set(all_files(site))
    assert addresses.file(addresses.PAGEFIND_SCRIPT) in written
    assert {f for f in written if not f.startswith(pagefind)} == want


def test_build_refuses_made_up_records_without_the_option(tmp_path):
    out = str(tmp_path / 'out')
    done = run('build', RECORDS, out)
    assert done.returncode == frame.MADE_UP, done.returncode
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
    assert cli.main(['build', to, out, '--made-up']) == frame.CHECK_FAILS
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
    assert cli.main(['build', str(tmp_path / 'no such folder'), str(tmp_path / 'c')]) == frame.NO_RECORDS != 2


def test_build_will_not_clear_a_folder_it_did_not_write(tmp_path):
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'keep.txt').write_text('mine')
    assert cli.main(['build', RECORDS, str(out), '--made-up']) == frame.OUT_FOLDER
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
        if address != addresses.SEARCH:  # every page reads in full with scripts off, apart from search
            assert 'script' not in page.links, address + ' holds a script'


def test_every_link_inside_the_site_leads_to_a_file_that_was_written(site):
    pages = expected_pages()
    for address in pages:
        page = read_page(site, address)
        for href in page.links + page.stylesheets + page.scripts:
            if href == 'script':  # the mark Page leaves for each <script>; its src, if any, is in page.scripts
                continue
            target = urlsplit(urljoin('https://site.invalid' + address, href))
            if target.netloc != 'site.invalid':
                continue
            assert os.path.isfile(file_of(site, target.path)), address + ' links to ' + href + ', which was not written'


def test_the_search_page_loads_its_script_from_a_file_that_was_written(site):
    page = read_page(site, addresses.SEARCH)
    assert page.scripts, 'The search page loads no script'
    for src in page.scripts:
        target = urlsplit(urljoin('https://site.invalid' + addresses.SEARCH, src))
        assert target.netloc == 'site.invalid' and os.path.isfile(file_of(site, target.path)), src


def test_the_built_pagefind_still_knows_the_option_search_relies_on(site):
    # search.mjs passes noWorker so that every piece of the index is fetched on the page,
    # where a piece that fails is seen. It is not in Pagefind's documentation; a version
    # without it would quietly bring back searches that lose the words on pages.
    with open(os.path.join(site, *addresses.file(addresses.PAGEFIND_SCRIPT).split('/')), encoding='utf-8') as f:
        text = f.read()
    assert 'noWorker' in text, ('The built pagefind.js does not know the option noWorker, which search.mjs relies on '
                                'to see a piece of the index that fails to load. Check what this Pagefind does '
                                'before changing the version pinned in build/package.json.')


def test_the_pagefind_version_search_is_written_for_is_the_one_build_package_json_pins():
    from praxlib.site import search
    with open(os.path.join(ROOT, 'build', 'package.json'), encoding='utf-8') as f:
        pinned = json.load(f)['dependencies']['pagefind']
    assert pinned == search.PINNED_PAGEFIND


def fake_pagefind(tmp_path, version):
    """A program that says it is Pagefind of `version`, and does nothing else."""
    if os.name == 'nt':
        path = tmp_path / 'pagefind.cmd'
        path.write_text('@echo pagefind ' + version + '\r\n', encoding='utf-8')
    else:
        path = tmp_path / 'pagefind'
        path.write_text('#!/bin/sh\necho pagefind ' + version + '\n', encoding='utf-8')
        path.chmod(0o755)
    return str(path)


def test_build_stops_with_a_plain_sentence_when_the_search_tool_is_not_the_pinned_version(tmp_path):
    out = str(tmp_path / 'out')
    env = dict(os.environ, PAGEFIND=fake_pagefind(tmp_path, '1.5.0'))
    env.pop('PAGEFIND_ANY_VERSION', None)
    src = os.path.join(ROOT, 'src')
    env['PYTHONPATH'] = src + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    done = subprocess.run([sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up'],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    assert done.returncode == frame.SEARCH_TOOL_MISSING, done.stdout + done.stderr
    said = done.stderr.strip()
    assert len(said.splitlines()) == 1 and 'version 1.5.0' in said and '1.6.0' in said and 'PAGEFIND_ANY_VERSION=1' in said, said
    assert not os.path.exists(out)


def test_the_version_check_can_be_set_aside_on_purpose(tmp_path, monkeypatch):
    from praxlib.site import search
    program = fake_pagefind(tmp_path, '1.5.0')
    assert search.pagefind_version(program) == '1.5.0'
    assert 'version 1.5.0' in search.wrong_version(program)
    monkeypatch.setenv('PAGEFIND_ANY_VERSION', '1')
    assert search.wrong_version(program) is None
    monkeypatch.delenv('PAGEFIND_ANY_VERSION')
    assert search.wrong_version(fake_pagefind(tmp_path, search.PINNED_PAGEFIND)) is None


def test_build_ends_with_10_and_leaves_no_folder_when_the_search_tool_is_missing(tmp_path):
    out = str(tmp_path / 'out')
    env = dict(os.environ, PAGEFIND=str(tmp_path / 'no such program'))
    src = os.path.join(ROOT, 'src')
    env['PYTHONPATH'] = src + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    done = subprocess.run([sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up'],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    assert done.returncode == frame.SEARCH_TOOL_MISSING == 10, done.stdout + done.stderr
    said = done.stderr.strip()
    assert 'Pagefind' in said and len(said.splitlines()) == 1, said
    assert not os.path.exists(out)
    assert os.listdir(tmp_path) == [], 'The build left ' + repr(os.listdir(tmp_path))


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


def test_a_source_title_is_authors_year_and_title():
    class S:
        def source(self, sid):
            return {'authors': 'A & B', 'year': 2001, 'title': 'T', 'link': 'https://example.org/'}
    assert layout.source_title(S(), 's-222222') == 'A & B (2001). T'


class _Sources:
    """Two made-up sources, for the outcome words."""
    def source(self, sid):
        return {'s-111111': {'authors': 'Ash', 'year': 2001}, 's-222222': {'authors': 'Birch', 'year': 2019}}[sid]


def _use(*evidence):
    return {'evidence': [{'source': s, 'where': w, 'outcome': o} for s, w, o in evidence]}


def test_outcome_words_with_one_source_say_what_the_source_says():
    for outcome, words in (('works', 'The source says it works.'),
                           ('works-within-limits', 'The source says it works within limits.'),
                           ('falls-short', 'The source says it falls short.'),
                           ('not-stated', 'The source does not say how well it works.')):
        assert layout.outcome_words(_Sources(), _use(('s-111111', 'p. 1', outcome))) == words


def test_outcome_words_with_sources_that_agree_speak_of_each_source():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-222222', 'p. 2', 'works'))
    assert layout.outcome_words(_Sources(), use) == 'Each source says it works.'
    use = _use(('s-111111', 'p. 1', 'not-stated'), ('s-222222', 'p. 2', 'not-stated'))
    assert layout.outcome_words(_Sources(), use) == 'None of the sources says how well it works.'


def test_outcome_words_with_sources_that_differ_name_each_by_authors_and_year():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-222222', 'p. 2', 'not-stated'))
    assert layout.outcome_words(_Sources(), use) == ('The source by Ash (2001) says it works; the source by Birch (2019) does not say how well it works.')
    use = _use(('s-111111', 'p. 1', 'works'), ('s-111111', 'p. 9', 'falls-short'), ('s-222222', 'p. 2', 'works'))
    assert layout.outcome_words(_Sources(), use) == ('The source by Ash (2001), at p. 1, says it works; '
                                                    'the source by Ash (2001), at p. 9, says it falls short; '
                                                    'the source by Birch (2019) says it works.')


def test_outcome_words_with_one_source_at_two_places_that_differ_name_the_places():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-111111', 'p. 9', 'falls-short'))
    assert layout.outcome_words(_Sources(), use) == ('The source, at p. 1, says it works; '
                                                    'the source, at p. 9, says it falls short.')


def test_outcome_words_count_sources_not_entries():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-111111', 'p. 9', 'works'))
    assert layout.outcome_words(_Sources(), use) == 'The source says it works.'


def test_outcome_words_speak_once_of_a_source_given_twice_at_one_place():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-111111', 'p. 1', 'works'))
    assert layout.outcome_words(_Sources(), use) == 'The source says it works.'


def test_outcome_words_never_drop_a_stated_outcome_at_a_place_given_twice():
    for first, second in (('not-stated', 'works-within-limits'), ('works-within-limits', 'not-stated'),
                          (None, 'works-within-limits'), ('works-within-limits', None)):
        use = _use(('s-111111', 'Section 2', first), ('s-111111', 'Section 2', second))
        assert layout.outcome_words(_Sources(), use) == 'The source says it works within limits.', (first, second)


def test_outcome_words_say_both_when_one_place_records_two_stated_outcomes():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-111111', 'p. 1', 'falls-short'))
    assert layout.outcome_words(_Sources(), use) == 'The source says it works, and also says it falls short.'


def test_outcome_words_put_a_missing_outcome_on_the_line_not_the_source():
    use = _use(('s-111111', 'p. 1', 'works'), ('s-222222', 'p. 2', None))
    assert layout.outcome_words(_Sources(), use) == ('The source by Ash (2001) says it works; '
                                                    'the line records no outcome for the source by Birch (2019).')


def test_method_page_says_who_wrote_its_lines_in_the_author_words():
    from praxlib.site import method

    def lines(*kinds, checks=()):
        return [{'author': {'kind': k}, 'checks': list(checks)} for k in kinds]
    assert method._who_wrote(lines('person-with-ai', 'person-with-ai')) == (
        ' Every line on this page was written by a person with AI. Nothing has checked any of them yet.')
    assert method._who_wrote(lines('ai-run')) == ' Every line on this page was written by an AI run. Nothing has checked any of them yet.'
    assert method._who_wrote(lines('ai-run', 'person-in-field', 'person-with-ai')).startswith(
        ' The lines on this page were written by an AI run, by a person in the field and by a person with AI;')
    assert 'Each of them has been checked' in method._who_wrote(lines('ai-run', checks=[{}]))


def test_method_page_says_a_method_with_no_use_may_only_be_unlooked_for_once():
    from praxlib.site import method
    found = read_records(RECORDS)
    found['lines'] = {i: l for i, l in found['lines'].items() if not (l['claim'] == 'used-in' and l['method'] == 'm-dc3b9x')}
    body = method.body(Site(found, made_up=True), addresses.method('m-dc3b9x'), 'm-dc3b9x')
    assert body.count('nobody has looked') == 1 and 'empty spot' not in body


def test_method_page_says_only_that_someone_looked_when_a_narrower_method_is_not_worked_out_that_way():
    from praxlib.site import method
    words = method.DONE_THIS_WAY['no'].format(narrow='A', broad='B')
    assert 'Someone looked, and found none.' in words and 'source' not in words
    assert method.DONE_THIS_WAY['not-looked'] != method.DONE_THIS_WAY['none-found']


def test_outcome_words_read_a_versions_wording_and_a_use_with_no_outcome():
    assert layout.outcome_words(_Sources(), {'evidence': [{'source': 's-111111', 'where': 'p. 1'}]}) == 'The line records no outcome.'
    assert layout.outcome_words(_Sources(), {'claim': 'used-in', 'evidence': [
        {'source': 's-222222', 'where': 'p. 2', 'outcome': 'falls-short'}]}) == 'The source says it falls short.'


def test_checked_holds_a_check_for_each_check_or_the_words_for_none():
    line = {'checks': []}
    assert layout.NOTHING_CHECKED in layout.checked(line)
    assert layout.NOT_CHECKED_SHORT in layout.checked(line, short=True)
    assert 'data-part="none"' in layout.checked(line)
    line = {'checks': [{'kind': k, 'date': '2026-12-09', 'by': None, 'note': None} for k in layout.CHECK_WORDS]}
    part = layout.checked(line)
    assert part.count('data-part="check"') == 4 and 'data-part="none"' not in part


def test_a_check_part_does_not_mark_who_made_it_as_an_author_part():
    by = {'kind': 'person-in-field', 'tool': None, 'model': None, 'note': None, 'name': 'A. Person'}
    part = layout.checked({'checks': [{'kind': 'person-in-field', 'date': '2026-12-09', 'by': by, 'note': 'Read it.'}]})
    assert 'data-part="author"' not in part
    assert 'A person in the field: A. Person.' in part


# -- the look-ups -------------------------------------------------------------

@pytest.fixture(scope='module')
def test_site():
    return Site(read_records(RECORDS), made_up=True)


LINK_KEYS = {'broader': 'broader', 'built-on': 'on', 'variant-of': 'other', 'agrees-with': 'other'}


def link_lines():
    return [r for rid, r in records().items() if rid.startswith('l-') and r['claim'] in LINK_KEYS]


def test_the_other_method_of_a_link_line(test_site):
    assert link_lines(), 'The test set should hold link lines'
    for l in link_lines():
        assert test_site.link_other(l) == l[LINK_KEYS[l['claim']]]
    assert test_site.link_other(records()['l-3c6b9a']) is None  # a same-problem line's other is a problem


def test_lines_that_link_to_a_method_from_the_other_side(test_site):
    for l in link_lines():
        other = l[LINK_KEYS[l['claim']]]
        assert l in test_site.method_lines_to(other)
        assert l in test_site.method_lines_to(other, l['claim'])
        assert l not in test_site.method_lines_to(l['method'])
    assert [l['id'] for l in test_site.method_lines_to('m-qkzn7x', 'variant-of')] == ['l-mhq98n']


def test_every_link_of_a_method_from_either_side(test_site):
    for l in link_lines():
        other = l[LINK_KEYS[l['claim']]]
        here = [f for f in test_site.method_links(l['method']) if f['line']['id'] == l['id']]
        there = [f for f in test_site.method_links(other) if f['line']['id'] == l['id']]
        assert here == [{'line': l, 'kind': l['claim'], 'other': other, 'this_is_method': True}]
        assert there == [{'line': l, 'kind': l['claim'], 'other': l['method'], 'this_is_method': False}]
    assert test_site.method_links('m-7hc4jb') == []


def test_method_lines_gives_only_lines_whose_method_it_is(test_site):
    got = test_site.method_lines('m-2npvex')
    want = sorted((r for rid, r in records().items() if rid.startswith('l-') and r.get('method') == 'm-2npvex'),
                  key=lambda r: (r['claim'], r['id']))
    assert [l['id'] for l in got] == [l['id'] for l in want]
    assert [l['id'] for l in test_site.method_lines('m-2npvex', 'name')] == ['l-79xh2f', 'l-r3gapf', 'l-xw2rrb']


def test_the_name_a_line_gives(test_site):
    rs = records()
    assert test_site.line_name(rs['l-r3gapf']) == 'TS'
    assert test_site.line_name(rs['l-axaey5']) == 'the swell guess'
    assert test_site.line_name({'claim': 'same-as', 'method': 'm-2npvex', 'other': 'bounds-propagation'}) == 'bounds-propagation'
    assert test_site.line_name(rs['l-42vccj']) is None
    assert test_site.line_name(rs['l-kszeqy']) is None  # an outside explanation's name is not a recorded name; see CHANGES-FOUND.md


def test_the_years_of_a_use(test_site):
    rs = records()
    assert test_site.years(rs['l-5zjazy']) == (2001, 2019)
    assert test_site.years(rs['l-qxrkns']) == (2001, 2001)
    assert test_site.years({'evidence': []}) is None


def test_records_that_were_merged(test_site):
    assert test_site.replaced() == {}
    found = read_records(RECORDS)
    found['methods']['m-qkzn7x'] = dict(found['methods']['m-qkzn7x'], replaced_by='m-hrks7k')
    assert Site(found, True).replaced() == {'m-qkzn7x': 'm-hrks7k'}


def test_the_problems_narrower_than_a_problem(test_site):
    assert test_site.narrower_problems('p-kzjm2k') == ['p-jymb29']
    assert test_site.narrower_problems('p-jymb29') == []


def test_every_version_gives_the_line_as_it_stood_in_one_shape(test_site):
    for lid, l in test_site.lines.items():
        versions = test_site.versions(lid)
        assert [v['n'] for v in versions] == list(range(1, len(l['versions']) + 1))
        assert [v['latest'] for v in versions] == [False] * (len(versions) - 1) + [True]
        for v in versions:
            assert 'statement' not in v
            assert not set(v['as_it_stood']) & set(frame.NOT_IN_WAS)
            assert {'claim', 'evidence'} <= set(v['as_it_stood'])
        assert versions[-1]['as_it_stood'] == {k: x for k, x in l.items() if k not in frame.NOT_IN_WAS}
        for v, kept in zip(versions, l['versions']):
            if not v['latest']:
                assert v['as_it_stood'] == kept['was']
    two = test_site.versions('l-xafx3b')
    assert two[0]['as_it_stood']['evidence'][0]['source'] == 's-yn6vkf'
    assert two[1]['as_it_stood']['evidence'][0]['source'] == 's-fdh6a5'


# -- the shared pieces added for the builders ---------------------------------

def test_a_dates_part_gives_the_earliest_year_first_and_one_year_when_they_are_the_same(test_site):
    rs = records()
    part = layout.dates(test_site, rs['l-5zjazy'])
    assert 'data-part="dates"' in part and '<time' not in part
    assert part.index('2001') < part.index('2019')
    one = layout.dates(test_site, rs['l-qxrkns'])
    assert '2001' in one and one.count('2001') == 1
    assert layout.dates(test_site, {'evidence': []}) == ''


def test_a_tile_is_coloured_by_a_problems_aim_only_where_the_contract_says(test_site):
    assert 'aim-estimate' in layout.tile(test_site, 'p-jymb29')
    alone = layout.tile(test_site, 'm-2npvex')
    assert 'aim' not in alone and '>M1<' in alone and 'aria-hidden="true"' in alone
    under = layout.tile(test_site, 'm-2npvex', under_problem='p-jymb29')
    assert 'aim-estimate' in under


def test_a_link_to_a_records_page(test_site):
    a = layout.record_link(test_site, '/m/m-2npvex/', 'p-jymb29')
    assert a.startswith('<a') and 'href="../../p/p-jymb29/"' in a and "Guess tomorrow&#x27;s tide" in a
    assert '>See this line<' in layout.record_link(test_site, '/m/m-2npvex/', 'l-42vccj')
    assert 'href="../../l/l-42vccj/"' in layout.record_link(test_site, '/m/m-2npvex/', 'l-42vccj')


def test_the_notice_for_a_merged_record(test_site):
    assert layout.replaced_notice(test_site, '/m/m-qkzn7x/', 'm-qkzn7x') == ''
    found = read_records(RECORDS)
    found['methods']['m-qkzn7x'] = dict(found['methods']['m-qkzn7x'], replaced_by='m-hrks7k')
    notice = layout.replaced_notice(Site(found, True), '/m/m-qkzn7x/', 'm-qkzn7x')
    assert 'merged' in notice and 'href="../m-hrks7k/"' in notice and 'quick bell sorting' in notice


def words_of(fragment):
    class Words(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.parts, self.links, self._in, self.link_words, self._in_a = {}, [], [], [], False

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if a.get('data-part') == 'refusal':
                self._in.append(a['data-refusal'])
                self.parts[a['data-refusal']] = ''
            if tag == 'a':
                self.links.append(a['href'])
                self.link_words.append('')
                self._in_a = True

        def handle_endtag(self, tag):
            if tag == 'a':
                self._in_a = False
            if tag in ('span', 'p') and self._in:
                self._in.pop()

        def handle_data(self, data):
            for k in self._in:
                self.parts[k] += data
            if self._in_a:
                self.link_words[-1] += data
    w = Words()
    w.feed(fragment)
    return w


def contract_refusals():
    """{data-refusal: words} from the table of /not/ in the contract."""
    import re
    with open(CONTRACT, encoding='utf-8') as f:
        text = f.read()
    return dict(re.findall(r'^\| `(\w+)` \| ([^|]+?) \| P\d', text, flags=re.M))


def test_the_two_refusals_of_a_method_page_have_their_fixed_words_and_a_link_to_not():
    piece = layout.method_refusals('/m/m-2npvex/')
    w = words_of(piece)
    assert ' '.join(w.parts['explains'].split()) == 'praxlib does not explain how a method works. It links to places that do.'
    assert ' '.join(w.parts['judges'].split()) == 'praxlib does not say whether a method will work for your problem.'
    assert '../../not/' in w.links
    with open(CONTRACT, encoding='utf-8') as f:
        contract = f.read()
    assert '"praxlib does not explain how a method works. It links to places that do."' in contract
    assert '"praxlib does not say whether a method will work for your problem."' in contract


def test_the_refusals_of_not_mirror_the_contracts_table():
    table = contract_refusals()
    assert list(table) == ['explains', 'judges', 'ranks', 'rates', 'sells', 'covers']
    assert [(k, words) for k, words, _, _ in layout.NOT_REFUSALS] == list(table.items())
    for kind, words in table.items():
        part = layout.not_refusal('/not/', kind)
        w = words_of(part)
        assert w.parts[kind] == 'praxlib does not ' + words + '.'
        assert len(w.links) == 1
        assert w.link_words[0] in w.parts[kind]
        assert w.links[0] not in ('./', '') and not w.links[0].startswith('http')
        target = urlsplit(urljoin('https://site.invalid/not/', w.links[0])).path
        assert target in expected_pages() and target != '/not/'
    assert layout.not_refusals('/not/').count('data-part="refusal"') == 6


# -- after the pages are written, and failures ---------------------------------

class AfterModule:
    """A page module with an `after`, standing in for Find's."""
    __name__ = 'praxlib.site.stand_in'

    def __init__(self):
        self.calls = []

    def files(self, site):
        yield '/stand-in.txt', 'written\n'

    def after(self, site, folder):
        self.calls.append(folder)
        assert os.path.isfile(os.path.join(folder, 'index.html'))
        assert os.path.isfile(os.path.join(folder, 'stand-in.txt'))
        with open(os.path.join(folder, 'after.txt'), 'w', encoding='utf-8') as f:
            f.write('after\n')


def test_after_is_called_once_when_every_file_is_written(tmp_path, monkeypatch):
    stand_in = AfterModule()
    monkeypatch.setattr(frame, 'PAGE_MODULES', frame.PAGE_MODULES + (stand_in,))
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    assert len(stand_in.calls) == 1
    assert os.path.isfile(os.path.join(out, 'after.txt')) and os.path.isfile(os.path.join(out, 'stand-in.txt'))
    assert sorted(os.listdir(tmp_path)) == ['out']


class FailingModule:
    __name__ = 'praxlib.site.broken'

    def __init__(self, where):
        self.where = where

    def files(self, site):
        if self.where == 'files':
            raise KeyError('m-222222')
        yield '/broken.txt', 'x\n'

    def after(self, site, folder):
        if self.where == 'after':
            raise RuntimeError('the search tool stopped')


@pytest.mark.parametrize('where', ['files', 'after'])
def test_a_failing_page_module_leaves_the_earlier_build_as_it_was(tmp_path, monkeypatch, capsys, where):
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    before = all_files(out)
    capsys.readouterr()
    monkeypatch.setattr(frame, 'PAGE_MODULES', frame.PAGE_MODULES + (FailingModule(where),))
    assert cli.main(['build', RECORDS, out, '--made-up']) == frame.MODULE_FAILED
    said = capsys.readouterr().err
    assert said.startswith('The site was not built. The page module broken.py failed')
    assert said.count('not built') == 1
    assert all_files(out) == before
    assert sorted(os.listdir(tmp_path)) == ['out']


def test_one_fault_is_one_fault(tmp_path, capsys):
    to = copy_of_test_set(tmp_path)
    path = os.path.join(to, 'lines', 'l-42vccj.json')
    with open(path, encoding='utf-8') as f:
        r = json.load(f)
    r['problem'] = 'p-222222'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(r, f)
    assert cli.main(['build', to, str(tmp_path / 'out'), '--made-up']) == frame.CHECK_FAILS
    said = capsys.readouterr().err
    assert '1 fault:' in said and '1 faults' not in said and said.count('not built') == 1

# -- the colours of the aims ----------------------------------------------------

OWNERS_COLOURS = {
    'calculate': '#FFD23F', 'estimate': '#FFA3A0', 'check': '#9BDD8C', 'choose': '#8AD3F0', 'make': '#FFB36B',
    'measure': '#7EDDC6', 'describe': '#F5A9E1', 'imitate': '#C8B8F5', 'gather': '#D8D2C2',
}


def test_every_aim_the_problem_shape_allows_has_the_owners_colour():
    with open(os.path.join(ROOT, 'src', 'praxlib', 'shapes', 'problem.schema.json'), encoding='utf-8') as f:
        aims = json.load(f)['properties']['aim']['enum']
    assert set(aims) == set(layout.AIM_COLOURS)
    assert layout.AIM_COLOURS == OWNERS_COLOURS


def test_the_colours_of_the_aims_are_written_in_one_place_only(site):
    here = os.path.join(ROOT, 'src', 'praxlib', 'site')
    for name in os.listdir(here):
        if name.endswith(('.py', '.css')) and name != 'layout.py':
            with open(os.path.join(here, name), encoding='utf-8') as f:
                text = f.read().upper()
            for aim, colour in OWNERS_COLOURS.items():
                assert colour not in text, name + ' writes the colour of ' + aim + '; it belongs in layout.AIM_COLOURS only'
    with open(os.path.join(site, 'style.css'), encoding='utf-8') as f:
        css = f.read()
    assert '__AIM_COLOURS__' not in css
    for aim, colour in OWNERS_COLOURS.items():
        assert '--aim-' + aim + ':' + colour + ';' in css
        assert '.aim-' + aim + '{background:var(--aim-' + aim + ')}' in css


def test_a_problems_tile_shows_its_colour_for_every_aim(test_site):
    css = frame.stylesheet()
    for aim in OWNERS_COLOURS:
        found = read_records(RECORDS)
        found['problems']['p-jymb29'] = dict(found['problems']['p-jymb29'], aim=aim)
        one = Site(found, True)
        problem_tile = layout.tile(one, 'p-jymb29')
        method_tile = layout.tile(one, 'm-2npvex', under_problem='p-jymb29')
        assert 'aim-' + aim in problem_tile.split('class="')[1].split('"')[0].split()
        assert 'aim-' + aim in method_tile.split('class="')[1].split('"')[0].split()
        assert '.aim-' + aim + '{background:var(--aim-' + aim + ')}' in css
    assert 'aim' not in layout.tile(test_site, 'm-2npvex')
    with pytest.raises(ValueError):
        found = read_records(RECORDS)
        found['problems']['p-jymb29'] = dict(found['problems']['p-jymb29'], aim='no-such-aim')
        layout.tile(Site(found, True), 'p-jymb29')


# -- the out folder -------------------------------------------------------------

@pytest.mark.skipif(os.name == 'nt', reason='Windows keeps no Unix permissions; this runs in the checks on Linux')
def test_the_out_folder_has_the_permissions_a_new_folder_gets(tmp_path):
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    mask = os.umask(0)
    os.umask(mask)
    assert os.stat(out).st_mode & 0o777 == 0o777 & ~mask


def test_an_out_folder_that_cannot_be_replaced_ends_with_7_and_keeps_the_earlier_build(tmp_path, monkeypatch, capsys):
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    before = all_files(out)
    capsys.readouterr()
    rename = os.rename

    def held(src, dst):
        if os.path.abspath(src) == os.path.abspath(out):
            raise PermissionError(32, 'The file is being used by another process', src)
        return rename(src, dst)
    monkeypatch.setattr(frame.os, 'rename', held)
    assert cli.main(['build', RECORDS, out, '--made-up']) == frame.OUT_FOLDER
    said = capsys.readouterr().err
    assert 'Traceback' not in said and said.count('not built') == 1 and 'earlier build is left as it was' in said
    assert all_files(out) == before
    assert sorted(os.listdir(tmp_path)) == ['out']


@pytest.mark.skipif(os.name != 'nt', reason='Only Windows stops a folder being renamed while a file in it is open')
def test_a_file_held_open_in_the_out_folder_ends_with_7_on_windows(tmp_path):
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    before = all_files(out)
    with open(os.path.join(out, 'index.html'), 'rb'):
        assert cli.main(['build', RECORDS, out, '--made-up']) == frame.OUT_FOLDER
    assert all_files(out) == before
    assert sorted(os.listdir(tmp_path)) == ['out']


def test_the_count_of_files_includes_what_after_writes(tmp_path, monkeypatch):
    base = frame.build(RECORDS, str(tmp_path / 'plain'), made_up=True)
    assert base == len(all_files(str(tmp_path / 'plain'))) - 1
    monkeypatch.setattr(frame, 'PAGE_MODULES', frame.PAGE_MODULES + (AfterModule(),))
    out = str(tmp_path / 'out')
    assert frame.build(RECORDS, out, made_up=True) == base + 2  # stand-in.txt from files(), after.txt from after()
    assert len(all_files(out)) - 1 == base + 2


class OverwritingModule:
    __name__ = 'praxlib.site.overwriter'

    def files(self, site):
        return []

    def after(self, site, folder):
        with open(os.path.join(folder, 'm', 'm-2npvex', 'index.html'), 'w', encoding='utf-8') as f:
            f.write('mine now')


def test_an_after_that_writes_over_a_page_stops_the_build(tmp_path, monkeypatch, capsys):
    out = str(tmp_path / 'out')
    assert cli.main(['build', RECORDS, out, '--made-up']) == 0
    before = all_files(out)
    capsys.readouterr()
    monkeypatch.setattr(frame, 'PAGE_MODULES', frame.PAGE_MODULES + (OverwritingModule(),))
    assert cli.main(['build', RECORDS, out, '--made-up']) == frame.SAME_FILE
    said = capsys.readouterr().err
    assert 'overwriter.py' in said and '/m/m-2npvex/' in said
    assert all_files(out) == before