"""First-paint fix for churchmaps.org city pages (24 Dec 2026, UI/UX review).

Google Fonts was loaded with a render-blocking <link rel="stylesheet">, so on a slow phone
nothing was drawn until the font CSS arrived. This turns it into a non-blocking load
(preload + onload swap). There is no <noscript> copy on purpose: without JavaScript the page shows
the system font, and tests/seo_check.js reads the first <noscript> as the page summary. The fonts
already use display=optional, so text first shows in the fallback font and never jumps.
Idempotent. Usage: python3 tools/perf_fix.py path/to/index.html [...]
"""
import re, sys

OLD = re.compile(r'(<link rel="preload" as="style" href="https://fonts\.googleapis\.com/css2\?[^"]+" onload="[^"]+">)<noscript><link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]+"></noscript>')
PAT = re.compile(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/css2\?[^"]+)">')

def patch(path):
    s = open(path, encoding='utf8').read()
    s0 = s
    s = OLD.sub(r'\1', s)  # earlier form of this fix carried a <noscript> copy
    n = PAT.sub(lambda m: '<link rel="preload" as="style" href="%s" onload="this.onload=null;this.rel=\'stylesheet\'">' % m.group(1), s)
    s = s0
    if n != s:
        open(path, 'w', encoding='utf8').write(n); print('patched', path)

if __name__ == '__main__':
    for p in sys.argv[1:]:
        patch(p)
