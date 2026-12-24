# Join DENUE religious sites and OpenStreetMap churches into one list of mainstream congregations.
import csv,json,re,collections,pickle,difflib,sys
sys.path.insert(0,'/tmp/mx/build')
from churches import *
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/mx/work/';R='/tmp/mx/raw/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
polys=[a['geom'] for a in areas]; tree=STRtree(polys)
def which(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return areas[i]
    return None
drop=collections.Counter(); dl=collections.defaultdict(list)
def tc(s):
    s=re.sub(r'\s+',' ',s.strip()).title()
    for w in ['De','Del','La','Las','Los','El','Y','En','A','Al']: s=re.sub(r'(?<=\s)%s\b'%w,w.lower(),s)
    s=re.sub(r'\bSra\b','Señora',s); s=re.sub(r'\bNtra\b','Nuestra',s); s=re.sub(r'\bSta\b\.?','Santa',s); s=re.sub(r'\bSto\b\.?','Santo',s)
    s=re.sub(r'\b(Ar|Ac|Iap|Df|Cdmx|Iafcj|Miepi|Inpm|Ii|Iii|Iv|Vi|Vii|Viii|Ix|Xi)\b',lambda m:m.group(1).upper(),s)
    return s[:1].upper()+s[1:]
HOME=re.compile(r'DEPTO|DEPARTAMENTO|DPTO|\bDEP\b|\bINT\b|INTERIOR|\bCASA\b|\bPISO\b|\bPH\b|EDIF|\bTORRE\b|\bLOCAL\b|ANDADOR|CONDOMINIO|\bMZ\b|\bLT\b')
den=[]
for x in csv.DictReader(open(R+'denue_09/conjunto_de_datos/denue_inegi_09_.csv',encoding='latin1')):
    if x['CODIGO_ACT']!='813210': continue
    n,rs=x['NOM_ESTAB'],x['RAZ_SOCIAL']; s=norm(n)+' | '+norm(rs)
    if EXCL.search(s): drop['DENUE: not Christian or not mainstream']+=1; dl['excl'].append(n); continue
    if re.search(r"^ANTIGUO TEMPLO|^EX ?TEMPLO|^EX ?CONVENTO",norm(n)): drop["DENUE: former church building"]+=1; continue
    if re.search(r"^SALON(ES)? (PARROQUIAL|DE (LA )?PARROQUIA|DE LA IGLESIA|DE ESTUDIO)|LEGIONARIOS DE CRISTO|MISIONEROS (GUADALUPANOS|COMBONIANOS)|CONGREGACION RELIGIOSA|JOSEFINOS|^CONGREGACION DE LA ANUNCIACION|^CONGREGACION DE SAN JOSE$|^MISIONEROS |^OBRA MISIONERA|^ORGANIZACION MISIONERA|^SOCIEDAD DE SAN PABLO|^ASOCIACION DE LA IGLESIA",norm(n)): drop["DENUE: office, school, religious house or service, not a congregation"]+=1; continue
    if (NOTC.search(norm(n)) or re.search(r'MISIONERAS|HIJAS D|HERMANAS|RELIGIOSAS|CONGREGACION DE (LAS|RELIGIOSAS)',norm(rs))) and not re.search(r'^(PARROQUIA|CAPILLA|TEMPLO|IGLESIA|RECTORIA|SANTUARIO|BASILICA|CATEDRAL)',norm(n)): drop['DENUE: office, school, religious house or service, not a congregation']+=1; continue
    if not CHR.search(norm(n)) and not CHR.search(norm(rs)): drop['DENUE: no sign of a Christian congregation in the name']+=1; continue
    la,lo=float(x['LATITUD']),float(x['LONGITUD'])
    a=which(la,lo)
    if a is None: drop['DENUE: outside the 16 alcaldías']+=1; continue
    nm=n.strip()
    if norm(nm) in('IGLESIA','TEMPLO','CAPILLA','PARROQUIA') and rs.strip(): nm=re.sub(r'\s+AR$','',rs.strip())
    flat=bool(re.search(r'DEPTO|DEPARTAMENTO|DPTO|\bDEP\b',norm(x['NUMERO_INT']+' '+x['EDIFICIO']+' '+x['EDIFICIO_E']+' '+x['LETRA_INT'])))
    via=' '.join(filter(None,[x['TIPO_VIAL'].strip().title() if x['TIPO_VIAL'].strip() not in('NINGUNO','CALLE') else '',tc(x['NOM_VIAL'])]))
    num=x['NUMERO_EXT'].strip(); num='' if num in('0','') else num
    num=num+x['LETRA_EXT'].strip() if num else ''
    addr=', '.join(filter(None,[via+(' '+num if num else ''),(x['TIPO_ASENT'].strip().title()+' ' if x['TIPO_ASENT'].strip() in('BARRIO','PUEBLO') else ('Col. ' if x['TIPO_ASENT'].strip()=='COLONIA' else ''))+tc(x['NOMB_ASENT']) if x['NOMB_ASENT'].strip() else '']))
    den.append(dict(src='d',id='D'+x['ID'],n=tc(nm),rs=re.sub(r'\s+AR$','',rs.strip()) if re.search(r'\bA ?R\.?$|ASOCIACION RELIGIOSA',norm(rs)) else '',la=la,lo=lo,area=a,a=addr,z=x['COD_POSTAL'].strip(),w=x['WWW'].strip().lower(),flat=flat,year=x['FECHA_ALTA'][:4]))
print('denue kept',len(den))
# OSM
osm=[];O=pickle.load(open(W+'osm.pkl','rb'))
INST=re.compile(r'HOSPITAL|COLEGIO|ESCUELA|UNIVERSIDAD|SEMINARIO|CONVENTO|MONASTERIO|PANTEON|CEMENTERIO|PRISION|RECLUSORIO|PENITENCIAR|ASILO|ANTIGU|EX TEMPLO|EXTEMPLO|EX CONVENTO|RUINA|PRIVAD|CAPILLA DE VELACION|FUNERA|VELATORIO')
for typ,i,la,lo,t in O['pow']:
    if la is None: continue
    n=t.get('name') or ''
    if not n: drop['OSM: no name']+=1; continue
    dn=(t.get('denomination') or '').lower()
    if dn in('jehovahs_witness','latter_day_saints','mormon','spiritist','la_luz_del_mundo','iglesia_ni_cristo','oneness','christian_science','unitarian') or EXCL.search(norm(n)): drop['OSM: not mainstream']+=1; continue
    if INST.search(norm(n)) or (NOTC.search(norm(n)) and not re.search(r'^(PARROQUIA|CAPILLA|TEMPLO|IGLESIA|RECTORIA|SANTUARIO|BASILICA|CATEDRAL)',norm(n))) or t.get('access') in('private','no') or t.get('disused:amenity') or t.get('historic')=='ruins': drop['OSM: chapel of an institution, private or former']+=1; continue
    if re.search(r'^(ALTAR|NICHO|BAUTISTERIO|GRUTA|CRUZ|SANTA CRUZ$|VIRGEN|IMAGEN)|^CAPILLA (DE|DEL) SECRETOS|^(TEMPLO|PARROQUIA|IGLESIA|ERMITA|CAPILLA|SANTOS CATOLICOS)$|^CAPILLITA|^CAPILLA (A LA |DE LA )?VIRGEN|^METRO |^PADRES ',norm(n)): drop['OSM: street shrine or altar, not a congregation']+=1; continue
    if t.get('amenity')!='place_of_worship' and not CHR.search(norm(n)): drop['OSM: church-shaped building without a church name']+=1; continue
    a=which(la,lo)
    if a is None: drop['OSM: outside the 16 alcaldías']+=1; continue
    osm.append(dict(src='s',id=typ+str(i),n=n,dn=dn,la=la,lo=lo,area=a,bld=t.get('building',''),w=(t.get('website') or t.get('contact:website') or '').lower(),
        a=' '.join(filter(None,[t.get('addr:street'),t.get('addr:housenumber')])),z=t.get('addr:postcode',''),op=t.get('operator','')))
osm.sort(key=lambda o:o['bld']=='')
k2=[]
for o in osm:
    if any(dist(o['la'],o['lo'],k['la'],k['lo'])<80 and difflib.SequenceMatcher(None,norm(o['n']),norm(k['n'])).ratio()>.7 for k in k2): drop['OSM: duplicate point']+=1; continue
    k2.append(o)
osm=k2; print('osm kept',len(osm))
STOP=set('IGLESIA PARROQUIA CAPILLA TEMPLO RECTORIA DE DEL LA LAS LOS EL Y EN SAN SANTA SANTO NUESTRA SENORA CRISTIANA EVANGELICA CENTRO AR MEXICO'.split())
def toks(n): return {w for w in norm(n).split() if w not in STOP and len(w)>2}
def sim(a,b):
    ta,tb=toks(a),toks(b)
    if not ta or not tb: return 1.0 if norm(a)==norm(b) else 0
    return len(ta&tb)/min(len(ta),len(tb))
# DENUE duplicates (same church twice): same name within 60 m
den.sort(key=lambda d:(d['year'],d['id']),reverse=True)  # newest record first
kept=[]
for d in den:
    if any(dist(d['la'],d['lo'],k['la'],k['lo'])<60 and (norm(d['n'])==norm(k['n']) or (sim(d['n'],k['n'])>=.8 and family(d['n'],d['rs'])==family(k['n'],k['rs']))) for k in kept): drop['DENUE: same church listed twice']+=1; continue
    kept.append(d)
den=kept
# match OSM to DENUE
for o in osm:
    best=None
    fo=family(o['n'],'',o['dn'])
    for d in den:
        dd=dist(o['la'],o['lo'],d['la'],d['lo'])
        if dd>250: continue
        s=sim(o['n'],d['n']+' '+d['rs']); fd=family(d['n'],d['rs'])
        ok=(s>=.5 and dd<=250) or (dd<=50 and (fo==fd or 'I' in (fo,fd)) and s>0) or (dd<=35 and fo==fd)
        if ok and (best is None or (s,-dd)>(best[1],-best[2])): best=(d,s,dd)
    o['m']=best
used=set();cong=[]
for o in osm:
    if o['m'] and o['m'][0]['id'] not in used:
        d=o['m'][0]; used.add(d['id']); d['osm']=o
print('matched',len(used))
for d in den:
    o=d.get('osm')
    fam=family(d['n'],d['rs'],o['dn'] if o else '')
    if fam=='I' and o: fam=family(o['n'],'',o['dn'])
    g,dn=denom(d['n'],d['rs'],o['n'] if o else '',o['op'] if o else '')
    la,lo=(o['la'],o['lo']) if o else (d['la'],d['lo'])
    p='building' if o else 'address'
    a=d['a']
    if d['flat']:
        c=d['area']['geom'].representative_point(); la,lo=c.y,c.x; p='area'; a=''
        if o: la,lo=o['la'],o['lo']; p='building'
    cong.append(dict(id=d['id'],n=d['n'],rs=d['rs'],g=fam,dn=dn,a=a,z=d['z'],la=la,lo=lo,p=p,w=d['w'] or (o['w'] if o else ''),ti='d',osm=o['id'] if o else '',area=which(la,lo) or d['area'],year=d['year']))
for o in osm:
    if o['m'] and o['m'][0].get('osm') is o: continue
    if o['m']: drop['OSM: second point for a DENUE church']+=1; continue
    fam=family(o['n'],'',o['dn']); g,dn=denom(o['n'],o['op'])
    cong.append(dict(id='O'+o['id'],n=o['n'],rs='',g=fam,dn=dn,a=o['a'],z=o['z'],la=o['la'],lo=o['lo'],p='building',w=o['w'],ti='s',osm=o['id'],area=o['area'],year=''))
print('cong',len(cong),collections.Counter(c['ti'] for c in cong),collections.Counter(c['g'] for c in cong))
print(drop)
pickle.dump(dict(cong=cong,drop=drop),open(W+'cong.pkl','wb'))
