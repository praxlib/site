// How search matches the words typed against the recorded names: the rules of
// section 2 of contracts/slice-1.md, and nothing else. It touches no page, so
// tests/test_search_match.py runs it under Node with no browser.
//
//   names    names.json: a list of {name, kind, id, field, line}
//   records  /search/records.json: {fields: {id: shared name},
//            methods: {id: {label, tile}}, problems: {id: {label, tile, broader}}}

const IGNORED = /[\s\-‐‑]+/gu;     // spacing and hyphens
const WORD = /[\p{L}\p{N}]+/gu;               // a run of letters and digits
const LETTER = /\p{L}/gu;

// The words typed, or a name, as compared: no capitals, hyphens or spacing.
export function key(text) {
  return String(text ?? '').normalize('NFC').toLowerCase().replace(IGNORED, '');
}

// The first letters of the words of a name, a word being what lies between
// spaces or hyphens. Empty for a name of one word: one letter is no short form.
export function initials(name) {
  const parts = String(name ?? '').normalize('NFC').toLowerCase().split(IGNORED).filter(Boolean);
  const firsts = parts.map(p => (p.match(/[\p{L}\p{N}]/u) || [''])[0]).filter(Boolean);
  return firsts.length >= 2 ? firsts.join('') : '';
}

// True when b is a with exactly one letter wrong, missing or added.
export function oneSlip(a, b) {
  const x = Array.from(a), y = Array.from(b);
  if (Math.abs(x.length - y.length) > 1 || a === b) return false;
  let i = 0;
  while (i < x.length && i < y.length && x[i] === y[i]) i++;
  if (x.length === y.length) return x.slice(i + 1).join('') === y.slice(i + 1).join('');   // one wrong
  if (x.length > y.length) return x.slice(i + 1).join('') === y.slice(i).join('');         // one added
  return x.slice(i).join('') === y.slice(i + 1).join('');                                  // one missing
}

// The number of letters in a name.
export function letters(name) {
  return (String(name ?? '').match(LETTER) || []).length;
}

// The words that count when looking for nearby problems: more than three letters.
export function words(text) {
  return (String(text ?? '').normalize('NFC').toLowerCase().match(WORD) || []).filter(w => Array.from(w).length > 3);
}

const RANK = {exact: 0, short: 1, slip: 2};

// How one name matches the words typed: 'exact', 'short', 'slip' or null.
export function how(typed, name) {
  const t = key(typed), n = key(name);
  if (!t) return null;
  if (t === n) return 'exact';
  if (t.length >= 2 && t === initials(name)) return 'short';
  if (letters(name) >= 4 && oneSlip(t, n)) return 'slip';
  return null;
}

function labelOf(records, kind, id) {
  const r = (kind === 'method' ? records.methods : records.problems)[id];
  return r ? r.label : id;
}

function byLabel(records) {
  return (a, b) => {
    const la = labelOf(records, a.kind, a.id).toLowerCase(), lb = labelOf(records, b.kind, b.id).toLowerCase();
    return la < lb ? -1 : la > lb ? 1 : a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
  };
}

// Everything search shows for the words typed, as plain data:
//
//   clashes  [{name, methods: [match]}]: a name matched that is recorded for
//            more than one method, with one match for each method and field
//   found    [match]: every other method and problem matched, once, by its best match
//   exactProblem  true when a problem matches exactly
//   nearby   null when a problem matches exactly; otherwise [{id, why: 'word',
//            words}] for each problem sharing a word with what was typed, then
//            [{id, why: 'broader', of}] for the broader problem of each, leaving
//            out any problem already in `found`
//
// A match is {kind, id, how, name, field, line, shared}: `shared` is true when
// the name is the record's own shared name (field and line null).
export function search(typed, names, records) {
  const all = [];
  for (const e of names) {
    const h = how(typed, e.name);
    if (!h) continue;
    if (e.kind === 'method' && !records.methods[e.id]) continue;
    if (e.kind === 'problem' && !records.problems[e.id]) continue;
    all.push({kind: e.kind, id: e.id, how: h, name: e.name, field: e.field ?? null, line: e.line ?? null,
              shared: e.line == null && e.field == null});
  }

  // A name matched that is recorded for more than one method.
  const byName = new Map();
  for (const m of all.filter(m => m.kind === 'method')) {
    const k = key(m.name);
    if (!byName.has(k)) byName.set(k, []);
    byName.get(k).push(m);
  }
  const clashes = [];
  const inClash = new Set();
  for (const group of byName.values()) {
    if (new Set(group.map(m => m.id)).size < 2) continue;
    const seen = new Set(), methods = [];
    for (const m of group) {
      const at = m.id + ' ' + m.field;
      if (seen.has(at)) continue;
      seen.add(at);
      methods.push(m);
      inClash.add(m.id);
    }
    methods.sort(byLabel(records));
    clashes.push({name: group[0].name, how: group.reduce((b, m) => RANK[m.how] < RANK[b] ? m.how : b, 'slip'), methods});
  }
  clashes.sort((a, b) => RANK[a.how] - RANK[b.how] || (key(a.name) < key(b.name) ? -1 : 1));

  // Every other record, once, by its best match: exact before short before a
  // slip, and its shared name before a name a field gives it.
  const best = new Map();
  for (const m of all) {
    if (m.kind === 'method' && inClash.has(m.id)) continue;
    const at = m.kind + ' ' + m.id, had = best.get(at);
    if (!had || RANK[m.how] < RANK[had.how] || (RANK[m.how] === RANK[had.how] && m.shared && !had.shared)) best.set(at, m);
  }
  const found = [...best.values()].sort((a, b) => RANK[a.how] - RANK[b.how] || byLabel(records)(a, b));

  const exactProblem = all.some(m => m.kind === 'problem' && m.how === 'exact');
  // A problem already found by a name is not listed again as nearby.
  const foundProblems = new Set(found.filter(m => m.kind === 'problem').map(m => m.id));
  const near = exactProblem ? null : nearby(typed, names, records).filter(n => !foundProblems.has(n.id));
  return {clashes, found, exactProblem, nearby: near};
}

// The problems that share a word of more than three letters with what was
// typed, by any of their names, and the broader problem of each.
export function nearby(typed, names, records) {
  const want = new Set(words(typed));
  if (!want.size) return [];
  const shared = new Map();
  for (const e of names) {
    if (e.kind !== 'problem' || !records.problems[e.id]) continue;
    for (const w of words(e.name)) {
      if (!want.has(w)) continue;
      if (!shared.has(e.id)) shared.set(e.id, new Set());
      shared.get(e.id).add(w);
    }
  }
  const order = byLabel(records);
  const near = [...shared.keys()].map(id => ({kind: 'problem', id})).sort(order)
    .map(({id}) => ({id, why: 'word', words: [...shared.get(id)].sort()}));
  const listed = new Set(near.map(n => n.id));
  const broader = [];
  for (const n of near) {
    const b = records.problems[n.id].broader;
    if (b && records.problems[b] && !listed.has(b)) {
      listed.add(b);
      broader.push({id: b, why: 'broader', of: n.id});
    }
  }
  return near.concat(broader);
}


// -- the words on pages --------------------------------------------------------

// Common words, which say nothing of what a page is about. Words of three
// letters or fewer are left out as well, so none of those is listed here.
export const COMMON = new Set(`about above across after again against almost along also among another anyone
anything around away back because been before behind being below beside best better between both came cannot
come could does doing done down during each either else enough even ever every find from further gets give given
goes going good have having here hers herself himself into itself just keep kind know last least less like many
might more most much must myself near need never next once only onto other others ours over perhaps please quite
rather really same seem shall should show since some something sometimes still such take than that their theirs
them then there these they thing things this those though through thus till too under unless until upon used
using very want wants well were what whatever when where whether which while whom whose will with within without
would your yours yourself`.split(/\s+/));

const HYPHENS = /[\-‐‑]/gu;
const ENDS = /^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu;

// The words typed, as the words on pages are compared: split at spacing,
// without capitals or marks at either end, and a hyphenated word kept whole
// with its hyphens taken out, so "min-sum" is the one word "minsum".
export function pageWords(text) {
  return String(text ?? '').normalize('NFC').toLowerCase().split(/\s+/)
    .map(w => w.replace(HYPHENS, '').replace(ENDS, '')).filter(Boolean);
}

// The words a page holds: each word as pageWords gives it, and each part of
// a hyphenated word as well, so a page with "sum-product" holds "sumproduct",
// "sum" and "product".
export function wordsHeld(text) {
  const held = new Set();
  for (const raw of String(text ?? '').normalize('NFC').toLowerCase().split(/\s+/)) {
    const whole = raw.replace(HYPHENS, '').replace(ENDS, '');
    if (whole) held.add(whole);
    for (const part of raw.split(HYPHENS)) {
      const p = part.replace(ENDS, '');
      if (p) held.add(p);
    }
  }
  return held;
}

// The words typed that count when searching the words on pages: no common
// word and no word of three letters or fewer, each once.
export function meaningful(typed) {
  return [...new Set(pageWords(typed).filter(w => letters(w) > 3 && !COMMON.has(w)))];
}

// The pages whose words hold every meaningful word typed, each with those
// words. `pages` is [{kind, id, content}], in the order the search tool gave
// them; a page in `shown` (a set of 'kind id') is left out. None when no
// meaningful word was typed.
export function pageMatches(typed, pages, shown = new Set()) {
  const want = meaningful(typed);
  if (!want.length) return [];
  const out = [], seen = new Set();
  for (const p of pages) {
    const at = p.kind + ' ' + p.id;
    if (shown.has(at) || seen.has(at)) continue;
    const has = wordsHeld(p.content);
    if (want.every(w => has.has(w))) {
      seen.add(at);
      out.push({kind: p.kind, id: p.id, words: want});
    }
  }
  return out;
}

// -- the words the page shows ------------------------------------------------------

const NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];

export function number(n) {
  return NUMBERS[n] || String(n);
}

export function quoted(text) {
  return '“' + text + '”';
}

function joined(items) {
  return items.length < 2 ? items.join('') : items.slice(0, -1).join(', ') + ' and ' + items[items.length - 1];
}

// The words that say how a record was found by a name, and whether they
// belong in a `matched` part: they do when the name is not its shared name.
export function foundWords(m, typed, fields) {
  const field = m.field ? (fields[m.field] || m.field) : null;
  const its = m.shared ? 'the name praxlib lists it under'
    : field ? 'its name in ' + field : 'a name recorded for it, with no field recorded';
  if (m.how === 'exact') {
    if (m.shared) return {words: 'Found by its name.', matched: false};
    return {words: field ? 'Called ' + quoted(m.name) + ' in ' + field + '. Found by that name.'
                         : 'Found by the name ' + quoted(m.name) + ', a name recorded for it, with no field recorded.',
            matched: true};
  }
  if (m.how === 'short') {
    return {words: quoted(typed) + ' is made of the first letters of ' + quoted(m.name) + ', ' + its + '.', matched: !m.shared};
  }
  return {words: 'Close to ' + quoted(m.name) + ', ' + its + '. One letter differs from what you typed.', matched: !m.shared};
}

// What the records say of who wrote the lines and what has checked them,
// from the summary the build puts in records.json:
// {lines, by: {kind: count}, checked: count}. Null when there are no lines.
export function linesNote(summary) {
  if (!summary || !summary.lines) return null;
  const n = summary.lines, by = summary.by || {}, checked = summary.checked || 0;
  const KINDS = [['ai-run', 'an AI run, meaning an AI model working on its own'],
                 ['person-in-field', 'a person in the field'], ['person-with-ai', 'a person handing in work their AI did']];
  const lines = n === 1 ? 'line' : 'lines';
  const out = ['Each thing praxlib records is a line: one statement with its own source.'];
  const kinds = KINDS.filter(([k]) => by[k]);
  if (kinds.length === 1) {
    out.push((n === 1 ? 'The one line so far was' : 'Every one of the ' + n + ' lines so far was') + ' written by ' + kinds[0][1] + '.');
  } else {
    out.push('Of the ' + n + ' ' + lines + ' so far, ' + joined(kinds.map(([k, w]) => by[k] + ' ' + (by[k] === 1 ? 'was' : 'were') + ' written by ' + w)) + '.');
  }
  if (!checked) out.push(n === 1 ? 'Nothing has checked it yet.' : 'Nothing has checked any of them yet.');
  else if (checked === n) out.push(n === 1 ? 'It has been checked.' : 'Every one of them has been checked.');
  else out.push(checked + ' of them ' + (checked === 1 ? 'has' : 'have') + ' been checked. Nothing has checked the rest yet.');
  return out.join(' ');
}

// Everything the search page shows for the words typed, in order, as plain
// data; search.mjs only puts it on the page. `pages` is what the search tool
// found among the words on pages: [{kind, id, content}].
export function view(typed, names, records, pages = []) {
  const got = search(typed, names, records);
  const label = (kind, id) => labelOf(records, kind, id);
  const shown = new Set();
  const asResult = m => {
    shown.add(m.kind + ' ' + m.id);
    const said = foundWords(m, typed, records.fields);
    return {kind: m.kind, id: m.id, field: m.field, sub: said.words, matched: said.matched};
  };
  const clashes = got.clashes.map(c => {
    const many = number(new Set(c.methods.map(m => m.id)).size);
    return {heading: 'One name, ' + many + ' methods',
            says: quoted(c.name) + ' is recorded as a name of ' + many
              + ' different methods. Each field below uses it for its own method. Pick the one your field means.',
            results: c.methods.map(asResult)};
  });
  const found = got.found.length
    ? {heading: got.found.length + ' found for ' + quoted(typed), results: got.found.map(asResult)} : null;
  let near = null;
  if (got.nearby && got.nearby.length) {
    near = {heading: (clashes.length || found ? 'No problem matches exactly.' : 'Nothing matches exactly.') + ' These problems are near:',
            results: got.nearby.map(n => {
              shown.add('problem ' + n.id);
              const inLabel = n.why === 'word' && n.words.every(w => words(label('problem', n.id)).includes(w));
              return {kind: 'problem', id: n.id, field: null, matched: false,
                      sub: n.why === 'word'
                        ? 'Shares the word' + (n.words.length > 1 ? 's ' : ' ') + joined(n.words.map(quoted)) + (inLabel ? '' : ', in a name a field gives it')
                        : 'The broader problem of ' + quoted(label('problem', n.of))};
            })};
  }
  const known = pages.filter(p => (p.kind === 'method' ? records.methods : records.problems)[p.id]);
  const hits = pageMatches(typed, known, shown);
  const onPages = hits.length ? {
    heading: 'Found in the words on pages',
    says: 'Each of these pages holds ' + (hits[0].words.length > 1 ? 'every one of the words ' : 'the word ') + joined(hits[0].words.map(quoted))
      + '. They are listed in no order of rank.',
    results: hits.map(h => ({kind: h.kind, id: h.id, field: null, matched: false,
                             sub: 'Its page holds the word' + (h.words.length > 1 ? 's ' : ' ') + joined(h.words.map(quoted)) + '.'})),
  } : null;
  const anything = clashes.length || found || near || onPages;
  const none = anything ? null : {strong: 'Nothing near ' + quoted(typed) + ' was found.',
                                  says: 'That does not mean no method exists. It may only mean nobody has looked yet.'};
  return {clashes, found, nearby: near, onPages, none, note: anything ? linesNote(records.lines) : null};
}
