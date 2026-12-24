# Portuguese page /luanda/pt/: translates the English page atom by atom (Lisbon Portuguese dictionary + Luanda additions in pt_lu.py)
import re,json,sys
sys.path.insert(0,'/tmp/lu/build')
from pt_lisbon import PT as DICT
from pt_lu import PTL
DICT=dict(DICT);DICT.update(PTL)
D=json.load(open('/tmp/lu/out/D.json'));N=len(D['cong']);NC=sum(c['g']=='C' for c in D['cong'])
src=open('/tmp/lu/site/en.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'pt match {c}: {a[:100]}')
    src=src.replace(a,b)
ND=sum(c['ti']=='d' for c in D['cong']);NU=len(D['nta']['features']);NB=len(D['boro'])
F=lambda n:f'{n:,}'.replace(',',' ')
L=dict(loc='pt-PT',ogl='pt_PT',url='https://churchmaps.org/luanda/pt/',
  desc=f"Mapa gratuito de {F(N)} igrejas em Luanda, Angola, em {NU} áreas de 16 municípios, com residentes do Censo 2024, riqueza relativa, crescimento e acesso a pé.",
  descl=f"Mapa gratuito de {F(N)} igrejas cristãs em Luanda, Angola ({NB} municípios, {NU} áreas), para igrejas, denominações, organizações missionárias e investigadores que planeiam onde servir. Igrejas do GCatholic.org, do OpenStreetMap e do Overture Maps: católicas, metodistas, congregacionais, baptistas, adventistas, Assembleia de Deus Pentecostal e outras redes pentecostais e ministérios independentes, com residentes do Censo 2024, riqueza relativa, crescimento, acesso a pé e um índice de lacunas de presença de igrejas. Um directório com fontes e lacunas declaradas: a maioria das igrejas de Luanda não está em nenhuma lista pública.",
  title=f"Mapa das igrejas de Luanda: {F(N)} igrejas por área | Church Maps",h=f"Mapa de {F(N)} igrejas em Luanda, por área",name='Igrejas e dados de Luanda',place='Província de Luanda, Angola',
  ns=f"Um mapa livre e aberto de {F(N)} igrejas com fonte pública em Luanda, capital de Angola. {F(ND)} são igrejas católicas listadas pelo GCatholic.org e {F(N-ND)} vêm só do OpenStreetMap e do Overture Maps: igrejas católicas, metodistas, congregacionais, baptistas, reformadas, adventistas, Assembleia de Deus Pentecostal e outras igrejas pentecostais e ministérios independentes, em {NU} áreas dos {NB} municípios da Província de Luanda. As cores mostram os residentes do Censo 2024, a riqueza relativa, o crescimento, o acesso a pé às igrejas e um índice de lacunas de presença de igrejas. A maioria das igrejas de Luanda não está em nenhuma lista pública, por isso o mapa mostra muito menos igrejas do que as que existem.",
  tr={'Protestant and other':'Protestante e outras','Catholic':'Católica','Orthodox':'Ortodoxa'},
  lg={'English':'Inglês','French':'Francês','Lingala':'Lingala'},
  lb={'Inferred from the church’s name':'Deduzida do nome da igreja','From the OpenStreetMap denomination tag':'Da etiqueta de denominação do OpenStreetMap','From the church’s website address':'Do endereço do sítio web da igreja','Listed by GCatholic.org (Catholic directory)':'Listada pelo GCatholic.org (directório católico)','Not identified':'Não identificada'},
  sens={'Walk limit 10 minutes (800 m)':'Limite a pé de 10 minutos (800 m)','Walk limit 20 minutes (1,600 m)':'Limite a pé de 20 minutos (1600 m)','Without need':'Sem a necessidade','Without residents per church':'Sem residentes por igreja','Without growth':'Sem o crescimento'})
H=src[:src.index('</script>',src.index('application/ld+json'))+9];rest=src[len(H):]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="pt">').replace(enlong,L['descl']).replace(endesc,L['desc'])
H=H.replace('<link rel="canonical" href="https://churchmaps.org/luanda/">',f'<link rel="canonical" href="{L["url"]}">')
H=re.sub(r'<title>[^<]*</title>',f'<title>{L["title"]}</title>',H)
H=re.sub(r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{L["h"]}">',H)
H=H.replace('<meta property="og:url" content="https://churchmaps.org/luanda/">',f'<meta property="og:url" content="{L["url"]}">').replace('<meta property="og:locale" content="en_GB">','<meta property="og:locale" content="pt_PT">')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':L['url'],'url':L['url'],'name':L['h'],'inLanguage':'pt'})
g[2].update({'name':L['name'],'url':L['url'],'description':L['descl'],'inLanguage':'pt'});g[2]['spatialCoverage']['name']=L['place']
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
src=H+rest
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/luanda/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>','<a class="uxcopy langsw" id="langsw" href="/luanda/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep("const OTHER='/luanda/pt/',OTHERL='Versão em português',DL='data/';","const OTHER='/luanda/',OTHERL='English version',DL='../data/';")
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
pre=("const TRX="+json.dumps(L['tr'],ensure_ascii=False)+",LGX="+json.dumps(L['lg'],ensure_ascii=False)+",LBX="+json.dumps(L['lb'],ensure_ascii=False)+",SNX="+json.dumps(L['sens'],ensure_ascii=False)+";"
 "{D.cong.forEach(c=>{c.fm=c.ff;c.dn=c.dnf;c.net=c.netf||c.net;c.t=TRX[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGX[l]||l);c.lb=LBX[c.lb]||c.lb;if(c.n=='Unnamed church')c.n='Igreja sem nome'});"
 "for(const k of ['sens','drop']){const o={};Object.entries(D.gap[k]).forEach(([a,v])=>o[SNX[a]||a]=v);D.gap[k]=o}"
 "const NPT=x=>(x||'').replace(/^Near /,'Perto de ').replace(/^Rest of /,'Resto de ');D.nta.features.forEach(f=>{f.properties.n=NPT(f.properties.n)});D.cong.forEach(c=>{c.nt=NPT(c.nt)})}")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(","const LOC='pt-PT',LANG='pt';"+pre+"const DEN=Object.fromEntries(D.famfr.map(")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,L['ns'])
rep('<h1>Luanda Churches and Data</h1>','<h1>Igrejas e dados de Luanda</h1>')
rep('<a href="/luanda/pt/" hreflang="pt" lang="pt">Versão em português</a>','<a href="/luanda/" hreflang="en" lang="en">English version</a>')
rep("'+(n.k=='r'?'Rest of the municipality':'Hexagon area')+' · '+esc(n.b)+' municipality · Luanda</div>","'+(n.k=='r'?'Resto do município':'Área hexagonal')+' · município de '+esc(n.b)+' · Luanda</div>")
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
out=out.replace('\0FA\0',open('/tmp/lu/build/fa_pt.js').read())
import os;os.makedirs('/home/user/freddylaw17.github.io/luanda/pt',exist_ok=True)
FIXW=[("na freguesia mediana","na zona mediana"),("médias das suas freguesias","médias das suas zonas"),(" freguesias que ficam"," zonas que ficam"),("</b> freguesias no quinto","</b> zonas no quinto"),("Concelhos: ","Municípios: "),("'Areas: '","'Zonas: '"),("Ordem: concelho","Ordem: município"),("Os valores dos concelhos","Os valores dos municípios"),("'Concelho'","'Município'"),('for="fb">Concelho<','for="fb">Município<'),('Limites dos concelhos','Limites dos municípios'),('>Luanda Churches <em>e dados de Lisboa</em>','>Igrejas <em>e dados de Luanda</em>'),('Nomes dos concelhos','Nomes dos municípios')]
for a,b in FIXW:
    assert a in out,a
    out=out.replace(a,b)
open('/tmp/lu/site/pt.html','w').write(out);open('/home/user/freddylaw17.github.io/luanda/pt/index.html','w').write(out)
# atoms still in English (for the dictionary)
left=set()
for seg in (src[bstart:lf[0]],src[lf[1]:]):
    for m in re.finditer(r"[^'\"<>`\0]+",seg):
        t=m.group(0)
        if t not in DICT and re.search(r'\b(the|and|of|with|churches|church|residents|area|areas|Show|Hide|No|per|not|from|on this map)\b',t) and len(t)<400 and not re.search(r'[{};=]|\bfunction\b|=>',t): left.add(t)
json.dump(sorted(left),open('/tmp/lu/left_pt.json','w'),ensure_ascii=False,indent=0);print('left',len(left))
# untranslated English atoms (rough)
body=out[out.index('<body'):];body=body[:body.find('Leaflet 1.9.4')]+body[body.find('</script>',body.find('Leaflet 1.9.4')):] if 'Leaflet 1.9.4' in body else body
EW=re.compile(r'\b(the|and|of|with|churches|church|residents|walk|Show|Hide|figures|area|areas|commune|communes)\b')
seen=set()
for m in re.finditer(r"[^'\"<>`\0]+",body):
    t=m.group(0)
    if len(t)>3 and EW.search(t) and t not in seen and not re.search(r'[{}();=]|function|=>',t): seen.add(t);print('EN?',repr(t[:160]))
print('pt ok',len(out))
