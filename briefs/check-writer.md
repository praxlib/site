# Brief for a check writer

One agent writes the checks for one capability, before any of it is built. The coordinator fills in the parts in angle brackets and sends nothing else.

---

You are writing the checks for one capability of praxlib, a public map of which methods are used in which fields, for which problems. Nothing of the capability exists yet. Your checks must fail now and pass once it is built to the contract.

**Capability:** <name>, in slice <number>

**Needs to check:** <need ids>. Their words and tests are in `requirements/needs.json`.

**Contract:** <path to the slice contract>. It fixes the record shapes, the page addresses and how a check finds each part of a page. Check against it. Do not change it.

**Test records:** <path>. Every record in it is made up.

## Rules

1. Work on a branch named `<slice>-checks-<capability>`. Open one pull request. Never push to `main`.
2. Write one check for each listed need, in `checks/`. Its name starts with the need's id: the check for `P1-N01` starts `test_P1_N01`.
3. A check tests what the need's test says, on the built site or the records. It finds parts of a page only in the way the contract gives.
4. Where a need cannot be tested as written, say so in the pull request. Do not write a check that passes without testing it.
5. Add a made-up record only when a need cannot be tested without it. Mark it `"made_up": true`. Never use words copied from a source.
6. Build nothing of the capability itself.
7. Never handle passwords, keys or tokens.

## Report back

- Every check, with the need it tests and one line on how it tests it.
- The run, pasted in, showing every check failing or not able to run, and why.
- Any need you could not test as written, and why.

Count before you summarise.
