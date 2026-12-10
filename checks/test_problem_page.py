"""Checks of the problem page, slice 1: P1-N03, P1-N05, P1-N06, P1-N07.

Each builds the site from the made-up test set in checks/records (once for the
run, see _problem_page.py) and reads the problem pages at /p/<id>/. Parts of a
page are found only by the data- attributes of section 3 of
contracts/slice-1.md. Each check first confirms that the test set holds the
"given" of its need's test, so that it can never pass on an empty case.

Names are compared without regard to capitals. Every part a check reads must
be shown: hold words and not be hidden (section 3 of the contract).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _problem_page as pp  # noqa: E402


def _label(record):
    return record['prefLabel'].casefold()


def _has_name(words, name):
    """Whether `name` stands in `words` as whole words, ignoring capitals."""
    return re.search(r'(?<!\w)' + re.escape(name.casefold()) + r'(?!\w)', words) is not None


def _blank(words, names):
    """`words` with each of `names` taken out, longest first, so that a name
    inside another ("smoothing" in "tide smoothing") is not counted twice."""
    for name in sorted(names, key=len, reverse=True):
        words = re.sub(r'(?<!\w)' + re.escape(name.casefold()) + r'(?!\w)', ' ', words)
    return words


def test_P1_N03_same_problem_shown_from_either_side_with_its_source():
    """Given two recorded problems linked as the same across two fields, when a
    user opens either one, then the other is shown along with the source of the link."""
    problems = pp.records('problems')
    sources = pp.records('sources')
    field_of = {}
    for line in pp.lines_of('problem-name'):
        field_of.setdefault(line['problem'], set()).add(line['field'])
    cases = [line for line in pp.lines_of('same-problem')
             if field_of.get(line['problem']) and field_of.get(line['other'])
             and field_of[line['problem']] != field_of[line['other']]]
    assert cases, ('The test set holds no two problems linked as the same, each named by a different field. '
                   'The need cannot be tested without them.')

    for line in cases:
        for here, other in ((line['problem'], line['other']), (line['other'], line['problem'])):
            page = pp.problem_page(here)
            parts = page.parts('same-problem', line=line['id'], problem=other)
            assert parts, ('p/' + here + '/ has no same-problem part with data-line="' + line['id']
                           + '" and data-problem="' + other + '"')
            part = pp.assert_shown(parts[0], 'The same-problem part on p/' + here + '/')
            assert _label(problems[other]) in part.text().casefold(), (
                'The same-problem part on p/' + here + '/ does not show the other problem, "'
                + problems[other]['prefLabel'] + '"')
            assert pp.first_link_to_page(part, pp.page_address('p', here), pp.page_address('p', other)), (
                'The first link in the same-problem part on p/' + here + '/ does not lead to the page of ' + other
                + ', ' + pp.page_address('p', other) + ', when read from ' + pp.page_address('p', here))
            shown = part.parts('source')
            for ev in line['evidence']:
                source = sources[ev['source']]
                holding = [s for s in shown if pp.links_to(s, source['link']) and pp.same_words(ev['where'], s.text())]
                assert holding, ('The same-problem part on p/' + here + '/ has no source part holding a link to '
                                 + source['link'] + ', letter for letter, and the place "' + ev['where'] + '"')
                pp.assert_shown(holding[0], 'The source part for ' + ev['source'] + ' in the same-problem part on p/' + here + '/')


def test_P1_N05_every_method_recorded_for_a_problem_is_listed():
    """Given a problem with four recorded methods, when a user opens the problem,
    then all four can be seen."""
    methods = pp.records('methods')
    recorded = {}
    for line in pp.lines_of('used-in'):
        recorded.setdefault(line['problem'], set()).add(line['method'])
    cases = {p: ms for p, ms in recorded.items() if len(ms) >= 4}
    assert cases, 'The test set holds no problem with four recorded methods. The need cannot be tested without one.'

    for problem, want in cases.items():
        page = pp.problem_page(problem)
        parts = page.parts('method')
        listed = [part.attrs.get('data-method') for part in parts]
        missing = sorted(want - set(listed))
        assert not missing, 'p/' + problem + '/ does not list the recorded methods ' + ', '.join(missing)
        extra = sorted(set(listed) - want)
        assert not extra, 'p/' + problem + '/ lists methods not recorded for it: ' + ', '.join(map(str, extra))
        twice = sorted({m for m in listed if listed.count(m) > 1})
        assert not twice, 'p/' + problem + '/ lists these methods more than once: ' + ', '.join(twice)
        for part in parts:
            method = part.attrs['data-method']
            pp.assert_shown(part, 'Method ' + method + ' on p/' + problem + '/')
            assert _label(methods[method]) in part.text().casefold(), (
                'Method ' + method + ' on p/' + problem + '/ does not show its name, "' + methods[method]['prefLabel'] + '"')
            assert pp.first_link_to_page(part, pp.page_address('p', problem), pp.page_address('m', method)), (
                'The first link in the method part for ' + method + ' on p/' + problem + '/ does not lead to '
                + pp.page_address('m', method))


def test_P1_N06_each_field_and_the_name_it_gives_the_method_are_shown():
    """Given a method recorded as used for one problem in two fields under two
    names, when a user views that problem, then both fields and both names are shown."""
    fields = pp.records('fields')
    methods = pp.records('methods')
    name_in = {}
    for line in pp.lines_of('name'):
        name_in.setdefault((line['method'], line['field']), set()).add(line['name'])
    uses = {}
    for line in pp.lines_of('used-in'):
        uses.setdefault((line['method'], line['problem']), []).append(line)
    cases = []
    for (method, problem), lines in uses.items():
        named = [line for line in lines if name_in.get((method, line['field']))]
        if len({line['field'] for line in named}) < 2:
            continue
        if len(set().union(*(name_in[(method, line['field'])] for line in named))) < 2:
            continue
        cases.append((method, problem, named))
    assert cases, ('The test set holds no method used for one problem in two fields under two names. '
                   'The need cannot be tested without one.')

    for method, problem, named in cases:
        page = pp.problem_page(problem)
        parts = page.parts('method', method=method)
        assert parts, 'p/' + problem + '/ has no method part for ' + method
        pp.assert_shown(parts[0], 'The method part for ' + method + ' on p/' + problem + '/')
        for line in named:
            field = line['field']
            shown = parts[0].parts('use', line=line['id'], field=field)
            assert shown, ('The method part for ' + method + ' on p/' + problem + '/ has no use part with data-line="'
                           + line['id'] + '" and data-field="' + field + '"')
            pp.assert_shown(shown[0], 'The use ' + line['id'] + ' on p/' + problem + '/')
            words = shown[0].text().casefold()
            assert fields[field]['prefLabel'].casefold() in words, (
                'The use ' + line['id'] + ' on p/' + problem + '/ does not show its field, "' + fields[field]['prefLabel'] + '"')
            own = name_in[(method, field)]
            for name in sorted(own):
                assert _has_name(words, name), (
                    'The use ' + line['id'] + ' on p/' + problem + '/ does not show the name "' + name
                    + '" that ' + fields[field]['prefLabel'] + ' gives the method')
            # A use shows the name its own field gives, so that each name is tied
            # to its field: a use listing every name ties none of them. The
            # method's shared name is the catalogue's own, not only another
            # field's, so a use may show it.
            shared = methods[method]['prefLabel']
            others = {name for (m, f), names in name_in.items() if m == method and f != field for name in names}
            others = {name for name in others - own if name.casefold() != shared.casefold()}
            rest = _blank(words, own | {fields[field]['prefLabel'], shared})
            wrong = sorted(name for name in others if _has_name(rest, name))
            assert not wrong, (
                'The use ' + line['id'] + ' on p/' + problem + '/ is in ' + fields[field]['prefLabel']
                + ' but shows names only other fields give the method: "' + '", "'.join(wrong) + '"')


def test_P1_N07_a_use_shows_the_years_of_its_earliest_and_latest_sources():
    """Given a recorded use with dated sources, when a user views it, then the
    dates of the earliest and latest recorded sources are shown."""
    sources = pp.records('sources')
    cases = []
    for line in pp.lines_of('used-in'):
        years = [sources[ev['source']].get('year') for ev in line['evidence']]
        if years and all(isinstance(y, int) for y in years):
            cases.append((line, min(years), max(years)))
    assert any(first != last for _, first, last in cases), (
        'The test set holds no use with sources of different years. The need cannot be tested without one.')

    for line, first, last in cases:
        page = pp.problem_page(line['problem'])
        where = 'p/' + line['problem'] + '/'
        methods = page.parts('method', method=line['method'])
        assert methods, where + ' has no method part for ' + line['method']
        pp.assert_shown(methods[0], 'The method part for ' + line['method'] + ' on ' + where)
        uses = methods[0].parts('use', line=line['id'], field=line['field'])
        assert uses, where + ' has no use part for line ' + line['id'] + ' under method ' + line['method']
        pp.assert_shown(uses[0], 'The use ' + line['id'] + ' on ' + where)
        dates = uses[0].parts('dates')
        assert dates, 'The use ' + line['id'] + ' on ' + where + ' has no dates part'
        pp.assert_shown(dates[0], 'The dates part of use ' + line['id'] + ' on ' + where)
        words = dates[0].text()
        assert str(first) in words, 'The dates of use ' + line['id'] + ' on ' + where + ' do not show the earliest year, ' + str(first) + ': "' + words + '"'
        assert str(last) in words, 'The dates of use ' + line['id'] + ' on ' + where + ' do not show the latest year, ' + str(last) + ': "' + words + '"'
        if first != last:
            assert words.index(str(first)) < words.index(str(last)), (
                'The dates of use ' + line['id'] + ' on ' + where + ' do not give the earliest year first, '
                'which the contract asks for: "' + words + '"')
