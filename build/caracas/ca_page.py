# Build /caracas/ (English) and /caracas/es/ (Spanish) from the live Lima pages (same template).
import json,sys,re,types
B='/tmp/ca/build/';R='/home/user/freddylaw17.github.io/';LB='/mnt/project-files/lima-church-map/build/'
sys.path.insert(0,B)
import ca_strings as CS
LS=types.ModuleType('LS');exec(open(LB+'li_strings.py').read(),LS.__dict__)
src=open(LB+'li_page.py').read();ns={'LS':LS}
exec(src[src.find('APP=['):src.find('def app_build')],ns);exec(src[src.find('BODY=['):src.find('def body_build')],ns)
LAPP=ns['APP'];LBODY=ns['BODY']
from churches import LANGS
D=json.load(open('/tmp/ca/work/D.json'))
NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features'])
LGES={en:es for en,es,_ in LANGS}
def sub(s,old,new,what):
    if s.count(old)==0: raise SystemExit('MISSING in '+what+': '+old[:160])
    return s.replace(old,new)
def L(l,en,es): return en if l=='en' else es
def num(l,n): return f'{n:,}' if l=='en' else f'{n:,}'.replace(',','.')
# new values for Lima APP entries, keyed by index
CAPP={
 1:(CS.PCT,CS.PCT),
 4:("'Data: INE (Census 2011), OCHA HDX, Kontur, R4V, GCatholic, Wikidata, Overture Maps (CDLA Permissive 2.0), © OpenStreetMap contributors (ODbL)'","'Datos: INE (Censo 2011), OCHA HDX, Kontur, R4V, GCatholic, Wikidata, Overture Maps (CDLA Permissive 2.0), © colaboradores de OpenStreetMap (ODbL)'"),
 6:("const SGB=[[10.37,-67.12],[10.57,-66.70]];",)*2,
 7:("maxBounds:[[10.0,-67.6],[10.9,-66.3]]",)*2,
 8:None,10:(CS.PLACED_EN,CS.PLACED_ES),11:(CS.PLN_EN,CS.PLN_ES),
 12:("[['#fd','Family'],['#ft','Evidence'],['#fb','Parish'],['#fl','Language'],['#fp','Placed']]","[['#fd','Familia'],['#ft','Fuente'],['#fb','Parroquia'],['#fl','Idioma'],['#fp','Ubicación']]"),
 14:("(S.unit=='bor'?'Parishes: ':'Areas: ')","(S.unit=='bor'?'Parroquias: ':'Zonas: ')"),
 18:("(any?F.length.toLocaleString(LOC)+' of ':'')+D.cong.length.toLocaleString(LOC)+' churches with a source · ':'')+'churchmaps.org/caracas · data '+DATA_DATE+' · ODbL · exported '","(any?F.length.toLocaleString(LOC)+' de ':'')+D.cong.length.toLocaleString(LOC)+' iglesias con fuente · ':'')+'churchmaps.org/caracas/es · datos '+DATA_DATE+' · ODbL · exportado '"),
 19:("a.download='caracas_church_map.png'",)*2,
 35:None,
 37:("+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' parishes</button>","+' zonas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' parroquias</button>"),
 43:("'<div class=\"hint\">Click a colour to highlight areas; click again to clear. '+(S.unit=='nta'?'Eight equal groups of areas.':'Parish figures are residents-weighted means of their areas.')","'<div class=\"hint\">Haga clic en un color para resaltar zonas; otra vez para quitarlo. '+(S.unit=='nta'?'Ocho grupos iguales de zonas.':'Las cifras de las parroquias son promedios de sus zonas ponderados por habitantes.')"),
 46:("<b>Dark outline:</b> areas in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its two parts. A place to look, not proof of a gap.","<b>Contorno oscuro:</b> zonas en el quinto más alto del índice de brecha en al menos el 95% de 1.000 ponderaciones al azar de sus dos partes. Un lugar para mirar, no una prueba de brecha."),
 50:("encodeURIComponent('Caracas')",)*2,
 53:("Attendance and finances are not shown. Venezuelan churches do not publish them in an open register, and this map does not estimate them.","No se muestran asistencia ni finanzas. Las iglesias en Venezuela no las publican en un registro abierto, y este mapa no las estima."),
 56:("'<dl><dt>Residents, 2026 model (Census 2011 parish shares)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','u15','o65'])+'</dl>'","'<dl><dt>Habitantes, modelo 2026 (pesos parroquiales del Censo 2011)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','u15','o65'])+'</dl>'"),
 57:("(a[3]=='c'?' (municipality figure)':'')","(a[3]=='c'?' (cifra del municipio)':'')"),
 58:("return (ks||['beyond','ppc'])",)*2,
 62:("'<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' parish list, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap or Wikidata only, '+here.filter(o=>o.ti=='v').length+' online listing only)</h3>'","'<h3>En este mapa aquí: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' de listas de parroquias, '+here.filter(o=>o.ti=='s').length+' solo OpenStreetMap o Wikidata, '+here.filter(o=>o.ti=='v').length+' solo listado en línea)</h3>'"),
 63:("Nothing collected here yet. That does not mean there is no church: many small congregations meet in homes, garages and rented rooms.","Aún no hay nada recogido aquí. No quiere decir que no haya iglesia: muchas congregaciones pequeñas se reúnen en casas, garajes y locales alquilados."),
 64:("Residents: a 2026 model. INE Census 2011 parish counts, scaled by one city-wide factor (0.86) to the Kontur population grid total for December 2026, then shared out inside the parish by that grid, so the figure for one area is a model. Venezuela has had no census since 2011 and millions have emigrated. Age is a municipality figure from the 2011 census, the same for every area of the municipality. An area here is a hexagon about 400 m across, or the part of one inside a parish, named after the nearest barrio or urbanización name on OpenStreetMap.","Habitantes: un modelo 2026. Cifras parroquiales del Censo 2011 del INE, ajustadas con un solo factor para toda la ciudad (0,86) al total de la cuadrícula de población de Kontur de diciembre de 2026, y repartidas dentro de la parroquia según esa cuadrícula, así que la cifra de una zona es un modelo. Venezuela no tiene censo desde 2011 y millones de personas han emigrado. La edad es una cifra del municipio en el Censo 2011, igual para todas las zonas del municipio. Una zona aquí es un hexágono de unos 400 m de ancho, o la parte de uno dentro de una parroquia, con el nombre del barrio o urbanización más cercano en OpenStreetMap."),
 65:("Few or no residents (fewer than 100 on the population grid): the Ávila mountain (Waraira Repano), parks, the forest of El Hatillo, industry or the airbase.","Pocos o ningún habitante (menos de 100 en la cuadrícula de población): el Ávila (Waraira Repano), parques, el bosque de El Hatillo, industria o la base aérea."),
 66:("const cols=[['n','Church'],['g','Family'],['dnx','Denomination or network'],['b','Parish'],['nt','Area'],['a','Address'],['ti','Evidence'],['p','Placed']]","const cols=[['n','Iglesia'],['g','Familia'],['dnx','Denominación o red'],['b','Parroquia'],['nt','Zona'],['a','Dirección'],['ti','Fuente'],['p','Ubicación']]"),
 69:("const h=['name','family','denomination_or_network','tradition','address','parish','area','hex_code','languages','placed','evidence','website','latitude','longitude']","const h=['nombre','familia','denominacion_o_red','tradicion','direccion','parroquia','zona','codigo_hexagono','idiomas','ubicacion','fuente','sitio_web','latitud','longitud']"),
 71:("a.download='caracas_churches.csv'",)*2,
 80:("'Metro Lines 1 to 4 only ('","'Solo Líneas 1 a 4 del Metro ('"),
}
CBODY={
 0:('<h1 class="title">Caracas Churches and <em>Caracas Data</em> <span class="pv">Version 1.0</span></h1>','<h1 class="title">Iglesias de Caracas <em>y datos de la ciudad</em> <span class="pv">Versión 1.0</span></h1>'),
 1:('Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · Caracas, 5 municipalities and 32 parishes · a sourced directory with stated gaps · 23 December 2026 · <a href="/caracas/es/" hreflang="es" lang="es">Español</a>','Hecho por <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · Caracas, 5 municipios y 32 parroquias · un directorio con fuentes y vacíos declarados · 23 de diciembre de 2026 · <a href="/caracas/" hreflang="en" lang="en">English</a>'),
 5:('<a class="uxcopy uxlang" id="uxlang" href="/caracas/es/" hreflang="es" lang="es" data-short="ES" title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>','<a class="uxcopy uxlang" id="uxlang" href="/caracas/" hreflang="en" lang="en" data-short="EN" title="View this map in English" aria-label="View this map in English">English</a><button type="button" class="uxcopy" id="uxcopy">Copiar<span class="lg"> enlace</span></button>'),
 6:('<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from Catholic parish lists, <span id="ns"></span> from OpenStreetMap or Wikidata and <span id="nv"></span> from online listings only. Few dots in an area means "not collected", not "no church": evangelical churches in the barrios are the least complete part. Venezuela has had no census since 2011 and millions have emigrated, so residents are a dated 2026 model. Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal churches, the Universal Church and other non-mainstream groups are left out.</div>','<div class="notice" role="note"><b>Un directorio con fuentes, no un censo.</b> Se muestran <span id="ntot"></span> iglesias: <span id="nd"></span> de listas de parroquias católicas, <span id="ns"></span> de OpenStreetMap o Wikidata y <span id="nv"></span> solo de listados en línea. Pocos puntos en una zona quiere decir "no recogido", no "sin iglesia": las iglesias evangélicas de los barrios son la parte menos completa. Venezuela no tiene censo desde 2011 y millones de personas han emigrado, así que los habitantes son un modelo con fecha de 2026. Se dejan fuera los Testigos de Jehová, los mormones, las iglesias pentecostales unicitarias, la Iglesia Universal y otros grupos no tradicionales.</div>'),
 9:('<label class="lbl" for="ft">Evidence</label><select id="ft"><option value="">Any</option><option value="a">Catholic parish list</option><option value="s">OpenStreetMap or Wikidata only</option><option value="v">Online listing only</option></select>','<label class="lbl" for="ft">Fuente</label><select id="ft"><option value="">Cualquiera</option><option value="a">Lista de parroquias católicas</option><option value="s">Solo OpenStreetMap o Wikidata</option><option value="v">Solo listado en línea</option></select>'),
 10:('<label class="lbl" for="fb">Parish</label>','<label class="lbl" for="fb">Parroquia</label>'),
 12:('<label class="lbl" for="fp">Placed</label><select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At a parish list point</option><option value="listing">At an online listing point</option></select>','<label class="lbl" for="fp">Ubicación</label><select id="fp"><option value="">Cualquiera</option><option value="building">En el edificio de la iglesia</option><option value="address">En un punto de la lista de parroquias</option><option value="listing">En un punto de listado en línea</option></select>'),
 13:('placeholder="Church, area or parish" aria-label="Find a church"','placeholder="Iglesia, zona o parroquia" aria-label="Buscar una iglesia"'),
 15:('<select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="b">Sort: parish</option><option value="nt">Sort: area</option><option value="g">Sort: family</option></select>','<select id="sort" aria-label="Ordenar la lista"><option value="n">Orden: nombre</option><option value="b">Orden: parroquia</option><option value="nt">Orden: zona</option><option value="g">Orden: familia</option></select>'),
 16:('<span class="listkey">On each row: the church, its family and area, and the evidence for it (parish list, OpenStreetMap, Wikidata or an online listing). There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">En cada fila: la iglesia, su familia y su zona, y la evidencia (lista de parroquias, OpenStreetMap, Wikidata o un listado en línea). No hay clasificación: la asistencia y las cuentas no se publican.</span>'),
 17:('<h2>Caracas data: colour the areas</h2>','<h2>Datos de la ciudad: colorear las zonas</h2>'),
 18:('<label class="lbl" for="wm">Colour the NRES areas with residents by</label>','<label class="lbl" for="wm">Colorear las NRES zonas habitadas según</label>'),
 22:('<label class="lbl" for="wunit">Show figures for</label><select id="wunit"><option value="nta">NALL areas (hexagons in parishes)</option><option value="bor">32 parishes (residents-weighted)</option></select>','<label class="lbl" for="wunit">Mostrar cifras por</label><select id="wunit"><option value="nta">NALL zonas (hexágonos en parroquias)</option><option value="bor">32 parroquias (ponderadas por habitantes)</option></select>'),
 25:('<span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map as far as Caracas data allows. Caracas has no open small-area figures for poverty, growth or religion since the 2011 census, so here the index has two parts of equal weight, both about access: residents per church within a 15-minute walk, and the number of residents with no listed church within that walk. <a href="#" data-go="about">How the data is built</a></div>','<span>Marcar las <span id="ncc"></span> zonas que siguen en el quinto más alto del índice de brecha con casi cualquier ponderación</span></label><div class="hint">Pase el cursor sobre una zona para ver su nombre. Tóquela para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres hasta donde lo permiten los datos de Caracas. Caracas no tiene cifras abiertas por zona pequeña de pobreza, crecimiento ni religión desde el censo de 2011, así que aquí el índice tiene dos partes de igual peso, ambas sobre el acceso: habitantes por iglesia a 15 minutos a pie, y número de habitantes sin ninguna iglesia de este mapa a esa distancia. <a href="#" data-go="about">Cómo se construyen los datos</a></div>'),
 28:(' Parish outlines',' Límites de las parroquias'),
 29:(' Parish names (when zoomed in)',' Nombres de las parroquias (al acercarse)'),
 32:(' Metro Lines 1 to 4, Metrocable, Cabletrén, Los Teques Metro, the Ezequiel Zamora railway and the BusCaracas lane',' Líneas 1 a 4 del Metro, Metrocable, Cabletrén, Metro Los Teques, el ferrocarril Ezequiel Zamora y el canal de BusCaracas'),
 33:('<label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All Metro stations</option><option value="ada">Metro Lines 1 to 4 only</option></select>','<label class="lbl" for="xst">Estaciones</label><select id="xst"><option value="none">Ocultar estaciones</option><option value="all">Todas las estaciones del Metro</option><option value="ada">Solo Líneas 1 a 4 del Metro</option></select>'),
 35:('<div class="hint">Point at a station for its name. Sources: © OpenStreetMap contributors, December 2026. Only stations inside Caracas are drawn. Bus routes and por puesto routes are not drawn.</div>','<div class="hint">Pase el cursor sobre una estación para ver su nombre. Fuentes: © colaboradores de OpenStreetMap, diciembre de 2026. Solo se dibujan las estaciones dentro de Caracas. No se dibujan las rutas de autobús ni de por puesto.</div>'),
 36:('aria-label="Map of Caracas areas and churches"','aria-label="Mapa de las zonas y las iglesias de Caracas"'),
}
def build(l):
    k=1 if l=='en' else 2
    s=open(R+('lima/index.html' if l=='en' else 'lima/es/index.html')).read()
    # app header
    i=s.find("<script>\nconst OTHER=");j=s.find('\n',s.find('const DNES=',i))
    hd=("<script>\nconst OTHER='/caracas/es/',OTHERL='Versión en español',DL='data/';\n" if l=='en' else "<script>\nconst OTHER='/caracas/',OTHERL='English version',DL='../data/';\n")
    hd+=L(l,CS.DS_EN,CS.DS_ES)+'\n'
    hd+='const DNES='+json.dumps(CS.DNES,ensure_ascii=False)+',TRES='+json.dumps({"Catholic":"Católica","Orthodox and Eastern":"Ortodoxa y oriental","Protestant and evangelical":"Protestante y evangélica"},ensure_ascii=False)+',LGES='+json.dumps(LGES,ensure_ascii=False)+';'
    s=s[:i]+hd+s[j:]
    i=s.find('const MEAS=');j=s.find('};',i)+2
    s=s[:i]+L(l,CS.MEAS_EN,CS.MEAS_ES).strip()+s[j:]
    for nm in ('PCT',):
        s=sub(s,getattr(LS,nm),getattr(CS,nm),nm)
    for nm in ('PLACED','PLN'):
        s=sub(s,getattr(LS,nm+'_'+l.upper()),getattr(CS,nm+'_'+l.upper()),nm)
    old=getattr(LS,'CARD_'+l.upper()).rstrip();assert old in s,'card'
    s=s.replace(old,getattr(CS,'CARD_'+l.upper()).rstrip())
    i=s.find('function findings(');j=s.find('/* ---------- views')
    s=s[:i]+open(B+'fa_'+l+'.js').read().strip()+'\n'+s[j:]
    for idx,en,es in LAPP:
        if idx in (1,10,11): continue
        if idx==44: continue
        if idx==60:
            o=L(l,"poverty (district) '+gr[3][0]+' · residents per church '+gr[3][1]+' · growth '+gr[3][2]+'","pobreza (distrito) '+gr[3][0]+' · habitantes por iglesia '+gr[3][1]+' · crecimiento '+gr[3][2]+'")
            if o not in s: print('parts line not found',l); continue
            s=s.replace(o,L(l,"residents per church '+gr[3][0]+' · residents beyond a walk '+gr[3][1]+'","habitantes por iglesia '+gr[3][0]+' · habitantes lejos a pie '+gr[3][1]+'"));continue
        old=en if l=='en' else es
        new=CAPP.get(idx,'KEEP')
        if new=='KEEP' or new is None: continue
        s=sub(s,old,new[k-1],'app %d %s'%(idx,l))
    if l=='es':
        s=sub(s,"const LOC='es-PE',LANG='es';","const LOC='es-VE',LANG='es';",'loc')
        for o,n in [("'50,000 o más'","'50.000 o más'"),("por cada 10,000 habitantes","por cada 10.000 habitantes"),("90% de 1,000 ponderaciones","90% de 1.000 ponderaciones")]: s=sub(s,o,n,'es num')
    for idx,en,es in LBODY:
        if idx not in CBODY: continue
        old=(en if l=='en' else es);new=CBODY[idx][k-1].replace('NALL',num(l,NALL)).replace('NRES',num(l,NRES))
        if 'NRES' in old or 'NALL' in old:
            rx=re.escape(old).replace('NRES',r'[\d.,]+').replace('NALL',r'[\d.,]+')
            if not re.search(rx,s): raise SystemExit('MISSING rx body %d %s'%(idx,l))
            s=re.sub(rx,lambda m:new,s);continue
        s=sub(s,old,new,'body %d %s'%(idx,l))
    N=len(D['cong']);nd=sum(1 for c in D['cong'] if c['ti'] in 'ag');nv=sum(1 for c in D['cong'] if c['ti']=='v');ns_=N-nd-nv
    if l=='en': nsc=f'<h1>Caracas Churches and Caracas Data</h1><p>A free, open map of {N:,} churches with a public source in Caracas (the five municipalities of the Distrito Metropolitano: Libertador, Chacao, Baruta, El Hatillo and Sucre, 32 parishes): {nd:,} from Catholic parish lists (GCatholic), {ns_:,} from OpenStreetMap or Wikidata and {nv:,} from online listings only, across {NALL:,} small areas. Area colours show residents (a 2026 model on Census 2011 parish shares), walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. Venezuela has no open register of non-Catholic churches with addresses. The interactive map needs JavaScript. <a href="/caracas/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">ChurchMaps home</a>. Made by Freddy Law.</p>'
    else: nsc=f'<h1>Iglesias de Caracas y datos de la ciudad</h1><p>Un mapa libre y gratuito de {num(l,N)} iglesias con fuente pública en Caracas (los cinco municipios del Distrito Metropolitano: Libertador, Chacao, Baruta, El Hatillo y Sucre, 32 parroquias): {num(l,nd)} de listas de parroquias católicas (GCatholic), {num(l,ns_)} de OpenStreetMap o Wikidata y {num(l,nv)} solo de listados en línea, en {num(l,NALL)} zonas pequeñas. Los colores muestran habitantes (un modelo 2026 sobre los pesos parroquiales del Censo 2011), acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. Venezuela no tiene un registro abierto de iglesias no católicas con direcciones. El mapa interactivo necesita JavaScript. <a href="/caracas/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/bogota/es/">mapa de iglesias de Bogotá</a> · <a href="/">ChurchMaps</a>. Hecho por Freddy Law.</p>'
    nsc+='<p class="seo-links"><a href="/caracas/facts/">'+L(l,'Key facts','Datos clave')+'</a></p>'
    s=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+nsc+m.group(2),s,count=1,flags=re.S)
    s=s.replace('data-map="Lima"','data-map="Caracas"')
    return s
if __name__=='__main__':
    for l in ('en','es'):
        s=build(l);open('/tmp/ca/site/page_'+l+'.html','w').write(s)
        bad=['Lima','Callao','INEI','Perú','Peru','Lurín','Metropolitano','Quechua','quechua','distrito','District','district','2017','2025','pov','quech','chg','cath','evan','norel','es-PE','Arzobispado','Archdiocese of Lima','Chosica','Carabayllo','pobreza','poverty','growth','crecimiento']
        print(l,len(s),'leftover:',[(w,s.count(w)) for w in bad if w in s])
