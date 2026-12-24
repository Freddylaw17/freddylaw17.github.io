# Assemble D for manila/index.html: 1,710 barangays + measures, churches, rail layers, two-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/mn/work/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
FAM=[['C','Catholic','#b23a3a'],['E','Anglican, Episcopal and Aglipayan (IFI)','#7d3c98'],['O','Orthodox','#8a6d1f'],['W','Methodist, Wesleyan and Nazarene','#2e8b57'],['U','UCCP, Presbyterian and Reformed','#0f7c86'],['L','Lutheran','#3b6fb6'],['B','Baptist','#d2691e'],['F','Evangelical networks (CCF, Alliance, Brethren and others)','#6b8e23'],['G','Pentecostal and charismatic','#c2185b'],['D','Seventh-day Adventist','#5d4037'],['I','Evangelical, network not identified','#455a64']]
FN={k:n for k,n,_ in FAM}
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(tree.query(p.buffer(0.01)),key=lambda i:polys[i].distance(p),default=None)
    return feats[best]['properties'] if best is not None and polys[best].distance(p)<0.003 else None
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:50]
SRCN={'gc':'GCatholic parish list (diocese)','osm':'OpenStreetMap only','ov':'Overture Maps listing only','m':'OpenStreetMap and Overture Maps'}
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=('gc-'+slug(c['n'])) if c['sk']=='gc' else (c['osm'].split(';')[0] if c['osm'] else 'ov-'+c['ov'].split(';')[0][:12])
    while cid in ids: cid+='x'
    ids.add(cid)
    t='Catholic' if c['g']=='C' else 'Orthodox' if c['g']=='O' else 'Protestant and other'
    w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else ''
    if '@' in w or re.search(r'(gmail|yahoo|hotmail|outlook|ymail|live)\.(com|ph)',w,re.I): w=''
    if w and not w.lower().startswith('http'): w='http://'+w
    src=SRCN[c['sk']] if c['sk']!='gc' else 'GCatholic parish list ('+c['dn']+')'
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn=c['dn'],a=c['a'],z=c['z'],b=a['b'],nt=a['n'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=w,t=t,tb='name',ti='d' if c['sk']=='gc' else 's',sk=c['sk'],src=src,ev='osm' if c['osm'] else '',L=[],lt=[],lb='',sub=c.get('sub') or c.get('typ',''))
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['sk'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={};E_=[]
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['pop'];ok=pop>=1000;p['res']=ok
    gro=(100*(pop-p['p15'])/p['p15']) if p.get('p15') else None
    m=dict(pop=[pop,None,ok],dens=[R(pop/p['km2']) if p['km2'] else None,None,ok],u15=[R(p['u15']),None,ok],o65=[R(p['o65']),None,ok],gro=[R(gro),None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok])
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
PN=['residents per church','growth 2015-2020']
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
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.00008).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r='Metro Manila',res=p['res'],km2=round(p['km2'],3),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO2=[]
for b in BO:
    sh=shape(b['geometry']);rp=sh.representative_point()
    BO2.append(dict(type='Feature',properties=dict(n=b['n'],c=[round(rp.y,4),round(rp.x,4)]),geometry=json.loads(json.dumps(sh.simplify(0.0003).__geo_interface__),parse_float=lambda x:round(float(x),5))))
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.01)
LN=[(r'MRT Line 3','MRT-3','#f2b705'),(r'LRT Line 2','LRT-2','#7b2d8e'),(r'LRT Line 1','LRT-1','#2e8b3a')]
LINES=[];seen=set()
for rid,t,ws in o['rel']:
    nm=t.get('name') or '';hit=next(((e,c) for p_,e,c in LN if re.search(p_,nm)),None)
    if not hit: continue
    nm2,col=hit;geo=[]
    for w in ws:
        if w in o['railw'] and (nm2,w) not in seen:
            seen.add((nm2,w));cs=o['railw'][w][0]
            if len(cs)>1: geo.append([[x[1],x[0]] for x in cs])
    gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo]
    ex=next((l for l in LINES if l['n']==nm2),None)
    if ex: ex['g']+=gg
    else: LINES.append(dict(n=nm2,c=col,g=gg))
LG=unary_union([LineString(q) for l in LINES for q in l['g']])
ST=[];sn=set()
for la,lo_,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or nm in sn or (t.get('network') or '') in('Metro Manila Subway',) or LG.distance(Point(lo_,la))>0.0015: continue
    nm=re.sub(r'\s+(Station|station)$','',nm).replace(' LRT','').replace(' MRT','')
    sn.add(nm);ST.append([round(la,5),round(lo_,5),nm,'LRT or MRT station',1])
print('lines',[(l['n'],len(l['g'])) for l in LINES],'stations',len(ST))
SCH=[]
for typ,i,la,lo_,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo_,la)): continue
    if re.search(r'seminar|theolog|bible college|bible school|divinity',nm,re.I): cat=2
    elif re.search(r'methodist|wesley|harris memorial|union theological|baptist|adventist|uccp|presbyterian|lutheran|christian (school|academy|college)|faith academy|grace christian|chiang kai|hope christian|jubilee christian|evangelical',nm,re.I): cat=1
    elif re.search(r'\bst\.? |saint|la ?salle|ateneo|assumption|scholastica|holy|sacred heart|our lady|mater|immaculate|xavier|san beda|letran|santo tomas|\bust\b|maryknoll|miriam|poveda|don bosco|marist|paul|benilde|catholic|parochial|cathedral|colegio|stella maris|regina|immaculata|notre dame|lourdes|mary|dominican|augustin|jesus|christ the king|infant jesus|sto\.? nino|santo nino|san (jose|lorenzo|roque|antonio|pedro|isidro|sebastian|agustin|francisco|juan)',nm,re.I) and not re.search(r'stadium|street|high school(?!.*(st|saint))|elementary school$|national high',nm,re.I): cat=0
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo_,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO2,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
