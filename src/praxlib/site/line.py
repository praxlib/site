"""One page for each line, at /l/<id>/, and one for each of its versions, at
/l/<id>/v/<n>/. Belongs to the builder of the line page.

A line has no shared name, so in the frame each page's heading names the line
by its id, until the builder puts the line's statement there. Nothing more of
the page is in the frame.
"""
from . import addresses, layout

KIND = 'line'
VERSION_KIND = 'version'


def files(site):
    for line_id in site.lines:
        address = addresses.line(line_id)
        title = 'Line ' + line_id
        yield address, layout.page(site, address, KIND, line_id, title, layout.heading(title))
        for v in site.versions(line_id):
            address = addresses.version(line_id, v['n'])
            title = 'Version ' + str(v['n']) + ' of line ' + line_id
            yield address, layout.page(site, address, VERSION_KIND, line_id, title, layout.heading(title))
