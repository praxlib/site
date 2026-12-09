# Slice 1 contract: Read

Agreed by the owner on 9 December 2026, with his changes worked in. Build to it. Do not change it. A change to it is a new ruling.

Slice 1 covers the 44 needs that `requirements/needs.json` lists under slice 1, in five capabilities: Find, Method page, Problem page, Line page and What it refuses. It replaces the one-page working site with a page for each method, each problem and each line, plus search. It has no server.

## 1. Record shapes

Fields and sources keep their shape. Everything not named here stays as it is.

### Method and problem

- `replaced_by`: `null`, or the id of the record this one was merged into. Reserved. Nothing in slice 1 sets it.

A problem's own file changes in no other way. The name a field uses for a problem, and the statement that two problems are the same, are lines.

### Line

Removed: `state`.

Added, all required:

| Key | Holds |
|---|---|
| `author` | `{"kind", "tool", "model", "note", "name"}`. `kind` is `ai-run`, `person-with-ai` or `person-in-field`. The others are text or `null` |
| `written` | The date the line was written, as `2026-12-09` |
| `entered` | The date the line entered the records, in the same form |
| `versions` | A list, oldest first, never empty. Each entry has `n` (1, 2, 3 and so on), `date`, `author` (as above) and `reason` (`null` for the first). The last entry describes the line as it stands. Each earlier entry also has `was`: every key of the line's statement as it then stood, with its `evidence`, so the source that wording rested on is kept |
| `checks` | A list, empty when nothing has checked the line. Each entry has `kind`, `date`, `by` (an author, or `null`) and `note`. `kind` is `ai-runs-agree`, `source-words-found`, `person-in-field` or `kept-after-challenge`. Nothing sets `source-words-found` yet |
| `reports` | A list, empty on every real line. Each entry has `kind` (`unclear` or `wrong`), `date` and `reason`. Making a report arrives in slice 4 |

Every seed line gets: `author` of kind `ai-run`, tool `Claude`, model `null`, note `in a planning session`; `written` and `entered` of `2026-12-09`; one version; no checks; no reports.

Three new values of `claim`:

| `claim` | Keys | Says |
|---|---|---|
| `problem-name` | `problem`, `field`, `name` | This field calls this problem by this name |
| `same-problem` | `problem`, `other` (a problem id) | These two recorded problems are the same |
| `used-with` | `method`, `with` (a list of one or more method ids), `problem`, `field` | These methods were used together on this problem in this field |

Each carries `evidence` like any other line. `used-with` is the shape only: no page shows it in slice 1.

### What stays empty

`quote`, `conditions_as_written`, `limits_as_written`, `adds_as_written` and `changed_as_written` hold no value. `name_as_written`, `field_as_written` and `combined_with_as_written` may hold up to six words. A source's title, authors and venue identify it and sit outside that rule.

### Made-up records

- Any record may carry `"made_up": true`. `praxlib check` fails a made-up record unless it is run with `--made-up`.
- The test set is in `checks/records/`. Every record in it is made up. It holds at least: a line with two versions, a line by a person in the field, a line with a report, a line with each kind of check, two problems linked as the same, a problem with four methods, a method with three names in three fields, and one name recorded for two methods.
- The scale set is generated, never stored: `python tools/scale.py <folder> [lines]` writes about 100,000 made-up lines by default.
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
- Search uses `names.json` for names, short forms and slips of one letter, and Pagefind for the words on pages.

## 3. What each page shows, and how a check finds it

Each page has `<main data-page="…" data-id="…">`. Each part below is an element with `data-part="…"`. Where a part stands for a record, it carries that record's id in the attribute shown. A `source` part always holds a link to the source and its `where`.

### Method page (`data-page="method"`)

| Part | Attributes | Shows |
|---|---|---|
| `name` | `data-line`, `data-field` | One name, its field, a `source` |
| `use` | `data-line`, `data-field`, `data-problem` | One use, with `outcome`, any `limit`, a `source`, `checked` |
| `link` | `data-line`, `data-kind`, `data-method` | One link to another method, a `source` |
| `explanation` | `data-line` | One outside link, with the name it uses |
| `no-explanation` | | Present when no explanation is linked |
| `refusal` | `data-refusal` | `explains` and `judges`, beside the outside links |

### Problem page (`data-page="problem"`)

| Part | Attributes | Shows |
|---|---|---|
| `given`, `wanted` | | The problem |
| `same-problem` | `data-line`, `data-problem` | A problem recorded as the same, a `source` |
| `method` | `data-method` | One recorded method. Every one is listed, in no ranked order |
| `use` inside `method` | `data-line`, `data-field` | A field that uses it, with the `name` that field gives the method |
| `link` | `data-line`, `data-kind`, `data-method`, `data-other` | A link between two methods listed on the page |

### Line page and version page (`data-page="line"` or `"version"`)

| Part | Attributes | Shows |
|---|---|---|
| `statement` | | The line in one plain sentence |
| `source` | `data-source` | Each source and the place in it |
| `author` | `data-kind` | Who or what wrote it |
| `written`, `entered` | | Each date, in a `<time>` |
| `checked` | | Holds a `check` (`data-kind`) for each check, or `none` |
| `reports` | | Holds a `report` (`data-kind`) for each report, or `none` with the words that reporting is not open yet |
| `version` | `data-n` | Each version: `author`, a `<time>`, `reason`, its `source`, and a link to its page |
| `rule` | `data-rule="source-words"` | The rule shown in place of the source's words |

### Search (`data-page="search"`)

| Part | Attributes | Shows |
|---|---|---|
| `result` | `data-kind`, `data-id` | One method or problem found |
| `clash` | | Present when one name is recorded for more than one method. Each is a `result` with its field |
| `nearby` | | Broader or related problems, each a `result`, when nothing matches exactly |
| `none` | | The plain statement that nothing near was found |

### What it refuses (`data-page="not"`)

One `refusal` part for each, with `data-refusal`: `explains`, `judges`, `ranks`, `rates`, `sells`, `covers`. Each points somewhere useful.

### Rules (`data-page="rules"`)

Two `rule` parts, in the owner's words:

- `data-rule="source-words"`: "praxlib does not show a source's own words yet. Whether it can is waiting on advice about reusing other people's text. Until then every line names its source and the place in it, so you can check it there."
- `data-rule="same-method"`: "Two names are recorded as one method when a source says so or a person in the field confirms it. A dispute is settled by a source. Where sources disagree, both are shown and praxlib does not pick one."

### Words on pages

- The author of a seed line reads "AI run: Claude, in a planning session. Model not recorded."
- A line with no checks reads "Nothing has checked this line yet."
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

## 6. Before the gate

- The owner sees drawings of the four page kinds at phone size before any page is built.
- The scale set is built and measured: build time, the size of the search files, and the number of files against the host's cap of 20,000 on its free plan.

## 7. Rulings this rests on

Agreed for now: 9 (source words), 10 (checks), 11 (versions), 12 (ids and merges). Proposed, and built on without being stated as decided: 5 (reading asks nothing), 7 (the two kinds of report).
