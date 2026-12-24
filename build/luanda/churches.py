# Luanda churches: GCatholic.org (Catholic churches with a Plus Code), OpenStreetMap, Overture Maps places; merged;
# non-mainstream groups and non-congregations left out.
import json,re,collections,sys,math,duckdb,unicodedata
sys.path.insert(0,'/tmp/lu/build');from classify import classify,norm
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
import numpy as np
A=json.load(open('/tmp/lu/areas.json'));PROV=prep(unary_union([wkt.loads(a['geom']) for a in A]).buffer(0.0008))
K=math.cos(math.radians(8.9))
xy=lambda la,lo:(la*110574,lo*111320*K)
def inside(la,lo): return PROV.contains(Point(lo,la))
def ok_web(w):
    if not w or '@' in w: return ''
    w=w.strip()
    if re.search(r'wikipedia|google\.|goo\.gl|wa\.me|whatsapp|tel:|linktr\.ee/?$|^https?://(www\.)?(gmail|yahoo|hotmail|outlook|facebook|instagram|youtube|tiktok|twitter|x)\.com/?$',w): return ''
    return w if w.startswith('http') else 'https://'+w
DROP=collections.Counter();DROPN=collections.defaultdict(list)
def drop(k,n): DROP[k]+=1;DROPN[k].append(n)
STOP={'IGREJA','A','O','AS','OS','DA','DO','DAS','DOS','DE','E','EM','PAROQUIA','CATOLICA','LUANDA','ANGOLA','SAO','SANTO','SANTA','CENTRO','MINISTERIO','INTERNACIONAL','CAPELA',
 'ASSEMBLEIA','CONGREGACAO','EVANGELICA','CRISTA','DEUS','JESUS','CRISTO','ADP','ADPM','IASD','IEBA','IECA','IMU','PENTECOSTAL','METODISTA','UNIDA','ADVENTISTA','SETIMO','DIA','MISSAO','CATEDRAL','NOVA','VIDA','ESPIRITO','REINO','UNIVERSAL'}
def toks(s): return {w for w in norm(s).split() if len(w)>2 and w not in STOP}
PH=re.compile(r'[\s,.;:–-]*(\+?244[\s-]?)?9\d{2}[\s-]?\d{3}[\s-]?\d{3}\b')
C=[]
# 1 GCatholic.org
for r in json.load(open('/tmp/lu/raw/gcatholic.json')):
    n=r['nm'].split('<br>')[0].strip()
    if not inside(r['la'],r['lo']): drop('gc outside',n);continue
    ty=r['type'].lower()
    if not re.search(r'parish|church|cathedral|shrine|basilica|chapel',ty) or re.search(r'cemetery|school|monastery|convent|seminary',ty) and 'church' not in ty: drop('gc not a church',n+' | '+r['type']);continue
    C.append(dict(n=n,g='C',why='dir',src=['gc'],la=r['la'],lo=r['lo'],p='building',w='',osm='',gc=r['id'],fed=re.sub(r'\s+',' ',r['jur']).strip()))
print('gcatholic kept',len(C))
def merge_into(items,maxd_same=40,maxd_tok=300):
    if not C: return 0,items
    tree=cKDTree([xy(c['la'],c['lo']) for c in C]);add=[];m=0
    for o in items:
        ds,js=tree.query(xy(o['la'],o['lo']),k=6,distance_upper_bound=maxd_tok);hit=None
        for d,j in zip(ds,js):
            if not np.isfinite(d) or j>=len(C): continue
            c=C[j]
            if d<=maxd_same and (o['g']==c['g'] or 'V' in (o['g'],c['g'])): hit=j;break
            if toks(o['n'])&toks(c['n']) and (o['g']==c['g'] or 'V' in (o['g'],c['g']) or 'N' in (o['g'],c['g'])): hit=j;break
            if o['g']==c['g']=='C' and d<=150 and norm(o['n']) in ('IGREJA CATOLICA','CATOLICA','IGREJA CATHOLICA','PAROQUIA'): hit=j;break
        if hit is not None:
            c=C[hit];s=o['src'][0]
            if s not in c['src']: c['src'].append(s)
            c['w']=c['w'] or o['w']
            if s=='osm' and not c['osm']: c['osm']=o['osm']
            if c['g'] in ('V','N') and o['g'] not in ('V','N'): c['g']=o['g'];c['why']=o['why'];c['alt']=o['n']
            if len(o['n'])>len(c['n'])+3 and s=='osm' and c['src'][0]=='ov' and o['g']==c['g']: c['alt']=c['n'];c['n']=o['n']
            m+=1;continue
        add.append(o)
    return m,add
# 2 OpenStreetMap
seen=set();osm=[]
for k,i,la,lo,t in json.load(open('/tmp/lu/osm_pow.json')):
    if (k,i) in seen: continue
    seen.add((k,i))
    if not inside(la,lo): continue
    n=PH.sub('',(t.get('name') or t.get('name:pt') or '').strip()).strip(' ,.-')
    if not n or t.get('disused') or t.get('abandoned') or 'disused:amenity' in t: drop('osm no name or disused',n);continue
    w=ok_web(t.get('website') or t.get('contact:website') or '')
    gg,why=classify(n,t.get('denomination',''),w,why=True)
    if gg.startswith('X') or gg=='?': drop('osm '+gg,n);continue
    osm.append(dict(n=n,g=gg,why=why,src=['osm'],la=la,lo=lo,p='building',w=w,osm=f'{ {"n":"node","w":"way","r":"relation"}[k]}/{i}',den=t.get('denomination','')))
m,add=merge_into(osm);C+=add;print('osm merged',m,'added',len(add))
# 3 Overture
con=duckdb.connect();ov=[]
for oid,n,cat,cf,ws,la,lo in con.execute("select id,name,cat,confidence,websites,la,lo from '/tmp/lu/raw/ov.parquet'").fetchall():
    if not n or la is None or not inside(la,lo): continue
    n=PH.sub('',unicodedata.normalize('NFKC',n)).strip(' ,.-')
    w=ok_web((ws or [''])[0])
    gg,why=classify(n,'',w,why=True)
    if gg.startswith('X') or gg=='?': drop('ov '+gg,n);continue
    t=norm(n)
    strong=re.search(r'\bIGREJA|\bPAROQUIA|\bCATEDRAL|\bCAPELA|\bASSEMBLEIA|\bCHURCH|\bTEMPLO\b|\bTABERNACULO|\bSANTUARIO|\bCONGREGACAO|\bMINISTERIO|\bMINISTRIES|\bCENTRO\b|\bMISSAO\b|\bIASD\b|\bADP\w*\b|\bIEBA\b|\bIECA\b|\bIEIA\b|\bIERA\b|\bIMU\b|\bIURD\b|\bIMPD\b|\bPIB\b|ADVENTIST|METODIST|BAPTIST|BATISTA|PENTECOST|UNIVERSAL|BOM DEUS|EMBASSY|QUADRANGULAR',t)
    if cat=='religious_organization' and (cf<0.5 or not strong): drop('ov weak organisation',n);continue
    if cf<(0.4 if strong else 0.5): drop('ov low confidence',n);continue
    ov.append(dict(n=n,g=gg,why=why,src=['ov'],la=la,lo=lo,p='address',w=w,osm='',ovid=oid,cf=cf))
m,add=merge_into(ov);print('ov merged',m)
fin=[]
for a in sorted(add,key=lambda a:-a['cf']):
    if any(norm(a['n'])==norm(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<500 for b in fin): drop('ov duplicate',a['n']);continue
    fin.append(a)
C+=fin;print('ov added',len(fin))
stk=collections.Counter((round(c['la'],4),round(c['lo'],4)) for c in C if c['src']==['ov'])
for c in C:
    if c['src']==['ov'] and stk[(round(c['la'],4),round(c['lo'],4))]>=4: c['la']=c['lo']=None;c['p']='none'
dd=[];seen=set()
for c in C:
    k=(norm(c['n']),c['p'])
    if c['p']=='none' and k in seen: drop('ov duplicate (unplaced)',c['n']);continue
    seen.add(k);dd.append(c)
C=dd
for c in C:
    c['n']=re.sub(r'\s+',' ',unicodedata.normalize('NFKC',c['n'])).strip(' •·*|-–_"\\/')
    c['n']=re.sub(r'(?<=[a-zà-ú])ÉL|(?<=[A-Za-z])GraÇA',lambda m:m.group(0).lower(),c['n'])
print('unplaced',sum(c['p']=='none' for c in C))
print(len(C),collections.Counter(c['g'] for c in C).most_common())
print(collections.Counter(tuple(sorted(c['src'])) for c in C))
print(DROP.most_common())
json.dump(C,open('/tmp/lu/churches0.json','w'),ensure_ascii=False)
json.dump(DROPN,open('/tmp/lu/dropped.json','w'),ensure_ascii=False,indent=0)
