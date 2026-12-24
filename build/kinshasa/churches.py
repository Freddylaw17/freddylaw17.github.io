# Kinshasa churches: GRID3 COD Religious Centers v1.0 (field survey 2022, CC BY 4.0), OpenStreetMap, Overture Maps places; merged;
# non-mainstream groups and non-congregations left out.
import json,re,collections,sys,math,duckdb
sys.path.insert(0,'/tmp/ks/build');from classify import classify,norm
import geopandas as gpd
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
import numpy as np
A=json.load(open('/tmp/ks/areas.json'));PROV=prep(unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0008))
K=math.cos(math.radians(4.35))
xy=lambda la,lo:(la*110574,lo*111320*K)
def inside(la,lo): return PROV.contains(Point(lo,la))
def ok_web(w):
    if not w or '@' in w: return ''
    w=w.strip()
    if re.search(r'wikipedia|google\.|goo\.gl|wa\.me|whatsapp|tel:|linktr\.ee/?$|^https?://(www\.)?(gmail|yahoo|hotmail|outlook|facebook|instagram|youtube|tiktok|twitter|x)\.com/?$',w): return ''
    return w if w.startswith('http') else 'https://'+w
DROP=collections.Counter();DROPN=collections.defaultdict(list)
def drop(k,n): DROP[k]+=1;DROPN[k].append(n)
STOP={'EGLISE','LA','LE','LES','DE','DU','DES','L','D','ET','EN','AU','PAROISSE','CATHOLIQUE','KINSHASA','CONGO','RDC','ST','STE','SAINT','SAINTE','CENTRE','MINISTERE','INTERNATIONAL','CHAPELLE','ASSEMBLEE','COMMUNAUTE','EVANGELIQUE','CHRETIENNE','DIEU','JESUS','CHRIST','ECC','CBCO','CBFC','CADC','CEC','CEAC','ENA','LOCALE','CITE','MISSION','NEO','APOSTOLIQUE','ETERNEL','OFFICIEL','EME','ESPRIT','NOUVELLE','VIE'}
def toks(s): return {w for w in norm(s).split() if len(w)>2 and w not in STOP}
PH=re.compile(r'[\s,.;:–-]*(\+?243[\s-]?|0)[89]\d[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b')
C=[]
# 1 GRID3 field survey (2022)
g=gpd.read_file('/tmp/ks/raw/grid3_cod_kinshasa_religious_centers_v1_0.gpkg')
for _,r in g.iterrows():
    n=PH.sub('',str(r.centrerel or '')).strip(' ,.-')
    if r.reltype!='Église': drop('grid3 not a church',n);continue
    if not inside(r.lat,r.lon): drop('grid3 outside',n);continue
    gg,why=classify(n,'','',why=True)
    if gg.startswith('X') or gg=='?': drop('grid3 '+gg,n);continue
    C.append(dict(n=n,g=gg,why=why,src=['g3'],la=float(r.lat),lo=float(r.lon),p='building',w='',osm='',g3=r.grid3id))
ng=len(C);print('grid3 kept',ng)
def merge_into(items,maxd_same=40,maxd_tok=300):
    tree=cKDTree([xy(c['la'],c['lo']) for c in C]);add=[];m=0
    for o in items:
        ds,js=tree.query(xy(o['la'],o['lo']),k=6,distance_upper_bound=maxd_tok);hit=None
        for d,j in zip(ds,js):
            if not np.isfinite(d) or j>=len(C): continue
            c=C[j]
            if d<=maxd_same and (o['g']==c['g'] or 'V' in (o['g'],c['g'])): hit=j;break
            if toks(o['n'])&toks(c['n']) and (o['g']==c['g'] or 'V' in (o['g'],c['g']) or 'N' in (o['g'],c['g'])): hit=j;break
        if hit is not None:
            c=C[hit];s=o['src'][0]
            if s not in c['src']: c['src'].append(s)
            c['w']=c['w'] or o['w']
            if s=='osm' and not c['osm']: c['osm']=o['osm'];c['la'],c['lo']=o['la'],o['lo']
            if c['g'] in ('V','N') and o['g'] not in ('V','N'): c['g']=o['g'];c['why']=o['why'];c['alt']=o['n']
            if len(o['n'])>len(c['n'])+3 and s=='osm' and c['src'][0]=='g3' and o['g']==c['g']: c['alt']=c['n'];c['n']=o['n']
            m+=1;continue
        add.append(o)
    return m,add
# 2 OpenStreetMap
seen=set();osm=[]
for k,i,la,lo,t in json.load(open('/tmp/ks/osm_pow.json')):
    if (k,i) in seen: continue
    seen.add((k,i))
    if not inside(la,lo): continue
    n=PH.sub('',(t.get('name') or t.get('name:fr') or '').strip()).strip(' ,.-')
    if not n or t.get('disused') or t.get('abandoned') or 'disused:amenity' in t: drop('osm no name or disused',n);continue
    w=ok_web(t.get('website') or t.get('contact:website') or '')
    gg,why=classify(n,t.get('denomination',''),w,why=True)
    if gg.startswith('X') or gg=='?': drop('osm '+gg,n);continue
    osm.append(dict(n=n,g=gg,why=why,src=['osm'],la=la,lo=lo,p='building',w=w,osm=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',den=t.get('denomination','')))
m,add=merge_into(osm);C+=add;print('osm merged',m,'added',len(add))
# 3 Overture
con=duckdb.connect();ov=[]
for oid,n,cat,cf,ws,la,lo in con.execute("select id,name,cat,confidence,websites,la,lo from '/tmp/ks/raw/ov.parquet'").fetchall():
    if not n or la is None or not inside(la,lo): continue
    n=PH.sub('',n).strip(' ,.-')
    n=unicodedata_n=n
    w=ok_web((ws or [''])[0])
    gg,why=classify(n,'',w,why=True)
    if gg.startswith('X') or gg=='?': drop('ov '+gg,n);continue
    t=norm(n)
    strong=re.search(r'\bEGLISE|\bPAROISSE|\bCATHEDRALE|\bCHAPELLE|\bASSEMBLEE|\bCHURCH|\bTEMPLE\b|\bSANCTUAIRE|\bCOMMUNAUTE|\bMINISTERE|\bMINISTRIES|\bCENTRE EVANGELIQUE|\bCENTRE MISSIONNAIRE|\bCITE BETHEL|\bECC\b|\bCBCO\b|\bCBFC\b|\bCADC\b|\bCEPAC\b|\bACK\b|\bICC\b|IMPACT CENTRE|\bCEC\b|NEO ?APOSTOL|ADVENTISTE|VAINQUEURS',t)
    if cat=='religious_organization' and (cf<0.5 or not strong): drop('ov weak organisation',n);continue
    if cf<(0.4 if strong else 0.5): drop('ov low confidence',n);continue
    ov.append(dict(n=n,g=gg,why=why,src=['ov'],la=la,lo=lo,p='address',w=w,osm='',ovid=oid,cf=cf))
m,add=merge_into(ov);print('ov merged',m)
fin=[]
for a in sorted(add,key=lambda a:-a['cf']):
    if any(norm(a['n'])==norm(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<500 for b in fin): drop('ov duplicate',a['n']);continue
    fin.append(a)
C+=fin;print('ov added',len(fin))
# Overture listings stacked on one shared point (a default city or district centre): place unknown
stk=collections.Counter((round(c['la'],4),round(c['lo'],4)) for c in C if c['src']==['ov'])
for c in C:
    if c['src']==['ov'] and stk[(round(c['la'],4),round(c['lo'],4))]>=4: c['la']=c['lo']=None;c['p']='none'
dd=[];seen=set()
for c in C:
    k=(norm(c['n']),c['p'])
    if c['p']=='none' and k in seen: drop('ov duplicate (unplaced)',c['n']);continue
    seen.add(k);dd.append(c)
C=dd
# names in GRID3 are often written without "Église": keep as recorded, but tidy capitals of acronyms
AC={'Cbco':'CBCO','Cbfc':'CBFC','Ecc':'ECC','Cadc':'CADC','Ack':'ACK','Cec':'CEC','Ceac':'CEAC','Cpk':'CPK','Fepaco':'FEPACO','Cepac':'CEPAC','Icc':'ICC','Ena':'ENA','Rdc':'RDC'}
import unicodedata
for c in C:
    c['n']=re.sub(r'\s+',' ',unicodedata.normalize('NFKC',c['n'])).strip(' •·*|-–_"')
    c['n']=re.sub(r'\b('+'|'.join(AC)+r')\b',lambda m:AC[m.group(1)],c['n'])
print('unplaced',sum(c['p']=='none' for c in C))
print(len(C),collections.Counter(c['g'] for c in C).most_common())
print(collections.Counter(tuple(sorted(c['src'])) for c in C))
print(DROP.most_common())
json.dump(C,open('/tmp/ks/churches0.json','w'),ensure_ascii=False)
json.dump(DROPN,open('/tmp/ks/dropped.json','w'),ensure_ascii=False,indent=0)
