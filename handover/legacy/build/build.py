"""Build the working site from the repository files.
Usage: python3 -I build.py <repo dir> <template.html> <out index.html>
Quoted words and other long passages copied from sources stay in the repository files and are left out of the page.
"""
import glob, json, os, re, sys, yaml
repo, template, out = sys.argv[1:4]

def load(p):
    return yaml.safe_load(open(p, encoding='utf-8'))

methods = [load(p) for p in sorted(glob.glob(os.path.join(repo, 'methods', '*.yml')))]
problems = [load(p) for p in sorted(glob.glob(os.path.join(repo, 'problems', '*.yml')))]
sources = [load(p) for p in sorted(glob.glob(os.path.join(repo, 'sources', '*', '*.yml')))]
fields = load(glob.glob(os.path.join(repo, 'fields', '*.yml'))[0])

EV_KEEP = ('source', 'where', 'support', 'name_as_written', 'field_as_written', 'uptake', 'outcome', 'limits_plain', 'combined_with_as_written')
CLAIM_KEEP = ('method', 'field', 'problem', 'name', 'other', 'broader', 'on', 'adds', 'changed', 'holds', 'conditions_plain', 'done_this_way', 'of_field', 'match', 'source', 'state')
claims = []
for p in sorted(glob.glob(os.path.join(repo, 'claims', '**', '*.yml'), recursive=True)):
    c = load(p)
    key = os.path.relpath(p, os.path.join(repo, 'claims'))[:-4]
    item = {'slug': re.sub(r'[^A-Za-z0-9-]+', '-', key), 'kind': c['claim']}
    for k in CLAIM_KEEP:
        if c.get(k) is not None:
            item[k] = c[k]
    item['evidence'] = [{k: e[k] for k in EV_KEEP if e.get(k) is not None} for e in c.get('evidence', [])]
    claims.append(item)

order = ['interval-arithmetic', 'interval-domain', 'feasibility-based-bounds-tightening', 'interval-reachability-analysis', 'mixed-monotonicity-method', 'growth-bound-method',
         'sum-product', 'max-product', 'kalman-filter', 'forward-backward', 'viterbi', 'fast-fourier-transform', 'bethe-approximation', 'difference-in-differences']
methods.sort(key=lambda m: order.index(m['id']))
data = {
    'built': '9 December 2026',
    'methods': [{'id': m['id'], 'symbol': m['symbol'], 'level': m['level'], 'label': m['prefLabel'], 'definition': m['definition'], 'steps': m.get('steps') or [], 'carried_out_by': m['carried_out_by']} for m in methods],
    'problems': [{'id': p['id'], 'label': p['prefLabel'], 'given': p['given'], 'wanted': p['wanted'], 'aim': p['aim'], 'broader': p.get('broader')} for p in problems],
    'fields': [{'id': f['id'], 'label': f['prefLabel'], 'broader': f.get('broader')} for f in fields],
    'sources': [{'id': s['id'], 'kind': s['kind'], 'title': s['title'], 'authors': s['authors'], 'year': s['year'], 'link': s['link']} for s in sources],
    'claims': claims,
}
# every id a claim points at must exist
mids = {m['id'] for m in data['methods']}; pids = {p['id'] for p in data['problems']}; fids = {f['id'] for f in data['fields']}; sids = {s['id'] for s in data['sources']}
for c in claims:
    for k, pool in (('method', mids), ('broader', mids), ('on', mids), ('problem', pids), ('field', fids), ('of_field', fids), ('source', sids)):
        assert c.get(k) is None or c[k] in pool, (c['slug'], k, c.get(k))
    if c['kind'] in ('variant-of', 'agrees-with'):
        assert c['other'] in mids, c['slug']
    for e in c['evidence']:
        assert e['source'] in sids, (c['slug'], e['source'])
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = open(template, encoding='utf-8').read()
assert '/*__DATA__*/' in html
os.makedirs(os.path.dirname(out), exist_ok=True)
open(out, 'w', encoding='utf-8').write(html.replace('/*__DATA__*/', blob))
print('built', out, len(html) + len(blob), 'bytes;', len(claims), 'claims;', sum(len(c['evidence']) for c in claims), 'evidence entries')
