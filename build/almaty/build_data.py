# assemble the Almaty map data: 152 neighbourhood areas in 8 city districts, measures, two-part Gap Index, churches, Metro layer
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from shapely import wkb
from scipy.stats import spearmanr
W='/tmp/al/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
U['b_en']=[d+' district' for d in U.dist_en];U['b_ru']=list(U.dist_ru)
U['km2']=U.to_crs(32643).area/1e6
A=U.set_index('id')
A['pop']=A['pop'];A['dens']=A['pop']/A.km2
A['chg']=100*(A.dp26/A.dp09-1)
A['chg21']=100*(A.dp26/A.dp21-1)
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
# ---- Gap Index: two equal parts (residents per church within a 15-minute walk, growth of the city district); Kazakhstan publishes no religion or deprivation figures below city level
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,growth='both'):
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    g1=prank(Rk.chg.fillna(Rk.chg.median()));g2=prank(Rk.chg21.fillna(Rk.chg21.median()))
    p2={'both':(g1+g2)/2,'long':g1,'short':g2}[growth]
    return pd.concat([p1,p2],axis=1)
Pm=parts();score=Pm.mean(axis=1);rank=score.rank(ascending=False,method='min').astype(int)
K=round(NR*0.15)
rng=np.random.default_rng(7);Wt=rng.dirichlet([1,1],1000)
RK=np.array([pd.Series(Pm.values@w,index=Pm.index).rank(ascending=False,method='min').values for w in Wt])
p5,p95=np.percentile(RK,5,axis=0).astype(int),np.percentile(RK,95,axis=0).astype(int)
top5=(RK<=round(NR*0.2)).mean(axis=0)
def cmp(sc):
    r2=sc.rank(ascending=False,method='min');top=set(rank[rank<=K].index);t2=set(r2[r2<=K].index)
    return [round(float(spearmanr(score,sc)[0]),3),len(top&t2)]
sens={'Walk limit 10 minutes (800 m)':cmp(parts(walk=800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(walk=1600).mean(axis=1)),
 'Growth = 2009–2026 only':cmp(parts(growth='long').mean(axis=1)),'Growth = 2021–2026 only':cmp(parts(growth='short').mean(axis=1))}
drop={'Only residents per church':cmp(Pm.iloc[:,0]),'Only growth':cmp(Pm.iloc[:,1])}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'en'],A.loc[i,'b_en']) for i in rank.sort_values().index[:15]])
LANGS=[('Korean',r'корё|корейск|сун бок ым|дэсин|онсезан|сонсо|квинс|корё'),('Kazakh',r'үміт|жарық|мухаббат|ракым|еркин|шанырак|[әғқңөұүһі]'),('Armenian',r'армян|карапет'),('German',r'лютеран'),('English',r'international|english|гуд ньюс'),('Polish',r'польск')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','chg21','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for i,u in U.iterrows():
    r=A.loc[i];p=dict(id=str(i),n=u.en,nr=u.ru,b=u.b_en,br=u.b_ru,c='',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00015)))
D8=pd.read_pickle(W+'districts.pkl');D8=gpd.GeoDataFrame(D8,crs=4326)
boro=[]
for _,d in D8.iterrows():
    c=d.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=d.den+' district',nr=d.dru,c=[round(c.y,4),round(c.x,4)]),geometry=geom(d.geometry,0.0004)))
# ---- Metro line 1 (Overture rail segments of class subway, from OpenStreetMap) and stations (OpenStreetMap)
import duckdb,shapely.wkt as WK
segs=[WK.loads(g) for (g,) in duckdb.sql(f"select g from '{W}raw/ov_seg.parquet' where subtype='rail' and class='subway'").fetchall()]
lines=[{'n':'Almaty Metro line 1','nr':'Алматинское метро, линия 1','c':'#d6262b','g':[[[round(x,4),round(y,4)] for x,y in g.simplify(0.0001).coords] for g in segs if g.geom_type=='LineString']}]
st=[]
for e in json.load(open(W+'raw/osm_st.json'))['elements']:
    t=e['tags']
    if e['type']!='node': continue
    sub=t.get('station')=='subway';n=t.get('name:ru') or t.get('name')
    if not sub and not U.union_all().buffer(0.01).contains(Point(e['lon'],e['lat'])): continue
    st.append([round(e['lat'],5),round(e['lon'],5),(t.get('name:en') or n) if False else n,'M1' if sub else 'Regionalbahnhof',1 if sub else 0])
print('lines',len(lines[0]['g']),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=lines,st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong,langs={c['ids'][0]:langs((c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or '')) for c in cong}),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
