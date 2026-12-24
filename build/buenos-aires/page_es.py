import re,json,sys
sys.path.insert(0,'/tmp/ba/build')
from es_ba import ES
src=open('/tmp/ba/site/en.html').read()
DD=json.load(open('/tmp/ba/out/D.json'));NN=len(DD['cong']);ND=sum(c['ti']=='d' for c in DD['cong']);NO=NN-ND;NU=len(DD['nta']['features']);NB=len(DD['boro'])
E=lambda n:f'{n:,}'.replace(',','.')
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:80]); src=src.replace(a,b)
DESC=f"Mapa gratuito de {E(NN)} iglesias del Gran Buenos Aires por fracción censal, con residentes del Censo 2022, privación de los hogares, crecimiento y acceso a pie."
DESCL=f"Mapa gratuito de {E(NN)} iglesias cristianas del Gran Buenos Aires (la Ciudad de Buenos Aires y 24 partidos, {E(NU)} fracciones censales) para iglesias, parroquias, entidades misioneras e investigadores que planifican dónde servir. Parroquias católicas de GCatholic.org y del registro nacional, iglesias evangélicas, protestantes y ortodoxas de OpenStreetMap y Overture Maps, con residentes del Censo 2022, privación de los hogares, crecimiento, acceso a pie y un Índice de Brecha de Presencia de Iglesias. Un directorio con fuentes y lagunas declaradas."
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC)
H=H.replace('<html lang="en">','<html lang="es">')
H=H.replace('<link rel="canonical" href="https://churchmaps.org/buenos-aires/">','<link rel="canonical" href="https://churchmaps.org/buenos-aires/es/">')
H=H.replace(f'<title>Buenos Aires church map: {NN:,} churches by census tract | Church Maps</title>',f'<title>Mapa de iglesias de Buenos Aires: {NN:,} iglesias por fracción censal | Church Maps</title>'.replace(',','.',1))
H=H.replace(f'content="Map of {NN:,} churches in Greater Buenos Aires, by census tract"',f'content="Mapa de {NN:,} iglesias del Gran Buenos Aires, por fracción censal"'.replace(',','.',1))
H=H.replace('<meta property="og:url" content="https://churchmaps.org/buenos-aires/">','<meta property="og:url" content="https://churchmaps.org/buenos-aires/es/">').replace('content="en_GB"','content="es_AR"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':'https://churchmaps.org/buenos-aires/es/','url':'https://churchmaps.org/buenos-aires/es/','name':f'Mapa de {NN:,} iglesias del Gran Buenos Aires, por fracción censal'.replace(',','.',1),'inLanguage':'es'})
g[2].update({'name':'Iglesias y datos de Buenos Aires','url':'https://churchmaps.org/buenos-aires/es/','description':DESCL,'inLanguage':'es'});g[2]['spatialCoverage']['name']='Gran Buenos Aires (Ciudad Autónoma de Buenos Aires y 24 partidos), Argentina'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/ba/build/fa_es.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/buenos-aires/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/buenos-aires/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/buenos-aires/es/',OTHERL='Versión en español'","const OTHER='/buenos-aires/',OTHERL='English version'")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='es-AR',LANG='es';const TRES={'Protestant and other':'Protestante y otras','Catholic':'Católica','Orthodox':'Ortodoxa'},LGES={'Bolivian community':'Comunidad boliviana','Paraguayan community':'Comunidad paraguaya','Peruvian community':'Comunidad peruana','Portuguese (Brazilian)':'Portugués (Brasil)',Nordic:'Nórdico',Danish:'Danés',Serbian:'Serbio',English:'Inglés',Korean:'Coreano',Portuguese:'Portugués',Chinese:'Chino',Romanian:'Rumano',Romani:'Gitano',Filipino:'Filipino',German:'Alemán',Russian:'Ruso',Greek:'Griego',French:'Francés',Ukrainian:'Ucraniano',Bulgarian:'Búlgaro',Georgian:'Georgiano',Italian:'Italiano',Polish:'Polaco',Arabic:'Árabe',Japanese:'Japonés',Swedish:'Sueco',Norwegian:'Noruego',Finnish:'Finés',Dutch:'Neerlandés',Coptic:'Copto',Armenian:'Armenio',Ethiopian:'Etíope',Eritrean:'Eritreo',Persian:'Persa',Latin:'Latín'},LBES={'Inferred from the church’s name':'Deducido del nombre de la iglesia'},FDES={'FEREDE (Federation of Evangelical Religious Entities of Spain)':'FEREDE (Federación de Entidades Religiosas Evangélicas de España)'};D.cong.forEach(c=>{c.fm=c.ff;c.t=TRES[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGES[l]||l);c.lb=LBES[c.lb]||c.lb;c.fed=FDES[c.fed]||c.fed});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,(f'Un mapa libre y abierto de {E(NN)} iglesias con una fuente pública en el Gran Buenos Aires, Argentina: la Ciudad de Buenos Aires y los 24 partidos que la rodean. {E(ND)} son parroquias, catedrales y santuarios católicos de las listas de GCatholic.org o del registro nacional de parroquias católicas, y {E(NO)} son iglesias evangélicas, protestantes, ortodoxas y otras de OpenStreetMap y Overture Maps, en {E(NU)} fracciones censales de {NB} partidos y comunas. Los colores muestran residentes (Censo 2022), privación de los hogares, crecimiento desde 2010, acceso a pie a las iglesias y un Índice de Brecha de Presencia de Iglesias.'))
rep('<a href="/buenos-aires/es/" hreflang="es" lang="es">Versión en español</a>','<a href="/buenos-aires/" hreflang="en" lang="en">English version</a>')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in ES: used.add(t);return ES[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA).replace('<h1>Buenos Aires Churches and Data</h1>','<h1>Iglesias y datos de Buenos Aires</h1>')
open('/tmp/ba/site/es.html','w').write(out)
print('unused BA',[k for k in ES if k not in used and k not in __import__('es_dict_madrid').ES])
