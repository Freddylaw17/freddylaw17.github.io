#!/usr/bin/env python3
"""Find map positions for churchmaps.org/ukevents/ venues and keep them in ukevents/data/places.json.

Usage: python3 tools/ukevents_geocode.py            # look up venues not yet in places.json
       python3 tools/ukevents_geocode.py --list     # print every venue and what it was matched to

Order of lookup for each venue: hand-checked entry already in places.json -> UK postcode (postcodes.io)
-> OpenStreetMap Nominatim (UK only, one request a second, as its usage policy asks).
Venues that are not one place ("Churches across the UK", "Venue TBC", "Regional venues", walking routes)
get no pin; the page says "Many places" or "Venue to be announced" instead.
Every new match is printed so a person can check it; fix a wrong one by editing places.json
(set "lat"/"lon" by hand and "how": "checked by hand"). The nightly sync runs this for new submissions.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = os.environ.get('UKEVENTS_OUT') or os.path.join(ROOT, 'ukevents')
P = os.path.join(U, 'data', 'places.json')
UA = {'User-Agent': 'churchmaps.org UK events venue lookup (https://churchmaps.org/ukevents/)'}
MANY = re.compile(r'\bacross\b|^churches\b|^town centres|^catholic parishes|^regional venues|^walking routes|'
                  r'\bparishes\b|^churches and', re.I)
TBC = re.compile(r'\b(TBC|to be confirmed|varies|rotat)', re.I)


def kind(venue):
    v = venue.strip()
    if MANY.search(v):
        return 'many'
    if TBC.search(v) and not re.sub(r'\(.*?\)', '', v).strip(' ,').split(' (')[0].strip().lower().endswith(('cathedral',)):
        return 'tbc'
    return 'one'


def query_text(venue):
    v = re.sub(r'\((?:\d{4}|rotation)[^)]*\)', '', venue)          # "(2026: ...)" notes
    v = re.sub(r'\s+to\s+', ', ', v) if v.lower().startswith('saul church') else v
    return re.sub(r'\s+', ' ', v).strip(' ,')


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))


def nominatim(q):
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': q, 'format': 'jsonv2', 'countrycodes': 'gb', 'limit': 1})
    for wait in (2, 10, 30, 60):
        time.sleep(wait)
        try:
            r = get(url)
            return r[0] if r else None
        except urllib.error.HTTPError as ex:
            if ex.code not in (429, 503, 629):
                raise
    raise RuntimeError('OpenStreetMap search keeps refusing; try again later')


def postcode(pc):
    try:
        r = get('https://api.postcodes.io/postcodes/' + urllib.parse.quote(pc))
        return r['result']
    except Exception:
        return None


def main():
    places = json.load(open(P)) if os.path.exists(P) else {}
    evs = json.load(open(os.path.join(U, 'data', 'events.json')))['events']
    for e in evs:
        key = e['venue'] + (' | ' + e['postcode'] if e.get('postcode') else '')
        if key in places:
            continue
        k = kind(e['venue'])
        if k != 'one':
            places[key] = {'kind': k}
            print(f'{k:5} {key}')
            continue
        hit = None
        if e.get('postcode'):
            r = postcode(e['postcode'])
            if r:
                hit = {'kind': 'one', 'lat': round(r['latitude'], 5), 'lon': round(r['longitude'], 5),
                       'how': 'postcode ' + e['postcode'], 'matched': r.get('admin_district') or ''}
        if not hit:
            r = nominatim(query_text(e['venue']))
            if r:
                hit = {'kind': 'one', 'lat': round(float(r['lat']), 5), 'lon': round(float(r['lon']), 5),
                       'how': 'OpenStreetMap search', 'matched': r.get('display_name', '')[:160]}
        places[key] = hit or {'kind': 'unknown'}
        print(('found ' if hit else 'NONE  ') + key, '->', (hit or {}).get('matched', ''), flush=True)
        json.dump(dict(sorted(places.items())), open(P, 'w'), indent=1, ensure_ascii=False)
    json.dump(dict(sorted(places.items())), open(P, 'w'), indent=1, ensure_ascii=False)
    if '--list' in sys.argv:
        for k, v in sorted(places.items()):
            print(v.get('kind'), '|', k, '|', v.get('matched', ''), v.get('lat', ''), v.get('lon', ''))


if __name__ == '__main__':
    main()
