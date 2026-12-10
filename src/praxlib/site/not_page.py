"""What praxlib does not do, at /not/. Belongs to the builder of What it refuses.

Each refusal is a `refusal` part from `layout.not_refusal()`, whose words the
contract fixes. Everything else this page says sits outside those parts: a
plain note under each, for a reader who knows none of the catalogue's terms.
(The module is not called `not`, which Python keeps for itself.)
"""
from . import addresses, layout

KIND = 'not'
TITLE = 'What praxlib does not do'

LEAD = ('praxlib records which methods are used in which fields, and for which problems, '
        'each with the source that says so. Below is what it does not do. '
        'Each link shows where to look instead. Where a link leads to the page of one method or problem, '
        'that page is only an example: it is the first in the records that shows the point, and it was not '
        'chosen for being better than any other.')

CHECKED = ('what has checked each of those statements since it was written, if anything has, '
           'and what kind of check it was, such as AI runs that agree with it')

# Under each refusal, outside its part: (what is always said, what is said when
# the link leads to an example record, what is said when it leads to search).
# `{example}` stands for the example's name.
NOTES = {
    'explains': (
        "How a method works is explained in other places, such as papers and guides, and a method's page "
        'links to any that are recorded. If one of those links stops working, praxlib will not write an explanation of its '
        'own in its place: the fix is a link to another explanation.',
        'The link above leads to the page of {example}, which has such a link.',
        'Search for a method to reach its page.',
    ),
    'judges': (
        'A list of past uses cannot say whether a method will work in your own case. What praxlib records '
        'is where each method has been used, on which problem and in which field, what the source says came '
        'of it, and ' + CHECKED + '. A candidate is a method used for a problem in one field and not yet '
        'recorded in another field that has the same problem. praxlib does not list candidates yet.',
        'The link above leads to the page of {example}, to show what such a page holds.',
        'Search for a method or a problem to reach its page.',
    ),
    'ranks': (
        'Different fields often give one method different names. praxlib records the name each field uses, '
        'with its source, and calls none of them the right one. When a recorded statement is reworded, its '
        'earlier wordings are kept, with the date and the reason for each change. The link above leads to '
        'the written rule on when two names count as one method.',
        '', '',
    ),
    'rates': (
        "A method's page is not a rating. It shows what the sources say came of each recorded use of the "
        'method, and what has checked each of those statements so far.',
        'The link above leads to the page of {example} to show this. It is not a rating of that method.',
        'Search for a method to reach its page.',
    ),
    'sells': (
        "No one can pay to have a method listed, listed higher or shown more. A problem's page lists every "
        'method recorded for it, once each, in no ranked order.',
        'The link above leads to the page of {example} to show this.',
        'Search for a problem to reach its page.',
    ),
    'covers': (
        'praxlib knows only what has been added to it, so new work in a field may not be here yet. '
        'A method missing from a page may only mean that nobody has recorded it. '
        'Search shows what is recorded.',
        '', '',
    ),
}


def note(site, kind):
    """The plain words under one refusal, outside its part."""
    always, with_example, with_search = NOTES[kind]
    example = layout.not_example(site, kind)
    if example:
        more = with_example.format(example='“' + site.label(example) + '”')
    else:
        more = with_search
    words = always + (' ' + more if more else '')
    return '<p>' + layout.esc(words) + '</p>\n'


def files(site):
    address = addresses.NOT
    body = ['<section>\n', layout.heading(TITLE), '<p class="lead">' + layout.esc(LEAD) + '</p>\n', '<div>\n']
    for kind, _, _, _ in layout.NOT_REFUSALS:
        body.append('<div class="item">\n<div class="f">\n' + layout.not_refusal(address, kind, site) + '</div>\n'
                    + note(site, kind) + '</div>\n')
    body.append('</div>\n</section>\n')
    yield address, layout.page(site, address, KIND, '', TITLE, ''.join(body))
