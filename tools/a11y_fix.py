#!/usr/bin/env python3
"""Accessibility fixes found by tests/a11y_check.js (axe-core, WCAG 2.2 A/AA), 24 Dec 2026.

  python3 tools/a11y_fix.py [page ...]      no argument = every map page in the repository

Safe to run again. Fixes:
- church list (#list): it held buttons marked role="listitem" inside role="list", which hides
  the buttons' own role from screen readers (axe aria-required-children). The list is now a
  plain group of buttons.
- Seoul: the language link's spoken name now starts with its visible text (label-content-name-mismatch).
- Shenzhen: tab sub-labels at full contrast; legend rows and summaries at least 24 px high;
  map place labels are not keyboard stops (Leaflet gives every marker role="button" unless
  keyboard:false).
"""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SZ_CSS = '<style id="a11y-fix">nav button small{opacity:1}.legend-row{min-height:24px}details>summary{min-height:24px}</style>'


def fix(t, rel):
    t = t.replace('<div class="list" id="list" role="list">', '<div class="list" id="list">')
    t = t.replace("b.setAttribute('role','listitem');", '')
    if rel.startswith('seoul/'):
        t = t.replace('title="Switch to Korean" aria-label="Switch to Korean"', 'title="Switch to Korean" aria-label="한국어 (Switch to Korean)"')
        t = t.replace('title="한국어 대신 영어로 보기" aria-label="한국어 대신 영어로 보기"', 'title="한국어 대신 영어로 보기" aria-label="English (한국어 대신 영어로 보기)"')
    if rel == 'shenzhen/index.html':
        t = t.replace("{interactive:false,icon:", "{interactive:false,keyboard:false,icon:")
        t = t.replace("{interactive:false,zIndexOffset:", "{interactive:false,keyboard:false,zIndexOffset:")
        t = re.sub(r'<style id="a11y-fix">.*?</style>', '', t)
        t = t.replace('</head>', SZ_CSS + '</head>', 1)
    return t


def main():
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, '*', 'index.html')) + glob.glob(os.path.join(ROOT, '*', '*', 'index.html')))
    n = 0
    for f in files:
        rel = os.path.relpath(f, ROOT)
        if rel.startswith(('build/', 'tools/', 'tests/')): continue
        t = open(f, encoding='utf8').read(); u = fix(t, rel)
        if u != t: open(f, 'w', encoding='utf8').write(u); n += 1
    print(n, 'pages changed')


if __name__ == '__main__':
    main()
