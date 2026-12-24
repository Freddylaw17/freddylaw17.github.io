# Build /lima/ (English) and /lima/es/ (Spanish) from the live Bogotá pages (same template).
import json,sys,re
sys.path.insert(0,'/tmp/li/build'); sys.path.append('/mnt/project-files/bogota-church-map/build')
import li_strings as LS
from churches import LANGS
BO={}; exec(open('/mnt/project-files/bogota-church-map/build/bo_strings.py').read(),BO)
S='/tmp/li/site/';B='/tmp/li/build/'
D=json.load(open('/tmp/li/work/D.json'))
NRES=sum(1 for f in D['nta']['features'] if f['properties']['res']);NALL=len(D['nta']['features'])
LGES={en:es for en,es,_ in LANGS}
def sub(s,old,new,what):
    if s.count(old)==0: raise SystemExit('MISSING in '+what+': '+old[:150])
    return s.replace(old,new)
A=BO['APP'];BD=BO['BODY']
# (index in Bogotá APP list, new EN, new ES)
APP=[
 (1,LS.PCT,LS.PCT),
 (4,"'Data: INEI (Censos Nacionales 2017 and 2025, poverty map 2018), OCHA HDX, Kontur, Archdiocese of Lima, Diocese of Lurín, GCatholic, Overture Maps (CDLA Permissive 2.0), © OpenStreetMap contributors (ODbL)'","'Datos: INEI (Censos Nacionales 2017 y 2025, mapa de pobreza 2018), OCHA HDX, Kontur, Arzobispado de Lima, Diócesis de Lurín, GCatholic, Overture Maps (CDLA Permissive 2.0), © colaboradores de OpenStreetMap (ODbL)'"),
 (6,"const SGB=[[-12.40,-77.17],[-11.78,-76.80]];","const SGB=[[-12.40,-77.17],[-11.78,-76.80]];"),
 (7,"maxBounds:[[-13.1,-77.8],[-11.0,-76.0]]","maxBounds:[[-13.1,-77.8],[-11.0,-76.0]]"),
 (8,'aria-label="Each dot is an area: first measure left to right, second measure bottom to top"','aria-label="Cada punto es una zona: primera medida de izquierda a derecha, segunda de abajo hacia arriba"'),
 (10,LS.PLACED_EN,LS.PLACED_ES),
 (11,LS.PLN_EN,LS.PLN_ES),
 (12,"[['#fd','Family'],['#ft','Evidence'],['#fb','District'],['#fl','Language'],['#fp','Placed']]","[['#fd','Familia'],['#ft','Fuente'],['#fb','Distrito'],['#fl','Idioma'],['#fp','Ubicación']]"),
 (14,"(S.unit=='bor'?'Districts: ':'Areas: ')","(S.unit=='bor'?'Distritos: ':'Zonas: ')"),
 (18,"(any?F.length.toLocaleString(LOC)+' of ':'')+D.cong.length.toLocaleString(LOC)+' churches with a source · ':'')+'churchmaps.org/lima · data '+DATA_DATE+' · ODbL · exported '","(any?F.length.toLocaleString(LOC)+' de ':'')+D.cong.length.toLocaleString(LOC)+' iglesias con fuente · ':'')+'churchmaps.org/lima/es · datos '+DATA_DATE+' · ODbL · exportado '"),
 (19,"a.download='lima_church_map.png'","a.download='lima_church_map.png'"),
 (35,"(S.unit!='nta'?' (areas only)':'')","(S.unit!='nta'?' (solo zonas)':'')"),
 (37,"+' areas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' districts</button>","+' zonas</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' distritos</button>"),
 (43,"'<div class=\"hint\">Click a colour to highlight areas; click again to clear. '+(S.unit=='nta'?'Eight equal groups of areas.':'District figures are residents-weighted means of their areas.')","'<div class=\"hint\">Haga clic en un color para resaltar zonas; otra vez para quitarlo. '+(S.unit=='nta'?'Ocho grupos iguales de zonas.':'Las cifras de los distritos son promedios de sus zonas ponderados por habitantes.')"),
 (44,None,None),
 (46,"<b>Dark outline:</b> areas in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its three parts. A place to look, not proof of a gap.","<b>Contorno oscuro:</b> zonas en el quinto más alto del índice de brecha en al menos el 95% de 1,000 ponderaciones al azar de sus tres partes. Un lugar para mirar, no una prueba de brecha."),
 (50,"encodeURIComponent('Lima')","encodeURIComponent('Lima')"),
 (51,"'<h3>Its area: '","'<h3>Su zona: '"),
 (53,"Attendance and finances are not shown. Peruvian churches do not publish them in an open register, and this map does not estimate them.","No se muestran asistencia ni finanzas. Las iglesias en el Perú no las publican en un registro abierto, y este mapa no las estima."),
 (54,"+' here · '+(md==null?'':fmt(S.m,md)+' in the middle area')+'<small>Source: '","+' aquí · '+(md==null?'':fmt(S.m,md)+' en la zona mediana')+'<small>Fuente: '"),
 (55,'<div class="tag">Area (hexagon \'','<div class="tag">Zona (hexágono \''),
 (56,"'<dl><dt>Residents, Census 2025 (shared out by grid)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','chg','pov','u15','o65','quech','cath','evan','norel'])+'</dl>'","'<dl><dt>Habitantes, Censo 2025 (repartidos por grilla)</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['dens','chg','pov','u15','o65','quech','cath','evan','norel'])+'</dl>'"),
 (57,"(a[3]=='c'?' (district average: withheld for this area)':'')","(a[3]=='c'?' (promedio del distrito: reservado para esta zona)':'')"),
 (58,"return (ks||['pov','beyond','ppc','chg'])","return (ks||['pov','beyond','ppc','chg'])"),
 (60,None,None),
 (61,'<button id="zoomnta">Zoom to this area</button>','<button id="zoomnta">Acercar a esta zona</button>'),
 (62,"'<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' parish list, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only, '+here.filter(o=>o.ti=='v').length+' online listing only)</h3>'","'<h3>En este mapa aquí: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' de listas de parroquias, '+here.filter(o=>o.ti=='s').length+' solo OpenStreetMap, '+here.filter(o=>o.ti=='v').length+' solo listado en línea)</h3>'"),
 (63,"Nothing collected here yet. That does not mean there is no church: many small congregations meet in homes, rented rooms and shop fronts.","Aún no hay nada recogido aquí. No quiere decir que no haya iglesia: muchas congregaciones pequeñas se reúnen en casas, locales alquilados y cocheras."),
 (64,"Residents: INEI, Census 2025 district total, shared out inside the district by the Kontur population grid, so the figure for one area is a model. Poverty, age, religion and Quechua or Aymara are district figures (INEI 2017 census and 2018 poverty map), the same for every area of the district. An area here is a hexagon about 400 m across, or the part of one inside a district, named after the nearest neighbourhood name on OpenStreetMap.","Habitantes: INEI, total del distrito en el Censo 2025, repartido dentro del distrito por la grilla de población de Kontur, así que la cifra de una zona es un modelo. Pobreza, edad, religión y quechua o aimara son cifras del distrito (Censo 2017 y mapa de pobreza 2018 del INEI), iguales para todas las zonas del distrito. Una zona aquí es un hexágono de unos 400 m de ancho, o la parte de uno dentro de un distrito, con el nombre del barrio más cercano en OpenStreetMap."),
 (65,"Few or no residents (fewer than 100 on the population grid): desert hills, farmland, the airport, the port, industry or parks.","Pocos o ningún habitante (menos de 100 en la grilla de población): cerros desérticos, chacras, el aeropuerto, el puerto, industria o parques."),
 (66,"const cols=[['n','Church'],['g','Family'],['dnx','Denomination or network'],['b','District'],['nt','Area'],['a','Address'],['ti','Evidence'],['p','Placed']]","const cols=[['n','Iglesia'],['g','Familia'],['dnx','Denominación o red'],['b','Distrito'],['nt','Zona'],['a','Dirección'],['ti','Fuente'],['p','Ubicación']]"),
 (69,"const h=['name','family','denomination_or_network','tradition','address','district','area','hex_code','languages','placed','evidence','website','latitude','longitude']","const h=['nombre','familia','denominacion_o_red','tradicion','direccion','distrito','zona','codigo_hexagono','idiomas','ubicacion','fuente','sitio_web','latitud','longitud']"),
 (71,"a.download='lima_churches.csv'","a.download='lima_churches.csv'"),
 (80,"'Metro Line 1 only ('","'Solo Línea 1 del Metro ('"),
]
def app_build(l):
    k=1 if l=='en' else 2
    a=open(S+'app_bo_'+l+'.js').read()
    a='\n'.join(a.split('\n')[3:])
    i=a.find('const MEAS=');j=a.find('};',i)+2
    a=a[:i]+(LS.MEAS_EN if l=='en' else LS.MEAS_ES).strip()+a[j:]
    for idx,en,es in APP:
        old=A[idx][k]; new=en if l=='en' else es
        if idx==44:
            new=old.replace('neighbourhoods','areas').replace('sectores','zonas')
        if idx==60:
            new=old.replace('homes in strata 1–2','poverty (district)').replace('estratos 1–2','pobreza (distrito)').replace('1.000 ponderaciones','1,000 ponderaciones').replace('menos de 1.000 habitantes','menos de 1,000 habitantes')
        a=sub(a,old,new,'app %d %s'%(idx,l))
    # TIS/TIL were part of PLACED in Bogotá; LS.PLACED_* already holds the Lima ones
    i=a.find("'<dl><dt>"+('Source' if l=='en' else 'Fuente')+"</dt>");mk="; not checked on the street</dd></dl>'+" if l=='en' else "; no verificada en la calle</dd></dl>'+"
    j=a.find(mk,i)+len(mk); assert i>0 and j>i
    a=a[:i]+(LS.CARD_EN if l=='en' else LS.CARD_ES).rstrip().rstrip()+a[j:]
    i=a.find('function findings(');j=a.find('/* ---------- views')
    a=a[:i]+open(B+'fa_'+l+'.js').read().strip()+'\n'+a[j:]
    if l=='es':
        a=sub(a,"const LOC='es-CO',LANG='es';","const LOC='es-PE',LANG='es';D.nta.features.forEach(f=>{f.properties.n=f.properties.n.replace(', outer area',', zona alejada')});D.cong.forEach(c=>{if(c.nt)c.nt=c.nt.replace(', outer area',', zona alejada');if(c.n=='Catholic chapel (no name on OpenStreetMap)')c.n='Capilla católica (sin nombre en OpenStreetMap)'});",'loc')
        a=re.sub(r'(?<![\d.])(\d{1,3})\.(\d{3})(?!\d)',r'\1,\2',a)
        for o,n in [('Los sectores más oscuros','Las zonas más oscuras'),('todas los sectores','todas las zonas'),('los sectores','las zonas'),('Los sectores','Las zonas'),('un sector','una zona'),('de sector','de zona'),('sectores','zonas'),("los '+Q2.hi.size+' zonas","las '+Q2.hi.size+' zonas")]: a=a.replace(o,n)
    else:
        a=a.replace('the neighbourhoods','the areas')
    # Bogotá Metro hs layer: keep code, no data
    head=("const OTHER='/lima/es/',OTHERL='Versión en español',DL='data/';\n" if l=='en' else "const OTHER='/lima/',OTHERL='English version',DL='../data/';\n")
    head+=(LS.DS_EN if l=='en' else LS.DS_ES)+'\n'
    head+='const DNES='+json.dumps(LS.DNES,ensure_ascii=False)+',TRES='+json.dumps({"Catholic":"Católica","Orthodox and Eastern":"Ortodoxa y oriental","Protestant and evangelical":"Protestante y evangélica"},ensure_ascii=False)+',LGES='+json.dumps(LGES,ensure_ascii=False)+';'
    return head+'\n'+a
BODY=[
 (0,'<h1 class="title">Lima Churches and <em>Lima Data</em> <span class="pv">Version 1.0</span></h1>','<h1 class="title">Iglesias de Lima <em>y datos de la ciudad</em> <span class="pv">Versión 1.0</span></h1>'),
 (1,'Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · Lima Metropolitana and Callao, 50 districts · a sourced directory with stated gaps · 23 December 2026 · <a href="/lima/es/" hreflang="es" lang="es">Español</a>','Hecho por <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · Lima Metropolitana y el Callao, 50 distritos · un directorio con fuentes y vacíos declarados · 23 de diciembre de 2026 · <a href="/lima/" hreflang="en" lang="en">English</a>'),
 (5,'<a class="uxcopy uxlang" id="uxlang" href="/lima/es/" hreflang="es" lang="es" data-short="ES" title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>','<a class="uxcopy uxlang" id="uxlang" href="/lima/" hreflang="en" lang="en" data-short="EN" title="View this map in English" aria-label="View this map in English">English</a><button type="button" class="uxcopy" id="uxcopy">Copiar<span class="lg"> enlace</span></button>'),
 (6,'<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from Catholic parish lists, <span id="ns"></span> from OpenStreetMap and <span id="nv"></span> from online listings only. Few dots in an area means "not collected", not "no church". Peru has no open register of non-Catholic churches. Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal churches, the Israelites of the New Universal Covenant and other non-mainstream groups are left out.</div>','<div class="notice" role="note"><b>Un directorio con fuentes, no un censo.</b> Se muestran <span id="ntot"></span> iglesias: <span id="nd"></span> de listas de parroquias católicas, <span id="ns"></span> de OpenStreetMap y <span id="nv"></span> solo de listados en línea. Pocos puntos en una zona quiere decir "no recogido", no "sin iglesia". El Perú no tiene un registro abierto de iglesias no católicas. Se dejan fuera los Testigos de Jehová, los mormones, las iglesias pentecostales unicitarias, los israelitas del Nuevo Pacto Universal y otros grupos no tradicionales.</div>'),
 (9,'<label class="lbl" for="ft">Evidence</label><select id="ft"><option value="">Any</option><option value="a">Catholic parish list</option><option value="s">OpenStreetMap only</option><option value="v">Online listing only</option></select>','<label class="lbl" for="ft">Fuente</label><select id="ft"><option value="">Cualquiera</option><option value="a">Lista de parroquias católicas</option><option value="s">Solo OpenStreetMap</option><option value="v">Solo listado en línea</option></select>'),
 (10,'<label class="lbl" for="fb">District</label>','<label class="lbl" for="fb">Distrito</label>'),
 (12,'<label class="lbl" for="fp">Placed</label><select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At a parish list point</option><option value="listing">At an online listing point</option></select>','<label class="lbl" for="fp">Ubicación</label><select id="fp"><option value="">Cualquiera</option><option value="building">En el edificio de la iglesia</option><option value="address">En un punto de la lista de parroquias</option><option value="listing">En un punto de listado en línea</option></select>'),
 (13,'placeholder="Church, area or district" aria-label="Find a church"','placeholder="Iglesia, zona o distrito" aria-label="Buscar una iglesia"'),
 (15,'<select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="b">Sort: district</option><option value="nt">Sort: area</option><option value="g">Sort: family</option></select>','<select id="sort" aria-label="Ordenar la lista"><option value="n">Orden: nombre</option><option value="b">Orden: distrito</option><option value="nt">Orden: zona</option><option value="g">Orden: familia</option></select>'),
 (16,'<span class="listkey">On each row: the church, its family and area, and the evidence for it (parish list, OpenStreetMap or an online listing). There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">En cada fila: la iglesia, su familia y su zona, y la evidencia (lista de parroquias, OpenStreetMap o un listado en línea). No hay clasificación: la asistencia y las cuentas no se publican.</span>'),
 (17,'<h2>Lima data: colour the areas</h2>','<h2>Datos de la ciudad: colorear las zonas</h2>'),
 (18,'<label class="lbl" for="wm">Colour the NRES areas with residents by</label>','<label class="lbl" for="wm">Colorear las NRES zonas habitadas según</label>'),
 (22,'<label class="lbl" for="wunit">Show figures for</label><select id="wunit"><option value="nta">NALL areas (hexagons in districts)</option><option value="bor">50 districts (residents-weighted)</option></select>','<label class="lbl" for="wunit">Mostrar cifras por</label><select id="wunit"><option value="nta">NALL zonas (hexágonos en distritos)</option><option value="bor">50 distritos (ponderados por habitantes)</option></select>'),
 (25,'<span>Outline the <span id="ncc"></span> areas that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at an area to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight: monetary poverty in the district (need), residents per church within a 15-minute walk, and district growth 2017–2025. Religion is counted only by district and only up to 2017, so the London “not Christian” part is left out and shown as its own layer. <a href="#" data-go="about">How the data is built</a></div>','<span>Marcar las <span id="ncc"></span> zonas que siguen en el quinto más alto del índice de brecha con casi cualquier ponderación</span></label><div class="hint">Pase el cursor sobre una zona para ver su nombre. Tóquela para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres con tres partes de igual peso: pobreza monetaria del distrito (necesidad), habitantes por iglesia a 15 minutos a pie y crecimiento del distrito 2017–2025. La religión solo se cuenta por distrito y hasta 2017, así que la parte “no cristianos” de Londres se deja fuera y se muestra como capa propia. <a href="#" data-go="about">Cómo se construyen los datos</a></div>'),
 (28,' District outlines',' Límites de los distritos'),
 (29,' District names (when zoomed in)',' Nombres de los distritos (al acercarse)'),
 (30,' Fade areas with few or no residents',' Atenuar las zonas con pocos o ningún habitante'),
 (32,' Metro Line 1, Metro Line 2 (first section) and the Metropolitano bus line',' Línea 1 del Metro, Línea 2 (primer tramo) y la línea del Metropolitano'),
 (33,'<label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All Metro stations</option><option value="ada">Metro Line 1 only</option></select>','<label class="lbl" for="xst">Estaciones</label><select id="xst"><option value="none">Ocultar estaciones</option><option value="all">Todas las estaciones del Metro</option><option value="ada">Solo Línea 1 del Metro</option></select>'),
 (34,'<div class="fld" hidden><label class="lbl" for="xnh">New stations</label><select id="xnh"><option value="">Hide new stations</option><option value="b">New stations</option></select></div>','<div class="fld" hidden><label class="lbl" for="xnh">Estaciones nuevas</label><select id="xnh"><option value="">Ocultar estaciones nuevas</option><option value="b">Estaciones nuevas</option></select></div>'),
 (35,'<div class="hint">Point at a station for its name. Sources: © OpenStreetMap contributors (Metro Lines 1 and 2, Metropolitano), December 2026. Metropolitano stops, feeder routes and bus corridors are not drawn.</div>','<div class="hint">Pase el cursor sobre una estación para ver su nombre. Fuentes: © colaboradores de OpenStreetMap (Líneas 1 y 2 del Metro, Metropolitano), diciembre de 2026. No se dibujan los paraderos del Metropolitano, las rutas alimentadoras ni los corredores de buses.</div>'),
 (36,'aria-label="Map of Lima areas and churches"','aria-label="Mapa de las zonas y las iglesias de Lima"'),
]
def body_build(l):
    k=1 if l=='en' else 2
    b=open(S+'body_bo_'+l+'.html').read()
    for idx,en,es in BODY:
        old=BD[idx][k]; new=(en if l=='en' else es).replace('NRES',f'{NRES:,}').replace('NALL',f'{NALL:,}')
        if l=='es' and idx==5: old=old.replace('Copiar enlace</button>','Copiar<span class="lg"> enlace</span></button>')
        if 'NRES' in old or 'NALL' in old:
            rx=re.escape(old).replace('NRES',r'[\d.,]+').replace('NALL',r'[\d.,]+')
            if not re.search(rx,b): raise SystemExit('MISSING rx body %d'%idx)
            b=re.sub(rx,lambda m:new,b); continue
        b=sub(b,old,new,'body %d %s'%(idx,l))
    N=len(D['cong']);nd=sum(1 for c in D['cong'] if c['ti'] in 'ag');nv=sum(1 for c in D['cong'] if c['ti']=='v');ns_=N-nd-nv
    if l=='en': ns=f'<h1>Lima Churches and Lima Data</h1><p>A free, open map of {N:,} churches with a public source in Lima Metropolitana and Callao (50 districts): {nd:,} from Catholic parish lists (Archdiocese of Lima, Diocese of Lurín, GCatholic), {ns_:,} from OpenStreetMap and {nv:,} from online listings only, across {NALL:,} small areas. Area colours show residents (Census 2025), poverty, religion in the 2017 census, growth, walking access to churches and a Church Presence Gap Index.</p><p>It is a sourced directory with stated gaps, not a census. Peru has no open register of non-Catholic churches. The interactive map needs JavaScript. <a href="/lima/es/" hreflang="es" lang="es">Versión en español</a></p><p>Also: <a href="/london/">London church map</a> · <a href="/">Church Maps home</a>. Made by Freddy Law.</p>'
    else: ns=f'<h1>Iglesias de Lima y datos de la ciudad</h1><p>Un mapa libre y gratuito de {N:,} iglesias con fuente pública en Lima Metropolitana y el Callao (50 distritos): {nd:,} de listas de parroquias católicas (Arzobispado de Lima, Diócesis de Lurín, GCatholic), {ns_:,} de OpenStreetMap y {nv:,} solo de listados en línea, en {NALL:,} zonas pequeñas. Los colores muestran habitantes (Censo 2025), pobreza, religión en el Censo 2017, crecimiento, acceso a pie a las iglesias y un índice de brecha de presencia de iglesias.</p><p>Es un directorio con fuentes y vacíos declarados, no un censo. El Perú no tiene un registro abierto de iglesias no católicas. El mapa interactivo necesita JavaScript. <a href="/lima/" hreflang="en" lang="en">English version</a></p><p>También: <a href="/bogota/es/">mapa de iglesias de Bogotá</a> · <a href="/">Church Maps</a>. Hecho por Freddy Law.</p>'
    if l=='es':
        for o,n in [('los sectores','las zonas'),('Los sectores','Las zonas'),('sector elegido','zona elegida'),('sectores','zonas')]: b=b.replace(o,n)
    else:
        b=b.replace('the neighbourhoods','the areas').replace('church or neighbourhood','church or area')
    ns+='<p class="seo-links"><a href="/lima/facts/">Key facts</a></p>'
    b=re.sub(r'(<noscript><div[^>]*>).*?(</div></noscript>)',lambda m:m.group(1)+ns+m.group(2),b,count=1,flags=re.S)
    return b
if __name__=='__main__':
    for l in ('en','es'):
        a=app_build(l);b=body_build(l)
        open(S+'app_'+l+'.js','w').write(a);open(S+'body_'+l+'.html','w').write(b)
        bad=['Bogot','Colombia','DANE','Catastro','IDECA','TransMi','strata','estrato','ocalidad','cadastral','catastral','Usme','Bosa','Suba','Kennedy','Engativ','Fontib','Soacha','UPZ','Secretar','Sumapaz','u20','o60','s12','s56','lowed','univ','noint','neighbourhood','sector','2018 census','Censo 2018']
        print(l,len(a),len(b),'leftover:',[(w,(a+b).count(w)) for w in bad if w in a+b])
