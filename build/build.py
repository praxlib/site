"""Build the working site from the record files.

Usage: python -I build/build.py [--made-up] <records dir> <template.html> <out index.html>

The records are JSON, one file for each record, in a checkout of
praxlib/records. This is the one-page working site from before the product
design. Its page still finds records by their old names, so this script hands
the page each record's name (`slug`, `openalex` or `key`) where the record file
holds a permanent id. Slice 1 replaces the page and gives every record an
address built on its id.

The page still shows a state for each line, an older scheme the records no
longer hold. A line that nothing has checked shows as "unchecked", as every
line did before. The page cannot show what has checked a line, so the build
stops if any line holds a check.

Records made up for a test are refused unless --made-up is given. The page
then says "Made-up test records" at the top.

Words copied from sources are never put on the page.
"""
import glob
import json
import os
import sys

args = sys.argv[1:]
made_up = '--made-up' in args
if made_up:
    args.remove('--made-up')
if len(args) != 3:
    sys.exit(__doc__)
repo, template, out = args


def load_all(folder):
    records = []
    for p in sorted(glob.glob(os.path.join(repo, folder, '*.json'))):
        with open(p, encoding='utf-8') as f:
            records.append(json.load(f))
    return records


methods = load_all('methods')
problems = load_all('problems')
sources = load_all('sources')
fields = load_all('fields')
lines = load_all('lines')
if not lines:
    sys.exit('No records found in ' + repo + '. It must be a checkout of praxlib/records that holds the records.')
if not made_up:
    for r in methods + problems + sources + fields + lines:
        if r.get('made_up') is True:
            sys.exit(r['id'] + ' is made up for a test. Made-up records are built only with --made-up.')

# the page's old names, by permanent id
mname = {m['id']: m['slug'] for m in methods}
pname = {p['id']: p['slug'] for p in problems}
fname = {f['id']: f['openalex'] for f in fields}
sname = {s['id']: s['key'] for s in sources}

LEVELS = ('domains', 'fields', 'subfields')
fields.sort(key=lambda f: (LEVELS.index(f['openalex'].split('/')[0]), int(f['openalex'].split('/')[1])))
SOURCE_KINDS = ('arxiv', 'doi', 'url')
sources.sort(key=lambda s: (SOURCE_KINDS.index(s['key'].split(':')[0]), s['key']))
problems.sort(key=lambda p: p['slug'])
lines.sort(key=lambda c: c['slug'])

EV_KEEP = ('source', 'where', 'support', 'name_as_written', 'field_as_written', 'uptake', 'outcome', 'limits_plain', 'combined_with_as_written')
CLAIM_KEEP = ('method', 'field', 'problem', 'name', 'other', 'broader', 'on', 'adds', 'changed', 'holds', 'conditions_plain', 'done_this_way', 'of_field', 'match', 'source')
POINTS_AT = {'method': mname, 'broader': mname, 'on': mname, 'problem': pname, 'field': fname, 'of_field': fname, 'source': sname}
claims = []
for c in lines:
    item = {'slug': c['slug'], 'kind': c['claim']}
    for k in CLAIM_KEEP:
        if c.get(k) is not None:
            item[k] = POINTS_AT[k][c[k]] if k in POINTS_AT else c[k]
    if c['claim'] in ('variant-of', 'agrees-with'):
        item['other'] = mname[c['other']]
    if c['claim'] == 'same-problem':
        item['other'] = pname[c['other']]
    if c.get('with'):
        item['with'] = [mname[w] for w in c['with']]
    if c.get('checks'):
        sys.exit(c['id'] + ' holds a check. The old working page cannot show what has checked a line.')
    item['state'] = 'unchecked'
    item['evidence'] = [{k: (sname[e[k]] if k == 'source' else e[k]) for k in EV_KEEP if e.get(k) is not None} for e in c.get('evidence', [])]
    claims.append(item)

order = ['interval-arithmetic', 'interval-domain', 'feasibility-based-bounds-tightening', 'interval-reachability-analysis', 'mixed-monotonicity-method', 'growth-bound-method',
         'sum-product', 'max-product', 'kalman-filter', 'forward-backward', 'viterbi', 'fast-fourier-transform', 'bethe-approximation', 'difference-in-differences']
# methods the order does not name, such as made-up ones, come after it
methods.sort(key=lambda m: (order.index(m['slug']) if m['slug'] in order else len(order), m['slug']))
data = {
    'built': '9 December 2026',
    'methods': [{'id': m['slug'], 'symbol': m['symbol'], 'level': m['level'], 'label': m['prefLabel'], 'definition': m['definition'], 'steps': m.get('steps') or [], 'carried_out_by': m['carried_out_by']} for m in methods],
    'problems': [{'id': p['slug'], 'label': p['prefLabel'], 'given': p['given'], 'wanted': p['wanted'], 'aim': p['aim'], 'broader': pname[p['broader']] if p.get('broader') else None} for p in problems],
    'fields': [{'id': f['openalex'], 'label': f['prefLabel'], 'broader': fname[f['broader']] if f.get('broader') else None} for f in fields],
    'sources': [{'id': s['key'], 'kind': s['kind'], 'title': s['title'], 'authors': s['authors'], 'year': s['year'], 'link': s['link']} for s in sources],
    'claims': claims,
}
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
with open(template, encoding='utf-8') as f:
    html = f.read()
assert '/*__DATA__*/' in html
if made_up:
    assert html.count('<body>') == 1
    html = html.replace('<body>', '<body>\n<p role="note" style="margin:0;padding:8px 16px;background:#fde68a;color:#000;font-weight:700">Made-up test records</p>')
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write(html.replace('/*__DATA__*/', blob))
print('built', out, len(html) + len(blob), 'bytes;', len(claims), 'claims;', sum(len(c['evidence']) for c in claims), 'evidence entries')
