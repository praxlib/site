"""One page for each method, at /m/<id>/. Belongs to the builder of the method page.

In the frame each page holds the shell and a heading with the method's shared
name, and nothing more of its page.
"""
from . import addresses, layout

KIND = 'method'


def files(site):
    for method_id in site.methods:
        address = addresses.method(method_id)
        name = site.label(method_id)
        yield address, layout.page(site, address, KIND, method_id, name, layout.heading(name))
