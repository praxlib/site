"""Helpers for the checks of Find (checks/test_find.py).

The checks build the site once from the made-up test records, serve the built
folder with Python's own file server on this machine, and open it at phone
size in Chromium with Playwright for Python, as section 2 of
contracts/slice-1.md says. The file server belongs to the checks, not to the
site.
"""
import functools
import glob
import http.server
import json
import os
import subprocess
import sys
import threading
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')

# How long a check waits for search, which runs in the reader's browser, to
# put something on the page.
WAIT_MS = 15000


class BuildMissing(Exception):
    """The build command is not there yet, or it did not write a site."""


def build(out):
    """Build the site from the test records into `out`, with the command the
    contract names. Raise BuildMissing, with a sentence saying why, when it
    cannot."""
    cmd = [sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up']
    env = dict(os.environ)
    env['PYTHONPATH'] = os.path.join(ROOT, 'src') + os.pathsep + env.get('PYTHONPATH', '')
    shown = 'python -m praxlib.cli build checks/records <out folder> --made-up'
    try:
        run = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        raise BuildMissing('The build command `' + shown + '` did not finish within 15 minutes.')
    said = (run.stdout + run.stderr).strip()
    tail = ' '.join(said.splitlines()[-6:]) or 'nothing'
    if run.returncode != 0:
        raise BuildMissing('praxlib build does not exist yet, or it failed: `' + shown + '` ended with '
                           + str(run.returncode) + '. It printed: ' + tail)
    for needed in ('index.html', os.path.join('search', 'index.html'), 'names.json'):
        if not os.path.exists(os.path.join(out, needed)):
            raise BuildMissing('`' + shown + '` ended with 0 but wrote no ' + needed.replace(os.sep, '/')
                               + ', so the site the contract describes has not been built.')


class _Quiet(http.server.SimpleHTTPRequestHandler):
    # Windows can map .js to text/plain, which stops a browser running it as a module.
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{
        '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
        '.wasm': 'application/wasm', '.css': 'text/css', '.html': 'text/html',
    })

    def log_message(self, *args):
        pass


def serve(folder):
    """Serve `folder` on a free port of this machine. Return (base address, server)."""
    handler = functools.partial(_Quiet, directory=folder)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:' + str(server.server_address[1]), server


def records(kind):
    """Every test record of one kind ('methods', 'problems', 'fields', 'sources', 'lines'), by id."""
    out = {}
    for path in glob.glob(os.path.join(RECORDS, kind, '*.json')):
        with open(path, encoding='utf-8') as f:
            r = json.load(f)
        out[r['id']] = r
    return out


def search_address(base, words):
    return base + '/search/?q=' + urllib.parse.quote(words)


def search(page, base, words):
    """Open the search page for `words` and wait until search has put a
    result, or the statement that nothing near was found, on the page."""
    page.goto(search_address(base, words))
    main = page.locator('main[data-page="search"]')
    assert main.count() == 1, ('The search page for ' + repr(words)
                               + ' has no <main data-page="search">, which the contract gives it.')
    try:
        page.wait_for_selector('main[data-page="search"] [data-part="result"], '
                               'main[data-page="search"] [data-part="none"]', timeout=WAIT_MS)
    except Exception:
        raise AssertionError('Searching ' + repr(words) + ' put no result and no "none" part on the page within '
                             + str(WAIT_MS // 1000) + ' seconds.')
    return main


def result(kind, id_):
    return '[data-part="result"][data-kind="' + kind + '"][data-id="' + id_ + '"]'


def wait_for(page, selector):
    """Wait for `selector`; return True when it appears and False when it does not."""
    try:
        page.wait_for_selector(selector, state='attached', timeout=WAIT_MS)
        return True
    except Exception:
        return False


def results_shown(page):
    """The results on the search page, as 'kind id (field)', for messages."""
    found = page.eval_on_selector_all(
        'main[data-page="search"] [data-part="result"]',
        'els => els.map(e => e.dataset.kind + " " + e.dataset.id + " (" + (e.dataset.field || "-") + ")")')
    return ', '.join(found) or 'none'
