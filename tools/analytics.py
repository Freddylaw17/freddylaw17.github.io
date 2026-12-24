#!/usr/bin/env python3
"""Put the site's analytics rule into every HTML page (see /privacy/ and README "Privacy and analytics").

- Ordinary pages: the Google tag loads only if the visitor has not switched analytics off on /privacy/
  (localStorage "cm-analytics" = "off") and the browser does not send Global Privacy Control.
  Google signals and ad personalisation are off, so the tag is used only for statistics.
  The cookieless Cloudflare beacon follows the same switch.
- Pages of maps marked coverage "public" in tools/home_cities.json (maps that show only public,
  recognised church buildings because of law or safety) load NO analytics at all. They keep a local
  gtag() that only fills an in-page array, so the maps' own usage-event code still runs and sends nothing.

Run after adding or rebuilding any page:  python3 tools/analytics.py
Checked by tests/privacy_check.js.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
GA = 'G-SY36GE11P8'
CF = '8e891e6416bf46d38b02eb0858897c32'
TRACK = ("<!-- Google tag --><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
         "(function(){try{if(localStorage.getItem('cm-analytics')==='off'||navigator.globalPrivacyControl===true)return}catch(e){}"
         "var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=" + GA + "';"
         "document.head.appendChild(s);gtag('js',new Date());gtag('config','" + GA + "',{allow_google_signals:false,allow_ad_personalization_signals:false})})();</script>")
NOTRACK = ("<!-- No analytics on this map: https://churchmaps.org/privacy/ --><script>window.dataLayer=window.dataLayer||[];"
           "function gtag(){dataLayer.push(arguments);}</script>")
CF_TAG = ("<script>(function(){try{if(localStorage.getItem('cm-analytics')==='off'||navigator.globalPrivacyControl===true)return}catch(e){}"
          "var s=document.createElement('script');s.defer=true;s.src='https://static.cloudflareinsights.com/beacon.min.js';"
          "s.setAttribute('data-cf-beacon','{\"token\": \"" + CF + "\"}');(document.body||document.head).appendChild(s)})();</script>")

OLD_GA = re.compile(r"<!-- Google tag --><script async src=\"https://www\.googletagmanager\.com/gtag/js\?id=" + GA +
                    r"\"></script><script>window\.dataLayer=window\.dataLayer\|\|\[\];function gtag\(\)\{dataLayer\.push\(arguments\);\}"
                    r"gtag\('js',new Date\(\)\);gtag\('config','" + GA + r"'\);</script>")
ANY_GA = re.compile(re.escape(TRACK) + '|' + re.escape(NOTRACK) + '|' + OLD_GA.pattern)
OLD_CF = re.compile(r"(?:<!-- Cloudflare Web Analytics -->)?<script defer src='https://static\.cloudflareinsights\.com/beacon\.min\.js' "
                    r"data-cf-beacon='\{\"token\": \"" + CF + r"\"\}'></script>(?:<!-- End Cloudflare Web Analytics -->)?")
ANY_CF = re.compile(re.escape(CF_TAG) + '|' + OLD_CF.pattern)


def no_track_dirs():
    d = json.loads((ROOT / 'tools' / 'home_cities.json').read_text(encoding='utf8'))
    return sorted(k for k, v in d.items() if not k.startswith('_') and v['coverage'] == 'public')


def pages():
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if rel.parts[0] in ('node_modules', '.git', 'build') or rel.parts[0].startswith('.'):
            continue
        yield p, rel


def main(check=False):
    quiet = set(no_track_dirs())
    changed, stale = 0, []
    for p, rel in pages():
        h = p.read_text(encoding='utf8')
        if not ANY_GA.search(h) and not ANY_CF.search(h):
            continue
        off = rel.parts[0] in quiet
        n = ANY_GA.sub(lambda m: NOTRACK if off else TRACK, h)
        n = ANY_CF.sub('' if off else CF_TAG, n)
        if n != h:
            stale.append(str(rel))
            if not check:
                p.write_text(n, encoding='utf8')
                changed += 1
    if check:
        return stale
    print(f'analytics rule applied: {changed} pages changed; no analytics under: {", ".join(sorted(quiet))}')


if __name__ == '__main__':
    main()
