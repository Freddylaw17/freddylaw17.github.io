# Greater Accra churches: OpenStreetMap, Overture Maps places; merged; non-mainstream and non-congregations left out
import json,re,collections,sys,math,duckdb,unicodedata
sys.path.insert(0,'/tmp/acc/build');from classify import classify,norm,FAMS
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
import numpy as np
A=json.load(open('/tmp/acc/districts.json'));CTY=prep(unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0008))
K=math.cos(math.radians(5.6))
xy=lambda la,lo:(la*110574,lo*111320*K)
def inside(la,lo): return CTY.contains(Point(lo,la))
def ok_web(w):
    if not w or '@' in w: return ''
    w=w.strip()
    if re.search(r'wikipedia|google\.|goo\.gl|wa\.me|whatsapp|tel:|linktr\.ee/?$|^https?://(www\.)?(gmail|yahoo|hotmail|outlook|facebook|instagram|youtube|tiktok|twitter|x)\.com/?$',w): return ''
    return w if w.startswith('http') else 'https://'+w
DROP=collections.Counter();DROPN=collections.defaultdict(list)
def drop(k,n):
    DROP[k]+=1;DROPN[k].append(n)
C=[]
C=[];ngc=0
# 2 OpenStreetMap
seen=set();osm=[]
for k,i,la,lo,t in json.load(open('/tmp/acc/osm_pow.json')):
    if (k,i) in seen: continue
    seen.add((k,i))
    if not inside(la,lo): continue
    n=(t.get('name') or t.get('name:en') or t.get('name:tw') or '').strip()
    if not n or t.get('disused') or t.get('abandoned') or 'disused:amenity' in t: drop('osm no name or disused',n);continue
    w=ok_web(t.get('website') or t.get('contact:website') or '')
    g,why=classify(n,t.get('denomination',''),w,why=True)
    if g.startswith('X') or g=='?': drop('osm '+g,n);continue
    osm.append(dict(n=n,g=g,why=why,src=['osm'],la=la,lo=lo,p='building',w=w,osm=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',den=t.get('denomination',''),bld=t.get('building','')))
STOP={'CHURCH','THE','OF','AND','PARISH','CATHOLIC','GHANA','ACCRA','TEMA','COP','PCG','ICGC','PIWC','AG','TAC','SDA','METHODIST','PRESBYTERIAN','PENTECOST','APOSTOLIC','ASSEMBLIES','CONGREGATION','SOCIETY','CH','ST','SAINT','HOLY','CENTRE','CENTER','MINISTRIES','MINISTRY','INTERNATIONAL','ACK','PCEA','AIC','SDA','KAG','PEFA','FGCK','CHAPEL','ASSEMBLY','KANISA','LA','YA','GOD','JESUS','CHRIST','GOSPEL'}
def toks(s): return {w for w in norm(s).split() if len(w)>2 and w not in STOP}
keepo=osm;used=set()
C+=keepo
print('gc',ngc,'gc matched to osm',len(used),'osm kept',len(keepo))
# 3 Overture
con=duckdb.connect()
OV=con.execute("select id,name,cat,confidence,websites,la,lo from '/tmp/acc/raw/ov.parquet'").fetchall()
tree=cKDTree([xy(c['la'],c['lo']) for c in C]);add=[];merged=0
for oid,n,cat,cf,ws,la,lo in OV:
    if not n or la is None or not inside(la,lo): continue
    if cat not in ('christian_place_of_worship','religious_organization','place_of_worship'): continue
    w=ok_web((ws or [''])[0])
    g,why=classify(n,'',w,why=True)
    if g.startswith('X') or g=='?': drop('ov '+g,n);continue
    t=norm(n)
    if cat=='religious_organization' and (cf<0.5 or not re.search(r'CHRISTIAN CENT|\bASAFO\b|GEMEINDE|EGLISE|IGLESIA|IGREJA|\bEMBASSY\b|\bBRANCH\b|\bPASTURES\b|\bICGC\b|\bFGC\b|LIVING STREAMS|\bCHURCH|\bPARISH|\bCATHEDRAL|\bCHAPEL|\bASSEMBLY|\bTABERNACLE|\bSANCTUARY|\bTEMPLE\b|\bALTAR|\bWORSHIP|\bFELLOWSHIP|\bSDA\b|\bCOP\b|\bPIWC\b|\bICGC\b|\bPCG\b|\bTAC\b|\bAG\b|\bCONGREGATION\b|\bSOCIETY\b|\bCITADEL|PENTECOST|PRESBYTERIAN|METHODIST|CATHOLIC|ANGLICAN|BAPTIST|ADVENTIST|DELIVERANCE|CHRIST EMBASSY|\bWINNERS\b|\bRCCG\b|ASSEMBLIES|MIRACLE|\bMINISTRIES\b|\bMINISTRY\b|\bREVIVAL|LIGHTHOUSE|ROYALHOUSE|ACTION CHAPEL|PEREZ',t)): drop('ov weak organisation',n);continue
    if cf<(0.4 if re.search(r'\bCHURCH|\bPARISH|\bSDA\b|\bCOP\b|\bPIWC\b|\bICGC\b|\bPCG\b|\bTAC\b|\bAG\b|PENTECOST|PRESBYTERIAN|METHODIST|CATHOLIC|ANGLICAN|ASSEMBLY|CONGREGATION|SOCIETY|CHAPEL',t) else 0.5): drop('ov low confidence',n);continue
    ds,js=tree.query(xy(la,lo),k=6,distance_upper_bound=600);hit=None
    for d,j in zip(ds,js):
        if not np.isfinite(d): continue
        c=C[j]
        if d<=40 and (g==c['g'] or 'V' in (g,c['g']) or 'N' in (g,c['g'])): hit=j;break
        if toks(n)&toks(c['n']) and (g==c['g'] or 'V' in (g,c['g'])) and d<=(600 if g=='C' else 350): hit=j;break
    if hit is not None:
        c=C[hit]
        if 'ov' not in c['src']: c['src'].append('ov')
        c['w']=c['w'] or w
        if c['g'] in ('V','N') and g not in ('V','N'): c['g']=g;c['why']='name in Overture';c['ovn']=n
        merged+=1;continue
    add.append(dict(n=n,g=g,why=why,src=['ov'],la=la,lo=lo,p='address',w=w,osm='',ovid=oid,cf=cf))
fin=[]
for a in sorted(add,key=lambda a:-a['cf']):
    if any(norm(a['n'])==norm(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<500 for b in fin): drop('ov duplicate',a['n']);continue
    fin.append(a)
C+=fin
# names: strip phone numbers that some listings put in the name
PH=re.compile(r'[\s,.;:–-]*(\+?233[\s-]?|0)[235]\d[\s-]?\d{3}[\s-]?\d{4}\b')
for c in C: c['n']=re.sub(r'\s+',' ',PH.sub('',unicodedata.normalize('NFKC',c['n']))).strip(' ,.-_')
# Overture listings stacked on one point (a default town or district centre, not the church): place unknown
OUTSIDE=r'\b(KASOA|KUMASI|TAKORADI|SEKONDI|CAPE COAST|KOFORIDUA|HO\b|TAMALE|SUNYANI|NSAWAM|AKOSOMBO|WINNEBA|AWUTU|BAWJIASE|BUDUBURAM|OFAAKOR|NKAWKAW|OBUASI|TECHIMAN|AFLAO|KETA|SOGAKOPE|ABURI|ADEISO|SUHUM|MAMPONG|AKIM|AKWAPIM|AKUAPEM|LOME|TOGO|NIGERIA|LAGOS)'
stk=collections.Counter((round(c['la'],4),round(c['lo'],4)) for c in C if c['src']==['ov'])
keep=[]
for c in C:
    if c['src']==['ov'] and re.search(OUTSIDE,norm(c['n'])): drop('ov named place outside Kampala',c['n']);continue
    if c['src']==['ov'] and stk[(round(c['la'],4),round(c['lo'],4))]>=4:
        if re.search(OUTSIDE,norm(c['n'])): pass
        c['la']=c['lo']=None;c['p']='none'
    keep.append(c)
C=keep
dd=[];seen=set((norm(c['n']),'none') for c in C if c['p']!='none')
for c in C:
    k=(norm(c['n']),c['p'])
    if c['p']=='none' and k in seen: drop('ov duplicate (unplaced)',c['n']);continue
    seen.add(k);dd.append(c)
C=dd
print('unplaced (stacked points)',sum(c['p']=='none' for c in C))
print('overture merged',merged,'added',len(fin))
print(len(C),collections.Counter(c['g'] for c in C).most_common())
print(collections.Counter(tuple(sorted(c['src'])) for c in C))
print(DROP.most_common())
json.dump(C,open('/tmp/acc/churches0.json','w'),ensure_ascii=False)
json.dump(DROPN,open('/tmp/acc/dropped.json','w'),ensure_ascii=False,indent=0)
