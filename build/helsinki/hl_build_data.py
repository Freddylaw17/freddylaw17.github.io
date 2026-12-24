# assemble the Helsinki map data: 147 sub-districts (osa-alueet) in 8 major districts, measures, three-part Gap Index, churches, rail layers
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
W='/tmp/hl/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units.pkl'),crs=4326).reset_index(drop=True)
U['id']=U.code;A=U.set_index('id')
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
for c in cong:
    p=Point(c['lo'],c['la']);hit=U[U.contains(p)]
    c['uid']=hit.id.iloc[0] if len(hit) else None
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop']
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(i,{}).get('ppc') for i in A.index]
    A['beyond%d'%L]=[AC[L].get(i,{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(i,{}).get('walk') for i in A.index]
# Gap Index: three equal parts – need (low economic standard), residents per church within a 15-minute walk, growth 2015–2025
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,need='low',g2=None):
    p0=prank(Rk[need].fillna(Rk[need].median()))
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    p2=g2 if g2 is not None else (prank(Rk.chg.fillna(Rk.chg.median()))+prank(Rk.prj.fillna(Rk.prj.median())))/2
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
 'Need = unemployment instead of low income':cmp(parts(need='un').mean(axis=1)),'Need = foreign mother tongue instead of low income':cmp(parts(need='fl').mean(axis=1)),
 'Growth = 2015–2025 only':cmp(parts(g2=prank(Rk.chg.fillna(Rk.chg.median()))).mean(axis=1)),'Growth = projection 2025–2035 only':cmp(parts(g2=prank(Rk.prj.fillna(Rk.prj.median()))).mean(axis=1))}
drop={'Without need':cmp(Pm.iloc[:,[1,2]].mean(axis=1)),'Without residents per church':cmp(Pm.iloc[:,[0,2]].mean(axis=1)),'Without growth':cmp(Pm.iloc[:,[0,1]].mean(axis=1))}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'n'],A.loc[i,'dz'],round(score[i])) for i in rank.sort_values().index[:15]])
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','prj','low','un','fl','sv','kid','old','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for i,u in A.iterrows():
    r=u;p=dict(id=i,n=u.n,nr=u.n,b=u.dz,br=u.dzf,ns=u.nsv,c='',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00012)))
DZ=U.dissolve('dz').reset_index()
boro=[]
for _,r in DZ.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.dz,nr=U[U.dz==r.dz].dzf.iloc[0],c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# rail layers from OSM route relations: Metro, HSL commuter trains, Jokeri light rail (line 15)
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
for r in RT:
    ref=(r.get('ref') or '').strip();net=r.get('network') or ''
    if r['route']=='subway' and ref in ('M1','M2'): key='M'+ref[1];lab='Metro line '+ref;labr='Metrolinja '+ref;col='#ff6319'
    elif r['route']=='train' and 'HSL' in net and len(ref)==1: key='J';lab='Commuter trains (HSL)';labr='Lähijunat (HSL)';col='#8c4799'
    elif r['route']=='light_rail' and ref=='15': key='L15';lab='Jokeri light rail line 15';labr='Jokerin pikaraitiotie, linja 15';col='#007e79'
    else: continue
    L=lines.setdefault(key,{'n':lab,'nr':labr,'c':col,'g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for sg in r['segs']:
        if len(sg)>1 and (tuple(sg[0]),tuple(sg[-1])) not in seen and (tuple(sg[-1]),tuple(sg[0])) not in seen: L['g'].append(sg);seen.add((tuple(sg[0]),tuple(sg[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g'] if len(s)>1]
from shapely.prepared import prep
MO=U.union_all();VP=prep(MO.buffer(0.02))
for L in lines.values(): L['g']=[s for s in L['g'] if any(VP.contains(Point(p)) for p in s)]
lines={k:v for k,v in lines.items() if v['g']}
from shapely.strtree import STRtree
segs=[(L['n'],k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,_,g in segs])
st=[];seenst=set();MPI=prep(MO)
def lkey(k): return ('MJL'.index(k[0]),k)
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or (rw=='halt' and stt=='light_rail') or not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in tr.query(pt.buffer(0.0025)) if segs[i][2].distance(pt)<0.0012),key=lkey)
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Regionalbahnhof',1 if near else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
