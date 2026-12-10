"""The praxlib command.

  praxlib check [--made-up] <record file or records folder> [more ...]

A file is checked against the shape for its kind. A folder is checked whole:
every record's shape, every pointer between records, and the ledger of ids.
A record marked as made up for a test is a fault unless --made-up is given.
The command ends with 0 when nothing is wrong and 1 when something is.
"""
import os
import sys

from . import __version__
from .check import check_file, check_folder


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ['--version']:
        print('praxlib', __version__)
        return 0
    made_up = '--made-up' in argv[1:]
    targets = [a for a in argv[1:] if a != '--made-up']
    if argv[:1] != ['check'] or not targets:
        print(__doc__.strip())
        return 2
    files = 0
    all_faults = {}
    for target in targets:
        if os.path.isdir(target):
            n, faults = check_folder(target, made_up)
            files += n
            all_faults.update(faults)
        else:
            files += 1
            _, f = check_file(target, made_up)
            if f:
                all_faults[target] = f
    for path, f in all_faults.items():
        for line in f:
            print(path + ': ' + line)
    count = sum(len(f) for f in all_faults.values())
    print(files, 'record' if files == 1 else 'records', 'checked;', count, 'fault' if count == 1 else 'faults')
    return 1 if count else 0


if __name__ == '__main__':
    sys.exit(main())
