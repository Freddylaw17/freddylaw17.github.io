# Bogotá strings: start from the Mexico City triples (Paris text, EN, ES) and override what differs.
import sys,re
sys.path.insert(0,'/tmp/bo/build')
import mx_strings as MX
MEAS_EN=r"""const MEAS={none:['No colour (plain map)'],
 gap:['Church Presence Gap Index (0–100)','','Three parts, each ranked 0–100 across the '+D.gap.n.toLocaleString(LOC)+' neighbourhoods with 1,000 or more residents, then averaged: homes in socio-economic strata 1–2, residents per church within a 15-minute walk, and growth in built floor area 2018–2026. Higher = a larger gap. Tap a neighbourhood for its rank range','Church Presence Gap Index'],
 ppc:['Residents per church within a 15-minute walk','','Two-step floating catchment: about 1,200 m on foot, taken as 910 m in a straight line (street-network detour 1.319, measured on OpenStreetMap). Residents placed on their census blocks. Above 50,000 means few residents can reach any church','Churches and access'],
 beyond:['Residents with no listed church within a 15-minute walk, %','%','About 1,200 m on foot (910 m in a straight line), from census blocks to churches on this map','Churches and access'],
 ch:['Churches on this map per 10,000 residents','','Churches placed in the neighbourhood, 2018 census residents. Read it with the walk measures: neighbourhoods are small','Churches and access'],
 pop:['Residents (2018 census)','','DANE, National Population and Housing Census 2018 (people counted), by city block','People'],
 dens:['Residents per hectare',' per ha','DANE, Census 2018 residents over the area of the cadastral sector','People'],
 u20:['Aged under 20','%','DANE, Census 2018','People'],o60:['Aged 60 or over','%','DANE, Census 2018','People'],
 s12:['Homes in socio-economic strata 1–2','%','DANE, Census 2018: occupied homes by the electricity-bill stratum (estrato 1 = lowest, 6 = highest). The first part of the Gap Index','Need'],
 s56:['Homes in socio-economic strata 5–6','%','DANE, Census 2018: occupied homes by the electricity-bill stratum','Need'],
 lowed:['Adults whose highest schooling is primary or none','%','DANE, Census 2018, residents with a recorded level of schooling','Need'],
 univ:['Adults with higher education','%','DANE, Census 2018: technical, university or postgraduate','Need'],
 noint:['Homes without internet','%','DANE, Census 2018, occupied homes','Need'],
 chg:['Built floor area, change 2018–2026','%','Catastro Distrital (UAECD), built area by block, 1 January 2018 against 1 January 2026. A sign of new homes and other building, not a count of people. Blank where less than 20,000 m² was built in 2018','Housing and growth']};
"""
MEAS_ES=r"""const MEAS={none:['Sin color (mapa simple)'],
 gap:['Índice de brecha de presencia de iglesias (0–100)','','Tres partes, cada una clasificada de 0 a 100 entre los '+D.gap.n.toLocaleString(LOC)+' sectores con 1.000 habitantes o más, y luego promediadas: hogares en estratos 1–2, habitantes por iglesia a 15 minutos a pie, y crecimiento del área construida 2018–2026. Más alto = brecha mayor. Toque un sector para ver su rango de posiciones','Índice de brecha de presencia de iglesias'],
 ppc:['Habitantes por iglesia a 15 minutos a pie','','Área de captación flotante en dos pasos: unos 1.200 m a pie, tomados como 910 m en línea recta (rodeo de la red de calles 1,319, medido en OpenStreetMap). Habitantes ubicados en sus manzanas. Más de 50.000 significa que pocos habitantes llegan a alguna iglesia','Iglesias y acceso'],
 beyond:['Habitantes sin ninguna iglesia de este mapa a 15 minutos a pie, %','%','Unos 1.200 m a pie (910 m en línea recta), de las manzanas a las iglesias de este mapa','Iglesias y acceso'],
 ch:['Iglesias de este mapa por cada 10.000 habitantes','','Iglesias ubicadas en el sector, habitantes del Censo 2018. Léalo junto con las medidas a pie: los sectores son pequeños','Iglesias y acceso'],
 pop:['Habitantes (Censo 2018)','','DANE, Censo Nacional de Población y Vivienda 2018 (personas efectivamente censadas), por manzana','Población'],
 dens:['Habitantes por hectárea',' por ha','DANE, habitantes del Censo 2018 sobre el área del sector catastral','Población'],
 u20:['Menores de 20 años','%','DANE, Censo 2018','Población'],o60:['De 60 años o más','%','DANE, Censo 2018','Población'],
 s12:['Hogares en estratos 1–2','%','DANE, Censo 2018: viviendas ocupadas según el estrato de la factura de energía (1 = más bajo, 6 = más alto). Primera parte del índice de brecha','Necesidad'],
 s56:['Hogares en estratos 5–6','%','DANE, Censo 2018: viviendas ocupadas según el estrato de la factura de energía','Necesidad'],
 lowed:['Adultos con primaria o sin estudios como máximo nivel','%','DANE, Censo 2018, personas con nivel educativo registrado','Necesidad'],
 univ:['Adultos con educación superior','%','DANE, Censo 2018: técnica, universitaria o posgrado','Necesidad'],
 noint:['Viviendas sin internet','%','DANE, Censo 2018, viviendas ocupadas','Necesidad'],
 chg:['Área construida, cambio 2018–2026','%','Catastro Distrital (UAECD), área construida por manzana, 1 de enero de 2018 frente a 1 de enero de 2026. Señal de vivienda nueva y otras obras, no un conteo de personas. En blanco donde había menos de 20.000 m² construidos en 2018','Vivienda y crecimiento']};
"""
PCT="const PCT=new Set(['beyond','u20','o60','s12','s56','lowed','univ','noint','chg'])"
TI_EN="const TIS={a:'Archdiocese',g:'City data',s:'OpenStreetMap',v:'Listing'},TIL={a:'Archdiocese of Bogotá directory',g:'District register or city place names',s:'OpenStreetMap only',v:'online listing only (Overture Maps)'};"
TI_ES="const TIS={a:'Arquidiócesis',g:'Datos del Distrito',s:'OpenStreetMap',v:'Listado'},TIL={a:'Directorio de la Arquidiócesis de Bogotá',g:'Registro distrital o nombres geográficos de la ciudad',s:'Solo OpenStreetMap',v:'Solo listado en línea (Overture Maps)'};"
CNT="$('#ntot').textContent=D.cong.length.toLocaleString(LOC);$('#nd').textContent=D.cong.filter(c=>c.ti=='a'||c.ti=='g').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString(LOC);$('#nv').textContent=D.cong.filter(c=>c.ti=='v').length.toLocaleString(LOC);"
O={}  # Paris text -> (EN, ES)
def o(p,en,es): O[p]=(en,es)
P=MX.APP
o(P[0][0],"const LOC='en-GB',LANG='en';D.cong.forEach(c=>{c.dnx=c.dn});const DEN=Object.fromEntries(D.fam.map(",
  "const LOC='es-CO',LANG='es';D.cong.forEach(c=>{c.fm=c.ff;c.t=TRES[c.t]||c.t;c.dnx=DNES[c.dn]||c.dn;c.lt=(c.lt||[]).map(l=>LGES[l]||l)});const DEN=Object.fromEntries(D.fames.map(")
o(P[1][0],PCT,PCT)
o(P[2][0],"const fmt=(k,v)=>v==null?(k=='ppc'?'no listed church within a 15-minute walk':'no figure'):k=='dens'?N0.format(v)+' per ha':k=='pop'",
  "const fmt=(k,v)=>v==null?(k=='ppc'?'ninguna iglesia a 15 minutos a pie':'sin dato'):k=='dens'?N0.format(v)+' por ha':k=='pop'")
o(P[3][0],"(v>=50000?'50,000 or more':","(v>=50000?'50.000 o más':")
o(P[4][0],"'Data: DANE (Census 2018, MGN), Catastro Distrital and IDECA, Secretaría Distrital de Gobierno, Archdiocese of Bogotá, Overture Maps (CDLA Permissive 2.0), © OpenStreetMap contributors (ODbL)'",
  "'Datos: DANE (Censo 2018, MGN), Catastro Distrital e IDECA, Secretaría Distrital de Gobierno, Arquidiócesis de Bogotá, Overture Maps (CDLA Permissive 2.0), © colaboradores de OpenStreetMap (ODbL)'")
o(P[6][0],"const SGB=[[4.47,-74.22],[4.83,-74.01]];","const SGB=[[4.47,-74.22],[4.83,-74.01]];")
o(P[7][0],"maxBounds:[[3.55,-74.75],[5.0,-73.75]]","maxBounds:[[3.55,-74.75],[5.0,-73.75]]")
o(P[10][0],"const PLACED={building:'at the church building, as mapped on OpenStreetMap.',address:'at its address in the Archdiocese directory or the District register, found on the city’s address plates (Catastro) or the register’s own map point.',point:'at the point given in the city’s official data (IDECA place names).',listing:'at the point given by an online business listing (Overture Maps). The listing’s address is not shown, because it is not checked.',area:'at the centre of its neighbourhood, because the listed address is a flat or office floor and is not shown.',none:'not placed on the map.'};"+TI_EN,
  "const PLACED={building:'en el edificio de la iglesia, tal como está en OpenStreetMap.',address:'en su dirección del directorio de la Arquidiócesis o del registro distrital, ubicada con las placas domiciliarias del Catastro o con el punto del propio registro.',point:'en el punto que dan los datos oficiales de la ciudad (nombres geográficos de IDECA).',listing:'en el punto de un listado comercial en línea (Overture Maps). La dirección del listado no se muestra, porque no está verificada.',area:'en el centro de su sector, porque la dirección registrada es un apartamento u oficina y no se muestra.',none:'no ubicada en el mapa.'};"+TI_ES)
o(P[11][0],"const PLN={building:'church building',address:'listed address',point:'city data point',listing:'online listing point',area:'neighbourhood centre (flat address withheld)',none:'not placed'},TITLE='Bogotá Churches and Bogotá Data';",
  "const PLN={building:'edificio de la iglesia',address:'dirección registrada',point:'punto de datos del Distrito',listing:'punto de listado en línea',area:'centro del sector (apartamento no mostrado)',none:'no ubicada'},TITLE='Iglesias de Bogotá y datos de la ciudad';")
o(P[12][0],"[['#fd','Family'],['#ft','Evidence'],['#fb','Localidad'],['#fl','Language'],['#fp','Placed']]","[['#fd','Familia'],['#ft','Fuente'],['#fb','Localidad'],['#fl','Idioma'],['#fp','Ubicación']]")
o(P[14][0],"(S.unit=='bor'?'Localidades: ':'Neighbourhoods: ')","(S.unit=='bor'?'Localidades: ':'Sectores: ')")
o(P[18][0],"(any?F.length.toLocaleString(LOC)+' of ':'')+D.cong.length.toLocaleString(LOC)+' churches with a source · ':'')+'churchmaps.org/bogota · data '+DATA_DATE+' · ODbL · exported '",
  "(any?F.length.toLocaleString(LOC)+' de ':'')+D.cong.length.toLocaleString(LOC)+' iglesias con fuente · ':'')+'churchmaps.org/bogota/es · datos '+DATA_DATE+' · ODbL · exportado '")
o(P[19][0],"a.download='bogota_church_map.png'","a.download='mapa_iglesias_bogota.png'")
rp=lambda i,en,es:o(P[i][0],en,es)
rp(24,"TIS[c.ti]","TIS[c.ti]")

rp(37,"+' neighbourhoods</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' localidades</button>","+' sectores</button><button data-u=\"bor\" aria-pressed=\"'+(S.unit=='bor')+'\">'+BORO.length+' localidades</button>")
rp(43,"'<div class=\"hint\">Click a colour to highlight areas; click again to clear. '+(S.unit=='nta'?'Eight equal groups of neighbourhoods.':'Localidad figures are residents-weighted means of their neighbourhoods.')",
 "'<div class=\"hint\">Haga clic en un color para resaltar sectores; otra vez para quitarlo. '+(S.unit=='nta'?'Ocho grupos iguales de sectores.':'Las cifras de las localidades son promedios de sus sectores ponderados por habitantes.')")
rp(46,"<b>Dark outline:</b> neighbourhoods in the top fifth of the Gap Index under at least 95% of 1,000 random weightings of its three parts. A place to look, not proof of a gap.",
 "<b>Contorno oscuro:</b> sectores en el quinto más alto del índice de brecha en al menos el 95% de 1.000 ponderaciones al azar de sus tres partes. Un lugar para mirar, no una prueba de brecha.")
rp(50,"encodeURIComponent('Bogotá')","encodeURIComponent('Bogotá')")
rp(53,"Attendance and finances are not shown. Colombian churches do not publish them in an open register, and this map does not estimate them.","No se muestran asistencia ni finanzas. Las iglesias en Colombia no las publican en un registro abierto, y este mapa no las estima.")
rp(55,"<div class=\"tag\">Neighbourhood (cadastral sector '","<div class=\"tag\">Sector catastral ('")
rp(56,"'<dl><dt>Residents, 2018 census</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','dens','u20','o60','s12','s56','lowed','univ','noint'])+'</dl>'",
 "'<dl><dt>Habitantes, Censo 2018</dt><dd>'+fmt('pop',n.m.pop[0])+'</dd>'+ntaRows(n,['chg','dens','u20','o60','s12','s56','lowed','univ','noint'])+'</dl>'")
rp(57,"(a[3]=='c'?' (localidad average: withheld for this neighbourhood)':'')","(a[3]=='c'?' (promedio de la localidad: reservado para este sector)':'')")
rp(58,"return (ks||['s12','beyond','ppc','chg'])","return (ks||['s12','beyond','ppc','chg'])")
rp(59,MX.APP[59][1],MX.APP[59][2].replace('10,000','10.000'))
rp(60,MX.APP[60][0].replace("poverty '","homes in strata 1–2 '"),
 MX.APP[60][2].replace("sin religión u otra fe '+gr[3][0]+' · menor escolaridad '+gr[3][1]+' · habitantes por iglesia '+gr[3][2]+' · crecimiento '+gr[3][3]","estratos 1–2 '+gr[3][0]+' · habitantes por iglesia '+gr[3][1]+' · crecimiento '+gr[3][2]").replace('1,000','1.000'))
rp(62,"'<h3>On this map here: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' Archdiocese, '+here.filter(o=>o.ti=='g').length+' city data, '+here.filter(o=>o.ti=='s').length+' OpenStreetMap only, '+here.filter(o=>o.ti=='v').length+' online listing only)</h3>'",
 "'<h3>En este mapa aquí: '+here.length+' ('+here.filter(o=>o.ti=='a').length+' de la Arquidiócesis, '+here.filter(o=>o.ti=='g').length+' de datos del Distrito, '+here.filter(o=>o.ti=='s').length+' solo OpenStreetMap, '+here.filter(o=>o.ti=='v').length+' solo listado en línea)</h3>'")
rp(64,"Residents, strata, schooling and internet: DANE, National Population and Housing Census 2018. A neighbourhood here is a cadastral sector of Catastro Distrital (about 7,000 residents on average), named as the city names it; most are one barrio or a group of barrios.",
 "Habitantes, estratos, educación e internet: DANE, Censo Nacional de Población y Vivienda 2018. Un sector aquí es un sector catastral del Catastro Distrital (unos 7.000 habitantes en promedio), con el nombre que le da la ciudad; la mayoría son un barrio o un grupo de barrios.")
rp(65,"Few or no residents (fewer than 100 at the 2018 census): parks, wetlands, the airport, industry, offices or rural land.","Pocos o ningún habitante (menos de 100 en el Censo 2018): parques, humedales, el aeropuerto, industria, oficinas o suelo rural.")
rp(66,"const cols=[['n','Church'],['g','Family'],['dnx','Denomination or network'],['b','Localidad'],['nt','Neighbourhood'],['a','Address'],['ti','Evidence'],['p','Placed']]","const cols=[['n','Iglesia'],['g','Familia'],['dnx','Denominación o red'],['b','Localidad'],['nt','Sector'],['a','Dirección'],['ti','Fuente'],['p','Ubicación']]")
rp(67,"TIL[c.ti]:k=='p'","TIL[c.ti]:k=='p'")
rp(69,"const h=['name','family','denomination_or_network','tradition','address','localidad','neighbourhood','sector_code','languages','placed','evidence','website','latitude','longitude']","const h=['nombre','familia','denominacion_o_red','tradicion','direccion','localidad','sector','codigo_sector','idiomas','ubicacion','fuente','sitio_web','latitud','longitud']")
rp(70,"[c.n,c.fm,c.dnx,c.t,c.a,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],TIL[c.ti],c.w","[c.n,c.fm,c.dnx,c.t,c.a,c.b,c.nt,c.ni,c.L.join('; '),PLN[c.p],TIL[c.ti],c.w")
rp(71,"a.download='bogota_churches.csv'","a.download='iglesias_bogota.csv'")
rp(80,"'TransMilenio only ('","'Solo TransMilenio ('")
EXTRA=[
("$('#ntot').textContent=D.cong.length.toLocaleString(LOC);$('#nd').textContent=D.cong.filter(c=>c.ti=='d').length.toLocaleString(LOC);$('#ns').textContent=D.cong.filter(c=>c.ti=='s').length.toLocaleString(LOC);",CNT,CNT),
("if(['d','s'].includes(p.get('t')))S.tier=p.get('t');","if(['a','g','s','v'].includes(p.get('t')))S.tier=p.get('t');","if(['a','g','s','v'].includes(p.get('t')))S.tier=p.get('t');"),
("'New stations, works under way ('","'Metro Line 1 stations, works under way ('","'Estaciones de la Línea 1 del Metro, en obra ('"),
("</i>new station, works under way</span>","</i>Metro Line 1 station, works under way</span>","</i>estación de la Línea 1 del Metro, en obra</span>"),
]
def gen_en(s):
    for a,b in [('mexico-city','bogota'),('mexico_city','bogota'),('Mexico City','Bogotá'),('alcaldías','localidades'),('Alcaldía','Localidad'),('alcaldía','localidad'),('INEGI DENUE','city data')]: s=s.replace(a,b)
    return s
def gen_es(s):
    s=s.replace('Las zonas más oscuras','Los sectores más oscuros').replace('las '+"'+Q2.hi.size+'"+' zonas',"los '+Q2.hi.size+' sectores")
    for a,b in [('/mexico-city/es','/bogota/es'),('/mexico-city/','/bogota/'),('Ciudad de México','Bogotá'),('alcaldías','localidades'),('Alcaldía','Localidad'),('alcaldía','localidad'),('las zonas','los sectores'),('Las zonas','Los sectores'),('una zona','un sector'),('Una zona','Un sector'),('esta zona','este sector'),('la zona mediana','el sector mediano'),('todas las zonas','todos los sectores'),('zonas','sectores'),('Zonas','Sectores'),('zona','sector'),('Zona','Sector'),('Los sectores más oscuras','Los sectores más oscuros'),('de las sectores','de los sectores'),('cuando las sectores','cuando los sectores'),('cuando los sectores tienen color','cuando los sectores tienen color'),('1,000','1.000'),('10,000','10.000'),('50,000','50.000')]: s=s.replace(a,b)
    return s
APP=[]
for t in MX.APP:
    if t[0] in O: APP.append((t[0],)+O[t[0]])
    else: APP.append((t[0],gen_en(t[1]),gen_es(t[2])))
APP+=EXTRA
CARD_EN=r"""'<dl><dt>Source</dt><dd>'+esc(TIL[c.ti])+(c.sr.length>1?' (also: '+c.sr.split('').filter(x=>x!=c.sr[0]).map(x=>SRN[x]).join(', ')+')':'')+'</dd><dt>Denomination or network</dt><dd>'+esc(c.dnx||'not found')+(c.ds?'<br><small>From: '+esc(DS[c.ds]||'')+'</small>':'')+'</dd><dt>Tradition</dt><dd>'+esc(c.t)+'</dd><dt>Address</dt><dd>'+esc(c.a||(c.p=='area'?'not shown: the listed address is a flat or office floor':c.ti=='v'?'not shown: online listings are not checked':'not given in the records'))+'</dd><dt>Area</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'not placed')+'</dd>'+(c.L.length?'<dt>Language or community</dt><dd>'+esc(c.L.join(', '))+'<br><small>From the name. A name shows which community a church names itself for, not the language of every service.</small></dd>':'')+
  '<dt>Placed</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidence</dt><dd>'+(c.ti=='a'?'listed as a parish in the parish directory of the Archdiocese of Bogotá (December 2026)':c.ti=='g'?'in the District register of religious organisations (Secretaría Distrital de Gobierno) or the city’s official place names (IDECA)':c.ti=='s'?'mapped on OpenStreetMap as a Christian place of worship':'found only in an online business listing (Overture Maps, December 2026), filtered by its confidence score and church name. It may have moved or closed')+(c.p=='building'&&c.ti!='s'?', matched to the church building on OpenStreetMap':'')+'; not checked on the street</dd></dl>'+
  """
CARD_ES=r"""'<dl><dt>Fuente</dt><dd>'+esc(TIL[c.ti])+(c.sr.length>1?' (también: '+c.sr.split('').filter(x=>x!=c.sr[0]).map(x=>SRN[x]).join(', ')+')':'')+'</dd><dt>Denominación o red</dt><dd>'+esc(c.dnx||'no encontrada')+(c.ds?'<br><small>Según: '+esc(DS[c.ds]||'')+'</small>':'')+'</dd><dt>Tradición</dt><dd>'+esc(c.t)+'</dd><dt>Dirección</dt><dd>'+esc(c.a||(c.p=='area'?'no se muestra: la dirección registrada es un apartamento u oficina':c.ti=='v'?'no se muestra: los listados en línea no están verificados':'no aparece en los registros'))+'</dd><dt>Sector</dt><dd>'+(c.nt?esc(c.nt)+', '+esc(c.b):'no ubicada')+'</dd>'+(c.L.length?'<dt>Idioma o comunidad</dt><dd>'+esc(c.L.join(', '))+'<br><small>Según el nombre. El nombre indica la comunidad que la iglesia nombra, no el idioma de cada culto.</small></dd>':'')+
  '<dt>Ubicación</dt><dd>'+(PLACED[c.p]||'')+'</dd><dt>Evidencia</dt><dd>'+(c.ti=='a'?'figura como parroquia en el directorio de parroquias de la Arquidiócesis de Bogotá (diciembre de 2026)':c.ti=='g'?'en el registro distrital de organizaciones religiosas (Secretaría Distrital de Gobierno) o en los nombres geográficos oficiales de la ciudad (IDECA)':c.ti=='s'?'marcada en OpenStreetMap como lugar de culto cristiano':'solo aparece en un listado comercial en línea (Overture Maps, diciembre de 2026), filtrado por su nivel de confianza y su nombre de iglesia. Puede haberse mudado o cerrado')+(c.p=='building'&&c.ti!='s'?', unida al edificio de la iglesia en OpenStreetMap':'')+'; no verificada en la calle</dd></dl>'+
  """
DS_EN="const DS={a:'the Archdiocese of Bogotá parish directory',r:'the District register of religious organisations',n:'the church’s name',t:'territory: the Catholic diocese that covers the localidad',w:'the church’s own website',o:'OpenStreetMap tag'},SRN={A:'Archdiocese directory',R:'District register',O:'OpenStreetMap',I:'IDECA place names',V:'online listing'};"
DS_ES="const DS={a:'el directorio de parroquias de la Arquidiócesis de Bogotá',r:'el registro distrital de organizaciones religiosas',n:'el nombre de la iglesia',t:'territorio: la diócesis católica que abarca la localidad',w:'el sitio web de la iglesia',o:'etiqueta de OpenStreetMap'},SRN={A:'directorio de la Arquidiócesis',R:'registro distrital',O:'OpenStreetMap',I:'nombres geográficos de IDECA',V:'listado en línea'};"
B=MX.BODY
OB={}
def ob(i,en,es): OB[B[i][0]]=(en,es)
ob(0,'<h1 class="title">Bogotá Churches and <em>Bogotá Data</em> <span class="pv">Version 1.0</span></h1>','<h1 class="title">Iglesias de Bogotá <em>y datos de la ciudad</em> <span class="pv">Versión 1.0</span></h1>')
ob(1,'Made by <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · the 20 localidades of Bogotá · a sourced directory with stated gaps · 23 December 2026 · <a href="/bogota/es/" hreflang="es" lang="es">Español</a>',
 'Hecho por <a href="https://linktr.ee/freddylaw" target="_blank" rel="noopener">Freddy Law</a> · las 20 localidades de Bogotá · un directorio con fuentes y vacíos declarados · 23 de diciembre de 2026 · <a href="/bogota/" hreflang="en" lang="en">English</a>')
ob(5,'<a class="uxcopy uxlang" id="uxlang" href="/bogota/es/" hreflang="es" lang="es" data-short="ES" title="Ver este mapa en español" aria-label="Ver este mapa en español">Español</a><button type="button" class="uxcopy" id="uxcopy">Copy link</button>',
 '<a class="uxcopy uxlang" id="uxlang" href="/bogota/" hreflang="en" lang="en" data-short="EN" title="View this map in English" aria-label="View this map in English">English</a><button type="button" class="uxcopy" id="uxcopy">Copiar enlace</button>')
ob(6,'<div class="notice" role="note"><b>A sourced directory, not a census.</b> <span id="ntot"></span> churches are shown: <span id="nd"></span> from the Archdiocese or city data, <span id="ns"></span> from OpenStreetMap and <span id="nv"></span> from online listings only. Few dots in an area means "not collected", not "no church". Colombia’s census asks no question on religion. Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal churches (including the IPUC) and other non-mainstream groups are left out.</div>',
 '<div class="notice" role="note"><b>Un directorio con fuentes, no un censo.</b> Se muestran <span id="ntot"></span> iglesias: <span id="nd"></span> de la Arquidiócesis o de datos del Distrito, <span id="ns"></span> de OpenStreetMap y <span id="nv"></span> solo de listados en línea. Pocos puntos en un sector quiere decir "no recogido", no "sin iglesia". El censo de Colombia no pregunta la religión. Se dejan fuera los Testigos de Jehová, los mormones, las iglesias pentecostales unicitarias (incluida la IPUC) y otros grupos no tradicionales.</div>')
ob(7,B[7][1],B[7][2].replace('Zonas','Sectores'))
ob(9,'<label class="lbl" for="ft">Evidence</label><select id="ft"><option value="">Any</option><option value="a">Archdiocese directory</option><option value="g">City data (register, place names)</option><option value="s">OpenStreetMap only</option><option value="v">Online listing only</option></select>',
 '<label class="lbl" for="ft">Fuente</label><select id="ft"><option value="">Cualquiera</option><option value="a">Directorio de la Arquidiócesis</option><option value="g">Datos del Distrito (registro, nombres)</option><option value="s">Solo OpenStreetMap</option><option value="v">Solo listado en línea</option></select>')
ob(10,'<label class="lbl" for="fb">Localidad</label>','<label class="lbl" for="fb">Localidad</label>')
ob(12,'<label class="lbl" for="fp">Placed</label><select id="fp"><option value="">Any</option><option value="building">At the church building</option><option value="address">At the listed address</option><option value="point">At a city data point</option><option value="listing">At an online listing point</option><option value="area">Neighbourhood centre (flat address)</option></select>',
 '<label class="lbl" for="fp">Ubicación</label><select id="fp"><option value="">Cualquiera</option><option value="building">En el edificio de la iglesia</option><option value="address">En la dirección registrada</option><option value="point">En un punto de datos del Distrito</option><option value="listing">En un punto de listado en línea</option><option value="area">Centro del sector (apartamento)</option></select>')
ob(13,'placeholder="Church, barrio or street" aria-label="Find a church"','placeholder="Iglesia, barrio o calle" aria-label="Buscar una iglesia"')
ob(15,'<select id="sort" aria-label="Sort list"><option value="n">Sort: name</option><option value="b">Sort: localidad</option><option value="nt">Sort: neighbourhood</option><option value="g">Sort: family</option></select>','<select id="sort" aria-label="Ordenar la lista"><option value="n">Orden: nombre</option><option value="b">Orden: localidad</option><option value="nt">Orden: sector</option><option value="g">Orden: familia</option></select>')
ob(16,'<span class="listkey">On each row: the church, its family and neighbourhood, and the evidence for it (Archdiocese, city data, OpenStreetMap or an online listing). There is no ranking: attendance and accounts are not published.</span>','<span class="listkey">En cada fila: la iglesia, su familia y su sector, y la evidencia (Arquidiócesis, datos del Distrito, OpenStreetMap o un listado en línea). No hay clasificación: la asistencia y las cuentas no se publican.</span>')
ob(17,'<h2>Bogotá data: colour the neighbourhoods</h2>','<h2>Datos de la ciudad: colorear los sectores</h2>')
ob(18,'<label class="lbl" for="wm">Colour the NRES residential neighbourhoods by</label>','<label class="lbl" for="wm">Colorear los NRES sectores habitados según</label>')
ob(20,B[20][1],'<div class="hint">Marca los sectores en el cuarto más alto en ambas medidas, y muestra cuánto van juntas.</div>')
ob(22,'<label class="lbl" for="wunit">Show figures for</label><select id="wunit"><option value="nta">NALL neighbourhoods (cadastral sectors)</option><option value="bor">20 localidades (residents-weighted)</option></select>','<label class="lbl" for="wunit">Mostrar cifras por</label><select id="wunit"><option value="nta">NALL sectores catastrales</option><option value="bor">20 localidades (ponderadas por habitantes)</option></select>')
ob(24,B[24][1],B[24][2].replace('las zonas','los sectores'))
ob(25,'<span>Outline the <span id="ncc"></span> neighbourhoods that stay in the top fifth of the Gap Index under almost every weighting</span></label><div class="hint">Point at a neighbourhood to see its name. Tap it for its numbers. The Church Presence Gap Index follows the London map with three parts of equal weight: homes in strata 1–2 (need), residents per church within a 15-minute walk, and growth in built floor area. Colombia’s census asks no religion question, so the London “not Christian” part is left out. <a href="#" data-go="about">How the data is built</a></div>',
 '<span>Marcar los <span id="ncc"></span> sectores que siguen en el quinto más alto del índice de brecha con casi cualquier ponderación</span></label><div class="hint">Pase el cursor sobre un sector para ver su nombre. Tóquelo para ver sus cifras. El índice de brecha de presencia de iglesias sigue al mapa de Londres con tres partes de igual peso: hogares en estratos 1–2 (necesidad), habitantes por iglesia a 15 minutos a pie, y crecimiento del área construida. El censo de Colombia no pregunta la religión, así que se deja fuera la parte “no cristianos” de Londres. <a href="#" data-go="about">Cómo se construyen los datos</a></div>')
ob(27,B[27][1],B[27][2].replace('las zonas','los sectores'))
ob(28,' Localidad outlines',' Límites de las localidades')
ob(29,' Localidad names (when zoomed in)',' Nombres de las localidades (al acercarse)')
ob(30,' Fade neighbourhoods with few or no residents',' Atenuar los sectores con pocos o ningún habitante')
ob(32,' TransMilenio trunk lines, TransMiCable and Metro Line 1 (under construction)',' Troncales de TransMilenio, TransMiCable y Línea 1 del Metro (en obra)')
ob(33,'<label class="lbl" for="xst">Stations</label><select id="xst"><option value="none">Hide stations</option><option value="all">All stations</option><option value="ada">TransMilenio only</option></select>','<label class="lbl" for="xst">Estaciones</label><select id="xst"><option value="none">Ocultar estaciones</option><option value="all">Todas las estaciones</option><option value="ada">Solo TransMilenio</option></select>')
ob(34,'<h2 style="margin-top:16px">Growth</h2>\n      <div class="fld"><label class="lbl" for="xnh">New stations</label><select id="xnh"><option value="">Hide new stations</option><option value="b">Metro Line 1 stations, works under way</option></select></div>',
 '<h2 style="margin-top:16px">Crecimiento</h2>\n      <div class="fld"><label class="lbl" for="xnh">Estaciones nuevas</label><select id="xnh"><option value="">Ocultar estaciones nuevas</option><option value="b">Estaciones de la Línea 1 del Metro, en obra</option></select></div>')
ob(35,'<div class="hint">Point at a station for its name. Metro Line 1 stations: point at one for the number of churches on this map within 500 m. Sources: IDECA / TransMilenio S.A. (trunk lines and stations), Empresa Metro de Bogotá via IDECA (Line 1, status “under construction”), © OpenStreetMap contributors (TransMiCable). Feeder and SITP bus routes are not drawn.</div>',
 '<div class="hint">Pase el cursor sobre una estación para ver su nombre. Estaciones de la Línea 1 del Metro: pase el cursor para ver cuántas iglesias de este mapa hay a menos de 500 m. Fuentes: IDECA / TransMilenio S.A. (troncales y estaciones), Empresa Metro de Bogotá vía IDECA (Línea 1, estado “en construcción”), © colaboradores de OpenStreetMap (TransMiCable). No se dibujan rutas alimentadoras ni del SITP.</div>')
ob(36,'aria-label="Map of Bogotá neighbourhoods and churches"','aria-label="Mapa de los sectores y las iglesias de Bogotá"')
ob(41,B[41][1],'aria-label="Detalles de la iglesia o sector elegido"')
BODY=[]
for t in B:
    if t[0] in OB: BODY.append((t[0],)+OB[t[0]])
    else: BODY.append((t[0],gen_en(t[1]),gen_es(t[2])))
DNES={'Archdiocese of Bogotá':'Arquidiócesis de Bogotá','Diocese of Fontibón':'Diócesis de Fontibón','Diocese of Engativá':'Diócesis de Engativá',
'Archdiocese of Bogotá or Diocese of Engativá (Suba is split)':'Arquidiócesis de Bogotá o Diócesis de Engativá (Suba está dividida)',
'Seventh-day Adventist Church':'Iglesia Adventista del Séptimo Día','Foursquare Church (Iglesia Cuadrangular)':'Iglesia Cuadrangular','Baptist (convention not stated)':'Bautista (convención no indicada)',
'Presbyterian Church of Colombia':'Iglesia Presbiteriana de Colombia','International Charismatic Mission (MCI)':'Misión Carismática Internacional (MCI)','Assemblies of God of Colombia':'Asambleas de Dios de Colombia',
'Churches of Christ':'Iglesias de Cristo','Wesleyan Church of Colombia':'Iglesia Wesleyana de Colombia','Anglican Episcopal Church of Colombia':'Iglesia Episcopal Anglicana de Colombia',
'Pentecostal (network not identified)':'Pentecostal (red no identificada)','Evangelical Lutheran Church of Colombia (IELCO)':'Iglesia Evangélica Luterana de Colombia (IELCO)','Mennonite Church of Colombia':'Iglesia Menonita de Colombia',
'Lutheran Church':'Iglesia Luterana','Church of the Nazarene':'Iglesia del Nazareno','Reformed church':'Iglesia reformada','Reformed Baptist':'Bautista reformada','Pentecostal Church of God':'Iglesia de Dios Pentecostal',
'Interamerican Evangelical Church (OMS)':'Iglesia Evangélica Interamericana (OMS)','Military Ordinariate of Colombia':'Obispado Castrense de Colombia','Antiochian Orthodox Church':'Iglesia Ortodoxa de Antioquía',
'Christian and Missionary Alliance':'Alianza Cristiana y Misionera','Lutheran congregation (Castillo Fuerte)':'Congregación luterana (Castillo Fuerte)','Methodist Church of Colombia':'Iglesia Metodista de Colombia',
'Church of God (Cleveland) in Colombia':'Iglesia de Dios (Cleveland) en Colombia','Greek Orthodox Church':'Iglesia Ortodoxa Griega','Diocese of Fontibón or Diocese of Soacha (not confirmed for Bosa)':'Diócesis de Fontibón o Diócesis de Soacha (sin confirmar para Bosa)'}
DNES.update({'Iglesia Integral de Restauración (own network of sites)': 'Iglesia Integral de Restauración (red propia de sedes)', 'Centro de Alabanza Oasis (own network of sites)': 'Centro de Alabanza Oasis (red propia de sedes)', 'La Gran Comisión (own network of sites)': 'La Gran Comisión (red propia de sedes)', 'Ministerio Cielos Abiertos (own network of sites)': 'Ministerio Cielos Abiertos (red propia de sedes)', 'Comunidad Cristiana El Renuevo (own network of sites)': 'Comunidad Cristiana El Renuevo (red propia de sedes)', 'Iglesia Cristiana Misionera Tiempos de Gloria (own network of sites)': 'Iglesia Cristiana Misionera Tiempos de Gloria (red propia de sedes)', 'Iglesia Cristiana Filadelfia (name shared by several churches; network not confirmed)': 'Iglesia Cristiana Filadelfia (nombre compartido por varias iglesias; red sin confirmar)', 'Movimiento Misionero Mundial': 'Movimiento Misionero Mundial', 'Iglesia Cruzada Cristiana': 'Iglesia Cruzada Cristiana'})
TRES=MX.TRES
