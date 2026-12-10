"""Checks for What it refuses, in slice 1.

One check for each need. Each builds the site from the made-up test set in
checks/records (once for the run, see _what_it_refuses.py) and reads the
`refusal` parts that the slice 1 contract, section 3, places on /not/ and on
each method page.

The words of each refusal part are fixed by the contract, with nothing added.
On /not/ they are its sentence from the table: "praxlib does not ", the table's
text, and a full stop; and the part has one link, made of some or all of those
words, to a page the build wrote other than /not/, or outside the site. On a
method page, the `explains` and `judges` parts hold the words the owner saw in
the drawings, and the page holds a link to /not/. Runs of white space fold to
one space; nothing else is loosened. A refusal, an explanation and a
no-explanation part must be shown: neither it nor any element around it, up to
the top of the document, may be hidden by markup. Hidden elements give no words
and no links. An explanation and a no-explanation part must show some words. A need tests the refusal the
table files it under.
"""
from _what_it_refuses import by_id, method_refusal, records, refusal_on_not, shown_with_words


def _explained_in(method_id):
    return [l for l in records('lines') if l['claim'] == 'explained-in' and l['method'] == method_id]


def test_P1_N14_refuses_to_judge_whether_a_method_suits_a_case():
    """The "judges" refusal on /not/ is its sentence with one working link; on every method page it reads "praxlib does not say whether a method will work for your problem.", and the page links to /not/."""
    refusal_on_not('judges')
    for method_id in by_id('methods'):
        method_refusal(method_id, 'judges')


def test_P1_N17_refuses_to_write_a_how_to_and_shows_outside_links():
    """The "explains" refusal on /not/ is its sentence with one working link; the method page with two outside explanations shows its "explains" refusal and a link to /not/, and links to each explanation."""
    refusal_on_not('explains')
    sources = by_id('sources')
    explained = {}
    for line in records('lines'):
        if line['claim'] == 'explained-in':
            explained.setdefault(line['method'], []).append(line)
    method_id, lines = max(explained.items(), key=lambda kv: len(kv[1]))
    assert len(lines) >= 2, 'The test set should hold a method with two outside explanations.'
    main, _ = method_refusal(method_id, 'explains')
    address = '/m/' + method_id + '/'
    for line in lines:
        found = main.parts('explanation', data_line=line['id'])
        assert len(found) == 1, address + ' should show the outside explanation of line ' + line['id'] + ' once; it shows it ' + str(len(found)) + ' times.'
        part = found[0]
        shown_with_words(part, address, 'explanation of line ' + line['id'])
        link = sources[line['source']]['link']
        assert link in part.links(), address + ': the explanation of line ' + line['id'] + ' should link to ' + link + '; its links: ' + repr(part.links())
        assert part.get('data-name') == line['name'], address + ': the explanation of line ' + line['id'] + ' should carry data-name="' + line['name'] + '".'
        assert part.get('data-field') == line['field'], address + ': the explanation of line ' + line['id'] + ' should carry data-field="' + line['field'] + '".'
    assert not main.parts('no-explanation'), address + ' has outside explanations, so it should not hold a no-explanation part.'


def test_P2_N06_every_method_page_refuses_to_explain_and_shows_its_outside_links():
    """The "explains" refusal on /not/ is its sentence with one working link; every method page shows "praxlib does not explain how a method works. It links to places that do." and a link to /not/, and exactly its recorded outside links, or a no-explanation part, each shown and with words."""
    refusal_on_not('explains')
    for method_id in by_id('methods'):
        main, _ = method_refusal(method_id, 'explains')
        address = '/m/' + method_id + '/'
        want = sorted(l['id'] for l in _explained_in(method_id))
        shown = sorted(p.get('data-line') for p in main.parts('explanation'))
        assert shown == want, address + ' should show the outside explanations ' + repr(want) + '; it shows ' + repr(shown) + '.'
        for part in main.parts('explanation'):
            shown_with_words(part, address, 'explanation of line ' + str(part.get('data-line')))
            assert any(h.startswith(('http://', 'https://')) for h in part.links()), (
                address + ': the explanation of line ' + str(part.get('data-line')) + ' should be a link outside the site.')
        none = main.parts('no-explanation')
        if want:
            assert not none, address + ' has outside explanations, so it should not hold a no-explanation part.'
        else:
            assert len(none) == 1, address + ' has no outside explanation, so it should hold one no-explanation part; it holds ' + str(len(none)) + '.'
            shown_with_words(none[0], address, 'no-explanation part')


def test_P2_N12_refuses_to_rank_names_versions_or_fields():
    """The "ranks" refusal on /not/ is its sentence and nothing else, "praxlib does not rank names, versions or fields.", and one working link made of its words."""
    refusal_on_not('ranks')


def test_P3_N15_refuses_to_judge_whether_a_candidate_is_worth_pursuing():
    """The "judges" refusal on /not/ is its sentence and nothing else, which says praxlib does not say whether a candidate is worth pursuing, and one working link made of its words."""
    refusal_on_not('judges')


def test_P4_N18_says_it_shows_only_what_is_recorded_here():
    """The "covers" refusal on /not/ is its sentence and nothing else: that praxlib does not show all new work in a field, only what is recorded here, and one working link made of its words."""
    refusal_on_not('covers')


def test_P7_N08_refuses_to_rate_methods_without_stating_reactions_as_decided():
    """The "rates" refusal on /not/ is "praxlib does not rate a method as good or bad." and nothing else, with one working link made of its words.

    Reactions on lines rest on ruling 7, which is proposed, and wait for slice 4. Because the refusal's words
    must be its sentence and nothing else, it cannot state them as decided.
    """
    refusal_on_not('rates')


def test_P8_N18_refuses_to_write_an_explanation_for_a_reuser():
    """The "explains" refusal on /not/ is its sentence and nothing else, which says praxlib links to explanations, and one working link made of its words."""
    refusal_on_not('explains')


def test_P9_N20_says_a_dead_explanation_is_replaced_by_a_link_not_written_here():
    """The "explains" refusal on /not/ is its sentence and nothing else, which says praxlib takes a link in place of an explanation, and one working link made of its words."""
    refusal_on_not('explains')


def test_P10_N14_says_placement_is_not_for_sale():
    """The "sells" refusal on /not/ is its sentence and nothing else, "praxlib does not sell placement.", and one working link made of its words."""
    refusal_on_not('sells')
