# Checks

One check for each test in `requirements/needs.json`. A check is a test function whose name starts with its need's id: the check for `P1-N01` starts `test_P1_N01`. `tools/gate.py` reads the names to print the gate report.

A slice's checks are written after its contract and before any of it is built. Contracts are in `contracts/`.

Tests of praxlib's own tools are in `tests/`. They carry no need id.

## The test set

`records/` holds records made up for the checks, in the same folders as the real records, with a ledger of their own ids. Every one is marked `"made_up": true`, so `praxlib check` refuses them unless it is run with `--made-up`:

    praxlib check --made-up checks/records

Add to it only when a need cannot be tested without more. Mint every new id with `python -m praxlib.ids checks/records <kind>`.

A much larger made-up set, for measuring the build, is written by `python tools/scale.py <folder> [lines]`. It is never stored.
