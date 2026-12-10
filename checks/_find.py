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
        # The command answers a word it does not know with its help text, which
        # names its commands. If that text names no build, the build is not there.
        helped = 'praxlib check' in said and 'praxlib build' not in said
        absent = helped or 'No module named' in said
        if absent:
            raise BuildMissing('The build command does not exist yet: `' + shown + '` answered with '
                               + ('its help text, which names no build command' if helped else tail)
                               + ' (it ended with ' + str(run.returncode) + ').')
        raise BuildMissing('The build failed: `' + shown + '` ran and ended with ' + str(run.returncode)
                           + '. It printed: ' + tail)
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


def leads_to(page, scope, address):
    """The first link inside `scope` (a locator) whose address is the page
    `address` ('/m/<id>/'), with or without 'index.html'; None when there is none."""
    links = scope.locator('a[href]')
    for i in range(links.count()):
        path = links.nth(i).evaluate('a => new URL(a.href, location.href).pathname')
        if path in (address, address + 'index.html'):
            return links.nth(i)
    return None


# Whether a reader can reach an element. It fails when the element or
# anything around it is hidden, see-through (opacity 0) or of no size. Then it
# scrolls the element to the middle of the screen and takes the middle of its
# first box. It fails when the browser finds something else at that point, and
# when a drawn fixed, absolute or sticky element that is neither the target,
# inside it nor around it has a box holding that point: a layer the browser
# lets clicks through (pointer-events: none) still hides what is under it.
_REACHABLE = '''e => {
  const show = el => "<" + el.tagName.toLowerCase() + (el.id ? " id=" + el.id : "")
    + (typeof el.className === "string" && el.className ? " class=" + el.className : "") + ">"
    + ((el.innerText || el.textContent || "").trim() ? ": " + (el.innerText || el.textContent).trim().slice(0, 60) : "");
  for (let a = e; a && a.nodeType === 1; a = a.parentElement) {
    const s = getComputedStyle(a);
    const who = a === e ? "it" : "something around it, <" + a.tagName.toLowerCase() + ">,";
    if (s.display === "none") return who + " is not displayed";
    if (s.visibility === "hidden" || s.visibility === "collapse") return who + " has visibility " + s.visibility;
    if (parseFloat(s.opacity) === 0) return who + " has opacity 0";
  }
  e.scrollIntoView({block: "center", inline: "center"});
  const r = e.getClientRects()[0];
  if (!r || r.width === 0 || r.height === 0) return "it has no size on the screen";
  const x = Math.min(Math.max(r.left + r.width / 2, 0), window.innerWidth - 1);
  const y = Math.min(Math.max(r.top + r.height / 2, 0), window.innerHeight - 1);
  // Make everything take part in the hit test for a moment, so that whatever
  // is drawn on top is what the browser returns, even a layer that lets
  // clicks through (pointer-events: none) or one drawn by ::before or ::after.
  const all = document.createElement("style");
  all.textContent = "*, *::before, *::after { pointer-events: auto !important; }";
  document.documentElement.appendChild(all);
  let hit;
  try { hit = document.elementFromPoint(x, y); } finally { all.remove(); }
  if (!hit) return "nothing is at its place on the screen";
  if (!(hit === e || e.contains(hit))) {
    if (hit.contains(e)) return "it is covered by something drawn on <" + hit.tagName.toLowerCase()
      + ">, which is around it, such as its ::before or ::after";
    return "it is covered by " + show(hit) + " (pointer-events " + getComputedStyle(hit).pointerEvents + ")";
  }

  const seen = el => {
    for (let a = el; a && a.nodeType === 1; a = a.parentElement) {
      const s = getComputedStyle(a);
      if (s.display === "none" || parseFloat(s.opacity) === 0) return false;
    }
    return getComputedStyle(el).visibility === "visible";
  };
  const alpha = c => {
    if (!c || c === "transparent") return 0;
    const n = c.match(/[\\d.]+/g) || [];
    return (c.startsWith("rgba") || c.includes("/")) ? parseFloat(n[n.length - 1]) : 1;
  };
  const ownText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
  for (const el of document.body.querySelectorAll("*")) {
    if (el === e || e.contains(el) || el.contains(e)) continue;
    const s = getComputedStyle(el);
    if (!["fixed", "absolute", "sticky"].includes(s.position)) continue;
    const b = el.getBoundingClientRect();
    if (!(b.left <= x && x <= b.right && b.top <= y && y <= b.bottom)) continue;
    if (!seen(el)) continue;
    if (alpha(s.backgroundColor) > 0 || s.backgroundImage !== "none" || ownText(el))
      return "it is covered by " + show(el) + " (position " + s.position + ", pointer-events " + s.pointerEvents + ")";
  }
  return "";
}'''


def unreachable(locator):
    """'' when a reader can see and reach the element, else why not."""
    if not locator.is_visible():
        return 'it is not visible'
    return locator.evaluate(_REACHABLE)


def results_shown(page):
    """The results on the search page, as 'kind id (field)', for messages."""
    found = page.eval_on_selector_all(
        'main[data-page="search"] [data-part="result"]',
        'els => els.map(e => e.dataset.kind + " " + e.dataset.id + " (" + (e.dataset.field || "-") + ")")')
    return ', '.join(found) or 'none'
