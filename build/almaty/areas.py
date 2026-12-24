# Almaty: 8 city districts (Overture divisions, from OpenStreetMap) and named neighbourhood areas inside them.
# Areas are NOT official units: Voronoi cells around named places (OpenStreetMap place points + Overture neighbourhood points)
# inside each district; cells of more than 45,000 residents are split in parts (k-means on homes), cells under 300 residents merged.
# Residents: Overture building footprints x floors, scaled to each district's 1 January 2026 estimate (Bureau of National Statistics via citypopulation.de).
import json,re,math,duckdb,numpy as np,pandas as pd,geopandas as gpd,shapely.wkt as WK
from shapely.geometry import Point,MultiPoint
from shapely.ops import voronoi_diagram,unary_union
from scipy.cluster.vq import kmeans2
W='/tmp/al/';R=W+'raw/'
d=duckdb.sql(f"select * from '{R}ov_div.parquet'").df();d['geometry']=d.g.apply(WK.loads);G=gpd.GeoDataFrame(d,crs=4326)
reg=G[G.subtype=='region'].geometry.iloc[0]
D8=G[(G.subtype=='county')&(G.n.str.contains('ауданы|Ауданы'))&(G.n!='Еңбекшіқазақ ауданы')].copy()
D8['geometry']=D8.geometry.intersection(reg).buffer(0)
# district names and population (citypopulation.de: census 2009, census 2021, estimate 1 Jan 2026)
DN={'Алатау ауданы':('Alatau','Алатауский район',165919,328341,400953),'Алмалы ауданы':('Almaly','Алмалинский район',188667,244941,272739),
 'Әуезов ауданы':('Auezov','Ауэзовский район',287046,346657,360392),'Бостандық ауданы':('Bostandyk','Бостандыкский район',279797,302088,348491),
 'Жетісу ауданы':('Zhetysu','Жетысуский район',140734,185878,198881),'Медеу ауданы':('Medeu','Медеуский район',161572,217773,255078),
 'Наурызбай ауданы':('Nauryzbay','Наурызбайский район',43430,161533,240049),'Түрксіб Ауданы':('Turksib','Турксибский район',182531,243074,271520)}
D8['den']=[DN[n][0] for n in D8.n];D8['dru']=[DN[n][1] for n in D8.n];D8['p09']=[DN[n][2] for n in D8.n];D8['p21']=[DN[n][3] for n in D8.n];D8['p26']=[DN[n][4] for n in D8.n]
D8=D8[['n','den','dru','p09','p21','p26','geometry']].reset_index(drop=True)
TL=dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяәғқңөұүһі',['a','b','v','g','d','e','yo','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','y','','e','yu','ya','a','g','k','n','o','u','u','h','i']))
def tr(w):
    w=re.sub(r'ий\b','iy',w);w=re.sub(r'ая\b','aya',w)
    o=''.join((TL[ch.lower()].capitalize() if ch.isupper() else TL[ch.lower()]) if ch.lower() in TL else ch for ch in w)
    return o
def ru_name(n,ru):
    if ru: return ru
    m=re.match(r'№?(\d+[А-Яа-я]?)-?(?:ші|шы|ші А|шы А)? ?(А )?шағын аудан',n or '')
    if m: return 'Микрорайон №'+m.group(1)+(' А' if m.group(2) else '')
    n=re.sub(r'\s*шағын ауданы?$','',n or '');return n
def tidy(r): return re.sub(r'^(микрорайон|Микрорайон(?! №))\s+|\s+микрорайон$','',r).strip()
BAD=re.compile(r'Bek Air|Fokker|^ТПУ$|^Микрорайоны$|^ЖК |^СТ |^ПК |ТҮК|^Шағын Аудандар|Тёщин|Кольсай',re.I)
def en_name(ru,en):
    if en and re.search(r'\d|Alatay|district',en): en=None
    if en: return re.sub(r'\s*(microdistrict|Microdistrict|neighbourhood)$','',en).strip()
    x=ru.replace('Микрорайон №','Microdistrict ').replace('микрорайон ','').replace(' микрорайон','').replace('мкр. ','').replace('Микрорайон ','')
    return tr(x)
# --- named points
E=[e for e in json.load(open(R+'osm_q1.json'))['elements'] if 'place' in e['tags']]
pts=[]
RANK={'suburb':1,'quarter':2,'village':2,'neighbourhood':3,'hamlet':4,'macrohood':1,'neighborhood':3,'microhood':4,'locality':4}
for e in E:
    t=e['tags']
    if t['place'] not in ('suburb','quarter','neighbourhood','village','hamlet'): continue
    la=e.get('lat',e.get('center',{}).get('lat'));lo=e.get('lon',e.get('center',{}).get('lon'))
    if not t.get('name'): continue
    r=ru_name(t['name'],t.get('name:ru'));pts.append(dict(ru=r,en=en_name(r,t.get('name:en')),kk=t['name'],rk=RANK[t['place']],la=la,lo=lo,src='osm'))
p=duckdb.sql(f"select * from '{R}ov_divpt.parquet'").df()
for _,x in p.iterrows():
    if x.subtype not in ('macrohood','neighborhood','microhood','locality') or x.n=='Алматы': continue
    nc=x.nc if isinstance(x.nc,dict) else {}
    r=ru_name(x.n,nc.get('ru'));pts.append(dict(ru=r,en=en_name(r,nc.get('en')),kk=x.n,rk=RANK[x.subtype],la=x.la,lo=x.lo,src='ov'))
P=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy([q['lo'] for q in pts],[q['la'] for q in pts]),crs=4326).to_crs(32643)
P['ru']=P.ru.apply(tidy);P['en']=[en_name(r,None) if re.search(r'[А-Яа-я]',e or '') else e for r,e in zip(P.ru,P.en)]
P=P[(P.ru.str.len()>1)&~P.ru.str.contains(BAD)&~P.kk.str.contains(BAD)].sort_values('rk').reset_index(drop=True)
keep=[]
for i,r in P.iterrows():
    if any(r.geometry.distance(P.geometry[k])<(450 if r.rk>=3 else 700) or (P.ru[k].lower()==r.ru.lower() and r.geometry.distance(P.geometry[k])<2500) for k in keep): continue
    keep.append(i)
P=P.loc[keep].to_crs(4326)
print('seed points',len(P))
# --- residents on buildings
B=duckdb.sql(f"select * from '{R}ov_bld.parquet'").df()
NONRES={'industrial','retail','school','commercial','roof','garages','garage','kindergarten','warehouse','carport','office','church','mosque','hospital','university','college','service','shed','hangar','public','civic','government','transportation','train_station','stadium','sports_hall','hotel','farm_auxiliary','greenhouse','construction','parking','religious','cathedral','chapel','temple','supermarket','kiosk','toilets'}
B=B[~B['class'].isin(NONRES)]
fl=B.num_floors.astype(float)
fl=fl.where(fl>0,(B.height.astype(float)/3).where(B.height>0))
house=B['class'].isin(['house','detached','semidetached_house','terrace','bungalow'])
fl=fl.fillna(pd.Series(np.where(house,1.3,np.where(B['class']=='apartments',7,np.where(B.ar<300,1.3,np.where(B.ar<800,4,7)))),index=B.index))
B=B[(B.ar>=25)&(B.ar<20000)]
B['w']=B.ar*np.minimum(fl.loc[B.index],30)
BG=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
BG=gpd.sjoin(BG,D8[['geometry']].reset_index().rename(columns={'index':'did'}),predicate='within').drop(columns='index_right')
BG['res']=BG.w*BG.did.map(D8.p26)/BG.groupby('did').w.transform('sum')
print('residents placed',round(BG.res.sum()))
# --- Voronoi areas per district
units=[]
for di,dr in D8.iterrows():
    g=dr.geometry;sp=P[P.within(g)]
    if len(sp)<2: units.append(dict(ru=dr.dru.replace(' район',''),en=dr.den,did=di,geometry=g));continue
    vd=voronoi_diagram(MultiPoint(list(sp.geometry)),envelope=g.envelope.buffer(0.1))
    for cell in vd.geoms:
        c=cell.intersection(g)
        if c.is_empty or c.area<1e-7: continue
        s=sp[sp.within(cell)]
        if not len(s): continue
        s=s.iloc[0];units.append(dict(ru=s.ru,en=s.en,did=di,geometry=c))
U=gpd.GeoDataFrame(units,crs=4326)
def popof(U):
    j=gpd.sjoin(BG[['res','geometry']],U[['geometry']],predicate='within');return j.groupby('index_right').res.sum().reindex(U.index).fillna(0)
U['pop']=popof(U)
# split large areas
DIRS_EN=['north','north-east','east','south-east','south','south-west','west','north-west'];DIRS_RU=['север','северо-восток','восток','юго-восток','юг','юго-запад','запад','северо-запад']
out=[]
for i,u in U.iterrows():
    k=int(math.ceil(u['pop']/45000))
    if k<=1: out.append(u.to_dict());continue
    b=BG[BG.within(u.geometry)];X=np.c_[b.lo.values,b.la.values]
    np.random.seed(1);cent,_=kmeans2(X,k,minit='++',seed=1)
    vd=voronoi_diagram(MultiPoint([Point(x,y) for x,y in cent]),envelope=u.geometry.envelope.buffer(0.05))
    c0=u.geometry.centroid
    for cell in vd.geoms:
        c=cell.intersection(u.geometry)
        if c.is_empty: continue
        cc=c.centroid;ang=(math.degrees(math.atan2(cc.y-c0.y,(cc.x-c0.x)*0.73))+360)%360
        sec=int(((90-ang)%360+22.5)//45)%8
        out.append(dict(u.to_dict(),geometry=c,en=u.en+' ('+DIRS_EN[sec]+')',ru=u.ru+' ('+DIRS_RU[sec]+')'))
U=gpd.GeoDataFrame(out,crs=4326).reset_index(drop=True)
U['geometry']=U.geometry.buffer(0)
U=U.explode(index_parts=False).reset_index(drop=True)
# merge slivers / multi-part pieces under 0.05 km2 or under 300 residents into the neighbour in the same district with the longest border
U['pop']=popof(U);U['km2']=U.to_crs(32643).area/1e6
changed=True
while changed:
    changed=False
    for i in U.sort_values('pop').index:
        u=U.loc[i]
        if u['pop']>=300 and u.km2>=0.05: continue
        nb=U[(U.index!=i)&(U.did==u.did)&U.geometry.intersects(u.geometry.buffer(1e-6))]
        if not len(nb): continue
        if u['pop']<300 and u.km2>3 and u['pop']>=0: 
            # large empty area (mountains, airport, industrial): keep as its own area
            if u.km2>=0.05: continue
        L=nb.geometry.apply(lambda g:g.intersection(u.geometry.buffer(1e-6)).length);j=L.idxmax()
        U.loc[j,'geometry']=unary_union([U.loc[j,'geometry'],u.geometry]).buffer(0);U=U.drop(i);changed=True;break
U=U.reset_index(drop=True);U['pop']=popof(U)
# unique names
for col in ('en','ru'):
    vc=U[col].value_counts()
    for nm in vc[vc>1].index:
        ix=U.index[U[col]==nm]
        for k,i in enumerate(ix): U.loc[i,col]=nm+' '+str(k+1) if U.loc[ix,'did'].nunique()==1 else nm+' ('+(D8.den[U.did[i]] if col=='en' else D8.dru[U.did[i]].replace(' район',''))+')'
FIXEN={'Gornyj Gigant':'Gorny Gigant','Shirokaya chel':'Shirokaya Shchel','Alma Siti':'Alma City','Akadem town':'Akademgorodok','Jana Qairat':'Zhana Kairat','Aqbulaq':'Akbulak','Dostyq':'Dostyk','Kokshoqy':'Kokshoky','Novaya slobodka':'Novaya Slobodka','Malaya stanitsa':'Malaya Stanitsa','Rabochiy posyolok':'Rabochy Posyolok','Kamenskoye plateau':'Kamenskoye Plateau','Abay square':'Abay Square','KP Alem':'Alem','Yubileynyy':'Yubileyny'}
def fixen(e,r):
    e=re.sub(r'^Kottedzhnyy gorodok "Zelyonye kholmy"','Zelyonye Kholmy',e);e=e.replace('Älmerek','Almerek')
    m=re.match(r'^(\d+)-y(.*)$',e)
    if m: e='Microdistrict '+m.group(1)+m.group(2)
    for a,b in FIXEN.items(): e=re.sub('^'+re.escape(a)+r'(?=$| \(| \d)',b,e)
    return e
def fixru(r):
    r=re.sub(r'^(\d+)-й(.*)$',r'\1-й микрорайон\2',r);r=r.replace('КП Алем','Алем').replace('Коттеджный городок "Зелёные холмы"','Зелёные холмы');return r
U['en']=[fixen(e,r) for e,r in zip(U.en,U.ru)];U['ru']=[fixru(r) for r in U.ru]
U['dist_en']=U.did.map(D8.den);U['dist_ru']=U.did.map(D8.dru)
for c in ('p09','p21','p26'): U['d'+c]=U.did.map(D8[c])
U['km2']=U.to_crs(32643).area/1e6
print('areas',len(U),'pop',round(U['pop'].sum()),'>=1000:',(U['pop']>=1000).sum(),'max',round(U['pop'].max()))
print(U.groupby('dist_en').size())
U.to_pickle(W+'units0.pkl');D8.to_pickle(W+'districts.pkl')
# residents pooled to 50 m squares for the walking model
KX=math.cos(math.radians(43.25))
j=gpd.sjoin(BG[['lo','la','res','geometry']],U[['geometry']],predicate='within').rename(columns={'index_right':'id'})
j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['id','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index()
c.to_pickle(W+'cells.pkl');print('cells',len(c))
