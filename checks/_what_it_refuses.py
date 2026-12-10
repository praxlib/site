"""Helpers for the checks of What it refuses, in slice 1.

The site is built once for the test run, from the made-up test set in
checks/records, by the command the slice 1 contract names:

    praxlib build <records folder> <out folder> --made-up

run here as `python -m praxlib.cli build ...` into a temporary folder. While
that command is not there, or fails, every check that asks for the site fails
with a message that says so.

Pages are read with Python's own html.parser, and parts of a page are found
only as the contract's section 3 gives: `<main data-page data-id>`, and
elements with `data-part` and the attributes named for each part.
"""
import atexit
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import urlsplit

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')

_built = {}


def site():
    """Build the site once and return the folder it was written to."""
    if 'out' in _built:
        return _built['out']
    if 'trouble' in _built:
        pytest.fail(_built['trouble'], pytrace=False)
    tmp = tempfile.mkdtemp(prefix='praxlib-refuses-')
    atexit.register(shutil.rmtree, tmp, True)
    out = os.path.join(tmp, 'site')
    command = [sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up']
    env = dict(os.environ)
    env['PYTHONPATH'] = os.path.join(ROOT, 'src') + os.pathsep + env.get('PYTHONPATH', '')
    run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    if run.returncode != 0 or not os.path.isfile(os.path.join(out, 'index.html')):
        said = (run.stdout + run.stderr).strip()
        if run.returncode == 2 and said.startswith('The praxlib command.'):
            # The command answers with its help text, and ends with 2, when it is not given a command it knows.
            _built['trouble'] = (
                'The build command does not exist yet. The contract names it as '
                '`praxlib build <records folder> <out folder> --made-up`, but `python -m praxlib.cli build` '
                'answers only with its help text. Every check here reads the built site, so each fails until '
                'that command is written.'
            )
        else:
            _built['trouble'] = (
                'The build command did not build the site: `python -m praxlib.cli build checks/records <out> --made-up` '
                'ended with ' + str(run.returncode) + ' and wrote '
                + ('an index.html' if os.path.isfile(os.path.join(out, 'index.html')) else 'no index.html')
                + '. What it said, last line: ' + ((said.splitlines() or ['nothing'])[-1].strip())
            )
        pytest.fail(_built['trouble'], pytrace=False)
    _built['out'] = out
    return out


# Reading pages

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

# Elements that break a run of words, so the words either side of them are not run together.
BLOCK = {
    'address', 'article', 'aside', 'blockquote', 'br', 'dd', 'details', 'div', 'dl', 'dt', 'figcaption', 'figure',
    'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav', 'ol', 'p', 'pre',
    'section', 'summary', 'table', 'td', 'th', 'tr', 'ul',
}


class Element:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = attrs
        self.parent = parent
        self.children = []

    def get(self, name, default=None):
        return self.attrs.get(name, default)

    def text(self):
        """The words in this element as a reader sees them, with every run of white space folded to one space."""
        return re.sub(r'\s+', ' ', self._raw()).strip()

    def _raw(self):
        bits = []
        for c in self.children:
            if isinstance(c, str):
                bits.append(c)
            elif c.tag in ('script', 'style', 'template'):
                continue
            elif c.tag in BLOCK:
                bits.append(' ' + c._raw() + ' ')
            else:
                bits.append(c._raw())
        return ''.join(bits)

    def walk(self):
        for c in self.children:
            if isinstance(c, Element):
                yield c
                yield from c.walk()

    def find_all(self, tag=None, **attrs):
        """Every element below this one with this tag (or any) and these attribute values.

        Attribute names use _ for -, so data_part='refusal' finds data-part="refusal".
        A value of True asks only that the attribute be there.
        """
        want = {k.replace('_', '-'): v for k, v in attrs.items()}
        found = []
        for e in self.walk():
            if tag is not None and e.tag != tag:
                continue
            if all((k in e.attrs) if v is True else e.attrs.get(k) == v for k, v in want.items()):
                found.append(e)
        return found

    def parts(self, name, **attrs):
        return self.find_all(data_part=name, **attrs)

    def links(self):
        return [a.get('href') for a in self.find_all('a') if a.get('href')]


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element('#document', {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        e = Element(tag, {k: (v if v is not None else '') for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(e)
        if tag not in VOID:
            self.stack.append(e)

    def handle_startendtag(self, tag, attrs):
        e = Element(tag, {k: (v if v is not None else '') for k, v in attrs}, self.stack[-1])
        self.stack[-1].children.append(e)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def file_for(address):
    """The file in the built folder for a page address such as /not/ or /m/<id>/."""
    path = urlsplit(address).path
    rel = path.strip('/')
    if path.endswith('/') or rel == '':
        rel = (rel + '/index.html') if rel else 'index.html'
    return os.path.join(site(), *rel.split('/'))


def page(address):
    """The <main> of the page at this address, after checking it is there and is one."""
    path = file_for(address)
    assert os.path.isfile(path), 'The build wrote no page for ' + address + ' (looked for ' + os.path.relpath(path, site()) + ').'
    with open(path, encoding='utf-8') as f:
        parser = _Parser()
        parser.feed(f.read())
        parser.close()
    mains = parser.root.find_all('main', data_page=True)
    assert len(mains) == 1, 'The page at ' + address + ' should have one <main data-page="...">; it has ' + str(len(mains)) + '.'
    return mains[0]


def resolve(href, from_address):
    """Where a link goes: ('outside', url), ('page', address) or ('none', href)."""
    parts = urlsplit(href)
    if parts.scheme in ('http', 'https'):
        return 'outside', href
    if parts.scheme or (not parts.path and parts.fragment):
        return 'none', href
    base = urlsplit(from_address).path
    if parts.path.startswith('/'):
        path = parts.path
    else:
        path = os.path.normpath(os.path.join(base if base.endswith('/') else os.path.dirname(base), parts.path)).replace('\\', '/')
        if parts.path.endswith('/') and not path.endswith('/'):
            path += '/'
    return 'page', path


def useful_links(element, from_address):
    """The links in an element that go to a page the build wrote, other than the page it is on, or outside the site."""
    good = []
    here = urlsplit(from_address).path.rstrip('/')
    for href in element.links():
        kind, where = resolve(href, from_address)
        if kind == 'outside':
            good.append(href)
        elif kind == 'page' and where.rstrip('/') != here:
            name = file_for(where if where.endswith('/') or '.' in where.rsplit('/', 1)[-1] else where + '/')
            if os.path.isfile(name):
                good.append(href)
    return good


# The refusals, as the contract's table gives them (section 3, "What it refuses")

# What praxlib does not do, for each data-refusal, word for word from the table.
REFUSALS = {
    'explains': 'write explanations of methods. It links to them, and takes a link in place of one',
    'judges': 'say whether a method suits a case, or whether a candidate is worth pursuing. It shows recorded uses, reasons and checks',
    'ranks': 'rank names, versions or fields',
    'rates': 'rate a method as good or bad',
    'sells': 'sell placement',
    'covers': 'show all new work in a field, only what is recorded here',
}


def sentence(kind):
    """The sentence a refusal of this kind on /not/ holds: "praxlib does not " and the table's text, with a full stop."""
    return 'praxlib does not ' + REFUSALS[kind] + '.'


def holds_sentence(text, kind):
    """Whether the refusal's words start with its sentence, exactly, and say more after it only past a space.

    `text` has its runs of white space folded to one space already. Nothing else is loosened: capitals,
    stops and commas must be as the table gives them.
    """
    want = sentence(kind)
    return text == want or text.startswith(want + ' ')


# Words about reactions on lines, which rest on proposed rulings and wait for slice 4: whole words and their plain forms.
REACTION_WORDS = re.compile(
    r"\b(?:(?:up|down)?vot(?:e|es|ed|ing|er|ers)"
    r"|react(?:s|ed|ing|ion|ions)?"
    r"|report(?:s|ed|ing|er|ers)?"
    r"|flag(?:s|ged|ging)?"
    r"|unclear"
    r"|wrong(?:ly)?)\b",
    re.I,
)


def reaction_words(text):
    return [m.group(0) for m in REACTION_WORDS.finditer(text)]


# Reading records

def records(kind):
    found = []
    for path in sorted(glob.glob(os.path.join(RECORDS, kind, '*.json'))):
        with open(path, encoding='utf-8') as f:
            found.append(json.load(f))
    return found


def by_id(kind):
    return {r['id']: r for r in records(kind)}


# The refusals on /not/

def refusal_on_not(kind):
    """The one refusal part of this kind on /not/, after checking it holds its sentence and a working link."""
    main = page('/not/')
    assert main.get('data-page') == 'not', '/not/ should be <main data-page="not">; it is data-page="' + str(main.get('data-page')) + '".'
    found = main.parts('refusal', data_refusal=kind)
    assert len(found) == 1, '/not/ should hold one refusal part with data-refusal="' + kind + '"; it holds ' + str(len(found)) + '.'
    refusal = found[0]
    text = refusal.text()
    assert holds_sentence(text, kind), (
        'The "' + kind + '" refusal on /not/ should start with the sentence from the contract\'s table, word for word: '
        + repr(sentence(kind)) + '. It reads: ' + repr(text))
    assert useful_links(refusal, '/not/'), (
        'The "' + kind + '" refusal on /not/ should point somewhere useful: a link to a page the build wrote, '
        'or outside the site. Its links: ' + repr(refusal.links())
    )
    return refusal


def links_to_not(element, from_address):
    """Whether the element holds a link to the /not/ page, and the build wrote that page."""
    if not os.path.isfile(file_for('/not/')):
        return False
    for href in element.links():
        kind, where = resolve(href, from_address)
        if kind == 'page' and where in ('/not', '/not/', '/not/index.html'):
            return True
    return False
