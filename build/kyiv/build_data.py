# assemble the Kyiv map data: 107 neighbourhoods in 10 raions, measures, two-part Gap Index, churches, Metro layer
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections,pickle,sys
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
sys.path.insert(0,'/tmp/ky/build');from translit import tr
W='/tmp/ky/'
AR=pickle.load(open(W+'areas.pkl','rb'))
U=gpd.GeoDataFrame([dict(n=a['n'],en=a['en'],b=a['b'],ben=a['ben'],geometry=a['g'],pt=a['pt']) for a in AR['areas']],crs=4326);U['id']=U.index
U['b_en']=U.ben+' district';U['b_uk']=U.b+' район'
U['km2']=U.to_crs(32636).area/1e6
cells=pd.read_pickle(W+'cells.pkl');S=TOTAL=2952301/cells.p25.sum()
g=cells.groupby('id').agg(res=('res','sum'),p25=('p25','sum'),p15=('p15','sum'),kid=('kid','sum'),old=('old','sum'))
A=U.set_index('id').join(g).fillna({'res':0,'p25':0,'p15':0,'kid':0,'old':0})
A['pop']=A.res;A['dens']=A['pop']/A.km2
A['chg']=100*(A.p25/A.p15-1);A.loc[A.p15*S<1000,'chg']=np.nan
A['kid']=100*A.kid/A.p25.replace(0,np.nan);A['old']=100*A.old/A.p25.replace(0,np.nan)
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
SHORT={'U':('Orthodox church (OCU)','Православний храм (ПЦУ)'),'M':('Orthodox church (UOC)','Православний храм (УПЦ)'),'O':('Orthodox church','Православний храм'),'E':('Orthodox church','Православний храм'),'C':('Catholic church','Римо-католицький костел'),'G':('Greek Catholic church','Греко-католицька церква'),'P':('Baptist church','Баптистська церква'),'T':('Pentecostal church','Пʼятидесятницька церква'),'D':('Adventist church','Адвентистська церква'),'V':('Evangelical church','Євангельська церква'),'L':('Protestant church','Протестантська церква'),'A':('Anglican church','Англіканська церква'),'X':('Church','Церква')}
for c in cong:
    if not (c.get('n') or '').strip(): c['n']='';c['unnamed']=True
sidx=U.sindex
for c in cong:
    p=Point(c['lo'],c['la']);hit=[i for i in sidx.query(p) if U.geometry.iloc[i].contains(p)]
    if not hit: hit=[int(U.geometry.distance(p).values.argmin())]
    c['uid']=int(U.id.iloc[hit[0]])
print('unplaced',sum(c['uid'] is None for c in cong))
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop'].replace(0,np.nan)
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(str(i),{}).get('ppc') for i in A.index]
    A['beyond%d'%L]=[AC[L].get(str(i),{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(str(i),{}).get('walk') for i in A.index]
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200):
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9));p2=prank(Rk.chg.fillna(Rk.chg.median()))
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
sens={'Walk limit 10 minutes (800 m)':cmp(parts(800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(1600).mean(axis=1))}
drop={'Only residents per church':cmp(Pm.iloc[:,0]),'Only growth':cmp(Pm.iloc[:,1])}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'en'],A.loc[i,'ben'],round(A.loc[i,'pop'])) for i in rank.sort_values().index[:15]])
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','kid','old','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for i,u in U.iterrows():
    r=A.loc[i];p=dict(id=str(i),n=u.en,nr=u.n,b=u.b_en,br=u.b_uk,c='',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00015)))
DD=U.dissolve('b_en').reset_index()
boro=[]
for _,r in DD.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.b_en,nr=r.b_uk,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
MCOL={'M1':'#e4181c','M2':'#0072bc','M3':'#00a650'}
MN={'M1':('Metro line M1 (Sviatoshynsko-Brovarska)','Лінія метро М1 (Святошинсько-Броварська)'),'M2':('Metro line M2 (Obolonsko-Teremkivska)','Лінія метро М2 (Оболонсько-Теремківська)'),'M3':('Metro line M3 (Syretsko-Pecherska)','Лінія метро М3 (Сирецько-Печерська)')}
for r in RT:
    if r['route']!='subway': continue
    nm=(r.get('name') or '')
    key='M1' if 'Святошинсько' in nm or 'Червона' in nm else 'M2' if 'Оболонсько' in nm or 'Синя' in nm else 'M3' if 'Сирецько' in nm or 'Зелена' in nm else None
    if not key: print('route?',nm,r.get('ref'));continue
    L=lines.setdefault(key,{'n':MN[key][0],'nr':MN[key][1],'c':MCOL[key],'g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for sg in r['segs']:
        if len(sg)>1 and (tuple(sg[0]),tuple(sg[-1])) not in seen: L['g'].append(sg);seen.add((tuple(sg[0]),tuple(sg[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g'] if len(s)>1]
lines=collections.OrderedDict(sorted(lines.items()))
from shapely.prepared import prep
from shapely.strtree import STRtree
MO=U.union_all()
segs=[(L['n'],k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];trr=STRtree([g for _,_,g in segs])
st=[];seenst=set();MPI=prep(MO)
for la,lo,n,nen,rw,stt,net in json.load(open(W+'osm_stations.json')):
    if not n or not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in trr.query(pt.buffer(0.0015)) if segs[i][2].distance(pt)<0.0012))
    if stt!='subway' and not near and rw not in('station','halt'): continue
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n+(' ('+(nen or tr(n))+')'),', '.join(near) if near else 'Railway station',1 if near else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats.pkl')
print('pop',round(A['pop'].sum()),'churches placed',sum(1 for c in cong if c['uid'] is not None),'of',len(cong))
for b,gr in A.groupby('ben'): print(b,round(gr['pop'].sum()),gr.n_ch.sum(),round(1e4*gr.n_ch.sum()/gr['pop'].sum(),2),round((gr.beyond1200*gr['pop']).sum()/gr['pop'].sum(),1))
