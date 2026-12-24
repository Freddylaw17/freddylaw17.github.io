# Merge church lists for the City of Johannesburg: Catholic Archdiocese of Johannesburg directory, Reformed Churches in
# South Africa (GKSA) church pages, OpenStreetMap places of worship and Overture Maps places (Meta/Microsoft listings).
# Classify into families and named denominations; leave out non-mainstream groups and non-congregations; place; dedupe.
import json,re,math,collections,importlib.util,duckdb,numpy as np,html
from shapely.geometry import Point,shape
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
from rapidfuzz import fuzz
B='/mnt/project-files/johannesburg-church-map/build/';W='/tmp/jhb/work/';O='/tmp/jhb/'
def mod(n):
    s=importlib.util.spec_from_file_location(n,B+n+'.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
cl=mod('classify');gc=mod('geocode')
A=json.load(open(W+'areas.json'))['features'];AP=[shape(f['geometry']) for f in A];AT=STRtree(AP)
def area(la,lo):
    if la is None: return None
    p=Point(lo,la)
    for i in AT.query(p):
        if AP[i].contains(p): return A[i]['properties']
def xy(la,lo): return (la*111200,lo*111320*math.cos(math.radians(26.2)))
drop=collections.Counter()
GEN=re.compile(r"\b(THE|CHURCH|CHURCHES|OF|AND|IN|PARISH|ST|SAINT|CATHOLIC|ROMAN|CHAPEL|JOHANNESBURG|JHB|JOBURG|SOUTH AFRICA|SA|INTERNATIONAL|INT L|INTL|MINISTRIES|MINISTRY|GEMEENTE|KERK|ASSEMBLY|CENTRE|CENTER|FAMILY|COMMUNITY|EST|ESTABLISHED|\d+)\b")
def core(n): return re.sub(r'\s+',' ',GEN.sub(' ',cl.norm(n))).strip()
def toks(n): return set(core(n).split())-{''}
def ok_web(w):
    w=(w or '').strip()
    if not w or re.search(r'facebook|instagram|wa\.me|whatsapp|google\.|goo\.gl|linktr|youtube|tiktok|twitter|x\.com',w,re.I): return ''
    if not w.lower().startswith('http'): w='http://'+w
    return w
C=[]
def add(**k):
    d=dict(n='',g='I',nw='',nws='',la=None,lo=None,p='building',src=[],dn='',a='',w='',osm='',ov='',cf=1.0);d.update(k);C.append(d);return d
# ---------- 1 OpenStreetMap
for typ,i,la,lo,t in json.load(open(O+'osm_pow.json')):
    nm=(t.get('name') or t.get('name:en') or '').strip();den=t.get('denomination','')
    if not area(la,lo): continue
    if not nm: drop['OSM: no name']+=1;continue
    g,nw,nws=cl.classify(nm,den,t.get('website',''))
    if g.startswith('X'): drop['OSM: non-mainstream group or other faith']+=1;continue
    if cl.NOTCONG.search(cl.norm(nm)) and not cl.CHURCHWORD.search(cl.norm(nm)): drop['OSM: not a congregation (school, office, chapel of an institution)']+=1;continue
    if re.search(r'ruin|former|disused',nm,re.I) or t.get('disused') or t.get('abandoned'): drop['OSM: former church']+=1;continue
    a=' '.join(x for x in [t.get('addr:housenumber',''),t.get('addr:street',''),t.get('addr:suburb','')] if x)
    add(n=nm,g=g,nw=nw,nws=nws,la=la,lo=lo,p='building',src=['osm'],a=a,w=ok_web(t.get('website') or t.get('contact:website')),osm='%s/%d'%({'n':'node','w':'way','r':'relation'}[typ],i),den=den)
nosm=len(C);print('osm kept',nosm)
def nearest(la,lo,R,pred):
    best=None
    for c in C:
        if c['la'] is None: continue
        d=math.dist(xy(la,lo),xy(c['la'],c['lo']))
        if d<=R and pred(c,d) and (best is None or d<best[0]): best=(d,c)
    return best
# ---------- 2 Catholic Archdiocese directory
CD=json.load(open(W+'cat_dir.json'))
ncat=0
for e in CD:
    t=html.unescape(e['n']).replace('*','').strip()
    m=re.match(r'^(.+?)\s+[\u2013-]\s+(.+?)(\s+Est\.?\s*\d{4}.*)?$',t)
    if not m: continue
    place,name=m.group(1).strip(),m.group(2).strip()
    if not re.search(r'church|cathedral|parish|chapel|mission|shrine',name,re.I) or re.search(r'sisters|brothers|community|convent|school|centre|residence|novitiate|house|formation|college|office',name,re.I):
        continue
    if place.lower() in('cathedral',): place='Berea'
    place={'Bez-Valley':'Bezuidenhout Valley','Lenasia Golden Highway':'Lenasia'}.get(place,place)
    q1='%s, %s, Johannesburg'%(re.sub(r'\s+Catholic Church$','',name),place);q2='%s, Gauteng'%place
    r1=gc.geo(q1);r2=gc.geo(q2) if not any(x['key']=='amenity' for x in r1) else []
    la=lo=None;p='none'
    for x in r1:
        if x['key']=='amenity' and x['val']=='place_of_worship': la,lo,p=x['la'],x['lo'],'address';break
    if la is None and r2: la,lo,p=r2[0]['la'],r2[0]['lo'],'loc'
    if la is None and r1: la,lo,p=r1[0]['la'],r1[0]['lo'],'loc'
    if la is None:
        r3=gc.geo(place+', Johannesburg')
        if r3: la,lo,p=r3[0]['la'],r3[0]['lo'],'loc'
    if la is None: drop['Catholic: place not found']+=1;continue
    ar=area(la,lo)
    if not ar: drop['Catholic: parish outside the City of Johannesburg']+=1;continue
    nm=name if re.search(r'catholic|cathedral',name,re.I) else name+' Catholic Church'
    nm=nm+', '+place if place.lower() not in nm.lower() else nm
    hit=nearest(la,lo,600 if p=='address' else 2500,lambda c,d:c['g']=='C' and (d<80 or toks(name)&toks(c['n'])) and 'cat' not in c['src'])
    if hit:
        c=hit[1];c['src'].append('cat');c['n']=nm;c['nw']='Catholic Archdiocese of Johannesburg';c['nws']='directory';c['dn']='Catholic Archdiocese of Johannesburg (catholicjhb.org.za directory)';c['w']=c['w'] or ok_web(e.get('w'))
    else:
        add(n=nm,g='C',nw='Catholic Archdiocese of Johannesburg',nws='directory',la=la,lo=lo,p=p,src=['cat'],dn='Catholic Archdiocese of Johannesburg (catholicjhb.org.za directory)',w=ok_web(e.get('w')))
    ncat+=1
print('catholic directory parishes in city',ncat)
# ---------- 3 GKSA
for e in json.load(open(W+'gksa.json')):
    if not e['la'] or not area(e['la'],e['lo']): continue
    nm=e['n'];nm=nm if re.search(r'kerk|church|eglise',nm,re.I) else 'Gereformeerde Kerk '+nm
    hit=nearest(e['la'],e['lo'],150,lambda c,d:c['g'] in('R','I','V'))
    dn='Reformed Churches in South Africa (gksa.org.za church list)'
    if hit:
        c=hit[1];c['src'].append('gksa');c['g']='R';c['nw']='Reformed Churches in South Africa (GKSA)';c['nws']='directory';c['dn']=dn;c['n']=nm if 'osm' not in c['src'] or 'gereform' not in c['n'].lower() else c['n']
    else: add(n=nm,g='R',nw='Reformed Churches in South Africa (GKSA)',nws='directory',la=e['la'],lo=e['lo'],p='address',src=['gksa'],dn=dn,a=e['a'],w='https://gksa.org.za/kerke/'+e['slug'])
# ---------- 4 Overture
con=duckdb.connect()
OV=con.execute("select id,name,cat,confidence,websites,la,lo,addresses,operating_status from '/tmp/jhb/raw/ov.parquet'").fetchall()
tree=cKDTree([xy(c['la'],c['lo']) for c in C if c['la'] is not None]);IDX=[c for c in C if c['la'] is not None]
addv=[];merged=0
for oid,n,cat,cf,ws,la,lo,ad,st in OV:
    if not n or la is None or not area(la,lo): continue
    if st and st!='open': drop['Overture: marked closed']+=1;continue
    w=ok_web((ws or [''])[0]);t=cl.norm(n)
    g,nw,nws=cl.classify(n,'',w)
    if g.startswith('X'): drop['Overture: non-mainstream group or other faith']+=1;continue
    if cl.NOTCONG.search(t) and not re.search(r'\bCHURCH\b|\bKERK\b|CATHEDRAL|PARISH',t): drop['Overture: not a congregation (ministry, school, media, business)']+=1;continue
    ds,js=tree.query(xy(la,lo),k=6,distance_upper_bound=500)
    hit=None
    for d,j in zip(ds,js):
        if not np.isfinite(d): continue
        c=IDX[j];same=c['g']==g or 'I' in (c['g'],g)
        if same and (d<=60 or toks(n)&toks(c['n']) or fuzz.token_set_ratio(core(n),core(c['n']))>=80): hit=c;break
    if hit:
        if 'ov' not in hit['src']: hit['src'].append('ov')
        hit['w']=hit['w'] or w
        if hit['g']=='I' and g!='I': hit['g'],hit['nw'],hit['nws']=g,nw,nws
        elif not hit['nw'] and nw and hit['g']==g: hit['nw'],hit['nws']=nw,nws
        merged+=1;continue
    if cf<0.6 or not cl.CHURCHWORD.search(t): drop['Overture: low confidence or no church word in the name']+=1;continue
    if g=='C' and not re.search(r'CATHOLIC',t): drop['Overture: Catholic-sounding name without a parish match']+=1;continue
    addv.append(dict(n=re.sub(r'\s+',' ',n).strip(),g=g,nw=nw,nws=nws,la=la,lo=lo,p='listing',src=['ov'],dn='',a='',w=w,osm='',ov=oid,cf=cf))
fin=[]
for a in sorted(addv,key=lambda a:-a['cf']):
    if any(core(a['n'])==core(b['n']) and math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<1500 for b in fin): drop['Overture: same name listed twice nearby']+=1;continue
    if any(math.dist(xy(a['la'],a['lo']),xy(b['la'],b['lo']))<25 for b in fin): drop['Overture: second listing on the same spot']+=1;continue
    fin.append(a)
C+=fin
print('overture merged',merged,'added',len(fin))
# ---------- denomination or network read from the church's own website (webdenom.py)
import os
WD=json.load(open(W+'webdenom.json')) if os.path.exists(W+'webdenom.json') else {}
for c in C:
    k=c['w']
    if k in WD and not c['nw'] and c['g'] in('I','J','V','K','T','Z'): c['g'],c['nw'],c['nws']=WD[k][0],WD[k][1],'website'
# ---------- dedupe directory-only vs others with same core name within 300 m
out=[]
for c in C:
    if c['la'] is not None and any(core(c['n'])==core(o['n']) and core(c['n']) and math.dist(xy(c['la'],c['lo']),xy(o['la'],o['lo']))<300 for o in out): drop['duplicate listing']+=1;continue
    out.append(c)
C=out
FN={k:n for k,n,_ in cl.FAM}
for c in C:
    a=area(c['la'],c['lo']);c['ed']=a['id'] if a else '';c['b']=a['b'] if a else '';c['nt']=a['n'] if a else ''
    c['fm']=FN[c['g']]
    c['ti']='d' if ('cat' in c['src'] or 'gksa' in c['src']) else ('s' if 'osm' in c['src'] else 'v')
    c['t']={'C':'Catholic','O':'Orthodox and Eastern'}.get(c['g'],'Protestant, Pentecostal and African Initiated')
print('churches',len(C),collections.Counter(c['ti'] for c in C),collections.Counter(c['p'] for c in C))
print(collections.Counter(c['fm'] for c in C).most_common())
print('with named network',sum(1 for c in C if c['nw']),'network not identified',sum(1 for c in C if c['g']=='I'))
print(drop)
json.dump(dict(fam=cl.FAM,cong=C,drop=dict(drop)),open(W+'churches.json','w'),ensure_ascii=False)
