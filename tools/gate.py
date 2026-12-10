"""Print the gate report for one slice.

Usage: python tools/gate.py <slice number> [--all]

For each must-have need of the slice it prints the checks that carry the
need's id and one of: pass, fail, no check yet. If the checks cannot be run at
all, it says so, and no need is shown as "no check yet". With --all it also lists the
should-haves and could-haves, which never hold the gate.

A check carries a need's id in its name. The check for P1-N01 is a test
function in checks/ whose name starts test_P1_N01. A need passes when every
check that carries its id passes.

The command ends with 0 only when every must-have passes, with 1 when one does not, and with 2 when the checks could not all be run.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = re.compile(r'^test_(P\d+)_(N\d+)')


def run_checks():
    """Run everything in checks/.

    Return ({need id: [(check name, result)]}, trouble). `trouble` is None, or
    a sentence saying why the checks could not all be run.
    """
    found = {}
    checks = os.path.join(ROOT, 'checks')
    if not any(f.endswith('.py') for _, _, fs in os.walk(checks) for f in fs):
        return found, None
    trouble = None
    with tempfile.TemporaryDirectory() as tmp:
        report = os.path.join(tmp, 'report.xml')
        run = subprocess.run([sys.executable, '-m', 'pytest', checks, '-q', '--junitxml', report], cwd=ROOT, capture_output=True, text=True)
        # pytest ends with 0 when all pass, 1 when some fail and 5 when it finds no tests. Anything else means it could not run them all.
        if run.returncode not in (0, 1, 5):
            last = (run.stdout + run.stderr).strip().splitlines()[-1:] or ['no output']
            trouble = 'pytest could not run every check file (it ended with ' + str(run.returncode) + '): ' + last[0].strip('= ')
        if not os.path.exists(report):
            return found, trouble or 'pytest wrote no report'
        for case in ET.parse(report).getroot().iter('testcase'):
            m = NAME.match(case.get('name', ''))
            if not m:
                continue
            bad = any(case.find(tag) is not None for tag in ('failure', 'error'))
            skipped = case.find('skipped') is not None
            result = 'fail' if bad else 'not run' if skipped else 'pass'
            found.setdefault(m.group(1) + '-' + m.group(2), []).append((case.get('name'), result))
    return found, trouble


def verdict(results, trouble=None):
    if not results:
        return 'could not run' if trouble else 'no check yet'
    if any(r == 'fail' for _, r in results):
        return 'fail'
    if any(r == 'not run' for _, r in results):
        return 'not run'
    return 'pass'


def main(argv):
    if not argv or not argv[0].isdigit():
        print(__doc__.strip())
        return 2
    number = int(argv[0])
    with open(os.path.join(ROOT, 'requirements', 'needs.json'), encoding='utf-8') as f:
        needs = [n for n in json.load(f)['needs'] if n['slice'] == number]
    if not needs:
        print('No needs are filed under slice', number)
        return 2
    found, trouble = run_checks()
    print('Gate report for slice ' + str(number) + ': ' + needs[0]['slice_name'])
    if trouble:
        print()
        print('THE CHECKS COULD NOT ALL BE RUN. ' + trouble)
        print('A need shown as "could not run" may have a check. Fix the fault and run this again.')
    tally = {}
    for priority in ('must', 'should', 'could') if '--all' in argv else ('must',):
        group = [n for n in needs if n['priority'] == priority]
        print()
        print(priority.capitalize() + '-haves: ' + str(len(group)))
        for n in group:
            v = verdict(found.get(n['id'], []), trouble)
            if priority == 'must':
                tally[v] = tally.get(v, 0) + 1
            names = ', '.join(name for name, _ in found.get(n['id'], []))
            print('  ' + n['id'].ljust(8) + v.ljust(14) + n['capability'] + (' (' + names + ')' if names else ''))
    musts = sum(tally.values())
    print()
    print('Must-haves: ' + str(musts) + '. ' + '. '.join(k.capitalize() + ': ' + str(v) for k, v in sorted(tally.items())) + '.')
    if trouble:
        # 2 says the report itself is not to be trusted, which is worse than a check that fails
        return 2
    return 0 if tally.get('pass', 0) == musts else 1


if __name__ == '__main__':
    try:
        code = main(sys.argv[1:])
    except Exception:
        # a fault in this script must not read as "a must-have fails", which ends with 1
        import traceback
        traceback.print_exc()
        print('THE GATE REPORT COULD NOT BE MADE.')
        code = 2
    sys.exit(code)
