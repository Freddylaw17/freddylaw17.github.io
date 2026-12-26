#!/usr/bin/env python3
"""Give the city map pages the brand look (guide: Marine masthead, Lora + DM Sans, 6 px corners, skip link)
without touching their content, data or scripts. Runs after the city builders, like brand_shell.py.

  python3 tools/map_shell.py           rewrite every map page (idempotent)
  python3 tools/map_shell.py --check   exit 1 if a map page lacks the block or would change

A map page is one with <header class="topbar"> inside <div class="shell" id="shell">.
The yellow-red map colours and the legend wording are not touched (Freddy, 24 Dec 2026)."""
import os,re,sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SKIP_DIRS={'node_modules','build','tools','tests','brand','ukevents','ukchinese','.git','research','previews'}
MARK='<svg class="cm-mark" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 78" fill="currentColor"><path fill-rule="evenodd" d="M0 1L22 11L22 78L0 68ZM25 11L50 0L75 11L75 78L50 68L25 78ZM78 11L100 1L100 68L78 78ZM45 13L55 13L55 27L70 27L70 37L55 37L55 64L45 64L45 37L30 37L30 27L45 27Z"/></svg>'
CSS='<!-- brand:map --><link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,600;9..40,700&family=Lora:wght@400;500&display=swap" onload="this.onload=null;this.rel=\'stylesheet\'"><style id="cm-map">\n:root{--ink:#10263F;--muted:#455C72;--line:#D5DCE3;--bg:#F7F6EF;--accent:#1D426F;--shadow:0 6px 24px rgba(16,38,63,.14);\n--f-display:Lora,Georgia,"Times New Roman",serif;--f-body:"DM Sans",system-ui,-apple-system,"Segoe UI",sans-serif}\n.cm-skip{position:absolute;left:8px;top:-60px;z-index:2000;background:#FFBD58;color:#10263F;padding:10px 14px;border-radius:6px;font-weight:700;text-decoration:none}\n.cm-skip:focus{top:8px}\n.topbar{background:#1D426F;color:#fff;border-bottom:0}\n.topbar .brand{display:grid;grid-template-columns:auto 1fr;column-gap:12px;align-items:center}\n.topbar .cm-home{grid-row:1/3;display:flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;color:#fff;margin-left:-6px}\n.topbar .cm-mark{height:26px;width:auto;display:block}\n.topbar .title{font-weight:500;letter-spacing:-.005em;line-height:1.15;color:#fff}\n.topbar .title em{color:#fff;font-weight:400}\n.topbar .title .pv{background:#FFBD58;color:#10263F}\n.topbar .byline{color:#E4EDF7}\n.topbar .byline a{color:#fff}\n.topbar :focus-visible{outline-color:#FFBD58}\n.topbar .views{background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.28);border-radius:6px}\n.topbar .views button{color:#fff;border-radius:4px}\n.topbar .views button[aria-pressed=true]{background:#F7F6EF;color:#10263F}\n.topbar .uxcopy{background:transparent;color:#fff;border-color:rgba(255,255,255,.7);border-radius:6px}\n.uxtab,.wlegend,.zoomhint,.zoomhint button,.wlegend h3 button,.card .acts a,select,input[type=search],.mapbtns button,.leaflet-bar{border-radius:6px!important}\n.refline{background:#E4EDF7}\n.pf-mini .pf-mt{white-space:normal}\n</style><!-- /brand:map -->'
SKIP={'en':'Skip to the map','fr':'Aller à la carte','es':'Saltar al mapa','pt':'Saltar para o mapa','pt-BR':'Pular para o mapa','ru':'Перейти к карте','nl':'Naar de kaart','de':'Zur Karte springen','sw':'Ruka hadi kwenye ramani','ar':'انتقل إلى الخريطة','ro':'Salt la hartă','ko':'지도로 건너뛰기','pl':'Przejdź do mapy','uk':'Перейти до мапи','da':'Gå til kortet','hu':'Ugrás a térképre','fi':'Siirry karttaan','sv':'Hoppa till kartan','am':'ወደ ካርታው ዝለል','th':'ข้ามไปยังแผนที่','id':'Langsung ke peta','nb':'Hopp til kartet','el':'Μετάβαση στον χάρτη','tr':'Haritaya geç','cs':'Přejít na mapu','it':'Vai alla mappa','he':'דלג למפה','zh-Hant':'跳至地圖'}
OLD_FONTS=re.compile(r'<link rel="preload" as="style" href="https://fonts\.googleapis\.com/css2\?family=Bricolage[^>]*>')
def pages():
    for d,ds,fs in os.walk(ROOT):
        if os.path.abspath(d)==os.path.abspath(ROOT): ds[:]=[x for x in ds if x not in SKIP_DIRS]
        for f in fs:
            if f.endswith('.html'): yield os.path.join(d,f)
def apply(h):
    if '<header class="topbar">' not in h or '<div class="shell" id="shell">' not in h: return None
    lang=(re.search(r'<html[^>]*lang="([^"]+)"',h) or [0,'en'])[1]
    h=re.sub(r'<!-- brand:map -->[\s\S]*?<!-- /brand:map -->','',h)
    h=OLD_FONTS.sub('',h,count=1)
    # retired purple and faces, wherever the page names them (styles, chart bars, image export)
    h=re.sub(r'#3b2a8c','#1D426F',h,flags=re.I).replace('Bricolage Grotesque','Lora').replace('Public Sans','DM Sans')
    if '</head>' in h: h=h.replace('</head>',CSS+'</head>',1)
    else: h=re.sub(r'(<body\b)',lambda m:CSS+m.group(1),h,count=1)  # some pages leave </head> out
    if 'class="cm-skip"' not in h:
        h=h.replace('<div class="shell" id="shell">','<a class="cm-skip" href="#map">'+SKIP.get(lang,SKIP.get(lang.split('-')[0],SKIP['en']))+'</a><div class="shell" id="shell">',1)
    if 'class="cm-home"' not in h:
        h=h.replace('<div class="brand"><h1','<div class="brand"><a class="cm-home" href="/" aria-label="ChurchMaps home">'+MARK+'</a><h1',1)
    return h
def main():
    check='--check' in sys.argv; n=bad=0
    for p in sorted(pages()):
        h=open(p,encoding='utf-8').read(); new=apply(h)
        if new is None: continue
        n+=1
        ok='class="cm-home"' in new and 'class="cm-skip"' in new and 'id="cm-map"' in new
        if not ok or (check and new!=h):
            bad+=1; print(('incomplete: ' if not ok else 'would change: ')+os.path.relpath(p,ROOT))
        if not check and new!=h: open(p,'w',encoding='utf-8').write(new)
    print(f'map_shell: {n} map pages'+(f', {bad} need attention' if bad else ', all carry the brand look' if check else ' written'))
    sys.exit(1 if bad else 0)
if __name__=='__main__': main()
