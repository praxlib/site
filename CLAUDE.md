# Working in praxlib

Read this before changing anything in this repository.

praxlib is a public map of which methods are used in which fields, and for which problems, under one shared list of methods. It maps where methods are used. It does not explain them.

## Seven principles

1. **The line is the unit.** Every statement is one line with its own source, author, date and history.
2. **Sources decide and people steer.** Reactions send a line to be checked. They never rewrite it.
3. **Authority has an order.** The source's own words, then a person in the field, then AI runs that agree, then a single AI run.
4. **A blank says what it is.** "Not looked" is never shown the same as "looked and found nothing".
5. **Everything is dated and nothing is lost.** Old wordings are kept.
6. **Found in the reader's own words.** No one has to learn the catalogue's terms to search it.
7. **Reading asks nothing.** No account to read, search or download.

These are the working principles of the design. Principles 2, 3, 4 and 7 rest on rulings the owner has not yet made: 1, 2, 8 and 5. Build on them, and never present them as his decisions. `requirements/rulings.json` gives the status of every ruling. A proposed ruling is never written as decided, on a page, in a README or in a record.

## Rules for every change

- One capability, one branch, one pull request. Nothing goes straight to `main`.
- Every check carries the id of the need it tests. Need ids look like `P1-N01` and live in `requirements/needs.json`.
- Never weaken or delete a check to make it pass.
- Something no need covers goes in `CHANGES-FOUND.md`. It is not built.
- An id, once given, never changes and is never reused.
- Never copy a source's words into a record or a page. One exception: a name, term or label of up to six words, as the source writes it, may be stored and shown. Anything that is a clause or a sentence stays out, and the fields for it stay empty until the owner says otherwise.
- No passwords, keys or tokens in the repository or in an agent's hands. Only the owner triggers a release.

## Words

- Plain words on every page. A newcomer to a field must be able to read it.
- British spelling.
- Pages say "line". Older files say "claim" for the same thing.

## Where things are

- Records: the `praxlib/records` repository, one file for each record.
- Code, checks and needs: the `praxlib/site` repository.
- The owner's rulings and his calls on the needs: the requirements Sheet, which the owner holds and the coordinator reads. If the Sheet and `requirements/needs.json` disagree, the Sheet wins.
