// The search page, run in the reader's browser. It reads the words typed from
// the address (?q=), loads names.json and records.json, asks Pagefind for the
// words on the pages of methods and problems, and puts on the page what
// match.mjs decides, in the parts of section 3 of contracts/slice-1.md. All
// the deciding is in match.mjs, so that tests can run it; this file only
// fetches and draws. It sends nothing anywhere: every file it reads is part
// of the site.
import {meaningful, quoted, view, withRetries} from './match.mjs';

const config = JSON.parse(document.getElementById('search-config').textContent);
const here = document.querySelector('main[data-page="search"]');
const out = document.getElementById('search-results');
const box = document.getElementById('q');

const CHIP = {method: 'Method', problem: 'Problem'};
const PAGEFIND_RESULTS = 50;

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

let pagefind = null;

// Pagefind logs a piece of its index that fails to load and carries on, giving
// fewer results or none. So every fetch of a file in its folder is watched,
// and a try in which any of them failed counts as a failed try.
const pagefindFolder = new URL(config.pagefindFolder, location.href).pathname;
let piecesFailed = 0;
const fetchFirst = window.fetch.bind(window);
window.fetch = async (input, init) => {
  const url = new URL(typeof input === 'string' ? input : input.url, location.href);
  const watched = url.pathname.startsWith(pagefindFolder);
  try {
    const r = await fetchFirst(input, init);
    if (watched && !r.ok) piecesFailed++;
    return r;
  } catch (e) {
    if (watched) piecesFailed++;
    throw e;
  }
};

// One try at the pages Pagefind finds for the meaningful words typed, as
// {pages: [{kind, id, content}], more}. It throws when any piece Pagefind
// needs could not be fetched, even where Pagefind itself carried on; Pagefind
// is then unloaded, so that the next try fetches every piece afresh.
async function wordsOnPages(want) {
  const failedBefore = piecesFailed;
  try {
    if (!pagefind) pagefind = await import(config.pagefind);
    // noWorker keeps Pagefind's fetches on this page, where they are watched
    // (Pagefind 1.6.0, pinned in build/package.json, reads it when it starts).
    await pagefind.options({bundlePath: new URL(config.pagefindFolder, location.href).href, noWorker: true});
    const found = await pagefind.search(want.join(' '));
    const data = await Promise.all(found.results.slice(0, PAGEFIND_RESULTS).map(r => r.data()));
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
    if (piecesFailed > failedBefore) throw new Error('A piece of the index of the words on pages did not load');
    return {pages, more: found.results.length > PAGEFIND_RESULTS};
  } catch (e) {
    try { if (pagefind) await pagefind.destroy(); } catch (ignored) { /* the next try loads it again */ }
    throw e;
  }
}

async function load(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ': ' + r.status);
  return r.json();
}

// Put on the page what match.mjs decides. The results found by name are drawn
// once; each time the search of the words on pages moves on, only what follows
// them is replaced, so that a screen reader hears what changed.
function drawLater(records, v, typed, slots) {
  const parts = [];
  if (v.onPages) {
    parts.push(el('section', {}, el('h2', {}, v.onPages.heading), el('p', {class: 'small muted'}, v.onPages.says),
      list(records, v.onPages.results)));
  }
  if (v.pagesSearch) {
    const box = el('section', {class: 'note' + (v.pagesSearch.state === 'searching' ? ' plain' : ''), 'data-search-state': v.pagesSearch.state},
      el('h2', {}, v.pagesSearch.heading), el('p', {class: 'small'}, v.pagesSearch.says));
    if (v.pagesSearch.retry) {
      const again = el('button', {class: 'btn', type: 'button'}, v.pagesSearch.retry);
      again.addEventListener('click', () => searchPages(typed, slots));
      box.append(again);
    }
    parts.push(box);
  }
  if (v.none) parts.push(el('div', {class: 'note', 'data-part': 'none'}, el('strong', {}, v.none.strong), el('span', {}, v.none.says)));
  if (v.note) parts.push(el('p', {class: 'ai'}, v.note));
  slots.later.forEach(n => n.remove());
  slots.later = parts;
  out.append(...parts);
  if (v.finished) here.dataset.searched = typed;
  else delete here.dataset.searched;
}

// Search the words on pages, trying again a few times when a piece fails to
// load, and draw each state: still searching, then the answer or the failure.
async function searchPages(typed, slots) {
  const {names, records} = slots;
  drawLater(records, view(typed, names, records, [], {state: 'searching'}), typed, slots);
  const got = await withRetries(() => wordsOnPages(meaningful(typed)), sleep);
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
  const slots = {names, records, later: []};
  if (meaningful(typed).length) await searchPages(typed, slots);
  else drawLater(records, view(typed, names, records, [], {state: 'done'}), typed, slots);
}

run();
