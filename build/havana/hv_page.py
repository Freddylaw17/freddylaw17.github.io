# Build /havana/ (English) and /havana/es/ (Spanish) from the live Caracas pages (same template).
import json,sys,re,types
B='/tmp/hv/build/';R='/home/user/freddylaw17.github.io/';CB='/mnt/project-files/caracas-church-map/build/'
sys.path.insert(0,B)
import hv_strings as HS
CS=types.ModuleType('CS');exec(open(CB+'ca_strings.py').read(),CS.__dict__)
src=open(CB+'ca_page.py').read();ns={'CS':CS}
exec(src[src.find('CAPP={'):src.find('CBODY={')],ns);exec(src[src.find('CBODY={'):src.find('def build')],ns)
CAPP=ns['CAPP'];CBODY=ns['CBODY']
from churches import LANGS
D=json.load(open('/tmp/hv/work/D.json'))
NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features'])
LGES={en:es for en,es,_ in LANGS}
def sub(s,old,new,what):
    if s.count(old)==0: raise SystemExit('MISSING in '+what+': '+old[:160])
    return s.replace(old,new)
def L(l,en,es): return en if l=='en' else es
def num(l,n): return f'{n:,}' if l=='en' else f'{n:,}'.replace(',','.')
HAPP={
 4:("'Data: ONEI, OCHA HDX, Kontur, GCatholic, Wikidata, Overture Maps (CDLA Permissive 2.0), © OpenStreetMap contributors (ODbL)'","'Datos: ONEI, OCHA HDX, Kontur, GCatholic, Wikidata, Overture Maps (CDLA Permissive 2.0), © colaboradores de OpenStreetMap (ODbL)'"),
 6:("const SGB=[[22.98,-82.50],[23.17,-82.13]];",)*2,
 7:("maxBounds:[[22.6,-82.9],[23.5,-81.7]]",)*2,
 12:("[['#fd','Family'],['#ft','Evidence'],['#fb','Municipality'],['#fl','Language'],['#fp','Placed']]","[['#fd','Familia'],['#ft','Fuente'],['#fb','Municipio'],['#fl','Idioma'],['#fp','Ubicación']]"),
 14:("(S.unit=='bor'?'Municipalities: ':'Areas: ')","(S.unit=='bor'?'Municipios: ':'Zonas: ')"),
 18:("(any?F.length.toLocaleString(LOC)+' of ':'')+D.cong.length.toLocaleString(LOC)+' public churches with a source · ':'')+'churchmaps.org/havana · data '+DATA_DATE+' · ODbL · exported '","(any?F.length.toLocaleString(LOC)+' de ':'')+D.cong.length.toLocaleString(LOC)+' iglesias públicas con fuente · ':'')+'churchmaps.org/havana/es · datos '+DATA_DATE+' · ODbL · exportado '"),
 19:("a.download='havana_church_map.png'",)*2,
 37:("+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' municipalities</button>","+' zonas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' municipios</button>"),
 43:("'<div class=\"hint\">Click a colour to highlight areas; click again to clear. '+(S.unit=='nta'?'Eight equal groups of areas.':'Municipality figures are residents-weighted means of their areas.')","'<div class=\"hint\">Haga clic en un color para resaltar zonas; otra vez para quitarlo. '+(S.unit=='nta'?'Ocho grupos iguales de zonas.':'Las cifras de los municipios son promedios de sus zonas ponderados por habitantes.')"),
 50:("encodeURIComponent('Havana')",)*2,
 53:("Attendance and finances are not shown. Cuban churches do not publish them in an open register, and this map does not estimate them.","No se muestran asistencia ni finanzas. Las iglesias en Cuba no las publican en un registro abierto, y este mapa no las estima."),
 56:("'<dl><dt>Residents, model end of 2023 (ONEI municipality shares)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','u15','o65'])+'</dl>'","'<dl><dt>Habitantes, modelo al cierre de 2023 (pesos municipales de la ONEI)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','u15','o65'])+'</dl>'"),
 62:("'<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' Catholic church list, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap or Wikidata only, '+here.filter(o=>o.ti=='v').length+' online listing only)</h3>'","'<h3>En este mapa aquí: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' de la lista de iglesias católicas, '+here.filter(o=>o.ti=='s').length+' solo OpenStreetMap o Wikidata, '+here.filter(o=>o.ti=='v').length+' solo listado en línea)</h3>'"),
 63:("No public church collected here. That does not mean there is no church: this map does not show house churches (casas culto), which are common in Havana.","No hay aquí ningún templo público recogido. No quiere decir que no haya iglesia: este mapa no muestra las casas culto, que son comunes en La Habana."),
 64:("Residents: a model dated the end of 2023. ONEI effective population of La Habana province on 31 December 2023 (1,814,207), shared among the municipalities by their ONEI estimates for the end of 2022, then inside the municipality by the Kontur population grid, so the figure for one area is a model. Cuba has had no census since 2012 and many people have emigrated since 2021. Age is a municipality figure (ONEI, 2019), the same for every area of the municipality. An area here is a hexagon about 400 m across, or the part of one inside a municipality, named after the nearest reparto or neighbourhood name on OpenStreetMap.","Habitantes: un modelo con fecha de cierre de 2023. Población efectiva de la provincia La Habana según la ONEI al 31 de diciembre de 2023 (1.814.207), repartida entre los municipios según sus estimaciones de la ONEI para el cierre de 2022, y dentro del municipio según la cuadrícula de población de Kontur, así que la cifra de una zona es un modelo. Cuba no tiene censo desde 2012 y mucha gente ha emigrado desde 2021. La edad es una cifra del municipio (ONEI, 2019), igual para todas las zonas del municipio. Una zona aquí es un hexágono de unos 400 m de ancho, o la parte de uno dentro de un municipio, con el nombre del reparto o barrio más cercano en OpenStreetMap."),
 65:("Few or no residents (fewer than 100 on the population grid): parks, farmland, the airport, the port, industry or the coast.","Pocos o ningún habitante (menos de 100 en la cuadrícula de población): parques, tierras de cultivo, el aeropuerto, el puerto, industria o la costa."),
 66:("const cols=[['n','Church'],['g','Family'],['dnx','Denomination'],['b','Municipality'],['nt','Area'],['a','Address'],['ti','Evidence'],['p','Placed']]","const cols=[['n','Iglesia'],['g','Familia'],['dnx','Denominación'],['b','Municipio'],['nt','Zona'],['a','Dirección'],['ti','Fuente'],['p','Ubicación']]"),
 69:("const h=['name','family','denomination','tradition','address','municipality','area','hex_code','languages','placed','evidence','website','latitude','longitude']","const h=['nombre','familia','denominacion','tradicion','direccion','municipio','zona','codigo_hexagono','idiomas','ubicacion','fuente','sitio_web','latitud','longitud']"),
 71:("a.download='havana_churches.csv'",)*2,
}
HBODY={
 0:('<h1 class="title">Havana Churches and <em>Havana Data</em> <span class="pv">Version 1.0</span></h1>','<h1 class="title">Iglesias de La Habana <em>y datos de la ciudad</em> <span class="pv">Versión 1.0</span></h1>'),
 1:('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · Havana, 15 municipalities · public churches of recognised denominations only · 23 December 2026 · <a href="/havana/es/" hreflang="es" lang="es">Español</a>','Hecho por <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · La Habana, 15 municipios · solo templos públicos de denominaciones reconocidas · 23 de diciembre de 2026 · <a href="/havana/" hreflang="en" lang="en">English</a>'),
 5:('<a class="uxcopy uxlang" id="uxlang" href="/havana/es/" hreflang="es" lang="es" data-short="ES" title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>','<a class="uxcopy uxlang" id="uxlang" href="/havana/" hreflang="en" lang="en" data-short="EN" title="View this map in English" aria-label="View this map in English">English</a><button type="button" class="uxcopy" id="uxcopy">Copiar<span class="lg"> enlace</span></button>'),
 6:('<div class="notice" role="note"><b>Public churches only, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from the Catholic church list, <span id="ns"></span> from OpenStreetMap or Wikidata and <span id="nv"></span> from online listings only. To keep people safe, only Catholic churches and churches of denominations recognised in Cuba are shown, at public church buildings. House churches (casas culto) and unregistered congregations are never shown, so many areas have more Christian congregations than the map shows. Residents are a model dated the end of 2023: Cuba has had no census since 2012 and many people have emigrated. Jehovah’s Witnesses, Latter-day Saints and other non-mainstream groups are left out.</div>','<div class="notice" role="note"><b>Solo templos públicos, no un censo.</b> Se muestran <span id="ntot"></span> iglesias: <span id="nd"></span> de la lista de iglesias católicas, <span id="ns"></span> de OpenStreetMap o Wikidata y <span id="nv"></span> solo de listados en línea. Para proteger a las personas, solo se muestran iglesias católicas e iglesias de denominaciones reconocidas en Cuba, en templos públicos. Nunca se muestran casas culto ni congregaciones no inscritas, así que muchas zonas tienen más congregaciones cristianas de las que muestra el mapa. Los habitantes son un modelo con fecha de cierre de 2023: Cuba no tiene censo desde 2012 y mucha gente ha emigrado. Se dejan fuera los Testigos de Jehová, los mormones y otros grupos no tradicionales.</div>'),
 9:('<label class="lbl" for="ft">Evidence</label><select id="ft"><option value="">Any</option><option value="a">Catholic church list</option><option value="s">OpenStreetMap or Wikidata only</option><option value="v">Online listing only</option></select>','<label class="lbl" for="ft">Fuente</label><select id="ft"><option value="">Cualquiera</option><option value="a">Lista de iglesias católicas</option><option value="s">Solo OpenStreetMap o Wikidata</option><option value="v">Solo listado en línea</option></select>'),
 10:('<label class="lbl" for="fb">Municipality</label>','<label class="lbl" for="fb">Municipio</label>'),
 12:('<label class="lbl" for="fp">Placed</label><select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At a church list point</option><option value="listing">At an online listing point</option></select>','<label class="lbl" for="fp">Ubicación</label><select id="fp"><option value="">Cualquiera</option><option value="building">En el edificio de la iglesia</option><option value="address">En un punto de la lista de iglesias</option><option value="listing">En un punto de listado en línea</option></select>'),
 13:('placeholder="Church, area or municipality" aria-label="Find a church"','placeholder="Iglesia, zona o municipio" aria-label="Buscar una iglesia"'),
 15:('<select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="b">Sort: municipality</option><option value="nt">Sort: area</option><option value="g">Sort: family</option></select>','<select id="sort" aria-label="Ordenar la lista"><option value="n">Orden: nombre</option><option value="b">Orden: municipio</option><option value="nt">Orden: zona</option><option value="g">Orden: familia</option></select>'),
 16:('<span class="listkey">On each row: the church, its family and area, and the evidence for it (Catholic church list, OpenStreetMap, Wikidata or an online listing). There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">En cada fila: la iglesia, su familia y su zona, y la evidencia (lista de iglesias católicas, OpenStreetMap, Wikidata o un listado en línea). No hay clasificación: la asistencia y las cuentas no se publican.</span>'),
 17:('<h2>Havana data: colour the areas</h2>','<h2>Datos de la ciudad: colorear las zonas</h2>'),
 22:('<label class="lbl" for="wunit">Show figures for</label><select id="wunit"><option value="nta">NALL areas (hexagons in municipalities)</option><option value="bor">15 municipalities (residents-weighted)</option></select>','<label class="lbl" for="wunit">Mostrar cifras por</label><select id="wunit"><option value="nta">NALL zonas (hexágonos en municipios)</option><option value="bor">15 municipios (ponderados por habitantes)</option></select>'),
 25:('<span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map as far as Havana data allows. Cuba publishes no small-area figures for poverty, growth or religion, so here the index has two parts of equal weight, both about access: residents per church within a 15-minute walk, and the number of residents with no listed church within that walk. House churches are not shown, so it measures distance to a public church building. <a href="#" data-go="about">How the data is built</a></div>','<span>Marcar las <span id="ncc"></span> zonas que siguen en el quinto más alto del índice de brecha con casi cualquier ponderación</span></label><div class="hint">Pase el cursor sobre una zona para ver su nombre. Tóquela para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres hasta donde lo permiten los datos de La Habana. Cuba no publica cifras por zona pequeña de pobreza, crecimiento ni religión, así que aquí el índice tiene dos partes de igual peso, ambas sobre el acceso: habitantes por iglesia a 15 minutos a pie, y número de habitantes sin ninguna iglesia de este mapa a esa distancia. Como no se muestran las casas culto, mide la distancia a un templo público. <a href="#" data-go="about">Cómo se construyen los datos</a></div>'),
 28:(' Municipality outlines',' Límites de los municipios'),
 29:(' Municipality names (when zoomed in)',' Nombres de los municipios (al acercarse)'),
 32:(' Railways and the Hershey electric railway',' Ferrocarriles y el ferrocarril eléctrico de Hershey'),
 33:('<label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All railway stations and halts</option><option value="ada">Main stations only</option></select>','<label class="lbl" for="xst">Estaciones</label><select id="xst"><option value="none">Ocultar estaciones</option><option value="all">Todas las estaciones y apeaderos</option><option value="ada">Solo estaciones principales</option></select>'),
 35:('<div class="hint">Point at a station for its name. Sources: © OpenStreetMap contributors, December 2026. Only stations inside Havana are drawn. Bus routes are not drawn.</div>','<div class="hint">Pase el cursor sobre una estación para ver su nombre. Fuentes: © colaboradores de OpenStreetMap, diciembre de 2026. Solo se dibujan las estaciones dentro de La Habana. No se dibujan las rutas de ómnibus.</div>'),
 36:('aria-label="Map of Havana areas and churches"','aria-label="Mapa de las zonas y las iglesias de La Habana"'),
}
EXTRA_EN=[("Metro Line 1 station, works under way","station under construction"),("'Metro Line 1 stations, works under way ('","'Stations under construction ('"),("'Metro Line 1 only ('","'Main stations only ('"),
 ("listed by GCatholic in the parish lists of the Archdiocese of Caracas or the Diocese of Petare (December 2026)","listed by GCatholic in the church list of the Archdiocese of San Cristóbal de La Habana (December 2026)"),
 ("'not shown: online listings are not checked':'not given in the records'","'not shown':'not shown'")]
EXTRA_ES=[("estación de la Línea 1 del Metro, en obra","estación en construcción"),("'Estaciones de la Línea 1 del Metro, en obra ('","'Estaciones en construcción ('"),("'Solo Línea 1 del Metro ('","'Solo estaciones principales ('"),
 ("figura en las listas de parroquias de GCatholic para la Arquidiócesis de Caracas o la Diócesis de Petare (diciembre de 2026)","figura en la lista de iglesias de GCatholic para la Arquidiócesis de San Cristóbal de La Habana (diciembre de 2026)"),
 ("'no se muestra: los listados en línea no están verificados':'no aparece en los registros'","'no se muestra':'no se muestra'")]
def build(l):
    k=0 if l=='en' else 1
    s=open(R+('caracas/index.html' if l=='en' else 'caracas/es/index.html')).read()
    i=s.find("<script>\nconst OTHER=");j=s.find('\n',s.find('const DNES=',i))
    hd=("<script>\nconst OTHER='/havana/es/',OTHERL='Versión en español',DL='data/';\n" if l=='en' else "<script>\nconst OTHER='/havana/',OTHERL='English version',DL='../data/';\n")
    hd+=L(l,HS.DS_EN,HS.DS_ES)+'\n'
    hd+='const DNES='+json.dumps(HS.DNES,ensure_ascii=False)+',TRES='+json.dumps({"Catholic":"Católica","Orthodox and Eastern":"Ortodoxa y oriental","Protestant and evangelical":"Protestante y evangélica"},ensure_ascii=False)+',LGES='+json.dumps(LGES,ensure_ascii=False)+';'
    s=s[:i]+hd+s[j:]
    i=s.find('const MEAS=');j=s.find('};',i)+2
    s=s[:i]+L(l,HS.MEAS_EN,HS.MEAS_ES).strip()+s[j:]
    for nm in ('PLACED','PLN'):
        s=sub(s,getattr(CS,nm+'_'+l.upper()),getattr(HS,nm+'_'+l.upper()),nm)
    i=s.find('function findings(');j=s.find('/* ---------- views')
    s=s[:i]+open(B+'fa_'+l+'.js').read().strip()+'\n'+s[j:]
    for idx,new in HAPP.items():
        old=CAPP[idx][k]; s=sub(s,old,new[k],'app %d %s'%(idx,l))
    s=s.replace('<option value="ada">Metro Line 1 only</option>','<option value="ada">Metro Lines 1 to 4 only</option>').replace('<option value="ada">Solo Línea 1 del Metro</option>','<option value="ada">Solo Líneas 1 a 4 del Metro</option>')
    for idx,new in HBODY.items():
        old=CBODY[idx][k]; nw=new[k].replace('NALL',num(l,NALL)).replace('NRES',num(l,NRES))
        if 'NRES' in old or 'NALL' in old:
            rx=re.escape(old).replace('NRES',r'[\d.,]+').replace('NALL',r'[\d.,]+')
            if not re.search(rx,s): raise SystemExit('MISSING rx body %d %s'%(idx,l))
            s=re.sub(rx,lambda m:nw,s);continue
        s=sub(s,old,nw,'body %d %s'%(idx,l))
    # body 18 colour-by label
    s=re.sub(L(l,r'Colour the [\d,]+ areas with residents by',r'Colorear las [\d.,]+ zonas habitadas según'),L(l,f'Colour the {num(l,NRES)} areas with residents by',f'Colorear las {num(l,NRES)} zonas habitadas según'),s)
    for o,n in (EXTRA_EN if l=='en' else EXTRA_ES): s=sub(s,o,n,'extra '+l)
    N=len(D['cong']);nd=sum(1 for c in D['cong'] if c['ti'] in 'ag');nv=sum(1 for c in D['cong'] if c['ti']=='v');ns_=N-nd-nv
    if l=='en': nsc=f'<h1>Havana Churches and Havana Data</h1><p>A free, open map of {N:,} public churches with a source in Havana (La Habana province, 15 municipalities): {nd:,} from the Catholic church list (GCatholic), {ns_:,} from OpenStreetMap or Wikidata and {nv:,} from online listings only, across {NALL:,} small areas. Only Catholic churches and churches of denominations recognised in Cuba are shown, at public church buildings; house churches are never shown. Area colours show residents (a model dated the end of 2023, on ONEI figures), walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. The interactive map needs JavaScript. <a href="/havana/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p>'
    else: nsc=f'<h1>Iglesias de La Habana y datos de la ciudad</h1><p>Un mapa libre y gratuito de {num(l,N)} templos públicos con fuente en La Habana (provincia La Habana, 15 municipios): {num(l,nd)} de la lista de iglesias católicas (GCatholic), {num(l,ns_)} de OpenStreetMap o Wikidata y {num(l,nv)} solo de listados en línea, en {num(l,NALL)} zonas pequeñas. Solo se muestran iglesias católicas e iglesias de denominaciones reconocidas en Cuba, en templos públicos; nunca se muestran casas culto. Los colores muestran habitantes (un modelo con fecha de cierre de 2023, sobre cifras de la ONEI), acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. El mapa interactivo necesita JavaScript. <a href="/havana/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/caracas/es/">mapa de iglesias de Caracas</a> · <a href="/">ChurchMaps</a>. Hecho por Freddy Law.</p>'
    nsc+='<p class="seo-links"><a href="/havana/facts/">'+L(l,'Key facts','Datos clave')+'</a></p>'
    s=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+nsc+m.group(2),s,count=1,flags=re.S)
    s=s.replace('data-map="Caracas"','data-map="Havana"').replace("const LOC='es-VE'","const LOC='es-CU'")
    return s
if __name__=='__main__':
    import os;os.makedirs('/tmp/hv/site',exist_ok=True)
    for l in ('en','es'):
        s=build(l);open('/tmp/hv/site/page_'+l+'.html','w').write(s)
        bad=['Caracas','caracas','Petare','Venezuela','INE ','INE,','Censo 2011','Census 2011','2011','barrio','Barrio','parish','Parish','parroquia','Parroquia','Metro','Libertador','R4V','es-VE','Ávila','Chacao','Sucre','emigrants']
        print(l,len(s),'leftover:',[(w,s.count(w)) for w in bad if w in s])
