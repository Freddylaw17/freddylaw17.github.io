# assemble the Moscow map data: districts, measures, two-part Gap Index, churches, rail layers
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from shapely import wkb
from scipy.stats import spearmanr
W='/tmp/mo/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
OKEN={'Центральный':'Central','Северный':'Northern','Северо-Восточный':'North-Eastern','Восточный':'Eastern','Юго-Восточный':'South-Eastern','Южный':'Southern','Юго-Западный':'South-Western','Западный':'Western','Северо-Западный':'North-Western','Зеленоградский':'Zelenograd','Новомосковский':'Novomoskovsky','Троицкий':'Troitsky'}
U['en']=[(e if e else (re.search(r'\[(.*?)\]',l).group(1) if '[' in l else l)) for e,l in zip(U.en,U.latin)]
U['ru']=U.osm
U['b_en']=[OKEN[o]+' okrug' for o in U.ok];U['b_ru']=[o+' округ' for o in U.ok]
U['km2']=U.to_crs(32637).area/1e6
A=U.set_index('id')
A['pop']=A.p25;A['dens']=A.p25/A.km2
A['chg']=100*(A.p25/A.p10-1);A.loc[A.p10<1000,'chg']=np.nan
A['chg21']=100*(A.p25/A.p21-1);A.loc[A.p21<1000,'chg21']=np.nan
A['chg02']=100*(A.p25/A.p02-1);A.loc[(A.p02.isna())|(A.p02<1000),'chg02']=np.nan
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
# ---- Gap Index: two equal parts (residents per church within a 15-minute walk, growth); Russia publishes no religion or deprivation figures for districts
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
 'Growth = 2010–2025 only':cmp(parts(growth='long').mean(axis=1)),'Growth = 2021–2025 only':cmp(parts(growth='short').mean(axis=1))}
drop={'Only residents per church':cmp(Pm.iloc[:,0]),'Only growth':cmp(Pm.iloc[:,1])}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'en'],A.loc[i,'b_en']) for i in rank.sort_values().index[:15]])
LANGS=[('English',r'\bchurch\b|international|onnuri|anglican|англикан|st andrew'),('Korean',r'корейск|onnuri|онну|корё'),('Armenian',r'армянск|сурб'),('Georgian',r'грузинская православ'),('Serbian',r'сербск'),('Bulgarian',r'болгарск'),('Assyrian',r'ассирийск|мат марьям'),('German',r'немецк|лютеран'),('Polish',r'польск|костел'),('French',r'людовика|французск'),('Deaf (sign language)',r'глухих')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','chg21','chg02','ch','ppc','beyond','walk','gap']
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
ADM=json.load(open(W+'osm_admin.json'))
boro=[]
for t,g in ADM:
    if t.get('admin_level')!='5': continue
    g=wkb.loads(g,hex=True);o=t['name'].split()[0];c=g.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=OKEN[o]+' okrug',nr=o+' округ',c=[round(c.y,4),round(c.x,4)]),geometry=geom(g,0.0004)))
# ---- layers: Metro, Central Circle (MCC) and Central Diameters (MCD) from OSM
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
for r in RT:
    ref=(r.get('ref') or '').strip();nm=r.get('name') or ''
    if r['route']=='subway' and 'метрополитен' in (r.get('network') or '').lower(): key='M'+ref;lab='Metro line '+ref;labr='Линия метро '+ref
    elif ref=='14' and 'Центральное' in nm: key='MCC';lab='Central Circle (MCC, line 14)';labr='Московское центральное кольцо (МЦК)'
    elif (r.get('network') or '')=='МЦД' and re.fullmatch(r'D\d+А?',ref): key=ref.replace('А','');lab='Central Diameter '+key;labr='МЦД-'+key[1:]
    else: continue
    L=lines.setdefault(key,{'n':lab,'nr':labr,'c':r.get('colour') or ('#e4007c' if key=='MCC' else '#0f7ac0'),'g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for s in r['segs']:
        if len(s)>1 and (tuple(s[0]),tuple(s[-1])) not in seen: L['g'].append(s);seen.add((tuple(s[0]),tuple(s[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g'] if len(s)>1]
from shapely.prepared import prep
MO=U.union_all();VP=prep(MO.buffer(0.02))
for L in lines.values(): L['g']=[s for s in L['g'] if any(VP.contains(Point(p)) for p in s)]
lines={k:v for k,v in lines.items() if v['g']}
from shapely.strtree import STRtree
segs=[(L['n'],k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,_,g in segs])
st=[];seenst=set();MPI=prep(MO)
def lkey(k): return (0,int(re.sub(r'\D','',k) or 0)) if k.startswith('M') and k!='MCC' else ((1,0) if k=='MCC' else (2,int(k[1:])))
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in tr.query(pt.buffer(0.0015)) if segs[i][2].distance(pt)<0.0012),key=lkey)
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Regionalbahnhof',1 if near else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong,langs={c['ids'][0]:langs((c.get('n_mp') or c['n'] or '')+' '+(c.get('n_dir') or '')+' '+(c.get('den') or '')) for c in cong}),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
print('pop',A['pop'].sum(),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
