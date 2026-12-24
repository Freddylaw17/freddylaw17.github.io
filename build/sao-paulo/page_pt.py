# Build sao-paulo/pt/index.html from the English page: head and findings/method written in Portuguese,
# every other text piece translated whole from pt_dict.PT. Prints leftover English pieces.
import re,json,sys
sys.path.insert(0,'/tmp/sp/build')
from pt_dict import PT
SITE=sys.argv[1] if len(sys.argv)>1 else '/home/user/freddylaw17.github.io'
src=open(SITE+'/sao-paulo/index.html').read()
D=json.load(open('/tmp/sp/work/D.json'));cc=D['cc'];N=len(cc);NC=sum(r[11]=='c' for r in cc);NO=sum(r[11]=='o' for r in cc);NV=sum(r[11]=='v' for r in cc)
f=lambda x:f'{x:,}'.replace(',','.')
def rep(a,b,n=1):
    global src
    c=src.count(a)
    if c!=n: sys.exit(f'match {c} (want {n}): {a[:140]}')
    src=src.replace(a,b)
U='https://churchmaps.org/sao-paulo/pt/'
DESC=f"Mapa gratuito de {f(N)} igrejas em São Paulo, por distrito, com o cadastro de endereços do Censo 2022 e mapas abertos, renda, crescimento e acesso a pé."
H=f'Mapa de {f(N)} igrejas em São Paulo, por distrito'
LDD=f"Mapa gratuito de {f(N)} igrejas cristãs (católicas, ortodoxas, protestantes, evangélicas e pentecostais) na cidade de São Paulo, para igrejas, paróquias, agências missionárias e pesquisadores que planejam onde servir. {f(NC)} estão registradas como estabelecimentos religiosos no cadastro de endereços do Censo 2022 do IBGE (CNEFE), {NO} vêm do OpenStreetMap e {f(NV)} do Overture Maps, nos 96 distritos, com moradores, renda, moradores em favelas, crescimento, acesso a pé e um Índice de Lacuna de Presença de Igrejas. Um cadastro com fontes e lacunas declaradas."
end=src.index('</script>',src.index('application/ld+json'))+9
Hd=src[:end];endesc=re.search(r'<meta name="description" content="([^"]+)">',Hd).group(1)
Hd=Hd.replace('<html lang="en">','<html lang="pt-BR">').replace(endesc,DESC)
Hd=Hd.replace('<link rel="canonical" href="https://churchmaps.org/sao-paulo/">',f'<link rel="canonical" href="{U}">')
Hd=re.sub(r'<title>[^<]*</title>',f'<title>Mapa das igrejas de São Paulo: {f(N)} igrejas por distrito | Church Maps</title>',Hd)
Hd=Hd.replace(f'content="Map of {N:,} churches in São Paulo, by district"',f'content="{H}"')
Hd=Hd.replace('<meta property="og:url" content="https://churchmaps.org/sao-paulo/">',f'<meta property="og:url" content="{U}">').replace('content="en_GB"','content="pt_BR"')
ld=json.loads(Hd[Hd.index('{"@context"'):Hd.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':U,'url':U,'name':H,'inLanguage':'pt-BR'})
g[2].update({'name':'Igrejas e dados de São Paulo','url':U,'description':LDD,'inLanguage':'pt-BR'});g[2]['spatialCoverage']['name']='Município de São Paulo, Brasil'
Hd=Hd[:Hd.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in Hd and 'Map of' not in Hd
src=Hd+src[end:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/sp/build/fa_pt.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/sao-paulo/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>','<a class="uxcopy langsw" id="langsw" href="/sao-paulo/" hreflang="en" lang="en" title="English version (mesma visualização)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/sao-paulo/pt/',OTHERL='Versão em português',DL='data/';","const OTHER='/sao-paulo/',OTHERL='English version',DL='../data/';")
rep("const LOC='en-GB',LANG='en',LANGN={};const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='pt-BR',LANG='pt',LANGN={Korean:'Coreano',Japanese:'Japonês',Chinese:'Chinês',Spanish:'Espanhol',Armenian:'Armênio',Arabic:'Árabe',German:'Alemão',Italian:'Italiano',Hungarian:'Húngaro',Ukrainian:'Ucraniano',Russian:'Russo',Greek:'Grego',Lithuanian:'Lituano',Latvian:'Letão',Polish:'Polonês',Haitian:'Haitiano',African:'Africano',English:'Inglês',Coptic:'Copta',Indigenous:'Indígena'};const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("const NT=D.nta.features.map(f=>f.properties);","const NT=D.nta.features.map(f=>f.properties);{const RG={Centre:'Centro',North:'Norte',South:'Sul',East:'Leste',West:'Oeste'};NT.forEach(n=>{n.r=RG[n.r]||n.r})}")
rep("const fmt=(k,v)=>v==null?(k=='ppc'?","const fmt=(k,v)=>v==null?(k=='ppc'?")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f'Um mapa gratuito e aberto de {f(N)} igrejas cristãs na cidade de São Paulo. {f(NC)} estão registradas como estabelecimentos religiosos no cadastro de endereços do Censo 2022 do IBGE (CNEFE), {NO} vêm do OpenStreetMap e {f(NV)} do Overture Maps, nos 96 distritos e 32 subprefeituras. As cores das áreas mostram moradores, renda, moradores em favelas, crescimento desde 2010, acesso a pé às igrejas e um Índice de Lacuna de Presença de Igrejas.')
rep('<a href="/sao-paulo/pt/" hreflang="pt" lang="pt">','<a href="/sao-paulo/" hreflang="en" lang="en">')
# CSV export and image keep English column names; the page says so in Method.
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def fn(m):
        t=m.group(0)
        if t in PT: used.add(t);return PT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",fn,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA)
# leftovers: text pieces with two or more common English words
EN=re.compile(r'\b(the|and|of|with|churches|church|residents|shown|show|area|areas|district|districts|walk|not|no|for|from|on|in|to|by|or)\b')
lb=lf[1]-len(src)+len(out)
seen=set()
for seg in [out[out.index('<body'):out.index('Leaflet 1.9.4')]]+[out[out.index('</script>',out.index('Leaflet 1.9.4')):]]:
    for m in re.finditer(r"[^'\"<>`\0]+",seg):
        t=m.group(0)
        if len(EN.findall(t))>=2 and not re.search(r'[{}=;]|=>|\$\(|function',t) and t not in seen:
            seen.add(t);print('LEFT',repr(t[:150]))
import os
os.makedirs(SITE+'/sao-paulo/pt',exist_ok=True)
open(SITE+'/sao-paulo/pt/index.html','w').write(out)
print('unused',[k for k in PT if k not in used])
print('ok',len(out))
