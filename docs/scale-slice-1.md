# How far the site grows: the scale measure for slice 1

Measured on 10 December 2026, on the owner's Windows PC, for section 7 of `contracts/slice-1.md`. Every set larger than the real one is made up, and its shape is guesswork about how real records will grow.

Figures marked * are worked out from the measurements, not measured.

## The answer

- **The free plan's cap of 20,000 files bites first: at about 7,300 lines*** (about 8,800 versions*). If the records keep today's mix, with nearly one method or problem for every line, it comes sooner: at about 5,300 lines* (about 6,200 versions*).
- **The paid plan's cap of 100,000 files comes at about 36,000 lines*** (about 44,000 versions*), or about 26,000 lines* (about 30,800 versions*) with today's mix.
- **How many versions each line gets moves both caps.** With one to three versions a line, the free cap falls somewhere between about 3,600 and 7,900 lines*, and the paid cap between about 17,800 and 39,400*.
- **Search on a slow phone connection is already a wait of two to three seconds*, and it grows**: about 7 seconds* at 10,000 lines and 12 seconds* at 30,000. The build itself took 14 minutes at 30,000 lines on this PC, so the measure stopped there.

The site makes about 2.75 files for every line, whatever its size. Nothing else comes near a cap first: the largest single file at 30,000 lines is 1.8 MB, against the host's cap of about 26 MB a file.

**The contract's own scale set was not built.** The contract names `tools/scale.py`, which writes about 100,000 made-up lines. It was not built at that size for two reasons. At this PC's speed it would take about 45 minutes*, well past the ten-minute limit set for this measure. And its mix of lines is unlike the real records: one method for every 20 lines, and only five of the thirteen kinds of line. It was built at 1,000 and 3,000 lines instead, where it made 2.47 files a line (measured). At 100,000 lines that would be about 2.45 files a line*, so about 245,000 files*.

## The measurements

A "line" is one statement in the map. Every line has its own page, and so does every version of it, which is why versions count.

| Lines | Files | Build time | Search files | First search download | Largest file | Memory |
|---|---|---|---|---|---|---|
| 30 (real) | 130 | 0.5 s, 0.2 s | 0.25 MB | 132 kB | 60 kB | 34 MB |
| 1,000 | 2,786 | 26 s, 11 s | 0.87 MB | 192 kB | 0.1 MB | 82 MB |
| 3,000 | 8,313 | 80 s, 61 s | 2.2 MB | 218 kB | 0.2 MB | 170 MB |
| 10,000 | 27,505 | 4.8 min | 6.6 MB | 345 kB | 0.6 MB | 469 MB |
| 30,000 | 82,478 | 13.8 min | 19.0 MB | 621 kB | 1.8 MB | 1.3 GB |

- **Build time**: each build that took under two minutes was run twice, and both times are given.
- **Search files**: everything search uses, all together: the search tool's own folder, the list of every name and the list of every method and problem.
- **First search download**: what a reader's phone fetches for its first search, as sent over the network. Hosts squeeze text files before sending them, and this is their squeezed size. Unsqueezed it is 0.2 MB at 30 lines and 3.3 MB at 30,000.
- **Memory**: the most the build program held at once. The search tool, run near the end of the build, held about as much again at the same time (1.3 GB at 30,000 lines).

The files, by kind of page:

| Lines | Method | Problem | Line | Version | Search | Other |
|---|---|---|---|---|---|---|
| 30 (real) | 14 | 10 | 30 | 35 | 35 | 6 |
| 1,000 | 167 | 100 | 1,000 | 1,223 | 290 | 6 |
| 3,000 | 500 | 300 | 3,000 | 3,662 | 845 | 6 |
| 10,000 | 1,667 | 1,000 | 10,000 | 12,065 | 2,767 | 6 |
| 30,000 | 5,000 | 3,000 | 30,000 | 36,256 | 8,216 | 6 |

"Search" is the search page, its scripts and the search tool's own files. The search tool keeps one small file for every method and problem page (a short copy of the page, shown in results), and splits its word list, which it looks words up in, into pieces: about one piece for every 20 to 40 method and problem pages. "Other" is the home page, `/not/`, `/rules/`, the stylesheet, the list of names, and the marker file the build leaves to know its own folder.

The size on disk was 0.7 MB for the real records, 121 MB at 10,000 lines and 361 MB at 30,000.

## What the numbers say

**Files.** Each line gives about 2.75 files: its own page (1), its versions (1.2 on average in the made-up sets), and its share of method pages, problem pages and search files (about 0.55). So:

- 20,000 files ÷ 2.75 = about 7,300 lines*, with about 8,800 versions*.
- 100,000 files ÷ 2.75 = about 36,000 lines*, with about 44,000 versions*.

That rests on a guess: one method for every 6 lines and one problem for every 10. Today's 30 real lines have 14 methods and 10 problems, and 35 versions. If that mix held, each line would give about 3.8 files, and the caps would come at about 5,300 lines* (6,200 versions*) and 26,000 lines* (30,800 versions*).

How the caps move with the number of versions a line has:

| Versions a line | Free cap, made-up mix | Free cap, today's mix | Paid cap, made-up mix | Paid cap, today's mix |
|---|---|---|---|---|
| 1 | 7,900* | 5,500* | 39,400* | 27,600* |
| 1.5 | 6,600* | 4,900* | 32,900* | 24,300* |
| 2 | 5,600* | 4,300* | 28,200* | 21,600* |
| 3 | 4,400* | 3,600* | 22,000* | 17,800* |

**Build time.** It grows in step with the size. First builds took 26 to 29 thousandths of a second for each line; second builds of the same set took 11 to 20. A first build is the first to read records just written, which is slow on this PC (see below). At the first-build rate a build passes 20 minutes, the time the host gives a build if it builds the site itself, at about 43,000 lines.* On this PC four fifths of the time is spent opening files; the rest, the real work, was about 2.6 minutes at 30,000 lines.*

**Search download.** For the larger sets, the measured sizes fit roughly about 180 to 210 kB, plus about 14 kB for every 1,000 lines.* Most of the growth is the two lists every search fetches whole: the list of every name and the list of every method and problem. Assuming a slow mobile connection that brings 50 kB a second:

- the real records: about 3 seconds*;
- 10,000 lines: about 7 seconds*;
- 30,000 lines: about 12 seconds*;
- 100,000 lines: about 1.6 to 1.7 MB, so about 33 seconds*.

On a fair mobile connection, bringing 200 kB a second, it reaches 3 seconds at about 28,000 lines.* Whether a phone keeps these files for later searches depends on what the host tells browsers; that was not measured. The waits leave out the time each request takes to start, which adds more on a slow connection.

**Largest file.** The host, Cloudflare Pages, says on its public page of limits: "The maximum file size for a single Cloudflare Pages site asset is 25 MiB", which is about 26 MB. The largest file is the list of names, which grows by about 60 bytes a line: it would reach that cap at about 400,000 lines.* A method page grows with every line about that method, about 0.9 kB each; one would reach the cap with about 29,000 lines about one method.*

**Memory.** It grows by about 44 kB a line in the build program, and as much in the search tool, both held at once. At 100,000 lines that would be about 9 GB together.*

## How it was measured

`tools/scale_measure.py` makes a made-up record set of the size asked for, builds it with `praxlib build --made-up`, and measures the result. Its test is `tests/test_scale_measure.py`.

- **Made-up records.** Every one is marked made up and passes `praxlib check --made-up`. Methods are named "Made-up method 00001" and so on; every other word is a nonsense word built from syllables, never a word from a source, and the five fields kept for a source's own words stay empty. Ids come from praxlib's own id maker and its ledger. They were written to a temporary folder and never kept.
- **Kinds of line.** As common as among the 30 real lines: used-in 12, name 6, broader 6, built-on 2, and one each of same-as, agrees-with, explained-in and variant-of, scaled to 95 in 100 lines. The five kinds no real line has yet (implemented-in, no-use-found, problem-name, same-problem, used-with) take 1 in 100 each; that is a judgement, so that every kind is built.
- **Shape.** One line in six has more than one version, and a quarter of those have three (five of the 30 real lines have two). One line in five has two or three sources. A few methods and problems have many lines and most have few, so methods get names from several fields and problems have several methods. There is one source for every 2.5 lines, and 20 to 250 fields.
- **Times.** The script timed the build in its parts, by wrapping the build's own steps without changing them. Each first build of a size was also timed step by step, to see where the time goes, which slows it a little.
- **Search download.** The fixed files were weighed. The pieces of the word list and the short page copies a search fetches were worked out from the search tool's own table of contents, for two words: a middling one, on a handful of pages, and the most widespread one ("wrote"), for which search fetches 50 page copies. The two differ by up to about 60 kB; the table gives the larger. The reviewer checked this in a browser at 1,000 and 3,000 lines: within 3 kB for a middling word, and 9 to 11% too high for a common one. The squeezed sizes use one common way of squeezing; hosts often squeeze better, so the real download may be a little smaller.
- **Memory.** Read from Windows for the build program and for the search tool. Nothing was installed.

The caps were checked on 10 December 2026 against Cloudflare's public page of limits: 20,000 files a site on the free plan, 100,000 on paid plans, about 26 MB a file, and builds stop after 20 minutes.

## What is uncertain

- **The shape of the larger sets is a guess.** How many methods, problems and versions real lines will bring is not known. The file count turns mostly on two things: how many versions a line has, and how many methods and problems there are for each line.
- **The build time is this PC's.** Here each new file takes about 2 thousandths of a second to open, probably because Windows checks every new file for viruses (that checking is switched on). Opening a file already checked took 0.05 thousandths. A build elsewhere could be several times faster; that was not measured.
- **The build opens files more than it needs to.** It opens each record twice (once to read it, once to check it) and each page three times (to write it, to read it back, and to make sure the search tool changed none). It also holds every page twice in memory while the search tool runs. That is why time and memory are high here. Nothing was changed; it is written up in `CHANGES-FOUND.md`.
- **The search download was worked out from the search tool's files.** The reviewer's browser check above found it close. The waits leave out the start of each request.
- **The 100,000-line set was not built,** since the 30,000-line build took more than ten minutes. Every figure above 30,000 lines is worked out.
