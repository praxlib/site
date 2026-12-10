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
//            [{id, why: 'broader', of}] for the broader problem of each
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
  return {clashes, found, exactProblem, nearby: exactProblem ? null : nearby(typed, names, records)};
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
