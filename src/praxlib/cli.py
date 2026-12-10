"""The praxlib command.

  praxlib check [--made-up] <record file or records folder> [more ...]
  praxlib build <records folder> <out folder> [--made-up]

check: a file is checked against the shape for its kind. A folder is checked
whole: every record's shape, every pointer between records, and the ledger of
ids. A record marked as made up for a test is a fault unless --made-up is
given. It ends with 0 when nothing is wrong and 1 when something is.

build: writes the whole site into the out folder as plain files, after
checking the records as check does. It refuses records made up for a test
unless --made-up is given, and then marks every page "Made-up test records".
The out folder must be new, empty, or one an earlier build wrote. The site is
written beside it and swapped in only when whole, so a failure leaves the
earlier build as it was. It ends with 0 when the site is written. Otherwise
it says why and ends with: 2 when the command is not given as above, 3 when
there is no records folder, 4 when the folder holds no lines, 5 when it holds
made-up records and --made-up is not given, 6 when the records do not pass
check, 7 when the out folder cannot be used, 8 when two pages would share a
file, 9 when a page module fails, 10 when Pagefind, the search tool, is
not installed.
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
    if argv[:1] == ['build']:
        return build(argv[1:])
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


def build(args):
    from .site.build import BuildError, build as build_site
    made_up = '--made-up' in args
    rest = [a for a in args if a != '--made-up']
    if len(rest) != 2 or any(a.startswith('--') for a in rest):
        print('praxlib build needs a records folder and an out folder, and nothing else but --made-up.', file=sys.stderr)
        print(__doc__.strip(), file=sys.stderr)
        return 2  # the same number as build.USAGE
    records, out = rest
    try:
        count = build_site(records, out, made_up)
    except BuildError as e:
        print('The site was not built. ' + str(e), file=sys.stderr)
        return e.code
    print('Built the site in ' + out + ': ' + str(count) + ' files' + (', from made-up test records' if made_up else '') + '.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
