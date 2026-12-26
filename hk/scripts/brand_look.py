#!/usr/bin/env python3
"""Give every page of this city the ChurchMaps brand look (Marine 1.2, direction A).

The rest of churchmaps.org is branded by tools/brand_shell.py and tools/map_shell.py in the
main repository (freddylaw17.github.io). This city lives in its own repository, so this script
does the same two jobs here, idempotently:

  content pages  the shared header and fonts from scripts/brand/ (copies of the main
                 repository's brand/header.snippet and brand/fonts.snippet), class "cm" on
                 <body>, a skip-link target, and the retired purple and grey-violet neutrals
                 swapped for the brand colours. The stylesheet itself is /brand/brand.css,
                 served by the main repository on the same site.
  the map page   Marine masthead with the ChurchMaps mark as the home link, Lora and DM Sans,
                 Marine for the retired purple in both themes. The map's colour ramp, legend
                 wording and dark theme are not touched.

scripts/build_area_pages.py calls apply() on every page it writes, so its --check still holds.
    python3 scripts/brand_look.py            # apply to every page
    python3 scripts/brand_look.py --check    # exit 1 if a page lacks the brand look (CI)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKIP_TOP = {'scripts', 'tests', 'vendor', 'node_modules', 'data', 'exports', 'osbase', 't3d', 'bm'}
FONTS_RE = re.compile(r'<!-- brand:fonts -->.*?<!-- /brand:fonts -->\n?', re.S)
HEADER_RE = re.compile(r'<!-- brand:header -->.*?<!-- /brand:header -->\n?', re.S)
MAP_RE = re.compile(r'<!-- brand:map -->.*?<!-- /brand:map -->', re.S)
OLD_FONTS_RE = re.compile(r'<link[^>]*fonts\.googleapis\.com/css2\?family=Bricolage[^>]*>\n?')
TOPBAR = '<header class="topbar">'
NEUTRALS = {'#17192a': '#10263F',
            '#fbfbfd': '#F7F6EF', '#f7f7fb': '#F7F6EF', '#f6f6fa': '#F7F6EF',
            '#4a4e69': '#455C72', '#5d6278': '#455C72', '#555a70': '#455C72',
            '#e3e4ec': '#D5DCE3', '#d9dce6': '#D5DCE3', '#e5e8f0': '#D5DCE3', '#dfe1ea': '#D5DCE3',
            '#eef0f4': '#E4EDF7', '#efeafa': '#E4EDF7'}
NEUTRAL_RE = re.compile('|'.join(NEUTRALS) + r'(?![0-9a-f])', re.I)
# the map page: light theme first, then the dark theme's accent family
MAP_SWAP = [('#3b2a8c', '#1D426F'), ('#b9a8ff', '#A9C8EC'), ('#17142e', '#10263F'), ('#2c2650', '#1D3A5C'),
            ('#17192a', '#10263F'), ('#5d6278', '#455C72'), ('#d9dce6', '#D5DCE3'), ('#eef0f4', '#F7F6EF')]
MARK = ('<svg class="cm-mark" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 78" fill="currentColor">'
        '<path fill-rule="evenodd" d="M0 1L22 11L22 78L0 68ZM25 11L50 0L75 11L75 78L50 68L25 78ZM78 11L100 1L100 68L78 78Z'
        'M45 13L55 13L55 27L70 27L70 37L55 37L55 64L45 64L45 37L30 37L30 27L45 27Z"/></svg>')
HOME = '<a class="cm-home" href="/" aria-label="ChurchMaps home">' + MARK + '</a>'
# The map page adds styles further down the document, so the masthead rules are !important.
MAP_CSS = '''<!-- brand:map --><link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,600;9..40,700&family=Lora:wght@400;500&display=swap" onload="this.onload=null;this.rel='stylesheet'"><style id="cm-map">
.topbar{background:#1D426F!important;color:#fff!important;border-bottom:0!important}
.topbar .brand{display:%(brand)s!important;%(grid)salign-items:center!important}
.topbar .cm-home{%(row)sdisplay:flex!important;align-items:center;justify-content:center;flex:none;min-width:40px;min-height:44px;color:#fff!important;margin:0 8px 0 -4px}
.topbar .cm-mark{height:26px;width:auto;display:block}
.topbar .title{font-weight:500!important;letter-spacing:-.005em!important;color:#fff!important}
.topbar .title em{color:#fff!important;font-weight:400!important}
.topbar .eyebrow,.topbar .byline{color:#E4EDF7!important}
.topbar a{color:#fff!important}
.topbar :focus-visible{outline-color:#FFBD58!important}
.topbar .views{background:rgba(255,255,255,.12)!important;border-color:rgba(255,255,255,.28)!important;border-radius:6px!important}
.topbar .views button{color:#fff!important;border-radius:4px!important}
.topbar .views button[aria-pressed=true]{background:#F7F6EF!important;color:#10263F!important}
.topbar .views button[aria-pressed=true] *{color:#10263F!important}
.topbar .uxcopy,.topbar .ibtn,.topbar .tbact>button,.topbar .xbtn{background:transparent!important;color:#fff!important;border:1px solid rgba(255,255,255,.7)!important;border-radius:6px!important}
.topbar .tbact>button *,.topbar .xbtn *{color:#fff!important}
.topbar .uxcopy::before{background:#fff!important}
%(wide)s</style><!-- /brand:map -->'''


def snippet(name):
    with open(os.path.join(HERE, 'brand', name), encoding='utf-8') as f:
        return f.read()


def is_map(html):
    return TOPBAR in html


def is_content(html):
    if is_map(html) or re.search(r'<meta http-equiv="refresh"', html, re.I):
        return False
    return bool(re.search(r'<body[^>]*>', html)) and '</head>' in html


def content(html):
    """The shared header on a content page. Same steps as tools/brand_shell.py in the main repository."""
    fonts, header = snippet('fonts.snippet'), snippet('header.snippet')
    html = HEADER_RE.sub('', FONTS_RE.sub('', html))
    styles = ''.join(re.findall(r'<style[^>]*>[\s\S]*?</style>', html))
    light = 'prefers-color-scheme' not in styles
    html = html.replace('</head>', fonts.rstrip('\n') + '\n</head>', 1)

    def body(m):
        tag = m.group(0)
        cls = re.search(r'\sclass="([^"]*)"', tag)
        names = [c for c in (cls.group(1).split() if cls else []) if c not in ('cm', 'cm-light')]
        names = ['cm'] + (['cm-light'] if light else []) + names
        if cls:
            return tag[:cls.start()] + ' class="%s"' % ' '.join(names) + tag[cls.end():]
        return tag[:-1] + ' class="%s">' % ' '.join(names)
    html = re.sub(r'<body[^>]*>', body, html, count=1)
    html = re.sub(r'(<body[^>]*>)\n?', lambda m: m.group(1) + '\n' + header, html, count=1)
    m = re.search(r'<main\b[^>]*>', html)
    if m and ' id=' not in m.group(0):
        html = html[:m.start()] + m.group(0)[:-1] + ' id="main">' + html[m.end():]
    elif not m:
        html = html.replace(header, header.replace('href="#main"', 'href="#content"'), 1)
        html = re.sub(r'<h1\b(?![^>]*\sid=)', '<h1 id="content"', html, count=1)

    def recolour(m):
        css = re.sub(r'#3b2a8[cf]\b', '#1D426F', m.group(0), flags=re.I)
        css = re.sub(r'#b9a8ff\b', '#E4EDF7', css, flags=re.I)
        css = NEUTRAL_RE.sub(lambda c: NEUTRALS[c.group(0).lower()], css)
        return re.sub(r'border-radius:1[026]px', 'border-radius:6px', css)
    return re.sub(r'<style[^>]*>[\s\S]*?</style>', recolour, html)


def map_page(html):
    """The Marine masthead on the map page. The page keeps its own skip link, themes and map colours."""
    html = OLD_FONTS_RE.sub('', MAP_RE.sub('', html))
    for old, new in MAP_SWAP:
        html = re.sub(re.escape(old) + r'(?![0-9a-f])', new, html, flags=re.I)
    html = html.replace('Bricolage Grotesque', 'Lora').replace('Public Sans', 'DM Sans')
    flex = 'class="ibtn"' in html          # a title row with a button beside it stays one flex row
    css = MAP_CSS % ({'brand': 'flex', 'grid': '', 'row': '', 'wide': ''} if flex else
                     {'brand': 'grid', 'grid': 'grid-template-columns:auto minmax(0,1fr)!important;', 'row': 'grid-row:1/4;',
                      'wide': '@media (min-width:1100px){.topbar .title{white-space:nowrap!important}}\n'})
    html = html.replace('</head>', css + '</head>', 1)
    if 'class="cm-home"' not in html:
        html = re.sub(r'(<header class="topbar">\s*<div class="brand">\s*)', lambda m: m.group(1) + HOME, html, count=1)
    return html


def apply(html):
    if is_map(html):
        return map_page(html)
    if is_content(html):
        return content(html)
    return html


def pages():
    for dirpath, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel == '.':
            dirs[:] = [d for d in dirs if d not in SKIP_TOP and not d.startswith('.')]
        for name in sorted(files):
            if name.endswith('.html'):
                yield os.path.normpath(os.path.join(rel, name))


def main():
    check = '--check' in sys.argv
    stale, total, changed = [], 0, 0
    for rel in sorted(pages()):
        full = os.path.join(ROOT, rel)
        with open(full, encoding='utf-8') as f:
            html = f.read()
        new = apply(html)
        if not (is_map(html) or is_content(html)):
            continue
        total += 1
        if new != html:
            if check:
                stale.append(rel)
            else:
                with open(full, 'w', encoding='utf-8') as f:
                    f.write(new)
                changed += 1
    if check:
        if stale:
            sys.exit('brand_look: %d of %d pages lack the brand look or have an old one, e.g. %s.\n'
                     'Run python3 scripts/brand_look.py' % (len(stale), total, ', '.join(stale[:5])))
        print('brand_look: all %d pages carry the brand look' % total)
    else:
        print('brand_look: %d pages, %d updated' % (total, changed))


if __name__ == '__main__':
    main()
