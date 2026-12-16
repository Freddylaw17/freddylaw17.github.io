#!/usr/bin/env python3
"""Merge worship times read from church and district websites into tokyo.json.

  python3 tools/add_services.py            (from tokyo/; safe to run again)
  python3 -I tools/add_services.py --check CACHE_DIR   re-download every source page and confirm that
                                           each quoted fragment and each time is still printed there

tools/service_research.json holds one entry per listing that was looked up: the page that prints
the times, short fragments copied from it, and the services read from it. Only entries with status
"found" add records. Every record points at its page through sources["site:<listing id>"].
Times are what the page printed on the access date; nobody at the church was asked.
"""
import json, os, sys, re, html, hashlib, subprocess, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TOKYO = os.path.dirname(HERE)
R = json.load(open(os.path.join(HERE, 'service_research.json'), encoding='utf8'))

def nz(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', s or ''))

def page_text(url, cache):
    p = os.path.join(cache, hashlib.md5(url.encode()).hexdigest()[:12])
    if not os.path.exists(p) or os.path.getsize(p) < 300:
        subprocess.run(['curl', '-sL', '-m', '60', '-A', 'Mozilla/5.0 (church index source check)', '-o', p, url])
    if not os.path.exists(p) or os.path.getsize(p) < 300:
        return None
    raw = open(p, 'rb').read()
    if b'One moment, please...' in raw[:1500]:      # the site answered with a visitor check, not the page
        os.remove(p)
        return None
    try:
        s = raw.decode('utf8')          # some pages declare Shift_JIS but are UTF-8
    except UnicodeDecodeError:
        m = re.search(rb'charset=["\']?([\w-]+)', raw[:4000])
        try:
            s = raw.decode(m.group(1).decode() if m else 'cp932', errors='replace')
        except LookupError:
            s = raw.decode('cp932', errors='replace')
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', s, flags=re.S | re.I)
    return nz(html.unescape(re.sub(r'<[^>]+>', ' ', s)))

def time_forms(t):
    h, m = int(t[:2]), t[3:]
    h12 = h - 12 if h > 12 else h
    out = set()
    for x in {h, h12}:
        out |= {f'{x}:{m}', f'{x}時{m}分', f'{x}時{int(m)}分', f'{x}:{m}'.replace(':', '：'), f'{x}.{m}', f'{x}：{m}'}
        if m == '00':
            out |= {f'{x}時', f'{x}:00'}
        if m == '30':
            out.add(f'{x}時半')
    return {nz(o) for o in out}

def check(cache):
    bad = 0
    for r in R:
        if r['status'] != 'found':
            continue
        t = page_text(r.get('verify_url') or r['schedule_url'], cache)
        if t is None:
            print(r['id'], 'UNREACHABLE', r['schedule_url']); bad += 1; continue
        miss = [q for q in r['quote_ja'] if nz(q) not in t]
        tm = [s['time_jst'] for s in r['services'] if not any(f in t for f in time_forms(s['time_jst']))]
        if miss or tm:
            bad += 1
        print(r['id'], 'ok' if not (miss or tm) else 'CHECK', r['schedule_url'], miss or '', tm or '')
    print('entries with a problem:', bad)
    return bad

def merge():
    path = os.path.join(TOKYO, 'tokyo.json')
    D = json.load(open(path, encoding='utf8'))
    ids = {c['id']: c for c in D['churches']}
    mine = {r['id'] for r in R if r['status'] == 'found'}
    D['services'] = [s for s in D['services'] if not (s['church_id'] in mine and str(s.get('source', '')).startswith('site:'))]
    had = {s['church_id'] for s in D['services']}
    n = 0
    for r in R:
        if r['status'] != 'found' or r['id'] in had:
            continue
        c = ids[r['id']]
        key = 'site:' + r['id']
        D['sources'][key] = r['schedule_url']
        for s in r['services']:
            D['services'].append({'church_id': r['id'], 'language': s.get('language'), 'time_jst': s['time_jst'], 'recurrence': s['recurrence'],
                                  'mode': s['mode'], 'status': 'Listed', 'note': s.get('note') or '', 'note_ja': s.get('note_ja') or '',
                                  'source': key, 'second_source': None, 'accessed': r['accessed']})
            n += 1
        c['evidence'] = 'Schedule found'
    json.dump(D, open(path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('service records from websites:', n, 'for', len(mine), 'listings; total records', len(D['services']))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--check':
        sys.exit(1 if check(sys.argv[2]) else 0)
    merge()
