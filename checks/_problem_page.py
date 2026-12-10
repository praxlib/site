"""Helpers for the checks of the problem page (slice 1).

The site is built once for the test run, by the command the slice 1 contract
names, on the made-up test set in checks/records:

    python -m praxlib.cli build checks/records <out folder> --made-up

Pages are read with Python's own html.parser, and parts of a page are found
only by the data- attributes that section 3 of the contract gives.
"""
import atexit
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')

_built = {}


# ---------------------------------------------------------------- records

def records(kind):
    """Every test record of one kind ('lines', 'problems', ...), by id."""
    found = {}
    for path in glob.glob(os.path.join(RECORDS, kind, '*.json')):
        with open(path, encoding='utf-8') as f:
            record = json.load(f)
        found[record['id']] = record
    return found


def lines_of(claim):
    return [line for line in records('lines').values() if line.get('claim') == claim]


# ---------------------------------------------------------------- the build

def site():
    """Build the site once for the run and return the out folder.

    Fails the calling check, with a message saying why, when the build command
    does not exist yet or does not build.
    """
    if 'out' not in _built:
        _built.update(_build())
    if _built.get('fault'):
        pytest.fail(_built['fault'], pytrace=False)
    return _built['out']


def _build():
    folder = tempfile.mkdtemp(prefix='praxlib-problem-page-')
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    out = os.path.join(folder, 'out')
    command = [sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up']
    env = dict(os.environ)
    env['PYTHONPATH'] = os.path.join(ROOT, 'src') + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    try:
        run = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        return {'out': out, 'fault': 'praxlib build did not finish within 10 minutes on the test set.'}
    said = (run.stdout + run.stderr).strip()
    last = ' | '.join(said.splitlines()[-3:]) or 'no output'
    if run.returncode != 0:
        if 'praxlib build' not in said and ('praxlib check' in said or 'No module named' in said):
            first = ' | '.join(l.strip() for l in said.splitlines()[:3] if l.strip())
            fault = ('The build command does not exist yet: "python -m praxlib.cli build <records folder> <out folder> --made-up" '
                     'ended with ' + str(run.returncode) + ' and printed only: ' + first)
        else:
            fault = 'praxlib build failed on checks/records (it ended with ' + str(run.returncode) + '): ' + last
        return {'out': out, 'fault': fault}
    if not os.path.isfile(os.path.join(out, 'index.html')):
        return {'out': out, 'fault': 'praxlib build ended with 0 but wrote no index.html in the out folder: ' + last}
    return {'out': out, 'fault': None}


# ---------------------------------------------------------------- pages

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Element:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def walk(self):
        for child in self.children:
            if isinstance(child, Element):
                yield child
                yield from child.walk()

    def text(self):
        """The words inside, with spacing squeezed."""
        bits = []
        for child in self.children:
            if isinstance(child, Element):
                if child.tag not in ('script', 'style', 'template'):
                    bits.append(child.text())
            else:
                bits.append(child)
        return ' '.join(' '.join(bits).split())

    def parts(self, name, **attrs):
        """Every element inside with data-part=name and the given data- attributes."""
        found = []
        for el in self.walk():
            if el.attrs.get('data-part') != name:
                continue
            if all(el.attrs.get('data-' + k.replace('_', '-')) == v for k, v in attrs.items()):
                found.append(el)
        return found

    def links(self):
        return [el for el in self.walk() if el.tag == 'a' and el.attrs.get('href')]

    def hidden_by(self):
        """Why this element cannot be seen with scripts off, or None."""
        el = self
        while el is not None:
            style = (el.attrs.get('style') or '').replace(' ', '').lower()
            if 'hidden' in el.attrs:
                return '<' + el.tag + '> carries the hidden attribute'
            if el.attrs.get('aria-hidden') == 'true':
                return '<' + el.tag + '> is aria-hidden'
            if 'display:none' in style or 'visibility:hidden' in style:
                return '<' + el.tag + '> is styled out of sight'
            if el.tag in ('template', 'noscript'):
                return 'it sits inside <' + el.tag + '>'
            parent = el.parent
            if parent is not None and parent.tag == 'details' and 'open' not in parent.attrs and el.tag != 'summary':
                return 'it sits inside a closed <details>'
            el = parent
        return None


class _Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Element('#document', {})
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        el = Element(tag, attrs, self.at)
        self.at.children.append(el)
        if tag not in VOID:
            self.at = el

    def handle_startendtag(self, tag, attrs):
        self.at.children.append(Element(tag, attrs, self.at))

    def handle_endtag(self, tag):
        el = self.at
        while el is not None and el.tag != tag:
            el = el.parent
        if el is not None and el.parent is not None:
            self.at = el.parent

    def handle_data(self, data):
        self.at.children.append(data)


def parse(html):
    tree = _Tree()
    tree.feed(html)
    tree.close()
    return tree.root


def problem_page(problem_id):
    """The <main data-page="problem" data-id=...> of one problem's page."""
    path = os.path.join(site(), 'p', problem_id, 'index.html')
    assert os.path.isfile(path), 'The build wrote no page for problem ' + problem_id + ' at p/' + problem_id + '/index.html'
    with open(path, encoding='utf-8') as f:
        root = parse(f.read())
    mains = [el for el in root.walk() if el.tag == 'main']
    assert len(mains) == 1, 'p/' + problem_id + '/index.html has ' + str(len(mains)) + ' <main> elements, not one'
    main = mains[0]
    assert main.attrs.get('data-page') == 'problem', 'p/' + problem_id + '/ has data-page=' + repr(main.attrs.get('data-page')) + ', not "problem"'
    assert main.attrs.get('data-id') == problem_id, 'p/' + problem_id + '/ has data-id=' + repr(main.attrs.get('data-id'))
    return main


def links_to(element, url):
    """The links inside `element` whose href is `url`, ignoring a trailing slash."""
    want = url.rstrip('/')
    return [a for a in element.links() if a.attrs['href'].rstrip('/') == want]


# Any host will do: it only gives urljoin an absolute address to work from.
_SITE = 'https://praxlib.invalid'


def page_address(kind, record_id):
    """The address section 2 of the contract gives the page of a record, as /p/<id>/."""
    return '/' + kind + '/' + record_id + '/'


def links_to_page(element, here, there):
    """Links inside `element` that lead to the address `there`, read from the page at `here`.

    Each href is worked out against the address of the page it is on, as a
    browser does, so "../p-3synwn/" on /p/p-hwn3hk/ leads to /p/p-3synwn/. It
    leads to `there` when it lands on that address or on its index.html. A
    link to another host does not count.
    """
    want = {there, there + 'index.html'}
    found = []
    for a in element.links():
        to = urlsplit(urljoin(_SITE + here, a.attrs['href'].strip()))
        if to.scheme + '://' + to.netloc == _SITE and to.path in want:
            found.append(a)
    return found


def links_to_problem(element, here, problem_id):
    """Links inside `element`, on the page at `here`, to the page of a problem."""
    return links_to_page(element, here, page_address('p', problem_id))
