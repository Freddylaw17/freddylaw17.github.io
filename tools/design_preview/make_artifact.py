#!/usr/bin/env python3
"""Package the two home-page mock-ups as one private preview page.

usage: make_artifact.py <mock dir> <out dir>      (both outside the repository)

<mock dir> is what build.py wrote (a/index.html, b/index.html, plates/, photos/).
<out dir> receives:
  index.html        the review shell: direction switch and width presets around an <iframe>
  a/index.html      direction A, the mock-up itself
  b/index.html      direction B
  plates/, photos/  the pictures both mock-ups use

The mock-ups are changed in three ways only, none of them visible:
  * the web-font stylesheet is linked the plain way (no onload attribute);
  * the favicon link is dropped;
  * a short script stops links that leave the home page and tells the shell where they lead.
"""
import os
import re
import shutil
import sys

SRC, OUT = sys.argv[1], sys.argv[2]

FONT_PRELOAD = re.compile(r'<link rel="preload" as="style" href="(https://fonts\.googleapis\.com/[^"]+)"[^>]*>')
FAVICON = re.compile(r'<link rel="icon"[^>]*>\n?')

STAY = '''<script>
// Preview only. Links that leave the home page are stopped; the review shell says where they lead.
document.addEventListener('click', function (e) {
  var a = e.target.closest ? e.target.closest('a[href]') : null;
  if (!a) return;
  var href = a.getAttribute('href');
  if (!href || href.charAt(0) === '#') return;
  e.preventDefault();
  if (window.parent !== window) window.parent.postMessage({ previewLink: href }, '*');
}, true);
</script>
'''


def inner(direction):
    html = open(os.path.join(SRC, direction, 'index.html'), encoding='utf-8').read()
    html, n = FONT_PRELOAD.subn(lambda m: '<link rel="stylesheet" href="%s">' % m.group(1), html)
    assert n == 1, 'font link not found in %s' % direction
    html = FAVICON.sub('', html)
    # two plate sizes are enough for a preview: 200 px for phone lists, full size for everything else
    html, m = re.subn(r' \.\./plates/m/[a-z0-9-]+\.webp 400w,', '', html)
    assert m > 0 and '/plates/m/' not in html, 'unexpected srcset in %s' % direction
    assert '</body>' in html
    html = html.replace('</body>', STAY + '</body>')
    os.makedirs(os.path.join(OUT, direction), exist_ok=True)
    open(os.path.join(OUT, direction, 'index.html'), 'w', encoding='utf-8').write(html)
    return len(html)


def copy_tree(name):
    src = os.path.join(SRC, name)
    if not os.path.isdir(src):
        return 0
    n = 0
    for root, _dirs, files in os.walk(src):
        for f in files:
            if not f.lower().endswith(('.webp', '.jpg', '.jpeg', '.png')):
                continue
            rel = os.path.relpath(os.path.join(root, f), SRC)
            if rel.startswith(os.path.join('plates', 'm') + os.sep):
                continue
            dst = os.path.join(OUT, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(os.path.join(root, f), dst)
            n += 1
    return n


os.makedirs(OUT, exist_ok=True)
sizes = {d: inner(d) for d in ('a', 'b')}
plates = copy_tree('plates')
photos = copy_tree('photos')
shell = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview_shell.tmpl'), encoding='utf-8').read()
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(shell)
print('a %d bytes; b %d bytes; shell %d bytes; %d plate files; %d photo files' % (sizes['a'], sizes['b'], len(shell), plates, photos))
