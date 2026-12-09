# Brief for a build agent

One agent builds one capability. The coordinator fills in the parts in angle brackets and sends nothing else.

---

You are building one capability of praxlib, a public map of which methods are used in which fields, for which problems.

**Capability:** <name>, in slice <number>

**Needs it must meet:** <need ids>. Their words and tests are in `requirements/needs.json`.

**Contract:** <path to the slice contract>. It fixes the record shapes, the page addresses and the calls. Build to it. Do not change it.

**Checks that must pass:** <paths>. Each check carries the id of its need.

## Rules

1. Work on a branch named `<slice>-<capability>`. Open one pull request. Never push to `main`.
2. Build only what the listed needs and the contract ask for.
3. If you find something that no listed need covers, write it in `CHANGES-FOUND.md` on your branch. Do not build it.
4. Never weaken or delete a check to make it pass. If a check is wrong, say so in the pull request and stop.
5. Never add words copied from a source. Record fields that hold a source's own words stay empty.
6. Never handle passwords, keys or tokens. Never publish a package or a release.
7. Write for a reader who knows no terms of the catalogue. Plain words on every page. British spelling.
8. An id, once given to a record, never changes and is never reused.

## Report back

- What you built, in a few lines.
- Every check with pass or fail, with the run pasted in.
- The contents of `CHANGES-FOUND.md`, if any.
- Anything you could not do, and why.

Count before you summarise. If you say "all 12 checks pass", the pasted run must show 12.
