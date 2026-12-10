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
    """The words section 3 of the contract gives for an author. A missing model
    reads "Model not recorded."; a missing tool or name reads "not recorded" in
    its place; a missing note is left out, with its comma."""
    def given(value):
        return value if value else 'not recorded'
    kind = author['kind']
    if kind == 'ai-run':
        model = 'Model: ' + author['model'] + '.' if author.get('model') else 'Model not recorded.'
        note = ', ' + author['note'] if author.get('note') else ''
        return 'AI run: ' + given(author.get('tool')) + note + '. ' + model
    if kind == 'person-in-field':
        return 'A person in the field: ' + given(author.get('name')) + '.'
    return 'A person with AI: ' + given(author.get('name')) + ', using ' + given(author.get('tool')) + '.'


def same_name(name, words):
    """Whether `name` stands in `words`, compared without regard to capitals, as
    section 3 of the contract compares names."""
    return name.casefold() in words.casefold()


def same_words(wording, words):
    """Whether a wording that comes from a record stands in `words`, compared
    without regard to capitals as names are. Only the words the contract fixes
    letter for letter, and link addresses, are compared exactly."""
    return ' '.join(wording.split()).casefold() in words.casefold()


def shows_date(el, iso):
    """True when the element shows the date as the contract gives it: a <time>
    whose datetime is the date as 2026-12-09, shown, with words inside. The
    words are the builder's to choose."""
    return any(t.attrs.get('datetime') == iso and holds_words(t.text()) and hidden_by(t) is None
               for t in ([el] if el.tag == 'time' else []) + el.find_all(tag='time'))


# Shown and not hidden -----------------------------------------------------

_LENGTH = re.compile(r'[+-]?(\d+\.?\d*|\.\d+)([a-z%]*)')


def _zero(value):
    m = _LENGTH.fullmatch(value.replace(' ', ''))
    return bool(m) and float(m.group(1)) == 0


def _style(el):
    found = {}
    for declaration in (el.attrs.get('style') or '').split(';'):
        if ':' in declaration:
            key, value = declaration.split(':', 1)
            found[key.strip().lower()] = value.lower().replace('!important', '').strip()
    return found


def _hides(el):
    """Why this one element hides itself and everything inside it, or None: a
    `hidden` attribute, aria-hidden="true", a style that hides it
    (display:none; visibility:hidden or collapse; opacity:0; a height, width or
    max-height of 0 with overflow:hidden), or being a <template> or a
    <noscript>. A closed <details> is dealt with apart: it still shows its
    <summary>."""
    tag = '<' + el.tag + '>'
    if 'hidden' in el.attrs:
        return tag + ' has the hidden attribute'
    if (el.attrs.get('aria-hidden') or '').strip().lower() == 'true':
        return tag + ' has aria-hidden="true"'
    style = _style(el)
    if style.get('display') == 'none':
        return tag + ' is styled display:none'
    if style.get('visibility') in ('hidden', 'collapse'):
        return tag + ' is styled visibility:' + style['visibility']
    if 'opacity' in style and _zero(style['opacity']):
        return tag + ' is styled opacity:0'
    overflow = ' '.join(style.get(k, '') for k in ('overflow', 'overflow-x', 'overflow-y')).split()
    if 'hidden' in overflow and any(_zero(style[k]) for k in ('height', 'width', 'max-height') if k in style):
        return tag + ' is styled to a size of 0 with overflow hidden'
    if el.tag in ('template', 'noscript'):
        return 'it is or sits inside ' + tag
    return None


def _closed(el):
    return el.tag == 'details' and 'open' not in el.attrs


def hidden_by(el):
    """Why the element is hidden as section 3 of the contract gives it, or None.

    Hidden: the element, or any element it sits inside up to the top of the
    document, hides itself (see _hides), or it sits inside a closed <details>
    other than in its <summary>, which a browser shows."""
    child = None
    while el is not None:
        why = _hides(el)
        if why:
            return why
        if _closed(el) and child is not None and child.tag != 'summary':
            return 'it sits inside a closed <details>, outside its <summary>'
        child, el = el, el.parent
    return None


def holds_words(words):
    """At least one letter or digit."""
    return re.search(r'[^\W_]', words) is not None


def shown(part, what):
    """Assert that a part is shown to the reader: it holds words and is not hidden."""
    why = hidden_by(part)
    assert why is None, what + ' is hidden: ' + why + '.'
    assert holds_words(part.text()), what + ' holds no words: no letter or digit is shown in it.'
    return part


# Pages ------------------------------------------------------------------

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Element:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def text(self):
        """The words a reader is shown inside: anything hidden inside (see
        hidden_by), scripts and styles are left out."""
        out = []
        closed = _closed(self)
        for c in self.children:
            if isinstance(c, str):
                if not closed:
                    out.append(c)
            elif c.tag in ('script', 'style') or _hides(c) or (closed and c.tag != 'summary'):
                continue
            else:
                out.append(c.text())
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

    def shown_anchors(self):
        """Every <a> in the element that is shown, its own included: a part may be the <a> itself."""
        anchors = ([self] if self.tag == 'a' else []) + self.find_all(tag='a')
        return [a for a in anchors if hidden_by(a) is None]

    def links(self):
        """Every href of a shown link in the element."""
        return [a.attrs.get('href', '') for a in self.shown_anchors()]

    def first_link(self):
        """The href of the first shown link in the element, in the order of the
        page, the element itself first. None if none."""
        hrefs = [a.attrs['href'] for a in self.shown_anchors() if 'href' in a.attrs]
        return hrefs[0] if hrefs else None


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
        return shown(found[0], 'The ' + name + ' part with ' + repr(attrs) + ' on ' + self.address)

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
    """A shown `source` part inside `part` holds a link to the source, whose
    address is the source record's `link` letter for letter, and its where."""
    src = record(source_id)
    sources = part.parts('source')
    ok = [s for s in sources if src['link'] in s.links() and same_words(where, s.text())]
    assert ok, (what + ': no source part links to ' + src['link'] + ', letter for letter, with "' + where
                + '". Source parts found: ' + repr([(s.links(), s.text()) for s in sources]))
    for s in ok:
        shown(s, what + ', its source part for ' + source_id)
