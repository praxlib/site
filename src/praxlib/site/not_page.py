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
        'each with the source that says so. Here is what it does not do, and where to look instead. '
        'Each link leads to what praxlib gives in its place.')

# What the page says under each refusal, outside its part. `{example}` stands
# for the name of the record the refusal's link leads to; a sentence that holds
# it is left out when the link leads to search instead.
NOTES = {
    'explains': (
        'How a method works is explained in other places, such as papers and guides. '
        "A method's page links to those places. "
        'If a link to an explanation stops working, it is replaced by a link to another explanation, '
        'not by words written here.',
        'The link above leads to the page of {example}, as an example.',
    ),
    'judges': (
        'A list of past uses cannot say whether a method will work in your own case. '
        "What praxlib records is where each method has been used, on which problem and in which field, "
        'what the source says about how it turned out, and what has checked each of those statements so far. '
        'A candidate is a method used for a problem in one field and not yet recorded in another field '
        'that has the same problem. praxlib does not list candidates yet.',
        'The link above leads to the page of {example}, as an example.',
    ),
    'ranks': (
        'Different fields often give one method different names. praxlib records the name each field uses, '
        'with its source, and calls none of them the right one. When a recorded statement is reworded, '
        'its earlier wordings are kept, with the date and the reason for each change. '
        'The link above leads to the written rule on names.',
        '',
    ),
    'rates': (
        "In place of a rating, a method's page shows each recorded use, what its source says about how it "
        'turned out, and what has checked that so far.',
        'The link above leads to the page of {example}, as an example.',
    ),
    'sells': (
        'No one can pay to have a method listed, listed higher or shown more. '
        "A problem's page lists every method recorded for it, once each, in no ranked order.",
        'The link above leads to the page of {example}, as an example.',
    ),
    'covers': (
        'praxlib knows only what has been added to it, so new work in a field may not be here yet. '
        'A method missing from a page may only mean that nobody has recorded it. '
        'Search shows what is recorded.',
        '',
    ),
}


def note(site, kind):
    """The plain words under one refusal, outside its part."""
    words, with_example = NOTES[kind]
    target = [t for k, _, _, t in layout.NOT_REFUSALS if k == kind][0]
    example = layout.not_example(site, target)
    if example and with_example:
        words += ' ' + with_example.format(example='“' + site.label(example) + '”')
    return '<p class="small muted">' + layout.esc(words) + '</p>\n'


def files(site):
    address = addresses.NOT
    body = [layout.heading(TITLE), '<p class="lead">' + layout.esc(LEAD) + '</p>\n', '<div>\n']
    for kind, _, _, _ in layout.NOT_REFUSALS:
        body.append('<div class="item">\n'
                    + layout.not_refusal(address, kind, site, class_='f')
                    + note(site, kind)
                    + '</div>\n')
    body.append('</div>\n')
    yield address, layout.page(site, address, KIND, '', TITLE, ''.join(body))
