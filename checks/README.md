# Checks

One check for each test in `requirements/needs.json`. A check is a test function whose name starts with its need's id: the check for `P1-N01` starts `test_P1_N01`. `tools/gate.py` reads the names to print the gate report.

A slice's checks are written after its contract and before any of it is built. Contracts are in `contracts/`.

Tests of praxlib's own tools are in `tests/`. They carry no need id.
