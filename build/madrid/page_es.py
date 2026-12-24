import re,json,sys
sys.path.insert(0,'/tmp/mad/build2')
from es_dict import ES
src=open('/tmp/mad/site/en.html').read()
DD=json.load(open('/tmp/mad/out/D.json'));NN=len(DD['cong']);NR=sum(1 for c in DD['cong'] if 'Register' in c['dn']);NA=sum(1 for c in DD['cong'] if 'Archdiocese' in c['dn']);NO=NN-NR-NA
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:80]); src=src.replace(a,b)
DESC=f"Mapa gratuito de {NN} iglesias en la ciudad de Madrid para iglesias, parroquias, entidades misioneras e investigadores que planifican dónde servir."
DESCL=DESC+" Parroquias católicas del Arzobispado de Madrid, iglesias protestantes y ortodoxas del Registro de Entidades Religiosas y OpenStreetMap, en los 131 barrios, con residentes, pobreza de renta, crecimiento, acceso a pie y un Índice de Brecha de Presencia de Iglesias. Un directorio con fuentes y lagunas declaradas."
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC)
H=H.replace('<html lang="en">','<html lang="es">')
H=H.replace('<link rel="canonical" href="https://churchmaps.org/madrid/">','<link rel="canonical" href="https://churchmaps.org/madrid/es/">')
H=H.replace(f'<title>Madrid church map: {NN} churches by neighbourhood | Church Maps</title>',f'<title>Mapa de iglesias de Madrid: {NN} iglesias por barrio | Church Maps</title>')
H=H.replace(f'content="Map of {NN} churches in Madrid, by neighbourhood"',f'content="Mapa de {NN} iglesias en Madrid, por barrio"')
H=H.replace('<meta property="og:url" content="https://churchmaps.org/madrid/">','<meta property="og:url" content="https://churchmaps.org/madrid/es/">').replace('content="en_GB"','content="es_ES"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':'https://churchmaps.org/madrid/es/','url':'https://churchmaps.org/madrid/es/','name':f'Mapa de {NN} iglesias en Madrid, por barrio','inLanguage':'es'})
g[2].update({'name':'Iglesias y datos de Madrid','url':'https://churchmaps.org/madrid/es/','description':DESCL,'inLanguage':'es'});g[2]['spatialCoverage']['name']='Municipio de Madrid, España'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/mad/build2/fa_es.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/madrid/es/" hreflang="es" lang="es" title="Versión en español (same view)">Español</a>','<a class="uxcopy langsw" id="langsw" href="/madrid/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/madrid/es/',OTHERL='Versión en español'","const OTHER='/madrid/',OTHERL='English version'")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='es-ES',LANG='es';const TRES={'Protestant and other':'Protestante y otras','Catholic':'Católica','Orthodox':'Ortodoxa'},LGES={English:'Inglés',Korean:'Coreano',Portuguese:'Portugués',Chinese:'Chino',Romanian:'Rumano',Romani:'Gitano',Filipino:'Filipino',German:'Alemán',Russian:'Ruso',Greek:'Griego',French:'Francés',Ukrainian:'Ucraniano',Bulgarian:'Búlgaro',Georgian:'Georgiano',Italian:'Italiano',Polish:'Polaco',Arabic:'Árabe',Japanese:'Japonés',Swedish:'Sueco',Norwegian:'Noruego',Finnish:'Finés',Dutch:'Neerlandés',Coptic:'Copto',Armenian:'Armenio',Ethiopian:'Etíope',Eritrean:'Eritreo',Persian:'Persa',Latin:'Latín'},LBES={'Inferred from the church’s name':'Deducido del nombre de la iglesia'},FDES={'FEREDE (Federation of Evangelical Religious Entities of Spain)':'FEREDE (Federación de Entidades Religiosas Evangélicas de España)'};D.cong.forEach(c=>{c.fm=c.ff;c.t=TRES[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGES[l]||l);c.lb=LBES[c.lb]||c.lb;c.fed=FDES[c.fed]||c.fed});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f'Un mapa libre y abierto de {NN} iglesias con una fuente pública en la ciudad de Madrid. {NA} son parroquias católicas del directorio del Arzobispado de Madrid, {NR} son iglesias protestantes, anglicanas y ortodoxas inscritas en el Registro de Entidades Religiosas del Ministerio de Justicia y {NO} proceden solo de OpenStreetMap, en 131 barrios de 21 distritos. Los colores muestran residentes, pobreza de renta, crecimiento, acceso a pie a las iglesias y un Índice de Brecha de Presencia de Iglesias.')
rep('<a href="/madrid/es/" hreflang="es" lang="es">Versión en español</a>','<a href="/madrid/" hreflang="en" lang="en">English version</a>')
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
out=out.replace('\0FA\0',FA).replace('<h1>Madrid Churches and Data</h1>','<h1>Iglesias y datos de Madrid</h1>')
open('/tmp/mad/site/es.html','w').write(out)
print('unused',[k for k in ES if k not in used])
