// The search page, run in the reader's browser. It reads the words typed from
// the address (?q=), loads names.json and records.json, asks Pagefind for the
// words on the pages of methods and problems, and puts on the page what
// match.mjs decides, in the parts of section 3 of contracts/slice-1.md. All
// the deciding is in match.mjs, so that tests can run it; this file only
// fetches and draws. It sends nothing anywhere: every file it reads is part
// of the site.
import {meaningful, pieceFetch, quoted, view, withRetries} from './match.mjs';

const config = JSON.parse(document.getElementById('search-config').textContent);
const here = document.querySelector('main[data-page="search"]');
const out = document.getElementById('search-results');
const box = document.getElementById('q');

const CHIP = {method: 'Method', problem: 'Problem'};
const PAGEFIND_RESULTS = 50;
// After how long the still-searching words add that a slow connection takes
// a while, and after how long they say it is taking a long time and offer to
// try again. Neither ends the search. Only the tests of the page set
// praxlibTestTimes, before the page loads, to wait less; readers never do.
const TIMES = Object.assign({slowNoteMs: 1500, longWaitMs: 20000}, globalThis.praxlibTestTimes || {});

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v);
  for (const k of kids) if (k != null) e.append(k);
  return e;
}

function address(kind, id) {
  return config.pages[kind].replace('{id}', encodeURIComponent(id));
}

// One `result` part: the link to the record's page first, with its tile and shared name.
function result(records, r, chip = true) {
  const rec = (r.kind === 'method' ? records.methods : records.problems)[r.id];
  const tile = document.createElement('span');
  tile.innerHTML = rec.tile;  // made by layout.tile() when the site was built
  const t = el('span', {class: 't'}, el('span', {class: 'n'}, rec.label));
  if (r.sub) t.append(el('span', {class: 's', 'data-part': r.matched ? 'matched' : null}, r.sub));
  const item = el('div', {class: 'item', 'data-part': 'result', 'data-kind': r.kind, 'data-id': r.id, 'data-field': r.field});
  if (chip) item.append(el('span', {class: 'chip fill'}, CHIP[r.kind]));
  item.append(el('a', {class: 'row', href: address(r.kind, r.id)}, ...tile.childNodes, t));
  return item;
}

function list(records, results, chip = true) {
  return el('div', {class: 'list'}, ...results.map(r => result(records, r, chip)));
}

const sleep = ms => new Promise(done => setTimeout(done, ms));

// Every file of Pagefind's index is fetched through pieceFetch (match.mjs): a
// piece that fails, answers with an error or arrives cut short counts against
// the try that asked for it, and what loaded whole is kept and not fetched again.
const pieces = pieceFetch(window.fetch.bind(window), new URL(config.pagefindFolder, location.href).pathname, location.href);
window.fetch = pieces;

let pagefind = null;

// One try at the pages Pagefind finds for the meaningful words typed, as
// {pages: [{kind, id, content}], more}. Pagefind is started afresh for each
// try, taking from what was kept every piece that loaded before. The try
// throws when any piece it asked for failed, even where Pagefind carried on.
async function wordsOnPages(want) {
  const tally = pieces.newTry();
  if (!pagefind) pagefind = await import(config.pagefind);
  try { await pagefind.destroy(); } catch (ignored) { /* nothing was loaded yet */ }
  // noWorker keeps Pagefind's fetches on this page, where they are watched
  // (Pagefind 1.6.0, pinned in build/package.json, reads it when it starts;
  // tests/test_build.py checks the built pagefind.js still knows it).
  await pagefind.options({bundlePath: new URL(config.pagefindFolder, location.href).href, noWorker: true});
  const found = await pagefind.search(want.join(' '));
  const data = await Promise.all(found.results.slice(0, PAGEFIND_RESULTS).map(r => r.data()));
  if (tally.failed) throw new Error(tally.failed + ' piece(s) of the index of the words on pages did not load');
  const pages = [];
  for (const d of data) {
    const path = new URL(d.url, location.href).pathname.replace(/index\.html$/, '');
    for (const kind of ['method', 'problem']) {
      const [before, after] = config.addresses[kind].split('{id}');
      const at = path.lastIndexOf(before);
      if (at < 0 || !path.endsWith(after)) continue;
      const id = decodeURIComponent(path.slice(at + before.length, path.length - after.length));
      if (id && !id.includes('/')) pages.push({kind, id, content: d.content || ''});
    }
  }
  return {pages, more: found.results.length > PAGEFIND_RESULTS};
}

async function load(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ': ' + r.status);
  return r.json();
}

// Put on the page what match.mjs decides. The results found by name are drawn
// once; each time the search of the words on pages moves on, only what follows
// them is replaced, so that a screen reader hears what changed. When focus
// was in what is replaced, or `focus` is set, it moves to the words that say
// how the search stands, so a keyboard or screen-reader user keeps their place.
function drawLater(records, v, typed, slots, focus = false) {
  const keep = focus || slots.later.some(n => n.contains(document.activeElement));
  const parts = [];
  let status = null;
  if (v.onPages) {
    parts.push(el('section', {}, el('h2', {}, v.onPages.heading), el('p', {class: 'small muted'}, v.onPages.says),
      list(records, v.onPages.results)));
  }
  if (v.pagesSearch) {
    const ps = v.pagesSearch;
    status = el('p', {class: 'small', tabindex: '-1', 'data-search-status': ''}, ps.says);
    const box = el('section', {class: 'note' + (ps.state === 'searching' ? ' plain' : ''), 'data-search-state': ps.state},
      el('h2', {}, ps.heading), status);
    if (ps.long) box.append(el('p', {class: 'small', 'data-search-long': ''}, ps.long));
    if (ps.retry) {
      const again = el('button', {class: 'btn', type: 'button'}, ps.retry);
      again.addEventListener('click', () => searchPages(typed, slots, true));
      box.append(again);
    }
    parts.push(box);
  }
  if (v.none) parts.push(el('div', {class: 'note', 'data-part': 'none'}, el('strong', {}, v.none.strong), el('span', {}, v.none.says)));
  if (v.note) parts.push(el('p', {class: 'ai'}, v.note));
  slots.later.forEach(n => n.remove());
  slots.later = parts;
  out.append(...parts);
  if (keep && status) status.focus();
  if (v.finished) here.dataset.searched = typed;
  else delete here.dataset.searched;
}

// Search the words on pages, trying again a few times when a piece fails, and
// draw each state: still searching (with more words as time passes), then the
// answer or the failure. There is no limit after which it gives up while a
// try is still waiting. "Try again" starts another search beside it; the
// first answer to arrive is shown, and a failure only from the latest search.
async function searchPages(typed, slots, focus = false) {
  const {names, records} = slots;
  const gen = ++slots.latest;
  slots.settled = false;
  const searching = more => {
    if (!slots.settled && gen === slots.latest) {
      drawLater(records, view(typed, names, records, [], {state: 'searching', ...more}), typed, slots);
    }
  };
  drawLater(records, view(typed, names, records, [], {state: 'searching'}), typed, slots, focus);
  const timers = [setTimeout(() => searching({slow: true}), TIMES.slowNoteMs),
                  setTimeout(() => searching({slow: true, long: true}), TIMES.longWaitMs)];
  const got = await withRetries(() => wordsOnPages(meaningful(typed)), sleep);
  if (slots.settled || (!got.ok && gen !== slots.latest)) return;
  if (gen === slots.latest) timers.forEach(clearTimeout);
  slots.settled = true;
  const v = got.ok ? view(typed, names, records, got.value.pages, {state: 'done', more: !!got.value.more})
                   : view(typed, names, records, [], {state: 'failed'});
  drawLater(records, v, typed, slots);
}

async function run() {
  const typed = (new URLSearchParams(location.search).get('q') || '').trim();
  box.value = typed;
  if (!typed) return;
  out.hidden = false;
  const status = el('p', {class: 'small muted', role: 'status'}, 'Searching for ' + quoted(typed) + '…');
  out.replaceChildren(status);

  const loaded = await withRetries(() => Promise.all([load(config.names), load(config.records)]), sleep);
  if (!loaded.ok) {
    out.replaceChildren(el('div', {class: 'note', role: 'alert'},
      el('strong', {}, 'Search could not start.'),
      el('span', {}, 'The list of names could not be read. Try again in a moment.')));
    return;
  }
  const [names, records] = loaded.value;
  // The results found by name, drawn at once.
  const v = view(typed, names, records, [], {state: 'searching'});
  const first = [];
  for (const c of v.clashes) {
    first.push(el('section', {class: 'note', 'data-part': 'clash'},
      el('h2', {}, c.heading), el('p', {class: 'small'}, c.says), list(records, c.results)));
  }
  if (v.found) first.push(el('section', {}, el('h2', {}, v.found.heading), list(records, v.found.results)));
  if (v.nearby) first.push(el('section', {'data-part': 'nearby'}, el('h2', {}, v.nearby.heading), list(records, v.nearby.results, false)));
  out.replaceChildren(...first);
  const slots = {names, records, later: [], latest: 0, settled: false};
  if (meaningful(typed).length) await searchPages(typed, slots);
  else drawLater(records, view(typed, names, records, [], {state: 'done'}), typed, slots);
}

run();
