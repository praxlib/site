"""Build the whole site from a records folder: `praxlib build`.

The records are read once, into one `Site`, which every page module reads and
none changes. Each page module then gives its files, and they are written into
a fresh folder beside the out folder. When every file is written, each page
module that has `after(site, folder)` is called once, and only then is the new
folder swapped in for the out folder. A failure on the way leaves the earlier
build as it was. Nothing is fetched and nothing is sent: the site is plain files.

See README.md beside this file for which module belongs to which builder.
"""
import json
import os
import shutil
import tempfile
import traceback
from importlib import resources

from ..check import FOLDER, check_folder
from . import addresses, home, layout, line, method, names, not_page, problem, rules, search

# Each page module, in the order they are called. Each has `files(site)`, which
# yields (address, text) for every file it writes, and may have
# `after(site, folder)`, called once every file of the site is written into
# `folder`, for work on the written site, such as a search tool's index.
PAGE_MODULES = (home, search, method, problem, line, not_page, rules, names)

# A file in the out folder that says a build wrote it, so a later build may replace the folder.
MARKER = '.praxlib-site'

# What the command ends with, and when
USAGE = 2           # the command is not given as it should be
NO_RECORDS = 3      # there is no records folder
NO_LINES = 4        # the records folder holds no lines
MADE_UP = 5         # made-up records, and --made-up not given
CHECK_FAILS = 6     # the records do not pass praxlib check
OUT_FOLDER = 7      # the out folder cannot be used
SAME_FILE = 8       # two pages would share one file
MODULE_FAILED = 9   # a page module failed
SEARCH_TOOL_MISSING = 10  # Pagefind, the search tool, is not installed

# The keys of a line that its versions do not keep: what each version's `was` leaves out
NOT_IN_WAS = ('id', 'slug', 'author', 'written', 'entered', 'versions', 'checks', 'reports')
# The claims of a line that links one method to another, and the key that holds the other
LINK_CLAIMS = {'broader': 'broader', 'built-on': 'on', 'variant-of': 'other', 'agrees-with': 'other'}


class BuildError(Exception):
    """The site cannot be built. `code` is what the command ends with, and the message says why."""

    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


def link_other(line):
    """The other method of a line that links two methods: its `other`, `broader`
    or `on`. None for a line of any other claim."""
    key = LINK_CLAIMS.get(line.get('claim'))
    return line.get(key) if key else None


def line_name(line):
    """The name a line gives: `name` on a name or problem-name line, `other` on a
    same-as line, whose `other` is a name with no record of its own. None for a
    line of any other claim."""
    claim = line.get('claim')
    if claim in ('name', 'problem-name'):
        return line.get('name')
    if claim == 'same-as':
        return line.get('other')
    return None


def as_it_stood(line):
    """A line's keys as they stand now, in the shape of a version's `was`."""
    return {k: v for k, v in line.items() if k not in NOT_IN_WAS}


class Site:
    """Every record, read once, and the look-ups every page needs.

    Records are plain dicts, as their files hold them. Treat them as read-only:
    one page changing a record would change it for every page after it.

      methods, problems, fields, sources, lines   {id: record}, in order of id
      made_up   True when the build was run with --made-up
    """

    def __init__(self, records, made_up=False):
        self.made_up = made_up
        for folder in FOLDER.values():
            setattr(self, folder, dict(sorted(records.get(folder, {}).items())))
        self._of_method = {}    # method id -> claim -> lines whose `method` it is
        self._to_method = {}    # method id -> claim -> link lines whose other method it is
        self._of_problem = {}   # problem id -> claim -> lines whose `problem` it is, or whose `other` on a same-problem line
        for l in self.lines.values():
            if l.get('method'):
                self._of_method.setdefault(l['method'], {}).setdefault(l['claim'], []).append(l)
            other = link_other(l)
            if other:
                self._to_method.setdefault(other, {}).setdefault(l['claim'], []).append(l)
            if l.get('problem'):
                self._of_problem.setdefault(l['problem'], {}).setdefault(l['claim'], []).append(l)
            if l['claim'] == 'same-problem' and l.get('other') and l.get('other') != l.get('problem'):
                self._of_problem.setdefault(l['other'], {}).setdefault(l['claim'], []).append(l)
        self._methods_of_problem = {}
        for pid, by_claim in self._of_problem.items():
            ids = {l['method'] for l in by_claim.get('used-in', [])}
            self._methods_of_problem[pid] = self._by_label(ids)
        self._narrower = {}
        for pid, p in self.problems.items():
            if p.get('broader'):
                self._narrower.setdefault(p['broader'], []).append(pid)
        self._narrower = {pid: self._by_label(ids) for pid, ids in self._narrower.items()}

    def _by_label(self, ids):
        return sorted(ids, key=lambda i: (self.label(i).casefold(), i))

    # -- records ---------------------------------------------------------------

    def record(self, record_id):
        """The record with this id, of any kind."""
        folder = {'m': self.methods, 'p': self.problems, 'f': self.fields, 's': self.sources, 'l': self.lines}[record_id[0]]
        return folder[record_id]

    def label(self, record_id):
        """The shared name of a method, a problem or a field: its prefLabel."""
        return self.record(record_id)['prefLabel']

    def source(self, source_id):
        return self.sources[source_id]

    def replaced(self):
        """{id: the id it was merged into} for every method and problem with `replaced_by` set."""
        return {rid: r['replaced_by'] for rs in (self.methods, self.problems) for rid, r in rs.items() if r.get('replaced_by')}

    # -- methods ---------------------------------------------------------------

    def method_lines(self, method_id, claim=None):
        """The lines whose `method` is this method: with no claim, every one,
        in order of claim then id; with a claim, those of that claim. Lines that
        name the method only as their other method are in `method_lines_to`."""
        return self._pick(self._of_method.get(method_id, {}), claim)

    def method_lines_to(self, method_id, claim=None):
        """The lines that link another method to this one from the other side:
        where this method is the line's `other`, `broader` or `on`."""
        return self._pick(self._to_method.get(method_id, {}), claim)

    def method_links(self, method_id):
        """Every line that links this method to another, from either side, in
        order of claim then line id. Each is a dict:

          line    the line
          kind    its claim: broader, built-on, variant-of or agrees-with
          other   the other method's id
          this_is_method   True when this method is the line's `method`, False
                  when it is the line's other method"""
        found = []
        for claim in LINK_CLAIMS:
            for l in self.method_lines(method_id, claim):
                found.append({'line': l, 'kind': claim, 'other': link_other(l), 'this_is_method': True})
            for l in self.method_lines_to(method_id, claim):
                if l['method'] != method_id:
                    found.append({'line': l, 'kind': claim, 'other': l['method'], 'this_is_method': False})
        return sorted(found, key=lambda f: (f['kind'], f['line']['id']))

    # -- problems --------------------------------------------------------------

    def problem_lines(self, problem_id, claim=None):
        """The lines whose `problem` is this problem, by claim as method_lines
        gives them. A same-problem line is listed under both its problems."""
        return self._pick(self._of_problem.get(problem_id, {}), claim)

    def problem_methods(self, problem_id):
        """Each method with a used-in line for the problem, once, in order of shared name."""
        return list(self._methods_of_problem.get(problem_id, []))

    def narrower_problems(self, problem_id):
        """The problems whose `broader` is this one, in order of shared name."""
        return list(self._narrower.get(problem_id, []))

    # -- lines -----------------------------------------------------------------

    @staticmethod
    def link_other(line):
        return link_other(line)

    @staticmethod
    def line_name(line):
        return line_name(line)

    def years(self, wording):
        """(earliest, latest) year of the sources of a line, or of one version's
        `as_it_stood`. The same year twice when there is one. None when it has no source."""
        found = sorted(self.sources[e['source']]['year'] for e in wording.get('evidence') or [])
        return (found[0], found[-1]) if found else None

    def versions(self, line_id):
        """Each version of a line, oldest first. Each is a dict with `n`, `date`,
        `author`, `reason`, `latest` (True for the one that stands) and
        `as_it_stood`: the line's keys as they stood in that version, the shape of
        a version's `was`. For the latest that is the line now, without the keys
        `was` leaves out; for an earlier one it is its `was`."""
        l = self.lines[line_id]
        last = len(l['versions'])
        return [{'n': v['n'], 'date': v['date'], 'author': v['author'], 'reason': v.get('reason'),
                 'latest': v['n'] == last, 'as_it_stood': as_it_stood(l) if v['n'] == last else v['was']}
                for v in l['versions']]

    @staticmethod
    def _pick(by_claim, claim):
        if claim is not None:
            return list(by_claim.get(claim, []))
        return [l for c in sorted(by_claim) for l in by_claim[c]]


def read_records(folder):
    """Every record in a records folder, as {folder name: {id: record}}."""
    records = {}
    for name in FOLDER.values():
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


AIM_COLOURS_HERE = '/*__AIM_COLOURS__*/'


def stylesheet():
    """The one stylesheet, with the colours of the aims put in from layout.AIM_COLOURS."""
    text = resources.files('praxlib.site').joinpath('style.css').read_text(encoding='utf-8')
    if text.count(AIM_COLOURS_HERE) != 1:
        raise BuildError('style.css must hold ' + AIM_COLOURS_HERE + ' once, where the colours of the aims go.', MODULE_FAILED)
    return text.replace(AIM_COLOURS_HERE, layout.aim_css())

def load(records_folder, made_up=False):
    """Check the records and read them into a Site. Raise BuildError when they cannot be built."""
    if not os.path.isdir(records_folder):
        raise BuildError('There is no folder at ' + records_folder + '. Give a records folder, such as a clone of praxlib/records.', NO_RECORDS)
    records = read_records(records_folder)
    if not records['lines']:
        raise BuildError('No lines found in ' + records_folder + '. It must be a records folder that holds the records.', NO_LINES)
    if not made_up:
        marked = sorted(r['id'] for rs in records.values() for r in rs.values() if r.get('made_up') is True)
        if marked:
            raise BuildError(str(len(marked)) + (' record' if len(marked) == 1 else ' records') + ' in ' + records_folder
                             + (' is' if len(marked) == 1 else ' are') + ' made up for a test, the first ' + marked[0] + '. Made-up records are built only with --made-up.', MADE_UP)
    _, faults = check_folder(records_folder, made_up)
    if faults:
        said = [path + ': ' + f for path, fs in sorted(faults.items()) for f in fs]
        raise BuildError('The records do not pass praxlib check: ' + str(len(said)) + (' fault' if len(said) == 1 else ' faults')
                         + ':\n' + '\n'.join(said), CHECK_FAILS)
    return Site(records, made_up)


def _module_failed(module, when):
    name = module.__name__.rsplit('.', 1)[-1] + '.py'
    return BuildError('The page module ' + name + ' failed ' + when + '. What went wrong, for its builder:\n'
                      + traceback.format_exc().rstrip(), MODULE_FAILED)


def site_files(site):
    """{address: text} for every file of the site."""
    files = {addresses.STYLESHEET: stylesheet()}
    for module in PAGE_MODULES:
        try:
            given = list(module.files(site))
        except Exception:
            raise _module_failed(module, 'while writing its pages')
        for address, text in given:
            if address in files:
                raise BuildError('Two files were given for ' + address + ', the second by ' + module.__name__ + '.', SAME_FILE)
            files[address] = text
    return files


def write(site, out):
    """Write every file of the site, and swap it in for the out folder.

    Return the number of files of the site, those an `after()` wrote included,
    and the marker left out."""
    out = os.path.abspath(out)
    if os.path.exists(out) and not os.path.isdir(out):
        raise BuildError(out + ' is a file. Give a folder to build into.', OUT_FOLDER)
    if os.path.isdir(out) and os.listdir(out) and not os.path.isfile(os.path.join(out, MARKER)):
        raise BuildError(out + ' already holds files that no build wrote. Give an empty or new folder.', OUT_FOLDER)
    files = site_files(site)
    parent, name = os.path.split(out)
    os.makedirs(parent, exist_ok=True)
    fresh = tempfile.mkdtemp(prefix=name + '.building-', dir=parent)
    try:
        written = {}
        for address in sorted(files):
            path = os.path.join(fresh, *addresses.file(address).split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(files[address])
            with open(path, 'rb') as f:
                written[address] = (path, f.read())
        with open(os.path.join(fresh, MARKER), 'w', encoding='utf-8', newline='\n') as f:
            f.write('Written by praxlib build. A later build replaces this folder.\n')
        for module in PAGE_MODULES:
            if hasattr(module, 'after'):
                try:
                    module.after(site, fresh)
                except BuildError:
                    raise
                except Exception:
                    raise _module_failed(module, 'in its work after the pages were written')
                _same_as_written(module, written)
        count = sum(len(names) for _, _, names in os.walk(fresh)) - 1
        # mkdtemp makes a folder only its owner may read; give it the permissions a new folder gets
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(fresh, 0o777 & ~mask)
        _swap(fresh, out)
    except BaseException:
        shutil.rmtree(fresh, ignore_errors=True)
        raise
    return count


def _same_as_written(module, written):
    """Stop if an after() changed or removed a file that a page module wrote."""
    for address, (path, text) in sorted(written.items()):
        try:
            with open(path, 'rb') as f:
                same = f.read() == text
        except OSError:
            same = False
        if not same:
            name = module.__name__.rsplit('.', 1)[-1] + '.py'
            raise BuildError('The page module ' + name + ' changed ' + address + ', which another module wrote, in its work after '
                             'the pages were written. Two modules may not write one file.', SAME_FILE)


def _swap(fresh, out):
    """Put the fresh folder where the out folder is, and remove the earlier build.
    If it cannot, leave the earlier build as it was and say so."""
    cannot = ('The new site could not be put in place of ' + out + ', perhaps because a file in it is open in '
              'another program, so the earlier build is left as it was.')
    if not os.path.exists(out):
        try:
            os.rename(fresh, out)
        except OSError:
            raise BuildError('The new site could not be put at ' + out + '.', OUT_FOLDER)
        return
    old = tempfile.mkdtemp(prefix=os.path.basename(out) + '.old-', dir=os.path.dirname(out))
    os.rmdir(old)
    try:
        os.rename(out, old)
    except OSError:
        raise BuildError(cannot, OUT_FOLDER)
    try:
        os.rename(fresh, out)
    except OSError:
        os.rename(old, out)
        raise BuildError(cannot, OUT_FOLDER)
    shutil.rmtree(old, ignore_errors=True)

def build(records_folder, out, made_up=False):
    """Check, read and write. Return the number of files of the site written."""
    return write(load(records_folder, made_up), out)
