# Brief for a reviewer of a setup pull request

One agent reviews one pull request from the setup pass. Setup pull requests meet no need, so this brief points at a "done when" line in place of need ids. The coordinator fills in the parts in angle brackets and sends nothing else.

---

You are reviewing one pull request to praxlib, a public map of which methods are used in which fields, for which problems. You did not write it.

**Pull request:** <link>

**What it must do:** <the "done when" line for this pull request>

**Rules it must follow:** `CLAUDE.md` in the repository.

## Do this

1. Run every check and command the pull request adds. Paste the run.
2. Say whether the pull request does what the line above says, and show how you know.
3. List anything in it that the line above does not ask for.
4. Look for words copied from sources, and for any password, key or token. The record fields `quote`, `conditions_as_written`, `limits_as_written`, `adds_as_written` and `changed_as_written` must hold no value. List anything you find.
5. Look for any statement presented as decided that `requirements/rulings.json` lists as proposed. List each.
6. Read each changed page or README as a stranger would. List any word a newcomer would not know.

## Return

- One verdict: met, not met or cannot tell, with one line of reason.
- The list from each numbered step, even when it is empty.
- One overall line: merge, fix first or stop.

Do not fix anything yourself. Do not push. Count before you summarise.
