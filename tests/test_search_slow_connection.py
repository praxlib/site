"""Tests of search on a slow or patchy connection, in a browser.

The made-up site is built and served from this machine, and a first search is
made in a fresh browser at phone size, as a reader on a poor connection would:
- with a server that answers one request at a time, so that some of the
  pieces Pagefind asks for at once are refused;
- with a server that refuses the first request for each of Pagefind's pieces;
- with a server that holds back each of Pagefind's pieces for longer than the
  page used to wait.
Each time the words on pages must still be searched, and nothing may say that
nothing was found while the search is unfinished.

They need Playwright for Python and its Chromium, and are skipped, saying so,
where either is missing. They also build the site, so they need Pagefind
(npm ci in build/, or PAGEFIND set).
"""
import functools
import http.server
import os
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

import pytest

sync_api = pytest.importorskip('playwright.sync_api', reason='Playwright for Python is not installed')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORDS = os.path.join(ROOT, 'checks', 'records')
# A word on several pages of the made-up set, and in one method's name.
WORDS = 'smoothing'
FOUND = 'Found in the words on pages'


class Quiet(http.server.SimpleHTTPRequestHandler):
    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{
        '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
        '.wasm': 'application/wasm', '.css': 'text/css', '.html': 'text/html'})

    def log_message(self, *args):
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionError, OSError):
            pass  # the browser gave up on a request; that is what these tests make happen


def is_pagefind_piece(path):
    path = urllib.parse.urlsplit(path).path
    return path.startswith('/pagefind/') and not path.endswith('.js')


class RefuseFirst(Quiet):
    """Refuses the first request for each piece of Pagefind's index."""
    asked = set()
    lock = threading.Lock()

    def do_GET(self):
        if is_pagefind_piece(self.path):
            piece = urllib.parse.urlsplit(self.path).path   # Pagefind adds ?ts=… to some requests
            with self.lock:
                first = piece not in self.asked
                self.asked.add(piece)
            if first:
                self.send_error(503, 'Refused once, for the test')
                return
        super().do_GET()


class HoldBack(Quiet):
    """Holds back each piece of Pagefind's index for longer than the page once waited."""
    delay = 9.5

    def do_GET(self):
        if is_pagefind_piece(self.path):
            time.sleep(self.delay)
        super().do_GET()


class OneAtATime(socketserver.TCPServer):
    allow_reuse_address = True


class Threaded(http.server.ThreadingHTTPServer):
    daemon_threads = True


@pytest.fixture(scope='module')
def site():
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'site')
        env = dict(os.environ)
        env['PYTHONPATH'] = os.path.join(ROOT, 'src') + (os.pathsep + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
        done = subprocess.run([sys.executable, '-m', 'praxlib.cli', 'build', RECORDS, out, '--made-up'],
                              cwd=ROOT, env=env, capture_output=True, text=True)
        assert done.returncode == 0, done.stdout + done.stderr
        yield out


@pytest.fixture(scope='module')
def browser():
    with sync_api.sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception as e:
            pytest.skip('Chromium for Playwright cannot be started here: ' + str(e).splitlines()[0])
        yield p, b
        b.close()


def serve(folder, server_class, handler):
    server = server_class(('127.0.0.1', 0), functools.partial(handler, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return 'http://127.0.0.1:' + str(server.server_address[1]), server


def first_search(browser, base, words, watch_for_seconds):
    """A first search in a fresh browser at phone size. Give every text the
    results area showed, in order, until the search was finished, and the last."""
    p, b = browser
    context = b.new_context(**p.devices['Pixel 5'])
    page = context.new_page()
    try:
        page.goto(base + '/search/?q=' + urllib.parse.quote(words))
        seen, start = [], time.time()
        while time.time() - start < watch_for_seconds:
            text = page.inner_text('#search-results')
            if not seen or seen[-1] != text:
                seen.append(text)
            if page.locator('main[data-page="search"][data-searched]').count():
                break
            page.wait_for_timeout(100)
        finished = page.locator('main[data-page="search"][data-searched]').count() == 1
        return seen, page.inner_text('#search-results'), finished, page.locator('[data-part="none"]').count()
    finally:
        context.close()


def says_nothing_found(text):
    return 'Nothing near' in text or 'Nothing was found' in text


@pytest.mark.parametrize('run', range(3))
def test_a_first_search_on_a_server_that_answers_one_request_at_a_time_finds_the_words_on_pages(site, browser, run):
    base, server = serve(site, OneAtATime, Quiet)
    try:
        seen, last, finished, none = first_search(browser, base, WORDS, 60)
    finally:
        server.shutdown()
        server.server_close()
    assert finished, 'The search did not finish. It last showed: ' + last
    assert FOUND in last, 'The words on pages were not searched. It showed: ' + last
    assert 'could not be searched' not in last and none == 0


def test_a_piece_that_fails_once_is_tried_again_and_the_words_on_pages_are_found(site, browser):
    RefuseFirst.asked = set()
    base, server = serve(site, Threaded, RefuseFirst)
    try:
        seen, last, finished, none = first_search(browser, base, WORDS, 60)
    finally:
        server.shutdown()
        server.server_close()
    assert RefuseFirst.asked, 'No piece of Pagefind was asked for'
    assert finished and FOUND in last, 'After a refused piece the words on pages were not found. It showed: ' + last
    assert not any(says_nothing_found(t) for t in seen)


def test_pieces_held_back_past_eight_seconds_show_still_searching_then_the_results(site, browser):
    base, server = serve(site, Threaded, HoldBack)
    try:
        seen, last, finished, none = first_search(browser, base, WORDS, 90)
    finally:
        server.shutdown()
        server.server_close()
    searching = [t for t in seen if 'Still searching the words on pages' in t]
    assert searching, 'The page never said it was still searching the words on pages. It showed: ' + repr(seen)
    # The name result is there while the words on pages are still being searched.
    assert 'smoothing' in searching[0] and '1 found' in searching[0]
    assert not any(says_nothing_found(t) for t in seen), 'Something said nothing was found before the search ended'
    assert not any('could not be searched' in t for t in seen)
    assert finished and FOUND in last, 'The results of the words on pages never arrived. It showed: ' + last
    assert 'Still searching' not in last
