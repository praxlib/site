"""What praxlib does not do, at /not/. Belongs to the builder of What it refuses.

In the frame it holds the shell and a heading, and nothing more of its page.
(The module is not called `not`, which Python keeps for itself.)
"""
from . import addresses, layout

KIND = 'not'
TITLE = 'What praxlib does not do'


def files(site):
    address = addresses.NOT
    yield address, layout.page(site, address, KIND, '', TITLE, layout.heading(TITLE))
