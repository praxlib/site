"""The one page shell, and the small pieces more than one kind of page writes.

Every page is made by `page()`. Every source, author, date, "what has checked
it", dates part, tile, link to a record's page, notice of a merged record and
refusal on any page is made by the function here, so that no two pages show
them differently. Each follows section 3 of contracts/slice-1.md, its "Words
on pages", and the drawings.

A piece here is shared by every builder. Change one only by agreement with the
others, and never copy one into a page module to change it there.
"""
import html

from . import addresses

MADE_UP_MARK = 'Made-up test records'
SITE_NAME = 'praxlib'

# The menu, in order: (address, words)
MENU = (
    (addresses.SEARCH, 'Search'),
    (addresses.NOT, 'What it does not do'),
    (addresses.RULES, 'Rules'),
)

MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December')

NOTHING_CHECKED = 'Nothing has checked this line yet.'
NOT_CHECKED_SHORT = 'Not checked yet'

# The words for each kind of check, before who did it and when
CHECK_WORDS = {
    'ai-runs-agree': 'Checked by AI runs that agree',
    'source-words-found': "The source's words were found at the place given",
    'person-in-field': 'Checked by a person in the field',
    'kept-after-challenge': 'Kept after a challenge',
}


def esc(text):
    """Text made safe to put in a page, between tags or in an attribute."""
    return html.escape('' if text is None else str(text), quote=True)


def attrs(**values):
    """Attributes for a tag. A name's _ becomes -, so data_part= gives data-part=,
    and a closing _ is dropped, so class_= gives class=. A value of None leaves
    the attribute out."""
    return ''.join(' ' + k.rstrip('_').replace('_', '-') + '="' + esc(v) + '"' for k, v in values.items() if v is not None)


# -- the shell ---------------------------------------------------------------

def page(site, address, kind, record_id, title, body):
    """A whole page.

    `kind` is its data-page, `record_id` its data-id ('' for a page that stands
    for no record), `title` the words in the browser's tab, and `body` what
    goes inside <main>, already made safe."""
    style = addresses.link(address, addresses.STYLESHEET)
    mark = ('<p class="madeup-mark" role="note">' + MADE_UP_MARK + '</p>\n') if site.made_up else ''
    return (
        '<!DOCTYPE html>\n'
        '<html lang="en-GB">\n'
        '<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>' + esc(title) + (' | ' + SITE_NAME if title != SITE_NAME else '') + '</title>\n'
        '<link rel="stylesheet" href="' + esc(style) + '">\n'
        '</head>\n'
        '<body>\n'
        + mark
        + menu(address)
        + '<main' + attrs(data_page=kind, data_id=record_id) + '>\n'
        + body
        + '</main>\n'
        '</body>\n'
        '</html>\n'
    )


def menu(address):
    """The top of every page: the name, which leads home, and the menu."""
    links = []
    for to, words in MENU:
        on = to == address
        links.append('<a' + attrs(href=addresses.link(address, to), class_='on' if on else None,
                                  aria_current='page' if on else None) + '>' + esc(words) + '</a>')
    return (
        '<header class="top">\n'
        '<a class="brand" href="' + esc(addresses.link(address, addresses.HOME)) + '">'
        '<span class="logo" aria-hidden="true"><span class="l1"></span><span class="l2"></span>'
        '<span class="l3"></span><span class="l4"></span></span>' + SITE_NAME + '</a>\n'
        '<nav class="main" aria-label="Main">' + ''.join(links) + '</nav>\n'
        '</header>\n'
    )


def heading(text):
    """The page's heading."""
    return '<h1>' + esc(text) + '</h1>\n'


# -- pieces more than one page writes ---------------------------------------

def source_title(site, source_id):
    """How a source is named on a page: its authors, year and title, as
    "Authors (year). Title"."""
    s = site.source(source_id)
    return s['authors'] + ' (' + str(s['year']) + '). ' + s['title']


def source(site, source_id, where):
    """A `source` part: a link to the source, at its record's `link` letter for
    letter, and the place in it. Shown by its authors, year and title only."""
    s = site.source(source_id)
    name = source_title(site, source_id)
    return ('<div class="src"' + attrs(data_part='source', data_source=source_id) + '>'
            '<a href="' + esc(s['link']) + '">' + esc(name) + '</a>'
            '<span class="w">' + esc(where) + '</span></div>\n')


def author_words(author):
    """The words for who or what wrote a line, a version or a check."""
    def given(value):
        return value if value else 'not recorded'
    kind = author['kind']
    if kind == 'ai-run':
        note = (', ' + author['note']) if author.get('note') else ''
        model = ('Model: ' + author['model'] + '.') if author.get('model') else 'Model not recorded.'
        return 'AI run: ' + given(author.get('tool')) + note + '. ' + model
    if kind == 'person-in-field':
        return 'A person in the field: ' + given(author.get('name')) + '.'
    if kind == 'person-with-ai':
        return 'A person with AI: ' + given(author.get('name')) + ', using ' + given(author.get('tool')) + '.'
    raise ValueError('No words for an author of kind ' + repr(kind))


def author(author, tag='span', **more):
    """An `author` part, with its kind and its words."""
    return '<' + tag + attrs(data_part='author', data_kind=author['kind'], **more) + '>' + esc(author_words(author)) + '</' + tag + '>'


def date_words(iso):
    """A date such as 2026-12-09 in words: 9 December 2026."""
    y, m, d = iso.split('-')
    return str(int(d)) + ' ' + MONTHS[int(m) - 1] + ' ' + y


def date(iso):
    """A date in a <time>, whose datetime is the date as the record holds it."""
    return '<time datetime="' + esc(iso) + '">' + esc(date_words(iso)) + '</time>'


def check(c):
    """One `check` part: what kind of check, who made it, when, and its note.

    Who made the check is in words only, not an `author` part: on a line page
    the line's own `author` part must be the only one outside its versions."""
    out = ['<div class="item check"' + attrs(data_part='check', data_kind=c['kind']) + '>',
           '<span class="f">' + esc(CHECK_WORDS[c['kind']]) + '</span>']
    if c.get('by'):
        out.append('<span class="small">' + esc(author_words(c['by'])) + '</span>')
    out.append('<span class="small">' + date(c['date']) + '.</span>')
    if c.get('note'):
        out.append('<span class="small muted">Note: ' + esc(c['note']) + '</span>')
    out.append('</div>')
    return '\n'.join(out) + '\n'


def checked(line, short=False):
    """A `checked` part: a `check` for each check of the line, or a mark and the
    words for a line nothing has checked, in a `none` part.

    `short` gives "Not checked yet" in place of the full sentence. Use it only
    where a page lists lines and none of them has a check. A line's own page
    always keeps the full sentence."""
    if line['checks']:
        return '<div class="checked" data-part="checked">\n' + ''.join(check(c) for c in line['checks']) + '</div>\n'
    words = NOT_CHECKED_SHORT if short else NOTHING_CHECKED
    return ('<div class="state" data-part="checked"><span class="mark" aria-hidden="true"></span>'
            '<span data-part="none">' + esc(words) + '</span></div>\n')


def dates(site, wording):
    """A `dates` part: the earliest and latest year of the sources of a line,
    or of one version's `as_it_stood`, earliest first, and one year when both
    are the same. Years are plain years, not in a <time>. Empty when the line
    has no source."""
    years = site.years(wording)
    if years is None:
        return ''
    count = len({e['source'] for e in wording.get('evidence') or []})
    first, last = years
    if first == last:
        words = ('Source from ' if count == 1 else 'Sources from ') + str(first)
    else:
        words = 'Sources from ' + str(first) + ' to ' + str(last)
    return '<span class="small muted" data-part="dates">' + esc(words) + '</span>\n'


# What a source says of how well a method worked, after "says it" or alone:
# (with one source or several that agree, said of one source among several)
OUTCOME_SAYS = {
    'works': 'says it works',
    'works-within-limits': 'says it works within limits',
    'falls-short': 'says it falls short',
    'not-stated': 'does not say how well it works',
}


def outcome_words(site, line):
    """The plain sentence for a use's outcome, always as what a source says,
    never as praxlib's own claim. `line` is a line or a version's `as_it_stood`.

    Sources are counted, not entries. One source, saying one thing: "The
    source says it works." Several that all say the same: "Each source says
    it works." Otherwise each is named, "the source by Authors (year)" when
    there are several, with the place in it when one source is given at two
    places. A source given twice at one place is spoken of once, and no
    recorded outcome is dropped: a stated outcome stands over `not-stated` or
    a missing one there, and two stated outcomes that differ are both said."""
    places = {}     # (source, where) -> the outcomes recorded there, in order
    for e in line.get('evidence') or []:
        found = places.setdefault((e['source'], e['where']), [])
        if e.get('outcome') not in found:
            found.append(e.get('outcome'))
    said = []       # ((source, where), the outcomes that stand there)
    for key, found in places.items():
        stated = [o for o in found if o not in (None, 'not-stated')]
        said.append((key, stated or [o for o in found if o == 'not-stated']))
    if not any(o for _, o in said):
        return 'The line records no outcome.'
    sources = list(dict.fromkeys(s for (s, _), _ in said))
    alike = len({tuple(o) for _, o in said}) == 1 and len(said[0][1]) == 1
    if alike:
        o = said[0][1][0]
        if len(sources) == 1:
            return 'The source ' + OUTCOME_SAYS[o] + '.'
        if o == 'not-stated':
            return 'None of the sources says how well it works.'
        return 'Each source ' + OUTCOME_SAYS[o] + '.'
    twice = {s for s in sources if sum(1 for (t, _), _ in said if t == s) > 1}
    parts = []
    for (source_id, where), outcomes in said:
        s = site.source(source_id)
        who = ('the source' if len(sources) == 1 else 'the source by ' + s['authors'] + ' (' + str(s['year']) + ')')
        who += (', at ' + where + ',') if source_id in twice else ''
        if outcomes:
            parts.append(who + ' ' + ', and also '.join(OUTCOME_SAYS[o] for o in outcomes))
        else:
            parts.append('the line records no outcome for ' + who.replace(', at', ' at').rstrip(','))
    text = '; '.join(parts) + '.'
    return text[0].upper() + text[1:]


# The colour of each aim a problem may have. The one place a colour of an aim
# is written: the stylesheet's aim colours are made from it (`aim_css()`), and
# `tile()` uses them. Settled by the owner on 10 December 2026, from the
# earlier screens.
AIM_COLOURS = {
    'calculate': '#FFD23F',
    'estimate': '#FFA3A0',
    'check': '#9BDD8C',
    'choose': '#8AD3F0',
    'make': '#FFB36B',
    'measure': '#7EDDC6',
    'describe': '#F5A9E1',
    'imitate': '#C8B8F5',
    'gather': '#D8D2C2',
}


def aim_css():
    """The stylesheet's rules for the aims: a --aim-<aim> colour for each, and
    an aim-<aim> class that paints a tile with it."""
    names = ' '.join('--aim-' + aim + ':' + colour + ';' for aim, colour in AIM_COLOURS.items())
    classes = '\n'.join('.aim-' + aim + '{background:var(--aim-' + aim + ')}' for aim in AIM_COLOURS)
    return ':root{' + names + '}\n' + classes


def _aim_class(aim):
    if aim not in AIM_COLOURS:
        raise ValueError('No colour for the aim ' + repr(aim) + '. Add it to layout.AIM_COLOURS')
    return 'aim-' + aim


def tile(site, record_id, under_problem=None, big=False):
    """The tile of a method or a problem, as "Words on pages" gives it.

    A problem's tile takes the colour of its own aim. A method's tile is
    coloured only where the method is listed under a problem: pass that
    problem as `under_problem`, and it takes that problem's aim. Anywhere
    else (its own page, search results, lists of links) leave it out, and the
    tile has no colour. A tile is a picture only, hidden from screen readers;
    the name beside it says what it stands for."""
    if record_id.startswith('p-'):
        aim = _aim_class(site.problems[record_id]['aim'])
        return '<span' + attrs(class_='sw' + (' big' if big else '') + ' ' + aim, aria_hidden='true') + '></span>'
    m = site.methods[record_id]
    cls = 'tile' + (' big' if big else '')
    if under_problem:
        cls += ' aim ' + _aim_class(site.problems[under_problem]['aim'])
    return '<span' + attrs(class_=cls, aria_hidden='true') + '>' + esc(m['symbol']) + '</span>'


def record_link(site, from_address, record_id, words=None, class_=None):
    """A link from the page at `from_address` to the page of a method, a
    problem or a line. Its words are the record's shared name unless given (a
    line has none, so give words for one, or it reads "See this line").

    Where the contract says a part holds a link to its record's page, put this
    first in the part, before any other link, or make the part this link."""
    if words is None:
        words = 'See this line' if record_id.startswith('l-') else site.label(record_id)
    href = addresses.link(from_address, addresses.record(record_id))
    return '<a' + attrs(class_=class_, href=href) + '>' + esc(words) + '</a>'


KIND_WORDS = {'m': 'method', 'p': 'problem'}


def replaced_notice(site, from_address, record_id):
    """For a method or a problem with `replaced_by` set: a notice that says so
    and links to the record it was merged into. Empty for any other."""
    r = site.record(record_id)
    if not r.get('replaced_by'):
        return ''
    kind = KIND_WORDS[record_id[0]]
    return ('<div class="note" role="note"><strong>This ' + kind + ' has been merged into another.</strong>'
            '<span>praxlib now records it as ' + record_link(site, from_address, r['replaced_by']) + '.</span></div>\n')


# -- refusals: the builder of What it refuses owns these ---------------------

# The two refusals of a method page, in the words the owner saw in the drawings
# (contract, section 3, method page). (data-refusal, the words in bold, the words after)
METHOD_REFUSALS = (
    ('explains', 'praxlib does not explain how a method works.', 'It links to places that do.'),
    ('judges', 'praxlib does not say whether a method will work for your problem.', ''),
)
NOT_LINK_WORDS = 'What praxlib does not do'


def method_refusals(from_address):
    """The two refusals of a method page, with a link to /not/ beside them. The
    method page calls this and writes none of these words itself."""
    out = ['<div class="note plain">']
    for kind, bold, after in METHOD_REFUSALS:
        out.append('<span class="small"' + attrs(data_part='refusal', data_refusal=kind) + '><strong>' + esc(bold) + '</strong>'
                   + (' ' + esc(after) if after else '') + '</span>')
    out.append('<a class="more" href="' + esc(addresses.link(from_address, addresses.NOT)) + '">' + esc(NOT_LINK_WORDS) + '</a>')
    out.append('</div>')
    return '\n'.join(out) + '\n'


# The refusals of /not/, mirroring the table in section 3 of the contract, in
# its order: (data-refusal, the words after "praxlib does not", the run of
# those words that is the link, where the link goes). Each reads "praxlib does
# not", its words, then a full stop, with nothing added.
#
# Where each link goes is chosen so that a reader who follows it lands on what
# praxlib gives in place of what it refuses (`not_target()`):
#   explains: the page of a method with an outside explanation, which shows it
#             as a link;
#   judges, rates: the page of a method with a recorded use, which shows each
#             use with what its source says came of it, its limits, its sources
#             and what has checked it, in place of a verdict or a rating;
#   ranks:    the rule that where sources disagree both are shown and praxlib
#             picks neither;
#   sells:    the page of a problem with two or more recorded methods, which
#             lists every one of them in no ranked order;
#   covers:   search, to see what is recorded.
# The example is the first record by id that has what the link promises, so
# that the choice ranks nothing and cannot be won by adding records. A method
# or problem that has been merged into another is never the example. With no
# record to show, or no site given, a link goes to search.
NOT_REFUSALS = (
    ('explains', 'write explanations of methods. It links to them, and takes a link in place of one',
     'It links to them', 'method-explained'),
    ('judges', 'say whether a method suits a case, or whether a candidate is worth pursuing. It shows recorded uses, reasons and checks',
     'It shows recorded uses, reasons and checks', 'method-used'),
    ('ranks', 'rank names, versions or fields', 'rank names, versions or fields', 'rule-same-method'),
    ('rates', 'rate a method as good or bad', 'rate a method as good or bad', 'method-used'),
    ('sells', 'sell placement', 'sell placement', 'problem-methods'),
    ('covers', 'show all new work in a field, only what is recorded here', 'only what is recorded here', 'search'),
)


def _not_kind(kind):
    for row in NOT_REFUSALS:
        if row[0] == kind:
            return row
    raise ValueError('There is no refusal ' + repr(kind))


def not_example(site, kind):
    """The method or problem whose page the link of one refusal on /not/ leads
    to as an example: the first by id, not merged into another, that has what
    the link promises. None when the link goes to no record's page, no record
    will do or no site is given."""
    target = _not_kind(kind)[3]
    if site is None:
        return None
    replaced = site.replaced()
    if target == 'method-explained':
        fits = (m for m in site.methods if site.method_lines(m, 'explained-in'))
    elif target == 'method-used':
        fits = (m for m in site.methods if site.method_lines(m, 'used-in'))
    elif target == 'problem-methods':
        fits = (p for p in site.problems if len(site.problem_methods(p)) >= 2)
    else:
        return None
    return next((r for r in sorted(fits) if r not in replaced), None)


def not_target(site, kind):
    """The address the link of one refusal on /not/ goes to."""
    if _not_kind(kind)[3] == 'rule-same-method':
        return addresses.RULES + '#same-method'
    example = not_example(site, kind)
    return addresses.record(example) if example else addresses.SEARCH


def refusal_sentence(kind):
    """The fixed words of one refusal on /not/."""
    for k, words, _, _ in NOT_REFUSALS:
        if k == kind:
            return 'praxlib does not ' + words + '.'
    raise ValueError('There is no refusal ' + repr(kind))


def not_refusal(from_address, kind, site=None):
    """One `refusal` part of /not/: its sentence, with one link made of some of its words."""
    link_words = _not_kind(kind)[2]
    sentence = refusal_sentence(kind)
    at = sentence.index(link_words)
    path, hash_, fragment = not_target(site, kind).partition('#')
    href = addresses.link(from_address, path) + hash_ + fragment
    return ('<p' + attrs(data_part='refusal', data_refusal=kind) + '>' + esc(sentence[:at])
            + '<a href="' + esc(href) + '">' + esc(link_words) + '</a>'
            + esc(sentence[at + len(link_words):]) + '</p>\n')


def not_refusals(from_address, site=None):
    """Every refusal part of /not/, in the contract's order."""
    return ''.join(not_refusal(from_address, k, site) for k, _, _, _ in NOT_REFUSALS)
