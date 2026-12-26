#!/usr/bin/env python3
"""One-off: in every language, "residents without a church within a walk" becomes "... without a church OF THIS MAP ...",
using the phrase each language already has in the prayer sheet. Disclaimers such as 'not collected, not "no church"' are left alone:
a rule only fires when the walking distance follows. Prints a count per rule."""
import re,subprocess,collections,sys
W=r'(?:[\s\u00a0]|&nbsp;)'
R=[
 ('cs',r'([Bb]ez kostela)'+W+r'(do'+W+r'15)',r'\1 z této mapy \2'),
 ('da',r'uden en kirke'+W+r'(inden for'+W+r'15)',r'uden en kirke fra dette kort \1'),
 ('de',r'ohne Kirche'+W+r'(in'+W+r'15'+W+r'Gehminuten)',r'ohne Kirche dieser Karte \1'),
 ('el',r'([Χχ]ωρίς εκκλησία)'+W+r'(σε'+W+r'15)',r'\1 αυτού του χάρτη \2'),
 ('es',r'([Ss])in iglesia'+W+r'(a'+W+r'15'+W+r'minutos|a esa distancia)',r'\1in ninguna iglesia de este mapa \2'),
 ('fi',r'ei ole kirkkoa'+W+r'(15)',r'ei ole tämän kartan kirkkoa \1'),
 ('fr',r'([Ss]ans église)'+W+r'(à'+W+r'15'+W+r'minutes)',r'\1 de cette carte \2'),
 ('hu',r'nincs templom'+W+r'(15'+W+r'perces)',r'nincs a térképen szereplő temploma \1'),
 ('hu',r'(15'+W+r'perces sétán belül) nincs templom\b',r'\1 nincs a térképen szereplő templom'),
 ('id',r'([Tt]anpa gereja)'+W+r'(dalam'+W+r'15'+W+r'menit|dalam jarak itu|terjangkau)',r'\1 di peta ini \2'),
 ('it',r'senza una chiesa'+W+r'(entro'+W+r'15)',r'senza alcuna chiesa di questa mappa \1'),
 ('nb',r'uten kirke'+W+r'(innen'+W+r'15)',r'uten en kirke fra dette kartet \1'),
 ('nl',r'zonder kerk'+W+r'(binnen'+W+r'15)',r'zonder kerk van deze kaart \1'),
 ('pl',r'([Bb]ez kościoła)'+W+r'(w zasięgu'+W+r'15)',r'\1 z tej mapy \2'),
 ('pt',r'([Ss])em igreja'+W+r'(a'+W+r'15'+W+r'minutos)',r'\1em nenhuma igreja deste mapa \2'),
 ('ro',r'([Ff])ără biserică'+W+r'(la'+W+r'15)',r'\1ără nicio biserică de pe această hartă \2'),
 ('ru',r'([Бб]ез (?:церкви|храма))'+W+r'(в'+W+r'15'+W+r'минутах)',r'\1 с этой карты \2'),
 ('uk',r'([Бб]ез церкви)'+W+r'(в межах'+W+r'15)',r'\1 з цієї мапи \2'),
 ('sv',r'utan kyrka'+W+r'(inom'+W+r'15)',r'utan en kyrka från den här kartan \1'),
 ('sw',r'(wasio na kanisa)'+W+r'(ndani ya mwendo)',r'\1 la ramani hii \2'),
 ('hu',r'Nincs templom'+W+r'(15'+W+r'perces)',r'Nincs a térképen szereplő templom \1'),
 ('zh',r'(步行約?'+W+r'?15'+W+r'?分鐘內沒有)(教會)',r'\1本地圖所載\2'),
 ('ko',r'(15분 안에) (교회가 없는)',r'\1 이 지도의 \2'),
]
R=[(l,re.compile(a),b) for l,a,b in R]
files=subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split('\n')
files=[f for f in files if f.endswith(('.html','.py','.js','.json','.txt')) and not f.startswith(('tools/design_preview/','ukevents/','ukchinese/','tests/','research/')) and f!='tools/wording_langs.py']
cnt=collections.Counter(); changed=collections.defaultdict(set); dry='--dry' in sys.argv
for f in files:
    try: t=open(f,encoding='utf-8').read()
    except Exception: continue
    o=t
    for l,rx,rep in R:
        t,n=rx.subn(rep,t)
        if n: cnt[l]+=n; changed[l].add(f)
    if t!=o and not dry: open(f,'w',encoding='utf-8').write(t)
for l in dict.fromkeys(l for l,_,_ in R): print(f'{l}: {cnt[l]} replacements in {len(changed[l])} files ({sum(1 for f in changed[l] if f.endswith(".html"))} pages)')
