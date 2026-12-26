#!/usr/bin/env python3
"""Package the step 2 preview: the rebuilt home page and before/after captures of the content templates.

    python3 make_step2.py <repo root> <captures dir> <artifact dir>

Writes <artifact dir>/home/index.html (the repository's index.html with its pictures pointed at ../prev/ and
links that leave the page stopped), <artifact dir>/prev/ (800 px previews and the land outline) and
<artifact dir>/pages/ (a comparison page built from before*/after* captures made by a capture script).
"""
import html, os, re, shutil, sys
from PIL import Image

REPO, SHOTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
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

h = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
h, n = re.subn(r'<link rel="preload" as="style" href="(https://fonts\.googleapis\.com/[^"]+)"[^>]*>', r'<link rel="stylesheet" href="\1">', h)
assert n == 1
h = re.sub(r'<link rel="(?:icon|apple-touch-icon|canonical|alternate)"[^>]*>\n?', '', h)
# the preview loads no analytics and no site files: drop every script that names the tag manager
h, n = re.subn(r'<script>(?:(?!</script>)[\s\S])*?(?:googletagmanager|cm-analytics)[\s\S]*?</script>\n?', '', h)
assert n >= 1 and 'googletagmanager' not in h
files = {}   # served name -> file in the repository
def pic(m):
    src = m.group(1)                                  # e.g. /previews/lagos-800.webp or /tokyo/preview-800.webp
    name = src.strip('/').replace('previews/', '').replace('/', '-')
    files[name] = src.strip('/')
    return 'srcset="../prev/%s"' % name
h = re.sub(r'srcset="(/[a-z0-9/-]+-800\.webp) 800w, /[a-z0-9/-]+\.webp 1200w"', pic, h)
cities = sorted(files)
names = iter(re.findall(r'srcset="\.\./prev/([a-z0-9-]+\.webp)"', h))
h = re.sub(r'<img src="/?[a-z0-9/-]+\.png(?:\?[^"]*)?"', lambda m: '<img src="../prev/%s"' % next(names), h)
h = h.replace('href="/previews/world-land.svg"', 'href="../prev/world-land.svg"')
assert not re.search(r'(?:src|srcset)="/?(?!\.\./)[a-z0-9/-]+\.(?:png|webp)', h), 'a picture still points at the site'
h = h.replace('</body>', STAY + '</body>')
os.makedirs(os.path.join(OUT, 'home'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'prev'), exist_ok=True)
open(os.path.join(OUT, 'home', 'index.html'), 'w', encoding='utf-8').write(h)
for name, src in files.items():
    shutil.copyfile(os.path.join(REPO, src), os.path.join(OUT, 'prev', name))
shutil.copyfile(os.path.join(REPO, 'previews', 'world-land.svg'), os.path.join(OUT, 'prev', 'world-land.svg'))

PAGES = [('_about_', '關於', '/about/'), ('_methods_', '方法與覆蓋', '/methods/'), ('_research_', '數據', '/research/'),
         ('_insights_counting_churches_', '專題文章', '/insights/counting-churches/'),
         ('_toronto_facts_', '城市重點資料', '/toronto/facts/'), ('_toronto_areas_', '城市分區', '/toronto/areas/')]
os.makedirs(os.path.join(OUT, 'pages', 'img'), exist_ok=True)
rows = []
for key, zh, path in PAGES:
    cells = []
    for tag, lab in (('before', '現行'), ('after', '改動後')):
        for size, w in (('d', 720), ('p', 260)):
            im = Image.open(os.path.join(SHOTS, tag + key + size + '.png')).convert('RGB')
            im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            name = '%s%s%s.webp' % (tag, key, size)
            im.save(os.path.join(OUT, 'pages', 'img', name), 'WEBP', quality=80)
            cells.append('<figure class="%s"><img src="img/%s" width="%d" height="%d" loading="lazy" alt="%s，%s，%s"><figcaption>%s · %s</figcaption></figure>'
                         % (size, name, w, im.height, zh, lab, '桌面 1440' if size == 'd' else '手機 390', lab, '桌面' if size == 'd' else '手機'))
    rows.append('<section><h2>%s <code>%s</code></h2><div class="pair">%s</div></section>' % (zh, html.escape(path), ''.join(cells)))

page = '''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>各頁前後對照</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700&family=Lora&family=Noto+Sans+TC:wght@400;700&display=swap">
<style>
*{box-sizing:border-box}
body{margin:0;background:#F7F6EF;color:#10263F;font:16px/1.65 "DM Sans","Noto Sans TC",system-ui,sans-serif}
header{background:#1D426F;color:#fff;padding:40px max(20px,calc(50% - 600px))}
header h1{font:400 34px/1.25 Lora,"Noto Sans TC",serif;margin:0 0 8px}
header p{margin:0;color:#E4EDF7;max-width:60ch}
main{padding:32px max(20px,calc(50% - 600px)) 64px}
section{border-top:2px solid #10263F;padding:20px 0 36px}
h2{font:700 22px/1.3 "DM Sans","Noto Sans TC",sans-serif;margin:0 0 16px}
code{font:400 14px ui-monospace,Menlo,monospace;color:#455C72;margin-left:8px}
.pair{display:grid;grid-template-columns:minmax(0,720fr) minmax(0,260fr) minmax(0,720fr) minmax(0,260fr);gap:16px;align-items:start}
figure{margin:0}
img{display:block;width:100%;height:auto;border:1px solid #D5DCE3;border-radius:6px;background:#fff}
figcaption{font-size:14px;color:#455C72;margin-top:6px}
ul{padding-left:20px;max-width:70ch}
@media (max-width:900px){.pair{grid-template-columns:minmax(0,720fr) minmax(0,260fr)}}
</style></head><body>
<header><h1>各頁前後對照</h1><p>內容頁的改動：深藍共用頁首、舊的灰紫色文字和線條改為品牌色、圓角統一為 6 px，以及手機上闊表格改為在自己的框內橫向捲動。內文欄闊維持原狀，方便閱讀。圖片為首屏截圖，並非可操作頁面。</p></header>
<main>
<ul><li>共 1,604 個內容頁使用同一份共用樣式表，下列六頁各代表一類範本。</li><li>城市重點資料頁的手機版原本會橫向溢出，內容因而被縮窄；改動後已修正。</li></ul>
''' + '\n'.join(rows) + '\n</main></body></html>\n'
open(os.path.join(OUT, 'pages', 'index.html'), 'w', encoding='utf-8').write(page)
print('home %d bytes, %d previews, %d comparison images' % (len(h), len(cities), len(rows) * 4))
