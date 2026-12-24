import re,json,sys
sys.path.insert(0,'/tmp/ams/build')
from nl_dict import NL
src=open('/tmp/ams/site/en.html').read()
def rep(a,b,n=1):
    global src
    c=src.count(a)
    assert c==n,(c,a[:80])
    src=src.replace(a,b)
# ---- head
DESC="Gratis kaart van 143 kerken in Amsterdam, inclusief Weesp, voor kerken, parochies, zendingsorganisaties en onderzoekers die nagaan waar ze kunnen dienen. Kerken met een openbare bron (de Protestantse Kerk Amsterdam, de Raad van Kerken, kerkverbanden, de SKIN-lijst van migrantenkerken, kerktijden.nl, de Wikipedia-lijst van kerken en OpenStreetMap) in alle 110 wijken, met inwoners, behoefte, groei, bereikbaarheid te voet en een Kerkelijke Aanwezigheidskloof-index. Een overzicht met bronnen en benoemde lacunes."
H=src[:src.index('</script>',src.index('application/ld+json'))+9]
endesc=re.search(r'<meta name="description" content="([^"]+)">',H).group(1)
H=H.replace('<html lang="en">','<html lang="nl">').replace(endesc,DESC)
H=H.replace('<link rel="canonical" href="https://churchmaps.org/amsterdam/">','<link rel="canonical" href="https://churchmaps.org/amsterdam/nl/">')
H=H.replace('<title>Amsterdam church map: 143 churches by district | Church Maps</title>','<title>Kerkenkaart Amsterdam: 143 kerken per wijk | Church Maps</title>')
H=H.replace('content="Map of 143 churches in Amsterdam, by district"','content="Kaart van 143 kerken in Amsterdam, per wijk"')
H=H.replace('<meta property="og:url" content="https://churchmaps.org/amsterdam/">','<meta property="og:url" content="https://churchmaps.org/amsterdam/nl/">').replace('content="en_GB"','content="nl_NL"')
ld=json.loads(H[H.index('{"@context"'):H.rindex('</script>')])
g=ld['@graph'];g[1].update({'@id':'https://churchmaps.org/amsterdam/nl/','url':'https://churchmaps.org/amsterdam/nl/','name':'Kaart van 143 kerken in Amsterdam, per wijk','inLanguage':'nl'})
g[2].update({'name':'Kerken en data Amsterdam','url':'https://churchmaps.org/amsterdam/nl/','description':DESC,'inLanguage':'nl'});g[2]['spatialCoverage']['name']='Gemeente Amsterdam (inclusief Weesp), Nederland'
H=H[:H.index('{"@context"')]+json.dumps(ld,ensure_ascii=False)+'</script>'
assert 'Free map' not in H, 'desc'
src=H+src[len(src[:src.index('</script>',src.index('application/ld+json'))+9]):]
# ---- findings/about
i=src.index('function findings(){');j=src.index('/* ---------- views, panels, controls */')
FA=open('/tmp/ams/build/fa_nl.js').read()
src=src[:i]+'\0FA\0'+src[j:]
# ---- explicit replacements before atoms
rep('<a class="uxcopy langsw" id="langsw" href="/amsterdam/nl/" hreflang="nl" lang="nl" title="Nederlandse versie (same view)">Nederlands</a>','<a class="uxcopy langsw" id="langsw" href="/amsterdam/" hreflang="en" lang="en" title="English version (same view)">English</a>')
rep('<script src="d.js"></script>','<script src="../d.js"></script>')
rep("const LOC='en-GB',LANG='en';const DEN=Object.fromEntries(D.fam.map(f=>[f[0],[f[1],f[2]]]));",
 "const LOC='nl-NL',LANG='nl';const TRNL={'Protestant and other':'Protestants en overig','Catholic':'Katholiek','Orthodox':'Orthodox'},LGNL={Portuguese:'Portugees',English:'Engels',Chinese:'Chinees',Spanish:'Spaans',Armenian:'Armeens',German:'Duits',Indonesian:'Indonesisch',Kachin:'Kachin',Russian:'Russisch',Syriac:'Syrisch',French:'Frans',Korean:'Koreaans',Ghanaian:'Ghanees',Eritrean:'Eritrees',Ethiopian:'Ethiopisch',Polish:'Pools',Coptic:'Koptisch',Greek:'Grieks',Moluccan:'Moluks',Surinamese:'Surinaams',Romanian:'Roemeens',Ukrainian:'Oekraïens',Serbian:'Servisch',Georgian:'Georgisch',Italian:'Italiaans',Filipino:'Filipijns',Tamil:'Tamil',Japanese:'Japans',Hungarian:'Hongaars',Bulgarian:'Bulgaars',Dutch:'Nederlands',Swedish:'Zweeds',Norwegian:'Noors',Finnish:'Fins',Danish:'Deens',Vietnamese:'Vietnamees',Arabic:'Arabisch',Persian:'Perzisch',Turkish:'Turks',Latin:'Latijn'},LBNL={'Inferred from the church’s name':'Afgeleid uit de naam van de kerk'};D.cong.forEach(c=>{c.fm=c.ff;c.t=TRNL[c.t]||c.t;c.lt=(c.lt||[]).map(l=>LGNL[l]||l);c.lb=LBNL[c.lb]||c.lb});const DEN=Object.fromEntries(D.famfr.map(f=>[f[0],[f[1],f[2]]]));")
rep("D.cong.forEach(c=>{c.L=c.lt||[]});","D.cong.forEach(c=>{c.L=c.lt||[];c.fm=c.ff;c.dn=c.dnf||c.dn});")
EN_NS=re.search(r'<noscript><div[^>]*><h1>[^<]*</h1><p>([^<]+)</p>',src).group(1)
rep(EN_NS,'Een vrije, open kaart van 143 kerken met een openbare bron in de gemeente Amsterdam, inclusief Weesp. 111 worden genoemd door een kerkgenootschap of kerkenlijst (de Protestantse Kerk Amsterdam, de Raad van Kerken Amsterdam, de Unie van Baptisten- en CAMA-gemeenten, de SKIN-lijst van migrantenkerken, kerktijden.nl of de Wikipedia-lijst van kerken in Amsterdam) en 32 komen alleen van OpenStreetMap, verdeeld over 110 wijken. De kleuren tonen inwoners, behoefte, groei, bereikbaarheid van kerken te voet en een Kerkelijke Aanwezigheidskloof-index.')
rep('<a href="/amsterdam/nl/" hreflang="nl" lang="nl">','<a href="/amsterdam/" hreflang="en" lang="en">')
# ---- atom replacement in body html + app script
blocks=[(m.start(),m.end()) for m in re.finditer(r'<script\b[^>]*>.*?</script>',src,flags=re.S)]
lf=[b for b in blocks if 'Leaflet 1.9.4' in src[b[0]:b[0]+200]][0]
bstart=src.index('<body')
regions=[(bstart,lf[0]),(lf[1],len(src))]
used=set()
def tr(seg):
    def f(m):
        t=m.group(0)
        if t in NL: used.add(t);return NL[t]
        return t
    return re.sub(r"[^'\"<>`\0]+",f,seg)
out=src[:bstart]+tr(src[bstart:lf[0]])+src[lf[0]:lf[1]]+tr(src[lf[1]:])
out=out.replace('\0FA\0',FA)
open('/tmp/ams/site/nl.html','w').write(out)
print('unused',[k for k in NL if k not in used])
