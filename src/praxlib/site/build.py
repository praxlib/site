"""Build the whole site from a records folder: `praxlib build`.

The records are read once, into one `Site`, which every page module reads and
none changes. Each page module then gives its files, and they are written into
the out folder. Nothing is fetched and nothing is sent: the site is plain files.

See README.md beside this file for which module belongs to which builder.
"""
import json
import os
import shutil
from importlib import resources

from ..check import FOLDER, check_folder
from . import addresses, home, line, method, names, not_page, problem, rules, search

# Each page module, in the order they are called. Each has `files(site)`, which
# yields (address, text) for every file it writes.
PAGE_MODULES = (home, search, method, problem, line, not_page, rules, names)

# A file in the out folder that says a build wrote it, so a later build may clear the folder.
MARKER = '.praxlib-site'


class BuildError(Exception):
    """The site cannot be built. `code` is what the command ends with, and the message says why."""

    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


class Site:
    """Every record, read once, and the look-ups every page needs.

    Records are plain dicts, as their files hold them. Treat them as read-only:
    one page changing a record would change it for every page after it.

      methods, problems, fields, sources, lines   {id: record}, in order of id
      made_up        True when the build was run with --made-up
      lines_of_method    {method id: {claim: [line, ...]}}: every line whose
                         `method` is that method, by its claim, in order of id
      lines_of_problem   {problem id: {claim: [line, ...]}}: every line whose
                         `problem` is that problem, by its claim. A same-problem
                         line is listed under both its problems
      methods_of_problem {problem id: [method id, ...]}: each method with a
                         used-in line for the problem, once, in order of shared name
    """

    def __init__(self, records, made_up=False):
        self.made_up = made_up
        for kind, folder in FOLDER.items():
            setattr(self, folder, dict(sorted(records.get(folder, {}).items())))
        self.lines_of_method = {}
        self.lines_of_problem = {}
        for l in self.lines.values():
            if l.get('method'):
                self.lines_of_method.setdefault(l['method'], {}).setdefault(l['claim'], []).append(l)
            if l.get('problem'):
                self.lines_of_problem.setdefault(l['problem'], {}).setdefault(l['claim'], []).append(l)
            if l['claim'] == 'same-problem' and l.get('other') and l.get('other') != l.get('problem'):
                self.lines_of_problem.setdefault(l['other'], {}).setdefault(l['claim'], []).append(l)
        self.methods_of_problem = {}
        for pid, by_claim in self.lines_of_problem.items():
            ids = {l['method'] for l in by_claim.get('used-in', [])}
            self.methods_of_problem[pid] = sorted(ids, key=lambda m: (self.label(m).casefold(), m))

    # -- look-ups ------------------------------------------------------------

    def record(self, record_id):
        """The record with this id, of any kind."""
        folder = {'m': self.methods, 'p': self.problems, 'f': self.fields, 's': self.sources, 'l': self.lines}[record_id[0]]
        return folder[record_id]

    def label(self, record_id):
        """The shared name of a method, a problem or a field: its prefLabel."""
        return self.record(record_id)['prefLabel']

    def source(self, source_id):
        return self.sources[source_id]

    def method_lines(self, method_id, claim=None):
        """A method's lines, all of them in order of claim then id, or those of one claim."""
        by_claim = self.lines_of_method.get(method_id, {})
        if claim is not None:
            return list(by_claim.get(claim, []))
        return [l for c in sorted(by_claim) for l in by_claim[c]]

    def problem_lines(self, problem_id, claim=None):
        by_claim = self.lines_of_problem.get(problem_id, {})
        if claim is not None:
            return list(by_claim.get(claim, []))
        return [l for c in sorted(by_claim) for l in by_claim[c]]

    def problem_methods(self, problem_id):
        return list(self.methods_of_problem.get(problem_id, []))

    def versions(self, line_id):
        """Each version of a line, oldest first, as a dict with `n`, `date`, `author`,
        `reason`, `latest` (True for the one that stands) and `statement`: the line
        as that version had it. For the latest that is the line itself; for an
        earlier one it is the version's `was`."""
        l = self.lines[line_id]
        out = []
        last = len(l['versions'])
        for v in l['versions']:
            latest = v['n'] == last
            out.append({'n': v['n'], 'date': v['date'], 'author': v['author'], 'reason': v.get('reason'),
                        'latest': latest, 'statement': l if latest else v['was']})
        return out


def read_records(folder):
    """Every record in a records folder, as {folder name: {id: record}}."""
    records = {}
    for kind, name in FOLDER.items():
        d = os.path.join(folder, name)
        found = {}
        if os.path.isdir(d):
            for file in sorted(os.listdir(d)):
                if file.endswith('.json'):
                    with open(os.path.join(d, file), encoding='utf-8') as f:
                        r = json.load(f)
                    found[r['id']] = r
        records[name] = found
    return records


def stylesheet():
    return resources.files('praxlib.site').joinpath('style.css').read_text(encoding='utf-8')


def load(records_folder, made_up=False):
    """Check the records and read them into a Site. Raise BuildError when they cannot be built."""
    if not os.path.isdir(records_folder):
        raise BuildError('There is no folder at ' + records_folder + '. Give a records folder, such as a clone of praxlib/records.', 2)
    records = read_records(records_folder)
    if not records['lines']:
        raise BuildError('No lines found in ' + records_folder + '. It must be a records folder that holds the records.', 3)
    if not made_up:
        marked = sorted(r['id'] for rs in records.values() for r in rs.values() if r.get('made_up') is True)
        if marked:
            raise BuildError(str(len(marked)) + ' records in ' + records_folder + ' are made up for a test, the first '
                             + marked[0] + '. Made-up records are built only with --made-up.', 4)
    count, faults = check_folder(records_folder, made_up)
    if faults:
        said = [path + ': ' + f for path, fs in sorted(faults.items()) for f in fs]
        raise BuildError('The records do not pass praxlib check, so the site is not built. '
                         + str(len(said)) + ' faults:\n' + '\n'.join(said), 5)
    return Site(records, made_up)


def write(site, out):
    """Write every file of the site into the out folder. Return the number of files written."""
    if os.path.exists(out) and not os.path.isdir(out):
        raise BuildError(out + ' is a file. Give a folder to build into.', 6)
    if os.path.isdir(out) and os.listdir(out):
        if not os.path.isfile(os.path.join(out, MARKER)):
            raise BuildError(out + ' already holds files that no build wrote. Give an empty or new folder.', 6)
        # an earlier build: clear it, so no page of a record since removed is left behind
        for name in os.listdir(out):
            path = os.path.join(out, name)
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
    os.makedirs(out, exist_ok=True)
    files = {addresses.STYLESHEET: stylesheet()}
    for module in PAGE_MODULES:
        for address, text in module.files(site):
            if address in files:
                raise BuildError('Two files were given for ' + address + ', the second by ' + module.__name__ + '.', 7)
            files[address] = text
    for address in sorted(files):
        path = os.path.join(out, *addresses.file(address).split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(files[address])
    with open(os.path.join(out, MARKER), 'w', encoding='utf-8', newline='\n') as f:
        f.write('Written by praxlib build. A later build clears this folder.\n')
    return len(files)


def build(records_folder, out, made_up=False):
    """Check, read and write. Return the number of files of the site written."""
    return write(load(records_folder, made_up), out)
