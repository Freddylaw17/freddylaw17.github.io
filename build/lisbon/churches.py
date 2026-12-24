import json,re,collections,sys,math,duckdb
sys.path.insert(0,'/tmp/lx/build');from classify import classify,norm,FAMS
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
import numpy as np
A=json.load(open('/tmp/lx/areas.json'));AML=prep(unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0008))
K=math.cos(math.radians(38.75))
xy=lambda la,lo:(la*111132,lo*111320*K)
def inside(la,lo): return AML.contains(Point(lo,la))
CHAP=re.compile(r'^(CAPELAS?|ERMIDA|ORATORIO|CRUZEIRO|NICHO|ALMINHAS|CAPELINHA|IGREJA DO ANTIGO|IGREJA DO CONVENTO|CONVENTO|MOSTEIRO)\b')
def ok_web(w):
    if not w or '@' in w: return ''
    w=w.strip()
    if re.search(r'patrimoniocultural|wikipedia|facebook\.com/pages|google\.|monumentos\.gov',w): return ''
    return w if w.startswith('http') else 'https://'+w
C=[]
# 1 GCatholic parish churches, cathedral, basilicas, shrines
for g in json.load(open('/tmp/lx/raw/gcatholic.json')):
    if g['typ'] in ('cs1','cs3') or not inside(g['la'],g['lo']): continue
    nm=g['names'];pt=[x for x in nm if not re.match(r'^(Parish|Basilica|Shrine|Patriarchal|Cathedral|Church|Co-Cathedral|Minor)',x)]
    par=next((x for x in pt if x.startswith('Paróquia')),'')
    n=pt[0] if pt else nm[0]
    C.append(dict(n=n,par=par,g='C',src=['gc'],la=g['la'],lo=g['lo'],p='building',w='',osm='',dio=g['dio'],gcu=g['url'],ap=g['approx']))
ngc=len(C)
# 2 OpenStreetMap
seen=set();osm=[]
for k,i,la,lo,t in json.load(open('/tmp/lx/osm_pow.json')):
    if (k,i) in seen: continue
    seen.add((k,i))
    if not inside(la,lo): continue
    n=t.get('name') or t.get('name:pt') or ''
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
def toks(s): return {w for w in norm(s).split() if len(w)>3 and w not in ('IGREJA','PAROQUIA','PAROQUIAL','MATRIZ','NOSSA','SENHORA','SANTA','SANTO','CAPELA')}
for o in sorted(osm,key=lambda o:0 if norm(o['n']).startswith(('IGREJA','MATRIZ','BASILICA','SE ')) else 1):
    if o['g']=='C':
        ds,js=gct.query(xy(o['la'],o['lo']),k=4,distance_upper_bound=350)
        hit=None
        for d,j in zip(np.atleast_1d(ds),np.atleast_1d(js)):
            if not np.isfinite(d) or j in used: continue
            if d<=120 or (toks(o['n'])&(toks(C[j]['n'])|toks(C[j]['par']))): hit=j;break
        if hit is not None:
            used.add(hit);c=C[hit];c['src'].append('osm');c['la'],c['lo']=o['la'],o['lo'];c['osm']=o['osm'];c['w']=c['w'] or o['w'];c['osmn']=o['n'];continue
        if CHAP.match(norm(o['n'])) or not re.match(r'^(IGREJA|PAROQUIA|SANTUARIO|BASILICA|SE |CAPELANIA|CATEDRAL|MOSTEIRO)',norm(o['n'])): continue
    keepo.append(o)
C+=keepo
print('gc',ngc,'gc matched to osm',len(used),'osm kept extra',len(keepo))
# 3 Overture
con=duckdb.connect()
OV=con.execute("select id,name,cat,confidence,websites,la,lo,addresses from '/tmp/lx/raw/ov.parquet'").fetchall()
tree=cKDTree([xy(c['la'],c['lo']) for c in C]);add=[];merged=0
STRONG=re.compile(r'\bIGREJA|\bPAROQUIA|\bASSEMBLEIA|\bAD\b|\bCHURCH|\bCOMUNIDADE CRISTA|\bMINISTERIO|\bBAPTIST|\bADVENTIST|\bEVANGELIC|\bCONGREGACAO|\bTEMPLO|\bCATEDRAL|\bBASILICA|\bSANTUARIO')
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
        if not re.match(r'^(IGREJA|BASILICA|SANTUARIO|SE )',t) or cf<0.7 or CHAP.match(t): continue
        if (np.isfinite(ds[0]) and ds[0]<250) or 'FATIMA' in t: continue
    add.append(dict(n=n,g=g,src=['ov'],la=la,lo=lo,p='building' if False else 'listing',w=w,osm='',ovid=oid,cf=cf))
# dedupe Overture adds among themselves
fin=[];ft=[]
for a in sorted(add,key=lambda a:-a['cf']):
    if any(norm(a['n'])==norm(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<(1500 if a['g']=='C' else 500) for b in fin): continue
    fin.append(a)
C+=fin
print('overture merged',merged,'added',len(fin))
for c in C:
    if c['g']=='C' and 'gc' not in c['src']: c['cev']='other'
print(len(C),collections.Counter(c['g'] for c in C).most_common())
print(collections.Counter(tuple(sorted(c['src'])) for c in C))
json.dump(C,open('/tmp/lx/churches0.json','w'),ensure_ascii=False)
