# assemble the map data (D) for both languages: areas, measures, Gap Index, churches, layers
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping
from scipy.stats import spearmanr
W='/tmp/fr/'
U=gpd.read_file(W+'units.gpkg').to_crs(4326)
A=pd.read_pickle(W+'unit_stats.pkl')
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
CH=json.load(open(W+'churches.json'))
cong=CH['cong']
# place churches in areas
sidx=U.sindex
for c in cong:
    p=Point(c['lo'],c['la']);hit=[i for i in sidx.query(p) if U.geometry.iloc[i].contains(p)]
    c['uid']=U.id.iloc[hit[0]] if hit else None
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index]
A['ch']=10000*A.n_ch/A['pop'].where(A['pop']>0)
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(i,{}).get('ppc') for i in A.index];A['beyond%d'%L]=[AC[L].get(i,{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(i,{}).get('walk') for i in A.index]
A['nb20']=1000*A.new20/A['pop'].where(A['pop']>0)
# ---- Church Presence Gap Index (London method: four parts, equal weights, ranked 0-100)
R=A[A['pop']>=1000].copy();NR=len(R)
def prank(s,high=True):
    s=s.astype(float);return (s.rank(pct=True,method='average') if high else (-s).rank(pct=True,method='average'))*100
def parts(walk=1200,need='space',growth='both'):
    p1=prank(R.other)
    p2={'space':prank(R.space,False),'lone':prank(R.lone),'both':(prank(R.space,False)+prank(R.lone))/2}[need]
    ppc=R['ppc%d'%walk].astype(float).fillna(1e9);p3=prank(ppc)
    g1=prank(R.chg.fillna(R.chg.median()));g2=prank(R.nb20.fillna(0))
    p4={'both':(g1+g2)/2,'pop':g1}[growth]
    return pd.concat([p1,p2,p3,p4],axis=1)
Pm=parts();score=Pm.mean(axis=1);rank=score.rank(ascending=False,method='min').astype(int)
K=round(NR*0.15)
rng=np.random.default_rng(7);Wt=rng.dirichlet([1,1,1,1],1000)
RK=np.array([pd.Series(Pm.values@w,index=Pm.index).rank(ascending=False,method='min').values for w in Wt])
p5,p95=np.percentile(RK,5,axis=0).astype(int),np.percentile(RK,95,axis=0).astype(int)
top5=(RK<=round(NR*0.2)).mean(axis=0)
def cmp(sc):
    r2=sc.rank(ascending=False,method='min');top=set(rank[rank<=K].index);t2=set(r2[r2<=K].index)
    return [round(spearmanr(score,sc)[0],3),len(top&t2)]
sens={'Walk limit 10 minutes (800 m)':cmp(parts(walk=800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(walk=1600).mean(axis=1)),
 'Need = single parents':cmp(parts(need='lone').mean(axis=1)),'Need = both measures':cmp(parts(need='both').mean(axis=1)),'Growth = population change only':cmp(parts(growth='pop').mean(axis=1))}
drop={['Without not in a church','Without need','Without residents per church','Without growth'][i]:cmp(Pm.drop(columns=Pm.columns[i]).mean(axis=1)) for i in range(4)}
print('ranked',NR,'K',K,sens,drop)
robust=set(Pm.index[top5>=0.95])
# ---- languages in church names
LANGS=[('English',r'\bchurch\b|chapel\b|international|fellowship|ministr|outreach|living grace|charity church|river church|urban lights|calvary'),('Korean',r'korean|korea|한인|한국'),('Chinese',r'chinesisch|chinese|華人|华人|中華'),('Italian',r'italien|missione|cattolica'),('Spanish',r'spanisch|hispan|española|católica de lengua'),('Portuguese',r'portugies|portugu'),('Polish',r'polnisch|polska|polsk'),('Croatian',r'kroatisch|hrvatsk'),('Greek',r'griech'),('Romanian',r'rumän|român'),('Russian',r'russ'),('Serbian',r'serb'),('Eritrean / Ethiopian',r'eritre|äthiop|ethiop'),('Syriac / Aramaic',r'syr|aramä'),('Coptic',r'kopt|coptic'),('Armenian',r'armen'),('Tamil',r'tamil'),('Ghanaian / African',r'afrik|african|ghana|nigeria'),('Persian',r'persisch|farsi|iran'),('Arabic',r'arabisch|arabic'),('Hungarian',r'ungar'),('Chin',r'\bchin\b')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
# ---- geometry helpers
def geom(g,tol=0.0004):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
K5=gpd.read_file(W+'krs.gpkg').to_crs(4326)
KN={'Offenbach':'Kreis Offenbach'}
def kname(r): return r.GEN if r.BEZ=='Kreisfreie Stadt' else ('Kreis '+r.GEN if not r.GEN.endswith('kreis') and not r.GEN.endswith('Kreis') else r.GEN)
krsname={r.AGS:kname(r) for _,r in K5.iterrows()}
KEYS=['pop','chg','chr','cath','prot','other','u18','o65','for','noneu','space','lone','single','senhh','kids','own','rent','vac','newb','nb20','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for _,u in U.iterrows():
    r=A.loc[u.id];p=dict(id=u.id,n=u.n,b=krsname[u.krs],c=u.city or '',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if u.id in rank.index: p['gr']=[int(rank[u.id]),int(p5[list(Pm.index).index(u.id)]),int(p95[list(Pm.index).index(u.id)]),[int(round(x)) for x in Pm.loc[u.id]]]
    if u.id in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry)))
boro=[]
for _,k in K5.iterrows():
    c=k.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=krsname[k.AGS],c=[round(c.y,4),round(c.x,4)]),geometry=geom(k.geometry,0.0008)))
# ---- layers: S-Bahn / U-Bahn / Stadtbahn lines and stations; new-building squares
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
for r in RT:
    ref=(r.get('ref') or '').strip();net=(r.get('network') or '')
    if r['route']=='train' and re.fullmatch(r'S\d',ref) and not re.search('Neckar|Karlsruh',net) and not (r.get('name') or '').startswith('S-Bahn S'):
        key=ref
    elif r['route'] in('subway','light_rail') and re.fullmatch(r'U\d{1,2}',ref): key=ref
    else: continue
    L=lines.setdefault(key,{'n':key,'c':r.get('colour') or ('#00843d' if key.startswith('S') else '#1c63b7'),'g':[]})
    seen=set(map(lambda x:(tuple(x[0]),tuple(x[-1])),L['g']))
    for s in r['segs']:
        if len(s)>1 and (tuple(s[0]),tuple(s[-1])) not in seen: L['g'].append(s);seen.add((tuple(s[0]),tuple(s[-1])))
# merge near-identical segments across lines is not needed; simplify coordinates
from shapely.geometry import LineString
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0002).coords] for s in L['g']]
regu=U.union_all()
from shapely.prepared import prep
RP=prep(regu)
ST=json.load(open(W+'osm_stations.json'))
segs=[(k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1]
from shapely.strtree import STRtree
tr=STRtree([g for _,g in segs])
st=[];seenst=set()
for la,lo,n,rw,stt,net,op in ST:
    if rw=='tram_stop' or not n or not RP.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][0] for i in tr.query(pt.buffer(0.0015)) if segs[i][1].distance(pt)<0.0012))
    key=(n,round(la,2),round(lo,2))
    if key in seenst: continue
    seenst.add(key)
    st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Regionalbahnhof',1 if near else 0])
# new-building squares: 100 m cells with buildings completed 2020 or later (Zensus 2022)
cells=pd.read_pickle(W+'cells.pkl');nb=cells[cells.a2020undspaeter.fillna(0)>=1][['x','y','a2020undspaeter','id']]
from pyproj import Transformer
t=Transformer.from_crs(3035,4326,always_xy=True);lo,la=t.transform(nb.x.values,nb.y.values)
from scipy.spatial import cKDTree
KX=math.cos(math.radians(50.1));ct=cKDTree(np.c_[[c['la']*111200 for c in cong],[c['lo']*111320*KX for c in cong]])
nn=ct.query_ball_point(np.c_[la*111200,lo*111320*KX],500)
hs=[[round(a,5),round(b,5),'',int(n),0,'',0,len(q)] for a,b,n,q in zip(la,lo,nb.a2020undspaeter.values,nn)]
print('lines',list(lines),'stations',len(st),'new-building squares',len(hs))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=hs,gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong,fam=CH['fam']),open(W+'D_base.json','w'),ensure_ascii=False)
A.to_pickle(W+'unit_stats2.pkl')
