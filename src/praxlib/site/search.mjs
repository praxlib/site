// The search page, run in the reader's browser. It reads the words typed from
// the address (?q=), matches them against names.json with match.mjs, asks
// Pagefind for the words on the pages of methods and problems, and shows what
// it found in the parts of section 3 of contracts/slice-1.md. It sends nothing
// anywhere: every file it reads is part of the site.
import {search, words as wordsOf} from './match.mjs';

const config = JSON.parse(document.getElementById('search-config').textContent);
const here = document.querySelector('main[data-page="search"]');
const out = document.getElementById('search-results');
const box = document.getElementById('q');

const CHIP = {method: 'Method', problem: 'Problem'};
const PAGEFIND_RESULTS = 20;
const PAGEFIND_WAIT_MS = 8000;

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v);
  for (const k of kids) if (k != null) e.append(k);
  return e;
}

const NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];

function number(n) {
  return NUMBERS[n] || String(n);
}

function quoted(text) {
  return '“' + text + '”';
}

function address(kind, id) {
  return config.pages[kind].replace('{id}', encodeURIComponent(id));
}

function record(data, kind, id) {
  return (kind === 'method' ? data.records.methods : data.records.problems)[id];
}

function fieldWords(data, field) {
  return field ? data.records.fields[field] || field : null;
}

// The words that say how a record was found, and whether they belong in a
// `matched` part: they do when the name is not the record's shared name.
function howFound(data, m, typed) {
  const field = fieldWords(data, m.field);
  const its = m.shared ? 'the name praxlib lists it under'
    : field ? 'its name in ' + field : 'a name recorded for it, with no field recorded';
  if (m.how === 'exact') {
    if (m.shared) return {words: 'Found by its name.', matched: false};
    return {words: (field ? 'Called ' + quoted(m.name) + ' in ' + field : 'Also called ' + quoted(m.name))
      + '. Found by that name.', matched: true};
  }
  if (m.how === 'short') {
    return {words: quoted(typed) + ' is made of the first letters of ' + quoted(m.name) + ', ' + its + '.', matched: !m.shared};
  }
  return {words: 'Close to ' + quoted(m.name) + ', ' + its + '. One letter differs from what you typed.', matched: !m.shared};
}

// One `result` part: the link to the record's page first, with its tile and shared name.
function result(data, kind, id, {field = null, sub = null, subIsMatched = false, chip = true, more = null} = {}) {
  const r = record(data, kind, id);
  const tile = document.createElement('span');
  tile.innerHTML = r.tile;  // made by layout.tile() when the site was built
  const t = el('span', {class: 't'}, el('span', {class: 'n'}, r.label));
  if (sub) t.append(el('span', {class: 's', 'data-part': subIsMatched ? 'matched' : null}, sub));
  const link = el('a', {class: 'row', href: address(kind, id)}, ...tile.childNodes, t);
  const item = el('div', {class: 'item', 'data-part': 'result', 'data-kind': kind, 'data-id': id, 'data-field': field});
  item.append(link);
  if (chip) item.prepend(el('span', {class: 'chip fill'}, CHIP[kind]));
  if (more) item.append(el('p', {class: 'small muted'}, more));
  return item;
}

function matchResult(data, m, typed) {
  const said = howFound(data, m, typed);
  return result(data, m.kind, m.id, {field: m.field, sub: said.words, subIsMatched: said.matched});
}

function list(...items) {
  return el('div', {class: 'list'}, ...items);
}

async function wordsOnPages(typed) {
  try {
    const pagefind = await import(config.pagefind);
    await pagefind.options({bundlePath: new URL(config.pagefindFolder, location.href).href});
    const found = await pagefind.search(typed);
    const data = await Promise.all(found.results.slice(0, PAGEFIND_RESULTS).map(r => r.data()));
    const hits = [];
    for (const d of data) {
      const path = new URL(d.url, location.href).pathname.replace(/index\.html$/, '');
      for (const kind of ['method', 'problem']) {
        const [before, after] = config.addresses[kind].split('{id}');
        const at = path.lastIndexOf(before);
        if (at < 0 || !path.endsWith(after)) continue;
        const id = decodeURIComponent(path.slice(at + before.length, path.length - after.length));
        if (id && !id.includes('/')) hits.push({kind, id, excerpt: d.plain_excerpt || ''});
      }
    }
    return {hits};
  } catch (e) {
    return {hits: [], failed: true};
  }
}

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise(done => setTimeout(() => done({hits: [], failed: true}), ms))]);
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
  out.replaceChildren(el('p', {class: 'small muted', role: 'status'}, 'Searching for ' + quoted(typed) + '…'));

  let data;
  try {
    const [names, records] = await Promise.all([load(config.names), load(config.records)]);
    data = {names, records};
  } catch (e) {
    out.replaceChildren(el('div', {class: 'note', role: 'alert'},
      el('strong', {}, 'Search could not start.'),
      el('span', {}, 'The list of names could not be read. Try again in a moment.')));
    return;
  }
  const words = withTimeout(wordsOnPages(typed), PAGEFIND_WAIT_MS);
  const got = search(typed, data.names, data.records);
  const onPages = await words;
  const parts = [];
  const shown = new Set();

  for (const c of got.clashes) {
    const many = new Set(c.methods.map(m => m.id)).size;
    parts.push(el('section', {class: 'note', 'data-part': 'clash'},
      el('h2', {}, 'One name, ' + number(many) + ' methods'),
      el('p', {class: 'small'}, quoted(c.name) + ' is recorded as a name of ' + number(many)
        + ' different methods. Each field below uses it for its own method. Pick the one your field means.'),
      list(...c.methods.map(m => matchResult(data, m, typed)))));
    c.methods.forEach(m => shown.add('method ' + m.id));
  }

  if (got.found.length) {
    const title = got.found.length + ' found for ' + quoted(typed);
    parts.push(el('section', {}, el('h2', {}, title), list(...got.found.map(m => matchResult(data, m, typed)))));
    got.found.forEach(m => shown.add(m.kind + ' ' + m.id));
  }

  const nothingElse = !parts.length && !onPages.hits.some(h => record(data, h.kind, h.id));
  if (got.nearby && got.nearby.length) {
    const items = got.nearby.map(n => result(data, 'problem', n.id, {
      chip: false,
      sub: n.why === 'word'
        ? 'Shares the word' + (n.words.length > 1 ? 's ' : ' ') + n.words.map(quoted).join(' and ')
          + (n.words.every(w => wordsOf(record(data, 'problem', n.id).label).includes(w)) ? '' : ', in a name a field gives it')
        : 'The broader problem of ' + quoted(record(data, 'problem', n.of).label),
    }));
    parts.push(el('section', {'data-part': 'nearby'},
      el('h2', {}, (parts.length ? 'No problem matches exactly.' : 'Nothing matches exactly.') + ' These problems are near:'),
      list(...items)));
    got.nearby.forEach(n => shown.add('problem ' + n.id));
  }

  const pageHits = onPages.hits.filter(h => record(data, h.kind, h.id) && !shown.has(h.kind + ' ' + h.id));
  if (pageHits.length) {
    parts.push(el('section', {},
      el('h2', {}, 'Found in the words on pages'),
      list(...pageHits.map(h => result(data, h.kind, h.id, {sub: 'Found in the words on its page.', more: h.excerpt || null})))));
  }

  if (got.nearby && !got.nearby.length) {
    parts.push(nothingElse
      ? el('div', {class: 'note', 'data-part': 'none'},
          el('strong', {}, 'Nothing near ' + quoted(typed) + ' was found.'),
          el('span', {}, 'That does not mean no method exists. It may only mean nobody has looked yet.'))
      : el('div', {class: 'note', 'data-part': 'none'},
          el('strong', {}, 'No problem near ' + quoted(typed) + ' was found.')));
  }
  if (onPages.failed) {
    parts.push(el('p', {class: 'small muted'}, 'The search of the words on pages could not run, so only names were searched.'));
  }
  out.replaceChildren(...parts);
  here.dataset.searched = typed;
}

run();
