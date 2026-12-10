"""Measure how `praxlib build` grows as the records grow (contract, section 7).

Usage:
  python tools/scale_measure.py [options] SIZE [SIZE ...]

Each SIZE is `real`, the real records as they are, or a number of lines: a
made-up record set of about that many lines is written to a temporary folder
and built with --made-up. Sizes are run in the order given. For each size it
prints the number of records by kind, the build time split into its parts, the
files written by kind of page, the total size, the size of the search files a
reader's browser fetches for one search, the largest file and the peak memory
of the build.

Options:
  --records DIR        the real records (default: ../records beside this clone)
  --work DIR           where the made-up records and the built sites go
                       (default: a new temporary folder, removed at the end)
  --keep               keep the work folder
  --json FILE          also write every measurement to FILE as JSON
  --runs N             builds of each size; default 2, or 1 when the first
                       build takes two minutes or more
  --stop-minutes M     build no larger size once one build takes more than M
                       minutes (default 10)
  --lines-per-method N, --lines-per-problem N, --lines-per-source N
                       how many lines the made-up set has for each method,
                       problem and source (default 6, 10 and 2.5); guesses
                       about how real records will grow
  --profile            also profile each first build and print where the time went
  --seed N             the seed of the made-up set (default 1)

It ends with 0 when every build ran, 1 when a build failed, and 2 when the
arguments are not as above.

The made-up records are plainly made up: every one is marked `made_up`, their
names read "Made-up method 00001" and the like, and their other words are
nonsense words built from syllables, never words from a source. The five
fields kept for a source's own words stay empty. They pass `praxlib check
--made-up`, take their ids from praxlib.ids and its ledger, and are never
stored in the repository. Each kind of line is as common as among the real
records when this was written (30 lines, 10 December 2026: used-in 12, name 6,
broader 6, built-on 2, and one each of same-as, agrees-with, explained-in and
variant-of), scaled to 95 in 100 lines; each of the five kinds no real line
has yet (implemented-in, no-use-found, problem-name, same-problem, used-with)
takes 1 in 100. About one line in six has more than one version, and a quarter
of those have three, as five of the 30 real lines have two.

`tools/scale.py` is the contract's generator of the scale set; this script
writes its own set, shaped like the real records, and leaves that one as it is.
"""
import argparse
import cProfile
import gzip
import io
import json
import math
import os
import pstats
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

CLONE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(CLONE, 'src')
sys.path.insert(0, SRC)

DAY = '2026-12-09'
EARLIER = ('2026-11-20', '2026-12-01')

# Lines of each kind among the real records, 10 December 2026 (30 lines)
REAL_LINES = {'used-in': 12, 'name': 6, 'broader': 6, 'built-on': 2, 'same-as': 1, 'agrees-with': 1,
              'explained-in': 1, 'variant-of': 1}
ABSENT = ('implemented-in', 'no-use-found', 'problem-name', 'same-problem', 'used-with')
ABSENT_SHARE = 0.01


def claim_shares():
    total = sum(REAL_LINES.values())
    rest = 1 - ABSENT_SHARE * len(ABSENT)
    shares = {c: rest * n / total for c, n in REAL_LINES.items()}
    shares.update({c: ABSENT_SHARE for c in ABSENT})
    return shares


# -- made-up words ------------------------------------------------------------

SYLLABLES = [c + v for c in 'bdfgklmnprstvz' for v in ('a', 'e', 'i', 'o', 'u', 'ai', 'ou')]


class Words:
    """Nonsense words, built from syllables, drawn so that a few are common and
    most are rare, as words in real text are."""

    def __init__(self, rng, size=40000):
        seen, self.vocab = set(), []
        while len(self.vocab) < size:
            w = ''.join(rng.choice(SYLLABLES) for _ in range(rng.randint(2, 4)))
            if w not in seen:
                seen.add(w)
                self.vocab.append(w)
        self.rng = rng

    def word(self):
        return self.vocab[int(len(self.vocab) ** self.rng.random()) - 1]

    def some(self, n):
        return ' '.join(self.word() for _ in range(n))

    def sentence(self, lo, hi):
        s = self.some(self.rng.randint(lo, hi))
        return s[0].upper() + s[1:] + '.'


def skewed(rng, items):
    """One item, the earlier ones far more often: a few methods and problems have many lines."""
    return items[int(len(items) * rng.random() ** 2.5)]


# -- the made-up set ----------------------------------------------------------

def write_record(folder, kind_folder, record):
    record['made_up'] = True
    with open(os.path.join(folder, kind_folder, record['id'] + '.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(record, indent=2, ensure_ascii=False) + '\n')


def make_records(folder, n_lines, per_method=6.0, per_problem=10.0, per_source=2.5, seed=1):
    """Write a made-up records folder of n_lines lines. Return its counts."""
    from praxlib.ids import mint
    rng = random.Random(seed)
    words = Words(rng)
    for d in ('methods', 'problems', 'fields', 'sources', 'lines'):
        os.makedirs(os.path.join(folder, d), exist_ok=True)
    n_methods = max(3, round(n_lines / per_method))
    n_problems = max(3, round(n_lines / per_problem))
    n_sources = max(2, round(n_lines / per_source))
    n_fields = max(20, min(250, n_lines // 40))
    fields = mint(folder, 'field', n_fields)
    methods = mint(folder, 'method', n_methods)
    problems = mint(folder, 'problem', n_problems)
    sources = mint(folder, 'source', n_sources)
    lines = mint(folder, 'line', n_lines)
    for n, i in enumerate(fields):
        write_record(folder, 'fields', {'id': i, 'openalex': 'subfields/' + str(90000 + n),
                                        'prefLabel': 'Made-up field %03d' % (n + 1)})
    for n, i in enumerate(methods):
        m = {'id': i, 'slug': 'made-up-' + i, 'symbol': 'Mu', 'level': 'family' if rng.random() < 0.07 else 'method',
             'prefLabel': 'Made-up method %05d' % (n + 1), 'definition': words.sentence(14, 24),
             'steps': [words.sentence(5, 10) for _ in range(rng.randint(3, 5))] if rng.random() < 0.3 else [],
             'carried_out_by': 'calculation', 'exactMatch': [], 'replaced_by': None}
        write_record(folder, 'methods', m)
    aims = ('measure', 'make', 'gather', 'describe', 'estimate', 'calculate', 'choose', 'check', 'imitate')
    for n, i in enumerate(problems):
        p = {'id': i, 'slug': 'made-up-' + i, 'prefLabel': 'Made-up problem %05d, %s' % (n + 1, words.some(3)),
             'given': words.sentence(10, 20), 'wanted': words.sentence(8, 16), 'aim': rng.choice(aims),
             'broader': problems[rng.randrange(n)] if n and rng.random() < 0.3 else None, 'placed_by': [], 'replaced_by': None}
        write_record(folder, 'problems', p)
    for n, i in enumerate(sources):
        write_record(folder, 'sources', {'id': i, 'key': 'url:https://example.org/made-up/' + i,
                                         'kind': 'paper' if rng.random() < 0.83 else 'guide',
                                         'title': 'Made-up source %06d' % (n + 1), 'authors': 'Made-up Author',
                                         'year': rng.randint(1950, 2026), 'link': 'https://example.org/made-up/' + i})
    shares = claim_shares()
    claims = list(shares)
    weights = [shares[c] for c in claims]
    authors = (
        ({'kind': 'ai-run', 'tool': 'Made-up tool', 'model': None, 'note': 'made up for a scale test', 'name': None}, 0.9),
        ({'kind': 'person-with-ai', 'tool': 'Made-up tool', 'model': None, 'note': None, 'name': 'A made-up person'}, 0.05),
        ({'kind': 'person-in-field', 'tool': None, 'model': None, 'note': None, 'name': 'A made-up person'}, 0.05),
    )
    counts = {'versions': 0, 'several_versions': 0, 'claims': {}}

    def two_methods():
        a = skewed(rng, methods)
        b = rng.choice(methods)
        while b == a:
            b = rng.choice(methods)
        return a, b

    def name():
        if rng.random() < 0.15:
            return ''.join(rng.choice('ABCDEFGHKLMNPRSTVZ') for _ in range(rng.randint(2, 4)))
        return words.some(rng.randint(2, 3))

    def statement(claim):
        if claim == 'used-in':
            return {'method': skewed(rng, methods), 'field': rng.choice(fields), 'problem': skewed(rng, problems)}
        if claim == 'name':
            return {'method': skewed(rng, methods), 'name': name(), 'field': rng.choice(fields) if rng.random() < 0.83 else None}
        if claim == 'broader':
            a, b = two_methods()
            holds = rng.choice(('always', 'under-conditions'))
            s = {'method': a, 'broader': b, 'holds': holds}
            if holds == 'under-conditions':
                s.update({'conditions_plain': words.sentence(8, 16) if rng.random() < 0.8 else None, 'done_this_way': 'not-looked'})
            return s
        if claim == 'built-on':
            a, b = two_methods()
            return {'method': a, 'on': b, 'adds': words.sentence(5, 12)}
        if claim == 'variant-of':
            a, b = two_methods()
            return {'method': a, 'other': b, 'changed': words.sentence(6, 14)}
        if claim == 'agrees-with':
            a, b = two_methods()
            return {'method': a, 'other': b, 'holds': 'under-conditions', 'conditions_plain': words.sentence(8, 18)}
        if claim == 'same-as':
            return {'method': skewed(rng, methods), 'other': words.some(2)}
        if claim == 'explained-in':
            return {'method': skewed(rng, methods), 'source': rng.choice(sources), 'name': name(), 'field': rng.choice(fields)}
        if claim == 'implemented-in':
            return {'method': skewed(rng, methods), 'source': rng.choice(sources)}
        if claim == 'no-use-found':
            return {'method': skewed(rng, methods), 'field': rng.choice(fields)}
        if claim == 'problem-name':
            return {'problem': skewed(rng, problems), 'field': rng.choice(fields), 'name': words.some(rng.randint(2, 4))}
        if claim == 'same-problem':
            a = skewed(rng, problems)
            b = rng.choice(problems)
            while b == a:
                b = rng.choice(problems)
            return {'problem': a, 'other': b}
        if claim == 'used-with':
            a, b = two_methods()
            return {'method': a, 'with': [b], 'problem': skewed(rng, problems), 'field': rng.choice(fields)}
        raise ValueError(claim)

    def evidence(claim, s):
        e = {'source': s['source'] if claim == 'explained-in' else rng.choice(sources),
             'where': 'Section %d' % rng.randint(1, 12), 'quote': None,
             'support': rng.choice(('stated', 'stated', 'stated', 'shown', 'compared')),
             'runs': [], 'quote_found': None, 'reviewed_by': None}
        if claim in ('used-in', 'name'):
            e['name_as_written'] = s.get('name') or words.some(2)
            if rng.random() < 0.6 and s.get('field'):
                e['field_as_written'] = words.some(2)
        if claim == 'used-in':
            e['outcome'] = rng.choice(('works', 'works', 'works-within-limits', 'falls-short', 'not-stated'))
            e['uptake'] = rng.choice(('common', 'some', 'one-off', 'not-stated'))
            if rng.random() < 0.25:
                e['limits_plain'] = words.sentence(8, 16)
        return e

    def n_evidence():
        r = rng.random()
        return 1 if r < 0.80 else 2 if r < 0.97 else 3

    for i in lines:
        claim = rng.choices(claims, weights)[0]
        counts['claims'][claim] = counts['claims'].get(claim, 0) + 1
        r = rng.random()
        n_versions = 1 if r < 5 / 6 else (2 if r < 5 / 6 + 1 / 8 else 3)
        counts['versions'] += n_versions
        counts['several_versions'] += n_versions > 1
        author = rng.choices([a for a, _ in authors], [w for _, w in authors])[0]
        dates = list(EARLIER[3 - n_versions:]) + [DAY]
        wordings = []
        for _ in range(n_versions):
            s = dict({'claim': claim}, **statement(claim))
            s['evidence'] = [evidence(claim, s) for _ in range(n_evidence())]
            wordings.append(s)
        now = wordings[-1]
        record = {'id': i, 'slug': 'made-up-' + i}
        record.update(now)
        versions = []
        for v in range(n_versions):
            entry = {'n': v + 1, 'date': dates[v], 'author': author,
                     'reason': None if v == 0 else 'Made up for a test: ' + words.some(5) + '.'}
            if v < n_versions - 1:
                entry['was'] = dict(wordings[v], made_up=True)
            versions.append(entry)
        record.update({'author': author, 'written': dates[0], 'entered': dates[0], 'versions': versions,
                       'checks': [], 'reports': []})
        write_record(folder, 'lines', record)
    counts.update({'methods': len(methods), 'problems': len(problems), 'fields': len(fields),
                   'sources': len(sources), 'lines': len(lines)})
    return counts


def real_counts(folder):
    from praxlib.site.build import read_records
    rs = read_records(folder)
    lines = rs['lines'].values()
    claims = {}
    for l in lines:
        claims[l['claim']] = claims.get(l['claim'], 0) + 1
    return {'methods': len(rs['methods']), 'problems': len(rs['problems']), 'fields': len(rs['fields']),
            'sources': len(rs['sources']), 'lines': len(rs['lines']),
            'versions': sum(len(l['versions']) for l in lines),
            'several_versions': sum(1 for l in lines if len(l['versions']) > 1), 'claims': claims}


# -- one build, in a child process, timed in its parts -------------------------

def peak_memory(handle=None):
    """Peak memory in bytes of this process, or of the process `handle` on
    Windows. On Linux and macOS, of this process or, with handle='children', of
    its largest finished child. None when it cannot be read."""
    try:
        if os.name == 'nt':
            import ctypes
            from ctypes import wintypes

            class Counters(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [
                    (n, ctypes.c_size_t) for n in ('PeakWorkingSetSize', 'WorkingSetSize', 'QuotaPeakPagedPoolUsage',
                                                   'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                                                   'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage')]
            k = ctypes.WinDLL('kernel32')
            k.GetCurrentProcess.restype = wintypes.HANDLE
            k.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
            c = Counters()
            c.cb = ctypes.sizeof(c)
            h = k.GetCurrentProcess() if handle is None else wintypes.HANDLE(int(handle))
            if not k.K32GetProcessMemoryInfo(h, ctypes.byref(c), c.cb):
                return None
            return int(c.PeakWorkingSetSize)
        import resource
        who = resource.RUSAGE_CHILDREN if handle == 'children' else resource.RUSAGE_SELF
        kb = resource.getrusage(who).ru_maxrss
        return kb if sys.platform == 'darwin' else kb * 1024
    except Exception:
        return None


def child_build(records, out, made_up, result_path, profile_path):
    """Run one build here, with its parts timed, and write what was measured."""
    from praxlib.site import build as b
    from praxlib.site import search
    times = {}

    def timed(name, fn):
        def wrapper(*a, **k):
            t = time.perf_counter()
            try:
                return fn(*a, **k)
            finally:
                times[name] = times.get(name, 0.0) + time.perf_counter() - t
        return wrapper

    tool = {}

    class TimedSubprocess:
        """search.after runs Pagefind with subprocess.run; this runs it the same
        way and also reads its peak memory before the process is let go."""
        PIPE = subprocess.PIPE

        @staticmethod
        def run(args, cwd=None, capture_output=False, text=False, encoding=None, errors=None):
            p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=text, encoding=encoding, errors=errors)
            out_, err = p.communicate()
            tool['peak_memory'] = peak_memory(p._handle) if os.name == 'nt' else peak_memory('children')
            return subprocess.CompletedProcess(args, p.returncode, out_, err)

    search.subprocess = TimedSubprocess
    b.check_folder = timed('check', b.check_folder)
    b.read_records = timed('read', b.read_records)
    b.site_files = timed('make_pages', b.site_files)
    search.after = timed('search_index', search.after)
    b._same_as_written = timed('recheck_written', b._same_as_written)
    b._swap = timed('swap', b._swap)
    prof = cProfile.Profile() if profile_path else None
    t = time.perf_counter()
    if prof:
        prof.enable()
    site = b.load(records, made_up)
    t_load = time.perf_counter() - t
    t2 = time.perf_counter()
    count = b.write(site, out)
    t_write = time.perf_counter() - t2
    if prof:
        prof.disable()
        prof.dump_stats(profile_path)
    total = time.perf_counter() - t
    times['load_other'] = t_load - times.get('check', 0) - times.get('read', 0)
    times['write_pages'] = t_write - sum(times.get(k, 0) for k in ('make_pages', 'search_index', 'recheck_written', 'swap'))
    with open(result_path, 'w', encoding='utf-8') as f:
        json.dump({'files_said': count, 'times': times, 'total': total, 'peak_memory': peak_memory(),
                   'tool_peak_memory': tool.get('peak_memory')}, f)


def run_build(records, out, made_up, result_path, profile_path=None):
    if os.path.exists(out):
        shutil.rmtree(out)
    env = dict(os.environ, PYTHONPATH=SRC + os.pathsep + os.environ.get('PYTHONPATH', ''))
    args = [sys.executable, os.path.abspath(__file__), '--child', records, out, '1' if made_up else '0', result_path,
            profile_path or '']
    t = time.perf_counter()
    run = subprocess.run(args, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    wall = time.perf_counter() - t
    if run.returncode != 0:
        return None, (run.stdout + run.stderr).strip()[-3000:]
    with open(result_path, encoding='utf-8') as f:
        r = json.load(f)
    r['wall'] = wall
    return r, None


# -- what was written ----------------------------------------------------------

def page_kind(rel):
    parts = rel.split('/')
    if parts[0] == 'm':
        return 'method'
    if parts[0] == 'p':
        return 'problem'
    if parts[0] == 'l':
        return 'version' if len(parts) > 2 and parts[2] == 'v' else 'line'
    if parts[0] == 'search':
        return 'search'
    if parts[0] == 'pagefind':
        return 'search_index'
    return 'rest'


def files_written(out):
    by_kind, total, largest = {}, 0, ('', 0)
    allocated = search_bytes = 0
    for d, _, names in os.walk(out):
        for n in names:
            path = os.path.join(d, n)
            rel = os.path.relpath(path, out).replace(os.sep, '/')
            size = os.path.getsize(path)
            k = page_kind(rel)
            by_kind[k] = by_kind.get(k, 0) + 1
            total += size
            allocated += -(-size // 4096) * 4096
            if k == 'search_index' or rel in ('names.json', 'search/records.json'):
                search_bytes += size  # the search tool's folder and the two lists search reads
            if size > largest[1]:
                largest = (rel, size)
    return {'by_kind': by_kind, 'files': sum(by_kind.values()), 'bytes': total, 'allocated_4k': allocated,
            'search_files_bytes': search_bytes, 'largest': {'file': largest[0], 'bytes': largest[1]}}


# -- what a reader's browser fetches for one search ---------------------------

def cbor(data, i=0):
    """Decode one CBOR item from data at i: return (value, next i). Enough for Pagefind's files."""
    first = data[i]
    major, info = first >> 5, first & 31
    i += 1
    if info < 24:
        n = info
    elif info in (24, 25, 26, 27):
        size = 1 << (info - 24)
        n = int.from_bytes(data[i:i + size], 'big')
        i += size
    else:
        raise ValueError('unexpected CBOR at %d' % (i - 1))
    if major == 0:
        return n, i
    if major == 1:
        return -1 - n, i
    if major == 2:
        return bytes(data[i:i + n]), i + n
    if major == 3:
        return data[i:i + n].decode('utf-8'), i + n
    if major == 4:
        out = []
        for _ in range(n):
            v, i = cbor(data, i)
            out.append(v)
        return out, i
    if major == 5:
        out = {}
        for _ in range(n):
            k, i = cbor(data, i)
            v, i = cbor(data, i)
            out[k] = v
        return out, i
    if major == 6:
        return cbor(data, i)
    if major == 7:
        if info == 25:
            return struct.unpack('>e', data[i - 2:i])[0], i
        if info == 26:
            return struct.unpack('>f', data[i - 4:i])[0], i
        if info == 27:
            return struct.unpack('>d', data[i - 8:i])[0], i
        return {20: False, 21: True, 22: None}.get(n), i
    raise ValueError('unexpected CBOR major type %d' % major)


def pagefind_file(path):
    raw = gzip.decompress(open(path, 'rb').read())
    sig = b'pagefind_dcd'
    return raw[len(sig):] if raw.startswith(sig) else raw


def common_words():
    text = open(os.path.join(SRC, 'praxlib', 'site', 'match.mjs'), encoding='utf-8').read()
    m = re.search(r'COMMON = new Set\(`([^`]*)`', text)
    return set(m.group(1).split()) if m else set()


def on_wire(path):
    """Bytes sent for a file: its own size when it is already compressed (Pagefind's
    index files are), else its size compressed with gzip, as a host compresses
    text. Brotli, which hosts also use, makes text smaller still."""
    data = open(path, 'rb').read()
    if data[:2] == b'\x1f\x8b':
        return len(data)
    return min(len(data), len(gzip.compress(data, 6)))


def search_fetch(out):
    """What one search fetches: the fixed files, and the index pieces and page
    extracts for a middling word and for the most widespread word.

    The index pieces are worked out from Pagefind's own table of them in its
    meta file: the piece or pieces whose range of words holds the word typed,
    which Pagefind fetches before searching. The page extracts are those of the
    pages listed for words starting with the word typed, up to the 50 that
    search.mjs asks for. This follows how Pagefind loads its files, but it was
    not watched in a browser, so it is a close estimate, not a measurement."""
    pf = os.path.join(out, 'pagefind')
    entry = json.load(open(os.path.join(pf, 'pagefind-entry.json'), encoding='utf-8'))
    lang, info = next(iter(entry['languages'].items()))
    fixed = ['search/search.mjs', 'search/match.mjs', 'search/records.json', 'names.json',
             'pagefind/pagefind.js', 'pagefind/pagefind-worker.js', 'pagefind/pagefind-entry.json',
             'pagefind/wasm.%s.pagefind' % info['wasm'], 'pagefind/pagefind.%s.pf_meta' % info['hash']]
    fixed_files = {}
    for rel in fixed:
        p = os.path.join(out, *rel.split('/'))
        if os.path.isfile(p):
            fixed_files[rel] = {'bytes': os.path.getsize(p), 'wire': on_wire(p)}
    meta, _ = cbor(pagefind_file(os.path.join(pf, 'pagefind.' + info['hash'] + '.pf_meta')))
    pages = meta[1]
    chunks = meta[2]
    # word -> set of page numbers, from every index piece
    words = {}
    for c in chunks:
        data, _ = cbor(pagefind_file(os.path.join(pf, 'index', c[2] + '.pf_index')))
        for w in data[0]:
            # each page's number is given as the step from the page before
            n, found = 0, words.setdefault(w[0], set())
            for p in w[1]:
                n += p[0]
                found.add(n)
    common = common_words()
    usable = sorted((len(ps), w) for w, ps in words.items()
                    if len(w) > 3 and w.isalpha() and w not in common)
    several = [x for x in usable if x[0] >= 2] or usable
    picks = {}
    if several:
        picks['middling'] = several[len(several) // 2][1]
        picks['widest'] = usable[-1][1]

    def size(p):
        return {'bytes': os.path.getsize(p), 'wire': on_wire(p)}

    queries = {}
    for label, word in picks.items():
        hit_chunks = [c[2] for c in chunks if c[0] <= word + '\uffff' and c[1] >= word]
        found = set()
        for w, ps in words.items():
            if w.startswith(word):
                found |= ps
        frags = sorted(found)[:50]  # Pagefind ranks them; the size of one extract varies little, so any 50 will do
        idx = [size(os.path.join(pf, 'index', h + '.pf_index')) for h in hit_chunks]
        fr = [size(os.path.join(pf, 'fragment', pages[n][0] + '.pf_fragment')) for n in frags]
        queries[label] = {'word': word, 'pages_with_word': len(found), 'index_pieces': len(idx),
                          'index_bytes': sum(x['bytes'] for x in idx), 'index_wire': sum(x['wire'] for x in idx),
                          'extracts': len(fr), 'extract_bytes': sum(x['bytes'] for x in fr),
                          'extract_wire': sum(x['wire'] for x in fr)}
    fixed_bytes = sum(v['bytes'] for v in fixed_files.values())
    fixed_wire = sum(v['wire'] for v in fixed_files.values())
    for q in queries.values():
        q['total_bytes'] = fixed_bytes + q['index_bytes'] + q['extract_bytes']
        q['total_wire'] = fixed_wire + q['index_wire'] + q['extract_wire']
    return {'fixed': fixed_files, 'fixed_bytes': fixed_bytes, 'fixed_wire': fixed_wire,
            'index_pieces_in_all': len(chunks), 'pages_indexed': len(pages), 'queries': queries}


# -- reporting ------------------------------------------------------------------

def mb(n):
    return '-' if n is None else '%.1f MB' % (n / 1e6) if n >= 1e5 else '%.0f kB' % (n / 1e3)


def secs(n):
    return '%.1f s' % n if n < 120 else '%.1f min' % (n / 60)


def table(results):
    rows = []
    head = ('size', 'lines', 'versions', 'methods', 'problems', 'build (each run)', 'check+read', 'pages', 'write',
            'search index', 'files', 'method', 'problem', 'line', 'version', 'search+index', 'rest', 'on disk',
            'search fetch (middling / widest word, as sent)', 'largest file', 'peak memory (build / search tool)')
    for r in results:
        c = r['records']
        if not r.get('runs'):
            rows.append((r['size'], str(c.get('lines', '')), '', '', '', 'failed: ' + r.get('error', '')[-200:]) + ('',) * 15)
            continue
        t = r['runs'][0]['times']
        f = r['files']
        k = f['by_kind']
        q = r['search'].get('queries', {})
        rows.append((
            r['size'], str(c['lines']), str(c['versions']), str(c['methods']), str(c['problems']),
            ' / '.join(secs(x['total']) for x in r['runs']),
            secs(t.get('check', 0) + t.get('read', 0) + t.get('load_other', 0)), secs(t.get('make_pages', 0)),
            secs(t.get('write_pages', 0) + t.get('recheck_written', 0) + t.get('swap', 0)), secs(t.get('search_index', 0)),
            str(f['files']), str(k.get('method', 0)), str(k.get('problem', 0)), str(k.get('line', 0)), str(k.get('version', 0)),
            str(k.get('search', 0) + k.get('search_index', 0)), str(k.get('rest', 0)), mb(f['bytes']),
            ' / '.join(mb(q[x]['total_wire']) for x in ('middling', 'widest') if x in q),
            mb(f['largest']['bytes']) + ' ' + f['largest']['file'],
            mb(r['runs'][0]['peak_memory']) + ' / ' + mb(r['runs'][0]['tool_peak_memory'])))
    widths = [max(len(head[i]), *(len(row[i]) for row in rows)) for i in range(len(head))] if rows else [len(h) for h in head]
    out = [' | '.join(h.ljust(w) for h, w in zip(head, widths)), '-+-'.join('-' * w for w in widths)]
    out += [' | '.join(v.ljust(w) for v, w in zip(row, widths)) for row in rows]
    return '\n'.join(out)


def measure(size, args, work):
    real = size == 'real'
    result = {'size': size}
    if real:
        records = args.records
        result['records'] = real_counts(records)
    else:
        records = os.path.join(work, 'records-%s' % size)
        if os.path.exists(records):
            shutil.rmtree(records)
        t = time.perf_counter()
        result['records'] = make_records(records, int(size), args.lines_per_method, args.lines_per_problem,
                                         args.lines_per_source, args.seed)
        result['made_up_seconds'] = time.perf_counter() - t
    out = os.path.join(work, 'site-%s' % size)
    runs = []
    for n in range(args.runs or 2):
        prof = os.path.join(work, 'profile-%s.prof' % size) if args.profile and n == 0 else None
        r, error = run_build(records, out, not real, os.path.join(work, 'result-%s-%d.json' % (size, n)), prof)
        if r is None:
            result['error'] = error
            break
        runs.append(r)
        if prof:
            s = io.StringIO()
            pstats.Stats(prof, stream=s).sort_stats('cumulative').print_stats(25)
            result['profile'] = s.getvalue()
        if not args.runs and r['total'] >= 120:
            break
    result['runs'] = runs
    if runs:
        result['files'] = files_written(out)
        result['search'] = search_fetch(out)
    return result


def parse(argv):
    p = argparse.ArgumentParser(prog='scale_measure.py', add_help=True)
    p.add_argument('sizes', nargs='+')
    p.add_argument('--records', default=os.path.join(os.path.dirname(CLONE), 'records'))
    p.add_argument('--work')
    p.add_argument('--keep', action='store_true')
    p.add_argument('--json')
    p.add_argument('--runs', type=int)
    p.add_argument('--stop-minutes', type=float, default=10.0)
    p.add_argument('--lines-per-method', type=float, default=6.0)
    p.add_argument('--lines-per-problem', type=float, default=10.0)
    p.add_argument('--lines-per-source', type=float, default=2.5)
    p.add_argument('--profile', action='store_true')
    p.add_argument('--seed', type=int, default=1)
    try:
        a = p.parse_args(argv)
    except SystemExit:
        return None
    for s in a.sizes:
        if s != 'real' and not (s.isdigit() and int(s) >= 10):
            print('A size is "real" or a number of lines, 10 or more: not ' + s, file=sys.stderr)
            return None
    if (a.runs is not None and a.runs < 1) or min(a.lines_per_method, a.lines_per_problem, a.lines_per_source) <= 0:
        print('--runs and the lines per method, problem and source must be above 0.', file=sys.stderr)
        return None
    if 'real' in a.sizes and not os.path.isdir(os.path.join(a.records, 'lines')):
        print('No records at ' + a.records + '. Give them with --records.', file=sys.stderr)
        return None
    return a


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['--child']:
        records, out, made_up, result, prof = argv[1:6]
        child_build(records, out, made_up == '1', result, prof or None)
        return 0
    args = parse(argv)
    if args is None:
        return 2
    from praxlib.site.search import pagefind_program
    if pagefind_program() is None:
        print('Pagefind, the search tool, is not installed, so the site cannot be built: set PAGEFIND or run npm ci in build/.',
              file=sys.stderr)
        return 1
    work = os.path.abspath(args.work) if args.work else tempfile.mkdtemp(prefix='praxlib-scale-')
    os.makedirs(work, exist_ok=True)
    results, failed, stopped = [], False, None
    try:
        for size in args.sizes:
            if stopped:
                results.append({'size': size, 'records': {}, 'skipped': stopped})
                continue
            print('measuring', size, '...', file=sys.stderr, flush=True)
            r = measure(size, args, work)
            results.append(r)
            if not r['runs']:
                failed = True
            elif max(x['total'] for x in r['runs']) > args.stop_minutes * 60:
                stopped = 'a build of %s lines took more than %g minutes' % (size, args.stop_minutes)
        print(table([r for r in results if 'skipped' not in r]))
        if stopped:
            print('Stopped growing: ' + stopped + '.')
        for r in results:
            if r.get('files'):
                print('%s: search files, the search tool\'s folder with names.json and records.json, %s in all'
                      % (r['size'], mb(r['files']['search_files_bytes'])))
            q = r.get('search', {}).get('queries', {})
            for label, v in q.items():
                print('%s, %s word "%s": on %d pages; %d index piece(s), %d page extract(s); %s sent (%s before compression)'
                      % (r['size'], label, v['word'], v['pages_with_word'], v['index_pieces'], v['extracts'],
                         mb(v['total_wire']), mb(v['total_bytes'])))
            if r.get('profile'):
                print('\nProfile of the build of %s:\n%s' % (r['size'], r['profile']))
        if args.json:
            with open(args.json, 'w', encoding='utf-8') as f:
                json.dump({'results': results, 'stopped': stopped, 'shares': claim_shares(),
                           'lines_per': {'method': args.lines_per_method, 'problem': args.lines_per_problem,
                                         'source': args.lines_per_source}}, f, indent=1)
    finally:
        if not args.keep and not args.work:
            shutil.rmtree(work, ignore_errors=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
