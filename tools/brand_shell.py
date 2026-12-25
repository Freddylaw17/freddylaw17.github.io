#!/usr/bin/env python3
"""Put the ChurchMaps brand shell (README "Brand") on every content page.

A content page is any published page that is not an interactive map app, not the home page
(tools/home_build.py brands it) and not part of the separate UK events and UK Chinese sites.
For each one this script, idempotently:
  1. inserts brand/fonts.snippet before </head> (DM Sans + Lora, brand/brand.css);
  2. adds class "cm" to <body> ("cm cm-light" when the page's own CSS has no dark theme,
     so white tables and panels keep dark text);
  3. inserts brand/header.snippet straight after <body> (skip link, lockup, Cities / Data /
     Methods / About, Menu on phones), marking the current section with aria-current;
  4. gives <main> id="main" for the skip link;
  5. swaps the retired purple in the page's own <style> for Marine (#3B2A8C -> #1D426F,
     dark-mode #B9A8FF -> Mist #E4EDF7), the old grey-violet neutrals for Ink, Paper, Slate,
     Mist and the brand rule colour, and 10-16 px corners for 6 px.
  6. wraps every table that has no scrolling wrapper in <div class="cm-scroll" tabindex="0"> and lets the
     existing .wrap / .tw table scrollers take keyboard focus.
Map apps keep their own look until the city-map phase (guide p.14: London and Hong Kong first).

Run after any generator that writes content pages (seo_pages.js, area_pages.js,
research_cities.py, home_build.py for /methods/, remove_churches.py ...):
    python3 tools/brand_shell.py            # apply
    python3 tools/brand_shell.py --check    # exit 1 if a content page lacks the shell (CI)
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_TOP = {'node_modules', 'build', 'tools', 'tests', 'brand', 'ukevents', 'ukchinese'}
MAP_APP = re.compile(r'<script[^>]+src="[^"]*(?:maplibre|leaflet)[^"]*"|new maplibregl\.Map|L\.map\(|<div id="map"', re.I)
FONTS_RE = re.compile(r'<!-- brand:fonts -->.*?<!-- /brand:fonts -->\n?', re.S)
HEADER_RE = re.compile(r'<!-- brand:header -->.*?<!-- /brand:header -->\n?', re.S)
NEUTRALS = {'#17192a': '#10263F',
            '#fbfbfd': '#F7F6EF', '#f7f7fb': '#F7F6EF', '#f6f6fa': '#F7F6EF',
            '#4a4e69': '#455C72', '#5d6278': '#455C72', '#555a70': '#455C72',
            '#e3e4ec': '#D5DCE3', '#d9dce6': '#D5DCE3', '#e5e8f0': '#D5DCE3', '#dfe1ea': '#D5DCE3',
            '#eef0f4': '#E4EDF7', '#efeafa': '#E4EDF7'}
NEUTRAL_RE = re.compile('|'.join(NEUTRALS) + r'(?![0-9a-f])', re.I)
SECTIONS = [('research/', '/research/'), ('methods/', '/methods/'), ('about/', '/about/')]


def snippet(name):
    with open(os.path.join(ROOT, 'brand', name), encoding='utf-8') as f:
        return f.read()


def pages():
    for dirpath, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel == '.':
            dirs[:] = [d for d in dirs if d not in SKIP_TOP and not d.startswith('.')]
        for name in files:
            if name.endswith('.html'):
                path = os.path.normpath(os.path.join(rel, name))
                if path != 'index.html':
                    yield path


def is_content(html):
    if MAP_APP.search(html) or re.search(r'<meta http-equiv="refresh"', html, re.I):
        return False
    return bool(re.search(r'<body[^>]*>', html)) and '</head>' in html


def brand(path, html, fonts, header):
    html = FONTS_RE.sub('', html)
    html = HEADER_RE.sub('', html)
    styles = ''.join(re.findall(r'<style[^>]*>[\s\S]*?</style>', html))
    light = 'prefers-color-scheme' not in styles
    # 1. fonts + brand.css, after the page's own styles so equal-weight rules resolve to the brand
    html = html.replace('</head>', fonts.rstrip('\n') + '\n</head>', 1)
    # 2. body class
    def body(m):
        tag = m.group(0)
        cls = re.search(r'\sclass="([^"]*)"', tag)
        names = [c for c in (cls.group(1).split() if cls else []) if c not in ('cm', 'cm-light')]
        names = ['cm'] + (['cm-light'] if light else []) + names
        if cls:
            return tag[:cls.start()] + ' class="%s"' % ' '.join(names) + tag[cls.end():]
        return tag[:-1] + ' class="%s">' % ' '.join(names)
    html = re.sub(r'<body[^>]*>', body, html, count=1)
    # 3. header, with the current section marked
    hdr = header
    for prefix, href in SECTIONS:
        if path.replace(os.sep, '/').startswith(prefix):
            hdr = hdr.replace('<a href="%s">' % href, '<a href="%s" aria-current="page">' % href)
    html = re.sub(r'(<body[^>]*>)\n?', lambda m: m.group(1) + '\n' + hdr, html, count=1)
    # 4. skip-link target
    m = re.search(r'<main\b[^>]*>', html)
    if m and ' id=' not in m.group(0):
        html = html[:m.start()] + m.group(0)[:-1] + ' id="main">' + html[m.end():]
    elif not m:
        html = html.replace(hdr, hdr.replace('href="#main"', 'href="#content"'), 1)
        html = re.sub(r'<h1\b(?![^>]*\sid=)', '<h1 id="content"', html, count=1)
    # 5. retired purple -> Marine, in the page's own CSS only
    def recolour(m):
        css = re.sub(r'#3b2a8[cf]\b', '#1D426F', m.group(0), flags=re.I)
        css = re.sub(r'#b9a8ff\b', '#E4EDF7', css, flags=re.I)
        # 5b. the grey-violet neutrals of the old pages -> Ink, Paper, Slate, Mist and the brand rule colour;
        #     10-16 px corners -> 6 px (guide p.11). Direction A, step 2 (25 Dec 2026).
        css = NEUTRAL_RE.sub(lambda c: NEUTRALS[c.group(0).lower()], css)
        return re.sub(r'border-radius:1[026]px', 'border-radius:6px', css)
    html = re.sub(r'<style[^>]*>[\s\S]*?</style>', recolour, html)
    # 6. tables on phones: a table that has no scrolling wrapper gets one (.cm-scroll in brand.css), so a wide
    #    table scrolls inside the page instead of widening it; every table scroller can take keyboard focus
    #    (WCAG 2.1.1; axe "scrollable-region-focusable").
    html = re.sub(r'<div class="(wrap|tw)">(?=<table)', r'<div class="\1" tabindex="0">', html)
    parts = re.split(r'(<table\b[\s\S]*?</table>)', html)
    for i in range(1, len(parts), 2):
        if not re.search(r'<div class="(?:wrap|tw|cm-scroll)" tabindex="0">\s*$', parts[i - 1]):
            parts[i] = '<div class="cm-scroll" tabindex="0">' + parts[i] + '</div>'
    return ''.join(parts)


def main():
    check = '--check' in sys.argv
    fonts, header = snippet('fonts.snippet'), snippet('header.snippet')
    changed, missing, total = 0, [], 0
    for path in pages():
        full = os.path.join(ROOT, path)
        with open(full, encoding='utf-8') as f:
            html = f.read()
        if not is_content(html):
            continue
        total += 1
        new = brand(path, html, fonts, header)
        if new != html:
            if check:
                missing.append(path)
            else:
                with open(full, 'w', encoding='utf-8') as f:
                    f.write(new)
                changed += 1
    if check:
        if missing:
            print('brand_shell: %d of %d content pages are missing or have an out-of-date brand shell, e.g. %s.\n'
                  'Run python3 tools/brand_shell.py after the generator.' % (len(missing), total, ', '.join(missing[:5])))
            sys.exit(1)
        print('brand_shell: all %d content pages carry the brand shell' % total)
    else:
        print('brand_shell: %d content pages, %d updated' % (total, changed))


if __name__ == '__main__':
    main()
