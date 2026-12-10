"""One page for each line, at /l/<id>/, and one for each of its versions, at
/l/<id>/v/<n>/. Belongs to the builder of the line page.

The parts of both pages are those of section 3 of contracts/slice-1.md, in the
order of the drawings (drawings/slice-1-pages.html, frames 4 and 4b).

The `statement` part is the line in one plain sentence, worded here from the
record: from the line as it stands on its own page, and from a version's `was`
on the page of an earlier version. It uses the shared names of the records the
line links, and from the source no more than a recorded name of up to six
words. Every key of what a line says goes into the sentence, or, where its
recorded words run to more than one sentence, is shown beneath it as recorded,
so two versions that say different things never read the same.
"""
import re

from . import addresses, layout, rules

KIND = 'line'
VERSION_KIND = 'version'

# Whose author the top of a line page shows. Section 3 of the contract says the
# line's own `author`; each version part shows the author of its own wording.
# The owner has been asked whether the top should show the author of the
# wording as it stands instead. If he says so, make this 'latest-version'.
TOP_AUTHOR = 'line'


def top_author(line):
    """The author shown at the top of a line's own page, the date shown as its
    `written` date, and a few words that point to the versions below (empty for
    a line with one version). See TOP_AUTHOR."""
    last = line['versions'][-1]
    if TOP_AUTHOR == 'latest-version':
        note = ('This is who wrote the wording as it stands, version ' + str(last['n'])
                + ', and when. Who first wrote the line is shown under Versions below.')
        return last['author'], last['date'], note if last['n'] > 1 else ''
    note = ('This is who first wrote the line, and when. The wording as it stands is version ' + str(last['n'])
            + '. Who wrote that version is shown with it under Versions below.')
    return line['author'], line['written'], note if last['n'] > 1 else ''


# -- the line in one plain sentence ------------------------------------------

# What kind of line it is, in a few words, shown above the statement
KIND_WORDS = {
    'name': 'A line about a name for a method',
    'same-as': 'A line about a name for a method',
    'used-in': 'A line about where a method is used',
    'used-with': 'A line about methods used together',
    'broader': 'A line about how two methods are linked',
    'built-on': 'A line about how two methods are linked',
    'variant-of': 'A line about how two methods are linked',
    'agrees-with': 'A line about how two methods are linked',
    'explained-in': 'A line about where a method is explained',
    'implemented-in': 'A line about where a method is put into practice',
    'no-use-found': 'A line about a search for a use of a method',
    'problem-name': 'A line about a name for a problem',
    'same-problem': 'A line about two problems that are the same',
}
FIELD_NAME_WORDS = 'A line about a name for a field'

WHAT_A_LINE_IS = 'A line is one statement in praxlib, with its own sources, author, date and history.'

# Whether anyone uses the other method to carry out the narrower one. Each is
# given the narrower method (a) and the other (b). "Not looked for yet" and
# "looked for, and none found" never read alike.
DONE_THIS_WAY = {
    'yes': 'people do use {b} to carry out {a}',
    'no': 'people do not use {b} to carry out {a}',
    'none-found': 'someone looked for anyone who uses {b} to carry out {a}, and found nobody',
    'not-looked': 'nobody has looked yet for anyone who uses {b} to carry out {a}',
}

# How a recorded name matches a field: only what the record says. Where the
# shape does not say which side is broader, neither does the page.
MATCH_WORDS = {
    'exactMatch': 'matches the field {f} exactly',
    'closeMatch': 'matches the field {f} closely, but not exactly',
    'broadMatch': 'matches the field {f} only in part',
    'narrowMatch': 'matches the field {f} only in part',
    'relatedMatch': 'is related to the field {f}',
}

# The headings of recorded words shown beneath the statement, each as recorded
BENEATH_WORDS = {
    'conditions_plain': 'The conditions, as recorded',
    'adds': 'What it adds',
    'changed': 'What it changes',
}


def _sentences(text):
    """Recorded plain words, split into their sentences, each without its full stop."""
    text = (text or '').strip()
    return [t.strip().rstrip('.').strip() for t in re.split(r'(?<=\.)\s+(?=[A-Z])', text) if t.strip().rstrip('.').strip()]


def _plain(text):
    """Recorded plain words of one sentence, without the full stop and with a
    small first letter, to sit inside a sentence. A first word written all in
    capitals (a short form) keeps them. None when the words run to more than
    one sentence: they are then shown beneath the statement, as recorded."""
    found = _sentences(text)
    if len(found) != 1:
        return None
    said = found[0]
    first = said.split()[0]
    if not (len(first) > 1 and first.isupper()):
        said = said[:1].lower() + said[1:]
    return said


def beneath(w):
    """Recorded words that the statement leaves out, because they run to more
    than one sentence: [(heading, words as recorded)]."""
    out = []
    for key, heading in BENEATH_WORDS.items():
        if w.get(key) and _plain(w[key]) is None:
            out.append((heading, w[key]))
    return out


def _named(name):
    """A recorded name, as a source writes it, in quote marks. praxlib's own
    labels go without them."""
    return '\u201c' + name + '\u201d'


def _for_problem(site, problem_id):
    return 'for this problem: ' + site.label(problem_id)


def _field(site, field_id, before='in '):
    return before + site.label(field_id) if field_id else 'in a field the line does not record'


def _and(items):
    items = list(items)
    if len(items) < 2:
        return ''.join(items)
    return ', '.join(items[:-1]) + ' and ' + items[-1]


def _source_name(site, source_id):
    s = site.source(source_id)
    return s['authors'] + ' (' + str(s['year']) + '), ' + _named(s['title'])


def _with_plain(said, joint, text, below):
    """Add recorded plain words to a sentence, or point below where they are shown."""
    if not text:
        return said
    one = _plain(text)
    return said + (joint + one if one is not None else below)


def _core(site, w):
    """The heart of the sentence for one kind of line, ending with what the
    sentence must name last. `w` is what the line says: the line as it stands,
    or a version's `was`."""
    claim = w.get('claim')
    m = site.label(w['method']) if w.get('method') else None
    if claim == 'name' and m:
        if w.get('field'):
            return 'In ' + site.label(w['field']) + ', ' + m + ' is called ' + _named(w['name'])
        return m + ' is also called ' + _named(w['name'])
    if claim == 'name' and w.get('of_field'):
        said = ('In ' + site.label(w['field']) + ', the' if w.get('field') else 'The') + ' name ' + _named(w['name']) + ' '
        words = MATCH_WORDS.get(w.get('match'), 'is linked to the field {f}')
        return said + words.format(f=site.label(w['of_field']))
    if claim == 'name':
        return 'Something is called ' + _named(w.get('name') or 'a name not recorded')
    if claim == 'same-as':
        return _named(w['other']) + ' is another name for ' + m + (', used ' + _field(site, w['field']) if w.get('field') else '')
    if claim == 'used-in':
        return m + ' is used ' + _field(site, w.get('field')) + ' ' + _for_problem(site, w['problem'])
    if claim == 'used-with':
        others = _and(site.label(o) for o in w['with'])
        return m + ' is used together with ' + others + ' ' + _field(site, w.get('field')) + ' ' + _for_problem(site, w['problem'])
    if claim == 'broader':
        return m + ' is a special case of ' + site.label(w['broader'])
    if claim == 'built-on':
        return _with_plain(m + ' is built on ' + site.label(w['on']), ', and adds this: ', w.get('adds'),
                           ', and adds what is shown below')
    if claim == 'variant-of':
        return _with_plain(m + ' is a variant of ' + site.label(w['other']), ', changed in this way: ', w.get('changed'),
                           ', changed in the way shown below')
    if claim == 'agrees-with':
        return m + ' and ' + site.label(w['other']) + ' give the same results'
    if claim in ('explained-in', 'implemented-in'):
        verb = ' is explained in ' if claim == 'explained-in' else ' is put into practice in '
        said = m + verb + (_source_name(site, w['source']) if w.get('source') else 'a source')
        if w.get('name'):
            said += ', under the name ' + _named(w['name'])
            if w.get('field'):
                said += ', a name used ' + _field(site, w['field'])
        elif w.get('field'):
            said += '; the line names the field ' + site.label(w['field'])
        return said
    if claim == 'no-use-found':
        said = 'A search found no use of ' + m
        if w.get('field'):
            said += ' ' + _field(site, w['field'])
        if w.get('problem'):
            said += ' ' + _for_problem(site, w['problem'])
        return said + (', in ' + _source_name(site, w['source']) if w.get('source') else '')
    if claim == 'problem-name':
        return ('In ' + site.label(w['field']) + ', the problem recorded here as ' + site.label(w['problem'])
                + ' is called ' + _named(w['name']))
    if claim == 'same-problem':
        return 'Two recorded problems are the same: ' + site.label(w['problem']) + ', and ' + site.label(w['other'])
    raise ValueError('No words for a line of the kind ' + repr(claim))


def statement_words(site, w):
    """The line in one plain sentence, from what it says (`w`)."""
    said = _core(site, w)
    if w.get('holds') == 'always':
        said += ', and this always holds'
    elif w.get('holds') == 'under-conditions' and not w.get('conditions_plain'):
        said += ', though only in cases that this line does not name'
    if w.get('conditions_plain'):
        one = _plain(w['conditions_plain'])
        if one is not None and one.startswith('only '):
            one = one[len('only '):]
        said += ', but only when ' + one if one is not None else ', but only under the conditions shown below'
    if w.get('done_this_way'):
        b = site.link_other(w)
        words = DONE_THIS_WAY.get(w['done_this_way'])
        if words and b:
            said += '; ' + words.format(a=site.label(w['method']), b=site.label(b))
        else:
            said += '; whether anyone carries it out this way is recorded as ' + _named(w['done_this_way'])
    said = said[:1].upper() + said[1:]
    return said + '.'


def kind_words(w):
    if w.get('claim') == 'name' and not w.get('method') and w.get('of_field'):
        return FIELD_NAME_WORDS
    return KIND_WORDS.get(w.get('claim'), 'A line')


# -- pieces of these pages ---------------------------------------------------

def _head(site, address, w, chip):
    """The top of the page: what kind of line, the statement, links to what it
    is about, and what came of a use."""
    out = ['<section style="gap:14px">\n',
           '<span class="chip fill">' + layout.esc(chip) + '</span>\n',
           '<h1' + layout.attrs(data_part='statement') + ' style="font-size:24px;line-height:1.25">'
           + layout.esc(statement_words(site, w)) + '</h1>\n']
    chips = []
    ids = [w.get('method'), w.get('broader'), w.get('on')] + list(w.get('with') or [])
    if w.get('claim') in ('variant-of', 'agrees-with', 'same-problem'):
        ids.append(w.get('other'))
    ids += [w.get('problem')]
    seen = set()
    for i in ids:
        if i and i not in seen:
            seen.add(i)
            chips.append(layout.record_link(site, address, i, class_='chip'))
    for f in (w.get('field'), w.get('of_field')):
        if f:
            chips.append('<span class="chip">' + layout.esc(site.label(f)) + '</span>')
    if chips:
        out.append('<div style="display:flex;flex-wrap:wrap;gap:8px">\n' + '\n'.join(chips) + '\n</div>\n')
    out.append(recorded_beside(site, w))
    out.append('<p class="small muted">' + layout.esc(WHAT_A_LINE_IS) + '</p>\n')
    out.append('</section>\n')
    return ''.join(out)


def recorded_beside(site, w):
    """What is recorded beside the statement: recorded words too long to sit in
    it, each as recorded; what a source says came of a use, in the shared words
    of `layout.outcome_words`; and each limit recorded for it, with its source."""
    out = []
    for heading, words in beneath(w):
        out.append('<p class="small"><strong>' + layout.esc(heading) + ':</strong> ' + layout.esc(words) + '</p>\n')
    evidence = w.get('evidence') or []
    if any(e.get('outcome') for e in evidence):
        said = layout.outcome_words(site, w)
        if said:
            out.append('<p class="small"><strong>What the sources say came of it:</strong> ' + layout.esc(said) + '</p>\n')
    for e in evidence:
        if e.get('limits_plain'):
            s = site.source(e['source'])
            out.append('<p class="small"><strong>A limit, from ' + layout.esc(s['authors'] + ' (' + str(s['year']) + ')')
                       + ':</strong> ' + layout.esc(e['limits_plain']) + '</p>\n')
    return ''.join(out)


def _sources(site, address, w):
    """The sources part of a page, each with the place in it, and the owner's rule
    in place of the source's words."""
    evidence = w.get('evidence') or []
    out = ['<section>\n<h2>' + ('Source' if len(evidence) == 1 else 'Sources') + '</h2>\n']
    if not evidence:
        out.append('<p class="small">This line names no source.</p>\n')
    for e in evidence:
        out.append(layout.source(site, e['source'], e['where']))
    out.append('<div class="note"' + layout.attrs(data_part='rule', data_rule='source-words') + '>\n'
               '<strong>Why the source’s words are not shown</strong>\n'
               '<span>' + layout.esc(rules.WORDS['source-words']) + '</span>\n'
               '<a class="more" href="' + layout.esc(addresses.link(address, rules.rule_address('source-words')))
               + '">Read the rules</a>\n</div>\n')
    out.append('</section>\n')
    return ''.join(out)


AI_RUN_WORDS = '“AI run” means an AI tool wrote it, in one session, with no person handing it in.'


def _ai_note(authors, line):
    """The few words that say what an AI run is, for a page that shows one."""
    kinds = {a['kind'] for a in authors}
    kinds |= {c['by']['kind'] for c in line['checks'] if c.get('by')}
    if 'ai-run' in kinds or any(c['kind'] == 'ai-runs-agree' for c in line['checks']):
        return '<p class="small muted">' + layout.esc(AI_RUN_WORDS) + '</p>\n'
    return ''


def _who(line):
    """Who wrote the line, when, and when it was added to praxlib."""
    author, written, note = top_author(line)
    return ('<section>\n<h2>Who wrote it, and when</h2>\n<dl class="kv">\n'
            '<dt>Written by</dt>' + layout.author(author, tag='dd') + '\n'
            '<dt>Written</dt><dd data-part="written">' + layout.date(written) + '</dd>\n'
            '<dt>Added to praxlib</dt><dd data-part="entered">' + layout.date(line['entered']) + '</dd>\n'
            '</dl>\n'
            + ('<p class="small">' + layout.esc(note) + '</p>\n' if note else '')
            + _ai_note([author] + [v['author'] for v in line['versions']], line)
            + '</section>\n')


def _checked(line):
    return '<section>\n<h2>What has checked it</h2>\n' + layout.checked(line) + '</section>\n'


REPORT_WORDS = {'unclear': 'Reported as unclear', 'wrong': 'Reported as wrong'}
NO_REPORTS = 'No reports. Reporting is not open yet.'
REPORTS_NOT_OPEN = ('Reporting is not open yet. This shows how a report would look once it is. '
                    'The kinds of report are not decided yet.')


def _reports(line):
    out = ['<section>\n<h2>Reports</h2>\n<div data-part="reports">\n']
    if not line['reports']:
        out.append('<p data-part="none">' + layout.esc(NO_REPORTS) + '</p>\n')
    for r in line['reports']:
        out.append('<div class="item report"' + layout.attrs(data_part='report', data_kind=r['kind']) + '>\n'
                   '<span class="f">' + layout.esc(REPORT_WORDS.get(r['kind'], 'Reported')) + '</span>\n'
                   '<span class="small">' + layout.date(r['date']) + '.</span>\n'
                   '<span class="small muted">' + layout.esc('Reason: ' + r['reason'] if r.get('reason') else 'No reason was given.')
                   + '</span>\n</div>\n')
    if line['reports']:
        out.append('<p class="small">' + layout.esc(REPORTS_NOT_OPEN) + '</p>\n')
    out.append('</div>\n</section>\n')
    return ''.join(out)


def _versions(site, address, line, this_n=None):
    """Every version of the line, newest first, each a `version` part. `this_n`
    is the version whose own page this is, if it is one."""
    out = ['<section>\n<h2>Versions</h2>\n'
           '<p class="small muted">A line is never changed in place. When it is rewritten, the earlier wording is kept as a version.</p>\n']
    for v in reversed(site.versions(line['id'])):
        n = v['n']
        title = 'Version ' + str(n) + (', as it stands' if v['latest'] else '')
        out.append('<div class="item"' + layout.attrs(data_part='version', data_n=n) + '>\n'
                   '<span class="f">' + layout.esc(title) + '</span>\n')
        if not v['latest']:
            out.append('<p class="small">It read: ' + layout.esc(statement_words(site, v['as_it_stood'])) + '</p>\n')
            out.append(recorded_beside(site, v['as_it_stood']))
        out.append('<dl class="kv">\n'
                   '<dt>Written by</dt>' + layout.author(v['author'], tag='dd') + '\n'
                   '<dt>Date</dt><dd>' + layout.date(v['date']) + '</dd>\n')
        if v['reason']:
            out.append('<dt>Why it changed</dt><dd data-part="reason">' + layout.esc(v['reason']) + '</dd>\n')
        out.append('</dl>\n')
        if not v['reason']:
            out.append('<p class="small">This is the first version.</p>\n')
        for e in v['as_it_stood'].get('evidence') or []:
            out.append(layout.source(site, e['source'], e['where']))
        if n == this_n:
            out.append('<p class="small"><strong>You are reading this version.</strong></p>\n')
        else:
            href = addresses.link(address, addresses.version(line['id'], n))
            out.append('<a class="more" href="' + layout.esc(href) + '">See version ' + str(n) + ' on its own page</a>\n')
        out.append('</div>\n')
    out.append('</section>\n')
    return ''.join(out)


# -- the two kinds of page ---------------------------------------------------

def line_page(site, line):
    address = addresses.line(line['id'])
    w = {k: v for k, v in line.items()}
    body = (_head(site, address, w, kind_words(w))
            + _sources(site, address, w)
            + _who(line)
            + _checked(line)
            + _reports(line)
            + _versions(site, address, line))
    return address, layout.page(site, address, KIND, line['id'], statement_words(site, w), body)


def version_page(site, line, v):
    line_id, n = line['id'], v['n']
    address = addresses.version(line_id, n)
    w = v['as_it_stood']
    to_line = addresses.link(address, addresses.line(line_id))
    versions = site.versions(line_id)
    if v['latest']:
        top = ('<div class="note plain">\n<strong>This is the latest version of this line.</strong>\n'
               '<span>The line’s own page says the same, and also shows what has checked it and any reports.</span>\n'
               '<a class="more" href="' + layout.esc(to_line) + '">See the line as it stands</a>\n</div>\n')
    else:
        after = versions[n]
        top = ('<div class="note"' + layout.attrs(data_part='replaced') + '>\n'
               '<strong>This is an earlier version of this line. It has been replaced.</strong>\n'
               '<span>Version ' + str(after['n']) + ' replaced it on ' + layout.date(after['date']) + '.</span>\n'
               '<span>Why: ' + layout.esc(after['reason'] or 'no reason was recorded.') + '</span>\n'
               '<a class="more" href="' + layout.esc(to_line) + '">See the line as it stands</a>\n</div>\n')
    chip = 'Version ' + str(n) + ' of ' + str(len(versions)) + ': ' + kind_words(w)[0].lower() + kind_words(w)[1:]
    who = ('<section>\n<h2>Who wrote this version, and when</h2>\n<dl class="kv">\n'
           '<dt>Written by</dt>' + layout.author(v['author'], tag='dd') + '\n'
           '<dt>Date</dt><dd>' + layout.date(v['date']) + '</dd>\n'
           '</dl>\n'
           + _ai_note([v['author']] + [x['author'] for x in versions], {'checks': []})
           + '</section>\n')
    body = (top
            + _head(site, address, w, chip)
            + _sources(site, address, w)
            + who
            + _versions(site, address, line, this_n=n))
    title = 'Version ' + str(n) + ': ' + statement_words(site, w)
    return address, layout.page(site, address, VERSION_KIND, line_id, title, body)


def files(site):
    for line in site.lines.values():
        yield line_page(site, line)
        for v in site.versions(line['id']):
            yield version_page(site, line, v)
