# Assemble D for lagos/index.html: 376 wards + measures, churches, layers, three-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/lag/work/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
exec(open('/tmp/lag/build/fam.py').read())  # FAM
FN={k:n for k,n,_ in FAM}
DIV={'Ikeja':['Agege','Alimosho','Ifako/Ijaye','Ikeja','Kosofe','Mushin','Oshodi/Isolo','Shomolu'],'Badagry':['Ajeromi/Ifelodun','Amuwo Odofin','Badagry','Ojo'],'Ikorodu':['Ikorodu'],'Lagos (Eko)':['Apapa','Eti Osa','Lagos Island','Lagos Mainland','Surulere'],'Epe':['Epe','Ibeju Lekki']}
L2D={l:d for d,ls in DIV.items() for l in ls}
feats=A['features'];_c=collections.Counter(f['properties']['ward'] for f in feats)
for f in feats:
    p=f['properties'];p['wn']=p['ward'].replace('/ ','/').strip()+(' ('+p['lga']+')' if _c[p['ward']]>1 else '')
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
out=[];cnt=collections.Counter();ids=set()
def okweb(w):
    w=(w or '').strip()
    if not w or not re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',w,re.I) or re.search(r'@|gmail|yahoo|hotmail|outlook\.|blogspot|facebook|instagram|whatsapp|wa\.me|linktr|twitter|x\.com|tiktok|youtube',w,re.I): return ''
    return w if w.lower().startswith('http') else 'http://'+w
FLAT=re.compile(r'\b(flat|floor|room|apartment|apt|suite|block [a-z0-9]+ flat|house \d+[a-z]?,? .*estate)\b',re.I)
PH=re.compile(r'(\+?234|\b0)[789][01]\d[\s-]?\d{3}[\s-]?\d{4}')
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=('p-'+c['slug']) if c['ti']=='d' else c['ev'].replace('ov:','o').replace(':','')[:24]
    while cid in ids: cid+='x'
    ids.add(cid)
    adr=c.get('a') or ''
    if FLAT.search(adr) or PH.search(adr) or '@' in adr: adr=''
    adr=re.sub(r',?\s*(Lagos( State)?|Nigeria)\b.*$','',adr).strip(' ,')
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn=c['net'] or '',a=adr,z='',b=a['lga'],nt=a['wn'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=okweb(c.get('w')),
           t=FN[c['g']],tb='name',ti=c['ti'],ev='osm' if (c['ti']=='d' and c.get('ev','').startswith(('n','w','r')) ) else ('ov' if c['ti']=='d' and c.get('ev') else ''),lt=[c['net']] if c['net'] and not re.search('judged from|not identified',c['net']) else [],lb='',sub=c.get('sub','') if c['p'] in ('area','deanery') else '',dean=c.get('dean',''))
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p25'];ok=pop>=1000;p['res']=ok
    km=p['km2'] or shape(f['geometry']).area*110600*110300/1e6
    m=dict(pop=[round(pop),None,ok],dens=[R(pop/km),None,ok],grow=[R(100*(p['p25']-p['p20'])/p['p20']) if p['p20']>200 else None,None,ok],rwi=[R(p['rwi']),None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok])
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',parts=(0,1,2)):
    ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    need=pct([-rows[s]['rwi'][0] for s in E_])
    gr=pct([rows[s]['grow'][0] if rows[s]['grow'][0] is not None else 0 for s in E_])
    return np.vstack([pct(pp),need,gr]).T[:,list(parts)]
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['residents per church','lower wealth','growth']):
    g2=np.delete(C,i,axis=1).mean(1);drop['Without '+nm]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
for s in rows:
    rows[s].setdefault('gap',[None,None,False])
print('ranked',N,'robust',sum(1 for v in CC.values() if v),sens,drop)
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(mapping(g0.simplify(0.0002,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['wn'],b=p['lga'],r=L2D[p['lga']]+' Division',res=p['res'],km2=round(p['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[]
by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['lga']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0004)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.005)
LINES=[];seen=set()
for rid,t,ws in o['rel']:
    nm=t.get('name') or ''
    if not re.search(r'Lagos',nm+' '+(t.get('network') or '')): continue
    geo=[]
    for w in ws:
        if w in o['railw'] and w not in seen:
            seen.add(w);cs=o['railw'][w][0]
            if any(gm.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        nm2='Blue Line (Lagos Rail Mass Transit)' if 'Blue' in nm else 'Lagos–Ibadan railway' if 'Ibadan' in nm else nm
        ex=next((l for l in LINES if l['n']==nm2),None)
        if ex: ex['g']+=gg
        else: LINES.append(dict(n=nm2,c='#1f63c6' if 'Blue' in nm2 else '#555',g=gg))
# Red Line runs on the Lagos-Ibadan corridor (Agbado - Oyingbo)
print('lines',[(l['n'],len(l['g'])) for l in LINES])
ST=[];sn=set()
for la,lo,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or not gm.contains(Point(lo,la)) or nm in sn or re.search(r'jetty|ferry|terminal|bus|park|marine|oil',nm,re.I): continue
    kind='Blue Line station' if t.get('station')=='subway' else 'Railway station'
    sn.add(nm);ST.append([round(la,5),round(lo,5),re.sub(r'\s+(Railway Station|Station)$','',nm),kind,1 if kind.startswith('Blue') else 0])
SCH=[]
for typ,i,la,lo,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo,la)) or not re.match(r'^[A-Za-z0-9 .,()\'’&/-]+$',nm): continue
    if re.search(r'seminary|theolog|bible college|major seminary',nm,re.I): cat=3
    elif re.search(r'catholic|\bst\.? |saint|holy|our lady|sacred heart|immaculate|regina|marist|loyola|aquinas|maria|christ the king',nm,re.I) and not re.search(r'anglican|methodist|baptist|cms',nm,re.I): cat=0
    elif re.search(r'anglican|cms|methodist|baptist|vining|igbobi|wesley|christ church',nm,re.I): cat=1
    elif re.search(r'christian|redeemer|covenant|bible|gospel|adventist|babcock|faith|mount|calvary|rccg|deeper life|cherubim|celestial|ecwa',nm,re.I) or t.get('religion')=='christian': cat=2
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('stations',len(ST),'schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
