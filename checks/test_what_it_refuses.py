"""Checks for What it refuses, in slice 1.

One check for each need. Each builds the site from the made-up test set in
checks/records (once for the run, see _what_it_refuses.py) and reads the
`refusal` parts that the slice 1 contract, section 3, places on /not/ and on
each method page.

On /not/, each refusal starts with its sentence from the contract's table, word
for word: "praxlib does not " and the table's text, with a full stop. It may say
more after it. A need tests the sentence of the refusal the table files it
under, and that the refusal holds a working link. The `rates` refusal must not
speak of reactions on lines at all in slice 1. On a method page, the `explains`
and `judges` refusals need not hold a sentence: each shows some words and links
to /not/.
"""
from _what_it_refuses import by_id, links_to_not, page, reaction_words, records, refusal_on_not


def _explained_in(method_id):
    return [l for l in records('lines') if l['claim'] == 'explained-in' and l['method'] == method_id]


def _method_refusal(method_id, kind):
    """The one refusal of this kind on a method page, after checking it shows some words and links to /not/."""
    address = '/m/' + method_id + '/'
    main = page(address)
    assert main.get('data-page') == 'method', address + ' should be <main data-page="method">.'
    found = main.parts('refusal', data_refusal=kind)
    assert len(found) == 1, address + ' should hold one refusal part with data-refusal="' + kind + '"; it holds ' + str(len(found)) + '.'
    assert found[0].text(), 'The "' + kind + '" refusal on ' + address + ' shows no words.'
    assert links_to_not(found[0], address), (
        'The "' + kind + '" refusal on ' + address + ' should link to the /not/ page; its links: ' + repr(found[0].links()))
    return main, found[0]


def test_P1_N14_refuses_to_judge_whether_a_method_suits_a_case():
    """/not/ holds the "judges" sentence and a working link; every method page has a "judges" refusal that links to /not/."""
    refusal_on_not('judges')
    for method_id in by_id('methods'):
        _method_refusal(method_id, 'judges')


def test_P1_N17_refuses_to_write_a_how_to_and_shows_outside_links():
    """/not/ holds the "explains" sentence; the method page with two outside explanations has an "explains" refusal linking to /not/ and links to each."""
    refusal_on_not('explains')
    sources = by_id('sources')
    explained = {}
    for line in records('lines'):
        if line['claim'] == 'explained-in':
            explained.setdefault(line['method'], []).append(line)
    method_id, lines = max(explained.items(), key=lambda kv: len(kv[1]))
    assert len(lines) >= 2, 'The test set should hold a method with two outside explanations.'
    main, _ = _method_refusal(method_id, 'explains')
    address = '/m/' + method_id + '/'
    for line in lines:
        found = main.parts('explanation', data_line=line['id'])
        assert len(found) == 1, address + ' should show the outside explanation of line ' + line['id'] + ' once; it shows it ' + str(len(found)) + ' times.'
        part = found[0]
        link = sources[line['source']]['link']
        assert link in part.links(), address + ': the explanation of line ' + line['id'] + ' should link to ' + link + '; its links: ' + repr(part.links())
        assert part.get('data-name') == line['name'], address + ': the explanation of line ' + line['id'] + ' should carry data-name="' + line['name'] + '".'
        assert part.get('data-field') == line['field'], address + ': the explanation of line ' + line['id'] + ' should carry data-field="' + line['field'] + '".'
    assert not main.parts('no-explanation'), address + ' has outside explanations, so it should not hold a no-explanation part.'


def test_P2_N06_every_method_page_refuses_to_explain_and_shows_its_outside_links():
    """/not/ holds the "explains" sentence; every method page has an "explains" refusal linking to /not/, and shows exactly its recorded outside links, or a no-explanation part."""
    refusal_on_not('explains')
    for method_id in by_id('methods'):
        main, _ = _method_refusal(method_id, 'explains')
        address = '/m/' + method_id + '/'
        want = sorted(l['id'] for l in _explained_in(method_id))
        shown = sorted(p.get('data-line') for p in main.parts('explanation'))
        assert shown == want, address + ' should show the outside explanations ' + repr(want) + '; it shows ' + repr(shown) + '.'
        for part in main.parts('explanation'):
            assert any(h.startswith(('http://', 'https://')) for h in part.links()), (
                address + ': the explanation of line ' + str(part.get('data-line')) + ' should be a link outside the site.')
        none = main.parts('no-explanation')
        if want:
            assert not none, address + ' has outside explanations, so it should not hold a no-explanation part.'
        else:
            assert len(none) == 1, address + ' has no outside explanation, so it should hold one no-explanation part; it holds ' + str(len(none)) + '.'


def test_P2_N12_refuses_to_rank_names_versions_or_fields():
    """/not/ holds the "ranks" sentence, "praxlib does not rank names, versions or fields.", and a working link."""
    refusal_on_not('ranks')


def test_P3_N15_refuses_to_judge_whether_a_candidate_is_worth_pursuing():
    """/not/ holds the "judges" sentence, which says praxlib does not say whether a candidate is worth pursuing, and a working link."""
    refusal_on_not('judges')


def test_P4_N18_says_it_shows_only_what_is_recorded_here():
    """/not/ holds the "covers" sentence, that praxlib does not show all new work in a field, only what is recorded here, and a working link."""
    refusal_on_not('covers')


def test_P7_N08_refuses_to_rate_methods_without_stating_reactions_as_decided():
    """/not/ holds the "rates" sentence and a working link, and the refusal says nothing of reactions on lines."""
    refusal = refusal_on_not('rates')
    text = refusal.text()
    # Reactions on lines rest on ruling 7, which is proposed, and wait for slice 4. In slice 1 the refusal does not speak of them.
    found = reaction_words(text)
    assert not found, (
        'The "rates" refusal on /not/ speaks of reactions on lines (' + ', '.join(repr(w) for w in found) + '), '
        'which rest on a proposed ruling and wait for slice 4; in slice 1 it says nothing of them. It reads: ' + text)


def test_P8_N18_refuses_to_write_an_explanation_for_a_reuser():
    """/not/ holds the "explains" sentence, which says praxlib links to explanations, and a working link."""
    refusal_on_not('explains')


def test_P9_N20_says_a_dead_explanation_is_replaced_by_a_link_not_written_here():
    """/not/ holds the "explains" sentence, which says praxlib takes a link in place of an explanation, and a working link."""
    refusal_on_not('explains')


def test_P10_N14_says_placement_is_not_for_sale():
    """/not/ holds the "sells" sentence, "praxlib does not sell placement.", and a working link."""
    refusal_on_not('sells')
