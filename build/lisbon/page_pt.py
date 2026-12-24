import re,json,sys
sys.path.insert(0,'/tmp/lx/build')
from pt_dict import PT
SITE='/home/user/freddylaw17.github.io'
src=open(SITE+'/lisbon/index.html').read()
DD=json.load(open('/tmp/lx/out/D.json'));NN=len(DD['cong']);ND=sum(c['ti']=='d' for c in DD['cong']);NO=NN-ND
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:100]); src=src.replace(a,b)
U='https://churchmaps.org/lisbon/'
DESC=f"Mapa gratuito de {NN} igrejas na Área Metropolitana de Lisboa, por freguesia, com escolaridade, construção nova e acesso a pé (Censos 2021)."
DESCL=f"Mapa gratuito de {NN} igrejas cristãs na Área Metropolitana de Lisboa (18 concelhos, 118 freguesias) para igrejas, paróquias, organizações missionárias e investigadores que planeiam onde servir. Igrejas paroquiais católicas do GCatholic.org, igrejas protestantes, ortodoxas e outras do OpenStreetMap e do Overture Maps, com residentes, escolaridade, construção nova, acesso a pé e um Índice de Lacuna de Presença de Igrejas. Um diretório com fontes e lacunas declaradas."
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC).replace('<html lang="en">','<html lang="pt">')
H=H.replace(f'<link rel="canonical" href="{U}">',f'<link rel="canonical" href="{U}pt/">')
H=H.replace(f'<title>Lisbon church map: {NN} churches by parish | Church Maps</title>',f'<title>Mapa das igrejas de Lisboa: {NN} igrejas por freguesia | Church Maps</title>')
H=H.replace(f'content="Map of {NN} churches in Lisbon and its metropolitan area, by parish"',f'content="Mapa de {NN} igrejas em Lisboa e na área metropolitana, por freguesia"')
H=H.replace(f'<meta property="og:url" content="{U}">',f'<meta property="og:url" content="{U}pt/">').replace('content="en_GB"','content="pt_PT"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':U+'pt/','url':U+'pt/','name':f'Mapa de {NN} igrejas em Lisboa e na área metropolitana, por freguesia','inLanguage':'pt'})
g[2].update({'name':'Igrejas e dados de Lisboa','url':U+'pt/','description':DESCL,'inLanguage':'pt'});g[2]['spatialCoverage']['name']='Área Metropolitana de Lisboa, Portugal'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/lx/build/fa_pt.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/lisbon/pt/" hreflang="pt" lang="pt" title="Versão em português (same view)">Português</a>','<a class="uxcopy langsw" id="langsw" href="/lisbon/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/lisbon/pt/',OTHERL='Versão em português'","const OTHER='/lisbon/',OTHERL='English version'")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='pt-PT',LANG='pt';const TRPT={'Protestant and other':'Protestante e outras','Catholic':'Católica','Orthodox':'Ortodoxa'},LGPT={English:'Inglês',Korean:'Coreano','Portuguese (Brazilian)':'Português (Brasil)','Portuguese (Angolan)':'Português (Angola)',Chinese:'Chinês',Romanian:'Romeno','Romani (Cigano)':'Cigana',Nepali:'Nepalês',German:'Alemão',Russian:'Russo',Ukrainian:'Ucraniano',Bulgarian:'Búlgaro',Georgian:'Georgiano',Spanish:'Espanhol'},LBPT={'Inferred from the church’s name':'Deduzido do nome da igreja'},MUN=x=>x=='Lisbon'?'Lisboa':x;D.cong.forEach(c=>{c.fm=c.ff;c.t=TRPT[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGPT[l]||l);c.lb=LBPT[c.lb]||c.lb;c.b=MUN(c.b);c.cm=MUN(c.cm)});D.nta.features.forEach(f=>{f.properties.b=MUN(f.properties.b);f.properties.cm=MUN(f.properties.cm)});D.boro.forEach(f=>{f.properties.n=MUN(f.properties.n)});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f'Um mapa livre e aberto de {NN} igrejas com fonte pública na Área Metropolitana de Lisboa. {ND} são igrejas paroquiais, catedrais e santuários católicos listados para o Patriarcado de Lisboa e a Diocese de Setúbal, e {NO} são igrejas protestantes, ortodoxas e outras católicas do OpenStreetMap e do Overture Maps, em 118 freguesias de 18 concelhos. As cores mostram residentes, escolaridade, construção nova, acesso a pé às igrejas e um Índice de Lacuna de Presença de Igrejas.')
rep('<a href="/lisbon/pt/" hreflang="pt" lang="pt">Versão em português</a>','<a href="/lisbon/" hreflang="en" lang="en">English version</a>')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in PT: used.add(t);return PT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[1]-len(src[lf[0]:lf[1]]):lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA).replace('<h1>Lisbon Churches and Data</h1>','<h1>Igrejas e dados de Lisboa</h1>')
open('/tmp/lx/site/pt.html','w').write(out)
print('unused',[k for k in PT if k not in used])
