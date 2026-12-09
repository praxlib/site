"""Screens for the method catalogue, drawn to the first-principles design.
Usage: python3 -I gen2.py <project dir>
Writes Main, Method, Tree and Grid .dc.html files.
"""
import os
import sys

out = sys.argv[1]

INK = '#0E2F2A'
MUTED = '#3F5A55'
LINE = '#D5DFDC'
PALE = '#E8EEEC'
AIM = {
    'calculate': '#FFD23F',
    'estimate': '#FFA3A0',
    'check': '#9BDD8C',
    'choose': '#8AD3F0',
    'make': '#FFB36B',
    'measure': '#7EDDC6',
    'describe': '#F5A9E1',
    'imitate': '#C8B8F5',
    'gather': '#D8D2C2',
}
UL = 'text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px'
H2 = 'margin: 0; font-weight: 800; font-size: 22px; line-height: 1.2'
H3 = 'margin: 0; font-weight: 800; font-size: 18px; line-height: 1.2'
LINK = 'align-self: flex-start; min-height: 44px; display: flex; align-items: center'
BTN1 = f'height: 52px; border: 0; border-radius: 10px; background: {INK}; color: #FFFFFF; font: inherit; font-weight: 800'
BTN2 = f'height: 52px; border: 2px solid {INK}; border-radius: 10px; background: #FFFFFF; color: {INK}; font: inherit; font-weight: 800'


def head(title):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;600;800&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#0E2F2A;text-decoration-thickness:2px;text-underline-offset:3px}}
a:hover{{color:#3F5A55}}
</style>
</helmet>
'''


def root_open(h):
    return f'''<div style="width: 390px; min-height: {h}px; box-sizing: border-box; background: #FFFFFF; color: #0E2F2A; font-family: 'Atkinson Hyperlegible Next', Verdana, sans-serif; font-size: 17px; line-height: 1.5; display: flex; flex-direction: column">
'''


def header(current):
    def nav(name, href):
        if name == current:
            return f'<a href="{href}" aria-current="page" style="min-height: 44px; display: flex; align-items: center; font-size: 16px; font-weight: 800; text-decoration: none">{name}</a>\n'
        return f'<a href="{href}" style="min-height: 44px; display: flex; align-items: center; font-size: 16px; font-weight: 600">{name}</a>\n'
    return f'''<header style="display: flex; align-items: center; justify-content: space-between; padding: 10px 20px">
<a href="Main.dc.html" style="display: flex; align-items: center; gap: 10px; min-height: 44px; text-decoration: none; font-weight: 800; font-size: 18px">
<span aria-hidden="true" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); gap: 3px; width: 27px; height: 27px">
<span style="background: #FFD23F; border-radius: 3px"></span>
<span style="background: #8AD3F0; border-radius: 3px"></span>
<span style="background: #FFA3A0; border-radius: 3px"></span>
<span style="border: 2px dashed #0E2F2A; border-radius: 3px; box-sizing: border-box"></span>
</span>
Method catalogue</a>
<nav aria-label="Main" style="display: flex; gap: 18px">
{nav('Tree', 'Tree.dc.html')}{nav('Grid', 'Grid.dc.html')}</nav>
</header>
'''


def tile(sym, color=None, size=40, fs=18, r=7):
    """A method square. With a colour it is shown under an aim; without, it is uncoloured."""
    base = f'flex: none; width: {size}px; height: {size}px; box-sizing: border-box; border-radius: {r}px; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: {fs}px; line-height: 1'
    if color:
        return f'<span aria-hidden="true" style="{base}; background: {color}">{sym}</span>'
    return f'<span aria-hidden="true" style="{base}; background: #FFFFFF; border: 2px solid {INK}">{sym}</span>'


def swatch(color, size=44, r=8):
    return f'<span aria-hidden="true" style="flex: none; width: {size}px; height: {size}px; border-radius: {r}px; background: {color}"></span>'


def mrow(sym, name, href='#', note=None, color=None, weight=600):
    if note:
        inner = f'<span style="display: flex; flex-direction: column"><span style="{UL}">{name}</span><span style="font-size: 14px; font-weight: 400; color: {MUTED}">{note}</span></span>'
    else:
        inner = f'<span style="{UL}">{name}</span>'
    return f'<a href="{href}" style="display: flex; align-items: center; gap: 12px; min-height: 48px; padding: 2px 0; font-weight: {weight}; line-height: 1.3; text-decoration: none">{tile(sym, color)}{inner}</a>\n'


CHEV_DOWN = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="margin-left: auto"><path d="M4 6l4 4 4-4"/></svg>'
CHEV_RIGHT = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="margin-left: auto"><path d="M6 4l4 4-4 4"/></svg>'


def aim_btn(name, color, count, expanded=False):
    chev = CHEV_DOWN if expanded else CHEV_RIGHT
    state = 'true' if expanded else 'false'
    return f'<button type="button" aria-expanded="{state}" style="display: flex; align-items: center; gap: 12px; min-height: 56px; border: 0; background: none; padding: 0; font: inherit; font-size: 20px; font-weight: 800; color: {INK}; text-align: left">{swatch(color)}<span style="display: flex; flex-direction: column; line-height: 1.2"><span>{name}</span><span style="font-size: 14px; font-weight: 400; color: {MUTED}">{count}</span></span>{chev}</button>\n'


def tail(h, script):
    return f'''</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":390,"height":{h}}}}}'>
{script}
</script>
</body>
</html>
'''


EMPTY_SCRIPT = '''class Component extends DCLogic {
renderVals() {
return {};
}
}'''


# ---------------------------------------------------------------- 1 Home
def home(h):
    s = head('Home') + root_open(h) + header(None)
    s += '<main style="display: flex; flex-direction: column; gap: 44px; padding: 14px 20px 36px">\n'

    # hero
    wall = [('Ia', AIM['calculate']), ('Sp', AIM['estimate']), ('Id', AIM['check']), ('Fb', AIM['choose']), ('Be', AIM['calculate']), ('Ir', AIM['check']),
            ('Dd', AIM['estimate']), ('Kf', None), ('Mp', None), ('Vi', None), ('Ff', None), ('?', 'dashed')]
    s += '<section style="display: flex; flex-direction: column; gap: 16px">\n'
    s += '<div role="img" aria-label="Twelve squares: seven methods coloured by aim, four methods with no use recorded yet, and one square nobody has looked at" style="display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 6px; font-weight: 800; font-size: 20px; line-height: 1">\n'
    for sym, c in wall:
        if c == 'dashed':
            s += f'<span style="height: 53px; box-sizing: border-box; border-radius: 8px; border: 2px dashed {INK}; display: flex; align-items: center; justify-content: center">{sym}</span>\n'
        elif c is None:
            s += f'<span style="height: 53px; box-sizing: border-box; border-radius: 8px; border: 2px solid {INK}; display: flex; align-items: center; justify-content: center">{sym}</span>\n'
        else:
            s += f'<span style="height: 53px; border-radius: 8px; background: {c}; display: flex; align-items: center; justify-content: center">{sym}</span>\n'
    s += '</div>\n'
    s += f'''<h1 style="margin: 8px 0 0; font-weight: 800; font-size: 34px; line-height: 1.1">Find the method another field already uses</h1>
<p style="margin: 0; color: {MUTED}">Describe your problem in plain words, or look up a method by any of its names.</p>
<form style="display: flex; flex-direction: column; gap: 8px; margin: 4px 0 0">
<label for="q" style="font-size: 15px; font-weight: 600">Search methods, problems and any field's own words</label>
<input id="q" type="search" placeholder="limits on the result of a calculation" style="height: 52px; box-sizing: border-box; border: 2px solid {INK}; border-radius: 10px; padding: 0 14px; font: inherit; background: #FFFFFF; color: {INK}">
<button type="button" style="{BTN1}">Search</button>
</form>
</section>
'''

    # aims
    def aim_row(name, color, meaning, count, last=False):
        border = '' if last else f'; border-bottom: 1px solid {LINE}'
        return f'''<a href="Tree.dc.html" style="display: flex; align-items: center; gap: 14px; padding: 10px 0; text-decoration: none{border}">
{swatch(color)}
<span style="display: flex; flex-direction: column; flex: 1; min-width: 0">
<span style="display: flex; align-items: baseline; justify-content: space-between; gap: 10px"><span style="font-size: 18px; font-weight: 800; {UL}">{name}</span><span style="flex: none; font-size: 15px; color: {MUTED}">{count}</span></span>
<span style="font-size: 15px; line-height: 1.35; color: {MUTED}">{meaning}</span>
</span>
</a>
'''
    s += '<section style="display: flex; flex-direction: column">\n'
    s += f'<h2 style="margin: 0 0 6px; font-weight: 800; font-size: 22px; line-height: 1.2">What are you trying to do?</h2>\n'
    s += aim_row('Estimate', AIM['estimate'], 'Work out what you cannot observe directly', '4 problems')
    s += aim_row('Calculate', AIM['calculate'], 'Get a value, or sure limits on it', '3 problems')
    s += aim_row('Check', AIM['check'], 'Show a statement always holds, or fails', '2 problems')
    s += aim_row('Choose', AIM['choose'], 'Find the best option, or an allowed one', '1 problem', last=True)
    s += f'<p style="margin: 12px 0 0; font-size: 16px; color: {MUTED}">Five more aims have no problems yet: measure, make, gather, describe and imitate.</p>\n'
    s += f'<a href="Tree.dc.html" style="{LINK}; font-weight: 800">Browse by field</a>\n'
    s += f'<a href="Grid.dc.html" style="{LINK}; font-weight: 800">Compare fields on one problem</a>\n'
    s += '</section>\n'

    # one method, two names
    s += f'''<section style="display: flex; flex-direction: column; gap: 14px">
<h2 style="{H2}">One method under two names</h2>
<div style="display: flex; align-items: center; gap: 14px">
{tile('Sp', None, 53, 20, 8)}
<span style="font-size: 20px; font-weight: 800; line-height: 1.2">Sum-product algorithm</span>
</div>
<dl style="margin: 0; display: grid; grid-template-columns: 132px minmax(0, 1fr); column-gap: 14px; row-gap: 10px; font-size: 16px; line-height: 1.35">
<dt style="color: {MUTED}">Artificial Intelligence</dt><dd style="margin: 0; font-weight: 600">Belief propagation</dd>
<dt style="color: {MUTED}">Computer Networks and Communications</dt><dd style="margin: 0; font-weight: 600">Sum-product algorithm</dd>
</dl>
<p style="margin: 0; font-size: 16px; color: {MUTED}">The steps are the same, so the catalogue keeps one record.</p>
<h3 style="{H3}">Linked to it</h3>
<div style="display: flex; flex-direction: column; gap: 4px">
{mrow('Kf', 'Kalman filter', note='A special case, under conditions')}{mrow('Mp', 'Max-product algorithm', note='The same steps with one changed')}{mrow('Be', 'Bethe approximation', note='The same result, under conditions')}</div>
<a href="Method.dc.html" style="{LINK}; font-weight: 800">Open this method</a>
</section>
'''

    # squares nobody has looked at
    s += f'''<section style="display: flex; gap: 14px; align-items: flex-start">
<span aria-hidden="true" style="flex: none; width: 53px; height: 53px; box-sizing: border-box; border-radius: 8px; border: 2px dashed {INK}; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 20px; line-height: 1">?</span>
<div style="display: flex; flex-direction: column; gap: 4px">
<h2 style="{H2}">Squares nobody has looked at</h2>
<p style="margin: 0; font-size: 16px; color: {MUTED}">A dashed square means nobody has looked yet. That is different from a search that looked and found nothing.</p>
<a href="Grid.dc.html" style="{LINK}; font-weight: 800">See them on a grid</a>
</div>
</section>
'''

    # footer
    s += f'''<footer style="display: flex; flex-direction: column; padding-top: 20px; border-top: 1px solid {LINE}">
<p style="margin: 0 0 4px; font-size: 15px; color: {MUTED}">Every claim shows its source, the words found there and how far it has been checked.</p>
<a href="#" style="{LINK}; font-size: 16px; font-weight: 600">How checking works</a>
<a href="#" style="{LINK}; font-size: 16px; font-weight: 600">Take a job with your own AI</a>
</footer>
'''
    s += '</main>\n'
    return s + tail(h, EMPTY_SCRIPT)


# ---------------------------------------------------------------- 2 Method page
def method(h):
    s = head('Method page') + root_open(h) + header(None)
    s += '<main style="display: flex; flex-direction: column; gap: 44px; padding: 4px 20px 36px">\n'

    # A identity
    steps = ['Draw the unknowns, and the scores that link them, as a network.',
             'Each unknown tells each linked score what the other scores have told it.',
             'Each score tells each linked unknown the total fit for each of its values, added over the others.',
             'Repeat until the messages stop changing.',
             "Each unknown's answer is the product of the messages it received."]
    s += f'''<section style="display: flex; flex-direction: column; gap: 14px">
<nav aria-label="Where this sits" style="display: flex; align-items: center; gap: 8px; font-size: 16px">
<a href="Tree.dc.html" style="min-height: 44px; display: flex; align-items: center; font-weight: 600">Tree</a>
<span aria-hidden="true">/</span>
<span style="color: {MUTED}">Sum-product algorithm</span>
</nav>
<div style="display: flex; align-items: center; gap: 16px">
<div aria-hidden="true" style="flex: none; position: relative; width: 100px; height: 100px; box-sizing: border-box; border-radius: 14px; border: 3px solid {INK}; background: #FFFFFF; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 46px; line-height: 1">Sp<span style="position: absolute; top: 7px; left: 9px; font-size: 16px; font-weight: 600">3</span></div>
<div style="display: flex; flex-direction: column; gap: 6px">
<h1 style="margin: 0; font-weight: 800; font-size: 30px; line-height: 1.1">Sum-product algorithm</h1>
<span style="font-size: 16px; line-height: 1.35; color: {MUTED}">Carried out by calculation. Used in 3 fields.</span>
</div>
</div>
<p style="margin: 0; font-size: 18px">Each part of a network of linked unknowns keeps telling its neighbours what it now believes about them, until the beliefs settle.</p>
<p style="margin: 0; font-size: 16px; color: {MUTED}"><strong style="font-weight: 800; color: {INK}">Also called</strong> belief propagation, in Artificial Intelligence.</p>
<div style="display: flex; align-items: center; gap: 10px; font-size: 16px; color: {MUTED}">{swatch(AIM['estimate'], 24, 5)}<span>Its problems sit under one aim: <strong style="font-weight: 800; color: {INK}">Estimate</strong></span></div>
<h2 style="{H3}; margin-top: 8px">The steps</h2>
<ol style="margin: 0; padding-left: 22px; display: flex; flex-direction: column; gap: 6px; font-size: 15px">
'''
    for st in steps:
        s += f'<li>{st}</li>\n'
    s += '</ol>\n</section>\n'

    # B where it is used
    def use(field, written, problem, facts, state, limits=None, last=False):
        border = '' if last else f'; border-bottom: 1px solid {LINE}'
        lim = f'<span style="font-size: 15px; color: {MUTED}">{limits}</span>\n' if limits else ''
        return f'''<div style="display: flex; flex-direction: column; gap: 4px; padding: 10px 0 16px{border}">
<a href="#" style="align-self: flex-start; min-height: 44px; display: flex; align-items: center; font-size: 18px; font-weight: 800; line-height: 1.2">{field}</a>
<span style="font-size: 15px; color: {MUTED}">{written}</span>
<span style="line-height: 1.35">{problem}</span>
<span style="font-size: 15px"><strong style="font-weight: 800">{facts[0]}</strong> {facts[1]}</span>
{lim}<div style="display: flex; align-items: center; gap: 8px; margin-top: 4px; font-size: 15px; color: {MUTED}"><span aria-hidden="true" style="flex: none; width: 12px; height: 12px; border-radius: 3px; background: {INK}"></span><span>{state}</span></div>
</div>
'''
    s += f'<section style="display: flex; flex-direction: column">\n<h2 style="margin: 0 0 2px; font-weight: 800; font-size: 22px; line-height: 1.2">Where it is used</h2>\n'
    s += use('Artificial Intelligence', 'The source writes: artificial intelligence',
             'To find how likely each value of each unknown is.',
             ('Use recorded.', 'The source does not say how common it is or how well it holds up.'),
             'Checked, 1 source')
    s += use('Computer Networks and Communications', 'The source writes: digital communications',
             'To recover a message that arrived with errors.',
             ('Works.', 'How common it is: not stated.'),
             'Reviewed, 2 sources')
    s += use('Physics and Astronomy', 'Filed one level up: no node for quantum error correction',
             'To correct errors in a quantum code.',
             ('Works within limits.', 'Combined with: BP+OSD.'),
             'Checked, 1 source',
             limits='Limits, in the source&#39;s words: [WORDS FROM THE SOURCE]', last=True)
    s += f'<a href="Grid.dc.html" style="{LINK}; font-weight: 800">Compare across fields</a>\n</section>\n'

    # C how it is linked
    def linked(sym, name, note=None):
        return mrow(sym, name, note=note)
    s += f'''<section style="display: flex; flex-direction: column; gap: 12px">
<h2 style="{H2}">How it is linked</h2>
<h3 style="{H3}; margin-top: 4px">Can be derived as special cases of it</h3>
<div style="display: flex; flex-direction: column; gap: 4px">
{linked('Kf', 'Kalman filter', 'When the network has no loops and every score is a bell curve')}{linked('Fw', 'Forward-backward algorithm', 'When the unknowns are the hidden states of a chain')}{linked('Ff', 'Fast Fourier transform', 'A search on [DATE] found nobody computing it this way')}</div>
<h3 style="{H3}; margin-top: 12px">Same steps with one changed</h3>
<div style="display: flex; flex-direction: column; gap: 4px">
{linked('Mp', 'Max-product algorithm', 'Keeps the single best fit instead of adding up all fits')}</div>
<h3 style="{H3}; margin-top: 12px">Gives the same result under conditions</h3>
<div style="display: flex; flex-direction: column; gap: 4px">
{linked('Be', 'Bethe approximation', 'Only where the messages have stopped changing')}</div>
</section>
'''

    # D other fields
    def other(sample, title, text):
        return f'<div style="display: flex; align-items: center; gap: 14px">{sample}<span style="display: flex; flex-direction: column; line-height: 1.35"><span style="font-weight: 600">{title}</span><span style="font-size: 15px; color: {MUTED}">{text}</span></span></div>\n'
    cell = 'flex: none; width: 44px; height: 44px; box-sizing: border-box; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; line-height: 1'
    s += f'''<section style="display: flex; flex-direction: column; gap: 12px">
<h2 style="{H2}">Other fields</h2>
{other(f'<span aria-hidden="true" style="{cell}; background: {PALE}">none</span>', 'Social Sciences', 'Looked on [DATE], none found')}{other(f'<span aria-hidden="true" style="{cell}; border: 2px solid {INK}">leads</span>', 'Medicine', '[N] papers mention a name; nobody has read them')}{other(f'<span aria-hidden="true" style="{cell}; border: 2px dashed {INK}; font-size: 18px">?</span>', 'Every other field', 'Not looked')}<p style="margin: 0; font-size: 16px; color: {MUTED}">None found is a dated search. It does not say the method is unused there.</p>
<a href="Grid.dc.html" style="{LINK}; font-weight: 800">See this method on a grid</a>
</section>
'''

    # E packages
    def pkg(name, part):
        return f'<dt style="font-weight: 600">{name}</dt><dd style="margin: 0; color: {MUTED}">{part}</dd>\n'
    s += f'''<section style="display: flex; flex-direction: column; gap: 12px">
<h2 style="{H2}">Packages that implement it</h2>
<p style="margin: 0; font-size: 16px; color: {MUTED}">A package is listed only when its own text names the method.</p>
<dl style="margin: 0; display: grid; grid-template-columns: 96px minmax(0, 1fr); column-gap: 14px; row-gap: 10px; font-size: 16px; line-height: 1.35">
{pkg('libDAI', '[PART OF THE PACKAGE, AS WRITTEN]')}{pkg('ldpc', '[PART OF THE PACKAGE, AS WRITTEN]')}{pkg('pgmpy', '[PART OF THE PACKAGE, AS WRITTEN]')}</dl>
<span style="font-size: 16px; color: {MUTED}">and [N] more</span>
</section>
'''

    # F explained elsewhere
    s += f'''<section style="display: flex; flex-direction: column">
<h2 style="margin: 0 0 4px; font-weight: 800; font-size: 22px; line-height: 1.2">Explained elsewhere</h2>
<a href="#" style="{LINK}; font-weight: 600; line-height: 1.3; padding: 6px 0">Factor graphs and the sum-product algorithm, a 2001 paper</a>
<span style="min-height: 44px; display: flex; align-items: center; color: {MUTED}">[LINK TO A GUIDE OR TEXTBOOK]</span>
</section>
'''

    # G jobs
    s += f'''<section style="display: flex; flex-direction: column; gap: 10px">
<h2 style="{H2}">Open jobs on this method</h2>
<p style="margin: 0">[N] jobs are waiting. Point your own AI at one, or paste its prompt into any chat app.</p>
<ul style="margin: 0; padding-left: 22px; font-size: 16px; color: {MUTED}">
<li>Read: [N] sources to go through</li>
<li>Search: [N] fields nobody has looked at</li>
</ul>
<button type="button" style="{BTN1}">Take a job</button>
<a href="#" style="{LINK}; font-weight: 600">How contributing works</a>
</section>
'''

    # H edits
    s += f'''<section style="display: flex; flex-direction: column; gap: 6px; padding-top: 24px; border-top: 1px solid {LINE}">
<button type="button" style="{BTN2}">Add a name from another field</button>
<a href="#" style="{LINK}; font-weight: 600">Suggest a merge or a split</a>
<a href="#" style="{LINK}; font-weight: 600">Flag an error</a>
<p style="margin: 8px 0 0; font-size: 15px; color: {MUTED}">Records: [MAP LICENCE]. Each claim links to its own source.</p>
</section>
'''
    s += '</main>\n'
    return s + tail(h, EMPTY_SCRIPT)


# ---------------------------------------------------------------- 3 Tree
def tree(h):
    s = head('Tree') + root_open(h) + header('Tree')
    s += '<main style="display: flex; flex-direction: column; gap: 22px; padding: 10px 20px 36px">\n'
    s += '<h1 style="margin: 0; font-weight: 800; font-size: 34px; line-height: 1.1">Tree</h1>\n'
    s += f'<div role="group" aria-label="Arrange the tree" style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0; border-bottom: 1px solid {LINE}">\n'
    for key, label in (('problem', 'By problem'), ('field', 'By field')):
        s += f'<button type="button" aria-pressed="{{{{ {key}On }}}}" onClick="{{{{ show{key.capitalize()} }}}}" style="height: 48px; border: 0; border-bottom: 4px solid {{{{{key}Line}}}}; background: none; padding: 0; font: inherit; font-size: 16px; font-weight: {{{{{key}Weight}}}}; color: {INK}">{label}</button>\n'
    s += '</div>\n'
    s += f'''<div style="display: flex; flex-direction: column; gap: 8px">
<label for="f" style="font-size: 15px; font-weight: 600">Filter the tree</label>
<input id="f" type="search" placeholder="any name, from any field" style="height: 52px; box-sizing: border-box; border: 2px solid {INK}; border-radius: 10px; padding: 0 14px; font: inherit; background: #FFFFFF; color: {INK}">
</div>
'''

    def ptitle(t):
        return f'<h2 style="margin: 0; font-weight: 800; font-size: 18px; line-height: 1.25">{t}</h2>\n'

    def gw(given, wanted):
        return (f'<p style="margin: 0; font-size: 15px; line-height: 1.35; color: {MUTED}"><strong style="font-weight: 800">Given</strong> {given}</p>\n'
                f'<p style="margin: 0; font-size: 15px; line-height: 1.35; color: {MUTED}"><strong style="font-weight: 800">Wanted</strong> {wanted}</p>\n')

    def sub(t):
        return f'<span style="margin-top: 10px; font-size: 15px; color: {MUTED}">{t}</span>\n'

    def block_open(gap=6):
        return f'<div style="display: flex; flex-direction: column; gap: {gap}px; margin-left: 4px; padding-left: 16px; border-left: 2px solid {LINE}">\n'

    E = AIM['estimate']
    # by problem
    s += '<sc-if value="{{ problemOn }}" hint-placeholder-val="{{ true }}">\n<div style="display: flex; flex-direction: column; gap: 6px">\n'
    s += f'<p style="margin: 0 0 8px; font-size: 16px; color: {MUTED}">A problem is written in plain words, as what is given and what is wanted. Each lists the methods recorded for it.</p>\n'
    s += aim_btn('Estimate', E, '4 problems', True)
    s += block_open()
    s += ptitle('How likely each value of each unknown is')
    s += gw('many unknowns, and a score for how well each small group of them fits together.', 'for each unknown on its own, how likely each of its values is.')
    s += mrow('Sp', 'Sum-product algorithm', 'Method.dc.html', 'Artificial Intelligence', E, 800)
    s += block_open()
    s += sub('A narrower problem')
    s += ptitle('The message most likely sent')
    s += mrow('Sp', 'Sum-product algorithm', 'Method.dc.html', 'Computer Networks and Communications', E, 800)
    s += block_open()
    s += sub('A narrower problem')
    s += ptitle('A correction for a quantum code')
    s += mrow('Sp', 'Sum-product algorithm', 'Method.dc.html', 'Physics and Astronomy, works within limits', E, 800)
    s += '</div>\n</div>\n'
    s += '<div style="height: 10px"></div>\n'
    s += ptitle('How much of a difference is due to a change')
    s += gw('a group that got a change and a group that did not, each measured before and after.', 'how much of the difference is due to the change.')
    s += mrow('Dd', 'Difference-in-differences', note='Economics, Epidemiology, Public Health', color=E)
    s += '</div>\n'
    s += aim_btn('Calculate', AIM['calculate'], '3 problems')
    s += aim_btn('Check', AIM['check'], '2 problems')
    s += aim_btn('Choose', AIM['choose'], '1 problem')
    s += f'<p style="margin: 10px 0 0; font-size: 16px; color: {MUTED}">Five more aims have no problems yet: measure, make, gather, describe and imitate.</p>\n'
    s += '</div>\n</sc-if>\n'

    # by field
    def group_title(t):
        return f'<h2 style="margin: 0; font-weight: 800; font-size: 20px; line-height: 1.25">{t}</h2>\n'
    s += '<sc-if value="{{ fieldOn }}" hint-placeholder-val="{{ false }}">\n<div style="display: flex; flex-direction: column; gap: 10px">\n'
    s += f'<p style="margin: 0 0 8px; font-size: 16px; color: {MUTED}">Fields come from a borrowed tree. Each lists the methods used there, under the name that field gives them.</p>\n'
    s += group_title('Computer Science')
    s += block_open(2) + sub('Artificial Intelligence')
    s += mrow('Sp', 'Belief propagation', 'Method.dc.html', 'The sum-product algorithm', E)
    s += mrow('Ia', 'Interval bound propagation', note='Interval arithmetic', color=AIM['calculate'])
    s += mrow('Fb', 'Bounds propagation', note='Bounds tightening; the source writes CP', color=AIM['choose'])
    s += sub('Software') + mrow('Id', 'Interval domain', color=AIM['check'])
    s += sub('Computer Networks and Communications') + mrow('Sp', 'Sum-product algorithm', 'Method.dc.html', color=E)
    s += '</div>\n'
    s += '<div style="height: 14px"></div>\n'
    s += group_title('Physics and Astronomy')
    s += block_open(2)
    s += mrow('Sp', 'Sum-product algorithm', 'Method.dc.html', 'Filed here: no node for quantum error correction', E)
    s += sub('Statistical and Nonlinear Physics') + mrow('Be', 'Bethe approximation', color=AIM['calculate'])
    s += '</div>\n'
    s += '<div style="height: 14px"></div>\n'
    s += group_title('Economics, Econometrics and Finance')
    s += block_open(2) + sub('Economics and Econometrics') + mrow('Dd', 'Differences-in-differences estimation', note='Difference-in-differences', color=E)
    s += '</div>\n'
    s += '</div>\n</sc-if>\n'
    s += '</main>\n'
    script = '''class Component extends DCLogic {
renderVals() {
const mode = (this.state && this.state.mode) || 'problem';
const line = (m) => mode === m ? '#0E2F2A' : 'transparent';
const weight = (m) => mode === m ? 800 : 600;
return {
problemOn: mode === 'problem', fieldOn: mode === 'field',
problemLine: line('problem'), fieldLine: line('field'),
problemWeight: weight('problem'), fieldWeight: weight('field'),
showProblem: () => this.setState({ mode: 'problem' }),
showField: () => this.setState({ mode: 'field' })
};
}
}'''
    return s + tail(h, script)


# ---------------------------------------------------------------- 4 Grid
def grid(h):
    E = AIM['estimate']
    s = head('Cross-field grid') + root_open(h) + header('Grid')
    s += '<main style="display: flex; flex-direction: column; gap: 30px; padding: 10px 20px 36px">\n'
    s += f'''<div style="display: flex; flex-direction: column; gap: 10px">
<h1 style="margin: 0; font-weight: 800; font-size: 34px; line-height: 1.1">Cross-field grid</h1>
<p style="margin: 0; color: {MUTED}">One problem at a time. Methods recorded for it run down the side, and fields run across the top.</p>
</div>
<div style="display: flex; flex-direction: column; gap: 8px">
<label for="pr" style="font-size: 15px; font-weight: 600">Problem</label>
<select id="pr" style="height: 52px; box-sizing: border-box; border: 2px solid {INK}; border-radius: 10px; padding: 0 12px; font: inherit; background: #FFFFFF; color: {INK}">
<option>How likely each unknown's values are</option>
<option>Sure limits on a calculation</option>
<option>Smaller ranges that keep every solution</option>
<option>Effect of a change</option>
</select>
<div style="display: flex; align-items: center; gap: 10px; font-size: 15px; color: {MUTED}">{swatch(E, 24, 5)}<span>Under the aim Estimate. Narrower problems are included.</span></div>
<label style="min-height: 44px; display: flex; align-items: center; gap: 10px"><input type="checkbox" style="flex: none; width: 22px; height: 22px; margin: 0; accent-color: {INK}">Show only squares nobody has looked at</label>
</div>
'''
    fields = [('AI', 'Artificial Intelligence'), ('Net', 'Computer Networks and Communications'), ('Phys', 'Physics and Astronomy'), ('Soc', 'Social Sciences'), ('Med', 'Medicine, your field')]
    # cell codes: w works, l limits, u used (not stated), n none found, d leads, 0 not looked, c candidate, s selected candidate
    methods = [('Sp', 'Sum-product algorithm', 'Method.dc.html', ['u', 'w', 'l', 'n', '0']),
               ('Mp', 'Max-product algorithm', '#', ['d', 'd', 's', '0', '0']),
               ('Kf', 'Kalman filter', '#', ['c', 'd', 'c', '0', '0'])]
    words = {'w': ('works', 'use recorded, works'), 'l': ('limits', 'use recorded, works within limits'), 'u': ('used', 'use recorded, outcome not stated')}
    base = 'position: relative; height: 54px; box-sizing: border-box; border-radius: 8px; font: inherit; font-weight: 800; line-height: 1; padding: 0; color: #0E2F2A'
    dot = f'<span aria-hidden="true" style="position: absolute; top: 5px; right: 5px; width: 9px; height: 9px; border-radius: 50%; background: {INK}"></span>'
    s += '<section aria-label="Methods by field for this problem" style="display: flex; flex-direction: column; gap: 14px">\n'
    s += '<div style="display: grid; grid-template-columns: 54px repeat(5, minmax(0, 1fr)); gap: 6px; align-items: center">\n<span></span>\n'
    for ab, full in fields:
        s += f'<abbr title="{full}" style="text-align: center; font-size: 15px; font-weight: 600; text-decoration: none">{ab}</abbr>\n'
    unlooked = 0
    for sym, name, href, cells in methods:
        s += f'<a href="{href}" aria-label="{name}" style="height: 54px; border-radius: 8px; background: {E}; display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 800; line-height: 1; text-decoration: none">{sym}</a>\n'
        for (ab, full), c in zip(fields, cells):
            where = f'{name} in {full}'
            if c in words:
                s += f'<button type="button" aria-label="{where}: {words[c][1]}" style="{base}; font-size: 13px; border: 0; background: {E}">{words[c][0]}</button>\n'
            elif c == 'n':
                s += f'<button type="button" aria-label="{where}: looked, none found" style="{base}; font-size: 13px; border: 0; background: {PALE}">none</button>\n'
            elif c == 'd':
                s += f'<button type="button" aria-label="{where}: leads, not read" style="{base}; font-size: 13px; border: 2px solid {INK}; background: #FFFFFF">leads</button>\n'
            elif c == '0':
                unlooked += 1
                s += f'<button type="button" aria-label="{where}: not looked" style="{base}; font-size: 20px; border: 2px dashed {INK}; background: #FFFFFF">?</button>\n'
            elif c == 'c':
                unlooked += 1
                s += f'<button type="button" aria-label="{where}: not looked, candidate for transfer" style="{base}; font-size: 20px; border: 2px dashed {INK}; background: #FFFFFF">?{dot}</button>\n'
            elif c == 's':
                unlooked += 1
                s += f'<button type="button" aria-pressed="true" aria-label="{where}: not looked, candidate for transfer, selected" style="{base}; font-size: 20px; border: 3px solid {INK}; background: #FFFFFF; outline: 3px solid {E}; outline-offset: 2px">?{dot}</button>\n'
    s += '</div>\n'
    s += f'<p style="margin: 0; font-weight: 800">{unlooked} squares nobody has looked at in this view</p>\n'
    s += '<dl style="margin: 0; display: grid; grid-template-columns: 44px minmax(0, 1fr); column-gap: 10px; row-gap: 4px; font-size: 15px; line-height: 1.4">\n'
    for sym, name, href, cells in methods:
        s += f'<dt style="font-weight: 800">{sym}</dt><dd style="margin: 0">{name}</dd>\n'
    for ab, full in fields:
        s += f'<dt style="font-weight: 600; color: {MUTED}">{ab}</dt><dd style="margin: 0; color: {MUTED}">{full}</dd>\n'
    s += '</dl>\n</section>\n'

    # key
    def key(sample, text):
        return f'<div style="display: flex; align-items: center; gap: 12px; font-size: 16px; line-height: 1.35">{sample}<span>{text}</span></div>\n'
    kb = 'flex: none; position: relative; width: 44px; height: 44px; box-sizing: border-box; border-radius: 7px; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 800; line-height: 1'
    s += f'<section style="display: flex; flex-direction: column; gap: 10px">\n<h2 style="{H2}">Key</h2>\n'
    s += key(f'<span aria-hidden="true" style="{kb}; background: {E}">works</span>', 'Use recorded. The word says how well it holds up: works, limits, short, or used when the source does not say.')
    s += key(f'<span aria-hidden="true" style="{kb}; border: 2px solid {INK}">leads</span>', 'Leads, not read. A search found papers that mention the name.')
    s += key(f'<span aria-hidden="true" style="{kb}; background: {PALE}">none</span>', 'Looked, none found. A dated search, not proof of no use.')
    s += key(f'<span aria-hidden="true" style="{kb}; border: 2px dashed {INK}; font-size: 18px">?</span>', 'Not looked.')
    s += key(f'<span aria-hidden="true" style="{kb}; border: 2px dashed {INK}; font-size: 18px">?{dot}</span>', 'Candidate for transfer. The field already uses another method for this problem.')
    s += '</section>\n'

    # detail
    s += f'''<section style="display: flex; flex-direction: column; gap: 10px; padding: 18px; border: 2px dashed {INK}; border-radius: 14px">
<h2 style="{H2}">Max-product algorithm in Physics and Astronomy</h2>
<p style="margin: 0">Nobody has looked yet.</p>
<p style="margin: 0">A candidate for transfer: this field already uses the sum-product algorithm for the same problem.</p>
<p style="margin: 0; color: {MUTED}">That is a fact about the records. It is not a forecast that the method will work here.</p>
<button type="button" style="margin-top: 6px; {BTN1}">Run a search</button>
<button type="button" style="{BTN2}">Record a use from a source</button>
<a href="Method.dc.html" style="{LINK}; font-weight: 600">Open the method</a>
</section>
'''
    s += '</main>\n'
    return s + tail(h, EMPTY_SCRIPT)


HEIGHTS = {'Main': 2400, 'Method': 3900, 'Tree': 1700, 'Grid': 2060}
if __name__ == '__main__':
    files = {'Main': home, 'Method': method, 'Tree': tree, 'Grid': grid}
    for name, fn in files.items():
        with open(os.path.join(out, name + '.dc.html'), 'w', encoding='utf-8') as fh:
            fh.write(fn(HEIGHTS[name]))
    print('ok', HEIGHTS)
