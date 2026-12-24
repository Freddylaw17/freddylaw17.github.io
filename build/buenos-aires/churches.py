import json,re,collections,sys,math,duckdb
sys.path.insert(0,'/tmp/ba/build');from classify import classify,norm,FAMS
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
import numpy as np
A=json.load(open('/tmp/ba/areas.json'));GBA=prep(unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0008))
K=math.cos(math.radians(-34.65))
xy=lambda la,lo:(la*111132,lo*111320*K)
def inside(la,lo): return GBA.contains(Point(lo,la))
CHAP=re.compile(r'^(CAPILLAS?|ERMITA|ORATORIO|GRUTA|CRUZ|ALTAR|IGLESIA DEL (COLEGIO|CONVENTO|MONASTERIO)|CONVENTO|MONASTERIO)\b')
def ok_web(w):
    if not w or '@' in w: return ''
    w=w.strip()
    if re.search(r'wikipedia|facebook\.com/pages|google\.|whatsapp|wa\.me|instagram\.com/p/|linktr',w): return ''
    return w if w.startswith('http') else 'https://'+w
C=[]
# 1 GCatholic parish churches, cathedral, basilicas, shrines
for g in json.load(open('/tmp/ba/raw/gcatholic.json')):
    if g['typ'].startswith('cs') or not inside(g['la'],g['lo']): continue
    nm=g['names'];pt=[x for x in nm if not re.match(r'^(Parish|Basilica|Shrine|Metropolitan|Cathedral|Church|Co-Cathedral|Minor|Chapel|National|Our Lady|St\.|Holy|Sacred|Immaculate)',x)]
    par=next((x for x in pt if x.startswith('Parroquia')),'')
    n=pt[0] if pt else nm[0]
    C.append(dict(n=n,par=par,g='C',src=['gc'],la=g['la'],lo=g['lo'],p='building',w='',osm='',dio=g['dio'],gcu=g['url'],ap=g['approx']))
ngc=len(C)
# 2 OpenStreetMap
seen=set();osm=[]
for k,i,la,lo,t in json.load(open('/tmp/ba/osm_pow.json')):
    if (k,i) in seen: continue
    seen.add((k,i))
    if not inside(la,lo): continue
    n=t.get('name') or t.get('name:es') or ''
    if not n: continue
    if t.get('disused') or t.get('abandoned') or t.get('historic')=='ruins' or 'disused:amenity' in t: continue
    g=classify(n,t.get('denomination',''),t.get('website','') or t.get('contact:website',''))
    if g.startswith('X') or g=='?':
        if g=='?' and t.get('denomination') in ('roman_catholic','catholic'): g='C'
        elif g=='?' and t.get('religion')=='christian' : g='V'
        else: continue
    osm.append(dict(n=n,g=g,src=['osm'],la=la,lo=lo,p='building',w=ok_web(t.get('website') or t.get('contact:website') or ''),osm=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',bld=t.get('building',''),den=t.get('denomination','')))
# merge OSM Catholic into GCatholic parishes
gct=cKDTree([xy(c['la'],c['lo']) for c in C])
used=set();keepo=[]
def toks(s): return {w for w in norm(s).split() if len(w)>3 and w not in ('IGLESIA','PARROQUIA','NUESTRA','SENORA','SANTA','SANTO','CAPILLA','TEMPLO','EVANGELICA','CRISTIANA')}
for o in sorted(osm,key=lambda o:0 if norm(o['n']).startswith(('IGLESIA','PARROQUIA','BASILICA','CATEDRAL')) else 1):
    if o['g']=='C':
        ds,js=gct.query(xy(o['la'],o['lo']),k=4,distance_upper_bound=350)
        hit=None
        for d,j in zip(np.atleast_1d(ds),np.atleast_1d(js)):
            if not np.isfinite(d) or j in used: continue
            if d<=120 or (toks(o['n'])&(toks(C[j]['n'])|toks(C[j]['par']))): hit=j;break
        if hit is not None:
            used.add(hit);c=C[hit];c['src'].append('osm');c['la'],c['lo']=o['la'],o['lo'];c['osm']=o['osm'];c['w']=c['w'] or o['w'];c['osmn']=o['n'];continue
        if CHAP.match(norm(o['n'])) or not re.match(r'^(IGLESIA|PARROQUIA|SANTUARIO|BASILICA|CATEDRAL|TEMPLO|CATHEDRAL|CHURCH|ST )',norm(o['n'])): continue
    keepo.append(o)
C+=keepo
# 2b Secretaria de Culto register of Catholic parishes
DM={'Buenos Aires':'Archdiocese of Buenos Aires','Quilmes':'Diocese of Quilmes','San Isidro':'Diocese of San Isidro','Lomas de Zamora':'Diocese of Lomas de Zamora','Morón':'Diocese of Morón','Avellaneda Lanús':'Diocese of Avellaneda–Lanús','San Justo':'Diocese of San Justo','San Martín':'Diocese of San Martín','Merlo Moreno':'Diocese of Merlo–Moreno','San Miguel':'Diocese of San Miguel','Gregorio de Laferrere':'Diocese of Gregorio de Laferrere','Eparquía Ucrania':'Ukrainian Catholic Eparchy of Santa María del Patrocinio','Eparquía Maronita':'Maronite Eparchy of San Charbel','Eparquía Armenia':'Armenian Catholic Eparchy of San Gregorio de Narek','Exarcado Melquita':'Melkite Greek Catholic Eparchy (Argentina)'}
def rtoks(s): return {w for w in norm(s).replace('NTRA','NUESTRA').replace('STA ','SANTA ').replace('SRA','SENORA').split() if len(w)>2 and w not in ('IGLESIA','PARROQUIA','NUESTRA','SENORA','SANTA','SANTO','SAN','DEL','LOS','LAS','CATEDRAL','BASILICA','SANTUARIO')}
nrc=nrca=0;rcun=[]
for r in json.load(open('/tmp/ba/rc_geo.json')):
    dio=DM.get(r['dio']);rt=rtoks(r['n'])
    best=None;bs=0;tie=False
    for j,c in enumerate(C):
        if c['g']!='C' or 'gc' not in c['src'] or (dio and c.get('dio')!=dio) or 'rc' in c['src']: continue
        if r['la'] is not None and math.dist(xy(r['la'],r['lo']),xy(c['la'],c['lo']))>2000: continue
        ct=rtoks(c['n'])|rtoks(c['par'])|rtoks(c.get('osmn',''))
        if not rt: continue
        sc=len(rt&ct)/len(rt)
        if sc>bs: best,bs,tie=j,sc,False
        elif sc==bs and sc>0: tie=True
    if best is not None and bs>=0.6 and not tie:
        C[best]['src'].append('rc');nrc+=1;continue
    if r['la'] is None or not inside(r['la'],r['lo']): rcun.append(r);continue
    if any(c['g']=='C' and math.dist(xy(r['la'],r['lo']),xy(c['la'],c['lo']))<200 for c in C): rcun.append(r);continue
    C.append(dict(n=('Parroquia ' if 'arroq' in r['tit'] else '')+r['n'],par='',g='C',src=['rc'],la=r['la'],lo=r['lo'],p='address',w='',osm='',dio=dio or '',ap=False));nrca+=1
print('register matched',nrc,'added',nrca,'unmatched',len(rcun))
json.dump(rcun,open('/tmp/ba/rc_unmatched.json','w'),ensure_ascii=False)
print('gc',ngc,'gc matched to osm',len(used),'osm kept extra',len(keepo))
# 3 Overture
con=duckdb.connect()
OV=con.execute("select id,name,cat,confidence,websites,la,lo,addresses from '/tmp/ba/raw/ov.parquet'").fetchall()
tree=cKDTree([xy(c['la'],c['lo']) for c in C]);add=[];merged=0
STRONG=re.compile(r'\bIGLESIA|\bPARROQUIA|\bASAMBLEA|\bCHURCH|\bCOMUNIDAD CRISTIANA|\bMINISTERIO|\bBAUTISTA|\bADVENTIST|\bEVANGELIC|\bCONGREGACION|\bTEMPLO|\bCATEDRAL|\bBASILICA|\bSANTUARIO|\bCENTRO CRISTIANO')
for oid,n,cat,cf,ws,la,lo,ad in OV:
    if not n or la is None or not inside(la,lo): continue
    w=ok_web((ws or [''])[0])
    g=classify(n,'',w)
    if g.startswith('X') or g=='?': continue
    t=norm(n)
    if cat=='religious_organization' and (cf<0.6 or not STRONG.search(t)): continue
    if cf<0.5: continue
    ds,js=tree.query(xy(la,lo),k=6,distance_upper_bound=700)
    hit=None
    for d,j in zip(ds,js):
        if not np.isfinite(d): continue
        c=C[j]
        same=(c['g']=='C')==(g=='C')
        if same and (d<=60 or (d<=(700 if g=='C' else 400) and (toks(n)&toks(c['n']) or (g!='C' and norm(n)==norm(c['n']))))): hit=j;break
    if hit is not None:
        c=C[hit]
        if 'ov' not in c['src']: c['src'].append('ov')
        c['w']=c['w'] or w
        if c['g'] in ('V','F') and g not in ('V','F','C'): c['g']=g;c['gev']='name in Overture'
        merged+=1;continue
    if g=='C':
        if not re.match(r'^(IGLESIA|PARROQUIA|BASILICA|SANTUARIO|CATEDRAL)',t) or cf<0.7 or CHAP.match(t): continue
        if (np.isfinite(ds[0]) and ds[0]<250): continue
    add.append(dict(n=n,g=g,src=['ov'],la=la,lo=lo,p='building' if False else 'listing',w=w,osm='',ovid=oid,cf=cf))
# dedupe Overture adds among themselves
fin=[];ft=[]
for a in sorted(add,key=lambda a:-a['cf']):
    if any(norm(a['n'])==norm(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<(1500 if a['g']=='C' else 500) for b in fin): continue
    fin.append(a)
C+=fin
print('overture merged',merged,'added',len(fin))
for c in C:
    if c['g']=='C' and 'gc' not in c['src'] and 'rc' not in c['src']: c['cev']='other'
WC=json.load(open('/tmp/ba/webcheck.json')) if __import__('os').path.exists('/tmp/ba/webcheck.json') else {}
WMAP={v['w']:v for v in WC.values()};nweb=0
for c in C:
    v=WMAP.get(c['w'])
    if not v or not v['hits'] or c['g']!='V': continue
    ks={k for k,h in v['hits'] if h not in ('PENTECOSTAL','IGLESIA PENTECOSTAL','CONGREGACIONAL','REFORMADA','BAUTISTAS')}
    if c['g']=='V': ks|={k for k,h in v['hits'] if h in ('PENTECOSTAL','IGLESIA PENTECOSTAL')}
    if len(ks)==1:
        k=ks.pop()
        if k!=c['g'] and not (c['g']=='T' and k=='T'): c['g']=k;c['gev']='church website';nweb+=1
print('website upgrades',nweb)
print(len(C),collections.Counter(c['g'] for c in C).most_common())
print(collections.Counter(tuple(sorted(c['src'])) for c in C))
json.dump(C,open('/tmp/ba/churches0.json','w'),ensure_ascii=False)
