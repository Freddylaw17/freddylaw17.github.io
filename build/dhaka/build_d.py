# Assemble D for dhaka/index.html: 110 census units (2011 wards and unions), churches, layers, three-part Church Presence Gap Index.
import json,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/dha/work/';R='/tmp/dha/raw/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'));FAM=json.load(open(W+'fam.json'))
FN={k:n for k,n,_ in FAM}
CENSUS={'North':5990723,'South':4305063}
feats=A['features']
wp={c:sum(f['properties']['p25'] for f in feats if f['properties']['cc']==c) for c in CENSUS}
SCALE={c:CENSUS[c]/wp[c] for c in CENSUS};print('scale',SCALE)
for f in feats:
    p=f['properties'];p['pop']=p['p25']*SCALE[p['cc']]
    p['wn']=p['en']+(' · '+p['hint'] if p['hint'] else '')
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    pt=Point(lo,la)
    for i in tree.query(pt):
        if polys[i].contains(pt): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(pt))
    return feats[best]['properties'] if polys[best].distance(pt)<0.003 else None
out=[];cnt=collections.Counter()
SRCN={'s':'OpenStreetMap','o':'Overture Maps places','g':'GCatholic'}
for i,c in enumerate(CH):
    a=where(c['la'],c['lo']);assert a,c['n']
    d=dict(id='c%02d'%(i+1),n=c['n'],nl=c['nb'],tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'],a='',z='',b=a['th'],nt=a['wn'],la=c['la'],lo=c['lo'],p=c['p'],w='',
           t=FN[c['g']],tb='name',ti=c['ti'],ev=c['ev'],lt=[c['net']] if c['net'] and not re.search('judged|not confirmed',c['net']) else [],lb='',sub='',dean='')
    out.append(d);cnt[a['id']]+=1
print('churches',len(out))
Rn=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];sid=p['id'];pop=p['pop'];ok=pop>=1000;p['res']=ok;km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[Rn(pop/km),None,ok],grow=[Rn(100*(p['p25']-p['p20'])/p['p20']) if p['p20']>200 else None,None,ok],rwi=[Rn(p['rwi']),None,ok],
           ch=[Rn(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[Rn(AC['dist'][sid]),None,ok],beyond=[Rn(AC['1200'][sid]['beyond']),None,ok])
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(parts=(0,1,2)):
    dist=pct([rows[s]['ppc'][0] for s in E_]);need=pct([-rows[s]['rwi'][0] for s in E_])
    gr=pct([rows[s]['grow'][0] if rows[s]['grow'][0] is not None else 0 for s in E_])
    return np.vstack([dist,need,gr]).T[:,list(parts)]
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={};drop={}
# sensitivity: walking share instead of distance
alt=np.vstack([pct([rows[s]['beyond'][0] for s in E_]),C[:,1],C[:,2]]).T.mean(1)
sens['Share beyond a 15-minute walk instead of distance']=[round(spear(G,alt),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-alt)[:TOPK]))]
for i,nm in enumerate(['distance to a church','lower wealth','growth']):
    g2=np.delete(C,i,axis=1).mean(1);drop['Without '+nm]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CCx={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CCx[s]='l' if hi[i]<=top5 else ''
for s in rows: rows[s].setdefault('gap',[None,None,False])
print('ranked',N,'robust',sum(1 for v in CCx.values() if v),sens,drop)
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(mapping(g0.simplify(0.00012,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['wn'],na='',b=p['th'],r='Dhaka '+p['cc']+' City Corporation',res=p['res'],km2=round(p['km2'],2),m=rows[sid],kind=p['kind'])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CCx[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[];by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['th']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0003)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
# layers
gm=unary_union(polys).buffer(0.01)
E=json.load(open(R+'rail.json'))['elements']
LINES={'sub':dict(n='Metro Rail Line 6 (Uttara North–Motijheel)',c='#d7261e',g=[]),'rail':dict(n='National railway (Bangladesh Railway)',c='#555',g=[])}
ST=[];sn=set()
for e in E:
    t=e.get('tags',{})
    if e['type']=='way' and 'geometry' in e:
        cs=[(q['lon'],q['lat']) for q in e['geometry']]
        if len(cs)<2 or not LineString(cs).intersects(gm): continue
        if t.get('railway')=='subway': k='sub'
        elif t.get('railway')=='rail' and t.get('service') is None: k='rail'
        else: continue
        LINES[k]['g'].append([[round(x,4),round(y,4)] for x,y in LineString(cs).simplify(0.00008).coords])
    elif e['type']=='node':
        nm=t.get('name:en') or t.get('name')
        if not nm or nm in sn or not gm.contains(Point(e['lon'],e['lat'])): continue
        if t.get('railway') not in ('station','halt') and t.get('public_transport')!='station': continue
        sub=t.get('station')=='subway' or t.get('subway')=='yes' or 'metro' in (t.get('network','')+t.get('operator','')).lower() or 'MRT' in (t.get('network','')+nm)
        if not sub and t.get('railway') not in ('station','halt'): continue
        sn.add(nm);ST.append([round(e['lat'],5),round(e['lon'],5),re.sub(r'\s+(Railway Station|Station|Metro Station)$','',nm),'Metro station' if sub else 'Railway station',1 if sub else 0])
LINES=[l for l in LINES.values() if l['g']]
print('lines',[(l['n'],len(l['g'])) for l in LINES],'stations',collections.Counter(s[3] for s in ST))
SCHN={"Mother Teresa Catholic School":0,"St. Gregory's High School":0,"St, Joseph School & College":0,"St. Eugene's School":0,"St. Francis Xavier's Girls' School & College, Dhaka":0,"A. G. Church School":1}
SCH=[];seen=set()
for e in json.load(open(R+'sch.json'))['elements']:
    nm=e['tags'].get('name','')
    if nm in SCHN and nm not in seen:
        seen.add(nm);la=e.get('lat') or e['center']['lat'];lo=e.get('lon') or e['center']['lon']
        nm2={"St, Joseph School & College":"St Joseph Higher Secondary School","St. Gregory's High School":"St Gregory's High School and College"}.get(nm,nm)
        SCH.append([round(la,5),round(lo,5),nm2,SCHN[nm],'School','',''])
print('schools',len(SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),
       acc={k:AC[k]['_all'] for k in ('800','1200','1600')},far=AC['far'],cp=json.load(open(W+'cp_wards.json')))
# census ward table (aggregate pieces)
Wd=collections.defaultdict(lambda:[0,0,0])
for r in D['cp']:
    k=re.sub(r'\s*\(Part\)','',r['name']);Wd[k][0]+=r['pop'] or 0;Wd[k][1]+=r['chr'];Wd[k][2]+=r['hin']
D['cp']=sorted([[k.replace('Dhaka ',''),v[0],v[1]] for k,v in Wd.items()],key=lambda x:-x[2])
D['census']=dict(north=[5990723,44963],south=[4305063,4481])
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
G2=sorted(NF,key=lambda f:f['properties'].get('gr',[999])[0])[:12]
for f in G2: print(f['properties']['gr'],f['properties']['n'],f['properties']['b'])
