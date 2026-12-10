# The site, for the builders of slice 1

`praxlib build <records folder> <out folder> [--made-up]` writes the whole site as plain files. Build to `contracts/slice-1.md`; the look is `drawings/slice-1-pages.html`.

## Which file is whose

| File | Belongs to | What it writes |
|---|---|---|
| `home.py` | Find | `/`, the home page with the search box |
| `search.py` | Find | `/search/`, and the search that runs in the browser. Pagefind is added here |
| `method.py` | Method page | `/m/<id>/` for each method |
| `problem.py` | Problem page | `/p/<id>/` for each problem |
| `line.py` | Line page | `/l/<id>/` and `/l/<id>/v/<n>/` |
| `not_page.py` | What it refuses | `/not/` |
| `rules.py` | written in full; shared | `/rules/`: the owner's two rules, word for word. Link to one with `rules.rule_address('same-method')` |
| `names.py` | written in full; shared | `names.json`. Find reads it, and so do checks of the method page |
| `build.py`, `layout.py`, `addresses.py`, `style.css` | shared | see below |

Each page module has one function, `files(site)`, which yields `(address, text)` for every file it writes. Write only in your own module. If you need a new file of your own (a script for search, say), yield it from your module too, at an address from `addresses.py`.

## What the shared structure holds

`build.py` reads the records once, after `praxlib check` passes them, into one `Site`. Every page module gets the same one. Treat it as read-only.

- `site.methods`, `site.problems`, `site.fields`, `site.sources`, `site.lines`: `{id: record}`, in order of id. Records are the plain dicts their files hold.
- `site.made_up`: true when built with `--made-up`.
- `site.label(id)`: the shared name (`prefLabel`) of a method, a problem or a field.
- `site.record(id)`, `site.source(id)`: a record by its id.
- `site.method_lines(method_id, claim=None)`: a method's lines, all of them or those of one claim (`name`, `used-in`, `broader`, `explained-in` and so on).
- `site.problem_lines(problem_id, claim=None)`: a problem's lines. A `same-problem` line is listed under both its problems.
- `site.problem_methods(problem_id)`: each method with a `used-in` line for the problem, once, in order of shared name.
- `site.versions(line_id)`: each version, oldest first, with `n`, `date`, `author`, `reason`, `latest` and `statement` (the line as that version had it).

## The shared pieces

`layout.py` holds the one page shell, `page()`, with the menu and the "Made-up test records" mark, and the pieces more than one page writes: `source()`, `author()` and `author_words()`, `date()`, `checked()` with its `check()` parts, and `esc()` for every piece of text put in a page. `addresses.py` gives every address, every file and `link(from, to)` for every link inside the site. `style.css` is the one stylesheet, taken from the drawings.

**A shared piece is changed only by agreement between the builders, never copied.** If a piece does not do what your page needs, ask for the change; do not write your own version of it in your module. Two pages that write a source, an author or a date differently are what this layout is there to prevent.

## Not in the frame yet

Each page holds only its shell and its heading. Each builder fills in their own. These are left to them:

- A record with `replaced_by` set gets a page that says so and links to the other record (contract, section 2). Nothing sets it yet.
- Tiles and their colours (contract, "Words on pages"). `style.css` has the classes: `tile`, `sw`, and `aim-estimate`, `aim-calculate`, `aim-choose`, `aim-check`.
- Search and Pagefind, by the builder of Find.

`build/build.py` still builds the old one-page working site, and the workflow still uses it. This replaces it at the gate of slice 1, not before.
