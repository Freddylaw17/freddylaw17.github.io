# French page /kinshasa/fr/: translates the English page atom by atom (Brussels French dictionary + Luxembourg additions)
import re,json,sys
sys.path.insert(0,'/mnt/project-files/brussels-church-map/build');sys.path.insert(0,'/tmp/ks/build');sys.path.insert(0,'/mnt/project-files/luxembourg-church-map/build')
from fr_dict import FR as DICT
from fr_lux import FRL
from fr_kin import FRK
DICT=dict(DICT);DICT.update(FRL);DICT.update(FRK)
D=json.load(open('/tmp/ks/out/D.json'));N=len(D['cong']);NC=sum(c['g']=='C' for c in D['cong'])
src=open('/tmp/ks/site/en.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'fr match {c}: {a[:100]}')
    src=src.replace(a,b)
ND=sum(c['ti']=='d' for c in D['cong']);NU=len(D['nta']['features']);NB=len(D['boro'])
F=lambda n:f'{n:,}'.replace(',',' ')
L=dict(loc='fr-FR',ogl='fr_FR',url='https://churchmaps.org/kinshasa/fr/',
  desc=f"Carte gratuite de {F(N)} églises à Kinshasa, par aire de santé, avec habitants estimés, richesse relative, croissance et accès à pied aux églises.",
  descl=f"Carte gratuite de {F(N)} églises chrétiennes à Kinshasa, RD Congo ({NB} zones de santé, {NU} aires de santé), pour les églises, dénominations, groupes missionnaires et chercheurs qui se demandent où servir. Églises du relevé de terrain GRID3 des centres religieux (2022), d’OpenStreetMap et d’Overture Maps : catholiques, communautés protestantes de l’Église du Christ au Congo, églises pentecôtistes et de réveil, néo-apostoliques et autres, avec habitants estimés, richesse relative, croissance, accès à pied et un indice d’écart de présence d’églises. Un répertoire sourcé aux lacunes déclarées.",
  title=f"Carte des églises de Kinshasa : {F(N)} églises par aire de santé | Church Maps",h=f"Carte de {F(N)} églises à Kinshasa, par aire de santé",name='Églises et données de Kinshasa',place='Kinshasa, République démocratique du Congo',
  ns=f"Une carte libre et ouverte de {F(N)} églises avec une source publique à Kinshasa, capitale de la République démocratique du Congo. {F(ND)} ont été relevées sur le terrain par GRID3 en 2022 et {F(N-ND)} viennent seulement d’OpenStreetMap et d’Overture Maps : églises catholiques, communautés protestantes de l’Église du Christ au Congo, églises pentecôtistes et de réveil, néo-apostoliques, adventistes, orthodoxes et autres, dans {NU} aires de santé de {NB} zones de santé. Les couleurs montrent les habitants estimés, la richesse relative, la croissance, l’accès à pied aux églises et un indice d’écart de présence d’églises.",
  tr={'Protestant and other':'Protestante et autres','Catholic':'Catholique','Orthodox':'Orthodoxe'},
  lg={'English':'anglais','Lingala':'lingala','Korean':'coréen','Chinese':'chinois'},
  lb={'Inferred from the church’s name':'Déduit du nom de l’église','From the OpenStreetMap denomination tag':'D’après l’étiquette de dénomination OpenStreetMap','From the church’s website address':'D’après l’adresse du site web de l’église','Not identified':'Non identifiée'},
  sens={'Walk limit 10 minutes (800 m)':'Limite de marche 10 minutes (800 m)','Walk limit 20 minutes (1,600 m)':'Limite de marche 20 minutes (1 600 m)','Without need':'Sans le besoin','Without residents per church':'Sans les habitants par église','Without growth':'Sans la croissance'})
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="fr">').replace(enlong,L['descl']).replace(endesc,L['desc'])
H=H.replace('<link rel="canonical" href="https://churchmaps.org/kinshasa/">',f'<link rel="canonical" href="{L["url"]}">')
H=re.sub(r'<title>[^<]*</title>',f'<title>{L["title"]}</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{L["h"]}">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/kinshasa/">',f'<meta property="og:url" content="{L["url"]}">').replace('<meta property="og:locale" content="en_GB">','<meta property="og:locale" content="fr_FR">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':L['url'],'url':L['url'],'name':L['h'],'inLanguage':'fr'})
g[2].update({'name':L['name'],'url':L['url'],'description':L['descl'],'inLanguage':'fr'});g[2]['spatialCoverage']['name']=L['place']
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/kinshasa/fr/" hreflang="fr" lang="fr" title="Version française (same view)">Français</a>','<a class="uxcopy langsw" id="langsw" href="/kinshasa/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep("const OTHER='/kinshasa/fr/',OTHERL='Version française',DL='data/';","const OTHER='/kinshasa/',OTHERL='English version',DL='../data/';")
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
pre=("const TRX="+json.dumps(L['tr'],ensure_ascii=False)+",LGX="+json.dumps(L['lg'],ensure_ascii=False)+",LBX="+json.dumps(L['lb'],ensure_ascii=False)+",SNX="+json.dumps(L['sens'],ensure_ascii=False)+";"
 "{D.cong.forEach(c=>{c.fm=c.ff;c.dn=c.dnf;c.net=c.netf||c.net;c.t=TRX[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGX[l]||l);c.lb=LBX[c.lb]||c.lb;if(c.n=='Unnamed church')c.n='Église sans nom'});"
 "for(const k of ['sens','drop']){const o={};Object.entries(D.gap[k]).forEach(([a,v])=>o[SNX[a]||a]=v);D.gap[k]=o}}")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(","const LOC='fr-FR',LANG='fr';"+pre+"const DEN=Object.fromEntries(D.famfr.map(")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,L['ns'])
rep('<h1>Kinshasa Churches and Data</h1>','<h1>Églises et données de Kinshasa</h1>')
rep('<a href="/kinshasa/fr/" hreflang="fr" lang="fr">Version française</a>','<a href="/kinshasa/" hreflang="en" lang="en">English version</a>')
rep("Health area · '+esc(n.b)+' health zone · Kinshasa</div>","Aire de santé · zone de santé '+esc(n.b)+' · Kinshasa</div>")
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
out=out.replace('\0FA\0',open('/tmp/ks/build/fa_fr.js').read())
import os;os.makedirs('/root/site/kinshasa/fr',exist_ok=True)
open('/tmp/ks/site/fr.html','w').write(out);open('/root/site/kinshasa/fr/index.html','w').write(out)
# atoms still in English (for the dictionary)
left=set()
for seg in (src[bstart:lf[0]],src[lf[1]:]):
    for m in re.finditer(r"[^'\"<>`\0]+",seg):
        t=m.group(0)
        if t not in DICT and re.search(r'\b(the|and|of|with|churches|church|residents|area|areas|Show|Hide|No|per|not|from|on this map)\b',t) and len(t)<400 and not re.search(r'[{};=]|\bfunction\b|=>',t): left.add(t)
json.dump(sorted(left),open('/tmp/ks/left_fr.json','w'),ensure_ascii=False,indent=0);print('left',len(left))
# untranslated English atoms (rough)
body=out[out.index('<body'):];body=body[:body.find('Leaflet 1.9.4')]+body[body.find('</script>',body.find('Leaflet 1.9.4')):] if 'Leaflet 1.9.4' in body else body
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|walk|Show|Hide|figures|area|areas|commune|communes)\b')
seen=set()
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>3 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>',t): seen.add(t);print('EN?',repr(t[:160]))
print('fr ok',len(out))
