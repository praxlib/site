# praxlib handover bundle

Packed on 9 December 2026 from the working files of the planning session.
Read the handover doc first: https://claude.ai/artifact/HNEjEPHcqC69NyKYkSfbPN

Nothing in this bundle has been published. It is the starting material for the setup pass.

## What is here

| Path | What it is |
|---|---|
| `legacy/records/` | The seed records as YAML: 14 methods, 10 problems, 12 sources, 30 lines, one part of the field tree, and the word lists |
| `legacy/build/` | `build.py` turns the records into a one-page site. `site_template.html` is the page. `browser.js` opens the built page at phone size and prints what a visitor sees. `package.json` names the typeface package |
| `legacy/site/index.html` | The working site as built on 9 December |
| `legacy/screens/` | Four screens drawn before the product design, with `gen2.py`, which draws them. Kept for the look only: colours, typeface, tile style |
| `requirements/needs.json` | The 190 needs. Each has its test, capability, slice, stage, build order, ruling and the owner's call |
| `requirements/rulings.json` | The 19 rulings: question, proposed answer, status |
| `requirements/capabilities.json` | The 17 capabilities with slice, stage and counts |
| `requirements/goals.json`, `conflicts.json`, `assumptions.json` | What the five requirements agents returned beside the needs |
| `requirements/profiles.md` | The ten profiles the needs were written from |
| `requirements/requirements-brief.md` | The brief the requirements agents were given |
| `test/` | Notes from the agent that used the working site as a new user |
| `briefs/` | Brief templates for build agents, blind profile agents and reviewers |
| `drafts/` | Draft READMEs for the two repositories and a draft `CLAUDE.md` |

## Held back from the records

Five fields held words copied from sources: `quote`, `conditions_as_written`, `limits_as_written`, `adds_as_written` and `changed_as_written`. They are set to `null` in this bundle.

Two reasons. They were written by one AI run and never checked against the sources. And showing a source's own words waits on advice about reusing other people's text (ruling 9).

Each line still carries its source, the place in that source and the kind of support. The passage finder in slice 4 is what fills the words back in, from the source itself.

## Rebuild the working site

```
python3 -I legacy/build/build.py legacy/records legacy/build/site_template.html /tmp/praxlib-site/index.html
```

It needs PyYAML. `browser.js` needs Playwright and a Chrome binary, and its paths to both are written for the session it came from. Change them at the top of the file.

## Traps already met

- PyYAML reads the bare key `on` as `true`. The built-on records quote it as `'on'`. This is one reason the setup pass converts records to JSON.
- `done_this_way` has four values. `none-found` means a search was run and found nothing. `not-looked` means no search was run. No search has been run for any seed record.
- Every seed line has `state: unchecked`.
