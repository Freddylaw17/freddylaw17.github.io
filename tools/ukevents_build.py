#!/usr/bin/env python3
"""Build churchmaps.org/ukevents/ from the "Public" tab of the UK Christian Signature Events sheet.

Usage:
  python3 tools/ukevents_build.py                      # build from ukevents/data/source.csv
  python3 tools/ukevents_build.py --fetch              # download the published CSV (config.json csv_url) first
  python3 tools/ukevents_build.py --csv other.csv      # build from another file (used by the tests)
  python3 tools/ukevents_build.py --check-only --csv x # validate only, write nothing, print the report

The Public tab holds ONLY public columns: the 78 researched events (formula over the Events tab) plus
submissions that Freddy has marked Approved (formula over the Submissions tab, added by
tools/ukevents_form.gs). Submitter names and e-mails never reach this script.

Every row is checked (see validate()). A row that fails is left out and reported; it never stops the
other rows. The build stops without writing anything if the CSV looks broken: wrong header, or fewer
than 70% of the events of the last build (a guard against a half-loaded or emptied sheet).

Writes: ukevents/index.html, ukevents/about/index.html, ukevents/event/<slug>/index.html,
ukevents/data/events.json, events.csv (download), source.csv (accepted rows, build input), report.json.
Never edit those files by hand; change the sheet or this script and rebuild.
"""
import argparse, csv, datetime as dt, html, io, json, os, re, shutil, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get('UKEVENTS_OUT') or os.path.join(ROOT, 'ukevents')
SITE = 'https://churchmaps.org/ukevents/'
GA = 'G-SY36GE11P8'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ukevents_logos import org_site, host  # noqa: E402
LOGOS = {}
PLACES = {}
PIN = ('<svg class="pin" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" '
       'd="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>')
TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}"
TILE_ATTR = 'Tiles &copy; Esri. Sources: Esri, HERE, Garmin, &copy; OpenStreetMap contributors and others'


def geo(ev):
    return PLACES.get(ev['venue'] + (' | ' + ev['postcode'] if ev.get('postcode') else ''), {})


def place_note(g):
    k = g.get('kind')
    return {'many': 'Many places: see the organiser’s page for one near you',
            'tbc': 'Venue to be announced', 'area': 'Exact venue to be announced; pin shows the city',
            }.get(k, '')


def logo(ev, size=32):
    s = org_site(ev)
    f = LOGOS.get(host(s)) if s else ''
    if f:
        return f'<img class="logo" src="/ukevents/logos/{E(f)}" width="{size}" height="{size}" alt="" loading="lazy">'
    words = [w for w in re.findall(r"[A-Za-z]+", ev['organiser']) if w.lower() not in ('the', 'of', 'and', 'for', 'in')]
    ini = ''.join(w[0] for w in words[:2]).upper() or '?'
    return f'<span class="logo ini" style="width:{size}px;height:{size}px" aria-hidden="true">{E(ini)}</span>'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analytics import TRACK as GTAG  # site analytics rule (README "Privacy and analytics")

HEADER = ["Rank", "Event", "Start", "End", "Date status", "Who can attend", "Cost",
          "Good first event for non-Christians?", "How to join", "Category", "Tradition / denomination",
          "Nation", "Venue / place", "Postcode", "Why it matters", "Organiser", "Charity no.",
          "Organiser website", "Booking or info link", "Source", "Accessibility", "For under-18s",
          "Added by", "Last checked"]
# Optional columns after the 24 above (older CSVs without them still build).
# Remarks: a short public note when a listing is unusual, e.g. not a church event, or only for ministers (Freddy 24 Dec).
OPTIONAL = ["Remarks"]

CATEGORIES = ["Festival (all-age)", "Public witness and drama", "Pilgrimage", "Arts and music",
              "Worship and prayer night", "Prayer movement", "National observance", "Mission and justice appeal",
              "Open days and heritage", "Retreat", "Theology and lectures", "Youth and students",
              "Leadership and ministry", "Exhibition and awards", "Civic and royal service",
              "Denominational assembly", "Other"]
NATIONS = ["England", "Scotland", "Wales", "Northern Ireland"]

# Date status -> (badge text, css class, plain explanation, safe to publish as schema.org Event)
STATUS = {
    "Confirmed by organiser": ("Date confirmed", "ok", "The organiser has published this date.", True),
    "Given by organiser": ("Date from organiser", "ok", "The organiser sent this date and it was checked against their own web page.", True),
    "Fixed by calendar rule": ("Fixed date", "ok", "The date follows a fixed rule (for example Good Friday or the first Friday of March).", True),
    "Announced (secondary source)": ("Date announced", "mid", "The date has been announced, but not yet on the organiser's own page.", True),
    "Estimate from past pattern": ("Date estimated", "est", "Not yet announced. The date is estimated from past years; check with the organiser before you plan.", False),
}

MOBILE = re.compile(r'(?<!\d)(?:\+44\s?7|\(?07)\d{3}\)?[\s-]?\d{3}[\s-]?\d{3}(?!\d)')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
URL = re.compile(r'^https?://[^\s<>"\']+\.[^\s<>"\']+$')
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
LIMITS = {"Remarks": 300, "Event": 120, "Why it matters": 400, "How to join": 200, "Venue / place": 120, "Organiser": 140,
          "Who can attend": 80, "Cost": 40, "Tradition / denomination": 80, "Nation": 40, "Accessibility": 200,
          "Postcode": 10, "Charity no.": 12}


def parse_date(s):
    s = (s or '').strip()
    if not s:
        return None
    for f in ("%a %d %b %Y", "%d %b %Y", "%Y-%m-%d", "%d/%m/%Y", "%d %B %Y", "%a %d %B %Y"):
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    return None


def slugify(s):
    s = re.sub(r"['’]", '', s.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s[:70].rstrip('-')


def nation_tags(text):
    t = (text or '').lower()
    if t.startswith('online'):
        return ['Online']
    if 'uk' in t.split() or t.startswith('uk') or 'united kingdom' in t:
        return NATIONS[:]
    if 'great britain' in t:
        return ['England', 'Scotland', 'Wales']
    tags = [n for n in NATIONS if n.lower() in t]
    return tags


def validate(row, today):
    """Return (event dict, None) or (None, reason)."""
    r = {k: (row.get(k) or '').strip() for k in HEADER + OPTIONAL}
    for k in r:   # research notes such as "(CCNI, check)" or "(rotation; check)" are never published
        r[k] = re.sub(r'\s*\((?:CCNI|OSCR)[^)]*\)', '', r[k])
        r[k] = re.sub(r'[,;]\s*check\)', ')', r[k])
    for k, v in r.items():
        if '<' in v or '>' in v:
            return None, f'{k}: contains < or >'
        if k not in ('Organiser website', 'Booking or info link', 'Source') and (MOBILE.search(v) or EMAIL.search(v)):
            return None, f'{k}: contains a phone number or e-mail address (never published)'
        if k in LIMITS and len(v) > LIMITS[k]:
            return None, f'{k}: longer than {LIMITS[k]} characters'
    if len(r['Event']) < 3:
        return None, 'Event: missing'
    start = parse_date(r['Start'])
    if not start:
        return None, f"Start: not a date ({r['Start']!r})"
    end = parse_date(r['End']) or start
    if end < start:
        return None, 'End: before start'
    if (end - start).days > 120:
        return None, 'End: more than 120 days after start'
    if not (today.year - 1 <= start.year <= today.year + 3):
        return None, f'Start: year {start.year} out of range'
    if r['Date status'] not in STATUS:
        return None, f"Date status: unknown ({r['Date status']!r})"
    for k in ('Organiser website', 'Booking or info link', 'Source'):
        if r[k] and not URL.match(r[k]):
            return None, f'{k}: not a web address'
    link = r['Booking or info link'] or r['Organiser website'] or r['Source']
    if not link:
        return None, 'no web link (booking, organiser or source)'
    if not r['Organiser']:
        return None, 'Organiser: missing'
    if not r['Venue / place']:
        return None, 'Venue / place: missing'
    tags = nation_tags(r['Nation'])
    if not tags:
        return None, f"Nation: not in the UK ({r['Nation']!r})"
    cat = r['Category'] if r['Category'] in CATEGORIES else 'Other'
    if r['Charity no.'] and not re.fullmatch(r'\d{6,8}(-\d+)?', r['Charity no.']):
        return None, 'Charity no.: not a charity number'
    first = r['Good first event for non-Christians?']
    who = r['Who can attend']
    try:
        rank = int(float(r['Rank'])) if r['Rank'] else None
    except ValueError:
        rank = None
    ev = {
        'title': r['Event'], 'start': start.isoformat(), 'end': end.isoformat(),
        'status': r['Date status'], 'who': who, 'open': who.lower().startswith('anyone'),
        'cost': r['Cost'], 'free': r['Cost'].lower().startswith('free'),
        'first': first if first in ('Yes', 'Partly', 'No') else '', 'how': r['How to join'],
        'category': cat, 'tradition': r['Tradition / denomination'], 'nation': r['Nation'], 'nations': tags,
        'venue': r['Venue / place'], 'postcode': r['Postcode'].upper(), 'why': r['Why it matters'],
        'organiser': r['Organiser'], 'charity': r['Charity no.'], 'website': r['Organiser website'],
        'booking': r['Booking or info link'], 'source': r['Source'], 'link': link,
        'access': r['Accessibility'], 'under18': r['For under-18s'], 'added': r['Added by'] or 'ChurchMaps research',
        'checked': r['Last checked'], 'rank': rank, 'remark': r['Remarks'],
    }
    ev['_row'] = [r[k] for k in HEADER + OPTIONAL]
    return ev, None


def load(args):
    if args.fetch:
        cfg = json.load(open(os.path.join(OUT, 'config.json')))
        url = cfg.get('csv_url', '')
        if not url:
            sys.exit('config.json has no csv_url: publish the Public tab as CSV first (see ukevents/README.md)')
        req = urllib.request.Request(url, headers={'User-Agent': 'churchmaps-ukevents-build'})
        text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8-sig')
    else:
        text = open(args.csv or os.path.join(OUT, 'data', 'source.csv'), encoding='utf-8-sig').read()
    rows = list(csv.DictReader(io.StringIO(text)))
    head = list(rows[0].keys()) if rows else []
    if head[:len(HEADER)] != HEADER:
        sys.exit('CSV header does not match the Public tab layout; nothing written.\nGot: %r' % head)
    return text, rows


def build_events(rows, today):
    events, rejected, seen = [], [], {}
    for i, row in enumerate(rows, start=2):
        ev, why = validate(row, today)
        if why:
            rejected.append({'row': i, 'event': (row.get('Event') or '')[:80], 'reason': why})
            continue
        slug = f"{slugify(ev['title'])}-{ev['start'][:4]}"
        if slug in seen:
            rejected.append({'row': i, 'event': ev['title'], 'reason': f'duplicate of row {seen[slug]}'})
            continue
        seen[slug] = i
        ev['slug'] = slug
        events.append(ev)
    events.sort(key=lambda e: (e['start'], e['end'], e['title']))
    return events, rejected


# ---------------------------------------------------------------- HTML
E = lambda s: html.escape(str(s or ''), quote=True)


def fmt_range(s, e):
    s, e = dt.date.fromisoformat(s), dt.date.fromisoformat(e)
    d = lambda x, y=False: f"{x.strftime('%a')} {x.day} {x.strftime('%b')}" + (f" {x.year}" if y else '')
    if s == e:
        return d(s, True)
    if s.year == e.year and s.month == e.month:
        return f"{s.strftime('%a')} {s.day} – {e.strftime('%a')} {e.day} {e.strftime('%b')} {e.year}"
    return f"{d(s)} – {d(e, True)}"


CSS = """
:root{--bg:#f7f7fb;--panel:#fff;--ink:#17142e;--muted:#55526e;--line:#dedbeb;--accent:#3b2a8c;--accent-ink:#fff;--ok:#11663a;--okbg:#e3f4ea;--mid:#5a4a00;--midbg:#fbf1c7;--est:#8a3b00;--estbg:#fde6d4;--chip:#f0eef8}
@media (prefers-color-scheme:dark){:root{--bg:#12101f;--panel:#1c1930;--ink:#f3f2fb;--muted:#bdb9d6;--line:#34304f;--accent:#c3b5ff;--accent-ink:#17142e;--ok:#9fe3bb;--okbg:#173626;--mid:#f3dd86;--midbg:#3a3214;--est:#ffc79e;--estbg:#45260f;--chip:#2a2644}}
*{box-sizing:border-box}
html{scroll-padding-top:12px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-wrap:anywhere}
a{color:var(--accent);text-underline-offset:3px}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.wrap{max-width:980px;margin:0 auto;padding:0 20px}
header.top{padding:18px 0 4px;font-size:15px}
header.top a{font-weight:650;text-decoration:none}
main{padding:10px 0 40px}
h1{font-size:clamp(28px,6vw,40px);line-height:1.15;letter-spacing:-.02em;margin:10px 0 10px}
.lead{color:var(--muted);max-width:75ch;margin:0 0 14px}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 18px}
.btn{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:9px 16px;border-radius:10px;border:1px solid var(--accent);background:var(--accent);color:var(--accent-ink);font-weight:650;text-decoration:none;font-size:15px}
.btn.ghost{background:transparent;color:var(--accent)}
.notice{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:10px 14px;margin:0 0 18px;font-size:15px}
form.filters{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;display:grid;grid-template-columns:1fr;gap:6px;margin:0 0 10px}
.filters label{display:flex;flex-direction:column;gap:4px;font-size:14px;font-weight:600;min-width:0}
.filters input[type=search],.filters select{font:inherit;font-weight:400;min-height:44px;padding:8px 10px;border:1px solid var(--line);border-radius:9px;background:var(--bg);color:var(--ink);width:100%}
.filters .q,.filters details{grid-column:1/-1}
.filters .grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px 14px;margin-top:10px}
.filters summary{cursor:pointer;font-weight:650;min-height:44px;display:flex;align-items:center;color:var(--accent)}
@media (min-width:721px){.filters summary{display:none}}
.filters fieldset{grid-column:1/-1;border:0;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px 18px}
.filters legend{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.filters .tick{flex-direction:row;align-items:center;gap:8px;font-weight:500;min-height:44px}
.filters .tick input{width:20px;height:20px;accent-color:var(--accent)}
.bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;color:var(--muted);font-size:14px;margin:6px 0 8px}
.bar button{font:inherit;background:none;border:0;color:var(--accent);text-decoration:underline;cursor:pointer;min-height:44px;padding:0 4px}
h2.month{position:sticky;top:0;z-index:1;background:var(--bg);font-size:20px;margin:18px 0 8px;padding:8px 0;border-bottom:2px solid var(--line)}
ol.evs{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.ev{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px;display:grid;grid-template-columns:120px minmax(0,1fr);gap:4px 16px}
.ev .when{font-weight:700;font-size:15px;line-height:1.3}
.ev h3{font-size:18px;margin:0 0 2px;line-height:1.3}
.ev h3 a{color:var(--ink);text-decoration:none}
.ev h3 a:hover{text-decoration:underline}
.ev .where{display:flex;gap:6px;align-items:flex-start;color:var(--ink);font-size:15px;font-weight:500;margin:2px 0 2px}
.pin{flex:none;color:var(--accent);margin-top:3px}
.pn{color:var(--muted);font-weight:400}
.views{display:inline-flex;border:1px solid var(--accent);border-radius:10px;overflow:hidden}
.views button{font:inherit;font-weight:650;min-height:44px;padding:8px 18px;border:0;background:transparent;color:var(--accent);cursor:pointer;text-decoration:none}
.views button[aria-pressed=true]{background:var(--accent);color:var(--accent-ink)}
#map,.evmap{height:min(70vh,560px);border:1px solid var(--line);border-radius:14px;margin:6px 0 12px;z-index:0}
.evmap{height:260px}
.nopin{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:12px 16px;font-size:15px}
.nopin ul{margin:6px 0 0;padding-left:20px}
.leaflet-popup-content{font:14px/1.4 system-ui,sans-serif}
.leaflet-popup-content a{font-weight:650}
.maplinks{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:15px}
.maplinks a{display:inline-flex;align-items:center;min-height:44px}
.ev .org{display:flex;align-items:center;gap:10px;font-size:15px;font-weight:600;margin:4px 0 8px}
.logo{flex:none;border-radius:8px;object-fit:contain;background:#fff;border:1px solid var(--line);padding:3px}
.logo.ini{display:inline-flex;align-items:center;justify-content:center;background:var(--chip);color:var(--accent);font-weight:700;font-size:13px;padding:0}
.orghead{display:flex;align-items:center;gap:12px;margin:6px 0 0;font-weight:600}
.ev .how{margin:6px 0 8px;font-size:15px}
.note{background:#fff7e0;border-left:4px solid #b7791f;border-radius:6px;padding:6px 10px;margin:6px 0 10px;font-size:15px;color:var(--ink);max-width:75ch}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}
.chips li{background:var(--chip);border-radius:999px;padding:2px 10px;font-size:13px}
.badge{display:inline-block;border-radius:6px;padding:1px 8px;font-size:13px;font-weight:650;margin-top:6px}
.badge.ok{background:var(--okbg);color:var(--ok)}.badge.mid{background:var(--midbg);color:var(--mid)}.badge.est{background:var(--estbg);color:var(--est)}
.links{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:15px;margin-top:4px}
.links a{display:inline-flex;align-items:center;min-height:44px}
.empty{background:var(--panel);border:1px dashed var(--line);border-radius:14px;padding:20px;text-align:center}
footer{color:var(--muted);font-size:14px;border-top:1px solid var(--line);padding:18px 0 40px;margin-top:30px}
dl.facts{display:grid;grid-template-columns:200px minmax(0,1fr);gap:8px 18px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px;margin:16px 0}
dl.facts dt{font-weight:650}dl.facts dd{margin:0}
.crumb{font-size:14px;color:var(--muted)}
.prose{max-width:75ch}.prose h2{font-size:22px;margin:28px 0 8px}.prose li{margin:4px 0}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (max-width:720px){form.filters{grid-template-columns:1fr}.filters .grid{grid-template-columns:1fr 1fr}.lead .more-text{display:none}.ev{grid-template-columns:1fr}dl.facts{grid-template-columns:1fr}dl.facts dt{margin-top:6px}}
@media (max-width:420px){.wrap{padding:0 14px}.filters .grid{grid-template-columns:1fr}}
"""


def head(title, desc, canonical, extra=''):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GTAG}
<title>{E(title)}</title>
<meta name="description" content="{E(desc[:160])}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{E(canonical)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="data:,">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(canonical)}">
<meta name="twitter:card" content="summary">
<style>{CSS}</style>
{extra}</head>
<body>
<div class="wrap">
<header class="top"><a href="/">ChurchMaps</a> · <a href="/ukevents/">UK Christian events</a></header>
"""


def foot(built, n):
    return f"""<footer>
<p>{n} events. Built {E(built)} from the ChurchMaps list of UK Christian events. Free to reuse with credit to churchmaps.org (CC BY 4.0).
Download: <a href="/ukevents/data/events.json">JSON</a> · <a href="/ukevents/data/events.csv">CSV</a>.</p>
<p><a href="/ukevents/about/">How events are chosen and checked</a> · <a href="/ukevents/about/#privacy">Privacy</a> · <a href="/ukevents/about/#corrections">Corrections</a></p>
</footer>
</div>
<script>document.addEventListener('click',function(e){{var a=e.target.closest&&e.target.closest('a[data-out]');if(a&&typeof gtag==='function')gtag('event','ukevents_out',{{event_title:a.getAttribute('data-out'),link_url:a.href,transport_type:'beacon'}});}});</script>
</body>
</html>
"""


def add_link(cfg):
    if cfg.get('form_url'):
        return E(cfg['form_url']), 'target="_blank" rel="noopener"'
    return '/ukevents/about/#add', ''


def card(ev):
    label, cls, expl, _ = STATUS[ev['status']]
    if ev['added'].lower().startswith('organiser'):
        label, cls = 'From organiser', 'ok'
    chips = [ev['who'].split(':')[0].split(';')[0], ev['cost'] if ev['cost'] != 'Not applicable' else '']
    if ev['first'] == 'Yes':
        chips.append('Good first event for someone new')
    chips.append(ev['category'])
    attrs = {
        'data-start': ev['start'], 'data-end': ev['end'], 'data-cat': ev['category'],
        'data-nat': '|'.join(ev['nations']), 'data-open': int(ev['open']), 'data-free': int(ev['free']),
        'data-first': ev['first'], 'data-org': ev['organiser'],
        **({'data-lat': geo(ev)['lat'], 'data-lon': geo(ev)['lon']} if 'lat' in geo(ev) else {}), 'data-est': int(not STATUS[ev['status']][3]), 'data-rank': ev['rank'] or 9999,
        'data-text': ' '.join([ev['title'], ev['venue'], ev['organiser'], ev['tradition'], ev['why']]).lower(),
    }
    a = ' '.join(f'{k}="{E(v)}"' for k, v in attrs.items())
    out = ev['link']
    return f"""<li class="ev" {a}>
<div><div class="when">{E(fmt_range(ev['start'], ev['end']))}</div><span class="badge {cls}" title="{E(expl)}">{E(label)}</span></div>
<div><h3><a href="/ukevents/event/{ev['slug']}/">{E(ev['title'])}</a></h3>
<p class="where">{PIN}<span><span class="vh">Location: </span>{E(ev['venue'])} · {E(ev['nation'])}{(' <span class="pn">(' + E(place_note(geo(ev))) + ')</span>') if geo(ev).get('kind') in ('many', 'tbc') else ''}</span></p>
<p class="org">{logo(ev)}<span><span class="vh">Organiser: </span>{E(ev['organiser'])}</span></p>
<ul class="chips" aria-label="Key facts">{''.join(f'<li>{E(c)}</li>' for c in chips if c)}</ul>
<p class="how"><strong>How to join:</strong> {E(ev['how'] or 'See the organiser’s page.')}</p>
{f'<p class="note"><strong>Note:</strong> {E(ev["remark"])}</p>' if ev['remark'] else ''}<div class="links"><a href="/ukevents/event/{ev['slug']}/">Details<span class="vh"> for {E(ev['title'])}</span></a><a href="{E(out)}" data-out="{E(ev['title'])}" rel="noopener" target="_blank">Organiser’s page<span class="vh"> for {E(ev['title'])} (opens in a new tab)</span> ↗</a></div>
</div></li>"""


def render_index(events, cfg, built):
    groups = {}
    for ev in events:
        groups.setdefault(ev['start'][:7], []).append(ev)
    sections = []
    for ym, evs in groups.items():
        y, m = ym.split('-')
        sections.append(f'<section class="mon" data-ym="{ym}"><h2 class="month" id="m-{ym}">{MONTHS[int(m)-1]} {y}</h2>'
                        f'<ol class="evs">{"".join(card(e) for e in evs)}</ol></section>')
    cats = sorted({e['category'] for e in events}, key=CATEGORIES.index)
    orgs = sorted({e['organiser'] for e in events}, key=lambda o: re.sub(r'^the ', '', o.lower()))
    years = sorted({e['start'][:4] for e in events})
    title = 'UK Christian events ' + ('–'.join([years[0], years[-1]]) if len(years) > 1 else years[0])
    desc = ('Festivals, pilgrimages, carol services, lectures and open days run by UK churches and Christian '
            'organisations, with who can go, cost, how to join and how sure the date is.')
    href, tgt = add_link(cfg)
    opts = lambda vals: ''.join(f'<option value="{E(v)}">{E(v)}</option>' for v in vals)
    month_opts = ''.join(f'<option value="{ym}">{MONTHS[int(ym[5:])-1]} {ym[:4]}</option>' for ym in groups)
    est = sum(1 for e in events if not STATUS[e['status']][3])
    body = f"""<main id="main">
<h1>{E(title)}</h1>
<p class="lead">{E(desc)} <span class="more-text">Most are open to anyone, Christian or not. Every listing links to the organiser, and each one says whether its date is confirmed or still estimated.</span></p>
<div class="actions"><a class="btn" href="{href}" {tgt}>Add your event</a><a class="btn ghost" href="/ukevents/about/">How events are chosen and checked</a></div>
<p class="notice"><strong>{est} of {len(events)} dates are still estimates</strong> from past years and are marked <span class="badge est">Date estimated</span>. Check with the organiser before you plan a trip.</p>
<form class="filters" role="search" aria-label="Filter events" onsubmit="return false">
<label class="q">Search<input type="search" id="f-q" placeholder="Event, place, organiser or tradition" autocomplete="off"></label>
<details class="more" id="more" open><summary>Filters<span id="nf"></span></summary><div class="grid">
<label>Month<select id="f-m"><option value="">Any month</option>{month_opts}</select></label>
<label>Where<select id="f-n"><option value="">Anywhere in the UK</option>{opts(NATIONS)}</select></label>
<label>Type<select id="f-c"><option value="">Any type</option>{opts(cats)}</select></label>
<label>Organiser<select id="f-o"><option value="">Any organiser</option>{opts(orgs)}</select></label>
<label>Sort<select id="f-s"><option value="date">By date</option><option value="open">Most open to anyone first</option></select></label>
<fieldset><legend>Show only</legend>
<label class="tick"><input type="checkbox" id="f-open">Open to anyone</label>
<label class="tick"><input type="checkbox" id="f-free">Free</label>
<label class="tick"><input type="checkbox" id="f-first">Good first event for someone new</label>
<label class="tick"><input type="checkbox" id="f-conf">Confirmed dates only</label>
<label class="tick"><input type="checkbox" id="f-past">Include past events</label>
</fieldset>
</div></details>
</form>
<div class="bar"><p id="count" aria-live="polite" style="margin:0">Showing all {len(events)} events</p><span class="views" role="group" aria-label="View"><button type="button" id="v-list" aria-pressed="true">List</button><button type="button" id="v-map" aria-pressed="false">Map</button></span><button type="button" id="reset">Clear filters</button></div>
<div id="mapview" hidden><div id="map" role="region" aria-label="Map of the events shown"></div><div class="nopin" id="nopin"></div></div>
<div id="list">{''.join(sections)}</div>
<p class="empty" id="empty" hidden>No events match these filters. <button type="button" onclick="document.getElementById('reset').click()">Clear filters</button></p>
</main>
<script>
(function(){{
var $=function(i){{return document.getElementById(i)}};
var list=$('list'),items=[].slice.call(list.querySelectorAll('.ev')),secs=[].slice.call(list.querySelectorAll('.mon'));
var ids=['q','m','n','c','o','s','open','free','first','conf','past'];
var view='list',map=null,layer=null;
var lq=null;
function loadLeaflet(cb){{if(window.L)return cb();if(lq)return lq.push(cb);lq=[cb];var c=document.createElement('link');c.rel='stylesheet';c.href='/vendor/leaflet/leaflet.css';document.head.appendChild(c);
 var s=document.createElement('script');s.src='/vendor/leaflet/leaflet.js';s.onload=function(){{var q=lq;lq=[];q.forEach(function(f){{f()}})}};document.head.appendChild(s);}}
function esc(t){{return String(t).replace(/[&<>"]/g,function(ch){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[ch]}})}}
function drawMap(){{
 var vis=items.filter(function(li){{return !li.hidden}}),pts=[],none=[];
 vis.forEach(function(li){{(li.dataset.lat?pts:none).push(li)}});
 $('nopin').innerHTML=none.length?'<strong>'+none.length+' of these events have no single place</strong> (many places, or venue not yet announced):<ul>'+none.map(function(li){{var a=li.querySelector('h3 a');return '<li><a href="'+a.getAttribute('href')+'">'+esc(a.textContent)+'</a> · '+esc(li.querySelector('.when').textContent)+'</li>'}}).join('')+'</ul>':'';
 $('nopin').hidden=!none.length;
 loadLeaflet(function(){{
  if(!map){{map=L.map('map',{{scrollWheelZoom:false}}).setView([54.5,-3],5);L.tileLayer('{TILES}',{{maxZoom:19,attribution:'{TILE_ATTR}'}}).addTo(map);layer=L.featureGroup().addTo(map);}}
  layer.clearLayers();
  var byPlace={{}};
  pts.forEach(function(li){{var k=li.dataset.lat+','+li.dataset.lon;(byPlace[k]=byPlace[k]||[]).push(li)}});
  Object.keys(byPlace).forEach(function(k){{var g=byPlace[k],ll=k.split(',').map(Number);
   var html=g.map(function(li){{var a=li.querySelector('h3 a');return '<div style="margin:0 0 8px"><a href="'+a.getAttribute('href')+'">'+esc(a.textContent)+'</a><br>'+esc(li.querySelector('.when').textContent)+'<br>'+esc(li.querySelector('.where').textContent.replace('Location: ',''))+'</div>'}}).join('');
   L.circleMarker(ll,{{radius:g.length>1?10:8,color:'#fff',weight:2,fillColor:'#3b2a8c',fillOpacity:.9}}).bindPopup(html,{{maxWidth:260}}).bindTooltip(g.length>1?g.length+' events':g[0].querySelector('h3 a').textContent).addTo(layer);}});
  setTimeout(function(){{map.invalidateSize();if(pts.length)map.fitBounds(layer.getBounds(),{{padding:[30,30],maxZoom:11}});else map.setView([54.5,-3],5);}},0);
 }});
}}
function setView(v,push){{view=v;$('v-list').setAttribute('aria-pressed',v==='list');$('v-map').setAttribute('aria-pressed',v==='map');
 $('mapview').hidden=v!=='map';list.hidden=v==='map';if(v==='map')drawMap();if(push!==false)apply();}}
var today=new Date();today=today.getFullYear()+'-'+String(today.getMonth()+1).padStart(2,'0')+'-'+String(today.getDate()).padStart(2,'0');
var flat=document.createElement('ol');flat.className='evs';flat.hidden=true;list.appendChild(flat);
var homes=items.map(function(li){{return li.parentNode}});
function val(k){{var el=$('f-'+k);return el.type==='checkbox'?el.checked:el.value}}
function apply(push){{
 var q=val('q').trim().toLowerCase(),m=val('m'),n=val('n'),c=val('c'),o=val('o'),s=val('s'),shown=0;
 items.forEach(function(li){{var d=li.dataset,ok=true;
  if(q&&d.text.indexOf(q)<0)ok=false;
  if(m&&!(d.start.slice(0,7)<=m&&d.end.slice(0,7)>=m))ok=false;
  if(n&&d.nat.split('|').indexOf(n)<0)ok=false;
  if(c&&d.cat!==c)ok=false;
  if(o&&d.org!==o)ok=false;
  if(val('open')&&d.open!=='1')ok=false;
  if(val('free')&&d.free!=='1')ok=false;
  if(val('first')&&d.first!=='Yes')ok=false;
  if(val('conf')&&d.est==='1')ok=false;
  if(!val('past')&&d.end<today)ok=false;
  li.hidden=!ok;if(ok)shown++;}});
 if(s==='open'){{var arr=items.slice().sort(function(a,b){{return a.dataset.rank-b.dataset.rank||(a.dataset.start<b.dataset.start?-1:1)}});
  arr.forEach(function(li){{flat.appendChild(li)}});flat.hidden=false;secs.forEach(function(x){{x.hidden=true}});}}
 else{{items.forEach(function(li,i){{homes[i].appendChild(li)}});flat.hidden=true;
  secs.forEach(function(x){{x.hidden=!x.querySelector('.ev:not([hidden])')}});}}
 $('count').textContent=shown===items.length?'Showing all '+shown+' events':'Showing '+shown+' of '+items.length+' events';
 $('empty').hidden=shown>0;
 if(view==='map')drawMap();
 var na=ids.filter(function(k){{var v=val(k);return k!=='q'&&k!=='s'&&v}}).length;$('nf').textContent=na?' ('+na+' on)':'';
 if(na)$('more').open=true;
 var h=ids.map(function(k){{var v=val(k);return v===true?k+'=1':(v&&v!==false&&!(k==='s'&&v==='date')?k+'='+encodeURIComponent(v):'')}}).filter(Boolean).concat(view==='map'?['v=map']:[]).join('&');
 if(push!==false)history.replaceState(null,'',h?'#'+h:location.pathname);
}}
function load(){{var p={{}};location.hash.slice(1).split('&').forEach(function(x){{var i=x.indexOf('=');if(i>0)p[x.slice(0,i)]=decodeURIComponent(x.slice(i+1))}});
 ids.forEach(function(k){{var el=$('f-'+k);if(el.type==='checkbox')el.checked=p[k]==='1';else el.value=p[k]||(k==='s'?'date':'')}});
 view=p.v==='map'?'map':'list';setView(view,false);apply(false);}}
$('v-list').addEventListener('click',function(){{setView('list')}});$('v-map').addEventListener('click',function(){{setView('map')}});
ids.forEach(function(k){{$('f-'+k).addEventListener(k==='q'?'input':'change',function(){{apply()}})}});
$('reset').addEventListener('click',function(){{ids.forEach(function(k){{var el=$('f-'+k);if(el.type==='checkbox')el.checked=false;else el.value=k==='s'?'date':''}});apply();}});
load();
}})();
</script>
"""
    return head(title, desc, SITE) + body + foot(built, len(events))


def jsonld(ev):
    if not STATUS[ev['status']][3]:
        return ''
    loc = {"@type": "Place", "name": ev['venue'],
           "address": {"@type": "PostalAddress", "addressCountry": "GB", "addressRegion": ev['nation']}}
    if ev['postcode']:
        loc['address']['postalCode'] = ev['postcode']
    d = {"@context": "https://schema.org", "@type": "Event", "name": ev['title'],
         "startDate": ev['start'], "endDate": ev['end'],
         "eventStatus": "https://schema.org/EventScheduled",
         "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
         "location": loc, "description": ev['why'] or ev['how'],
         "organizer": {"@type": "Organization", "name": ev['organiser'], **({"url": ev['website']} if ev['website'] else {})},
         "isAccessibleForFree": ev['free'], "url": SITE + 'event/' + ev['slug'] + '/'}
    if ev['booking'] or ev['free']:
        offer = {"@type": "Offer", "url": ev['booking'] or ev['link'], "availability": "https://schema.org/InStock"}
        if ev['free']:
            offer.update({"price": 0, "priceCurrency": "GBP"})
        d['offers'] = offer
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + '</script>\n'


def event_map(ev):
    g = geo(ev)
    if 'lat' not in g:
        return f'<p class="nopin">{PIN} {E(place_note(g) or "No map: the venue is not a single place.")}</p>'
    lat, lon = g['lat'], g['lon']
    q = urllib.parse.quote(ev['venue'] if g['kind'] == 'one' else f"{lat},{lon}")
    note = f'<p class="pn">{E(place_note(g))}</p>' if place_note(g) else ''
    return f'''<h2 style="font-size:20px;margin:22px 0 6px">Location</h2>
<p class="where" style="display:flex;gap:6px">{PIN}<span>{E(ev['venue'])} · {E(ev['nation'])}</span></p>{note}
<div class="evmap" id="evmap" role="region" aria-label="Map showing {E(ev['venue'])}"></div>
<p class="maplinks"><a href="https://www.google.com/maps/search/?api=1&amp;query={lat},{lon}" rel="noopener" target="_blank">Open in Google Maps<span class="vh"> (new tab)</span> ↗</a><a href="https://www.openstreetmap.org/?mlat={lat}&amp;mlon={lon}#map=16/{lat}/{lon}" rel="noopener" target="_blank">OpenStreetMap<span class="vh"> (new tab)</span> ↗</a><a href="https://www.google.com/maps/dir/?api=1&amp;destination={lat},{lon}" rel="noopener" target="_blank">Directions<span class="vh"> (new tab)</span> ↗</a></p>
<link rel="stylesheet" href="/vendor/leaflet/leaflet.css"><script src="/vendor/leaflet/leaflet.js"></script>
<script>(function(){{var m=L.map('evmap',{{scrollWheelZoom:false}}).setView([{lat},{lon}],{15 if g['kind'] == 'one' else 11});
L.tileLayer('{TILES}',{{maxZoom:19,attribution:'{TILE_ATTR}'}}).addTo(m);
L.circleMarker([{lat},{lon}],{{radius:10,color:'#fff',weight:3,fillColor:'#3b2a8c',fillOpacity:.95}}).addTo(m);}})();</script>'''


def render_event(ev, cfg, built, n):
    label, cls, expl, _ = STATUS[ev['status']]
    if ev['added'].lower().startswith('organiser'):
        label, cls = 'From organiser', 'ok'
    rows = [("When", f"{E(fmt_range(ev['start'], ev['end']))} <span class=\"badge {cls}\">{E(label)}</span><br><span style=\"color:var(--muted)\">{E(expl)}</span>"),
            ("Where", E(ev['venue']) + (f" ({E(ev['postcode'])})" if ev['postcode'] else '') + ' · ' + E(ev['nation'])),
            ("Who can attend", E(ev['who'])), ("Cost", E(ev['cost'])),
            ("Good first event for someone new to church?", E(ev['first'] or 'Not stated')),
            ("How to join", E(ev['how'] or 'See the organiser’s page.')),
            ("Type", E(ev['category'])), ("Tradition", E(ev['tradition'] or 'Not stated'))]
    if ev['access']:
        rows.append(("Access", E(ev['access'])))
    if ev['under18'] == 'Yes':
        rows.append(("For under-18s", "Yes. The organiser has told us it has a safeguarding policy."))
    org = E(ev['organiser'])
    if ev['website']:
        org = f'<a href="{E(ev["website"])}" data-out="{E(ev["title"])}" rel="noopener">{org}</a>'
    if ev['charity']:
        org += (f' · registered charity <a href="https://register-of-charities.charitycommission.gov.uk/charity-search/-/charity-details/'
                f'{E(ev["charity"].split("-")[0])}" rel="noopener">{E(ev["charity"])}</a>')
    rows.append(("Organiser", org))
    if ev['source']:
        rows.append(("Where the date comes from", f'<a href="{E(ev["source"])}" rel="noopener">{E(re.sub(r"^https?://(www\\.)?", "", ev["source"])[:70])}</a>'))
    rows.append(("Listed by", E(ev['added']) + (f" · last checked {E(ev['checked'])}" if ev['checked'] else '')))
    href, tgt = add_link(cfg)
    desc = f"{ev['title']}: {fmt_range(ev['start'], ev['end'])}, {ev['venue']}. {ev['who']}. {ev['cost']}."
    body = f"""<main id="main">
<p class="crumb"><a href="/ukevents/">All UK Christian events</a> › {E(ev['category'])}</p>
<h1>{E(ev['title'])}</h1>
<p class="orghead">{logo(ev, 48)}<span><span class="vh">Organiser: </span>{E(ev['organiser'])}</span></p>
<p class="lead">{E(ev['why'])}</p>
{f'<p class="note"><strong>Note:</strong> {E(ev["remark"])}</p>' if ev['remark'] else ''}
<div class="actions"><a class="btn" href="{E(ev['link'])}" data-out="{E(ev['title'])}" rel="noopener" target="_blank">Book or find out more<span class="vh"> (opens the organiser’s page in a new tab)</span> ↗</a></div>
<dl class="facts">{''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in rows)}</dl>
{event_map(ev)}
<p>Is something wrong or out of date? <a href="{href}" {tgt}>Send a correction</a> (choose “Correction to a listing”).</p>
</main>
"""
    return head(f"{ev['title']} {ev['start'][:4]} · UK Christian events", desc, SITE + 'event/' + ev['slug'] + '/', jsonld(ev)) + body + foot(built, n)


def render_about(cfg, built, n):
    href, tgt = add_link(cfg)
    form_line = (f'<p><a class="btn" href="{href}" {tgt}>Open the form</a></p>' if cfg.get('form_url') else
                 '<p class="notice">The form opens soon. Until then this list holds only events found by ChurchMaps research.</p>')
    s = lambda k: f"<li><span class=\"badge {STATUS[k][1]}\">{E(STATUS[k][0])}</span> {E(STATUS[k][2])}</li>"
    body = f"""<main id="main" class="prose">
<p class="crumb"><a href="/ukevents/">All UK Christian events</a></p>
<h1>How events are chosen and checked</h1>
<p class="lead">This is a free list of Christian events in the UK that anyone can look through. It started from ChurchMaps research and churches and Christian organisations can add their own events. Every addition is checked by a person before it appears.</p>
<h2 id="what">What we list</h2>
<ul>
<li>Events in England, Scotland, Wales or Northern Ireland run by a church or Christian organisation from the mainstream traditions: Anglican, Catholic, Orthodox, Protestant, Pentecostal and independent churches.</li>
<li>Events with something for the wider public or the wider church: festivals, pilgrimages, carol services, public witness, lectures, conferences, retreats, open days and national days of prayer.</li>
<li>Each event needs its own public web page with the date, so readers can check it.</li>
<li>Assemblies for delegates and invitation-only services are listed because people can watch or follow them, but they are marked clearly and sorted last.</li>
</ul>
<p>We do not list regular weekly services, private meetings, events that only sell products, party-political or election campaigning, or events by groups outside the mainstream Christian traditions. We may shorten or reword a listing so all listings read the same way.</p>
<h2 id="labels">How sure is each date?</h2>
<ul>{s('Confirmed by organiser')}{s('Given by organiser')}{s('Fixed by calendar rule')}{s('Announced (secondary source)')}{s('Estimate from past pattern')}</ul>
<p>Only events with a confirmed, fixed or announced date carry event markup for search engines. Estimated dates do not, so search results never show a guess as a fact.</p>
<h2 id="add">Add your event</h2>
<ol>
<li>Fill in the form: about ten questions, five minutes. You need the date, the place, who can come, the cost and a link to your own page about the event.</li>
<li>We check it against your web page and the charity register, usually within seven days.</li>
<li>Once approved it appears here the next morning, with the label “From organiser”.</li>
</ol>
{form_line}
<p>Events for under-18s are listed only if the organiser confirms it has a safeguarding policy.</p>
<h2 id="corrections">Corrections and removal</h2>
<p>Use the same form and choose “Correction to a listing” or “Remove a listing”. Organisers can ask for their event to be taken down at any time.</p>
<h2 id="privacy">Privacy</h2>
<p>The form asks for your name, your e-mail address and your role so we can check the listing with you. These are never published, never shared and never used for marketing. They are kept in a private spreadsheet only ChurchMaps can see and deleted 24 months after the event. The legal basis is legitimate interest: checking that a listing is genuine. To see or delete your details, use the form and choose “Remove my details”. Only the event facts you give (name, date, place, cost, who can come, how to join, organiser and links) are published.</p>
<p>This site uses Google Analytics to count visits and clicks on organiser links. It does not record who you are.</p>
<p>Maps load their background tiles from Esri, so Esri sees your browser's address, as with any web map. Map pins show event venues only, never anyone's home.</p>
<h2 id="data">Data</h2>
<p>The whole list can be downloaded as <a href="/ukevents/data/events.json">JSON</a> or <a href="/ukevents/data/events.csv">CSV</a> and reused with credit to churchmaps.org (CC BY 4.0).</p>
</main>
"""
    return head('How UK Christian events are chosen and checked', 'What the ChurchMaps list of UK Christian events includes, how dates are labelled, how to add an event and how submissions are handled.', SITE + 'about/') + body + foot(built, n)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv')
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--today')
    ap.add_argument('--force', action='store_true', help='skip the 70%% guard')
    args = ap.parse_args()
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    text, rows = load(args)
    events, rejected = build_events(rows, today)
    report = {'rows': len(rows), 'published': len(events), 'rejected': rejected}
    print(json.dumps(report, indent=1, ensure_ascii=False))
    if args.check_only:
        return
    prev = os.path.join(OUT, 'data', 'events.json')
    if os.path.exists(prev) and not args.force:
        old = len(json.load(open(prev))['events'])
        if len(events) < 0.7 * old:
            sys.exit(f'Only {len(events)} events against {old} last time: the sheet looks broken. Nothing written (use --force if this is intended).')
    cfg = json.load(open(os.path.join(OUT, 'config.json')))
    lp = os.path.join(OUT, 'logos', 'index.json')
    if os.path.exists(lp):
        LOGOS.update(json.load(open(lp)))
    pp = os.path.join(OUT, 'data', 'places.json')
    if os.path.exists(pp):
        PLACES.update(json.load(open(pp)))
    for e in events:
        g = geo(e)
        e['place'] = {k: g[k] for k in ('kind', 'lat', 'lon') if k in g} if g else {}
    built = today.isoformat()
    pub = [{k: v for k, v in e.items() if k not in ('nations', '_row')} for e in events]
    if os.path.exists(prev):
        o = json.load(open(prev))
        if o.get('events') == pub:   # nothing changed: keep the old date so the pages stay byte-identical
            built = o['built']
    write(os.path.join(OUT, 'data', 'events.json'), json.dumps({'built': built, 'source': 'https://churchmaps.org/ukevents/',
          'licence': 'CC BY 4.0', 'events': pub},
          ensure_ascii=False, indent=1))
    write(os.path.join(OUT, 'data', 'report.json'), json.dumps(report, ensure_ascii=False, indent=1))
    # The public CSV is written from the screened, cleaned events (never the raw sheet text).
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n')
    w.writerow(['Event', 'Start', 'End', 'Date status', 'Who can attend', 'Cost', 'Good first event for someone new',
                'How to join', 'Type', 'Tradition', 'Nation', 'Venue', 'Postcode', 'Description', 'Organiser',
                'Charity no.', 'Organiser website', 'Link', 'Date source', 'Access', 'Listed by', 'Last checked',
                'Page on churchmaps.org', 'Remarks'])
    for e in events:
        w.writerow([e['title'], e['start'], e['end'], e['status'], e['who'], e['cost'], e['first'], e['how'], e['category'],
                    e['tradition'], e['nation'], e['venue'], e['postcode'], e['why'], e['organiser'], e['charity'],
                    e['website'], e['link'], e['source'], e['access'], e['added'], e['checked'], SITE + 'event/' + e['slug'] + '/', e['remark']])
    write(os.path.join(OUT, 'data', 'events.csv'), buf.getvalue())
    # Build input kept in the repository: the accepted rows only, research notes removed (rejected rows never kept).
    buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(HEADER + OPTIONAL)
    for e in sorted(events, key=lambda e: (e['rank'] or 9999, e['start'])):
        w.writerow(e['_row'])
    write(os.path.join(OUT, 'data', 'source.csv'), buf.getvalue())
    write(os.path.join(OUT, 'index.html'), render_index(events, cfg, built))
    write(os.path.join(OUT, 'about', 'index.html'), render_about(cfg, built, len(events)))
    evdir = os.path.join(OUT, 'event')
    keep = {e['slug'] for e in events}
    if os.path.isdir(evdir):
        for d in os.listdir(evdir):
            if d not in keep:
                shutil.rmtree(os.path.join(evdir, d))
    for e in events:
        write(os.path.join(evdir, e['slug'], 'index.html'), render_event(e, cfg, built, len(events)))


if __name__ == '__main__':
    main()
