"""Checks for What it refuses, in slice 1.

One check for each need. Each builds the site from the made-up test set in
checks/records (once for the run, see _what_it_refuses.py) and reads the
`refusal` parts that the slice 1 contract, section 3, places on /not/ and on
each method page.

The contract fixes which refusal answers which need and what it says, but not
its words. So a check asks that a refusal is there, says plainly that praxlib
does not do the thing, names the thing in a word the contract's table uses for
it, and points somewhere useful. Whether the words read well is left to review.
"""
from _what_it_refuses import by_id, mentions, page, records, refusal_on_not, says_not


def _explained_in(method_id):
    return [l for l in records('lines') if l['claim'] == 'explained-in' and l['method'] == method_id]


def _method_refusal(method_id, kind):
    address = '/m/' + method_id + '/'
    main = page(address)
    assert main.get('data-page') == 'method', address + ' should be <main data-page="method">.'
    found = main.parts('refusal', data_refusal=kind)
    assert len(found) == 1, address + ' should hold one refusal part with data-refusal="' + kind + '"; it holds ' + str(len(found)) + '.'
    text = found[0].text()
    assert says_not(text), 'The "' + kind + '" refusal on ' + address + ' should say plainly what praxlib does not do; it reads: ' + repr(text)
    return main, found[0]


def test_P1_N14_refuses_to_judge_whether_a_method_suits_a_case():
    """/not/ says praxlib does not judge whether a method suits a case, and shows recorded uses; every method page says so too."""
    refusal = refusal_on_not('judges')
    text = refusal.text()
    assert mentions(text, 'suit', 'fit', 'your case', 'own case', 'work for'), (
        'The "judges" refusal on /not/ should say praxlib does not judge whether a method suits a case; it reads: ' + text)
    assert mentions(text, 'record', 'source'), (
        'The "judges" refusal on /not/ should say praxlib shows only recorded, sourced uses; it reads: ' + text)
    for method_id in by_id('methods'):
        _method_refusal(method_id, 'judges')


def test_P1_N17_refuses_to_write_a_how_to_and_shows_outside_links():
    """/not/ says praxlib does not write explanations; the method page with two outside explanations says so beside them and links to each."""
    refusal = refusal_on_not('explains')
    assert mentions(refusal.text(), 'explain', 'explanation'), (
        'The "explains" refusal on /not/ should say praxlib does not write explanations; it reads: ' + refusal.text())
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
    """Every method page says praxlib does not write explanations, and shows exactly its recorded outside links, or says it has none."""
    for method_id in by_id('methods'):
        main, refusal = _method_refusal(method_id, 'explains')
        address = '/m/' + method_id + '/'
        assert mentions(refusal.text(), 'explain', 'explanation'), (
            'The "explains" refusal on ' + address + ' should say praxlib does not write explanations; it reads: ' + refusal.text())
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
    """/not/ says plainly that praxlib does not rank names, versions or fields, and records each field's usage."""
    refusal = refusal_on_not('ranks')
    text = refusal.text()
    assert mentions(text, 'rank', 'best', 'right name', 'correct'), (
        'The "ranks" refusal on /not/ should say praxlib does not rank names, versions or fields; it reads: ' + text)
    assert mentions(text, 'name', 'field', 'version'), (
        'The "ranks" refusal on /not/ should say what it does not rank: names, versions or fields; it reads: ' + text)


def test_P3_N15_refuses_to_judge_whether_a_candidate_is_worth_pursuing():
    """/not/ says praxlib does not judge whether a candidate is worth pursuing, and shows only recorded reasons and checks."""
    refusal = refusal_on_not('judges')
    text = refusal.text()
    assert mentions(text, 'candidate', 'worth', 'pursu', 'succeed', 'pairing'), (
        'The "judges" refusal on /not/ should say praxlib does not judge whether a candidate is worth pursuing; it reads: ' + text)
    assert mentions(text, 'check'), (
        'The "judges" refusal on /not/ should say praxlib shows the recorded reasons and checks; it reads: ' + text)


def test_P4_N18_says_it_shows_only_what_is_recorded_here():
    """/not/ says plainly that praxlib does not show all new work in a field, only what is recorded here."""
    refusal = refusal_on_not('covers')
    text = refusal.text()
    assert mentions(text, 'record'), (
        'The "covers" refusal on /not/ should say praxlib shows only what is recorded here; it reads: ' + text)
    assert mentions(text, 'all ', 'every', 'new work', 'complete', 'latest'), (
        'The "covers" refusal on /not/ should say praxlib does not show all new work in a field; it reads: ' + text)


def test_P7_N08_refuses_to_rate_methods_without_stating_reactions_as_decided():
    """/not/ says plainly that praxlib does not rate a method as good or bad, and states nothing about reactions on lines as decided."""
    refusal = refusal_on_not('rates')
    text = refusal.text()
    assert mentions(text, 'rate', 'rating', 'good or bad', 'good', 'bad'), (
        'The "rates" refusal on /not/ should say praxlib does not rate methods as good or bad; it reads: ' + text)
    # Reactions on lines rest on ruling 7, which is proposed. If the refusal speaks of them, it must say they are not settled.
    if mentions(text, 'vote', 'voting', 'reaction', 'react', 'report'):
        assert mentions(text, 'propos', 'not yet', 'not decided', 'undecided', 'planned', 'later'), (
            'The "rates" refusal on /not/ speaks of reactions on lines, which rest on a proposed ruling, '
            'but does not say they are not decided; it reads: ' + text)


def test_P8_N18_refuses_to_write_an_explanation_for_a_reuser():
    """/not/ says praxlib does not write explanations, and points to where its explanation links are."""
    refusal = refusal_on_not('explains')
    text = refusal.text()
    assert mentions(text, 'explain', 'explanation'), (
        'The "explains" refusal on /not/ should say praxlib does not write explanations; it reads: ' + text)
    assert mentions(text, 'link'), (
        'The "explains" refusal on /not/ should say praxlib links to explanations instead; it reads: ' + text)


def test_P9_N20_says_a_dead_explanation_is_replaced_by_a_link_not_written_here():
    """/not/ says praxlib does not write explanations, and takes a link in place of one."""
    refusal = refusal_on_not('explains')
    text = refusal.text()
    assert mentions(text, 'explain', 'explanation'), (
        'The "explains" refusal on /not/ should say praxlib does not write explanations; it reads: ' + text)
    assert mentions(text, 'link'), (
        'The "explains" refusal on /not/ should say praxlib takes a link in place of an explanation; it reads: ' + text)
    assert mentions(text, 'instead', 'in place', 'rather', 'only link', 'links to', 'links out', 'link to'), (
        'The "explains" refusal on /not/ should ask for a link in place of an explanation; it reads: ' + text)


def test_P10_N14_says_placement_is_not_for_sale():
    """/not/ says plainly that praxlib does not sell placement."""
    refusal = refusal_on_not('sells')
    text = refusal.text()
    assert mentions(text, 'sell', 'sale', 'pay', 'buy', 'paid'), (
        'The "sells" refusal on /not/ should say plainly that praxlib does not sell placement; it reads: ' + text)
