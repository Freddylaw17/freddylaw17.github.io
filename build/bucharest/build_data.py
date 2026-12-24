# assemble the Bucharest-Ilfov map data: 93 Bucharest neighbourhoods in 6 sectors + 40 Ilfov towns and communes, measures, two-part Gap Index, churches, Metro layer
import json,re,math,numpy as np,pandas as pd,geopandas as gpd,collections
from shapely.geometry import Point,mapping,LineString
from shapely import wkb
from scipy.stats import spearmanr
W='/tmp/bu/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
U['en']=U.n;U['ru']=U.n
U['b_en']=[d if d.startswith('Sector') else 'Ilfov County' for d in U.dz];U['b_ru']=[d.replace('Sector ','Sectorul ') if d.startswith('Sector') else 'Județul Ilfov' for d in U.dz]
U['km2']=U.to_crs(3844).area/1e6
A=U.set_index('id')
A['pop']=A.r25;A['dens']=A.r25/A.km2
A['chg']=100*(A.r21s/A.r11s-1);A.loc[A.r11s<1000,'chg']=np.nan
A['chg21']=100*(A.mis+A.mos)/A.r21s
A['kid']=100*A.ys/A.r21s;A['old']=100*A.os/A.r21s
AC={int(k):v for k,v in json.load(open(W+'access.json')).items()}
cong=json.load(open(W+'churches1.json'))['cong']
SHORT={'O':('Orthodox church','Biserică ortodoxă'),'C':('Catholic church','Biserică romano-catolică'),'G':('Greek-Catholic church','Biserică greco-catolică'),'P':('Baptist church','Biserică baptistă'),'T':('Pentecostal church','Biserică penticostală'),'D':('Adventist church','Biserică adventistă'),'V':('Evangelical church','Biserică evanghelică'),'L':('Protestant church','Biserică protestantă'),'E':('Orthodox church','Biserică ortodoxă'),'A':('Anglican church','Biserică anglicană'),'X':('Church','Biserică')}
GEN=re.compile(r'^(biseric[aă]|capel[aă]|capel[aă] m[aă]n[aă]stire|cas[aă] de rug[aă]ciune|parohia)?$',re.I)
for c in cong:
    n=(c.get('n') or '').strip()
    if not n or GEN.match(n):
        nd=(c.get('n_dir') or '').strip()
        if nd and not GEN.match(nd): c['n']=nd if re.match(r'(parohia|biseric|m[aă]n[aă]stir|schit|capel|catedral)',nd,re.I) else 'Parohia '+nd if c['g']=='O' else nd
        else:
            a=(c.get('adr') or c.get('a') or '').split(',')[0].strip()
            c['n']=SHORT[c['g']][1]+(' ('+a+')' if a else '')
    c.pop('unnamed',None)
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
# ---- Gap Index: two equal parts (residents per church within a 15-minute walk, growth = half 2011-21 change, half share who moved in during the year before the 2021 census); Romania publishes no religion or deprivation figures below city level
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
 'Growth = 2011–2021 only':cmp(parts(growth='long').mean(axis=1)),'Growth = recent movers only':cmp(parts(growth='short').mean(axis=1))}
drop={'Only residents per church':cmp(Pm.iloc[:,0]),'Only growth':cmp(Pm.iloc[:,1])}
robust=set(Pm.index[top5>=0.95])
print('ranked',NR,'K',K,sens,drop,'robust',len(robust))
print('top 15:',[(A.loc[i,'en'],A.loc[i,'b_en']) for i in rank.sort_values().index[:15]])
LANGS=[('English',r'international|english|anglican|anglican[aă]|\bchurch\b|rccg'),('Hungarian',r'reformat|maghiar|calvineum'),('German',r'luteran|lutheran|evanghelic[aă] c\.?a|german'),('Greek',r'greac|greek'),('Armenian',r'armean|armenian'),('Russian (Old Rite)',r'rit vechi|lipoven'),('Arabic / Coptic',r'copt'),('Italian',r'italian'),('Korean',r'corean|korean'),('Deaf (sign language)',r'surz|surdo')]
def langs(n): return [l for l,rx in LANGS if re.search(rx,n,re.I)]
def geom(g,tol=0.0002):
    g=g.simplify(tol,preserve_topology=True)
    def r(c): return [[round(x,5),round(y,5)] for x,y in c]
    m=mapping(g)
    if m['type']=='Polygon': return {'type':'Polygon','coordinates':[r(x) for x in m['coordinates']]}
    return {'type':'MultiPolygon','coordinates':[[r(x) for x in p] for p in m['coordinates']]}
KEYS=['pop','dens','chg','chg21','kid','old','ch','ppc','beyond','walk','gap']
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
DD=U.dissolve('b_en').reset_index()
boro=[]
for _,r in DD.iterrows():
    c=r.geometry.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=r.b_en,nr=r.b_ru,c=[round(c.y,4),round(c.x,4)]),geometry=geom(r.geometry,0.0003)))
# ---- layers: Metro (M1, M2) and SKM suburban rail (S1–S40) from OSM
RT=json.load(open(W+'osm_routes.json'));lines=collections.OrderedDict()
for r in RT:
    ref=(r.get('ref') or '').strip()
    if r['route']=='subway' and re.fullmatch(r'M[1-6]',ref): key=ref;lab='Metro line '+ref;labr='Magistrala de metrou '+ref;col={'M1':'#e5c100'}.get(ref,r.get('colour') or '#555')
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
def lkey(k): return (0 if k.startswith('M') else 1,int(re.sub(r'\D','',k) or 0))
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
