"""Checks for the Line page capability of slice 1.

One check for each need of the capability. Each builds the site from
checks/records/ with `praxlib build ... --made-up` (once for the run) and reads
the pages the way section 3 of contracts/slice-1.md gives. Each check goes
through every line of the test set it applies to and reports every fault it
finds, not only the first.
"""
from _line_page import (
    LINK_CLAIMS, SOURCE_WORDS_RULE, assert_author, assert_shown, assert_checked, assert_reports, assert_sources,
    assert_written, changed_lines, line_page, lines, links_to, norm, page, same_words, shows_date, site, statement,
    version_page, version_parts, version_state, wording,
)


def _every(items, check):
    """Run `check` on each item and fail once, listing every fault."""
    site()
    faults = []
    for item in items:
        try:
            check(item)
        except AssertionError as e:
            faults.append(str(e))
    assert not faults, str(len(faults)) + ' of ' + str(len(items)) + ' failed:\n' + '\n'.join(faults)


def test_P1_N11_every_use_shows_a_source():
    """Each used-in line shows its sources on its own page and in its use on the method's page."""
    uses = lines('used-in')
    assert uses, 'the test set has no used-in line'

    def check(line):
        where = '/l/' + line['id'] + '/'
        assert_sources(line_page(line), line['evidence'], where, ('version', 'replaced'))
        method = page('/m/' + line['method'] + '/')
        mine = [u for u in method.parts('use') if u.attrs.get('data-line') == line['id']]
        assert mine, method.address + ': no use part with data-line="' + line['id'] + '"'
        assert_shown(mine[:1], method.address, 'use')
        assert_sources(mine[0], line['evidence'], method.address + ' use ' + line['id'])
    _every(uses, check)


def test_P1_N12_author_kind_date_and_reports_shown_for_ai_and_person_lines():
    """Every line, among them AI lines and a person-in-field line, shows its author's kind, its date and its reports or that it has none."""
    kinds = {l['author']['kind'] for l in lines()}
    assert {'ai-run', 'person-in-field'} <= kinds, 'the test set needs a line by AI and one by a person in the field; it has ' + str(kinds)
    assert any(l['reports'] for l in lines()), 'the test set needs a line with a report'

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        assert_author(main, line['author'], where, ('version', 'replaced'))
        assert_written(main, line, where)
        assert_reports(main, line, where)
    _every(lines(), check)


def test_P10_N16_changed_line_shows_each_earlier_wording_who_when_and_source():
    """For each line with more than one version, the line page lists every version with its author, date, reason,
    sources and a link to it, and each earlier version's page shows its own wording, author and sources."""
    changed = changed_lines()
    assert changed, 'the test set has no line with more than one version'

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        now = statement(main, where)
        listed = version_parts(main, line, where)
        for v in line['versions']:
            n, part, said = v['n'], listed[v['n']], where + ' version ' + str(v['n'])
            assert_author(part, v['author'], said)
            assert shows_date(part, v['date']), said + ': no <time> for ' + v['date']
            reasons = part.parts('reason')
            if v['reason']:
                assert reasons and same_words(v['reason'], reasons[0].text()), (
                    said + ': the reason part should say "' + v['reason'] + '"; found ' + str([r.text() for r in reasons]))
                assert_shown(reasons[:1], said, 'reason')
            else:
                assert not reasons, said + ': the first version has no reason, but holds a reason part: ' + str([r.text() for r in reasons])
            state = version_state(line, n)
            assert_sources(part, state['evidence'], said)
            assert links_to(part, where, where + 'v/' + str(n) + '/'), said + ': no link to ' + where + 'v/' + str(n) + '/'
        for v in line['versions'][:-1]:
            n = v['n']
            vpage = version_page(line, n)
            said = vpage.address
            state = version_state(line, n)
            then = statement(vpage, said)
            if wording(state) != wording(line):
                assert then != now, said + ': the earlier wording differs from the line as it stands, but the page shows the same statement: ' + repr(then)
            assert_author(vpage, v['author'], said, ('version', 'replaced'))
            assert_sources(vpage, state['evidence'], said, ('version', 'replaced'))
            first = version_parts(vpage, line, said)[line['versions'][0]['n']]
            assert not first.parts('reason'), said + ': the first version has no reason, but its version part holds a reason part'
    _every(changed, check)


def test_P2_N14_every_link_between_methods_shows_its_source():
    """Each line linking two methods shows its sources on its own page and in its link part on the method's page."""
    links = lines(*LINK_CLAIMS)
    assert links, 'the test set has no line linking two methods'

    def check(line):
        where = '/l/' + line['id'] + '/'
        assert_sources(line_page(line), line['evidence'], where, ('version', 'replaced'))
        method = page('/m/' + line['method'] + '/')
        mine = [p for p in method.parts('link') if p.attrs.get('data-line') == line['id']]
        assert mine, method.address + ': no link part with data-line="' + line['id'] + '"'
        assert_shown(mine[:1], method.address, 'link')
        assert mine[0].attrs.get('data-kind') == line['claim'], (
            method.address + ': the link part for ' + line['id'] + ' should have data-kind="' + line['claim'] + '"')
        assert_sources(mine[0], line['evidence'], method.address + ' link ' + line['id'])
    _every(links, check)


def test_P2_N15_every_line_shows_its_source_and_the_place_in_it():
    """Each line page has a source part for each source, with a link to it and the place in it."""
    def check(line):
        assert_sources(line_page(line), line['evidence'], '/l/' + line['id'] + '/', ('version', 'replaced'))
    _every(lines(), check)


def test_P2_N16_line_shows_the_owners_rule_in_place_of_source_words():
    """Each line page with a source holds the source-words rule part, with the owner's words or a link to /rules/ that has them."""
    rules = page('/rules/')
    found = [r for r in rules.parts('rule') if r.attrs.get('data-rule') == 'source-words']
    rules_ok = bool(found) and norm(SOURCE_WORDS_RULE) in norm(found[0].text())

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        mine = [r for r in main.parts('rule', ('version',)) if r.attrs.get('data-rule') == 'source-words']
        assert mine, where + ': no rule part with data-rule="source-words"'
        assert_shown(mine[:1], where, 'rule')
        if norm(SOURCE_WORDS_RULE) in norm(mine[0].text()):
            return
        assert links_to(mine[0], where, '/rules/'), where + ': the rule part neither gives the owner\'s words nor links to /rules/'
        assert rules_ok, '/rules/: the source-words rule part does not give the owner\'s words: "' + SOURCE_WORDS_RULE + '"'
        assert_shown(found[:1], '/rules/', 'rule')
    _every([l for l in lines() if l['evidence']], check)


def test_P2_N17_every_line_shows_its_kind_of_author_and_date_written():
    """Each line page has an author part with the author's kind and the contract's words, and the written date in a <time>."""
    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        assert_author(main, line['author'], where, ('version', 'replaced'))
        assert_written(main, line, where)
    _every(lines(), check)


def test_P2_N18_reported_line_shows_report_and_checked_state():
    """A reported line shows each report by kind and what has checked it; every line shows its checks or that nothing has checked it."""
    reported = [l for l in lines() if l['reports']]
    assert reported, 'the test set has no reported line'
    assert any(l['checks'] for l in lines()), 'the test set has no checked line'

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        if line['reports']:
            assert_reports(main, line, where)
        assert_checked(main, line, where)
    _every(lines(), check)


def test_P2_N19_reference_from_before_a_rewrite_shows_earlier_wording_date_and_reason():
    """Each earlier version's page shows that version's statement and sources, a replaced part with the date and reason of
    the change and a link to the line as it stands; the line's own page links to every version."""
    changed = changed_lines()
    assert changed, 'the test set has no line with more than one version'

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        listed = version_parts(main, line, where)
        for n in listed:
            assert links_to(listed[n], where, where + 'v/' + str(n) + '/'), where + ': version ' + str(n) + ' does not link to its page'
        versions = line['versions']
        for i, v in enumerate(versions[:-1]):
            vpage = version_page(line, v['n'])
            said = vpage.address
            state = version_state(line, v['n'])
            then = statement(vpage, said)
            after = versions[i + 1]
            if wording(state) != wording(version_state(line, after['n'])):
                later = statement(version_page(line, after['n']), '/l/' + line['id'] + '/v/' + str(after['n']) + '/')
                assert then != later, said + ': its wording differs from version ' + str(after['n']) + "'s, but both pages show " + repr(then)
            assert_sources(vpage, state['evidence'], said, ('version', 'replaced'))
            replaced = vpage.parts('replaced')
            assert replaced, said + ': no replaced part on a version that is no longer the latest'
            assert_shown(replaced[:1], said, 'replaced')
            assert shows_date(replaced[0], after['date']), said + ': the replaced part has no <time> for ' + after['date']
            assert same_words(after['reason'], replaced[0].text()), said + ': the replaced part should give the reason "' + after['reason'] + '"'
            assert links_to(replaced[0], said, where), said + ': the replaced part does not link to ' + where
        last = version_page(line, versions[-1]['n'])
        assert not last.parts('replaced'), last.address + ': the latest version has a replaced part'
    _every(changed, check)


def test_P6_N05_every_line_shows_person_or_ai_date_and_source():
    """Each line page shows its author's kind in the contract's words, the written date and every source with its place."""
    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        assert_author(main, line['author'], where, ('version', 'replaced'))
        assert_written(main, line, where)
        assert_sources(main, line['evidence'], where, ('version', 'replaced'))
    _every(lines(), check)


def test_P7_N13_every_line_shows_person_in_field_or_ai_and_date_written():
    """Each line page's author reads as AI work or a person in the field, in the contract's words, beside the written date."""
    kinds = {l['author']['kind'] for l in lines()}
    assert {'ai-run', 'person-in-field', 'person-with-ai'} <= kinds, 'the test set needs lines by each kind of author; it has ' + str(kinds)

    def check(line):
        where = '/l/' + line['id'] + '/'
        main = line_page(line)
        assert_author(main, line['author'], where, ('version', 'replaced'))
        text = ' '.join(a.text() for a in main.parts('author', ('version', 'replaced')))
        if line['author']['kind'] == 'person-in-field':
            assert 'AI' not in text.split(), where + ': a line by a person in the field reads as AI work: ' + repr(text)
        else:
            assert 'AI' in text.replace(':', ' ').replace(',', ' ').split(), where + ': a line from AI work does not say AI: ' + repr(text)
        assert_written(main, line, where)
    _every(lines(), check)


def test_P7_N14_line_and_version_pages_show_source_and_place():
    """Each line page, and the page of each of its versions, shows every source that version rests on with the place in it."""
    def check(line):
        where = '/l/' + line['id'] + '/'
        assert_sources(line_page(line), line['evidence'], where, ('version', 'replaced'))
        for v in line['versions']:
            vpage = version_page(line, v['n'])
            assert_sources(vpage, version_state(line, v['n'])['evidence'], vpage.address, ('version', 'replaced'))
    _every(lines(), check)
