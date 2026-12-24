# assemble the Oslo map data: 98 delbydeler in 15 bydeler + Sentrum + Marka, measures, three-part Gap Index, churches, T-bane layer
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
W='/tmp/os/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
A=U.set_index('id')
A['dens']=A['pop']/A.km2
A['chg']=100*(A['pop']/A.pop16-1)
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))
sidx=U.sindex
for c in cong:
    p=Point(c['lo'],c['la']);hit=[i for i in sidx.query(p) if U.geometry.iloc[i].contains(p)]
    c['uid']=int(U.id.iloc[hit[0]]) if hit else None
print('unplaced',[c['n'] for c in cong if c['uid'] is None])
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop']
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(str(i),{}).get('ppc') for i in A.index]
    A['beyond%d'%L]=[AC[L].get(str(i),{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(str(i),{}).get('walk') for i in A.index]
# ---- Gap Index: three equal parts. Need = share of households with low income (Oslo kommune INN007, 2024);
# residents per church within a 15-minute walk; growth = mean rank of change 2016–2026 and projected change 2026–2036.
# Norway publishes no religion figures below the municipality, so London's "not Christian" part cannot be used.
Rk=A[A['pop']>=3000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,growth='both'):
    p0=prank(Rk.low.fillna(Rk.low.median()))
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    g1=prank(Rk.chg);g2=prank(Rk.proj.fillna(Rk.proj.median()))
    p2={'both':(g1+g2)/2,'past':g1,'future':g2}[growth]
    return pd.concat([p0,p1,p2],axis=1)
Pm=parts();score=Pm.mean(axis=1);rank=score.rank(ascending=False,method='min').astype(int)
K=round(NR*0.15)
rng=np.random.default_rng(7);Wt=rng.dirichlet([1,1,1],1000)
RK=np.array([pd.Series(Pm.values@w,index=Pm.index).rank(ascending=False,method='min').values for w in Wt])
p5,p95=np.percentile(RK,5,axis=0).astype(int),np.percentile(RK,95,axis=0).astype(int)
top5=(RK<=round(NR*0.2)).mean(axis=0)
def cmp(sc):
    r2=sc.rank(ascending=False,method='min');top=set(rank[rank<=K].index);t2=set(r2[r2<=K].index)
    return [round(float(spearmanr(score,sc)[0]),3),len(top&t2)]
sens={'Walk limit 10 minutes (800 m)':cmp(parts(walk=800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(walk=1600).mean(axis=1)),
 'Growth = 2016–2026 only':cmp(parts(growth='past').mean(axis=1)),'Growth = projection 2026–2036 only':cmp(parts(growth='future').mean(axis=1))}
drop={'Without low income':cmp(Pm.iloc[:,[1,2]].mean(axis=1)),'Without residents per church':cmp(Pm.iloc[:,[0,2]].mean(axis=1)),'Without growth':cmp(Pm.iloc[:,[0,1]].mean(axis=1))}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'dbn'],A.loc[i,'bydel'],round(score[i])) for i in rank.sort_values().index[:15]])
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    if m['type']=='MultiPolygon': return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
    polys=[p for p in getattr(g,'geoms',[]) if p.geom_type in ('Polygon','MultiPolygon')]
    from shapely.ops import unary_union
    return geom(unary_union(polys),0)
KEYS=['pop','dens','chg','proj','low','kid','old','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for i,u in U.iterrows():
    r=A.loc[i];p=dict(id=str(i),n=u.dbn,b=u.bydel,c=u.dbd,res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00012)))
DD=pd.read_pickle(W+'districts.pkl')
boro=[]
for _,r in DD.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.bydel,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# ---- layers: T-bane lines 1–5 from OSM route relations (Ruter colours)
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
for r in RT:
    ref=(r.get('ref') or '').strip()
    if r['route']=='subway' and ref in ('1','2','3','4','5'): key=ref;col=r.get('colour') or '#0073db'
    else: continue
    L=lines.setdefault(key,{'n':'T-bane line '+ref,'nn':'T-banelinje '+ref,'c':col,'g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for sg in r['segs']:
        if len(sg)>1 and (tuple(sg[0]),tuple(sg[-1])) not in seen: L['g'].append(sg);seen.add((tuple(sg[0]),tuple(sg[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g'] if len(s)>1]
lines=dict(sorted(lines.items()))
from shapely.prepared import prep
from shapely.strtree import STRtree
MO=U.union_all();MPI=prep(MO)
segs=[(k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,g in segs])
st=[];seenst=set()
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][0] for i in tr.query(pt.buffer(0.0015)) if segs[i][1].distance(pt)<0.0012))
    key=(n,round(la,3),round(lo,3))
    if key in seenst or any(x[2]==n and abs(x[0]-la)<0.004 and abs(x[1]-lo)<0.006 for x in st): continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Regionalbahnhof',1 if near else 0])
print('lines',list(lines),'stations',len(st),sum(s[4] for s in st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong),'rate',len(cong)/A['pop'].sum()*1e4)
