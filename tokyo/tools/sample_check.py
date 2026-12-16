#!/usr/bin/env python3
"""Check a fixed random sample of listings against the sources they cite.

  python3 -I tools/sample_check.py CACHE_DIR      (from tokyo/; CACHE_DIR holds the downloaded source pages)

Draws 50 of the listings with random.seed(20261216) over ids in sorted order, downloads each
listing's source (denominational directory page, parish page or the Tokyo register PDF) and looks
for the listed name and the listed address in the source text. Writes exports/sample_check.csv
and prints the tallies. A row is
  match      name and address both found in the source
  name only  name found, address differs or is not printed there
  differs    name not found as listed
  not checked  the source could not be fetched from the checking machine
The check reads what the source says today; it cannot tell whether the source itself is right.
"""
import json, random, re, html, os, sys, csv, subprocess, unicodedata, urllib.request, hashlib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
TOKYO = os.path.dirname(HERE)
CACHE = sys.argv[1]
D = json.load(open(os.path.join(TOKYO, 'tokyo.json'), encoding='utf8'))
C = sorted(D['churches'], key=lambda c: c['id'])
random.seed(20261216)
SAMPLE = random.sample(C, 50)
KAN = {'一': '1', '二': '2', '三': '3', '四': '4', '五': '5', '六': '6', '七': '7', '八': '8', '九': '9'}

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\s　]+', '', s)
    s = re.sub(r'[‐‑‒–—―−ｰー－]', '-', s)
    s = re.sub(r'([一二三四五六七八九])丁目', lambda m: KAN[m.group(1)] + '-', s)
    s = re.sub(r'(\d+)丁目', r'\1-', s)
    s = re.sub(r'(\d+)番地?(\d+)号?', r'\1-\2', s)
    s = re.sub(r'(\d+)番地?', r'\1', s)
    return s.replace('ヶ', 'ケ').replace('ヵ', 'ケ').replace('東京都', '')

def fetch(url):
    path = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest()[:10])
    if not os.path.exists(path):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (source check)'})
            body = urllib.request.urlopen(req, timeout=90).read()
            open(path, 'wb').write(body)
        except Exception as ex:
            return None
    raw = open(path, 'rb').read()
    if len(raw) < 500:
        return None
    if raw[:4] == b'%PDF':
        txt = path + '.txt'
        if not os.path.exists(txt):
            subprocess.run(['pdftotext', '-layout', path, txt], check=True)
        return 'PDF\n' + open(txt, encoding='utf8', errors='replace').read()
    s = raw.decode('utf8', errors='replace')
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))

def check_register(c, lines):
    """The register is a table whose long names wrap onto the lines above and below the address line."""
    name = norm(c.get('registered_name_ja') or c['name_ja'])
    addr = re.sub(r'^.*?区', '', norm(c['address_ja']))
    for k, line in enumerate(lines):
        ln = norm(line)
        if c['postcode'] in ln and addr in ln:
            up, down = norm(lines[k - 1]), norm(lines[k + 1])
            if name in ln or any(name[:j] in up and name[j:] in down for j in range(1, len(name))):
                return 'match', ''
            return 'name only', 'address found in the register, name printed differently'
    return 'differs', 'postcode and address as listed not found on one line of the register'

def check(c):
    url = D['sources'].get(c['source'])
    text = fetch(url) if url else None
    if text is None:
        return 'not checked', 'source not reachable from the checking machine', url
    if text.startswith('PDF\n'):
        return check_register(c, text.split('\n')) + (url,)
    t = norm(text)
    name = norm(c.get('registered_name_ja') or c['name_ja'])
    short = re.sub(r'^(カトリック|日本福音ルーテル|日本基督教団|日本バプテスト連盟)', '', name)
    short = re.sub(r'\(.*?\)|（.*?）', '', short)
    addr = norm(c.get('address_ja') or '')
    addr_core = re.sub(r'^.*?区', '', addr)                 # town and numbers, without the ward
    addr_core = re.match(r'[^\d]*[\d-]+', addr_core).group(0).rstrip('-') if re.match(r'[^\d]*[\d-]+', addr_core) else addr_core
    pc = c.get('postcode') or ''
    name_ok = name in t or (len(short) >= 2 and short in t)
    if not addr:
        return ('name only' if name_ok else 'differs'), 'address withheld in the index; postcode ' + ('found' if pc in text or pc.replace('-', '') in t else 'not found') + ' in source', url
    # the address must sit near the name (same row), not merely somewhere in the page
    near = False
    for m in re.finditer(re.escape(short if short in t else name), t):
        if addr_core in t[max(0, m.start() - 250): m.end() + 250]:
            near = True
            break
    if name_ok and (near or (len(t) < 60000 and addr_core in t)):
        return 'match', '', url
    if name_ok:
        return 'name only', 'address as listed not found beside the name: ' + (c.get('address_ja') or ''), url
    return 'differs', 'name as listed not found in the source', url

rows, tally = [], collections.Counter()
for c in sorted(SAMPLE, key=lambda c: c['id']):
    res, note, url = check(c)
    tally[res] += 1
    kind = 'Tokyo register' if c['source'] == 'legal' else 'Directory or church website'
    rows.append([c['id'], c['name_ja'], c['affiliation'], kind, res, note, url or ''])
if '--write' in sys.argv:
    with open(os.path.join(TOKYO, 'exports', 'sample_check.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerows([['id', 'name_ja', 'affiliation', 'source_kind', 'result', 'note', 'source_url']] + rows)
for r in rows:
    if r[4] != 'match':
        print(r[0], r[1], '|', r[4], '|', r[5])
print(dict(tally))
