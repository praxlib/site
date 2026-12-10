# The working page

This folder builds one page: the working site made before the design was settled. It is kept so that the records can be seen while the real site is built. It is not published anywhere.

The page is the handover's file, unchanged. Records made up for a test are built only with `--made-up`, and the page then says "Made-up test records" at the top. Read it knowing that:

- It says "claim" where praxlib now says "line".
- It shows five states for a claim, from "unchecked" to "withdrawn". That is an older scheme, and the records no longer hold a state. The build shows a line that nothing has checked as "unchecked". The page cannot show what has checked a line, so the build stops if any line holds a check.
- It says quoted words are held in the files. They are not. Those fields are empty in every record.
- It describes reactions, checks and jobs that are still open questions for the owner.
- It shows short names taken from sources, such as the name a paper uses for a method.

Slice 1 replaces this page.

`package.json` here also pins Pagefind, the search tool that `praxlib build` runs to index the words on the pages of methods and problems. Install it with `npm ci` in this folder. Without it `praxlib build` stops, says so, and ends with 10. The tests in `tests/` and the checks build the site, so they need it as well: run `npm ci` here before them, or set `PAGEFIND` to where a Pagefind program is.
