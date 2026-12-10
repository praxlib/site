"""Helpers for the method page checks in test_method_page.py.

The site is built once for the whole run, with the command the slice 1
contract names:

    praxlib build <records folder> <out folder> --made-up

run as `python -m praxlib.cli build ...` on checks/records/, into a temporary
folder. While that command does not exist, every check fails and says so.

Pages are read with Python's own html.parser. A part of a page is found only
the way section 3 of the contract gives: by `data-page`, `data-part` and the
attributes it names.
"""
import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')

_built = {}


class BuildMissing(AssertionError):
    pass


def site():
    """Build the site once and return its folder. Fail if the build cannot run."""
    if 'error' in _built:
        raise BuildMissing(_built['error'])
    if 'out' in _built:
        return _built['out']
    tmp = tempfile.mkdtemp(prefix='praxlib-method-page-')
    atexit.register(shutil.rmtree, tmp, True)
    out = os.path.join(tmp, 'site')
    env = dict(os.environ)
    src = os.path.join(ROOT, 'src')
    env['PYTHONPATH'] = src + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    command = [sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up']
    run = subprocess.run(command, cwd=tmp, env=env, capture_output=True, text=True)
    said = (run.stdout + run.stderr).strip()
    if run.returncode != 0 or not os.path.isdir(out):
        _built['error'] = (
            'The build command the contract names does not work yet: '
            '`python -m praxlib.cli build <records> <out> --made-up` ended with '
            + str(run.returncode) + ' and wrote no site. Until `praxlib build` exists, this check cannot pass. '
            'What it printed, first lines: ' + ' | '.join(said.splitlines()[:3]))
        raise BuildMissing(_built['error'])
    _built['out'] = out
    return out


# Records ----------------------------------------------------------------

def record(record_id):
    kind = {'m': 'methods', 'p': 'problems', 'l': 'lines', 's': 'sources', 'f': 'fields'}[record_id[0]]
    with open(os.path.join(RECORDS, kind, record_id + '.json'), encoding='utf-8') as f:
        return json.load(f)


def lines():
    folder = os.path.join(RECORDS, 'lines')
    for name in sorted(os.listdir(folder)):
        with open(os.path.join(folder, name), encoding='utf-8') as f:
            yield json.load(f)


def author_words(author):
    """The words section 3 of the contract gives for an author."""
    def given(value):
        return value if value else 'not recorded'
    kind = author['kind']
    if kind == 'ai-run':
        model = 'Model: ' + author['model'] + '.' if author.get('model') else 'Model not recorded.'
        return 'AI run: ' + given(author.get('tool')) + ', ' + given(author.get('note')) + '. ' + model
    if kind == 'person-in-field':
        return 'A person in the field: ' + given(author.get('name')) + '.'
    return 'A person with AI: ' + given(author.get('name')) + ', using ' + given(author.get('tool')) + '.'


MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']


def shows_date(el, iso):
    """True when the element shows the date: a <time> with that datetime, the
    date as written in the record, or in British words such as 9 December 2026."""
    if any(t.attrs.get('datetime') == iso for t in el.find_all(tag='time')):
        return True
    y, m, d = iso.split('-')
    words = str(int(d)) + ' ' + MONTHS[int(m) - 1] + ' ' + y
    text = el.text()
    return iso in text or words in text


# Pages ------------------------------------------------------------------

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Element:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def text(self):
        out = []
        for c in self.children:
            out.append(c if isinstance(c, str) else c.text())
        return re.sub(r'\s+', ' ', ' '.join(out)).strip()

    def walk(self):
        for c in self.children:
            if isinstance(c, Element):
                yield c
                yield from c.walk()

    def find_all(self, tag=None, **attrs):
        found = []
        for el in self.walk():
            if tag and el.tag != tag:
                continue
            if all(el.attrs.get(k.replace('_', '-')) == v for k, v in attrs.items()):
                found.append(el)
        return found

    def parts(self, name, **attrs):
        return self.find_all(data_part=name, **attrs)

    def links(self):
        """Every href in the element, its own included: a part may be the <a> itself."""
        anchors = ([self] if self.tag == 'a' else []) + self.find_all(tag='a')
        return [a.attrs.get('href', '') for a in anchors]


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element('#root', {})
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        el = Element(tag, [(k, v if v is not None else '') for k, v in attrs], self.at)
        self.at.children.append(el)
        if tag not in VOID:
            self.at = el

    def handle_startendtag(self, tag, attrs):
        self.at.children.append(Element(tag, [(k, v or '') for k, v in attrs], self.at))

    def handle_endtag(self, tag):
        el = self.at
        while el is not self.root and el.tag != tag:
            el = el.parent
        if el is not self.root:
            self.at = el.parent

    def handle_data(self, data):
        self.at.children.append(data)


class Page:
    def __init__(self, address, root):
        self.address = address
        self.root = root
        mains = root.find_all(tag='main')
        assert mains, 'The page at ' + address + ' has no <main>.'
        self.main = mains[0]

    def parts(self, name, **attrs):
        return self.main.parts(name, **attrs)

    def one(self, name, **attrs):
        found = self.parts(name, **attrs)
        assert len(found) == 1, ('Expected one ' + name + ' part with ' + repr(attrs) + ' on ' + self.address
                                 + ', found ' + str(len(found)) + '.')
        return found[0]

    def goes_to(self, href, address):
        """True when a link on this page leads to the site address given."""
        target = urlsplit(urljoin('https://site.invalid' + self.address, href))
        return target.netloc == 'site.invalid' and target.path in (address, address + 'index.html')


def page(address):
    """Open a built page by its address, such as /m/m-2npvex/."""
    out = site()
    path = os.path.join(out, *address.strip('/').split('/'), 'index.html')
    assert os.path.isfile(path), 'The build wrote no page at ' + address + ' (no file ' + path + ').'
    with open(path, encoding='utf-8') as f:
        parser = _Parser()
        parser.feed(f.read())
        parser.close()
    return Page(address, parser.root)


def method_page(method_id):
    p = page('/m/' + method_id + '/')
    assert p.main.attrs.get('data-page') == 'method' and p.main.attrs.get('data-id') == method_id, (
        '/m/' + method_id + '/ should have <main data-page="method" data-id="' + method_id + '">, it has '
        + repr({k: v for k, v in p.main.attrs.items() if k.startswith('data-')}))
    return p


def names():
    path = os.path.join(site(), 'names.json')
    assert os.path.isfile(path), 'The build wrote no names.json.'
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def method_ids_for_name(name):
    """The method ids names.json gives for a name, matched as the contract's
    search matches it: ignoring capitals, hyphens and spacing."""
    def key(s):
        return re.sub(r'[\s\-]+', '', s).casefold()
    return {e['id'] for e in names() if key(e.get('name') or '') == key(name) and (e.get('id') or '').startswith('m-')}


def assert_source(part, source_id, where, what):
    """A `source` part inside `part` holds a link to the source and its where."""
    src = record(source_id)
    sources = part.parts('source')
    ok = [s for s in sources if src['link'] in s.links() and where in s.text()]
    assert ok, (what + ': no source part links to ' + src['link'] + ' with "' + where + '". Source parts found: '
                + repr([(s.links(), s.text()) for s in sources]))
