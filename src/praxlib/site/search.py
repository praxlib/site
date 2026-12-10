"""The search page, at /search/?q=, and what search needs. Belongs to the builder of Find.

Search runs in the reader's browser (contract, section 2). The page holds the
search box and an empty place for results; `search.mjs` reads the words typed
from the address and fills it. It matches them against names.json with
`match.mjs`, whose rules tests/test_search_match.py runs under Node, and asks
Pagefind, a search tool that needs no server, for the words on the pages of
methods and problems. `records.json` gives it what names.json does not hold:
the shared name and tile of every method and problem, a problem's broader
problem, and the shared name of every field.

Pagefind is run once the pages are written, in `after()`. It is the npm
package `pagefind`, pinned in build/package.json and installed with `npm ci`
in build/; `after()` runs its program for this machine directly, so Node is
needed to install it but not to build. Set PAGEFIND to a Pagefind program to
use another. When there is none, the build stops with SEARCH_TOOL_MISSING.
"""
import json
import os
import platform
import re
import subprocess
from subprocess import SubprocessError
import sys
from importlib import resources

from . import addresses, layout

KIND = 'search'
TITLE = 'Search'
LABEL = "Search methods, problems and any field's own words"

# The folder of the praxlib clone this module sits in, where build/node_modules is.
CLONE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
NODE_MODULES = os.path.join(CLONE, 'build', 'node_modules')

MISSING = ('Pagefind, the search tool, is not installed, so search cannot be built: run "npm ci" in the build '
           'folder of praxlib, or set PAGEFIND to where its program is.')


def form(address, value=None):
    """The search box, sending the words typed to /search/?q=."""
    return ('<form class="search" role="search"' + layout.attrs(action=addresses.link(address, addresses.SEARCH), method='get') + '>\n'
            '<label for="q">' + layout.esc(LABEL) + '</label>\n'
            '<input class="box" id="q" name="q" type="search" autocomplete="off"' + layout.attrs(value=value) + '>\n'
            '<button class="btn" type="submit">Search</button>\n'
            '</form>\n')


def without_scripts(address):
    """What search needs, and the pages that need nothing, shown when scripts are off."""
    def to(where, words):
        return '<a href="' + layout.esc(addresses.link(address, where)) + '">' + layout.esc(words) + '</a>'
    return ('<noscript><div class="note">'
            '<strong>Search runs in your browser, so it needs scripts turned on.</strong>'
            '<span>The other pages read in full without scripts, such as ' + to(addresses.RULES, 'the rules')
            + '. But there is no list of methods or problems yet, so with scripts off most of their pages '
            'cannot be reached. Any that can are reached by following links on from '
            + to(addresses.NOT, 'what praxlib does not do') + '.</span>'
            '</div></noscript>\n')


def config(address):
    """Where the script finds each file and page, as paths from the search page."""
    def link(to):
        return addresses.link(address, to)
    return {
        'names': link(addresses.NAMES),
        'records': link(addresses.SEARCH_RECORDS),
        'pagefind': addresses.link(addresses.SEARCH_SCRIPT, addresses.PAGEFIND_SCRIPT),
        'pagefindFolder': link(addresses.PAGEFIND),
        'pages': {'method': link(addresses.method('{id}')), 'problem': link(addresses.problem('{id}'))},
        'addresses': {'method': addresses.method('{id}'), 'problem': addresses.problem('{id}')},
    }


def script_json(value):
    """JSON to sit inside a <script> element."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True).replace('</', '<\\/')


def page_body(address):
    return (layout.heading(TITLE)
            + form(address)
            + '<p class="small muted">Describe your problem in your own words, or type a name you know for a method. '
              'A short form, or a slip of one letter in a longer name, may also find it.</p>\n'
            + '<div id="search-results" class="results" aria-live="polite" hidden></div>\n'
            + without_scripts(address)
            + '<script type="application/json" id="search-config">' + script_json(config(address)) + '</script>\n'
            + '<script type="module"' + layout.attrs(src=addresses.link(address, addresses.SEARCH_SCRIPT)) + '></script>\n')


def lines_summary(site):
    """How many lines there are, how many each kind of author wrote, and how
    many have a check: what the note under the results says, worked out here
    from the records and never written down by hand."""
    by = {}
    for l in site.lines.values():
        by[l['author']['kind']] = by.get(l['author']['kind'], 0) + 1
    return {'lines': len(site.lines), 'by': dict(sorted(by.items())),
            'checked': sum(1 for l in site.lines.values() if l.get('checks'))}


def search_records(site):
    """records.json: what search shows of each record, beyond names.json."""
    return {
        'lines': lines_summary(site),
        'fields': {fid: f['prefLabel'] for fid, f in site.fields.items()},
        'methods': {mid: {'label': m['prefLabel'], 'tile': layout.tile(site, mid)} for mid, m in site.methods.items()},
        'problems': {pid: {'label': p['prefLabel'], 'tile': layout.tile(site, pid, big=True), 'broader': p.get('broader')}
                     for pid, p in site.problems.items()},
    }


def script(name):
    return resources.files('praxlib.site').joinpath(name).read_text(encoding='utf-8')


def files(site):
    address = addresses.SEARCH
    yield address, layout.page(site, address, KIND, '', TITLE, page_body(address))
    yield addresses.SEARCH_SCRIPT, script('search.mjs')
    yield addresses.SEARCH_MATCH, script('match.mjs')
    yield addresses.SEARCH_RECORDS, json.dumps(search_records(site), ensure_ascii=False, indent=1) + '\n'


# -- Pagefind, once the pages are written ------------------------------------

# The version of Pagefind the search page is written for, as build/package.json
# pins it (tests/test_build.py checks the two agree). search.mjs relies on what
# this version does, such as its noWorker option, so the build stops on any
# other unless PAGEFIND_ANY_VERSION=1 is set, on purpose.
PINNED_PAGEFIND = '1.6.0'
ANY_VERSION = 'PAGEFIND_ANY_VERSION'


def pagefind_version(program):
    """The version the Pagefind program reports, such as '1.6.0', or None."""
    try:
        # As after() runs it, so tools/scale_measure.py, which times that, can stand in for subprocess.
        run = subprocess.run([program, '--version'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    except (OSError, SubprocessError):
        return None
    found = re.search(r'(\d+\.\d+\.\d+)', run.stdout + run.stderr)
    return found.group(1) if found else None


def wrong_version(program):
    """The sentence that stops the build when the program is not the pinned
    version, or None when it is, or when PAGEFIND_ANY_VERSION=1 is set."""
    if os.environ.get(ANY_VERSION) == '1':
        return None
    version = pagefind_version(program)
    if version == PINNED_PAGEFIND:
        return None
    return ('Pagefind, the search tool, at ' + program + ' is ' + ('version ' + version if version else 'of a version it does not say')
            + ', but search is written for version ' + PINNED_PAGEFIND + ', pinned in build/package.json: run "npm ci" in the '
            'build folder of praxlib, or set ' + ANY_VERSION + '=1 to build with this one on purpose.')

def pagefind_program():
    """The Pagefind program to run, or None when there is none."""
    given = os.environ.get('PAGEFIND')
    if given:
        return given if os.path.isfile(given) else None
    system = {'win32': 'windows', 'linux': 'linux', 'darwin': 'darwin'}.get(sys.platform, sys.platform)
    machine = platform.machine().lower()
    arch = {'x86_64': 'x64', 'amd64': 'x64', 'aarch64': 'arm64', 'arm64': 'arm64'}.get(machine, machine)
    folder = os.path.join(NODE_MODULES, '@pagefind', system + '-' + arch, 'bin')
    for name in ('pagefind_extended', 'pagefind'):
        path = os.path.join(folder, name + ('.exe' if system == 'windows' else ''))
        if os.path.isfile(path):
            return path
    return None


def after(site, folder):
    """Index the words on the page of every method and problem with Pagefind."""
    from .build import SEARCH_TOOL_MISSING, BuildError  # here, since build.py imports this module
    program = pagefind_program()
    if program is None:
        raise BuildError(MISSING, SEARCH_TOOL_MISSING)
    other = wrong_version(program)
    if other:
        raise BuildError(other, SEARCH_TOOL_MISSING)
    pages = '{' + addresses.file(addresses.method('x')).split('/')[0] + ',' + addresses.file(addresses.problem('x')).split('/')[0] + '}/*/index.html'
    out = os.path.dirname(addresses.file(addresses.PAGEFIND_SCRIPT))
    # Run in the site folder, so that no Pagefind settings file elsewhere is read.
    run = subprocess.run([program, '--site', '.', '--output-subdir', out, '--glob', pages,
                          '--root-selector', 'main', '--silent'],
                         cwd=folder, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if run.returncode != 0 or not os.path.isfile(os.path.join(folder, *addresses.file(addresses.PAGEFIND_SCRIPT).split('/'))):
        raise RuntimeError('Pagefind ended with ' + str(run.returncode) + ' and wrote no index. It said: '
                           + (run.stdout + run.stderr).strip())
    # Pagefind also writes ready-made search boxes, which this site does not
    # use; each file counts against the host's cap on files (contract, section 7).
    written = os.path.join(folder, out)
    for name in os.listdir(written):
        if name.startswith(UNUSED):
            os.remove(os.path.join(written, name))


UNUSED = ('pagefind-ui.', 'pagefind-modular-ui.', 'pagefind-component-ui.', 'pagefind-highlight.')
