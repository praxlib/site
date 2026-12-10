"""Checks for Find, slice 1: P1-N01, P1-N02, P1-N04, P1-N19, P2-N01, and
P2-N03 (filed under the method page, but its test is a search).

Each check builds the site from checks/records/ with `praxlib build ...
--made-up`, serves it with Python's own file server and searches it at phone
size in Chromium, with Playwright for Python, as contracts/slice-1.md section 2
says. Parts of a page are found only by the `data-page` and `data-part` names
of section 3. Every record used is made up.
"""
import re
import tempfile

import pytest

import _find
from _find import records, result, results_shown, search, wait_for

PHONE = 'Pixel 5'


@pytest.fixture(scope='module')
def site():
    with tempfile.TemporaryDirectory() as out:
        trouble = None
        try:
            _find.build(out)
        except _find.BuildMissing as e:
            trouble = str(e)
        if trouble:
            pytest.fail(trouble, pytrace=False)
        base, server = _find.serve(out)
        yield base
        server.shutdown()


@pytest.fixture(scope='module')
def browser(site):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sync_playwright = None
    if sync_playwright is None:
        pytest.fail('Playwright for Python is not installed. Install the dev extras: pip install -e ".[dev]"',
                    pytrace=False)
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield p, b
        b.close()


@pytest.fixture
def page(browser):
    """A fresh phone-sized page: no account, no cookies, nothing stored."""
    p, b = browser
    context = b.new_context(**p.devices[PHONE])
    yield context.new_page()
    context.close()


def open_result(page, kind, id_):
    """Follow the link of one search result, and return the page it leads to."""
    item = page.locator('main[data-page="search"] ' + result(kind, id_)).first
    is_link = item.evaluate('e => e.tagName === "A" && e.hasAttribute("href")')
    (item if is_link else item.locator('a[href]').first).click()
    landed = 'main[data-page="' + ('method' if kind == 'method' else 'problem') + '"][data-id="' + id_ + '"]'
    assert wait_for(page, landed), ('Following the search result for ' + kind + ' ' + id_
                                    + ' did not lead to its page; it led to ' + page.url)


def test_P1_N01_a_field_s_own_name_finds_a_problem_recorded_in_another_field_s_terms(site, page):
    # p-jymb29 is recorded as "Guess tomorrow's tide", in harbour terms. The
    # made-up orchard field calls it "the swell guess" (line l-axaey5).
    problem, words, field = 'p-jymb29', 'the swell guess', 'f-yfhng4'
    field_name = records('fields')[field]['prefLabel']
    search(page, site, words)
    found = 'main[data-page="search"] ' + result('problem', problem)
    assert wait_for(page, found), ('Searching ' + repr(words) + ', the orchard field\'s name for problem ' + problem
                                   + ', did not return it. Results: ' + results_shown(page))
    # It must be found by the field's name, not only by a word shared with the shared name.
    item = page.locator(found).first
    matched = item.locator('[data-part="matched"]')
    assert matched.count() >= 1, ('The result for ' + problem + ' has no "matched" part saying which name '
                                  'matched, so it was not shown as found by ' + repr(words) + '.')
    said = matched.first.inner_text().lower()
    assert words in said, 'The "matched" part reads ' + repr(said) + ' and does not name ' + repr(words) + '.'
    assert field_name.lower() in said or item.get_attribute('data-field') == field, (
        'The result does not say that ' + field_name + ' uses the name ' + repr(words) + '.')


def test_P1_N02_a_plain_description_reaches_a_method_without_a_method_name(site, page):
    # p-hwn3hk, "Count the bells in a tower", is used by m-7hc4jb (line l-rcezff).
    problem = 'p-hwn3hk'
    words = records('problems')[problem]['prefLabel'].lower()
    methods = records('methods')
    method_names = {m['prefLabel'].lower() for m in methods.values()}
    method_names |= {l['name'].lower() for l in records('lines').values() if l['claim'] in ('name', 'same-as')}
    typed = ' ' + ' '.join(re.findall(r"[\w']+", words)) + ' '
    for name in method_names:
        assert ' ' + name + ' ' not in typed, 'The words searched hold the method name ' + repr(name) + '.'

    search(page, site, words)
    assert wait_for(page, 'main[data-page="search"] ' + result('problem', problem)), (
        'Searching the plain description ' + repr(words) + ' did not return problem ' + problem
        + '. Results: ' + results_shown(page))
    open_result(page, 'problem', problem)

    listed = page.locator('main[data-page="problem"] [data-part="method"]')
    ids = [listed.nth(i).get_attribute('data-method') for i in range(listed.count())]
    known = [i for i in ids if i in methods]
    assert known, 'The page of problem ' + problem + ' lists no recorded method. It lists: ' + repr(ids)
    target = known[0]
    part = page.locator('main[data-page="problem"] [data-part="method"][data-method="' + target + '"]').first
    links = part.locator('a[href]')
    assert links.count() >= 1, 'The method ' + target + ' listed on the problem page has no link to follow.'
    links.first.click()
    assert wait_for(page, 'main[data-page="method"][data-id="' + target + '"]'), (
        'Following method ' + target + ' from the problem page did not reach its page; it reached ' + page.url)


def test_P1_N04_no_exact_match_shows_nearby_problems_or_says_nothing_near(site, page):
    problems = records('problems')

    # 1. "tide forecast" names no problem, but shares "tide" with p-jymb29,
    #    whose broader problem is p-kzjm2k.
    words = 'tide forecast'
    sharing = 'p-jymb29'
    broader = problems[sharing]['broader']
    search(page, site, words)
    nearby = 'main[data-page="search"] [data-part="nearby"]'
    assert wait_for(page, nearby), ('Searching ' + repr(words) + ' matches no problem exactly, but the page shows '
                                    'no "nearby" part. Results: ' + results_shown(page))
    for want in (sharing, broader):
        assert wait_for(page, nearby + ' ' + result('problem', want)), (
            'Searching ' + repr(words) + ' did not show ' + want + ' among the nearby problems ('
            + ('it shares the word "tide"' if want == sharing else 'it is the broader problem of ' + sharing) + ').')
    assert page.locator(nearby).first.is_visible(), 'The "nearby" part is on the page but not visible.'

    # 2. Words that share nothing with any record: the page says plainly that nothing near was found.
    words = 'zebra migration'
    search(page, site, words)
    none = page.locator('main[data-page="search"] [data-part="none"]')
    assert none.count() >= 1, ('Searching ' + repr(words) + ', which shares no word with any record, shows no '
                               '"none" part. Results: ' + results_shown(page))
    assert none.first.is_visible() and none.first.inner_text().strip(), (
        'The "none" part is there but says nothing a reader can see.')


def test_P1_N19_with_no_account_search_and_open_a_method_and_see_every_line_and_source_link(site, page):
    # m-2npvex has three names, two uses, two links to methods and two outside explanations.
    method, words = 'm-2npvex', 'tide smoothing'
    sources = records('sources')
    shown_claims = {'name', 'same-as', 'used-in', 'broader', 'built-on', 'variant-of', 'agrees-with', 'explained-in'}
    lines = [l for l in records('lines').values() if l.get('method') == method and l['claim'] in shown_claims]
    assert len(lines) == 9, 'The test records changed: expected 9 lines about ' + method + ', found ' + str(len(lines))

    # The page is a fresh browser context: no account, no cookies, nothing paid.
    search(page, site, words)
    assert wait_for(page, 'main[data-page="search"] ' + result('method', method)), (
        'Searching ' + repr(words) + ' did not return method ' + method + '. Results: ' + results_shown(page))
    open_result(page, 'method', method)
    main = 'main[data-page="method"][data-id="' + method + '"]'

    assert page.locator('input[type="password"]').count() == 0, 'The method page asks for a password.'
    missing = []
    for line in lines:
        part = page.locator(main + ' [data-line="' + line['id'] + '"]')
        if part.count() == 0 or not part.first.is_visible():
            missing.append(line['id'] + ' (' + line['claim'] + '): not visible')
            continue
        for ev in line['evidence']:
            link = sources[ev['source']]['link']
            a = part.first.locator('a[href="' + link + '"]')
            if a.count() == 0 or not a.first.is_visible():
                missing.append(line['id'] + ': no visible link to source ' + ev['source'] + ' (' + link + ')')
    source_links = page.locator(main + ' [data-part="source"] a[href]')
    for i in range(source_links.count()):
        if not source_links.nth(i).is_visible():
            missing.append('source link ' + str(source_links.nth(i).get_attribute('href')) + ' is hidden')
    assert not missing, 'On the method page, with no account: ' + '; '.join(missing)


def test_P2_N01_an_abbreviation_or_a_one_letter_slip_finds_the_method(site, page):
    tries = [
        # A short form recorded as a name (line l-r3gapf) of m-2npvex.
        ('TS', 'm-2npvex', 'its recorded short form'),
        # The first letters of the words of a recorded name, "ripple averaging" (line l-79xh2f).
        ('RA', 'm-2npvex', 'the first letters of its name "ripple averaging"'),
        # One-letter slips of "smoothing", the name of m-926mda.
        ('smoothimg', 'm-926mda', 'one letter wrong in "smoothing"'),
        ('smoothng', 'm-926mda', 'one letter missing from "smoothing"'),
        ('smoothinng', 'm-926mda', 'one letter added to "smoothing"'),
    ]
    failed = []
    for words, method, how in tries:
        search(page, site, words)
        if not wait_for(page, 'main[data-page="search"] ' + result('method', method)):
            failed.append(repr(words) + ' (' + how + ') did not find ' + method + '; results: ' + results_shown(page))
    assert not failed, 'Searching ' + ' | '.join(failed)


def test_P2_N03_a_name_recorded_for_two_methods_shows_both_with_fields_and_states_the_clash(site, page):
    # "bell order" names m-dc3b9x in the harbour field (l-55p4kk) and m-hrks7k in the bell field (l-c5jzhz).
    words = 'bell order'
    fields = records('fields')
    both = {'m-dc3b9x': 'f-7rxe36', 'm-hrks7k': 'f-sxb46g'}
    search(page, site, words)
    clash = 'main[data-page="search"] [data-part="clash"]'
    assert wait_for(page, clash), ('Searching ' + repr(words) + ', a name recorded for two methods, shows no '
                                   '"clash" part. Results: ' + results_shown(page))
    box = page.locator(clash).first
    assert box.is_visible(), 'The "clash" part is on the page but not visible.'
    for method, field in both.items():
        sel = result('method', method) + '[data-field="' + field + '"]'
        assert wait_for(page, clash + ' ' + sel), (
            'The clash does not show method ' + method + ' with its field ' + field + '. Results: ' + results_shown(page))
        item = box.locator(sel).first
        assert item.is_visible(), 'The result for ' + method + ' in the clash is not visible.'
        name = fields[field]['prefLabel']
        assert name.lower() in item.inner_text().lower(), (
            'The result for ' + method + ' does not show its field, ' + name + ', in words a reader can see.')
    # The clash must be stated in words, beyond the two results themselves.
    stated = box.evaluate(
        'e => { const c = e.cloneNode(true); c.querySelectorAll(\'[data-part="result"]\').forEach(r => r.remove());'
        ' return c.textContent.trim(); }')
    assert stated, 'The "clash" part holds the two results but no words stating that the name clashes.'
