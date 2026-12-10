"""The one page shell, and the small pieces more than one kind of page writes.

Every page is made by `page()`. Every source, author, date and "what has
checked it" on any page is made by the function here, so that no two pages show
them differently. Each follows section 3 of contracts/slice-1.md, and its
"Words on pages".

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

def source(site, source_id, where):
    """A `source` part: a link to the source, at its record's `link` letter for
    letter, and the place in it. Shown by its authors, year and title only."""
    s = site.source(source_id)
    name = s['authors'] + ' (' + str(s['year']) + '). ' + s['title']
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
    """One `check` part: what kind of check, who made it, when, and its note."""
    out = ['<div class="item check"' + attrs(data_part='check', data_kind=c['kind']) + '>',
           '<span class="f">' + esc(CHECK_WORDS[c['kind']]) + '</span>']
    if c.get('by'):
        out.append(author(c['by'], class_='small'))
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
