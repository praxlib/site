"""One page for each problem, at /p/<id>/. Belongs to the builder of the problem page.

Section 3 of contracts/slice-1.md fixes its parts: `given` and `wanted`; a
`same-problem` part for each problem recorded as the same, on both pages; a
`method` part for each method with a used-in line for the problem, once and in
no ranked order, each with a `use` part for each of those lines; and a `link`
part for each line that links two of the methods listed. The look and the order
of things follow the problem page of drawings/slice-1-pages.html.
"""
from . import addresses, layout

KIND = 'problem'

# How a link between two methods reads: "<method> <words> <other>."
LINK_WORDS = {
    'broader': 'is one kind of',
    'built-on': 'is built on',
    'variant-of': 'follows the same steps, with one change, as',
    'agrees-with': 'gives the same result, under some conditions, as',
}


def files(site):
    for problem_id in site.problems:
        address = addresses.problem(problem_id)
        name = site.label(problem_id)
        yield address, layout.page(site, address, KIND, problem_id, name, body(site, address, problem_id))


def body(site, address, problem_id):
    p = site.problems[problem_id]
    same = site.problem_lines(problem_id, 'same-problem')
    listed = site.problem_methods(problem_id)
    uses = {m: [l for l in site.problem_lines(problem_id, 'used-in') if l['method'] == m] for m in listed}
    links = _links(site, listed)
    shown = same + [l for m in listed for l in uses[m]] + [k['line'] for k in links]
    # "Not checked yet" in place of the full sentence only where no line on the page has a check
    short = bool(shown) and not any(l['checks'] for l in shown)

    out = [layout.replaced_notice(site, address, problem_id), _top(site, p, shown)]
    out.append(_related(site, address, p, problem_id))
    out.append(_same(site, address, problem_id, same, short))
    out.append(_methods(site, address, problem_id, listed, uses, short))
    if len(listed) > 1:
        out.append(_link_section(site, address, links, short))
    out.append('<p class="small muted">A method missing from this list may still be used for this problem. '
               'An empty spot is not a finding. It may only mean that nobody has looked.</p>\n')
    return ''.join(out)


def _top(site, p, shown):
    out = ['<section style="gap:14px">\n',
           '<div style="display:flex;align-items:center;gap:10px" class="small muted">' + layout.tile(site, p['id'])
           + '<span>A problem whose aim is <strong style="color:var(--ink)">to ' + layout.esc(p['aim']) + '</strong></span></div>\n',
           layout.heading(p['prefLabel']),
           '<dl class="kv">\n',
           '<dt>Given</dt><dd data-part="given">' + layout.esc(p['given']) + '</dd>\n',
           '<dt>Wanted</dt><dd data-part="wanted">' + layout.esc(p['wanted']) + '</dd>\n',
           '</dl>\n']
    about = ('Each statement on this page is a line: one thing a source says, with its own source, '
             'who wrote it down and when. "See this line" opens it in full.')
    if shown and all(l['author']['kind'] == 'ai-run' for l in shown):
        about += ' Every line on this page was written by an AI tool, not by a person.'
        if not any(l['checks'] for l in shown):
            about += ' Nothing has checked any of them yet.'
    out.append('<p class="ai">' + layout.esc(about) + '</p>\n')
    out.append('</section>\n')
    return ''.join(out)


def _related(site, address, p, problem_id):
    """The broader problem, and the narrower ones, where any is recorded."""
    broader = p.get('broader')
    narrower = site.narrower_problems(problem_id)
    if not broader and not narrower:
        return ''
    out = ['<section>\n<h2>Broader and narrower problems</h2>\n']
    if broader:
        out.append('<p class="small muted">This problem is a narrower case of:</p>\n')
        out.append(_problem_row(site, address, broader))
    if narrower:
        out.append('<p class="small muted">Narrower cases of this problem:</p>\n')
        out.extend(_problem_row(site, address, n) for n in narrower)
    out.append('</section>\n')
    return ''.join(out)


def _problem_row(site, address, other):
    return ('<div class="row">' + layout.tile(site, other, big=True) + '<span class="t"><span class="n">'
            + layout.record_link(site, address, other) + '</span></span></div>\n')


def _same(site, address, problem_id, lines, short):
    out = ['<section>\n<h2>Recorded as the same problem</h2>\n']
    if not lines:
        out.append('<p class="small muted">No other problem is recorded as the same as this one.</p>\n')
    for l in lines:
        other = l['other'] if l['problem'] == problem_id else l['problem']
        out.append('<div class="item"' + layout.attrs(data_part='same-problem', data_line=l['id'], data_problem=other) + '>\n')
        out.append('<div class="row">' + layout.tile(site, other, big=True) + '<span class="t"><span class="n">'
                   + layout.record_link(site, address, other) + '</span>'
                   '<span class="s">Another problem, which a source says is this one</span></span></div>\n')
        out.extend(layout.source(site, e['source'], e['where']) for e in l['evidence'])
        out.append(layout.checked(l, short))
        out.append('<span class="small">' + layout.record_link(site, address, l['id']) + '</span>\n')
        out.append('</div>\n')
    out.append('</section>\n')
    return ''.join(out)


def _methods(site, address, problem_id, listed, uses, short):
    out = ['<section>\n<h2>Methods recorded for it</h2>\n']
    if not listed:
        out.append('<p class="small muted">No method is recorded for this problem yet.</p>\n')
        out.append('</section>\n')
        return ''.join(out)
    if len(listed) == 1:
        out.append('<p class="small muted">One method is recorded.</p>\n')
    else:
        out.append('<p class="small muted">All ' + str(len(listed)) + ', in alphabetical order. The order does not rank them.</p>\n')
    out.append('<div style="display:flex;flex-direction:column;gap:14px">\n')
    for m in listed:
        out.append(_method(site, address, problem_id, m, uses[m], short))
    out.append('</div>\n</section>\n')
    return ''.join(out)


def _method(site, address, problem_id, method_id, lines, short):
    m = site.methods[method_id]
    about = m.get('definition') or ''
    if m.get('level') == 'family':
        about = 'A family of methods: a name for several related ways of doing this. ' + about
    out = ['<div class="item"' + layout.attrs(data_part='method', data_method=method_id) + '>\n',
           '<div class="row">' + layout.tile(site, method_id, under_problem=problem_id)
           + '<span class="t"><span class="n">' + layout.record_link(site, address, method_id) + '</span>'
           + ('<span class="s">' + layout.esc(about.strip()) + '</span>' if about.strip() else '') + '</span></div>\n',
           '<div class="nest">\n']
    for l in lines:
        out.append(_use(site, address, method_id, l, short))
    out.append('</div>\n</div>\n')
    return ''.join(out)


def _field_names(site, method_id, field_id):
    """The names that one field gives a method, from its name and same-as lines."""
    names = []
    for claim in ('name', 'same-as'):
        for l in site.method_lines(method_id, claim):
            name = site.line_name(l)
            if l.get('field') == field_id and name and name not in names:
                names.append(name)
    return names


def _use(site, address, method_id, line, short):
    field = line['field']
    names = _field_names(site, method_id, field)
    out = ['<div' + layout.attrs(data_part='use', data_line=line['id'], data_field=field) + '>',
           '<strong>' + layout.esc(site.label(field)) + '</strong>']
    if names:
        out.append(' calls it ' + ' and '.join('“' + layout.esc(n) + '”' for n in names) + '. ')
    else:
        out.append('. No line records the name this field gives it, so it is shown under the one name praxlib gives it across all fields. ')
    out.append(layout.record_link(site, address, line['id']) + '\n')
    dates = layout.dates(site, line)
    if dates:
        out.append('<div>' + dates + '</div>\n')
    out.append(layout.checked(line, short))
    out.append('</div>\n')
    return ''.join(out)


def _links(site, listed):
    """Each line that links two of the listed methods, once, in order of claim then line id."""
    found = {}
    for m in listed:
        for k in site.method_links(m):
            if k['this_is_method'] and k['other'] in listed:
                found[k['line']['id']] = k
    return sorted(found.values(), key=lambda k: (k['kind'], k['line']['id']))


def _link_section(site, address, links, short):
    out = ['<section>\n<h2>How these methods are linked</h2>\n']
    if not links:
        out.append('<p class="small muted">No line links any two of the methods listed here.</p>\n')
    else:
        out.append('<div style="display:flex;flex-direction:column">\n')
        for k in links:
            l = k['line']
            out.append('<div class="item"' + layout.attrs(data_part='link', data_line=l['id'], data_kind=k['kind'],
                                                           data_method=l['method'], data_other=k['other']) + '>\n')
            out.append('<span><strong>' + layout.esc(site.label(l['method'])) + '</strong> '
                       + layout.esc(LINK_WORDS[k['kind']]) + ' <strong>' + layout.esc(site.label(k['other']))
                       + '</strong>.</span>\n')
            out.extend(layout.source(site, e['source'], e['where']) for e in l.get('evidence') or [])
            out.append(layout.checked(l, short))
            out.append('<span class="small">' + layout.record_link(site, address, l['id']) + '</span>\n')
            out.append('</div>\n')
        out.append('</div>\n')
    out.append('</section>\n')
    return ''.join(out)
