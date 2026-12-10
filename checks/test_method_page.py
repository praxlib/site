"""Checks for the method page, slice 1.

Each check carries the id of the need it tests. They build the site from
checks/records/ with `praxlib build ... --made-up` (see _method_page.py) and
read the pages by the parts section 3 of contracts/slice-1.md gives.

Not here: P2-N03 is checked with search, by the writer of the search checks.
P1-N16 is not built in a first version (ruling 19), so it has no check.

The made-up records used:
  m-2npvex  three names in three fields (l-xw2rrb, l-79xh2f, l-r3gapf);
            used in two fields (l-qxrkns with a limit, l-5zjazy with sources
            of 2001 and 2019); links of two kinds (l-gdxtha broader,
            l-4ys5dc built-on); two outside explanations under different
            names (l-np8ga4, l-kszeqy).
  m-dc3b9x  no outside explanation.
  m-7hc4jb  one use with every kind of check (l-rcezff), one with none (l-6h6dw6).
  p-vjmpqb  lists m-hrks7k and m-qkzn7x, recorded as variants (l-mhq98n).
  p-df98tf  lists m-2npvex and m-926mda, linked as broader (l-gdxtha).

Names are compared without regard to capitals, as section 3 of the contract
says. Every part a check reads must be shown: hold words and not be hidden.
"""
import re

import _method_page as mp

M = 'm-2npvex'


def field_label(field_id):
    return mp.record(field_id)['prefLabel']


def use_of(page, line_id):
    line = mp.record(line_id)
    use = page.one('use', data_line=line_id)
    assert use.attrs.get('data-field') == line['field'], line_id + ': data-field should be ' + line['field']
    assert use.attrs.get('data-problem') == line['problem'], line_id + ': data-problem should be ' + line['problem']
    return use


def test_P1_N10_a_limit_on_a_use_is_shown_beside_it_with_its_source():
    """l-qxrkns records the limit "Only for calm water." on m-2npvex for p-jymb29, from s-yn6vkf."""
    page = mp.method_page(M)
    line = mp.record('l-qxrkns')
    use = use_of(page, 'l-qxrkns')
    limits = use.parts('limit')
    said = [l for l in limits if mp.same_words(line['evidence'][0]['limits_plain'], l.text())]
    assert said, (
        'The use l-qxrkns should hold a limit part saying "' + line['evidence'][0]['limits_plain']
        + '". Limit parts found: ' + repr([l.text() for l in limits]))
    mp.shown(said[0], 'The limit part of l-qxrkns')
    ev = line['evidence'][0]
    mp.assert_source(use, ev['source'], ev['where'], 'The use l-qxrkns, beside its limit')


def test_P1_N15_a_method_shows_an_outside_explanation_or_says_none_is_linked():
    """m-2npvex has two explained-in lines; m-dc3b9x has none."""
    with_links = mp.method_page(M)
    explanations = with_links.parts('explanation')
    assert explanations, M + ' has outside explanations recorded but shows no explanation part.'
    for ex in explanations:
        assert ex.attrs.get('data-line', '').startswith('l-'), 'An explanation part on ' + M + ' carries no data-line.'
        mp.shown(ex, 'The explanation part ' + ex.attrs['data-line'] + ' on ' + M)
        line = mp.record(ex.attrs['data-line'])
        link = mp.record(line['source'])['link']
        assert link in ex.links(), 'Explanation ' + line['id'] + ' should link out to ' + link
    assert not with_links.parts('no-explanation'), M + ' has explanations but also says none is linked.'

    without = mp.method_page('m-dc3b9x')
    assert not without.parts('explanation'), 'm-dc3b9x has no explained-in line but shows an explanation part.'
    note = without.parts('no-explanation')
    assert len(note) == 1, 'm-dc3b9x should hold one no-explanation part with a plain note in words.'
    mp.shown(note[0], 'The no-explanation part on m-dc3b9x')


def test_P2_N02_each_name_opens_a_page_showing_all_three_names_with_their_fields():
    """m-2npvex is recorded as "tide smoothing", "ripple averaging" and "TS" in three fields."""
    name_lines = [l for l in mp.lines() if l['claim'] == 'name' and l['method'] == M]
    assert len({l['field'] for l in name_lines}) == 3, 'The test set should hold three names of ' + M + ' in three fields.'
    for by in name_lines:
        ids = mp.method_ids_for_name(by['name'])
        assert M in ids, 'names.json does not lead from the name "' + by['name'] + '" to ' + M + '.'
        page = mp.method_page(M)
        for l in name_lines:
            part = page.one('name', data_line=l['id'])
            assert part.attrs.get('data-field') == l['field'], l['id'] + ': data-field should be ' + l['field']
            assert mp.same_name(l['name'], part.text()), 'The name part ' + l['id'] + ' does not show the name "' + l['name'] + '".'
            assert mp.same_name(field_label(l['field']), part.text()), (
                'The name part ' + l['id'] + ' does not show its field "' + field_label(l['field']) + '".')


def test_P2_N04_each_name_shows_who_says_so_when_and_on_what_source_under_the_owners_rule():
    """The name lines of m-2npvex: author, written date and source, with the same-method rule beside them."""
    page = mp.method_page(M)
    for l in (l for l in mp.lines() if l['claim'] in ('name', 'same-as') and l['method'] == M):
        part = page.one('name', data_line=l['id'])
        words = mp.author_words(l['author'])
        assert words in part.text(), 'The name part ' + l['id'] + ' should name its author as "' + words + '".'
        assert mp.shows_date(part, l['written']), 'The name part ' + l['id'] + ' should show the date ' + l['written'] + '.'
        for ev in l['evidence']:
            mp.assert_source(part, ev['source'], ev['where'], 'The name part ' + l['id'])

    rule = page.one('rule', data_rule='same-method')
    assert any(page.goes_to(h, '/rules/') for h in rule.links()), 'The same-method rule part should link to /rules/.'
    rules = mp.page('/rules/')
    written = rules.one('rule', data_rule='same-method').text()
    owner = ('Two names are recorded as one method when a source says so or a person in the field confirms it. '
             'A dispute is settled by a source. Where sources disagree, both are shown and praxlib does not pick one.')
    assert owner in written, '/rules/ should give the same-method rule in the owner\'s words.'


def test_P2_N08_each_field_and_problem_a_method_is_used_for_is_shown_with_a_source():
    """m-2npvex is used in two fields: l-qxrkns and l-5zjazy."""
    page = mp.method_page(M)
    uses = [l for l in mp.lines() if l['claim'] == 'used-in' and l['method'] == M]
    assert len({l['field'] for l in uses}) == 2, 'The test set should hold uses of ' + M + ' in two fields.'
    for l in uses:
        use = use_of(page, l['id'])
        assert mp.same_name(field_label(l['field']), use.text()), 'The use ' + l['id'] + ' does not show its field.'
        problem = mp.record(l['problem'])
        assert mp.same_name(problem['prefLabel'], use.text()), (
            'The use ' + l['id'] + ' carries data-problem="' + problem['id'] + '", so it should show that problem\'s '
            'shared name "' + problem['prefLabel'] + '". It shows: ' + use.text())
        for ev in l['evidence']:
            mp.assert_source(use, ev['source'], ev['where'], 'The use ' + l['id'])


def test_P2_N10_a_limit_in_one_field_is_shown_to_a_reader_who_comes_by_another_fields_name():
    """The limit is in Made-up Harbour Studies (l-qxrkns); the reader comes by the orchard name "ripple averaging"."""
    limited = mp.record('l-qxrkns')
    other = mp.record('l-79xh2f')
    assert other['field'] != limited['field']
    ids = mp.method_ids_for_name(other['name'])
    assert M in ids, 'names.json should lead from "' + other['name'] + '" to ' + M + ', it gives ' + repr(ids)
    page = mp.method_page(M)
    use = use_of(page, 'l-qxrkns')
    ev = limited['evidence'][0]
    said = [l for l in use.parts('limit') if mp.same_words(ev['limits_plain'], l.text())]
    assert said, 'The warning on l-qxrkns is not shown.'
    mp.shown(said[0], 'The limit part of l-qxrkns')
    assert mp.same_name(field_label(limited['field']), use.text()), 'The warning on l-qxrkns does not show its field.'
    mp.assert_source(use, ev['source'], ev['where'], 'The warning on l-qxrkns')


def test_P2_N13_each_linked_method_is_shown_with_the_kind_of_link():
    """m-2npvex has a broader link (l-gdxtha) and a built-on link (l-4ys5dc)."""
    page = mp.method_page(M)
    others = {'broader': 'broader', 'built-on': 'on'}
    links = [l for l in mp.lines() if l['claim'] in others and l['method'] == M]
    assert len({l['claim'] for l in links}) == 2, 'The test set should hold links of two kinds from ' + M + '.'
    for l in links:
        other = l[others[l['claim']]]
        part = page.one('link', data_line=l['id'])
        assert part.attrs.get('data-kind') == l['claim'], l['id'] + ': data-kind should be ' + l['claim']
        assert part.attrs.get('data-method') == other, l['id'] + ': data-method should be ' + other
        first = part.first_link()
        assert first is not None and page.goes_to(first, '/m/' + other + '/'), (
            'The first link in the link part ' + l['id'] + ' should lead to /m/' + other + '/, it is ' + repr(first))
        assert mp.same_name(mp.record(other)['prefLabel'], part.text()), l['id'] + ' should show the linked method by name.'
        for ev in l['evidence']:
            mp.assert_source(part, ev['source'], ev['where'], 'The link ' + l['id'])


def test_P1_N13_a_problem_listing_two_variants_shows_the_link_between_them():
    """p-vjmpqb lists m-hrks7k and m-qkzn7x; l-mhq98n records them as variants. The same holds for every
    link between two methods listed on one problem's page: p-df98tf lists both methods of l-gdxtha (broader)."""
    others = {'variant-of': 'other', 'agrees-with': 'other', 'broader': 'broader', 'built-on': 'on'}
    listed = {}
    for l in mp.lines():
        if l['claim'] == 'used-in':
            listed.setdefault(l['problem'], set()).add(l['method'])
    cases = [(problem, l) for l in mp.lines() if l['claim'] in others
             for problem in sorted(listed) if {l['method'], l[others[l['claim']]]} <= listed[problem]]
    assert ('p-vjmpqb', mp.record('l-mhq98n')) in cases, 'The test set should hold p-vjmpqb listing both variants of l-mhq98n.'
    for problem, link in cases:
        other = link[others[link['claim']]]
        page = mp.page('/p/' + problem + '/')
        assert page.main.attrs.get('data-page') == 'problem', '/p/' + problem + '/ should have <main data-page="problem">.'
        for m in (link['method'], other):
            found = page.parts('method', data_method=m)
            assert found, problem + ' should list ' + m + '.'
            mp.shown(found[0], 'The method part ' + m + ' on /p/' + problem + '/')
        part = page.one('link', data_line=link['id'])
        want = {'data-kind': link['claim'], 'data-method': link['method'], 'data-other': other}
        got = {k: part.attrs.get(k) for k in want}
        assert got == want, ('The link part for ' + link['id'] + ' on /p/' + problem + '/ should carry ' + repr(want)
                             + ', it carries ' + repr(got))
        for m in (link['method'], other):
            label = mp.record(m)['prefLabel']
            assert mp.same_name(label, part.text()), (
                'The link part for ' + link['id'] + ' on /p/' + problem + '/ should show the method "' + label
                + '", it shows: "' + part.text() + '"')


def test_P2_N05_outside_explanations_are_marked_with_the_name_and_field_each_uses():
    """m-2npvex is explained as "tide smoothing" (harbour, l-np8ga4) and "ripple averaging" (orchard, l-kszeqy)."""
    page = mp.method_page(M)
    lines = [l for l in mp.lines() if l['claim'] == 'explained-in' and l['method'] == M]
    assert len({l['field'] for l in lines}) == 2, 'The test set should hold explanations of ' + M + ' from two fields.'
    for l in lines:
        part = page.one('explanation', data_line=l['id'])
        assert part.attrs.get('data-name') == l['name'], l['id'] + ': data-name should be ' + l['name']
        assert part.attrs.get('data-field') == l['field'], l['id'] + ': data-field should be ' + l['field']
        assert mp.record(l['source'])['link'] in part.links(), (
            l['id'] + ' should link out to its explanation at ' + mp.record(l['source'])['link'] + ', letter for letter.')
        text = part.text()
        assert mp.same_name(l['name'], text) and mp.same_name(field_label(l['field']), text), (
            'The explanation ' + l['id'] + ' should show the name "' + l['name'] + '" and the field "'
            + field_label(l['field']) + '", it shows: ' + text)


def test_P3_N10_each_use_shows_what_has_checked_it():
    """Slice 1 part only (contract section 5): m-7hc4jb's use l-rcezff has a check of every kind, l-6h6dw6 has none.
    The pairing the need names arrives in slice 2 and is not tested here."""
    page = mp.method_page('m-7hc4jb')
    checked = page.one('use', data_line='l-rcezff').parts('checked')
    assert len(checked) == 1, 'The use l-rcezff should hold one checked part.'
    mp.shown(checked[0], 'The checked part of l-rcezff')
    want = sorted(c['kind'] for c in mp.record('l-rcezff')['checks'])
    parts = checked[0].parts('check')
    got = sorted(c.attrs.get('data-kind') for c in parts)
    assert got == want, 'The checked part of l-rcezff should hold a check part for each check ' + repr(want) + ', it holds ' + repr(got)
    for c in parts:
        mp.shown(c, 'The check part of kind ' + str(c.attrs.get('data-kind')) + ' on l-rcezff')

    none = page.one('use', data_line='l-6h6dw6').parts('checked')
    assert len(none) == 1 and not none[0].parts('check'), 'The use l-6h6dw6 has no checks and should show none.'
    mp.shown(none[0], 'The checked part of l-6h6dw6')
    assert 'Nothing has checked this line yet.' in none[0].text(), (
        'l-6h6dw6 is listed beside a checked line, so it should keep the full words "Nothing has checked this line yet."')


def test_P2_N09_a_use_shows_the_years_of_its_earliest_and_latest_source():
    """l-5zjazy rests on sources of 2001 and 2019; l-qxrkns on one source of 2001."""
    page = mp.method_page(M)
    for line_id in ('l-5zjazy', 'l-qxrkns'):
        years = sorted(mp.record(e['source'])['year'] for e in mp.record(line_id)['evidence'])
        dates = use_of(page, line_id).parts('dates')
        assert len(dates) == 1, 'The use ' + line_id + ' should hold one dates part.'
        mp.shown(dates[0], 'The dates part of ' + line_id)
        shown = [int(y) for y in re.findall(r'\b(1\d{3}|2\d{3})\b', dates[0].text())]
        assert shown and shown[0] == years[0] and shown[-1] == years[-1] and set(shown) <= {years[0], years[-1]}, (
            'The dates of ' + line_id + ' should show ' + str(years[0]) + ' and ' + str(years[-1])
            + ', the earliest first, they read: "' + dates[0].text() + '"')
