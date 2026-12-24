
import re as _re
_SMALL={'de','del','y','e','en','a','al','para','por','con','o','u','of','the','and','for','in'}
_ART={'la','las','los','el'}
_KEEPUP={'ad','iee','ii','iii','iv','cc','ccc','g12','eebb','ueb','ueeb','uebe','fieide','acym','m','ibe','ieb','igb','aec'}
def sptitle(s):
    w=s.lower().split()
    out=[]
    for i,x in enumerate(w):
        core=x.strip('().,"\'')
        if core in _KEEPUP: out.append(x.upper())
        elif i>0 and core in _SMALL: out.append(x)
        elif i>0 and core in _ART and w[i-1].strip('(') in _SMALL: out.append(x)
        else: out.append(x[:1].upper()+x[1:] if not x.startswith('(') else '('+x[1:2].upper()+x[2:])
    r=' '.join(out)
    r=_re.sub(r"'([A-Z])",lambda m:"'"+m.group(1).lower(),r)
    return r
import json,re,unicodedata,subprocess,urllib.parse,os,collections,difflib
from shapely import wkt,wkb
from shapely.geometry import Point
from shapely.strtree import STRtree
def u(s): return unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().upper()
O='/tmp/mad/'
A=json.load(open(O+'areas.json'));G=[wkt.loads(a['geom']) for a in A];TR=STRtree(G)
M=[wkb.loads(g,hex=True) for t,g in json.load(open(O+'osm_admin.json')) if t.get('admin_level')=='8' and t.get('name')=='Madrid'][0]
def inmad(la,lo): return M.contains(Point(lo,la))
# ---------- geocoding (CartoCiudad, IGN)
GC=O+'geocache.json';GCD=json.load(open(GC)) if os.path.exists(GC) else {}
def street_num(addr):
    a=u(addr).replace('Nº',' ').replace('N.',' ')
    a=re.sub(r'^\s*(C/|CL\.?|CALLE|C\.)\s*','CALLE ',a)
    m=re.match(r'\s*([^,\d]+?)[,\s]+(?:N\s*)?(\d+)',a)
    if not m: return a.split(',')[0].strip(),''
    return m.group(1).strip(' ,.'),m.group(2)
def geocode(addr,cp):
    st,nr=street_num(addr);st=re.sub(r'^(CALLE|AVENIDA|AVDA\.?|AV\.?|PASEO|PLAZA|TRAVESIA|CAMINO|GLORIETA|RONDA|CARRETERA)\s+(DE LA |DE LOS |DE LAS |DEL |DE )?','',st).strip()
    q=f'{st} {nr}, Madrid'.replace('  ',' ')
    if q not in GCD or GCD[q] is None:
        url='https://www.cartociudad.es/geocoder/api/geocoder/candidates?'+urllib.parse.urlencode({'q':q,'limit':3})
        r=subprocess.run(['curl','-s','-m','25',url],capture_output=True,text=True).stdout
        try: d=[x for x in json.loads(r) if x.get('muniCode')=='28079']
        except Exception: d=[]
        GCD[q]=d[0] if d else {};json.dump(GCD,open(GC,'w'),ensure_ascii=False)
    d=GCD[q]
    if not d or not d.get('lat'): return None
    return dict(la=d['lat'],lo=d['lng'],exact=d.get('type')=='portal' and str(d.get('portalNumber'))==nr,q=q)
HOME=re.compile(r'\d+\s*[ºª°]|\bPISO\b|\bPTA\b|PUERTA|\bIZDA\b|\bIZQ|\bDCHA\b|\bDERECHA\b|\b\d+\s*-\s*\d+\s*$|,\s*\d+\s*[A-H]\b|\b\d{1,2}[A-H]\b|\bESC(ALERA)?\b|\bPORTAL\b')
OKBIZ=re.compile(r'LOCAL|NAVE|BAJO|ENTREPLANTA|SOTANO|POLIGONO|EDIFICIO|PLANTA BAJA|POSTERIOR|OFICINA|LOFT|BAJOS')
def homeish(addr):
    a=u(addr);r=str(addr or '').upper()
    if re.search(r'LOCAL|NAVE|POLIGONO|OFICINA|LOFT|SOTANO|EDIFICIO|POSTERIOR|ENTREPLANTA',a): return False
    if re.search(r'BAJOS?\s*,?\s*(IZ|DE|DCHA|[A-H]\b|\d)',a) or 'PUERTA' in a: return True
    return bool(HOME.search(a) or HOME.search(r)) and not (OKBIZ.search(a))
# ---------- family rules
def fam_rer(r):
    n=u(r['n']);s=u(r['sub']);f=u(r['fed'])
    if r['conf']=='CONF_OR' or 'ORTODOX' in n or 'COPT' in n: return 'O','register'
    if 'ADVENTIST' in n or s=='ADVENTISTAS': return 'A','register'
    if 'EJERCITO DE SALVACION' in n or 'SALVAC' in s and 'EJERCITO' in s: return 'S','register'
    if re.search(r'ANGLICAN|EPISCOPAL|REFORMADA EPISCOPAL',n) or s=='ANGLICANOS': return 'E','register'
    if re.search(r'LUTERAN|EVANGELISCHE|HABLA ALEMANA|EKD',n): return 'L','name'
    if re.search(r'METODIST',n): return 'W','name'
    if re.search(r'I\.E\.E|IEE\b|IGLESIA EVANGELICA ESPANOLA',n): return 'R','name'
    if re.search(r'PRESBITERIAN|REFORMAD|KAIROS',n) or s=='PRESBITERIANOS': return 'R','register' if s=='PRESBITERIANOS' else 'name'
    if 'BAUTISTA' in n or 'BAPTIST' in n: return 'B','name'
    if s=='BAUTISTAS': return 'B','register'
    if re.search(r'VISION G12|EVANGELIZACION MUNDIAL PARA CRISTO|CARISMATIC',n): return 'T','name'
    if re.search(r'LIBRE DE LOS HERMANOS',n): return 'H','name'
    if re.search(r'UNION CRISTIANA EVANGELICA|SANTIDAD',n): return 'F','name'
    if s=='INTERDENOMINACIONALES': return 'F','register'
    if re.search(r'HERMANOS',f) or re.search(r'DE HERMANOS|ASAMBLEA DE HERMANOS|ASAMBLEA CRISTIANA',n): return 'H','register' if 'HERMANOS' in f else 'name'
    if re.search(r'ASAMBLEAS DE DIOS',f): return 'T','register'
    if re.search(r'ASAMBLEA(S)? DE DIOS|PENTECOST|FILADELFIA|CUADRANGULAR|FOURSQUARE|IGLESIA DE DIOS|MADUREIRA|ELIM|FULL GOSPEL|VINA\b|VINEYARD|LAGOINHA|HILLSONG|AVIVAMIENTO|UNCION|ESPIRITU SANTO|FUEGO|APOSTOLIC|PROFETIC|REY JESUS|RHEMA|SANIDAD|LIBERACION|RESTAURACION|MINISTERIO|MINISTRIES|MINISTRY|GLORIA DE DIOS|CASA DE DIOS|SOBRENATURAL|PODER',n): return 'T','name'
    if s in ('PENTECOSTALES','FILADELFIA'): return 'T','register'
    if re.search(r'ALIANZA CRISTIANA Y MISIONERA|FIACME',n+' '+f): return 'F','register' if 'FIACME' in f else 'name'
    if re.search(r'INDEPENDIENTES DE ESPANA',f): return 'F','register'
    if re.search(r'FE Y MINISTERIO|EBEN EZER',f): return 'F','register'
    if s=='IGLESIA DE CRISTO' or re.search(r'IGLESIA DE CRISTO EN|DISCIPULOS DE CRISTO|NAZARENO|MENONIT|BIBLICA|BIBLE|COREANA|KOREAN|KYO HYE|CHINA|CHINESE',n): return 'F','name' if s!='IGLESIA DE CRISTO' else 'register'
    return 'I',''
def fam_osm(t):
    d=(t.get('denomination') or '').lower();n=u(t.get('name'))
    if re.search(r'^CONVENTO|^MONASTERIO|HERMANAS|MADRES|OBLATAS|RELIGIOSAS|CARMELIT|FRANCISCAN|DOMINIC|JESUITA|SALESIAN|CLARISAS|ESCLAVAS|SIERVAS|ORATORIO',n) and not re.search('EVANG',n): return 'C'
    if re.search(r'IGLESIA EVANGELICA ESPANOLA',n): return 'R'
    if re.search(r'CUERPO DE CRISTO',n): return 'T'
    if d in('roman_catholic','catholic') or re.search(r'^PARROQUIA|^SANTA |^SAN |^NUESTRA SENORA|^ERMITA|^CAPILLA|^BASILICA|^IGLESIA DE (SAN|SANTA|NUESTRA)|^COLEGIATA|^CATEDRAL',n) and not re.search('EVANG|ORTODOX',n): return 'C'
    if 'orthodox' in d or 'ORTODOX' in n or d in('coptic','armenian_apostolic'): return 'O'
    if d in('anglican','episcopal') or 'ANGLICAN' in n: return 'E'
    if d=='lutheran': return 'L'
    if d=='methodist': return 'W'
    if d in('presbyterian','reformed'): return 'R'
    if d=='baptist' or 'BAUTISTA' in n: return 'B'
    if d in('pentecostal','evangelical;pentecostal') or re.search('PENTECOST|ASAMBLEA DE DIOS|FILADELFIA',n): return 'T'
    if d=='seventh_day_adventist' or 'ADVENTIST' in n: return 'A'
    if d=='salvation_army': return 'S'
    if d=='brethren': return 'H'
    return 'I'
BADDEN={'jehovahs_witness','latter_day_saints','new_apostolic','mormon','christian_science','unitarian','iglesia_ni_cristo','spiritist'}
BADN=re.compile(r'TESTIGOS|SALON DEL REINO|MORMON|SANTOS DE LOS ULTIMOS|NUEVA APOSTOLICA|UNIVERSAL DEL REINO|PARE DE SUFRIR|PALMARIAN|TANATORIO|CEMENTERIO|HOSPITAL|CLINICA|RESIDENCIA|COLEGIO|UNIVERSIDAD|AEROPUERTO|CENTRO PENITENCIARIO|CARCEL|MEZQUITA|SINAGOGA|IGLESIA NI CRISTO|BASILIO|CIENTIFICO|ADORACION PERPETUA|^IGLESIA LA LUZ DEL MUNDO|MINISTERIAL DE JESUCRISTO|MISIONERA MUNDIAL')
# ---------- OSM
OSM=[]
for k,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    if not inmad(la,lo): continue
    n=(t.get('name') or '').strip()
    d=(t.get('denomination') or '').lower()
    if d in BADDEN or BADN.search(u(n)) or t.get('religion') not in ('christian',None,''): continue
    if not n: continue
    if t.get('disused:amenity') or t.get('abandoned'): continue
    OSM.append(dict(n=n,la=la,lo=lo,g=fam_osm(t),osm=f'{k}{i}',w=t.get('website') or t.get('contact:website') or '',bld=t.get('building',''),den=d))
print('osm named christian in madrid',len(OSM),collections.Counter(o['g'] for o in OSM))
OT=STRtree([Point(o['lo'],o['la']) for o in OSM])
def near(la,lo,m):
    return [int(i) for i in OT.query(Point(lo,la).buffer(m/111000))]
def sim(a,b):
    a=re.sub(r'PARROQUIA|IGLESIA|EVANGELICA|CRISTIANA|DE |DEL |LA |EL |LOS |LAS ','',u(a));b=re.sub(r'PARROQUIA|IGLESIA|EVANGELICA|CRISTIANA|DE |DEL |LA |EL |LOS |LAS ','',u(b))
    return difflib.SequenceMatcher(None,a,b).ratio()
used=set();C=[]
# ---------- Catholic parishes
for p in json.load(open(O+'cat/parishes.json')):
    la,lo=float(p['la']),float(p['lo'])
    if not inmad(la,lo): print('parish outside',p['n']);continue
    best=None
    for j in near(la,lo,200):
        o=OSM[j]
        if o['g']!='C' or j in used: continue
        dist=Point(lo,la).distance(Point(o['lo'],o['la']))*111000;s=sim(p['n'],o['n'])
        sc=s-dist/400
        if (dist<60 or s>0.55) and (best is None or sc>best[0]): best=(sc,j)
    c=dict(n='Parroquia '+p['n'] if not u(p['n']).startswith('PARROQUIA') else p['n'],g='C',src=['arch'],la=la,lo=lo,p='address',addr=f"{p['dir']}, {p['cp'] or ''} Madrid".replace(' ,',','),w=p.get('web') or '',osm='',bld='')
    if best:
        o=OSM[best[1]];used.add(best[1]);c.update(la=o['la'],lo=o['lo'],p='building',osm=o['osm'],w=c['w'] or o['w']);c['bld']=o['n'] if sim(o['n'],p['n'])<0.5 else ''
    C.append(c)
print('parishes',len(C),'matched osm',sum(c['p']=='building' for c in C))
# ---------- register (Protestant, Orthodox)
R=json.load(open(O+'rer/rer_keep.json'));nh=0;ng=0
for r in R:
    g,ev=fam_rer(r)
    c=dict(n=sptitle(r['n'].strip()) if r['n'].isupper() else r['n'].strip(),g=g,gev=ev,src=['rer'],reg=r['reg'],fed=r['fed'],sub=r['sub'],w=r['web'],osm='',bld='')
    geo=geocode(r['addr'],r['cp'])
    home=homeish(r['addr'])
    if geo:
        c.update(la=geo['la'],lo=geo['lo'],p='address',addr='' if home else f"{sptitle(r['addr'])}, {r['cp'] if r['cp']!='00000' else ''} Madrid".replace(' ,',','))
        if home: c['p']='area';nh+=1
    else:
        c.update(la=None,lo=None,p='none',addr='');ng+=1
    # match to OSM building
    if c['la'] is not None:
        best=None
        for j in near(c['la'],c['lo'],150):
            o=OSM[j]
            if j in used or o['g']=='C': continue
            s=sim(c['n'],o['n']);dist=Point(c['lo'],c['la']).distance(Point(o['lo'],o['la']))*111000
            if s>0.5 or (dist<40 and o['g'] in (g,'I')):
                if best is None or s>best[0]: best=(s,j)
        if best:
            o=OSM[best[1]];used.add(best[1]);c.update(la=o['la'],lo=o['lo'],p='building',osm=o['osm'],w=c['w'] or o['w'])
            if c['g']=='I' and o['g']!='I': c['g']=o['g'];c['gev']='osm'
    C.append(c)
print('register',len(R),'home-like',nh,'not geocoded',ng)
# ---------- OSM-only
for j,o in enumerate(OSM):
    if j in used: continue
    # skip if a register/parish church with similar name is within 400 m
    dup=False
    for c in C:
        if c.get('la') is None: continue
        if abs(c['la']-o['la'])<0.004 and abs(c['lo']-o['lo'])<0.005 and sim(c['n'],o['n'])>0.75: dup=True;break
    if dup: continue
    C.append(dict(n=o['n'],g=o['g'],gev='osm' if o['g']!='I' else '',src=[],la=o['la'],lo=o['lo'],p='building',addr='',w=o['w'],osm=o['osm'],bld=''))
C=[c for c in C if c.get('la') is not None or c['p']=='none']
for c in C:
    c['w']=(c['w'] or '').strip()
    if c['w'] and not c['w'].startswith('http'): c['w']='https://'+c['w']
C=[c for c in C if not re.search(r'LUZ DEL MUNDO',u(c['n']))]
for c in C:
    if '@' in (c.get('w') or ''): c['w']=''
print('after final filter',len(C))
json.dump(C,open(O+'churches0.json','w'),ensure_ascii=False,indent=0)
print('total',len(C),collections.Counter(c['g'] for c in C),collections.Counter(c['p'] for c in C),collections.Counter(tuple(c['src']) for c in C))
