"""The written rules, at /rules/. Written in full in the frame.

The owner's two rules, word for word as section 3 of contracts/slice-1.md gives
them. Change no word of either without the owner. Other pages link to one rule
by `rule_address(rule)`.
"""
from . import addresses, layout

KIND = 'rules'
TITLE = 'The rules'

# (data-rule, heading, the owner's words)
RULES = (
    ('source-words', "Why a source's own words are not shown",
     "praxlib does not show a source's own words yet. Whether it can is waiting on advice about reusing "
     "other people's text. Until then every line names its source and the place in it, so you can check it there."),
    ('same-method', 'When two names count as one method',
     'Two names are recorded as one method when a source says so or a person in the field confirms it. '
     'A dispute is settled by a source. Where sources disagree, both are shown and praxlib does not pick one.'),
)
WORDS = {rule: words for rule, _, words in RULES}


def rule_address(rule):
    """The address of one rule on /rules/, such as /rules/#same-method."""
    if rule not in WORDS:
        raise ValueError('There is no rule ' + repr(rule))
    return addresses.RULES + '#' + rule


def files(site):
    address = addresses.RULES
    body = [layout.heading(TITLE),
            '<p class="lead">The rules praxlib keeps, in its owner\'s words.</p>\n']
    for rule, heading, words in RULES:
        body.append('<section class="note"' + layout.attrs(id=rule, data_part='rule', data_rule=rule) + '>\n'
                    '<h2>' + layout.esc(heading) + '</h2>\n'
                    '<p>' + layout.esc(words) + '</p>\n'
                    '</section>\n')
    yield address, layout.page(site, address, KIND, '', TITLE, ''.join(body))
