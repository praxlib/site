# Changes found

Things met during the work that no need covers. Nothing here is built until the owner rules on it. An item becomes a need with a test, or it is dropped.

| Found | Where | What |
|---|---|---|
| 10 December 2026, shapes and records | `build/build.py` | The old working page shows a state for each line, and the new shape has none. The contract does not say how the old page shows a line. The brief for this piece of work said to keep a line with no checks showing "unchecked", and the build does. The page has no way to show what has checked a line, so the build stops, and says so, if any line holds a check. No real line has a check, so the page is unchanged. |
| 10 December 2026, shapes and records | `checks/records/ids.txt` | The test set keeps its own ledger of ids. Its ids were checked against the records' ledger when minted, but `praxlib.ids` does not read both ledgers, so a later real id could share its six characters with a test id. The contract does not say whether the two must never share. |
| 10 December 2026, shapes and records | Line shape | The contract does not say whether a check's `note` or a report's `reason` may be empty. The shape lets both be text or `null`. It does say a version's `reason` is `null` for the first; the checker also asks every later version to give one, since it says why that version replaced the one before. |
| 10 December 2026, shapes and records | `praxlib/records` README | It says who wrote each line, when, what has checked it and its earlier wordings "are being added". The lines now hold them. The README is left as it is, since this piece changes nothing in the records but the lines. |
