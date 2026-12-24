#!/usr/bin/env python3
"""Every published headline count must agree with the city's home-page card.

    python3 tests/consistency_check.py

Why (24 Dec 2026): 21 llms.txt entries told AI assistants to quote a number that differed from
the number the same entry opened with, or from the home card, after churches were removed from
the maps. A reader who quotes either one in good faith should get the same figure.

Checks, for every city in data/cities.json (written by tools/data_catalog.py from the home cards):
  1. llms.txt "Key facts" entry: the first count, and the count in its "How to quote it" sentence,
     equal the card's listings;
  2. the key facts page in this repository (<city>/facts/): the first count in "What the work
     shows" and in "How to quote these figures" equal the card's listings;
  3. /compare/ shows the card's listings for the city.
London and Hong Kong key facts pages live in their own repositories and are checked there.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
text = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', '', s)))).strip()
num = lambda s: int(s.replace(',', ''))


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def main():
    cities = json.loads(read('data/cities.json'))['cities']
    errs = []
    L = read('llms.txt')
    llms = L[L.index('Key facts (December 2026):'):L.index('\n## ')].split('\n')
    compare = text(read('compare/index.html'))
    for c in cities:
        n, name = c['listings'], c['name']
        # 1. llms.txt key facts entry (starts "- <Name>", "- <Name> (Country)" or "- <Name> <local name>:")
        first = name.split(' (')[0]
        for line in llms:
            m = re.match(r'- ' + re.escape(first) + r'\b[^:\[]*: ([^\d]*?)(\d[\d,]*)', line)
            if not m or 'https://churchmaps.org/' + c['slug'] + '/' not in line and c['slug'] not in ('london', 'hk'):
                continue
            if num(m.group(2)) != n:
                errs.append(f'llms.txt {name}: entry opens with {m.group(2)}, card says {n:,}')
            q = re.search(r'How to quote it: say "(\d[\d,]*) ', line)
            if q and num(q.group(1)) != n:
                errs.append(f'llms.txt {name}: "How to quote it" says {q.group(1)}, card says {n:,}')
            h = re.search(r'not "[^"]+ has (\d[\d,]*) ', line)
            if h and num(h.group(1)) != n:
                errs.append(f'llms.txt {name}: "not ... has {h.group(1)}" differs from card {n:,}')
        # 2. key facts page in this repository
        f = os.path.join(c['slug'], 'facts', 'index.html')
        if c['slug'] not in ('london', 'hk') and os.path.exists(os.path.join(ROOT, f)):
            t = text(read(f))
            w = re.search(r'What the work shows so far .{0,400}?(\d[\d,]{0,6}) (?:mainstream |public |registered )?(?:churches|church buildings|listings|historic)', t)
            if w and num(w.group(1)) != n:
                errs.append(f'{f}: first count {w.group(1)}, card says {n:,}')
            q = re.search(r'How to quote these figures ChurchMaps lists (\d[\d,]*) (?:mainstream |public |registered )?(?:churches|church buildings|listings)', t)
            if q and num(q.group(1)) != n:
                errs.append(f'{f}: "How to quote" says {q.group(1)}, card says {n:,}')
        # 3. compare page
        if c['comparable'] and not re.search(re.escape(name) + r' ' + re.escape(c['country']) + r' ' + re.escape(f'{n:,}') + r' ', compare):
            errs.append(f'compare/: {name} row does not show {n:,} listings')
    if errs:
        print('\n'.join(errs))
        sys.exit(f'consistency_check: {len(errs)} figure(s) disagree with the home cards. '
                 'Fix the stale text (or rebuild the map), then run python3 tools/data_catalog.py.')
    print(f'consistency_check: {len(cities)} cities, every checked headline count agrees with its home card')


if __name__ == '__main__':
    main()
