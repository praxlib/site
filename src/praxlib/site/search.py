"""The search page, at /search/?q=. Belongs to the builder of Find.

In the frame it holds the shell and a heading, and nothing more of its page.
Search runs in the reader's browser on names.json and Pagefind (contract,
section 2). The builder of Find adds both the script and Pagefind.
"""
from . import addresses, layout

KIND = 'search'
TITLE = 'Search'


def files(site):
    address = addresses.SEARCH
    yield address, layout.page(site, address, KIND, '', TITLE, layout.heading(TITLE))
