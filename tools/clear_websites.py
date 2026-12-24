#!/usr/bin/env python3
"""Remove church website links whose domain no longer belongs to the church.

Usage: python3 tools/clear_websites.py [--dry-run]

The domains are listed in tools/bad_websites.tsv (one host per line, with what
the address showed when it was checked). For every map in the repository this
blanks each link to one of those hosts:

  * in the map data (const D = {...} in <city>/index.html, its language
    versions and <city>/d.js), only inside D, so page text is left alone;
  * in the downloads <city>/data/*.csv (cells) and *.geojson (string values).

The listing itself stays on the map; only the link goes. A host matches with or
without "www.", and its subdomains match too (beauty91.church.hanmom.com
matches hanmom.com only if hanmom.com is listed).

Afterwards run node tools/seo_pages.js <city> for each city it names, so the
facts and churches pages are rebuilt, then node tests/denylist_check.js.
"""
import csv, glob, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = re.compile(r'"((?:https?://|www\.)[^"\\]*(?:\\.[^"\\]*)*)"', re.I)


def load_hosts():
    hosts = set()
    for line in open(os.path.join(ROOT, 'tools', 'bad_websites.tsv'), encoding='utf8'):
        if line.strip() and not line.startswith('#'):
            hosts.add(line.split('\t')[0].strip().lower())
    return hosts


def host_of(url):
    u = re.sub(r'^[a-z]+://', '', url.strip(), flags=re.I)
    h = re.split(r'[/?#:]', u, maxsplit=1)[0].lower()
    return h[4:] if h.startswith('www.') else h


# An email address typed into the website field ("name2030agmail.com") is a private contact: clear it too.
MAILHOST = re.compile(r'(?:g(?:oogle)?mail|yahoo|hotmail|outlook|icloud)(?:\.|com$)')


def is_bad(url, hosts):
    h = host_of(url)
    return bool(MAILHOST.search(h)) or h in hosts or any(h.endswith('.' + b) for b in hosts)


def d_span(t):
    """Start and end of the D object literal, or None."""
    m = re.search(r'(?:const|let|var)\s+D\s*=\s*\{', t)
    if not m:
        return None
    j = t.index('{', m.start())
    depth, k, s = 0, j, None
    while k < len(t):
        c = t[k]
        if s:
            if c == '\\':
                k += 2
                continue
            if c == s:
                s = None
        elif c in '"\'':
            s = c
        elif c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0:
                return j, k + 1
        k += 1
    return None


def clear_json_strings(text, hosts):
    n = 0

    def sub(m):
        nonlocal n
        if is_bad(m.group(1), hosts):
            n += 1
            return '""'
        return m.group(0)
    return URL.sub(sub, text), n


def main():
    dry = '--dry-run' in sys.argv
    hosts = load_hosts()
    total, cities = 0, set()
    pages = sorted(set(glob.glob(os.path.join(ROOT, '*', 'index.html')) +
                       glob.glob(os.path.join(ROOT, '*', '*', 'index.html')) +
                       glob.glob(os.path.join(ROOT, '*', 'd.js'))))
    for path in pages:
        rel = os.path.relpath(path, ROOT)
        if rel.split(os.sep)[1] in ('facts', 'churches', 'areas'):
            continue
        t = open(path, encoding='utf8').read()
        span = d_span(t)
        if not span:
            continue
        a, b = span
        body, n = clear_json_strings(t[a:b], hosts)
        if n:
            print(f'{rel}: {n} link(s) cleared')
            total += n
            cities.add(rel.split(os.sep)[0])
            if not dry:
                open(path, 'w', encoding='utf8').write(t[:a] + body + t[b:])
    for path in sorted(glob.glob(os.path.join(ROOT, '*', 'data', '*.csv'))):
        raw = open(path, 'rb').read()
        bom = raw.startswith(b'\xef\xbb\xbf')
        text = raw.decode('utf-8-sig')
        nl = '\r\n' if '\r\n' in text else '\n'
        rows = list(csv.reader(io.StringIO(text, newline='')))
        n = 0
        for r in rows:
            for i, cell in enumerate(r):
                if re.match(r'(?:https?://|www\.)', cell.strip(), re.I) and is_bad(cell, hosts):
                    r[i] = ''
                    n += 1
        if n:
            rel = os.path.relpath(path, ROOT)
            print(f'{rel}: {n} link(s) cleared')
            total += n
            if not dry:
                buf = io.StringIO()
                csv.writer(buf, lineterminator=nl).writerows(rows)
                out = buf.getvalue()
                if not text.endswith(('\n', '\r')):
                    out = out[:-len(nl)]
                open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf8'))
    for path in sorted(glob.glob(os.path.join(ROOT, '*', 'data', '*.geojson'))):
        t = open(path, encoding='utf8').read()
        t2, n = clear_json_strings(t, hosts)
        if n:
            print(f'{os.path.relpath(path, ROOT)}: {n} link(s) cleared')
            total += n
            if not dry:
                open(path, 'w', encoding='utf8').write(t2)
    print(f'{"would clear" if dry else "cleared"} {total} link(s); cities: {" ".join(sorted(cities)) or "none"}')


if __name__ == '__main__':
    main()
