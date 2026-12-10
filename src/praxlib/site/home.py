"""The home page, at /, with the search box. Belongs to the builder of Find.

The box sends the words typed to /search/?q=, as a plain form: the home page
holds no script. With scripts off it says what search needs, and links to
pages that need none (search.without_scripts).
"""
from . import addresses, layout, search

KIND = 'home'


def files(site):
    address = addresses.HOME
    body = (layout.heading(layout.SITE_NAME)
            + '<p class="lead">A map of which methods are used in which fields, and for which problems. '
              'Each thing it says names its source, so you can check it there.</p>\n'
            + search.form(address)
            + '<p class="small muted">Describe your problem in your own words, or type a name you know for a method, '
              'even a short form or a name you are not sure how to spell. You need no account.</p>\n'
            + search.without_scripts(address))
    yield address, layout.page(site, address, KIND, '', layout.SITE_NAME, body)
