# The site, for the builders of slice 1

`praxlib build <records folder> <out folder> [--made-up]` writes the whole site as plain files. Build to `contracts/slice-1.md`; the look is `drawings/slice-1-pages.html`.

## Which file is whose

| File | Belongs to | What it writes |
|---|---|---|
| `home.py` | Find | `/`, the home page with the search box |
| `search.py` | Find | `/search/`, the search that runs in the browser, and anything search needs once the pages are written (Pagefind), in its `after()` |
| `method.py` | Method page | `/m/<id>/` for each method. It calls `layout.method_refusals()` for the two refusals and writes none of their words itself |
| `problem.py` | Problem page | `/p/<id>/` for each problem |
| `line.py` | Line page | `/l/<id>/` and `/l/<id>/v/<n>/` |
| `not_page.py` | What it refuses | `/not/`, from `layout.not_refusals()` |
| The refusal pieces in `layout.py` (`METHOD_REFUSALS`, `method_refusals()`, `NOT_REFUSALS`, `not_refusal()`, `not_refusals()`) | What it refuses | Their words are fixed by the contract. Where each link on `/not/` goes is this builder's to choose |
| `rules.py` | written in full; shared | `/rules/`: the owner's two rules, word for word. Link to one with `rules.rule_address('same-method')` |
| `names.py` | written in full; shared | `names.json`. Find reads it, and so do checks of the method page |
| `build.py`, `layout.py` (apart from the refusals), `addresses.py`, `style.css` | shared | see below |

Each page module has `files(site)`, which yields `(address, text)` for every file it writes. It may also have `after(site, folder)`: `build.py` calls it once every file of the site is written into `folder`, before the new site is put in place, so Find can run its search tool there without changing `build.py`. Write only in your own module. A new file of your own (a script for search, say) is yielded from your module too, at an address from `addresses.py`.

## What the shared structure holds

`build.py` reads the records once, after `praxlib check` passes them, into one `Site`. Every page module gets the same one. Treat it as read-only.

- `site.methods`, `site.problems`, `site.fields`, `site.sources`, `site.lines`: `{id: record}`, in order of id. Records are the plain dicts their files hold.
- `site.made_up`: true when built with `--made-up`.
- `site.label(id)`: the shared name (`prefLabel`) of a method, a problem or a field.
- `site.record(id)`, `site.source(id)`: a record by its id.
- `site.replaced()`: `{id: the id it was merged into}` for every method and problem with `replaced_by` set.
- `site.method_lines(method_id, claim=None)`: the lines whose `method` is this method. With no claim, every one of those, in order of claim then id; with a claim (`name`, `used-in`, `broader`, `explained-in` and so on), those of that claim. It does not give the lines that name the method only as their other method.
- `site.method_lines_to(method_id, claim=None)`: the lines that link another method to this one from the other side, where this method is the line's `other`, `broader` or `on`.
- `site.method_links(method_id)`: every line linking this method to another, from either side, each with `line`, `kind`, `other` (the other method's id, worked out) and `this_is_method`.
- `site.link_other(line)`: the other method of a link line, from `other`, `broader` or `on`.
- `site.line_name(line)`: the name a line gives: `name`, or `other` on a `same-as` line. `names.py` uses it; so should every page that shows a recorded name.
- `site.years(wording)`: `(earliest, latest)` year of the sources of a line or of a version's `as_it_stood`, or `None`.
- `site.problem_lines(problem_id, claim=None)`: a problem's lines. A `same-problem` line is listed under both its problems.
- `site.problem_methods(problem_id)`: each method with a `used-in` line for the problem, once, in order of shared name.
- `site.narrower_problems(problem_id)`: the problems whose `broader` is this one.
- `site.versions(line_id)`: each version, oldest first, with `n`, `date`, `author`, `reason`, `latest` and `as_it_stood`: the line's keys as they stood in that version, in the shape of a version's `was` for every version, the latest too.

## The shared pieces

`layout.py` holds the one page shell, `page()`, with the menu and the "Made-up test records" mark, and the pieces more than one page writes, each to the contract and the drawings:

- `source()`, `author()` and `author_words()`, `date()` (a `<time datetime>`), `checked()` with its `check()` parts, `dates()` (earliest year first, one year when both are the same);
- `tile()` (a problem's takes its aim; a method's is coloured only when given the problem it is listed under), and `AIM_COLOURS`, the one place the colour of each of the nine aims is written: the build puts them into the stylesheet where `style.css` holds `/*__AIM_COLOURS__*/`, so write no colour of an aim anywhere else;
- `record_link()`, the link to a record's page, which goes first in a part that carries one;
- `replaced_notice()` for a record with `replaced_by`;
- the refusals (see the table above);
- `esc()` and `attrs()` for every piece of text put in a page.

`addresses.py` gives every address, every file and `link(from, to)` for every link inside the site. `style.css` is the one stylesheet, taken from the drawings.

**How a shared piece is changed.** A builder who needs a change to `layout.py`, `build.py`, `addresses.py` or `style.css` makes the smallest change that does it, in their own pull request, and says so at the top of that pull request. The coordinator merges those in order. Nobody copies a shared piece into their own file to change it there: two pages that write a source, an author or a date differently are what this layout is there to prevent.

## Not in the frame yet

Each page holds only its shell and its heading. Each builder fills in their own, including the notice on the page of a record with `replaced_by` (contract, section 2), which nothing sets yet, and the tiles. Search and Pagefind are Find's.

`build/build.py` still builds the old one-page working site, and the workflow still uses it. This replaces it at the gate of slice 1, not before.
