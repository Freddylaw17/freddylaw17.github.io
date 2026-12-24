import re,json,sys
sys.path.insert(0,'/tmp/mil/build')
from it_dict import IT
src=open('/tmp/mil/site/en.html').read()
DD=json.load(open('/tmp/mil/out/D.json'));NN=len(DD['cong'])
NA=sum(1 for c in DD['cong'] if c['dn'].startswith('Archdiocese'));NO=sum(1 for c in DD['cong'] if not c['dn']);NR=NN-NA-NO
def rep(a,b,n=1):
    global src
    c=src.count(a); assert c==n,(c,a[:80]); src=src.replace(a,b)
DESC=f"Mappa gratuita di {NN} chiese nel Comune di Milano per chiese, parrocchie, gruppi missionari e ricercatori che pianificano dove servire."
DESCL=DESC+" Chiese cattoliche dell'Arcidiocesi di Milano, chiese protestanti, ortodosse e anglicane dall'Albo comunale delle organizzazioni religiose, da enti ecclesiali e da OpenStreetMap, in tutti gli 88 quartieri (NIL), con residenti, reddito, crescita, accesso a piedi e un Indice di divario di presenza delle chiese. Un elenco con fonti e lacune dichiarate."
hend=src.index('</script>',src.index('application/ld+json'))+9
H=src[:hend]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
enlong=re.search(r'<meta property="og:description" content="([^"]+)">',H).group(1)
H=H.replace(enlong,DESCL).replace(endesc,DESC)
H=H.replace('<html lang="en">','<html lang="it">')
H=H.replace('<link rel="canonical" href="https://churchmaps.org/milan/">','<link rel="canonical" href="https://churchmaps.org/milan/it/">')
H=H.replace(f'<title>Milan church map: {NN} churches by neighbourhood | Church Maps</title>',f'<title>Mappa delle chiese di Milano: {NN} chiese per quartiere | Church Maps</title>')
H=H.replace(f'content="Map of {NN} churches in Milan, by neighbourhood"',f'content="Mappa di {NN} chiese a Milano, per quartiere"')
H=H.replace('<meta property="og:url" content="https://churchmaps.org/milan/">','<meta property="og:url" content="https://churchmaps.org/milan/it/">').replace('content="en_GB"','content="it_IT"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':'https://churchmaps.org/milan/it/','url':'https://churchmaps.org/milan/it/','name':f'Mappa di {NN} chiese a Milano, per quartiere','inLanguage':'it'})
g[2].update({'name':'Chiese e dati di Milano','url':'https://churchmaps.org/milan/it/','description':DESCL,'inLanguage':'it'});g[2]['spatialCoverage']['name']='Comune di Milano, Italia'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H and 'Map of' not in H, 'head'
src=H+src[hend:]
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/mil/build/fa_it.js').read()
src=src[:i]+'\0FA\0'+src[j:]
rep('<a class="uxcopy langsw" id="langsw" href="/milan/it/" hreflang="it" lang="it" title="Versione italiana (same view)">Italiano</a>','<a class="uxcopy langsw" id="langsw" href="/milan/" hreflang="en" lang="en" title="English version (stessa vista)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const OTHER='/milan/it/',OTHERL='Versione italiana'","const OTHER='/milan/',OTHERL='English version'")
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='it-IT',LANG='it';const TRIT={'Protestant and other':'Protestante e altre','Catholic':'Cattolica','Orthodox':'Ortodossa'},LGIT={English:'Inglese',Korean:'Coreano',Portuguese:'Portoghese',Chinese:'Cinese',Romanian:'Romeno',Filipino:'Filippino',German:'Tedesco',Russian:'Russo',Greek:'Greco',French:'Francese',Ukrainian:'Ucraino',Spanish:'Spagnolo',Polish:'Polacco',Arabic:'Arabo',Swedish:'Svedese',Coptic:'Copto',Armenian:'Armeno',Ethiopian:'Etiope',Eritrean:'Eritreo',Latin:'Latino'},LBIT={'Inferred from the church’s name':'Dedotta dal nome della chiesa'},FDIT={'Assemblies of God in Italy (ADI)':'Assemblee di Dio in Italia (ADI)'},EVIT={'Council of Christian Churches of Milan, page of the Ecumenical Patriarchate':'Consiglio delle Chiese Cristiane di Milano, pagina del Patriarcato ecumenico'};D.cong.forEach(c=>{c.fm=c.ff;c.k=c.ki;c.t=TRIT[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGIT[l]||l);c.lb=LBIT[c.lb]||c.lb;c.fed=FDIT[c.fed]||c.fed;c.ev=EVIT[c.ev]||c.ev});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
rep("' church'+(s[7]>1?'es':'')","(s[7]>1?' chiese':' chiesa')")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,f"Una mappa libera e aperta di {NN} chiese con una fonte pubblica nel Comune di Milano. {NA} sono chiese cattoliche dell'elenco dell'Arcidiocesi di Milano, {NR} sono chiese protestanti, ortodosse e anglicane elencate dall'Albo comunale delle organizzazioni religiose o da enti ecclesiali e {NO} vengono solo da OpenStreetMap, in 88 quartieri (NIL) di 9 Municipi. I colori delle zone mostrano residenti, reddito, crescita, accesso a piedi alle chiese e un Indice di divario di presenza delle chiese.")
rep('<a href="/milan/it/" hreflang="it" lang="it">Versione italiana</a>','<a href="/milan/" hreflang="en" lang="en">English version</a>')
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in IT: used.add(t);return IT[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA).replace('<h1>Milan Churches and Data</h1>','<h1>Chiese e dati di Milano</h1>')
open('/tmp/mil/site/it.html','w').write(out)
print('unused',[k for k in IT if k not in used])
