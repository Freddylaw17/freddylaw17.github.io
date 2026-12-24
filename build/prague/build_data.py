# assemble the Prague map data: 131 neighbourhood areas (cadastral areas split by city district) in 22 administrative districts, measures, three-part Gap Index, churches, Metro and rail layers
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from shapely import wkb
from scipy.stats import spearmanr
W='/tmp/pr/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
U['en']=U.n;U['ru']=U.n
U['b_en']=U.dz;U['b_ru']=U.dz
U['km2']=U.to_crs(5514).area/1e6
A=U.set_index('id')
A['pop']=A.p24;A['dens']=A.p24/A.km2
A['chg']=100*(A.p21/A.p11-1);A.loc[A.p11<1000,'chg']=np.nan
DZ=json.load(open(W+'raw/csu_districts.json'))
A['chg21']=[100*(DZ['D24'][m]/DZ['D21'][m]-1) for m in A.mk]
A['kid']=A.y;A['old']=A.o;A['fb']=A.fb
A['need']=[DZ['rel'][m]['nonchr'] for m in A.mk];A['nrel']=[DZ['rel'][m]['nr'] for m in A.mk]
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
# ---- Gap Index: three equal parts (share not stating a Christian faith among census 2021 answers, by city district; residents per church within a 15-minute walk; growth)
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,growth='both'):
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    g1=prank(Rk.chg.fillna(Rk.chg.median()));g2=prank(Rk.chg21.fillna(Rk.chg21.median()))
    p2={'both':(g1+g2)/2,'long':g1,'short':g2}[growth]
    p0=prank(Rk.need)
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
 'Growth = 2011–2021 only':cmp(parts(growth='long').mean(axis=1)),'Growth = 2021–2024 only':cmp(parts(growth='short').mean(axis=1))}
drop={'Without the faith part':cmp(Pm.iloc[:,1:].mean(axis=1)),'Without residents per church':cmp(Pm.iloc[:,[0,2]].mean(axis=1)),'Without growth':cmp(Pm.iloc[:,:2].mean(axis=1))}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'en'],A.loc[i,'b_en']) for i in rank.sort_values().index[:15]])
LANGS=[('English',r'international|english|\bchurch\b|icf|rccg|christ embassy|dunamis|pentecost,|anglican|life tree|lighthouse|destiny|heart prague|faith community|esumc|ag prague|jesus is lord'),('Korean',r'korean|한인|한마음'),('Ukrainian',r'ukrajin|уцхв|filadelfia'),('Russian',r'виноград|russian|ruská'),('Slovak',r'ecav|slovensk'),('Romanian',r'român|romanian'),('Greek',r'ελλην|greek orthodox'),('Arabic (Coptic)',r'koptsk'),('Armenian',r'arménsk'),('German',r'deutsch|německ')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','chg21','need','kid','old','fb','ch','ppc','beyond','walk','gap']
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
DD=pd.read_pickle(W+'districts.pkl')
boro=[]
for _,r in DD.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.so,nr=r.so,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# ---- layers: Metro (A, B, C) and the Esko suburban rail lines (S) from OSM
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
MC={'A':'#1a9e48','B':'#f9b81a','C':'#d6202a'}
for r in RT:
    ref=(r.get('ref') or '').strip()
    if r['route']=='subway' and ref in MC: key='M'+ref;lab='Metro line '+ref;labr='Linka metra '+ref;col=MC[ref]
    elif r['route']=='train' and 'Pražská integrovaná doprava' in (r.get('network') or '') and re.fullmatch(r'S\d+',ref): key=ref;lab='Esko line '+ref;labr='Linka Esko '+ref;col=r.get('colour') or '#555'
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
def lkey(k): return (0 if k.startswith('M') else 1,k if k.startswith('M') else int(re.sub(r'\D','',k) or 0))
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in tr.query(pt.buffer(0.0015)) if segs[i][2].distance(pt)<0.0012),key=lkey)
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Railway station',1 if near else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong,langs={c['ids'][0]:langs((c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or '')) for c in cong}),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
