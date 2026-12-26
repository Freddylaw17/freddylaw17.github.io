"""One definition of a church for every ChurchMaps map: helpers around tools/inclusion.json.

    import inclusion
    R = inclusion.registry()
    g = inclusion.group_of(R, family_name, listing_name)   # id of a group shown separately, or None
    s = inclusion.city_stats(city)                          # counts and rates with and without them
    html = inclusion.methods_html(R)                        # the Methods page section

The same patterns run in the browser (tools/inclusion_fix.py embeds them), so a listing is
classed the same way on the map, on its key facts page and in tests/inclusion_check.py.
"""
import html, json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def registry():
    return json.load(open(os.path.join(ROOT, 'tools', 'inclusion.json'), encoding='utf-8'))


def _rx(p):
    return re.compile(p, re.I) if p else None


def group_of(R, family, name):
    """Group id for a listing: a matching family name wins, then a matching listing name."""
    for g in R['separate']:
        f = _rx(g['family_re'])
        if f and f.search(family or ''):
            return g['id']
    for g in R['separate']:
        n = _rx(g['name_re'])
        if n and n.search(name or ''):
            return g['id']
    return None


def data_file(city):
    d = os.path.join(ROOT, city, 'd.js')
    return d if os.path.exists(d) else os.path.join(ROOT, city, 'index.html')


def load_D(city):
    js = os.path.join(ROOT, 'tools', 'rebuild', 'dget.js')
    out = subprocess.run(['node', js, data_file(city)], capture_output=True, text=True)
    if out.returncode or not out.stdout.strip():
        return None
    try:
        return json.loads(out.stdout)
    except ValueError:
        return None


def population(D):
    return sum((f['properties'].get('m') or {}).get('pop', [0])[0] or 0 for f in D['nta']['features'])


def rate(n, pop):
    """Per 10,000, as the home cards and Methods page give it: two decimals, two significant figures below 0.1."""
    if not pop:
        return None
    r = n / pop * 1e4
    return float('%.2g' % r) if r < 0.1 else round(r, 2)


def card_residents(city):
    """Residents stated on the city's home-page card, so the rate matches the card; None if not found."""
    h = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<a class="card" href="/%s/"[\s\S]*?<p class="pop">([\d,]+) residents' % re.escape(city), h)
    return int(m.group(1).replace(',', '')) if m else None


def city_stats(city, R=None, D=None):
    """None if the map has no family list. Otherwise listings, residents and both rates.
    Residents come from the home-page card where it states them, else from the map's area data."""
    R = R or registry()
    D = D or load_D(city)
    if not D or not D.get('fam') or not D.get('cong') or not D.get('nta'):
        return None
    fam = {f[0]: f[1] for f in D['fam']}
    by = {}
    for c in D['cong']:
        g = group_of(R, fam.get(c.get('g'), c.get('fm', '')), c.get('n', ''))
        if g:
            by[g] = by.get(g, 0) + 1
    n, k = len(D['cong']), sum(by.values())
    pop = card_residents(city) or population(D)
    # families shown separately as a whole, in the page's own words
    fams = [f[1] for f in D['fam'] if any(_rx(g['family_re']) and _rx(g['family_re']).search(f[1]) for g in R['separate'])]
    return dict(city=city, n=n, k=k, by=by, pop=pop, rate=rate(n, pop), rate_without=rate(n - k, pop), families=fams)


def methods_html(R=None):
    R = R or registry()
    e = html.escape
    sep = ''.join(f'<dt>{e(g["label"])}</dt><dd>{e(g["why"])}</dd>' for g in R['separate'])
    exc = ''.join(f'<li>{e(x)}</li>' for x in R['excluded'])
    seph = f'  <h3>Counted, and shown as their own family</h3>\n  <p>{e(R["separate_intro"])}</p>\n' + (f'  <dl class="defs">{sep}</dl>\n' if sep else '')
    return (f'<p>{e(R["rule"])}</p>\n' + seph + f'  <h3>Left off every map</h3>\n  <p>{e(R["excluded_intro"])}</p>\n  <ul>{exc}</ul>\n'
            f'  <p>{e(R["rates"])}</p>\n  <p>{e(R["exceptions"])}</p>\n'
            f'  <p>The list of groups is kept in one file, <a href="https://github.com/Freddylaw17/freddylaw17.github.io/blob/main/tools/inclusion.json">tools/inclusion.json</a>, last changed <time datetime="{R["updated"]}">{R["updated"]}</time>. '
            f'If you think a group is placed wrongly, please <a href="https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform" rel="noopener">tell us</a>.</p>')
