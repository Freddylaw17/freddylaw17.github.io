# Build /santiago/ (English) and /santiago/es/ (Spanish) from the live Bogotá pages (same template).
import json,sys,os,re
sys.path.insert(0,'/tmp/sc/build')
from sc_strings import *
R='/home/user/site/';B='/tmp/sc/build/'
D=json.load(open('/tmp/sc/work/D.json'))
N=len(D['cong']);NB=len(D['boro']);NALL=len(D['nta']['features']);NRES=sum(1 for f in D['nta']['features'] if f['properties']['res'])
nd=sum(1 for c in D['cong'] if c['ti']=='a');nv=sum(1 for c in D['cong'] if c['ti']=='v');ns_=N-nd-nv
es=lambda x:f'{x:,}'.replace(',','.')
def sub(s,old,new,what):
    n=s.count(old)
    if n==0: raise SystemExit('MISSING in '+what+': '+old[:140])
    return s.replace(old,new)
def parts(p):
    s=open(R+p).read()
    a=s.find('<style');b=s.find('<body');lf=s.find('<script>',b)
    ds=s.find('<script src="',lf+10);app0=s.find('<script>',ds)+len('<script>\n')
    app1=s.find('</script>\n<script src="/vendor/track.js"',app0)
    tail=s[s.find('<script id="phonefix-js">'):] if '<script id="phonefix-js">' in s else '</body>\n</html>\n'
    pre=s[s.find('<style'):s.find('<style')]  # nothing
    return s[a:b],s[b:lf],s[lf:ds],s[app0:app1],tail
CFG={'en':dict(url='https://churchmaps.org/santiago/',other='/santiago/es/',otherl='Versión en español',dl='data/',dpath='d.js',loc='en_GB',
   title=f'Santiago church map: {N:,} churches in Gran Santiago | Church Maps',
   h=f'Map of {N:,} churches in Santiago, Chile, by neighbourhood',
   name='Santiago Churches and Santiago Data',
   desc=f"Free map of {N:,} churches in Santiago de Chile, for churches, parishes, mission groups and researchers planning where to serve. Covers churches with a public source (Archdiocese of Santiago, GCatholic, OpenStreetMap and online listings) across Gran Santiago, {NALL:,} census zones in {NB} comunas, with residents, religion, schooling, immigrants, walking access and a Church Presence Gap Index. A sourced directory with stated gaps."),
 'es':dict(url='https://churchmaps.org/santiago/es/',other='/santiago/',otherl='English version',dl='../data/',dpath='../d.js',loc='es_CL',
   title=f'Mapa de iglesias de Santiago: {es(N)} iglesias en el Gran Santiago | Church Maps',
   h=f'Mapa de {es(N)} iglesias de Santiago de Chile, por barrio',
   name='Iglesias de Santiago y datos de la ciudad',
   desc=f"Mapa libre y gratuito de {es(N)} iglesias de Santiago de Chile, para iglesias, parroquias, grupos misioneros e investigadores que planean dónde servir. Iglesias con fuente pública (Arquidiócesis de Santiago, GCatholic, OpenStreetMap y listados en línea) en el Gran Santiago, {es(NALL)} zonas censales de {NB} comunas, con habitantes, religión, escolaridad, inmigrantes, acceso a pie y un índice de brecha de presencia de iglesias. Un directorio con fuentes y vacíos declarados.")}
def head(l):
    c=CFG[l]
    ld={"@context":"https://schema.org","@graph":[{"@type":"WebSite","@id":"https://churchmaps.org/#site","name":"Church Maps","url":"https://churchmaps.org/"},{"@type":"WebPage","@id":c['url'],"url":c['url'],"name":c['h'],"inLanguage":l,"dateModified":"2026-12-23","isPartOf":{"@id":"https://churchmaps.org/#site"}},{"@type":"Dataset","@id":"https://churchmaps.org/santiago/#dataset","name":c['name'],"url":c['url'],"description":c['desc'],"version":"1.0","dateModified":"2026-12-23","datePublished":"2026-12-23","inLanguage":l,"isAccessibleForFree":True,"license":"https://opendatacommons.org/licenses/odbl/1-0/","creator":{"@type":"Person","name":"Freddy Law","url":"https://linktr.ee/freddylaw"},"spatialCoverage":{"@type":"Place","name":"Gran Santiago (Santiago de Chile urban area, INE 2024), "+str(NB)+" comunas"},"temporalCoverage":"2024/2026"}]}
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{c['desc']}">
<link rel="canonical" href="{c['url']}">
<link rel="alternate" hreflang="en" href="https://churchmaps.org/santiago/"><link rel="alternate" hreflang="es" href="https://churchmaps.org/santiago/es/"><link rel="alternate" hreflang="x-default" href="https://churchmaps.org/santiago/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Public+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=optional">
<title>{c['title']}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="Church Maps">
<meta property="og:title" content="{c['h']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:url" content="{c['url']}"><meta property="og:image" content="https://churchmaps.org/previews/santiago.png"><meta property="og:locale" content="{c['loc']}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
'''
LGES={'English':'Inglés','Korean':'Coreano','Chinese':'Chino','Portuguese':'Portugués','Arabic':'Árabe','Haitian Creole or French':'Criollo haitiano o francés','Mapudungun':'Mapudungun','German':'Alemán'}
def app(l,a):
    E=l=='en'
    a=re.sub(r"^const OTHER=.*\n","",a,count=1,flags=re.M)
    a=re.sub(r"^const DS=.*\n",(DS_EN if E else DS_ES)+'\n',a,count=1,flags=re.M)
    a=re.sub(r"^const DNES=.*\n",'const DNES='+json.dumps(DNES,ensure_ascii=False)+',TRES='+json.dumps(TRES,ensure_ascii=False)+',LGES='+json.dumps(LGES,ensure_ascii=False)+';\n',a,count=1,flags=re.M)
    i=a.find('const MEAS=');j=a.find("]};",i)+3
    a=a[:i]+(MEAS_EN if E else MEAS_ES).strip()+a[j:]
    a=sub(a,"const PCT=new Set(['beyond','u20','o60','s12','s56','lowed','univ','noint','chg']),SURVEY=new Set();",PCT,'pct')
    if not E: a=sub(a,"const LOC='es-CO'","const LOC='es-CL'",'loc')
    a=sub(a,"const SGB=[[4.47,-74.22],[4.83,-74.01]];","const SGB=[[-33.66,-70.85],[-33.27,-70.43]];",'sgb')
    a=sub(a,"maxBounds:[[3.55,-74.75],[5.0,-73.75]]","maxBounds:[[-34.2,-71.4],[-32.8,-69.9]]",'mb')
    a=re.sub(r"^map\.attributionControl\.addAttribution\(.*\n",(ATTR_EN if E else ATTR_ES)+'\n',a,count=1,flags=re.M)
    a=re.sub(r"^const PLACED=.*\n",(PLACED_EN if E else PLACED_ES)+'\n',a,count=1,flags=re.M)
    a=re.sub(r"^const PLN=.*\n",(PLN_EN if E else PLN_ES)+'\n',a,count=1,flags=re.M)
    a=sub(a,"D.cong.filter(c=>c.ti=='a'||c.ti=='g').length","D.cong.filter(c=>c.ti=='a').length",'nd')
    a=sub(a,"['#fb','Localidad']","['#fb','Comuna']",'fdesc')
    a=sub(a,"(S.unit=='bor'?'Localidades: '","(S.unit=='bor'?'Comunas: '",'exp')
    a=sub(a,"churchmaps.org/bogota","churchmaps.org/santiago",'exp2')
    a=sub(a,"+BORO.length+' localidades</button>","+BORO.length+' comunas</button>",'seg')
    if E:
        R1=[("'Localidad figures are residents-weighted means of their neighbourhoods.'","'Comuna figures are residents-weighted means of their census zones (only the part inside Gran Santiago).'"),
        (".toLocaleString(LOC)+' neighbourhoods</button>",".toLocaleString(LOC)+' census zones</button>"),
        ("'Eight equal groups of neighbourhoods.'","'Eight equal groups of census zones.'"),
        ("(ks||['s12','beyond','ppc','chg'])","(ks||['norel','beyond','ppc','yrs'])"),
        ("' (localidad average: withheld for this neighbourhood)'","' (comuna average: withheld for this zone)'"),
        ("Attendance and finances are not shown. Colombian churches do not publish them in an open register, and this map does not estimate them.","Attendance and finances are not shown. Chilean churches do not publish them in an open register, and this map does not estimate them."),
        ("<div class=\"tag\">Neighbourhood (cadastral sector '+esc(n.id)+') · '","<div class=\"tag\">Census zone '+esc(n.id)+' · '"),
        ("'<dl><dt>Residents, 2018 census</dt>","'<dl><dt>Residents, 2024 census</dt>"),
        ("ntaRows(n,['chg','dens','u20','o60','s12','s56','lowed','univ','noint'])","ntaRows(n,['dens','u18','o60','imm','norel','yrs','lowed','univ','crowd','noint','apt'])"),
        ("homes in strata 1–2 '+gr[3][0]+' · residents per church '+gr[3][1]+' · growth '+gr[3][2]+'","schooling '+gr[3][0]+' · no religion '+gr[3][1]+' · residents per church '+gr[3][2]+'"),
        ("' Archdiocese, '+here.filter(o=>o.ti=='g').length+' city data, '","' Catholic directory, '"),
        ("Residents, strata, schooling and internet: DANE, National Population and Housing Census 2018. A neighbourhood here is a cadastral sector of Catastro Distrital (about 7,000 residents on average), named as the city names it; most are one barrio or a group of barrios.","Residents, religion, schooling, immigrants and homes: INE, Censo de Población y Vivienda 2024. A neighbourhood here is a census zone (about 3,800 residents on average), named after the OpenStreetMap places (poblaciones, villas, barrios) inside it or near it."),
        ("Few or no residents (fewer than 100 at the 2018 census): parks, wetlands, the airport, industry, offices or rural land.","Few or no residents (fewer than 100 at the 2024 census): parks, hills, the airport, industry or offices."),
        ("['b','Localidad']","['b','Comuna']"),
        ("'address','localidad','neighbourhood','sector_code'","'address','comuna','neighbourhood','census_zone_code'"),
        ("a.download='bogota_churches.csv'","a.download='santiago_churches.csv'"),
        ("'TransMilenio only ('","'Metro only ('"),
        ("'listed as a parish in the parish directory of the Archdiocese of Bogotá (December 2026)':c.ti=='g'?'in the District register of religious organisations (Secretaría Distrital de Gobierno) or the city’s official place names (IDECA)':c.ti=='s'?'mapped on OpenStreetMap as a Christian place of worship':'found only in an online business listing (Overture Maps, December 2026), filtered by its confidence score and church name. It may have moved or closed')",None),
        ("encodeURIComponent('Bogotá')","encodeURIComponent('Santiago')"),
        ("'Metro Line 1 stations, works under way ('","'New stations ('"),
        ]
    else:
        R1=[("'Las cifras de las localidades son promedios de sus sectores ponderados por habitantes.'","'Las cifras de las comunas son promedios de sus zonas censales ponderados por habitantes (solo la parte dentro del Gran Santiago).'"),
        (".toLocaleString(LOC)+' sectores</button>",".toLocaleString(LOC)+' zonas censales</button>"),
        ("'Ocho grupos iguales de sectores.'","'Ocho grupos iguales de zonas censales.'"),
        ("'Sectores: '","'Zonas censales: '"),
        ("(ks||['s12','beyond','ppc','chg'])","(ks||['norel','beyond','ppc','yrs'])"),
        ("' (promedio de la localidad: reservado para este sector)'","' (promedio de la comuna: reservado para esta zona)'"),
        ("No se muestran asistencia ni finanzas. Las iglesias en Colombia no las publican en un registro abierto, y este mapa no las estima.","No se muestran asistencia ni finanzas. Las iglesias en Chile no las publican en un registro abierto, y este mapa no las estima."),
        ("<div class=\"tag\">Sector catastral ('+esc(n.id)+') · '","<div class=\"tag\">Zona censal '+esc(n.id)+' · '"),
        ("'<dl><dt>Habitantes, Censo 2018</dt>","'<dl><dt>Habitantes, Censo 2024</dt>"),
        ("ntaRows(n,['chg','dens','u20','o60','s12','s56','lowed','univ','noint'])","ntaRows(n,['dens','u18','o60','imm','norel','yrs','lowed','univ','crowd','noint','apt'])"),
        ("estratos 1–2 '+gr[3][0]+' · habitantes por iglesia '+gr[3][1]+' · crecimiento '+gr[3][2]+'","escolaridad '+gr[3][0]+' · sin religión '+gr[3][1]+' · habitantes por iglesia '+gr[3][2]+'"),
        ("' de la Arquidiócesis, '+here.filter(o=>o.ti=='g').length+' de datos del Distrito, '","' de un directorio católico, '"),
        ("Habitantes, estratos, educación e internet: DANE, Censo Nacional de Población y Vivienda 2018. Un sector aquí es un sector catastral del Catastro Distrital (unos 7.000 habitantes en promedio), con el nombre que le da la ciudad; la mayoría son un barrio o un grupo de barrios.","Habitantes, religión, escolaridad, inmigrantes y viviendas: INE, Censo de Población y Vivienda 2024. Un barrio aquí es una zona censal (unos 3.800 habitantes en promedio), con el nombre de los lugares de OpenStreetMap (poblaciones, villas, barrios) que contiene o que están cerca."),
        ("Pocos o ningún habitante (menos de 100 en el Censo 2018): parques, humedales, el aeropuerto, industria, oficinas o suelo rural.","Pocos o ningún habitante (menos de 100 en el Censo 2024): parques, cerros, el aeropuerto, industria u oficinas."),
        ("['b','Localidad']","['b','Comuna']"),("['nt','Sector']","['nt','Barrio']"),
        ("'direccion','localidad','sector','codigo_sector'","'direccion','comuna','barrio','codigo_zona_censal'"),
        ("a.download='iglesias_bogota.csv'","a.download='iglesias_santiago.csv'"),
        ("'Solo TransMilenio ('","'Solo Metro ('"),
        ("'figura como parroquia en el directorio de parroquias de la Arquidiócesis de Bogotá (diciembre de 2026)':c.ti=='g'?'en el registro distrital de organizaciones religiosas (Secretaría Distrital de Gobierno) o en los nombres geográficos oficiales de la ciudad (IDECA)':c.ti=='s'?'marcada en OpenStreetMap como lugar de culto cristiano':'solo aparece en un listado comercial en línea (Overture Maps, diciembre de 2026), filtrado por su nivel de confianza y su nombre de iglesia. Puede haberse mudado o cerrado')",None),
        ("encodeURIComponent('Bogotá')","encodeURIComponent('Santiago')"),
        ("Acercar a este sector","Acercar a este barrio"),("<h3>Su sector: '","<h3>Su barrio: '"),("<dt>Sector</dt>","<dt>Barrio</dt>"),("' en el sector mediano'","' en la zona mediana'"),
        ]
    for o,n in R1:
        if n is None:
            i=a.find(o)
            if i<0: raise SystemExit('MISSING evid '+l)
            # o begins after "(c.ti=='a'?" ; replace whole ternary
            k=a.rfind("(c.ti=='a'?",0,i)
            a=a[:k]+(EVID_EN if E else EVID_ES)+a[i+len(o):]
        else: a=sub(a,o,n,'app '+l)
    i=a.find('function findings(');j=a.find('\nfunction about(');j=a.find("Leaflet.</p>'}",j)
    if i<0 or j<0: raise SystemExit('findings/about not found '+l)
    j+=len("Leaflet.</p>'}")
    a=a[:i]+open(B+('fa_en.js' if E else 'fa_es.js')).read().strip()+a[j:]
    a=a.replace("\n$('#uxlang').addEventListener('click',e=>{e.currentTarget.href=OTHER+location.hash});","")
    a=a.rstrip()+"\n$('#uxlang').addEventListener('click',e=>{e.currentTarget.href=OTHER+location.hash});\n"
    return a
def body(l,b):
    E=l=='en'
    if E:
        ns=f'<h1>Santiago Churches and Santiago Data</h1><p>A free, open map of {N:,} churches with a public source in Gran Santiago, the urban area of Santiago de Chile: {nd:,} from Catholic parish directories (the Archdiocese of Santiago and GCatholic), {ns_:,} from OpenStreetMap and {nv:,} from online listings only, across {NALL:,} census zones in {NB} comunas. Neighbourhood colours show residents, people with no religion, schooling, immigrants, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. Census figures: INE, Censo 2024. The interactive map needs JavaScript. <a href="/santiago/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/buenos-aires/">Buenos Aires church map</a> · <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p>'
        ns+='<p class="seo-links"><a href="/santiago/facts/">Key facts</a></p>'
        R2=[('Bogotá Churches and <em>Bogotá Data</em>','Santiago Churches and <em>Santiago Data</em>'),
        ('the 20 localidades of Bogotá','Gran Santiago, 39 comunas'),
        ('href="/bogota/es/"','href="/santiago/es/"'),
        ('from the Archdiocese or city data, <span id="ns"></span>','from Catholic parish directories, <span id="ns"></span>'),
        ("Colombia’s census asks no question on religion. Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal churches (including the IPUC) and other non-mainstream groups are left out.","Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal churches and other non-mainstream groups are left out; Seventh-day Adventists are kept."),
        ('<option value="a">Archdiocese directory</option><option value="g">City data (register, place names)</option>','<option value="a">Catholic parish directory</option>'),
        ('<label class="lbl" for="fb">Localidad</label>','<label class="lbl" for="fb">Comuna</label>'),
        ('<option value="address">At the listed address</option><option value="point">At a city data point</option><option value="listing">At an online listing point</option><option value="area">Neighbourhood centre (flat address)</option>','<option value="point">At a GCatholic point</option><option value="listing">At an online listing point</option>'),
        ('placeholder="Church, barrio or street"','placeholder="Church, población, villa or street"'),
        ('<option value="b">Sort: localidad</option>','<option value="b">Sort: comuna</option>'),
        ('the evidence for it (Archdiocese, city data, OpenStreetMap or an online listing)','the evidence for it (Catholic directory, OpenStreetMap or an online listing)'),
        ('<h2>Bogotá data: colour the neighbourhoods</h2>','<h2>Santiago data: colour the neighbourhoods</h2>'),
        ('Colour the 1,039 residential neighbourhoods by',f'Colour the {NRES:,} residential census zones by'),
        ('<option value="nta">1,230 neighbourhoods (cadastral sectors)</option><option value="bor">20 localidades (residents-weighted)</option>',f'<option value="nta">{NALL:,} census zones (neighbourhoods)</option><option value="bor">{NB} comunas (residents-weighted)</option>'),
        ('The Church Presence Gap Index follows the London map with three parts of equal weight: homes in strata 1–2 (need), residents per church within a 15-minute walk, and growth in built floor area. Colombia’s census asks no religion question, so the London “not Christian” part is left out.','The Church Presence Gap Index follows the London map with three parts of equal weight: fewer years of schooling (need), residents aged 15+ with no religion, and residents per church within a 15-minute walk. London’s growth part is left out: the 2024 census zones cannot be matched to 2017.'),
        ('> Localidad outlines<','> Comuna outlines<'),('> Localidad names (when zoomed in)<','> Comuna names (when zoomed in)<'),
        ('TransMilenio trunk lines, TransMiCable and Metro Line 1 (under construction)','Metro lines 1–6 and 4A, and Line 7 (under construction)'),
        ('<option value="ada">TransMilenio only</option>','<option value="ada">Metro only</option>'),
        ('<h2 style="margin-top:16px">Growth</h2>\n      <div class="fld"><label class="lbl" for="xnh">','<div hidden><h2 style="margin-top:16px">Growth</h2>\n      <div class="fld"><label class="lbl" for="xnh">'),
        ('Metro Line 1 stations, works under way</option></select></div>','New stations</option></select></div></div>'),
        ('Point at a station for its name. Metro Line 1 stations: point at one for the number of churches on this map within 500 m. Sources: IDECA / TransMilenio S.A. (trunk lines and stations), Empresa Metro de Bogotá via IDECA (Line 1, status “under construction”), © OpenStreetMap contributors (TransMiCable). Feeder and SITP bus routes are not drawn.','Point at a station for its name. Stations include Metro and Tren Nos (EFE). Line 7 is drawn from OpenStreetMap as under construction; its stations are not mapped yet. Source: © OpenStreetMap contributors. Bus routes (Red Metropolitana de Movilidad) are not drawn.'),
        ('aria-label="Map of Bogotá neighbourhoods and churches"','aria-label="Map of Santiago neighbourhoods and churches"'),
        ('title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a>','title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a>'),
        ]
    else:
        ns=f'<h1>Iglesias de Santiago y datos de la ciudad</h1><p>Un mapa libre y gratuito de {es(N)} iglesias con fuente pública en el Gran Santiago, el área urbana de Santiago de Chile: {es(nd)} de directorios de parroquias católicas (Arquidiócesis de Santiago y GCatholic), {es(ns_)} de OpenStreetMap y {es(nv)} solo de listados en línea, en {es(NALL)} zonas censales de {NB} comunas. Los colores muestran habitantes, personas sin religión, escolaridad, inmigrantes, acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. Cifras censales: INE, Censo 2024. El mapa interactivo necesita JavaScript. <a href="/santiago/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/buenos-aires/es/">mapa de iglesias de Buenos Aires</a> · <a href="/">Church Maps</a>. Hecho por Freddy Law.</p>'
        ns+='<p class="seo-links"><a href="/santiago/es/facts/">Cifras clave</a></p>'
        R2=[('Pocos puntos en un sector quiere decir','Pocos puntos en una zona quiere decir'),('Iglesias de Bogotá <em>y datos de la ciudad</em>','Iglesias de Santiago <em>y datos de la ciudad</em>'),
        ('las 20 localidades de Bogotá','Gran Santiago, 39 comunas'),
        ('href="/bogota/"','href="/santiago/"'),
        ('de la Arquidiócesis o de datos del Distrito, <span id="ns"></span>','de directorios de parroquias católicas, <span id="ns"></span>'),
        ('El censo de Colombia no pregunta la religión. Se dejan fuera los Testigos de Jehová, los mormones, las iglesias pentecostales unicitarias (incluida la IPUC) y otros grupos no tradicionales.','Se dejan fuera los Testigos de Jehová, los mormones, las iglesias pentecostales unicitarias y otros grupos no tradicionales; los adventistas del séptimo día sí se incluyen.'),
        ('<option value="a">Directorio de la Arquidiócesis</option><option value="g">Datos del Distrito (registro, nombres)</option>','<option value="a">Directorio de parroquias católicas</option>'),
        ('<label class="lbl" for="fb">Localidad</label>','<label class="lbl" for="fb">Comuna</label>'),
        ('<option value="address">En la dirección registrada</option><option value="point">En un punto de datos del Distrito</option><option value="listing">En un punto de listado en línea</option><option value="area">Centro del sector (apartamento)</option>','<option value="point">En un punto de GCatholic</option><option value="listing">En un punto de listado en línea</option>'),
        ('placeholder="Iglesia, barrio o calle"','placeholder="Iglesia, población, villa o calle"'),
        ('<option value="b">Orden: localidad</option><option value="nt">Orden: sector</option>','<option value="b">Orden: comuna</option><option value="nt">Orden: barrio</option>'),
        ('su familia y su sector, y la evidencia (Arquidiócesis, datos del Distrito, OpenStreetMap o un listado en línea)','su familia y su barrio, y la evidencia (directorio católico, OpenStreetMap o un listado en línea)'),
        ('<button class="uxtab" data-p="w" aria-pressed="false">Sectores</button>','<button class="uxtab" data-p="w" aria-pressed="false">Barrios</button>'),
        ('<h2>Datos de la ciudad: colorear los sectores</h2>','<h2>Datos de Santiago: colorear los barrios</h2>'),
        ('Colorear los 1.039 sectores habitados según',f'Colorear las {es(NRES)} zonas censales habitadas según'),
        ('Marca los sectores en el cuarto','Marca las zonas en el cuarto'),
        ('<option value="nta">1.230 sectores catastrales</option><option value="bor">20 localidades (ponderadas por habitantes)</option>',f'<option value="nta">{es(NALL)} zonas censales (barrios)</option><option value="bor">{NB} comunas (ponderadas por habitantes)</option>'),
        ('cuando los sectores tienen color','cuando las zonas tienen color'),
        ('Marcar los <span id="ncc"></span> sectores que siguen','Marcar las <span id="ncc"></span> zonas que siguen'),
        ('Pase el cursor sobre un sector para ver su nombre. Tóquelo para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres con tres partes de igual peso: hogares en estratos 1–2 (necesidad), habitantes por iglesia a 15 minutos a pie, y crecimiento del área construida. El censo de Colombia no pregunta la religión, así que se deja fuera la parte “no cristianos” de Londres.','Pase el cursor sobre una zona para ver su nombre. Tóquela para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres con tres partes de igual peso: menos años de escolaridad (necesidad), personas de 15 años o más sin religión, y habitantes por iglesia a 15 minutos a pie. Se omite la parte de crecimiento de Londres: las zonas del Censo 2024 no se pueden emparejar con las de 2017.'),
        ('Los colores de los sectores se vuelven','Los colores de las zonas se vuelven'),
        ('> Límites de las localidades<','> Límites de las comunas<'),('> Nombres de las localidades (al acercarse)<','> Nombres de las comunas (al acercarse)<'),
        ('Atenuar los sectores con pocos','Atenuar las zonas con pocos'),
        ('Troncales de TransMilenio, TransMiCable y Línea 1 del Metro (en obra)','Líneas 1 a 6 y 4A del Metro, y Línea 7 (en construcción)'),
        ('<option value="ada">Solo TransMilenio</option>','<option value="ada">Solo Metro</option>'),
        ('<h2 style="margin-top:16px">Crecimiento</h2>\n      <div class="fld"><label class="lbl" for="xnh">','<div hidden><h2 style="margin-top:16px">Crecimiento</h2>\n      <div class="fld"><label class="lbl" for="xnh">'),
        ('Estaciones de la Línea 1 del Metro, en obra</option></select></div>','Estaciones nuevas</option></select></div></div>'),
        ('Pase el cursor sobre una estación para ver su nombre. Estaciones de la Línea 1 del Metro: pase el cursor para ver cuántas iglesias de este mapa hay a menos de 500 m. Fuentes: IDECA / TransMilenio S.A. (troncales y estaciones), Empresa Metro de Bogotá vía IDECA (Línea 1, estado “en construcción”), © colaboradores de OpenStreetMap (TransMiCable). No se dibujan rutas alimentadoras ni del SITP.','Pase el cursor sobre una estación para ver su nombre. Incluye estaciones de Metro y del Tren Nos (EFE). La Línea 7 se dibuja desde OpenStreetMap como en construcción; sus estaciones aún no están mapeadas. Fuente: © colaboradores de OpenStreetMap. No se dibujan los recorridos de buses (Red Metropolitana de Movilidad).'),
        ('aria-label="Mapa de los sectores y las iglesias de Bogotá"','aria-label="Mapa de los barrios y las iglesias de Santiago"'),
        ('aria-label="Detalles de la iglesia o sector elegido"','aria-label="Detalles de la iglesia o barrio elegido"'),
        ]
    for o,n in R2: b=sub(b,o,n,'body '+l)
    b=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+ns+m.group(2),b,count=1,flags=re.S)
    return b
def page(l):
    c=CFG[l]
    style,b,leaf,a,tail=parts('bogota/index.html' if l=='en' else 'bogota/es/index.html')
    a=app(l,a);b=body(l,b)
    pre=f"const OTHER='{c['other']}',OTHERL='{c['otherl']}',DL='{c['dl']}';\n"
    if l=='es': pre+="{const tz=s=>String(s||'').replace(/^near /,'cerca de ').replace(/ \\(zone (\\d+)\\)$/,' (zona $1)');D.nta.features.forEach(f=>{f.properties.n=tz(f.properties.n)});D.cong.forEach(c=>{c.nt=tz(c.nt)})}\n"
    html=head(l)+style+b+leaf+f'<script src="{c["dpath"]}"></script>\n<script>\n'+pre+a+'</script>\n<script src="/vendor/track.js" data-map="Santiago"></script>\n'+tail
    return html
if __name__=='__main__':
    os.makedirs(R+'santiago/es',exist_ok=True);os.makedirs(R+'santiago/data',exist_ok=True)
    open(R+'santiago/d.js','w').write('const D='+json.dumps(D,separators=(',',':'),ensure_ascii=False)+';\n')
    for l in ('en','es'):
        h=page(l);open(R+('santiago/index.html' if l=='en' else 'santiago/es/index.html'),'w').write(h)
        i=h.find('<body');visible=h[i:]
        left=sorted({w for w in ['Bogot','DANE','strata','estrato','TransMilenio','IDECA','Catastro','ocalidad','Colombia','Engativ','Fontib','Soacha','2018','SITP','cadastral','catastral','Sumapaz','Usme','Bosa','es-CO','u20','s12'] if w in visible})
        print(l,len(h),'leftover:',left)
    print('ok',N,nd,ns_,nv)
