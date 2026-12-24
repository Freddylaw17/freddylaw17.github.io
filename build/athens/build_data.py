import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
W='/tmp/at/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units_raw.pkl'),crs=4326).reset_index(drop=True).rename(columns={'ru':'rgu'});U['id']=U.index
RUE={'Περιφερειακή Ενότητα Κεντρικού Τομέα Αθηνών':('Central Athens','Κεντρικός Τομέας Αθηνών'),'Περιφερειακή Ενότητα Βορείου Τομέα Αθηνών':('North Athens','Βόρειος Τομέας Αθηνών'),
 'Περιφερειακή Ενότητα Δυτικού Τομέα Αθηνών':('West Athens','Δυτικός Τομέας Αθηνών'),'Περιφερειακή Ενότητα Νοτίου Τομέα Αθηνών':('South Athens','Νότιος Τομέας Αθηνών'),
 'Περιφερειακή Ενότητα Πειραιώς':('Piraeus','Πειραιάς'),'Περιφερειακή Ενότητα Ανατολικής Αττικής':('East Attica','Ανατολική Αττική'),'Περιφερειακή Ενότητα Δυτικής Αττικής':('West Attica','Δυτική Αττική')}
def en_name(r):
    e=r.ne or ''
    m=re.match(r'(\d+)(st|nd|rd|th) District of (\w+)',e)
    if m: return f"{m.group(3)} {m.group(1)}{m.group(2)} District"
    e=re.sub(r'^(Municipality|Municipal Unit|Municipal unit) of ','',e);e=re.sub(r' (Municipal Unit|Municipality)$','',e).strip()
    return e
def el_name(r):
    n=r.n
    n=n.replace('Δημοτική Ενότητα ','Δ.Ε. ')
    return n
U['en']=[en_name(r) for r in U.itertuples()];U['ru']=[el_name(r) for r in U.itertuples()]
print('no english',U[U.en==''].n.tolist())
U['b_en']=[RUE[x][0] for x in U.rgu];U['b_ru']=[RUE[x][1] for x in U.rgu]
U['km2']=U.to_crs(2100).area/1e6
A=U.set_index('id')
A['pop']=A.r21s;A['dens']=A.r21s/A.km2
A['chg']=100*(A.r21/A.r11.where(A.r11>0)-1);A.loc[A.r11<1000,'chg']=np.nan
A['chg21']=100*A.mis/A.r21s;A['kid']=100*A.ys/A.r21s;A['old']=100*A.os/A.r21s
A['fore']=100*(A.fes+A.fos)/A.r21s
A['nojob']=100*(1-A.emps/A['as'].where(A['as']>0))
A['deg']=np.where(A.kind!='c',100*A.c_deg/A.c_cls,np.nan)
A['nongr']=np.where(A.kind!='c',100*A.c_nongr/A.cpop,np.nan)
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop']
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(str(i),{}).get('ppc') for i in A.index];A['beyond%d'%L]=[AC[L].get(str(i),{}).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(str(i),{}).get('walk') for i in A.index]
print(A[['en','pop','chg','nojob','deg','fore','ch','beyond1200']].describe().round(1).to_string())
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s): return s.astype(float).rank(pct=True)*100
def parts(walk=1200,growth='chg'):
    p1=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9));p2=prank(Rk.nojob.fillna(Rk.nojob.median()));p3=prank(Rk[growth].fillna(Rk[growth].median()))
    return pd.concat([p1,p2,p3],axis=1)
Pm=parts();score=Pm.mean(axis=1);rank=score.rank(ascending=False,method='min').astype(int);K=round(NR*0.15)
rng=np.random.default_rng(7);Wt=rng.dirichlet([1,1,1],1000)
RK=np.array([pd.Series(Pm.values@w,index=Pm.index).rank(ascending=False,method='min').values for w in Wt])
p5,p95=np.percentile(RK,5,axis=0).astype(int),np.percentile(RK,95,axis=0).astype(int);top5=(RK<=round(NR*0.2)).mean(axis=0)
def cmp(sc):
    r2=sc.rank(ascending=False,method='min');top=set(rank[rank<=K].index);t2=set(r2[r2<=K].index)
    return [round(float(spearmanr(score,sc)[0]),3),len(top&t2)]
sens={'Walk limit 10 minutes (800 m)':cmp(parts(walk=800).mean(axis=1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(walk=1600).mean(axis=1)),'Growth = moved in during the last year':cmp(parts(growth='chg21').mean(axis=1))}
drop={'Without residents per church':cmp(Pm.iloc[:,[1,2]].mean(axis=1)),'Without not in work':cmp(Pm.iloc[:,[0,2]].mean(axis=1)),'Without growth':cmp(Pm.iloc[:,[0,1]].mean(axis=1))}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 12:',[(A.loc[i,'en'],A.loc[i,'b_en']) for i in rank.sort_values().index[:12]])
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    if m['type']=='MultiPolygon': return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
    polys=[p for p in getattr(g,'geoms',[]) if p.geom_type in('Polygon','MultiPolygon')]
    from shapely.ops import unary_union
    return geom(unary_union(polys),0)
KEYS=['pop','dens','chg','chg21','kid','old','fore','deg','nojob','ch','ppc','beyond','walk','gap']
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
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry,0.00012)))
DD=U[['b_en','b_ru','geometry']].dissolve('b_en',aggfunc='first').reset_index()
boro=[]
for _,r in DD.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.b_en,nr=r.b_ru,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# lines and stations
E=json.load(open(W+'raw/rail.json'))['elements'];lines=collections.OrderedDict()
for e in E:
    if e['type']!='relation': continue
    t=e['tags'];ref=(t.get('ref') or '').replace('Μ','M').replace('Τ','T');rt=t.get('route')
    if rt=='subway': key=ref;lab=('Metro line '+ref[1],'Γραμμή Μετρό '+ref[1])
    elif rt=='tram': key='T';lab=('Tram','Τραμ')
    elif rt=='train' and ref.startswith('A'): key='P';lab=('Suburban railway (Proastiakos)','Προαστιακός')
    else: continue
    col={'M1':'#007a33','M2':'#da291c','M3':'#10069f','T':'#83b81a','P':'#e5a50a'}[key]
    L=lines.setdefault(key,{'n':lab[0],'nr':lab[1],'c':col,'g':[]})
    for m in e['members']:
        if m['type']=='way' and m.get('geometry') and m.get('role') in ('',None):
            sg=[[p['lon'],p['lat']] for p in m['geometry']]
            if len(sg)>1: L['g'].append(sg)
for L in lines.values():
    seen=set();G=[]
    for s in L['g']:
        k=(tuple(s[0]),tuple(s[-1]));k2=(k[1],k[0])
        if k in seen or k2 in seen: continue
        seen.add(k);G.append([[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords])
    L['g']=G
from shapely.prepared import prep
from shapely.strtree import STRtree
MO=U.union_all();MPI=prep(MO);VP=prep(MO.buffer(0.02))
for L in lines.values(): L['g']=[s for s in L['g'] if any(VP.contains(Point(p)) for p in s)]
lines={k:v for k,v in lines.items() if v['g']}
segs=[(L['n'],k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,_,g in segs])
def lkey(k): return {'M1':0,'M2':1,'M3':2,'T':3,'P':4}[k]
st=[];seen=set()
for e in E:
    if e['type']!='node' or 'lat' not in e: continue
    t=e.get('tags',{});n=t.get('name') or ''
    if not n or t.get('railway')=='tram_stop': continue
    la,lo=e['lat'],e['lon']
    if not MPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][1] for i in tr.query(pt.buffer(0.0015)) if segs[i][2].distance(pt)<0.0012),key=lkey)
    key=(n,round(la,3),round(lo,3))
    if key in seen: continue
    seen.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Railway station',1 if any(x.startswith('M') for x in near) else 0])
print('lines',list(lines),'stations',len(st))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=[],gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong),open(W+'D_base.json','w'),ensure_ascii=False)
A.drop(columns='geometry').to_pickle(W+'area_stats2.pkl')
