"""The address and file of every page, and links from one page to another.

Section 2 of contracts/slice-1.md fixes these. Every other module asks here for
an address, a file or a link, and never builds one itself.

An address is the path a reader sees, such as /m/m-2npvex/. Its file is the
path, inside the out folder, of the file that holds it, such as
m/m-2npvex/index.html. Links between pages are written as paths from the page
they sit on, such as ../../p/p-jymb29/, so the built folder reads the same
wherever it is put.
"""
import posixpath

HOME = '/'
SEARCH = '/search/'
NOT = '/not/'
RULES = '/rules/'
NAMES = '/names.json'
STYLESHEET = '/style.css'
# Search's own files, which search.py writes, and the folder Pagefind writes its index into
SEARCH_SCRIPT = '/search/search.mjs'
SEARCH_MATCH = '/search/match.mjs'
SEARCH_RECORDS = '/search/records.json'
PAGEFIND = '/pagefind/'
PAGEFIND_SCRIPT = '/pagefind/pagefind.js'


def method(method_id):
    return '/m/' + method_id + '/'


def problem(problem_id):
    return '/p/' + problem_id + '/'


def line(line_id):
    return '/l/' + line_id + '/'


def version(line_id, n):
    return '/l/' + line_id + '/v/' + str(n) + '/'


def record(record_id):
    """The address of the page of a method, a problem or a line, by its id."""
    by_kind = {'m': method, 'p': problem, 'l': line}
    if record_id[:2] not in ('m-', 'p-', 'l-'):
        raise ValueError(record_id + ' has no page of its own. Only methods, problems and lines do')
    return by_kind[record_id[0]](record_id)


def file(address):
    """The file, inside the out folder and with / between folders, that holds an address."""
    if not address.startswith('/'):
        raise ValueError('An address starts with /: ' + address)
    if address.endswith('/'):
        return address[1:] + 'index.html'
    return address[1:]


def link(from_address, to_address):
    """A link from the page at one address to another, as a path from the first.

    A page's own folder is where its links start from: a link from /m/a/ to
    /p/b/ is ../../p/b/. A link to a page keeps its closing /."""
    here = from_address if from_address.endswith('/') else posixpath.dirname(from_address) + '/'
    target = to_address.rstrip('/') or '/'
    rel = posixpath.relpath(target, here.rstrip('/') or '/')
    if to_address.endswith('/'):
        return './' if rel == '.' else rel + '/'
    return rel
