// The search page, run in the reader's browser. It reads the words typed from
// the address (?q=), loads names.json and records.json, asks Pagefind for the
// words on the pages of methods and problems, and puts on the page what
// match.mjs decides, in the parts of section 3 of contracts/slice-1.md. All
// the deciding is in match.mjs, so that tests can run it; this file only
// fetches and draws. It sends nothing anywhere: every file it reads is part
// of the site.
import {meaningful, quoted, view} from './match.mjs';

const config = JSON.parse(document.getElementById('search-config').textContent);
const here = document.querySelector('main[data-page="search"]');
const out = document.getElementById('search-results');
const box = document.getElementById('q');

const CHIP = {method: 'Method', problem: 'Problem'};
const PAGEFIND_RESULTS = 50;
const PAGEFIND_WAIT_MS = 8000;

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

// The pages Pagefind finds for the meaningful words typed, as [{kind, id, content}].
async function wordsOnPages(typed) {
  const want = meaningful(typed);
  if (!want.length) return {pages: []};
  try {
    const pagefind = await import(config.pagefind);
    await pagefind.options({bundlePath: new URL(config.pagefindFolder, location.href).href});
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
    return {pages, more: found.results.length > PAGEFIND_RESULTS};
  } catch (e) {
    return {pages: [], failed: true};
  }
}

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise(done => setTimeout(() => done({pages: [], failed: true}), ms))]);
}

async function load(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ': ' + r.status);
  return r.json();
}

async function run() {
  const typed = (new URLSearchParams(location.search).get('q') || '').trim();
  box.value = typed;
  if (!typed) return;
  out.hidden = false;
  out.replaceChildren(el('p', {class: 'small muted', role: 'status'}, 'Searching for ' + quoted(typed) + '…'));

  let names, records;
  try {
    [names, records] = await Promise.all([load(config.names), load(config.records)]);
  } catch (e) {
    out.replaceChildren(el('div', {class: 'note', role: 'alert'},
      el('strong', {}, 'Search could not start.'),
      el('span', {}, 'The list of names could not be read. Try again in a moment.')));
    return;
  }
  const onPages = await withTimeout(wordsOnPages(typed), PAGEFIND_WAIT_MS);
  const v = view(typed, names, records, onPages.pages, {more: !!onPages.more, failed: !!onPages.failed});
  const parts = [];
  for (const c of v.clashes) {
    parts.push(el('section', {class: 'note', 'data-part': 'clash'},
      el('h2', {}, c.heading), el('p', {class: 'small'}, c.says), list(records, c.results)));
  }
  if (v.found) parts.push(el('section', {}, el('h2', {}, v.found.heading), list(records, v.found.results)));
  if (v.nearby) parts.push(el('section', {'data-part': 'nearby'}, el('h2', {}, v.nearby.heading), list(records, v.nearby.results, false)));
  if (v.onPages) {
    parts.push(el('section', {}, el('h2', {}, v.onPages.heading), el('p', {class: 'small muted'}, v.onPages.says),
      list(records, v.onPages.results)));
  }
  if (v.none) parts.push(el('div', {class: 'note', 'data-part': 'none'}, el('strong', {}, v.none.strong), el('span', {}, v.none.says)));
  if (v.failed) parts.push(el('p', {class: 'small muted'}, v.failed));
  if (v.note) parts.push(el('p', {class: 'ai'}, v.note));
  out.replaceChildren(...parts);
  here.dataset.searched = typed;
}

run();
