"""The home page, at /, with the search box. Belongs to the builder of Find.

In the frame it holds the shell and a heading, and nothing more of its page.
"""
from . import addresses, layout

KIND = 'home'


def files(site):
    address = addresses.HOME
    body = layout.heading(layout.SITE_NAME)
    yield address, layout.page(site, address, KIND, '', layout.SITE_NAME, body)
