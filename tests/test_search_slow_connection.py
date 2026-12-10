"""Tests of search on a slow or patchy connection, in a browser.

The made-up site is built and served from this machine, and a first search is
made in a fresh browser at phone size, as a reader on a poor connection
would, against servers that misbehave in the ways a poor connection does:
- one refuses the first request for each piece of Pagefind's index;
- one sends the index piece, or a page's fragment, cut short the first time;
- one holds back every piece for a few seconds;
- one never answers the first request for a piece;
- one refuses one request in ten at random (seeded, so each run is the same).
Each time the words on pages must in the end be found in full, as a server
that behaves finds them, and nothing may say that nothing was found, or that
the search failed, while it is unfinished. Each of these fails with the
search page as it stood before it learnt to wait and try again.

They need Playwright for Python and its Chromium, and are skipped, saying so,
where either is missing. They also build the site, so they need Pagefind
(npm ci in build/, or PAGEFIND set).
"""
import functools
import http.server
import os
import random
import socket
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
ON_PAGES = 'section:has(> h2:text-matches("^Found in the words on pages")) [data-part="result"]'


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
            pass  # the browser gave up on a request; these tests make that happen


def piece(path):
    """The path of a piece of Pagefind's index, without the ?ts=… it adds to some, or None."""
    path = urllib.parse.urlsplit(path).path
    return path if path.startswith('/pagefind/') and not path.endswith('.js') else None


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False


def handler(**behaviour):
    """A handler class that serves the site, and misbehaves as `behaviour` says, for pieces of the index:
      refuse_first   refuse the first request for each piece
      cut_first      a prefix such as '/pagefind/index/': send the first piece asked for under it cut short, once
      hold           seconds to hold back each piece
      hang_first     a piece path: never answer the first request for it
      random_fail    (seed, share): refuse that share of requests, chosen at random from the seed"""
    state = {'asked': set(), 'cut': False, 'hung': False, 'lock': threading.Lock(), 'release': threading.Event(),
             'rng': random.Random(behaviour['random_fail'][0]) if 'random_fail' in behaviour else None}

    class Handler(Quiet):
        def do_GET(self):
            p = piece(self.path)
            if p is None:
                return super().do_GET()
            with state['lock']:
                first = p not in state['asked']
                state['asked'].add(p)
                cut = 'cut_first' in behaviour and not state['cut'] and p.startswith(behaviour['cut_first'])
                if cut:
                    state['cut'] = True
                hang = behaviour.get('hang_first') == p and not state['hung']
                if hang:
                    state['hung'] = True
                refuse = (behaviour.get('refuse_first') and first) or (
                    state['rng'] is not None and state['rng'].random() < behaviour['random_fail'][1])
            if behaviour.get('hold'):
                time.sleep(behaviour['hold'])
            if hang:
                state['release'].wait(60)
                return
            if refuse:
                return self.send_error(503, 'Refused, for the test')
            if cut:
                return self.send_cut_short()
            return super().do_GET()

        def send_cut_short(self):
            with open(self.translate_path(self.path), 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', self.guess_type(self.path))
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data[:len(data) // 2])
            self.wfile.flush()
            self.close_connection = True
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    Handler.state = state
    return Handler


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


class Search:
    """A first search in a fresh browser at phone size against a server that misbehaves as told."""

    def __init__(self, site, browser, words=WORDS, times=None, **behaviour):
        self.handler = handler(**behaviour)
        self.server = Server(('127.0.0.1', 0), functools.partial(self.handler, directory=site))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        p, b = browser
        self.context = b.new_context(**p.devices['Pixel 5'])
        if times:
            # Only tests set these, to wait less; the page waits its full times for readers.
            self.context.add_init_script('window.praxlibTestTimes = ' + repr(times).replace("'", '"') + ';')
        self.page = self.context.new_page()
        self.seen = []
        self.page.goto('http://127.0.0.1:' + str(self.server.server_address[1]) + '/search/?q=' + urllib.parse.quote(words))

    def watch(self, seconds, until=None):
        """Note every text the results area shows until the search is finished (or `until` is on the page)."""
        start = time.time()
        while time.time() - start < seconds:
            text = self.page.inner_text('#search-results')
            if not self.seen or self.seen[-1] != text:
                self.seen.append(text)
            if until and self.page.locator(until).count():
                return True
            if not until and self.finished():
                return True
            self.page.wait_for_timeout(50)
        return False

    def finished(self):
        return self.page.locator('main[data-page="search"][data-searched]').count() == 1

    def on_pages(self):
        return sorted(self.page.eval_on_selector_all(ON_PAGES, 'es => es.map(e => e.dataset.kind + " " + e.dataset.id)'))

    def close(self):
        self.handler.state['release'].set()
        self.context.close()
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture(scope='module')
def in_full(site, browser):
    """What the words on pages give for WORDS when the server behaves."""
    s = Search(site, browser)
    try:
        assert s.watch(30), 'The search did not finish even with a server that behaves'
        found = s.on_pages()
    finally:
        s.close()
    assert len(found) >= 3, 'The made-up set should give several pages for ' + WORDS + ': ' + repr(found)
    return found


def never_said_nothing_or_failed(seen):
    bad = [t for t in seen if 'Nothing near' in t or 'Nothing was found' in t or 'could not be searched' in t]
    assert not bad, 'While unfinished, or in the end, the page said: ' + bad[0]


def test_a_piece_refused_once_is_tried_again_and_every_page_is_found(site, browser, in_full):
    s = Search(site, browser, refuse_first=True)
    try:
        assert s.watch(30), 'The search did not finish. It last showed: ' + s.seen[-1]
        assert s.handler.state['asked'], 'No piece of the index was asked for'
        assert s.on_pages() == in_full
        never_said_nothing_or_failed(s.seen)
    finally:
        s.close()


@pytest.mark.parametrize('cut', ['/pagefind/index/', '/pagefind/fragment/'])
def test_a_piece_cut_short_is_counted_as_failed_and_every_page_is_found(site, browser, in_full, cut):
    s = Search(site, browser, cut_first=cut)
    try:
        assert s.watch(30), 'The search did not finish. It last showed: ' + s.seen[-1]
        assert s.handler.state['cut'], 'No piece under ' + cut + ' was asked for, so none was cut short'
        assert s.on_pages() == in_full, 'With a piece under ' + cut + ' cut short the page showed ' + repr(s.on_pages())
        never_said_nothing_or_failed(s.seen)
    finally:
        s.close()


def test_held_back_pieces_show_still_searching_then_the_slow_words_then_every_page(site, browser, in_full):
    s = Search(site, browser, times={'slowNoteMs': 400}, hold=0.8)
    try:
        assert s.watch(30), 'The search did not finish. It last showed: ' + s.seen[-1]
        searching = [t for t in s.seen if 'Still searching the words on pages' in t]
        assert searching, 'The page never said it was still searching the words on pages: ' + repr(s.seen)
        # the name result is there at once; the sentence on slow connections only after a moment
        assert '1 found' in searching[0] and 'slow connection' not in searching[0]
        assert any('On a slow connection this can take a while.' in t for t in searching)
        assert s.on_pages() == in_full and 'Still searching' not in s.seen[-1]
        never_said_nothing_or_failed(s.seen)
    finally:
        s.close()


def test_a_piece_that_never_answers_brings_a_long_wait_notice_and_try_again_keeps_focus(site, browser, in_full):
    s = Search(site, browser, times={'slowNoteMs': 300, 'longWaitMs': 1500}, hang_first='/pagefind/pagefind-entry.json')
    try:
        assert s.watch(20, until='[data-search-long]'), 'No long-wait notice came: ' + repr(s.seen)
        assert 'taking a long time' in s.page.inner_text('[data-search-long]')
        assert not s.finished()
        button = s.page.get_by_role('button', name='Try again')
        button.focus()
        s.page.keyboard.press('Enter')
        focused = s.page.evaluate('document.activeElement && document.activeElement.hasAttribute("data-search-status")')
        assert focused, 'After "Try again" focus was not on the words saying how the search stands'
        assert s.watch(30), 'The search did not finish after trying again. It last showed: ' + s.seen[-1]
        assert s.on_pages() == in_full
        never_said_nothing_or_failed(s.seen)
    finally:
        s.close()


@pytest.mark.parametrize('seed', [1, 2, 3])
def test_one_request_in_ten_refused_at_random_still_finds_every_page(site, browser, in_full, seed):
    s = Search(site, browser, random_fail=(seed, 0.1))
    try:
        assert s.watch(60), 'The search did not finish. It last showed: ' + s.seen[-1]
        assert s.on_pages() == in_full, 'With seed ' + str(seed) + ' the page showed ' + repr(s.on_pages())
        never_said_nothing_or_failed(s.seen)
    finally:
        s.close()
