"""One page for each method, at /m/<id>/. Belongs to the builder of the method page.

The page follows section 3 of contracts/slice-1.md (method page) and the
drawing of it in drawings/slice-1-pages.html, in this order: the heading, a
note on what a line is, the method's names with the same-method rule, where it
is used, how it is linked to other methods (from both sides), outside
explanations, and the two refusals from `layout.method_refusals()`.

Every line about the method is shown in full on the page, with a link to each
of its sources. Nothing is folded away.
"""
from . import addresses, layout, rules

KIND = 'method'

# The words for each outcome a source records for a use
OUTCOME_WORDS = {
    'works': 'works',
    'works-within-limits': 'works within limits',
    'falls-short': 'falls short',
    'not-stated': 'the source does not say how well it works',
}

# The same, said of one source among several
OUTCOME_SAYS = {
    'works': 'says it works',
    'works-within-limits': 'says it works within limits',
    'falls-short': 'says it falls short',
    'not-stated': 'does not say how well it works',
}

ORDINALS = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth')

# The heading over each group of links: (kind, this method is the line's `method`)
LINK_HEADINGS = (
    (('broader', True), 'A special case of'),
    (('broader', False), 'Special cases of it'),
    (('built-on', True), 'Built on'),
    (('built-on', False), 'Built on it'),
    (('variant-of', True), 'The same steps with one change'),
    (('variant-of', False), 'The same steps with one change'),
    (('agrees-with', True), 'Gives the same result'),
    (('agrees-with', False), 'Gives the same result'),
)

DONE_THIS_WAY = {
    'yes': 'yes',
    'no': 'no',
    'none-found': 'looked for, and none found',
    'not-looked': 'not looked for yet',
}


def files(site):
    for method_id in site.methods:
        address = addresses.method(method_id)
        name = site.label(method_id)
        yield address, layout.page(site, address, KIND, method_id, name, body(site, address, method_id))


def body(site, address, method_id):
    names = site.method_lines(method_id, 'name') + site.method_lines(method_id, 'same-as')
    names.sort(key=lambda l: l['id'])
    uses = sorted(site.method_lines(method_id, 'used-in'),
                  key=lambda l: (_field_words(site, l.get('field')).casefold(), site.label(l['problem']).casefold(), l['id']))
    links = site.method_links(method_id)
    explained = site.method_lines(method_id, 'explained-in')
    shown = names + uses + [k['line'] for k in links] + explained
    # "Not checked yet" only where no line on the page has a check (contract, "Words on pages")
    short = not any(l['checks'] for l in shown)
    return (layout.replaced_notice(site, address, method_id)
            + _top(site, method_id, uses)
            + _names(site, address, method_id, names, short)
            + _uses(site, address, uses, short)
            + _links(site, address, method_id, links, short)
            + _explained(site, address, explained, short))


# -- the parts ------------------------------------------------------------------

def _top(site, method_id, uses):
    fields = {l.get('field') for l in uses if l.get('field')}
    if not uses:
        summary = 'No use of it is recorded yet.'
    else:
        summary = 'Recorded as used in ' + _count(len(fields), 'field') + '.'
    return ('<section style="gap:14px">\n'
            '<div style="display:flex;align-items:center;gap:16px">\n'
            + layout.tile(site, method_id, big=True) + '\n'
            '<div style="display:flex;flex-direction:column;gap:6px">\n'
            + layout.heading(site.label(method_id))
            + '<span class="small muted">' + layout.esc(summary) + '</span>\n'
            '</div>\n</div>\n'
            '<p class="ai">Each statement on this page is a line: one statement about the method, with the source '
            'it rests on, who wrote it and when. Each line links to its own page, which keeps its earlier wordings.</p>\n'
            '</section>\n')


def _names(site, address, method_id, names, short):
    out = ['<section>\n<h2>Its names</h2>\n',
           '<p class="small muted">praxlib lists each method under one name of its own, here “'
           + layout.esc(site.label(method_id)) + '”. Fields may call it something else. '
           'The names each field uses are below.</p>\n',
           '<a class="more"' + layout.attrs(href=addresses.link(address, rules.rule_address('same-method')),
                                            data_part='rule', data_rule='same-method')
           + '>When two names count as one method</a>\n']
    if not names:
        out.append('<p class="small">No other name of this method is recorded yet.</p>\n')
    out.append('<div style="display:flex;flex-direction:column">\n')
    for l in names:
        out.append('<div class="item"' + layout.attrs(data_part='name', data_line=l['id'], data_field=l.get('field') or '') + '>\n'
                   '<span class="f">' + layout.esc(site.line_name(l)) + '</span>\n'
                   '<span class="chip">' + layout.esc(_field_words(site, l.get('field'))) + '</span>\n'
                   + _sources(site, l)
                   + '<dl class="kv small">\n'
                   '<dt>Written by</dt>' + layout.author(l['author'], tag='dd') + '\n'
                   '<dt>Written</dt><dd data-part="written">' + layout.date(l['written']) + '</dd>\n'
                   '</dl>\n'
                   + layout.checked(l, short)
                   + _see_line(site, address, l)
                   + '</div>\n')
    out.append('</div>\n</section>\n')
    return ''.join(out)


def _uses(site, address, uses, short):
    out = ['<section>\n<h2>Where it is used</h2>\n']
    if not uses:
        out.append('<p class="small">No use of this method is recorded yet.</p>\n')
    out.append('<div style="display:flex;flex-direction:column">\n')
    for l in uses:
        out.append('<div class="item"' + layout.attrs(data_part='use', data_line=l['id'], data_field=l.get('field') or '',
                                                      data_problem=l['problem']) + '>\n'
                   '<span class="f">' + layout.esc(_field_words(site, l.get('field'))) + '</span>\n'
                   '<span>For the problem: ' + layout.record_link(site, address, l['problem']) + '</span>\n'
                   + _outcome(site, l)
                   + _limits(l)
                   + _sources(site, l)
                   + layout.dates(site, l)
                   + layout.checked(l, short)
                   + _see_line(site, address, l)
                   + '</div>\n')
    out.append('</div>\n</section>\n')
    return ''.join(out)


def _outcome(site, line):
    evidence = line.get('evidence') or []
    said = [e.get('outcome') for e in evidence]
    if not any(said):
        words = 'the line records none.'
    elif len(set(said)) == 1 and said[0] == 'not-stated' and len(said) > 1:
        words = 'the sources do not say how well it works.'
    elif len(set(said)) == 1:
        words = OUTCOME_WORDS[said[0]] + '.'
    else:
        parts = []
        for n, o in enumerate(said):
            which = 'the ' + (ORDINALS[n] if n < len(ORDINALS) else 'next') + ' source '
            parts.append(which + (OUTCOME_SAYS[o] if o else 'is recorded with no outcome'))
        words = '; '.join(parts) + '.'
    return '<span class="small" data-part="outcome"><strong>Outcome:</strong> ' + layout.esc(words) + '</span>\n'


def _limits(line):
    found = [e['limits_plain'] for e in line.get('evidence') or [] if e.get('limits_plain')]
    if line.get('conditions_plain'):
        found.append(line['conditions_plain'])
    return ''.join('<span class="small" data-part="limit"><strong>Limit:</strong> ' + layout.esc(words) + '</span>\n'
                   for words in found)


def _links(site, address, method_id, links, short):
    out = ['<section>\n<h2>How it is linked to other methods</h2>\n']
    if not links:
        out.append('<p class="small">No link to another method is recorded yet.</p>\n')
    for key, heading in LINK_HEADINGS:
        group = [k for k in links if (k['kind'], k['this_is_method']) == key]
        if not group:
            continue
        out.append('<h3>' + layout.esc(heading) + '</h3>\n<div class="nest">\n')
        for k in group:
            l = k['line']
            out.append('<div class="item"' + layout.attrs(data_part='link', data_line=l['id'], data_kind=k['kind'],
                                                          data_method=k['other']) + '>\n'
                       '<div class="row">' + layout.tile(site, k['other'])
                       + '<span class="t"><span class="n">' + layout.record_link(site, address, k['other']) + '</span>'
                       + '<span class="s">' + layout.esc(_link_words(site, k)) + '</span></span></div>\n'
                       + _sources(site, l)
                       + layout.checked(l, short)
                       + _see_line(site, address, l)
                       + '</div>\n')
        out.append('</div>\n')
    if links:
        out.append('<p class="small muted">Each link is a line of its own, with its own source.</p>\n')
    out.append('</section>\n')
    return ''.join(out)


def _link_words(site, k):
    l = k['line']
    kind = k['kind']
    said = []
    if kind == 'built-on' and l.get('adds'):
        said.append('What ' + site.label(l['method']) + ' adds: ' + _sentence(l['adds']))
    if kind == 'variant-of' and l.get('changed'):
        said.append('What changes: ' + _sentence(l['changed']))
    if kind in ('broader', 'agrees-with') and l.get('holds'):
        if l['holds'] == 'always':
            said.append('This holds in every case.')
        elif l.get('conditions_plain'):
            said.append('This holds only under a condition: ' + _sentence(l['conditions_plain']))
        else:
            said.append('This holds only under conditions the line does not record.')
    if kind == 'broader' and l.get('done_this_way') in DONE_THIS_WAY:
        said.append('Whether anyone is recorded working out ' + site.label(l['method']) + ' as a case of '
                    + site.label(l['broader']) + ': ' + DONE_THIS_WAY[l['done_this_way']] + '.')
    return ' '.join(said) or 'The line records nothing more about this link.'


def _explained(site, address, explained, short):
    out = ['<section>\n<h2>Explained elsewhere</h2>\n']
    for l in explained:
        s = site.source(l['source'])
        title = s['authors'] + ' (' + str(s['year']) + '). ' + s['title']
        if l.get('name') and l.get('field'):
            calls = 'Calls it “' + l['name'] + '”, the name used in ' + site.label(l['field']) + '.'
        elif l.get('name'):
            calls = 'Calls it “' + l['name'] + '”. This line records no field for that name.'
        else:
            calls = 'This line records no name for the method, and no field for a name.'
        others = [e for e in l.get('evidence') or [] if e['source'] != l['source']]
        out.append('<div class="item"' + layout.attrs(data_part='explanation', data_line=l['id'],
                                                      data_name=l.get('name') or '', data_field=l.get('field') or '') + '>\n'
                   '<div class="row"><span class="t"><a class="n"' + layout.attrs(href=s['link']) + '>' + layout.esc(title) + '</a>'
                   '<span class="s">' + layout.esc(calls) + '</span></span></div>\n'
                   + ''.join(layout.source(site, e['source'], e['where']) for e in others)
                   + layout.checked(l, short)
                   + _see_line(site, address, l)
                   + '</div>\n')
    if not explained:
        out.append('<div class="note" data-part="no-explanation">\n'
                   '<strong>No outside explanation is linked yet.</strong>\n'
                   '<span class="small">Nobody has recorded a guide or textbook that explains this method.</span>\n'
                   '</div>\n')
    out.append(layout.method_refusals(address))
    out.append('</section>\n')
    return ''.join(out)


# -- small pieces ---------------------------------------------------------------

def _sources(site, line):
    return ''.join(layout.source(site, e['source'], e['where']) for e in line.get('evidence') or [])


def _see_line(site, address, line):
    return layout.record_link(site, address, line['id'], class_='more') + '\n'


def _field_words(site, field_id):
    return site.label(field_id) if field_id else 'No field recorded'


def _count(n, word):
    return ('one ' + word) if n == 1 else (str(n) + ' ' + word + 's')


def _sentence(words):
    words = words.strip()
    return words if words.endswith(('.', '!', '?')) else words + '.'
