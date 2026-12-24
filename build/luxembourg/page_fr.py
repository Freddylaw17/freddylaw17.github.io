# French page /luxembourg/fr/: translates the English page atom by atom (Brussels French dictionary + Luxembourg additions)
import re,json,sys
sys.path.insert(0,'/mnt/project-files/brussels-church-map/build');sys.path.insert(0,'/tmp/lx/build')
from fr_dict import FR as DICT
from fr_lux import FRL
DICT=dict(DICT);DICT.update(FRL)
D=json.load(open('/tmp/lx/out/D.json'));N=len(D['cong']);NC=sum(c['g']=='C' for c in D['cong'])
src=open('/tmp/lx/site/en.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'fr match {c}: {a[:100]}')
    src=src.replace(a,b)
L=dict(loc='fr-LU',ogl='fr_LU',url='https://churchmaps.org/luxembourg/fr/',
  desc=f"Carte gratuite de {N} églises au Luxembourg, pour les églises, paroisses, groupes missionnaires et chercheurs qui se demandent où servir. Églises avec une source publique (le Conseil d’Églises chrétiennes, des répertoires d’Églises, Wikidata et OpenStreetMap) dans les 100 communes et les 24 quartiers de la capitale, avec habitants, besoin, croissance, accès à pied et un indice d’écart de présence d’églises. Un répertoire sourcé aux lacunes déclarées.",
  title=f"Carte des églises du Luxembourg : {N} églises par commune | Church Maps",h=f"Carte de {N} églises au Luxembourg, par commune et quartier",name='Églises et données du Luxembourg',place='Grand-Duché de Luxembourg',
  ns=f"Une carte libre et ouverte de {N} églises avec une source publique au Grand-Duché de Luxembourg : {NC} églises catholiques, chacune avec sa paroisse, et {N-NC} églises protestantes, anglicane, orthodoxes, évangéliques, pentecôtistes, adventistes et néo-apostoliques, dans les 100 communes et les 24 quartiers de la Ville de Luxembourg. Les couleurs montrent les habitants, le besoin, la croissance, l’accès à pied aux églises et un indice d’écart de présence d’églises.",
  tr={'Protestant and other':'Protestante et autres','Catholic':'Catholique','Orthodox':'Orthodoxe'},
  lg={'French':'français','English':'anglais','Portuguese':'portugais','German':'allemand','Luxembourgish':'luxembourgeois','Greek':'grec','Italian':'italien','Arabic':'arabe','Danish':'danois','Romanian':'roumain','Russian':'russe','Serbian':'serbe','Spanish':'espagnol'},
  lb={'Inferred from the church’s name':'Déduit du nom de l’église','Service languages from the church’s list entry, plus any language the name shows':'Langues des cultes indiquées dans la liste, plus toute langue citée dans le nom'},
  sens={'Walk limit 10 minutes (800 m)':'Limite de marche 10 minutes (800 m)','Walk limit 20 minutes (1,600 m)':'Limite de marche 20 minutes (1 600 m)','Without need':'Sans le besoin','Without residents per church':'Sans les habitants par église','Without growth':'Sans la croissance'})
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="fr">').replace(endesc,L['desc'])
H=H.replace('<link rel="canonical" href="https://churchmaps.org/luxembourg/">',f'<link rel="canonical" href="{L["url"]}">')
H=re.sub(r'<title>[^<]*</title>',f'<title>{L["title"]}</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{L["h"]}">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/luxembourg/">',f'<meta property="og:url" content="{L["url"]}">').replace('<meta property="og:locale" content="en_GB"><meta property="og:locale:alternate" content="fr_LU">','<meta property="og:locale" content="fr_LU"><meta property="og:locale:alternate" content="en_GB">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':L['url'],'url':L['url'],'name':L['h'],'inLanguage':'fr'})
g[2].update({'name':L['name'],'description':L['desc'],'inLanguage':'fr'});g[2]['spatialCoverage']['name']=L['place']
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/luxembourg/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>','<a class="uxcopy langsw" id="langsw" href="/luxembourg/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep("const OTHER='/luxembourg/fr/',OTHERL='Version française',DL='data/';","const OTHER='/luxembourg/',OTHERL='English version',DL='../data/';")
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
pre=("const TRX="+json.dumps(L['tr'],ensure_ascii=False)+",LGX="+json.dumps(L['lg'],ensure_ascii=False)+",LBX="+json.dumps(L['lb'],ensure_ascii=False)+",SNX="+json.dumps(L['sens'],ensure_ascii=False)+";"
 "{D.cong.forEach(c=>{c.fm=c.ff;c.dn=c.dnf;c.net=c.netf||c.net;c.t=TRX[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGX[l]||l);c.lb=LBX[c.lb]||c.lb});"
 "for(const k of ['sens','drop']){const o={};Object.entries(D.gap[k]).forEach(([a,v])=>o[SNX[a]||a]=v);D.gap[k]=o}}")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(","const LOC='fr-LU',LANG='fr';"+pre+"const DEN=Object.fromEntries(D.famfr.map(")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,L['ns'])
rep('<h1>Luxembourg Churches and Data</h1>','<h1>Églises et données du Luxembourg</h1>')
rep('<a href="/luxembourg/fr/" hreflang="fr" lang="fr">Version française</a>','<a href="/luxembourg/" hreflang="en" lang="en">English version</a>')
rep("<div class=\"tag\">'+(n.q?'Quartier · City of Luxembourg · canton '+esc(n.b):'Commune · canton '+esc(n.b))+'</div>","<div class=\"tag\">'+(n.q?'Quartier · Ville de Luxembourg · canton de '+esc(n.b):'Commune · canton de '+esc(n.b))+'</div>")
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
skip={'data/','English version','English version (same view)','English'}
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in DICT and t not in skip: return DICT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',open('/tmp/lx/build/fa_fr.js').read())
open('/tmp/lx/site/fr.html','w').write(out)
# untranslated English atoms (rough)
body=out[out.index('<body'):];body=body[:body.find('Leaflet 1.9.4')]+body[body.find('</script>',body.find('Leaflet 1.9.4')):] if 'Leaflet 1.9.4' in body else body
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|walk|Show|Hide|figures|area|areas|commune|communes)\b')
seen=set()
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>3 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>',t): seen.add(t);print('EN?',repr(t[:160]))
print('fr ok',len(out))
