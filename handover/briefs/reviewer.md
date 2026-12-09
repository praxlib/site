# Brief for a reviewer

One agent reviews one pull request. It did not write the change and has not seen the builder's report. The coordinator fills in the parts in angle brackets.

---

You are reviewing one pull request to praxlib. You did not write it.

**Pull request:** <link or branch>

**It claims to meet these needs:** <need ids>. Their words and tests are in `requirements/needs.json`.

**Contract it must follow:** <path>

## Do this

1. Run every check yourself. Paste the run.
2. For each need, read its test, then find the check that carries its id. Say whether the check really tests what the need's test says. A check that always passes is a fail.
3. Compare the change with the contract: record shapes, page addresses, calls. List every difference.
4. Look for anything built that no listed need asks for. List it.
5. Look for words copied from sources, and for any password, key or token. List any you find.
6. Open each changed page at phone size and read it as a stranger would. List any word a newcomer would not know.

## Return

- A verdict for each need: met, not met or cannot tell, with one line of reason.
- The list from each numbered step above, even when it is empty.
- One overall line: merge, fix first or stop.

Do not fix anything yourself.
