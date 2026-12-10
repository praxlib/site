# Slice 1 contract: Read

Agreed by the owner on 9 December 2026, with his changes worked in. He agreed the page drawings on 10 December 2026, with two changes, and raised no objection to the details then in section 9. He has not read those added later that day, which section 9 lists apart. Build to it. Do not change it.

Slice 1 covers the 44 needs that `requirements/needs.json` lists under slice 1, in five capabilities: Find, Method page, Problem page, Line page and What it refuses. It replaces the one-page working site with a page for each method, each problem and each line, plus search. It has no server.

## 1. Record shapes

Everything not named here stays as it is.

### Every kind of record

- `made_up`: optional. `true` marks a record made up for a test. See "Made-up records".

### Method and problem

- `replaced_by`: optional. `null`, or the id of the record this one was merged into. Reserved. Nothing in slice 1 sets it.

A problem's own file changes in no other way. The name a field uses for a problem, and the statement that two problems are the same, are lines.

### Line

Removed: `state`. The older keys `runs`, `quote_found` and `reviewed_by` inside `evidence` stay in the shape, empty, and no page in slice 1 reads them. The `checks` list is the one place a page looks for what has checked a line.

Added, all required:

| Key | Holds |
|---|---|
| `author` | `{"kind", "tool", "model", "note", "name"}`. `kind` is `ai-run`, `person-with-ai` (a person handing in work their own AI did) or `person-in-field`. The others are text or `null` |
| `written` | The date the line was written, as `2026-12-09` |
| `entered` | The date the line entered the records, in the same form |
| `versions` | A list, oldest first, never empty. Each entry has `n` (1, 2, 3 and so on), `date`, `author` (as above) and `reason` (`null` for the first). The last entry describes the line as it stands. Each earlier entry also has `was`: the line as it then stood, which is every key except `id`, `slug`, `author`, `written`, `entered`, `versions`, `checks` and `reports`. It includes `evidence`, so the source that wording rested on is kept |
| `checks` | A list, empty when nothing has checked the line. Each entry has `kind`, `date`, `by` (an author, or `null`) and `note`. `kind` is `ai-runs-agree`, `source-words-found`, `person-in-field` or `kept-after-challenge`. Nothing sets `source-words-found` yet |
| `reports` | A list, empty on every real line. Each entry has `kind` (`unclear` or `wrong`), `date` and `reason`. Making a report arrives in slice 4 |

Every seed line gets: `author` of kind `ai-run`, tool `Claude`, model `null`, note `in a planning session`, name `null`; `written` and `entered` of `2026-12-09`; one version; no checks; no reports.

Three new values of `claim`:

| `claim` | Keys | Says |
|---|---|---|
| `problem-name` | `problem`, `field`, `name` | This field calls this problem by this name |
| `same-problem` | `problem`, `other` (a problem id) | These two recorded problems are the same |
| `used-with` | `method`, `with` (a list of one or more method ids), `problem`, `field` | These methods were used together on this problem in this field |

Each carries `evidence` like any other line. `used-with` is the shape only: no page shows it in slice 1. The older `combined_with` note inside `evidence` stays as it is, and nothing turns one into the other.

### What stays empty

`quote`, `conditions_as_written`, `limits_as_written`, `adds_as_written` and `changed_as_written` hold no value. `name_as_written`, `field_as_written` and `combined_with_as_written` may hold up to six words. A source's title, authors and venue identify it and sit outside that rule.

### Made-up records

- Any record may carry `"made_up": true`. `praxlib check` fails a made-up record unless it is run with `--made-up`.
- The test set is in `checks/records/`. Every record in it is made up. It is written with the shapes, in the first piece of work of the slice (section 6). A check writer adds to it only when a need cannot be tested without more. It holds at least:
  - a line with two versions, a line by a person in the field, a line by a person with AI, a line with a report, and a line with each kind of check;
  - two problems linked as the same, a problem with a broader problem, and a problem with four methods, two of them recorded as variants of each other;
  - a method with three names in three fields, one of them a short form; one name recorded for two methods; a problem named differently by two fields;
  - a method used for problems in two fields, with a limit recorded on one use, and a use with two sources of different years;
  - a method with links of two kinds; a method with two outside explanations under different names, and a method with none.
- The scale set is generated, never stored: `python tools/scale.py <folder> [lines]` writes about 100,000 made-up lines by default, some with several versions.
- The build refuses made-up records unless run with `--made-up`. It then marks every page "Made-up test records".

## 2. The build

`praxlib build <records folder> <out folder>` writes the whole site as plain files. It replaces `build/build.py` when slice 1 passes its gate.

| Address | File | Page |
|---|---|---|
| `/` | `index.html` | Home, with the search box |
| `/search/?q=…` | `search/index.html` | Search results |
| `/m/<id>/` | `m/<id>/index.html` | One method |
| `/p/<id>/` | `p/<id>/index.html` | One problem |
| `/l/<id>/` | `l/<id>/index.html` | One line, as it stands |
| `/l/<id>/v/<n>/` | `l/<id>/v/<n>/index.html` | One version of a line. It never changes once written |
| `/not/` | `not/index.html` | What praxlib does not do |
| `/rules/` | `rules/index.html` | The written rules |
| | `names.json` | Every recorded name |

- A record with `replaced_by` set gets a page that says so and links to the other record.
- Every page reads in full with scripts off, apart from search.
- Every page is laid out for a phone first.
- `names.json` is a list of `{"name", "kind", "id", "field", "line"}`: every label and recorded name of every method and problem, with the field that uses it (or `null`) and the line that says so (or `null`).
- Search runs in the reader's browser. It uses `names.json` for names and Pagefind, a search tool that needs no server, for the words on pages.
  - A name matches exactly when it equals the words typed, ignoring capitals, hyphens and spacing.
  - A short form is found when it is recorded as a name, or when it is the first letters of the words of a recorded name.
  - A slip of one letter (one letter wrong, missing or added) still finds a name of four letters or more.
  - When no problem matches exactly, the nearby problems are those that share a word with what was typed, and the broader problem of each. Words of three letters or fewer do not count. When there are none, the page says that nothing near was found.
- A check of search serves the built folder from the same machine with Python's own file server, and opens it in a browser at phone size with Playwright for Python. That file server is part of the check, not of the site. Playwright for Python joins the `dev` extras in `pyproject.toml`.

## 3. What each page shows, and how a check finds it

Each page has `<main data-page="…" data-id="…">`. Each part below is an element with `data-part="…"`. Where a part stands for a record, it carries that record's id in the attribute shown. A `source` part always holds a link to the source and its `where`. That link's address is the source record's `link`, letter for letter.

The shared name of a method, a problem or a field is its record's `prefLabel`. A part that carries the id of a method, a problem or a field in one of its attributes shows that record's shared name. A page may set a name in other capitals, so a check compares names without regard to capitals. A `link` on a method page, a `same-problem`, a `method` on a problem page and a search `result` each hold a link to the page of the record they carry, and it is the first link in the part. The part may itself be that link. An `explanation` part's link is the address in its source record's `link`, letter for letter.

A link inside the site may be given as a full path, such as `/m/<id>/`, or as a path from the page it is on, such as `../<id>/`. Either may end in `index.html`.

Every part is shown to the reader. It holds words, and it is not hidden. Hidden means that the part, or any element it sits inside, has a `hidden` attribute, `aria-hidden="true"` or a `style` attribute that hides it, or is a closed `<details>`, a `<template>` or a `<noscript>`.

A date is given in a `<time>` whose `datetime` is the date as `2026-12-09`. The words shown inside it are for the builder to choose. The years in a `dates` part are plain years, not in a `<time>`.

### Method page (`data-page="method"`)

| Part | Attributes | Shows |
|---|---|---|
| `name` | `data-line`, `data-field` | One name, from a `name` or `same-as` line: its field, a `source`, the line's `author` and `written` date |
| `rule` | `data-rule="same-method"` | A link to the rule for two names being one method, beside the names |
| `use` | `data-line`, `data-field`, `data-problem` | One use. Inside it, each a part: `outcome`; a `limit` for each `limits_plain` and `conditions_plain`; a `source` for each source; `checked`; and `dates`, the earliest and latest year of its sources, which are the same year when it has one source. The earliest year comes first. `checked` holds a `check` with `data-kind` for each check, or the words for a line with no check when there is none |
| `link` | `data-line`, `data-kind`, `data-method` | One link to another method, a `source`. `data-kind` is the line's `claim`: `broader`, `built-on`, `variant-of` or `agrees-with` |
| `explanation` | `data-line`, `data-name`, `data-field` | One outside link, with the name it uses and that name's field |
| `no-explanation` | | Present when no explanation is linked |
| `refusal` | `data-refusal` | `explains` and `judges`, beside the outside links. The words of each are fixed, as the owner saw them in the drawings, with nothing added. `explains`: "praxlib does not explain how a method works. It links to places that do." `judges`: "praxlib does not say whether a method will work for your problem." Inside `<main>`, apart from any menu, the page holds a link to `/not/`: beside the two parts as drawn, or among their words |

### Problem page (`data-page="problem"`)

| Part | Attributes | Shows |
|---|---|---|
| `given`, `wanted` | | The problem |
| `same-problem` | `data-line`, `data-problem` | A problem recorded as the same, a `source`. It is on the page of each of the two problems, and `data-problem` is the other one |
| `method` | `data-method` | One recorded method. Every one is listed, once, in no ranked order, and no other |
| `use` inside `method` | `data-line`, `data-field` | A field that uses it, with the `name` that field gives the method and no name that only another field gives it, and `dates` as on the method page |
| `link` | `data-line`, `data-kind`, `data-method`, `data-other` | A link between two methods listed on the page. It shows the shared names of both. `data-method` is the line's `method`. `data-other` is the other method the line names: its `other`, `broader` or `on` |

### Line page and version page (`data-page="line"` or `"version"`)

| Part | Attributes | Shows |
|---|---|---|
| `statement` | | The line in one plain sentence |
| `source` | `data-source` | Each source and the place in it |
| `author` | `data-kind` | Who or what wrote it. On a line page this is the line's own `author`. Each `version` part shows the author of that wording. The owner has been asked whether the top of a line page should show the author of the wording as it stands instead; until he answers, it is as written here |
| `written`, `entered` | | Each date, in a `<time>` |
| `checked` | | Holds a `check` (`data-kind`) for each check, or `none` |
| `reports` | | Holds a `report` (`data-kind`) for each report, or `none` with the words that reporting is not open yet |
| `version` | `data-n` | Each version: `author`, a `<time>`, `reason` (why it replaced the one before, itself a part, and absent from the first version), its `source`, and a link to its page |
| `replaced` | | On the page of a version that is no longer the latest: the date and reason it was replaced, and a link to the line as it stands |
| `rule` | `data-rule="source-words"` | The rule shown in place of the source's words |

A version page shows the statement, sources and author of that version, and the same list of `version` parts. A line's reports stand for "reported or voted down" in the needs: the two kinds are the two reactions of ruling 7.

### Search (`data-page="search"`)

| Part | Attributes | Shows |
|---|---|---|
| `result` | `data-kind`, `data-id`, `data-field` | One method or problem found. When it matched on a name that is not its shared name, it says which name matched and which field uses it, in words, in a `matched` part |
| `clash` | | Present when one name is recorded for more than one method. Each is a `result` with its field, inside the `clash` part. The part also says in words that the name is used for more than one method |
| `nearby` | | Broader or related problems, each a `result`, when nothing matches exactly |
| `none` | | The plain statement that nothing near was found |

### What it refuses (`data-page="not"`)

One `refusal` part for each, with `data-refusal`. Each points somewhere useful. The words of each are fixed by the table and nothing is added to them: "praxlib does not", then the words in the second column, then a full stop. So `sells` reads "praxlib does not sell placement." Some or all of those words are its link, and it has one link. Anything more the page says sits outside the `refusal` part.

| `data-refusal` | Says praxlib does not | Needs |
|---|---|---|
| `explains` | write explanations of methods. It links to them, and takes a link in place of one | P1-N17, P2-N06, P8-N18, P9-N20 |
| `judges` | say whether a method suits a case, or whether a candidate is worth pursuing. It shows recorded uses, reasons and checks | P1-N14, P3-N15 |
| `ranks` | rank names, versions or fields | P2-N12 |
| `rates` | rate a method as good or bad | P7-N08 |
| `sells` | sell placement | P10-N14 |
| `covers` | show all new work in a field, only what is recorded here | P4-N18 |

The `rates` refusal must not state reactions on lines as decided: they rest on proposed rulings. In slice 1 it says nothing about them at all, which follows from its words being fixed.

### Rules (`data-page="rules"`)

Two `rule` parts, in the owner's words:

- `data-rule="source-words"`: "praxlib does not show a source's own words yet. Whether it can is waiting on advice about reusing other people's text. Until then every line names its source and the place in it, so you can check it there."
- `data-rule="same-method"`: "Two names are recorded as one method when a source says so or a person in the field confirms it. A dispute is settled by a source. Where sources disagree, both are shown and praxlib does not pick one."

### Words on pages

- The author of a seed line reads "AI run: Claude, in a planning session. Model not recorded." In general: "AI run: <tool>, <note>. Model: <model>.", "A person in the field: <name>." and "A person with AI: <name>, using <tool>." A missing model reads "Model not recorded." A missing tool or name reads "not recorded" in its place. A missing note is left out, with its comma.
- A line with no checks carries a mark and the words "Nothing has checked this line yet." Where a page lists lines and none of them has a check, each keeps its mark and its words shorten to "Not checked yet". A line's own page keeps the full sentence.
- A tile is the small square that stands for a method or a problem. Its colour is the aim of a problem. A problem's tile takes its own aim. A method's tile is coloured only where the method is listed under a problem, and takes that problem's aim. On its own page, in search results and in lists of links, a method's tile has no colour, because one method can serve problems with different aims.
- The drawings the owner agreed are in `drawings/slice-1-pages.html`. They fix the look: colours, type, spacing, tiles and the order of things on a page. This contract fixes the parts. Where the two differ, this contract holds. The words searched for in the drawings are examples.
- No page states a proposed ruling as the owner's decision. `requirements/rulings.json` gives each ruling's status.

## 4. Calls a server answers

None.

## 5. Needs met in part

| Need | What slice 1 does | What waits |
|---|---|---|
| P2-N16 | Shows the owner's rule in place of the source's words | Advice on reusing other people's text |
| P3-N10 | Shows what has checked each use | Pairings, in slice 2 |
| P4-N18 | States it on `/not/` | The list of changes, in slice 5 |
| P1-N16 | Not built | Ruling 19: not in a first version |
| P3-N15 | States it on `/not/` | Candidates, in slice 2 |
| P9-N20 | States it on `/not/` | Adding anything, in slice 3 |
| P8-N18 | States it on `/not/` | There is no server to reply |
| P7-N08 | States on `/not/` that praxlib does not rate methods | Reactions on lines, in slice 4 |
| P2-N09, P1-N07 | Shows the earliest and latest year | Sources record a year, not a full date |

## 6. The order of work

1. Shapes and records: the shapes of section 1, the checker's rules for them, the seed records moved to the new shape, the test set and the scale script. One builder, under the builder brief. It meets no need by itself, so its brief names section 1 where a brief names needs, and the tests it adds to `tests/` where a brief names checks.
2. Checks: one check writer for each of the five capabilities.
3. Pages: one builder for each of the five capabilities, after the owner has seen the drawings.

## 7. Before the gate


- The owner sees drawings of four page kinds at phone size before any page is built: search results, the method page, the problem page and the line page. They keep the look of the earlier screens, which are in `handover/legacy/screens` on the `handover` branch. Shapes, records and checks do not wait for the drawings.
- The scale set is built and measured: build time, the size of the search files, and the number of files. The owner's build plan, a document kept outside this repository, names Cloudflare as the host and gives its caps as 20,000 files a site on the free plan and 100,000 on the paid plan, and a page for each version of each line adds to the count. The report says how many lines and versions fit under each cap. What to do about it is the owner's call at the gate.

## 8. Rulings this rests on

Agreed: 19 (no suggested starting point in a first version). Agreed for now: 9 (source words), 10 (checks), 11 (versions), 12 (ids and merges). Proposed, and built on without being stated as decided: 5 (reading asks nothing), 7 (the two kinds of report).

## 9. Added since the owner agreed

The owner first agreed the record shapes of section 1 as far as his changes A to D and answers 1, 2, 5 and 6 go, the three new kinds of line that the draft he read listed, the eight addresses, that there is no server, the two rules in his words, the drawings and the scale measure. Everything in the lists that follow, up to the heading "Added on 10 December 2026, which the owner has not yet read", was added afterwards to close gaps that reviews found. On 10 December 2026 he read those lists and raised no objection. He has not read what stands under that heading.

He added one note for later: `combined_with` and `used-with` hold the same fact in two places. Before the pages for combinations are built, one is to be picked as the record and the other derived from it. Slice 1 does not do this.

Record shapes:
- The author kind `person-with-ai`, and the `name` key on an author.
- `replaced_by` and `made_up` being optional keys.
- Which keys `was` holds.
- `combined_with` staying as it is beside `used-with`.
- The `made_up` mark, the `--made-up` options and the words "Made-up test records" on pages built from them.
- What the test set must hold, and the scale set having lines with several versions.

Search:
- That it runs in the reader's browser, on `names.json` and Pagefind.
- How it decides an exact match, a short form, a slip of one letter and a nearby problem.
- That a check of it uses a file server on the same machine and Playwright for Python.

Pages:
- Every `data-` name in section 3, by which a check finds a part of a page.
- The link to the same-method rule on the method page, and the author and date beside each name.
- What a version page shows, and its `replaced` part.
- The `dates` part, which shows years because a source records a year and no fuller date.
- The wording of the author line for authors other than the seed lines' author.
- The table of refusals, and that the `rates` refusal must not state reactions as decided.

Readings of needs:
- That a line's reports stand for "reported or voted down" in P1-N12. This leans on ruling 7, which is proposed.
- The six needs added to section 5 as met in part.

Process:
- The order of work in section 6.
- Naming Cloudflare and its paid-plan cap in section 7. The owner spoke of the cap of 20,000.

### Added on 10 December 2026, which the owner has not yet read

Reviewers of the checks showed that the contract named the parts of a page but in places not what they hold, so a check could pass a wrong page or fail a right one. These were added to close that. The owner has not read this list.

- A `source` part's link, and an `explanation` part's link, is the source record's `link`, letter for letter.
- What a shared name is. That a part shows the shared name of each method, problem or field whose id it carries, and that capitals are not compared.
- Which parts link to the page of their record, and that this link comes first.
- The two ways a link inside the site may be given.
- That every part is shown, holds words and is not hidden.
- The form of a date.
- That a missing note is left out of the author's words.
- Earliest year first in a `dates` part.
- `check` parts inside `checked` on the method page.
- The words of the two refusals on a method page, taken from the drawings the owner agreed, with a link to `/not/` inside `<main>`, beside them or among their words.
- That a problem page's `link` shows both names, and which method is `data-method` and which `data-other`.
- That a `same-problem` part is on both problems' pages; that each method is listed once and no other; that a `use` shows no name only another field gives.
- That a line page's `author` is the line's own. This one waits on the owner's answer.
- That `reason` is a part, absent from the first version.
- That the words of each refusal on `/not/` are fixed by the table with nothing added, and that it has one link among those words.
- That the `rates` refusal says nothing about reactions in slice 1.
- That the results of a clash sit inside the `clash` part, which also says in words that the name is used for more than one method.
- That a `matched` part names the field in words.
