# assemble the Copenhagen map data: 128 parishes in 17 municipalities, measures, four-part Gap Index, churches, Metro/S-tog/light rail
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
W='/tmp/cp/';R=W+'raw/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
U['km2']=U.to_crs(25832).area/1e6
A=U.set_index('id').copy()
A['pop']=A.p26;A['dens']=A.p26/A.km2
A['chg']=100*(A.p26/A.p16-1);A.loc[A.p16<1000,'chg']=np.nan
A['chg21']=100*(A.p26/A.p21-1);A.loc[A.p21<1000,'chg21']=np.nan
# Islands Brygge + Ørestad were one parish until 2023: show the joint change for both
j=A.kode.isin(['9345','9352'])
for c,p0 in (('chg','p16'),('chg21','p21')): A.loc[j,c]=100*(A.loc[j,'p26'].sum()/A.loc[j,p0].sum()-1)
A['nonmem']=100*(1-A.mem/A.p26)
code=lambda s:s.str[:4]
S1=pd.read_csv(R+'SOGN1.csv');S1['kode']=code(S1.SOGN);S1['age']=S1.ALDER.str.extract(r'(\d+)').astype(int);S1=S1[S1.TID==2026]
tot=S1.groupby('kode').INDHOLD.sum();kid=S1[S1.age<=14].groupby('kode').INDHOLD.sum();old=S1[S1.age>=65].groupby('kode').INDHOLD.sum()
A['kid']=[100*kid.get(k,np.nan)/tot.get(k,np.nan) if tot.get(k,0)>0 else np.nan for k in A.kode]
A['old']=[100*old.get(k,np.nan)/tot.get(k,np.nan) if tot.get(k,0)>0 else np.nan for k in A.kode]
H=pd.read_csv(R+'KMSTA001.csv');H['kode']=code(H.SOGN);H=H[H.TID==2026]
ht=H.groupby('kode').INDHOLD.sum();nw=H[H.HERKOMST.str.contains('non-western')].groupby('kode').INDHOLD.sum()
A['nonwest']=[100*nw.get(k,0)/ht[k] if ht.get(k,0)>0 else np.nan for k in A.kode]
E=pd.read_csv(R+'KMSTA005.csv');E['kode']=code(E.SOGN);E=E[E.TID==2025]
et=E.groupby('kode').INDHOLD.sum();un=E[E.SOCIO=='Unemployed'].groupby('kode').INDHOLD.sum();emp=E[E.SOCIO=='Employed'].groupby('kode').INDHOLD.sum()
A['unemp']=[100*un.get(k,0)/(un.get(k,0)+emp.get(k,0)) if (un.get(k,0)+emp.get(k,0))>0 else np.nan for k in A.kode]
for k in ('9345','9352'):
    if not A.loc[A.kode==k,'unemp'].notna().any():
        o=E[E.kode=='7080'];A.loc[A.kode==k,'unemp']=100*o[o.SOCIO=='Unemployed'].INDHOLD.sum()/max(1,o[o.SOCIO.isin(['Unemployed','Employed'])].INDHOLD.sum())
print('missing:',{c:int(A[c].isna().sum()) for c in ('kid','old','nonwest','unemp','nonmem')})
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
sidx=U.sindex
for c in cong:
    p=Point(c['lo'],c['la']);hit=[i for i in sidx.query(p) if U.geometry.iloc[i].contains(p)]
    c['uid']=int(U.id.iloc[hit[0]]) if hit else None
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop']
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(str(i),{}).get('ppc') for i in A.index]
    A['beyond%d'%L]=[AC[L].get(str(i),{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(str(i),{}).get('walk') for i in A.index]
# ---- Gap Index: four equal parts as on the London map
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,growth='both',need='nonmem'):
    p1=prank(Rk[need].fillna(Rk[need].median()))
    p2=prank(Rk.unemp.fillna(Rk.unemp.median()))
    p3=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    g1=prank(Rk.chg.fillna(Rk.chg.median()));g2=prank(Rk.chg21.fillna(Rk.chg21.median()))
    p4={'both':(g1+g2)/2,'long':g1,'short':g2}[growth]
    return pd.concat([p1,p2,p3,p4],axis=1)
Pm=parts();score=Pm.mean(axis=1);rank=score.rank(ascending=False,method='min').astype(int)
K=round(NR*0.15)
rng=np.random.default_rng(7);Wt=rng.dirichlet([1,1,1,1],1000)
RK=np.array([pd.Series(Pm.values@w,index=Pm.index).rank(ascending=False,method='min').values for w in Wt])
p5,p95=np.percentile(RK,5,axis=0).astype(int),np.percentile(RK,95,axis=0).astype(int)
top5=(RK<=round(NR*0.2)).mean(axis=0)
def cmp(sc):
    r2=sc.rank(ascending=False,method='min');top=set(rank[rank<=K].index);t2=set(r2[r2<=K].index)
    return [round(float(spearmanr(score,sc)[0]),3),len(top&t2)]
sens={'Walk limit 10 minutes (800 m)':cmp(parts(walk=800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(walk=1600).mean(axis=1)),
 'Growth = 2016–2026 only':cmp(parts(growth='long').mean(axis=1)),'Growth = 2021–2026 only':cmp(parts(growth='short').mean(axis=1)),
 'Need = non-Western origin share instead of non-members':cmp(parts(need='nonwest').mean(axis=1))}
drop={'Without “not in the Church of Denmark”':cmp(Pm.iloc[:,[1,2,3]].mean(axis=1)),'Without unemployment':cmp(Pm.iloc[:,[0,2,3]].mean(axis=1)),
 'Without residents per church':cmp(Pm.iloc[:,[0,1,3]].mean(axis=1)),'Without growth':cmp(Pm.iloc[:,[0,1,2]].mean(axis=1))}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 12:',[(A.loc[i,'navn'],A.loc[i,'kom'],round(score[i],1)) for i in rank.sort_values().index[:12]])
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','chg21','kid','old','nonmem','nonwest','unemp','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
NAME=lambda n:re.sub(r'\s+Sogn$','',n).strip()
feats=[]
for i,u in U.iterrows():
    r=A.loc[i];nm=NAME(u.navn)
    p=dict(id=str(i),n=nm,nr=nm,b=u.kom,br=u.kom,c='',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS},code=u.kode)
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00012)))
# municipalities (outline layer)
KO=U.dissolve('kom').reset_index()
boro=[]
for _,r in KO.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.kom,nr=r.kom,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# ---- layers: Metro M1-M4, S-tog A-H, Hovedstadens Letbane (L) from OSM
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
MC={'M1':'#00814e','M2':'#ffc72c','M3':'#e4002b','M4':'#0091d2'}
for r in RT:
    ref=(r.get('ref') or '').strip()
    if r['route']=='subway' and ref in MC: key=ref;lab='Metro '+ref;labr='Metro '+ref;col=MC[ref]
    elif r['route']=='light_rail' and ref in ('A','B','Bx','C','E','F','H'): key='S'+ref;lab='S-train line '+ref;labr='S-togslinje '+ref;col=r.get('colour') or '#c8102e'
    elif r['route']=='light_rail' and ref=='L': key='L';lab='Light rail (Letbanen)';labr='Letbanen';col=r.get('colour') or '#6d6e71'
    else: continue
    L=lines.setdefault(key,{'n':lab,'nr':labr,'c':col,'g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for sg in r['segs']:
        if len(sg)>1 and (tuple(sg[0]),tuple(sg[-1])) not in seen: L['g'].append(sg);seen.add((tuple(sg[0]),tuple(sg[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g'] if len(s)>1]
from shapely.prepared import prep
MO=U.union_all();VP=prep(MO.buffer(0.02))
for L in lines.values(): L['g']=[s for s in L['g'] if any(VP.contains(Point(p)) for p in s)]
lines={k:v for k,v in lines.items() if v['g']}
from shapely.strtree import STRtree
segs=[(L['n'],k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,_,g in segs])
st=[];seenst=set();MPI=prep(MO)
def lkey(k): return (0 if k.startswith('M') else 1 if k.startswith('S') else 2,k)
def lab(k): return k if k.startswith('M') or k=='L' else k[1:]
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in tr.query(pt.buffer(0.0015)) if segs[i][2].distance(pt)<0.0012),key=lkey)
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(lab(k) for k in near) if near else 'Regionalbahnhof',1 if near else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
print(A[['navn','kom','pop','nonmem','unemp','nonwest','kid','old','chg','ch']].describe().round(1).to_string())
