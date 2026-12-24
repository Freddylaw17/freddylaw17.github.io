#!/usr/bin/env python3
"""City map titles in the ChurchMaps style (Freddy, 24 Dec 2026; guide p.12-13).

The map's visible title becomes "<City> church map" (or the same in the page's language), and the
"Version 1.0" badge moves out of the title to the end of the byline under it, beside the date.
Before:  <h1 class="title">Lagos Churches and <em>Lagos Data</em> <span class="pv">Version 1.0</span></h1>
After:   <h1 class="title" data-was="...">Lagos <em>church map</em></h1>  ... byline ... <span class="pvx"> · Version 1.0</span>

Several city builders (build/<city>/) copy another city's page and replace its old title by exact
text. So the old title is kept in data-was and --undo puts it back:
    python3 tools/title_fix.py --undo      # before re-running a city builder
    (re-run the builder)
    python3 tools/title_fix.py             # after it, as with phone_fix.py
    python3 tools/title_fix.py --check     # exit 1 if a map still has the old title (CI)
The <noscript> summary title and the page <title> are left as they are.
"""
import glob, html as H, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H1 = re.compile(r'<h1 class="title">(?P<inner>(?:(?!</h1>).)*?)\s*<span class="pv">(?P<ver>[^<]*)</span>\s*</h1>', re.S)
DONE = re.compile(r'<h1 class="title" data-was="(?P<was>[^"]*)">(?:(?!</h1>).)*</h1>', re.S)
PVX = re.compile(r'<span class="pvx"> · [^<]*</span>')
BYLINE_END = re.compile(r'(<div class="byline">(?:(?!</div>).)*?)(</div>)', re.S)

# Local-language titles, written out per page (city names as each page already spells them).
LOCAL = {
    'addis-ababa/am': 'የአዲስ አበባ አብያተ ክርስቲያናት ካርታ',
    'almaty/ru': 'Карта церквей Алматы',
    'amsterdam/nl': 'Kerkenkaart Amsterdam',
    'athens/el': 'Χάρτης εκκλησιών της Αθήνας',
    'bangkok/th': 'แผนที่คริสตจักรในกรุงเทพฯ',
    'bogota/es': 'Mapa de iglesias de Bogotá',
    'brussels/fr': 'Carte des églises de Bruxelles',
    'brussels/nl': 'Kerkenkaart Brussel',
    'bucharest/ro': 'Harta bisericilor din București',
    'budapest/hu': 'Budapest templomtérképe',
    'buenos-aires/es': 'Mapa de iglesias de Buenos Aires',
    'cairo/ar': 'خريطة كنائس القاهرة',
    'caracas/es': 'Mapa de iglesias de Caracas',
    'casablanca/fr': 'Carte des églises de Casablanca',
    'copenhagen/da': 'Kirkekort over København',
    'dar-es-salaam/sw': 'Ramani ya makanisa ya Dar es Salaam',
    'frankfurt/de': 'Kirchenkarte FrankfurtRheinMain',
    'geneva/fr': 'Carte des églises du Grand Genève',
    'havana/es': 'Mapa de iglesias de La Habana',
    'helsinki/fi': 'Helsingin kirkkokartta',
    'istanbul/tr': 'İstanbul kilise haritası',
    'jakarta/id': 'Peta gereja Jakarta',
    'jerusalem/ar': 'خريطة كنائس القدس',
    'jerusalem/he': 'מפת הכנסיות של ירושלים',
    'kinshasa/fr': 'Carte des églises de Kinshasa',
    'kyiv/uk': 'Карта церков Києва',
    'lima/es': 'Mapa de iglesias de Lima',
    'lisbon/pt': 'Mapa das igrejas de Lisboa',
    'luanda/pt': 'Mapa das igrejas de Luanda',
    'luxembourg/fr': 'Carte des églises du Luxembourg',
    'madrid/es': 'Mapa de iglesias de Madrid',
    'mexico-city/es': 'Mapa de iglesias de la Ciudad de México',
    'milan/it': 'Mappa delle chiese di Milano',
    'moscow/ru': 'Карта храмов Москвы',
    'nairobi/sw': 'Ramani ya makanisa ya Nairobi',
    'niamey/fr': 'Carte des églises de Niamey',
    'oslo/no': 'Kirkekart over Oslo',
    'paris/fr': 'Carte des églises de Paris',
    'prague/cs': 'Mapa kostelů v Praze',
    'santiago/es': 'Mapa de iglesias de Santiago',
    'sao-paulo/pt': 'Mapa das igrejas de São Paulo',
    'seoul/ko': '서울 교회 지도',
    'stockholm/sv': 'Kyrkkarta över Stockholm',
    'taipei/zh': '雙北教會地圖',
    'tunis/fr': 'Carte des églises de Tunis',
    'vienna/de': 'Kirchenkarte Wien',
    'warsaw/pl': 'Mapa kościołów Warszawy',
}
# Maps of cities with no public church building: the title says what the map shows.
NO_CHURCH = {'kabul', 'riyadh', 'sanaa'}


def new_title(key, inner):
    if key in LOCAL:
        return H.escape(LOCAL[key], quote=False)
    text = re.sub(r'<[^>]+>', '', inner).strip()
    city = re.split(r' (?:Churches|Data) ', text + ' ', maxsplit=1)[0].strip()
    if not city or city == text:
        raise SystemExit('title_fix: cannot read the city name in %s: %r' % (key, text))
    if key in NO_CHURCH:
        return '%s <em>and the nearest churches</em>' % city
    return '%s <em>church map</em>' % city


def fix(key, s):
    m = H1.search(s)
    if not m:
        return s
    was = H.escape(m.group(0), quote=True)
    h1 = '<h1 class="title" data-was="%s">%s</h1>' % (was, new_title(key, m.group('inner')))
    s = s[:m.start()] + h1 + s[m.end():]
    s = PVX.sub('', s)
    ver = m.group('ver').strip()
    s, n = BYLINE_END.subn(lambda b: b.group(1).rstrip() + '<span class="pvx"> · %s</span>' % ver + b.group(2), s, count=1)
    if not n:
        raise SystemExit('title_fix: no byline in %s' % key)
    return s


def undo(s):
    s = DONE.sub(lambda m: H.unescape(m.group('was')), s)
    return PVX.sub('', s)


def pages():
    for f in sorted(glob.glob(os.path.join(ROOT, '*', 'index.html')) + glob.glob(os.path.join(ROOT, '*', '*', 'index.html'))):
        key = os.path.relpath(os.path.dirname(f), ROOT).replace(os.sep, '/')
        if key.split('/')[0] in ('ukevents', 'ukchinese', 'build', 'node_modules'):
            continue
        yield key, f


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    changed, left = 0, []
    for key, f in pages():
        with open(f, encoding='utf-8') as fh:
            s = fh.read()
        if mode == '--check':
            if H1.search(s):
                left.append(key)
            continue
        new = undo(s) if mode == '--undo' else fix(key, s)
        if new != s:
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(new)
            changed += 1
    if mode == '--check':
        if left:
            print('title_fix: %d maps still have the old title with a Version badge: %s. Run python3 tools/title_fix.py'
                  % (len(left), ', '.join(left[:6])))
            sys.exit(1)
        print('title_fix: every map title is in the ChurchMaps style')
    else:
        print('title_fix: %d pages %s' % (changed, 'restored' if mode == '--undo' else 'updated'))


if __name__ == '__main__':
    main()
