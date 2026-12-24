# Assemble D for phnom-penh/index.html: 105 sangkats + measures, churches, railway layer, two-part Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/pp/work/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'));CJ=json.load(open(W+'churches.json'));CH=CJ['ch'];AC=json.load(open(W+'access.json'))
FAM=[['C','Catholic','#b23a3a'],['A','Anglican','#6a3d9a'],['O','Orthodox','#8a6d1f'],['K','Khmer Evangelical Church (C&MA)','#2e8b57'],['B','Baptist','#d2691e'],['M','Methodist','#0f7c86'],['P','Presbyterian and Reformed','#1f5fa8'],['G','Pentecostal and charismatic','#c2185b'],['D','Seventh-day Adventist','#5d4037'],['F','Other Protestant (Lutheran, Mennonite, Nazarene, Salvation Army, Churches of Christ, Calvary Chapel)','#7a8b2e'],['I','Evangelical, network not identified','#455a64']]
FN={k:n for k,n,_ in FAM}
KHAN={'Doun Penh':'Daun Penh','Tuol Kouk':'Toul Kork','Saensokh':'Sen Sok','Prampir Meakkakra':'Prampir Makara','Pur Senchey':'Pou Senchey','Praek Pnov':'Prek Pnov','Chraoy Chongvar':'Chroy Changvar'}
for f in A['features']: f['properties']['b']=KHAN.get(f['properties']['b'],f['properties']['b'])
for b in BO: b['n']=KHAN.get(b['n'],b['n'])
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(tree.query(p.buffer(0.01)),key=lambda i:polys[i].distance(p),default=None)
    return feats[best]['properties'] if best is not None and polys[best].distance(p)<0.003 else None
def fold(s):
    import unicodedata;s=(s or '').replace('Đ','D').replace('đ','d');return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def slug(s): return re.sub(r'[^a-z0-9]+','-',fold(s).lower()).strip('-')[:50]
def srcname(c):
    return {('osm',):'OpenStreetMap only',('ov',):'Overture Maps listing only',('osm','ov'):'OpenStreetMap and Overture Maps'}[tuple(c['srcs'])]
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: print('outside',c['n']);continue
    sk='m' if c['srcs']==['osm','ov'] else c['srcs'][0]
    cid=(c['osm'].split(';')[0] if c['osm'] else 'ov-'+c['ov'].split(';')[0][:12])
    while cid in ids: cid+='x'
    ids.add(cid)
    t='Catholic' if c['g']=='C' else 'Orthodox' if c['g']=='O' else 'Anglican' if c['g']=='A' else 'Protestant'
    w=c.get('w') or ''
    if w and not re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',w,re.I): w=''
    if w and not w.lower().startswith('http'): w='http://'+w
    p='building' if (c.get('bld') or (c['osm'] and c['g'] in 'CAO')) else 'listing'
    sub=c.get('km') or ''
    if sub==c['name']: sub=''
    d=dict(id=cid,n=c['name'],g=c['g'],fm=FN[c['g']],dn=c['dn'],a=c.get('a',''),z='',b=a['b'],nt=a['n'],la=round(c['la'],6),lo=round(c['lo'],6),p=p,w=w,t=t,tb='name',ti='s',sk=sk,src=srcname(c),ev='osm' if c['osm'] else '',L=[],lt=[],lb='',sub=sub)
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['sk'] for d in out),collections.Counter(d['p'] for d in out),collections.Counter(d['b'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={};E_=[]
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['pop'];ok=pop>=1000;p['res']=pop>=1000
    gro=100*(p['wp25']-p['wp20'])/p['wp20'] if p['wp20']>0 else None
    m=dict(pop=[pop,None,p['res']],dens=[R(pop/p['km2']) if p['km2'] else None,None,p['res']],u15=[R(p['u15']),None,p['res']],o65=[R(p['o65']),None,p['res']],gro=[R(gro),None,p['res']],
           ch=[R(1e4*cnt.get(sid,0)/pop) if pop else None,None,p['res']],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,p['res']],beyond=[R(ac.get('beyond')),None,p['res']])
    rows[sid]=m
    if ok and gro is not None: E_.append(sid)
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='gro',extra=False):
    ac=AC[acckey];cols=[]
    MX=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'));cols.append(pct([ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MX*1.5 for s in E_]))
    cols.append(pct([rows[s][need][0] for s in E_]))
    if extra: cols.append(pct([ac[s]['beyond'] or 0 for s in E_]))
    return np.vstack(cols).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Children under 15 instead of growth',dict(need='u15')),('Residents with no church in walk added as a third part',dict(extra=True))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
PN=['residents per church','growth 2020-2025']
for i in range(2):
    g2=C[:,1-i];drop['Only '+PN[1-i]]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
for s in rows: rows[s].setdefault('gap',[None,None,False])
print('ranked',N,'robust',[(f['properties']['n'],f['properties']['b']) for f in feats if CC.get(f['properties']['id'])],sens,drop)
NF=[]
for f in feats:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.00025).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r='Phnom Penh',res=p['res'],km2=round(p['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO2=[]
for b in BO:
    sh=shape(b['geometry']);rp=sh.representative_point()
    BO2.append(dict(type='Feature',properties=dict(n=b['n'],c=[round(rp.y,4),round(rp.x,4)]),geometry=json.loads(json.dumps(sh.simplify(0.0006).__geo_interface__),parse_float=lambda x:round(float(x),5))))
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.01)
LINES=[]
geo=[[[x[0],x[1]] for x in cs] for w,(cs,t) in o['railw'].items() if t.get('railway')=='rail' and len(cs)>1 and not t.get('service')]
gg=[[[round(x,4),round(y,4)] for x,y in LineString([(q[1],q[0]) for q in g_]).simplify(0.00015).coords] for g_ in geo]
gg=[[[y,x] for x,y in q] for q in gg]
if gg: LINES.append(dict(n='Royal Railway lines',c='#d6336c',g=gg))
ST=[]
for la,lo_,t in o['st']:
    if t.get('railway') in ('station','halt') and (t.get('name:en') or t.get('name'))=='Phnom Penh': ST.append([round(la,5),round(lo_,5),'Phnom Penh Railway Station','Royal Railway station',1])
print('lines',[(l['n'],len(l['g'])) for l in LINES],'stations',len(ST))
SCH=[]
for typ,i,la,lo_,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo_,la)): continue
    if re.search(r'Seminary|Theolog|Bible (School|College|Institute)',nm,re.I): cat=2
    elif re.search(r'Don Bosco|Catholic|Saint |St\.? (Joseph|Mary|Paul|Peter|Francis)|Notre Dame',nm,re.I): cat=0
    elif re.search(r'Hope International|Logos|Christian|Liberty Bible|Zaman',nm,re.I) and not re.search(r'Zaman',nm): cat=1
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo_,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO2,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC},drop=CJ['drop'])
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
