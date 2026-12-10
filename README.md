# praxlib site

praxlib is a public map of which methods are used in which fields, and for which problems, under one shared list of methods.

This repository is the code. It turns the [praxlib records](https://github.com/praxlib/records) into a website, checks every change, and will later take contributions.

## Status

Setup. There is no public address yet.

## Roadmap

Three stages. Each ends in something other people can use. No dates are set.

A line, below, is one statement in the map, such as "this method is used for this problem in this field". Each line has its own source.

| Stage | What it adds | Ends when |
|---|---|---|
| A. Read-only | Finding a method or a problem in any field's words. A page for each method, each problem and each line. Blanks that say whether anyone looked. The whole map as a download | Anyone can find, read, download and cite |
| B. Add | Accounts. Small jobs people hand to their own AI. Edits by people in the field. Two reactions, "unclear" and "wrong". A check of every challenged line against its source | It opens to outside contributors |
| C. Run | A short queue for the maintainer, with every decision and rule on record. Following a method, a field or a problem | The first version is complete |

Parts of every stage rest on questions that are still open, so the details may change.

## How a change gets in

Everything the site must do is written as a need with a pass-or-fail test. There are 190. A change merges when its checks pass and no earlier check breaks.

Something that no need covers is written down and decided before the next piece of work starts. It is not built on the way.

## Build the working site

The working site is one page, made before the design was settled. It needs Python 3 and a copy of [praxlib/records](https://github.com/praxlib/records) beside this one.

```
python -I build/build.py ../records build/site_template.html out/index.html
```

It should report 30 claims and 35 evidence entries. The files call a line a "claim".

## Check the records

The record checker is the `praxlib` package in `src/`. It is not yet on PyPI. From this folder:

```
python -m pip install -e ".[dev]"
praxlib check ../records
praxlib check ../records/lines/<one file>
```

A file is checked against the shape for its kind. A folder is checked whole: every shape, every pointer from one record to another, and the list of ids given.

- `src/praxlib/shapes/` holds the shape every record must have, one file for each kind.
- `python -m praxlib.ids <records folder> <kind>` gives out a new id.
- `python tools/gate.py 1` prints the gate report for slice 1: each must-have need with pass, fail or "no check yet". Add `--all` to see every need. It ends with 0 when every must-have passes, 1 when one does not, and 2 when the checks could not all be run.

## Run the tests

`praxlib build` runs Pagefind, the search tool, and stops without it, so the tests in `tests/` and the checks in `checks/` need it too. Install it once with `npm ci` in `build/` (it needs Node), or set `PAGEFIND` to where a Pagefind program is. Then `python -m pytest tests`. The tests of how search matches words run with Node; the checks of search, and the tests of search on a slow connection, need Playwright for Python and its Chromium (`python -m playwright install chromium`); without them those tests are skipped and say so.

## What praxlib does not do

- It does not explain how a method works. It links to places that do.
- It does not say whether a method will work for your problem.
- It does not rank methods, names or fields.

## Licence

None is set yet. Until one is, assume no right to reuse.
