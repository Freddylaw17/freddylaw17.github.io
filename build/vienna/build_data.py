# assemble the Vienna map data: areas, measures, Gap Index, churches, layers
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from scipy.stats import spearmanr
W='/tmp/vi/';R=W+'raw/'
U=gpd.read_file(W+'units.gpkg').to_crs(4326).set_index('id')
A=pd.read_pickle(W+'area_stats.pkl')
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
cong=[c for c in cong if not re.search(r'haus der caritas',c['n'],re.I)]
sidx=U.sindex
for c in cong:
    p=Point(c['lo'],c['la']);hit=[i for i in sidx.query(p) if U.geometry.iloc[i].contains(p)]
    c['uid']=int(U.index[hit[0]]) if hit else None
cnt=collections.Counter(c['uid'] for c in cong)
A['n_ch']=[cnt.get(i,0) for i in A.index];A['ch']=10000*A.n_ch/A['pop'].where(A['pop']>0)
for L in (800,1200,1600):
    A['ppc%d'%L]=[AC[L].get(str(i),AC[L].get(i,{})).get('ppc') if isinstance(AC[L],dict) else None for i in A.index]
    A['beyond%d'%L]=[AC[L].get(str(i),AC[L].get(i,{})).get('beyond') for i in A.index]
A['walk']=[AC[1200].get(str(i),AC[1200].get(i,{})).get('walk') for i in A.index]
# ---- Gap Index: three equal parts (need, residents per church, growth); no small-area religion data exist for Vienna
Rk=A[A['pop']>=1000].copy();NR=len(Rk)
def prank(s,high=True):
    s=s.astype(float);return (s.rank(pct=True) if high else (-s).rank(pct=True))*100
def parts(walk=1200,need='crowd',growth='both'):
    p1={'crowd':prank(Rk.crowd),'unemp':prank(Rk.unemp),'both':(prank(Rk.crowd)+prank(Rk.unemp))/2}[need]
    p2=prank(Rk['ppc%d'%walk].astype(float).fillna(1e9))
    g1=prank(Rk.chg.fillna(Rk.chg.median()));g2=prank(Rk.proj)
    p3={'both':(g1+g2)/2,'past':g1}[growth]
    return pd.concat([p1,p2,p3],axis=1)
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
 'Need = unemployment':cmp(parts(need='unemp').mean(axis=1)),'Need = both measures':cmp(parts(need='both').mean(axis=1)),'Growth = past change only':cmp(parts(growth='past').mean(axis=1))}
drop={['Without need','Without residents per church','Without growth'][i]:cmp(Pm.drop(columns=Pm.columns[i]).mean(axis=1)) for i in range(3)}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(U.loc[i,'n'],U.loc[i,'b']) for i in rank.sort_values().index[:15]])
# ---- languages in church names
LANGS=[('English',r'\bchurch\b|chapel\b|international|fellowship|ministr|calvary|hillsong|life church|four corners|christian center|community church'),('Korean',r'korean|koreanisch|한인'),('Chinese',r'chinesisch|chinese|華人|华人'),('Arabic',r'arabisch|arabic'),('Persian',r'persisch|farsi|iran'),('Spanish and Latin American',r'iglesia|latina|spanisch|hispan'),('Portuguese',r'assembleia|portugies|brasil'),('Polish',r'polnisch|polsk'),('Croatian',r'kroatisch|hrvatsk'),('Serbian',r'serb|sava'),('Romanian',r'rumän|român|biserica'),('Russian',r'russ|sobranie'),('Bulgarian',r'bulgar'),('Greek',r'griech'),('Ukrainian',r'ukrain'),('Coptic',r'kopt|coptic'),('Armenian',r'armen'),('Syriac',r'syr'),('Georgian',r'georg.*orthod'),('African',r'afrik|african|ghana|nigeria|pentecost austria|apostolic church|rccg|deeper christian|cite du feu'),('Macedonian',r'mazedon'),('Hungarian',r'ungar'),('Filipino',r'filipin|philippin'),('Finnish and Swedish',r'finnisch|schwedisch')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def geom(g,tol=0.00012):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','chg','proj','u15','o65','for','abroad','noneu','crowd','space','unemp','loweduc','uni','single','own','rent','newb','inc','ch','ppc','beyond','walk','gap']
def mv(r,k):
    v={'ppc':r.ppc1200,'beyond':r.beyond1200,'gap':score.get(r.name)}.get(k,r.get(k) if k in r else None)
    if v is None or (isinstance(v,float) and math.isnan(v)): return [None,None,bool(r['pop']>=100)]
    return [round(float(v),2),None,bool(r['pop']>=100)]
feats=[]
for i,u in U.iterrows():
    r=A.loc[i];p=dict(id=str(i),n=u.n,b=u.b,c='',res=bool(r['pop']>=100),m={k:mv(r,k) for k in KEYS})
    if i in rank.index:
        j=list(Pm.index).index(i);p['gr']=[int(rank[i]),int(p5[j]),int(p95[j]),[int(round(x)) for x in Pm.loc[i]]]
    if i in robust: p['cc']='l'
    c=u.geometry.representative_point();p['pt']=[round(c.y,5),round(c.x,5)]
    feats.append(dict(type='Feature',properties=p,geometry=geom(u.geometry)))
BZ=gpd.read_file(R+'BEZIRKSGRENZEOGD.json').to_crs(4326)
BEZ=['Innere Stadt','Leopoldstadt','Landstraße','Wieden','Margareten','Mariahilf','Neubau','Josefstadt','Alsergrund','Favoriten','Simmering','Meidling','Hietzing','Penzing','Rudolfsheim-Fünfhaus','Ottakring','Hernals','Währing','Döbling','Brigittenau','Floridsdorf','Donaustadt','Liesing']
boro=[]
for _,k in BZ.iterrows():
    b=int(k.BEZNR);c=k.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=f'{b}. {BEZ[b-1]}',c=[round(c.y,4),round(c.x,4)]),geometry=geom(k.geometry,0.0002)))
# ---- layers: U-Bahn and S-Bahn lines from OSM, stations, municipal housing estates
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
UCOL={'U1':'#e3000f','U2':'#a862a4','U3':'#eb6a0a','U4':'#1fa22e','U5':'#5fb7b9','U6':'#9d6930'}
for r in RT:
    ref=(r.get('ref') or '').strip()
    if r['route']=='subway' and ref in UCOL: key=ref
    elif r['route']=='train' and re.fullmatch(r'S\d{1,2}',ref) and 'Wien' in (r.get('name') or '')+(r.get('network') or '')+'Wien': key=ref
    else: continue
    L=lines.setdefault(key,{'n':key,'c':UCOL.get(key) or r.get('colour') or '#0f7ac0','g':[]})
    seen=set((tuple(x[0]),tuple(x[-1])) for x in L['g'])
    for s in r['segs']:
        if len(s)>1 and (tuple(s[0]),tuple(s[-1])) not in seen: L['g'].append(s);seen.add((tuple(s[0]),tuple(s[-1])))
for L in lines.values(): L['g']=[[[round(x,4),round(y,4)] for x,y in LineString(s).simplify(0.0001).coords] for s in L['g']]
VI=BZ.union_all()
from shapely.prepared import prep
VP=prep(VI.buffer(0.01))
for L in lines.values(): L['g']=[s for s in L['g'] if any(VP.contains(Point(p)) for p in s)]
lines={k:v for k,v in lines.items() if v['g']}
from shapely.strtree import STRtree
segs=[(k,LineString(s)) for k,L in lines.items() for s in L['g'] if len(s)>1];tr=STRtree([g for _,g in segs])
st=[];seenst=set();VPI=prep(VI)
for la,lo,n,rw,stt,net,op in json.load(open(W+'osm_stations.json')):
    if rw=='tram_stop' or not n or not VPI.contains(Point(lo,la)): continue
    pt=Point(lo,la);near=sorted(set(segs[i][0] for i in tr.query(pt.buffer(0.0015)) if segs[i][1].distance(pt)<0.0012),key=lambda x:(x[0],int(x[1:])))
    key=(n,round(la,3),round(lo,3))
    if key in seenst: continue
    seenst.add(key);st.append([round(la,5),round(lo,5),n,', '.join(near) if near else 'Regionalbahnhof',1 if near else 0])
from scipy.spatial import cKDTree
KX=math.cos(math.radians(48.2));ct=cKDTree(np.c_[[c['la']*111200 for c in cong],[c['lo']*111320*KX for c in cong]])
GB=gpd.read_file(R+'GEMBAU.json').to_crs(4326);GB['pt']=GB.geometry.representative_point()
hs=[]
for _,g in GB.iterrows():
    la,lo=g.pt.y,g.pt.x;q=ct.query_ball_point([la*111200,lo*111320*KX],500)
    nm=g.HOFNAME.title() if g.HOFNAME else ''
    hs.append([round(la,5),round(lo,5),nm,int(g.WOHNUNGSANZAHL) if g.WOHNUNGSANZAHL==g.WOHNUNGSANZAHL and g.WOHNUNGSANZAHL else 0,0,str(g.BAUJAHR or ''),0,len(q)])
print('lines',list(lines),'stations',len(st),'council estates',len(hs),'flats',sum(h[3] for h in hs))
json.dump(dict(feats=feats,boro=boro,lines=list(lines.values()),st=st,hs=hs,gap=dict(n=NR,k=K,sens=sens,drop=drop,top5=len(robust)),cong=cong,langs={c['ids'][0]:langs(c['n']) for c in cong}),open(W+'D_base.json','w'),ensure_ascii=False)
A.to_pickle(W+'area_stats2.pkl')
