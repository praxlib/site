"""Helpers for the line page checks, in checks/test_line_page.py.

The site is built once for the test run, from checks/records/, with the command
section 2 of contracts/slice-1.md names:

    praxlib build <records folder> <out folder> --made-up

run as `python -m praxlib.cli build ...` into a temporary folder. While that
command does not exist, every check that asks for the site fails and says so.

Pages are read with Python's own html.parser. A part of a page is found only
the way section 3 of the contract gives: <main data-page data-id>, and elements
with data-part and the attributes listed for each part.
"""
import atexit
import glob
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')

# The owner's rule in place of the source's words, from section 3 of the contract.
SOURCE_WORDS_RULE = ("praxlib does not show a source's own words yet. Whether it can is waiting on advice "
                     "about reusing other people's text. Until then every line names its source and the "
                     "place in it, so you can check it there.")
NOTHING_CHECKED = 'Nothing has checked this line yet.'

# The keys of a version's `was` that are not its wording: what it rested on and the test mark.
NOT_WORDING = {'evidence', 'made_up'}

_built = {}


# ---------------------------------------------------------------- the build

def site():
    """Build the site once for the run and return the out folder, or fail the check saying why."""
    if 'out' in _built:
        return _built['out']
    if 'fault' in _built:
        pytest.fail(_built['fault'], pytrace=False)
    out = tempfile.mkdtemp(prefix='praxlib-line-page-')
    atexit.register(shutil.rmtree, out, True)
    command = [sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up']
    env = dict(os.environ)
    env['PYTHONPATH'] = os.path.join(ROOT, 'src') + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    try:
        run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        _built['fault'] = 'The build did not finish in 15 minutes: ' + ' '.join(command[1:])
        pytest.fail(_built['fault'], pytrace=False)
    said = (run.stdout + run.stderr).strip()
    if run.returncode != 0:
        if 'praxlib build' not in said and ('praxlib check' in said or 'No module named' in said):
            why = 'The build command does not exist yet: `praxlib build` is not a praxlib command.'
        else:
            why = 'The build failed.'
        last = said.splitlines()[-3:] or ['no output']
        _built['fault'] = (why + ' `python -m praxlib.cli build checks/records <out> --made-up` ended with '
                           + str(run.returncode) + '. It said: ' + ' | '.join(last))
        pytest.fail(_built['fault'], pytrace=False)
    if not os.path.exists(os.path.join(out, 'index.html')):
        _built['fault'] = 'The build ended with 0 but wrote no index.html into the out folder.'
        pytest.fail(_built['fault'], pytrace=False)
    _built['out'] = out
    return out


# ---------------------------------------------------------------- the records

def _load(kind):
    found = {}
    for path in sorted(glob.glob(os.path.join(RECORDS, kind, '*.json'))):
        with open(path, encoding='utf-8') as f:
            record = json.load(f)
        found[record['id']] = record
    return found


LINES = _load('lines')
SOURCES = _load('sources')

LINK_CLAIMS = ('broader', 'built-on', 'variant-of', 'agrees-with')


def lines(*claims):
    """The test set's lines, in id order, of the given claims or all."""
    return [l for l in LINES.values() if not claims or l['claim'] in claims]


def changed_lines():
    return [l for l in LINES.values() if len(l['versions']) > 1]


def version_state(line, n):
    """The line as it stood at version n: the version's `was`, or the line itself for the last."""
    v = line['versions'][n - 1]
    return v['was'] if n < len(line['versions']) else line


# A `was` holds every key of the line except these (section 1 of the contract).
NOT_IN_WAS = {'id', 'slug', 'author', 'written', 'entered', 'versions', 'checks', 'reports'}


def wording(state):
    """What a line says at one version, leaving out what it rested on: two versions that differ here say different things."""
    return {k: v for k, v in state.items() if k not in NOT_IN_WAS and k not in NOT_WORDING}


# ---------------------------------------------------------------- reading a page

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = {k: (v if v is not None else '') for k, v in attrs}
        self.parent = parent
        self.children = []

    def iter(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.iter()

    def text(self):
        """The words a reader is shown inside: anything hidden inside (see
        hidden_by), scripts and styles are left out."""
        bits = []
        closed = _closed(self)
        for c in self.children:
            if not isinstance(c, Node):
                if not closed:
                    bits.append(c)
            elif c.tag in ('script', 'style') or _hides(c) or (closed and c.tag != 'summary'):
                continue
            else:
                bits.append(c.text())
        return ' '.join(' '.join(bits).split())

    def inside(self, part):
        """Whether this node sits inside an element whose data-part is `part`."""
        p = self.parent
        while p is not None:
            if p.attrs.get('data-part') == part:
                return True
            p = p.parent
        return False

    def parts(self, name, outside=()):
        """The parts called `name` below this node, leaving out any inside a part named in `outside`."""
        return [n for n in self.iter()
                if n.attrs.get('data-part') == name and not any(n.inside(o) for o in outside)]

    def describe(self):
        return '<' + self.tag + ''.join(' %s="%s"' % kv for kv in self.attrs.items()) + '>'


class _Parser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#document', [], None)
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.at)
        self.at.children.append(node)
        if tag not in VOID:
            self.at = node

    def handle_startendtag(self, tag, attrs):
        self.at.children.append(Node(tag, attrs, self.at))

    def handle_endtag(self, tag):
        p = self.at
        while p is not None and p.tag != tag:
            p = p.parent
        if p is not None and p.parent is not None:
            self.at = p.parent

    def handle_data(self, data):
        self.at.children.append(data)


def page(address):
    """Parse the built page at an address such as /l/l-abc234/ and return its <main>."""
    path = os.path.join(site(), *[p for p in address.strip('/').split('/') if p], 'index.html')
    assert os.path.exists(path), 'The build wrote no page for ' + address + ' (looked for ' + path + ')'
    with open(path, encoding='utf-8') as f:
        parser = _Parser()
        parser.feed(f.read())
        parser.close()
    mains = [n for n in parser.root.iter() if n.tag == 'main' and 'data-page' in n.attrs]
    assert len(mains) == 1, address + ' should have one <main data-page data-id>; it has ' + str(len(mains))
    main = mains[0]
    main.address = address
    return main


def line_page(line):
    main = page('/l/' + line['id'] + '/')
    assert main.attrs.get('data-page') == 'line', main.address + ': data-page should be "line", not ' + repr(main.attrs.get('data-page'))
    assert main.attrs.get('data-id') == line['id'], main.address + ': data-id should be ' + line['id'] + ', not ' + repr(main.attrs.get('data-id'))
    return main


def version_page(line, n):
    main = page('/l/' + line['id'] + '/v/' + str(n) + '/')
    assert main.attrs.get('data-page') == 'version', main.address + ': data-page should be "version", not ' + repr(main.attrs.get('data-page'))
    return main


def norm(text):
    return ' '.join(text.replace('’', "'").replace('‘', "'").split())


def shown_anchors(node):
    """Every shown <a> in `node`, its own included: a part may be the <a> itself."""
    return [a for a in [node] + list(node.iter()) if a.tag == 'a' and hidden_by(a) is None]


def hrefs(node, base):
    """Every shown link in `node`, resolved against the page address `base`."""
    out = []
    for a in shown_anchors(node):
        if a.attrs.get('href'):
            out.append(urllib.parse.urljoin('https://praxlib.invalid' + base, a.attrs['href']))
    return out


def links_to(node, base, address):
    """Whether `node` holds a link to a site address such as /l/l-abc234/."""
    for url in hrefs(node, base):
        parts = urllib.parse.urlsplit(url)
        if parts.netloc != 'praxlib.invalid':
            continue
        path = re.sub(r'index\.html$', '', parts.path)
        if not path.endswith('/'):
            path += '/'
        if path == address:
            return True
    return False


def links_out(node, url):
    """Whether `node` holds a shown link whose address is `url`, letter for letter."""
    return any(a.attrs.get('href') == url for a in shown_anchors(node))


def same_words(wording, words):
    """Whether a wording that comes from a record stands in `words`, compared
    without regard to capitals as names are. Only the words the contract fixes
    letter for letter, and link addresses, are compared exactly."""
    return norm(wording).casefold() in norm(words).casefold()


# ---------------------------------------------------------------- what a part must show

def shows_date(node, iso):
    """Whether `node` holds a shown <time>, with words in it, whose datetime is the date `iso` as 2026-12-09.
    The words inside are the builder's to choose."""
    return any(t.tag == 'time' and t.attrs.get('datetime') == iso and holds_words(t.text()) and hidden_by(t) is None
               for t in [node] + list(node.iter()))


# ---------------------------------------------------------------- shown and not hidden

_LENGTH = re.compile(r'[+-]?(\d+\.?\d*|\.\d+)([a-z%]*)')


def _zero(value):
    m = _LENGTH.fullmatch(value.replace(' ', ''))
    return bool(m) and float(m.group(1)) == 0


def _style(node):
    found = {}
    for declaration in (node.attrs.get('style') or '').split(';'):
        if ':' in declaration:
            key, value = declaration.split(':', 1)
            found[key.strip().lower()] = value.lower().replace('!important', '').strip()
    return found


def _hides(node):
    """Why this one node hides itself and everything inside it, or None: a
    `hidden` attribute, aria-hidden="true", a style that hides it
    (display:none; visibility:hidden or collapse; opacity:0; a height, width or
    max-height of 0 with overflow:hidden), or being a <template> or a
    <noscript>. A closed <details> is dealt with apart: it still shows its
    <summary>."""
    tag = '<' + node.tag + '>'
    if 'hidden' in node.attrs:
        return tag + ' has the hidden attribute'
    if node.attrs.get('aria-hidden', '').strip().lower() == 'true':
        return tag + ' has aria-hidden="true"'
    style = _style(node)
    if style.get('display') == 'none':
        return tag + ' is styled display:none'
    if style.get('visibility') in ('hidden', 'collapse'):
        return tag + ' is styled visibility:' + style['visibility']
    if 'opacity' in style and _zero(style['opacity']):
        return tag + ' is styled opacity:0'
    overflow = ' '.join(style.get(k, '') for k in ('overflow', 'overflow-x', 'overflow-y')).split()
    if 'hidden' in overflow and any(_zero(style[k]) for k in ('height', 'width', 'max-height') if k in style):
        return tag + ' is styled to a size of 0 with overflow hidden'
    if node.tag in ('template', 'noscript'):
        return 'it is or sits inside ' + tag
    return None


def _closed(node):
    return node.tag == 'details' and 'open' not in node.attrs


def hidden_by(node):
    """Why the node is hidden as section 3 of the contract gives it, or None.

    Hidden: the node, or any element it sits inside up to the top of the
    document, hides itself (see _hides), or it sits inside a closed <details>
    other than in its <summary>, which a browser shows."""
    child = None
    while node is not None:
        why = _hides(node)
        if why:
            return why
        if _closed(node) and child is not None and child.tag != 'summary':
            return 'it sits inside a closed <details>, outside its <summary>'
        child, node = node, node.parent
    return None


def holds_words(words):
    """At least one letter or digit."""
    return re.search(r'[^\W_]', words) is not None


def assert_shown(nodes, where, what):
    """Every one of `nodes`, parts the check reads, is shown: it holds words and is not hidden."""
    for n in nodes:
        why = hidden_by(n)
        assert why is None, where + ': the ' + what + ' part ' + n.describe() + ' is hidden: ' + why
        assert holds_words(n.text()), where + ': the ' + what + ' part ' + n.describe() + ' holds no words: no letter or digit is shown in it'


def author_words(author):
    """The words section 3 of the contract gives for an author."""
    def given(v):
        return v if v else 'not recorded'
    if author['kind'] == 'ai-run':
        model = 'Model: ' + author['model'] + '.' if author['model'] else 'Model not recorded.'
        note = (', ' + author['note']) if author['note'] else ''
        return 'AI run: ' + given(author['tool']) + note + '. ' + model
    if author['kind'] == 'person-in-field':
        return 'A person in the field: ' + given(author['name']) + '.'
    return 'A person with AI: ' + given(author['name']) + ', using ' + given(author['tool']) + '.'


def assert_author(node, author, where, outside=()):
    found = node.parts('author', outside)
    assert found, where + ': no author part'
    assert any(a.attrs.get('data-kind') == author['kind'] for a in found), (
        where + ': no author part with data-kind="' + author['kind'] + '"; found ' + str([a.describe() for a in found]))
    assert_shown(found, where, 'author')
    words = author_words(author)
    assert any(words in norm(a.text()) for a in found), (
        where + ': the author should read "' + words + '"; it reads ' + str([a.text() for a in found]))


def assert_written(node, line, where):
    found = node.parts('written', ('version', 'replaced'))
    assert found, where + ': no written part'
    assert_shown(found, where, 'written')
    assert any(shows_date(w, line['written']) for w in found), (
        where + ': the written part has no <time> for ' + line['written'] + '; it reads ' + str([w.text() for w in found]))


def assert_sources(node, evidence, where, outside=()):
    """Each source of `evidence` is a source part with its id, a link to it and the place in it."""
    found = node.parts('source', outside)
    assert found, where + ': no source part'
    assert_shown(found, where, 'source')
    for e in evidence:
        source = SOURCES[e['source']]
        mine = [s for s in found if s.attrs.get('data-source') == e['source']]
        assert mine, where + ': no source part with data-source="' + e['source'] + '"; found ' + str([s.describe() for s in found])
        if source.get('link'):
            assert any(links_out(s, source['link']) for s in mine), (
                where + ': the source part for ' + e['source'] + ' holds no link to ' + source['link'] + ', letter for letter')
        assert any(same_words(e['where'], s.text()) for s in mine), (
            where + ': the source part for ' + e['source'] + ' does not show where in it: "' + e['where'] + '"; it reads '
            + str([s.text() for s in mine]))


def assert_reports(node, line, where):
    holders = node.parts('reports', ('version', 'replaced'))
    assert holders, where + ': no reports part'
    assert_shown(holders[:1], where, 'reports')
    reports = holders[0].parts('report')
    if line['reports']:
        assert sorted(r.attrs.get('data-kind') for r in reports) == sorted(r['kind'] for r in line['reports']), (
            where + ': the reports part should hold a report for each of ' + str([r['kind'] for r in line['reports']])
            + '; it holds ' + str([r.describe() for r in reports]))
        assert_shown(reports, where, 'report')
    else:
        assert not reports, where + ': the line has no reports, but the page shows ' + str([r.describe() for r in reports])
        none = holders[0].parts('none')
        assert none, where + ': a line with no reports should hold a none part with words, saying reporting is not open yet'
        assert_shown(none[:1], where, 'none')


def assert_checked(node, line, where):
    holders = node.parts('checked', ('version', 'replaced'))
    assert holders, where + ': no checked part'
    assert_shown(holders[:1], where, 'checked')
    checks = holders[0].parts('check')
    if line['checks']:
        assert sorted(c.attrs.get('data-kind') for c in checks) == sorted(c['kind'] for c in line['checks']), (
            where + ': the checked part should hold a check for each of ' + str([c['kind'] for c in line['checks']])
            + '; it holds ' + str([c.describe() for c in checks]))
        assert_shown(checks, where, 'check')
    else:
        assert not checks, where + ': nothing has checked the line, but the page shows ' + str([c.describe() for c in checks])
        none = holders[0].parts('none')
        assert none, where + ': a line with no checks should hold a none part in its checked part'
        assert_shown(none[:1], where, 'none')
        assert NOTHING_CHECKED in norm(holders[0].text()), (
            where + ': a line\'s own page should say "' + NOTHING_CHECKED + '"; it reads ' + repr(holders[0].text()))


def statement(node, where):
    found = node.parts('statement', ('version', 'replaced'))
    assert len(found) == 1, where + ': there should be one statement part with words; found ' + str(len(found))
    assert_shown(found, where, 'statement')
    return norm(found[0].text())


def version_parts(node, line, where):
    """The version parts of a line or version page, by number. Each version must be there once."""
    found = {}
    for v in node.parts('version'):
        found.setdefault(v.attrs.get('data-n'), []).append(v)
    want = [str(v['n']) for v in line['versions']]
    assert sorted(found) == sorted(want) and all(len(found[n]) == 1 for n in want), (
        where + ': there should be one version part for each of ' + str(want) + '; found ' + str({k: len(v) for k, v in found.items()}))
    assert_shown([found[n][0] for n in want], where, 'version')
    return {int(n): found[n][0] for n in want}
