#!/usr/bin/env python3
"""Monthly check of every church website linked from the maps (README "Link check").

  python3 tools/link_check.py [--limit N] [--out audits/links/YYYY-MM.csv]

Reads the links with tools/site_urls.js, visits one address per website host (GET, redirects
followed, 15 s timeout, first 200 KB read) and sorts each host into:

  ok           the page answered (any 2xx/3xx after redirects)
  error        the server answered with 4xx/5xx
  unreachable  no answer (no such domain, refused, timed out, bad certificate)
  suspect      the page looks like a lapsed domain: casino or betting, adult, pharmacy, or
               a domain-for-sale / parking page (words below), or redirects to a parking host

Writes a CSV (host, verdict, status, final address, evidence, listings, cities) and prints a
summary. Nothing on the maps changes: a person (or the monthly review) looks at every
'suspect' host, adds the real ones to tools/bad_websites.tsv with what the page showed,
and runs tools/clear_websites.py. 'unreachable' and 'error' are kept for trend only: many
small church sites are down for a while and come back.
"""
import argparse, collections, concurrent.futures as cf, csv, datetime, json, os, re, ssl, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARK_HOSTS = ('sedo.com', 'dan.com', 'afternic.com', 'hugedomains.com', 'godaddy.com', 'parkingcrew.net', 'bodis.com',
              'above.com', 'undeveloped.com', 'sav.com', 'namecheap.com', 'domainmarket.com', 'buydomains.com', 'atom.com', 'spaceship.com')
WORDS = [r'\bcasino', r'slot\s*gacor', r'\bslot online', r'\bjudi\b', r'\btogel\b', r'sportsbook', r'\bbetting\b', r'\bbet365',
         r'\bpoker online', r'baccarat', r'\bporn(?:o|hub)?\b', r'\bescort', r'viagra', r'cialis', r'online pharmacy',
         r'domain (?:name )?(?:is |may be )?for sale', r'buy this domain', r'this domain (?:has expired|is parked)',
         r'parked (?:free|domain)', r'domain parking', r'make an offer on this domain']
RX = re.compile('|'.join(WORDS), re.I)
CHURCHY = re.compile(r'church|igreja|iglesia|église|eglise|kirche|parish|parroquia|chiesa|kościół|ministr|worship|jesus|christ|gospel|sermon|bible', re.I)
UA = 'Mozilla/5.0 (compatible; churchmaps-link-check; +https://churchmaps.org/methods/)'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,*/*;q=0.5'})
    try:
        with urllib.request.urlopen(req, timeout=15, context=ssl.create_default_context()) as r:
            body = r.read(200_000).decode('utf8', 'replace'); return r.status, r.geturl(), body
    except urllib.error.HTTPError as e:
        return e.code, url, ''
    except Exception as e:
        return None, url, type(e).__name__ + ': ' + str(e)[:80]


def judge(url):
    st, final, body = fetch(url)
    fh = (urllib.parse.urlparse(final).hostname or '').lower()
    if any(fh == h or fh.endswith('.' + h) for h in PARK_HOSTS):
        return 'suspect', st, final, 'redirects to ' + fh
    if st is None: return 'unreachable', '', final, body
    if st >= 400: return 'error', st, final, ''
    hits = RX.findall(body)
    if hits:
        title = re.search(r'<title[^>]*>(.*?)</title>', body, re.I | re.S)
        tt = re.sub(r'\s+', ' ', title.group(1)).strip()[:80] if title else ''
        # lapsed pages carry the words in the title or many times over; a church page may mention one once
        if RX.search(tt) or (len(hits) >= 5 and not CHURCHY.search(tt)):
            return 'suspect', st, final, f'{len(hits)} x "{hits[0]}" title: {tt}'
    return 'ok', st, final, ''


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--limit', type=int); ap.add_argument('--out'); ap.add_argument('--workers', type=int, default=32)
    a = ap.parse_args()
    rows = [json.loads(x) for x in subprocess.run(['node', os.path.join(ROOT, 'tools', 'site_urls.js')], capture_output=True, text=True, check=True).stdout.splitlines()]
    by = collections.OrderedDict()
    for r in rows:
        h = (urllib.parse.urlparse(r['url']).hostname or '').lower()
        if not h or re.search(r'(?:g(?:oogle)?mail|yahoo|hotmail|outlook|icloud)(?:\.|com$)', h): continue  # an email typed as a website: private, never checked or listed
        e = by.setdefault(h, dict(url=r['url'], n=0, cities=set())); e['n'] += 1; e['cities'].add(r['city'])
    hosts = list(by)[:a.limit] if a.limit else list(by)
    res = {}
    with cf.ThreadPoolExecutor(a.workers) as ex:
        fut = {ex.submit(judge, by[h]['url']): h for h in hosts}
        for i, f in enumerate(cf.as_completed(fut), 1):
            res[fut[f]] = f.result()
            if i % 1000 == 0: print(i, 'of', len(hosts), flush=True)
    out = a.out or os.path.join(ROOT, 'audits', 'links', datetime.date.today().strftime('%Y-%m') + '.csv')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    known = {l.split('\t')[0].strip().lower() for l in open(os.path.join(ROOT, 'tools', 'bad_websites.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')}
    with open(out, 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f); w.writerow(['host', 'verdict', 'status', 'final_address', 'evidence', 'listings', 'cities'])
        for h in hosts:
            v, st, fin, ev = res[h]; w.writerow([h, v, st, fin, ev, by[h]['n'], ' '.join(sorted(by[h]['cities']))])
    c = collections.Counter(res[h][0] for h in hosts)
    new = [h for h in hosts if res[h][0] == 'suspect' and h not in known]
    print(json.dumps(dict(hosts=len(hosts), listings=sum(by[h]['n'] for h in hosts), verdicts=c, new_suspect=len(new), report=os.path.relpath(out, ROOT))))
    for h in new[:200]: print('SUSPECT', h, '|', res[h][3])


if __name__ == '__main__':
    main()
