# Assemble D for karachi/index.html: 184 union councils + measures, churches, layers, three-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/kar/work/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
FAM=[['C','Catholic','#b23a3a'],['A','Church of Pakistan (Anglican and united Protestant)','#7d3c98'],['P','Presbyterian','#1f63c6'],['M','Methodist and Nazarene','#0f7c86'],['S','The Salvation Army','#a8740c'],['D','Seventh-day Adventist','#5d6d7e'],['T','Pentecostal (Assemblies of God, Philadelphia, United)','#c2185b'],['B','Brethren and Baptist','#d2691e'],['I','Denomination not found','#9aa0aa']]
FN={k:n for k,n,_ in FAM}
feats=A['features']
for f in feats:
    p=f['properties'];p['lga']=p['town'];p['wn']=p['en'];p['gov']=p['dist']
    p['ward']=p['wn']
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
FLAT=re.compile(r'\b(flat|floor|room|apartment|apt|suite|house no|h\.? ?no)\b',re.I) if True else re.compile(r'\b(flat|floor|room|apartment|apt|suite|block [a-z0-9]+ flat|house \d+[a-z]?,? .*estate)\b',re.I)
PH=re.compile(r'(\+?20|\b0)1[0125][\s-]?\d{3,4}[\s-]?\d{4}|\b0?2[\s-]?\d{4}[\s-]?\d{4}|[٠-٩]{7,}')
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=c['ev'].replace('ov:','o').replace(':','')[:24]
    while cid in ids: cid+='x'
    ids.add(cid)
    adr=''
    d=dict(id=cid,n=c['n'],nl=re.sub(r'\s+',' ',c.get('ul','')).strip(),tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'] or '',a=adr,z='',b=a['lga'],nt=a['wn'],la=round(c['la'],6),lo=round(c['lo'],6),p='building' if c['ti']=='s' else 'listed',w=okweb(c.get('w')),
           t=FN[c['g']],tb='name',ti=c['ti'],ev='',lt=[c['net']] if c['net'] else [],lb='',sub='',dean='',how=c['how'])
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p25'];ok=pop>=1000;p['res']=ok
    km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[R(pop/km),None,ok],grow=[R(100*(p['p25']-p['p20'])/p['p20']) if p['p20']>200 else None,None,ok],rwi=[R(p['rwi']),None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok],dist=[round(ac['dist']) if ac.get('dist') is not None else None,None,ok])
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
    pr=dict(id=sid,n=p['wn'],na='',b=p['lga'],r=p['gov'],res=p['res'],km2=round(p['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[]
by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['lga']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0004)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
# ---- layers (OpenStreetMap via HOT exports, December 2026)
from shapely.geometry import shape as shp
gm=unary_union(polys).buffer(0.005)
H='/tmp/kar/raw/hot/'
rl=[f for f in json.load(open(H+'railways/railways.geojson'))['features'] if f['geometry']['type']=='LineString' and f['properties'].get('railway')=='rail']
gg=[]
for f in rl:
    g=shp(f['geometry'])
    if not g.intersects(gm): continue
    g=g.intersection(gm)
    for q in (getattr(g,'geoms',None) or [g]):
        if q.geom_type=='LineString' and len(q.coords)>1: gg.append([[round(x,4),round(y,4)] for x,y in q.simplify(0.00008).coords])
LINES=[dict(n='Railway lines (Pakistan Railways, incl. the Karachi Circular Railway route)',c='#555',g=gg)]
ST=[];sn=set()
for f in json.load(open(H+'railways/railways.geojson'))['features']:
    p=f['properties']
    if p.get('railway')!='station': continue
    c=shp(f['geometry']).representative_point()
    if not gm.contains(c): continue
    nm=p.get('name_en') or p.get('name') or ''
    if not re.match(r'^[A-Za-z0-9 .,()/&\'-]+$',nm): nm=p.get('name_latin') or ''
    nm=re.sub(r'\s+(Railway Station|Station)$','',nm).strip()
    if not nm or nm in sn: continue
    sn.add(nm);ST.append([round(c.y,5),round(c.x,5),nm,'Railway station',0])
SCHOOLS={0:r"st\.? ?patrick|saint patrick|st\.? joseph'?s? (convent|college)|saint joseph|st\.? lawrence|saint lawrence|st\.? michael'?s? convent|st\.? jude|st\.? paul'?s? (high|english|elementary|elementry)|saint paul|st\.? anthony|convent of jesus|st\.? ?francis|st\.? peter'?s? high|st\.? rita|st\.? philip|st\.? john'?s high school|st\.? xavier",
 1:r"adventist|st\.? andrew'?s? high|all saints",3:r"seminary|theological college"}
SCH=[]
for f in json.load(open(H+'education_facilities/education_facilities.geojson'))['features']:
    p=f['properties'];nm=(p.get('name_en') or p.get('name') or '').strip()
    if '  ' in nm or re.search('[\u0600-\u06ff]',nm): nm=re.sub(r'[\u0600-\u06ff]+','',nm).strip()
    c=shp(f['geometry']).representative_point()
    if not nm or not gm.contains(c): continue
    if re.search(r'homeopath|nursing|club|cambridge|zass|sarah|george',nm,re.I): continue
    cat=next((k for k,rx in SCHOOLS.items() if re.search(rx,nm,re.I)),None)
    if cat is None or any(x[2]==nm for x in SCH): continue
    SCH.append([round(c.y,5),round(c.x,5),nm,cat,'College' if p.get('amenity') in ('college','university') or 'College' in nm else 'School','',''])
print('lines',len(gg),'stations',len(ST),'schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
