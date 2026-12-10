"""One page for each problem, at /p/<id>/. Belongs to the builder of the problem page.

In the frame each page holds the shell and a heading with the problem's shared
name, and nothing more of its page.
"""
from . import addresses, layout

KIND = 'problem'


def files(site):
    for problem_id in site.problems:
        address = addresses.problem(problem_id)
        name = site.label(problem_id)
        yield address, layout.page(site, address, KIND, problem_id, name, layout.heading(name))
