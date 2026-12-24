# Bucharest + Ilfov: the 6 sectors of Bucharest split into neighbourhoods (cartiere) by OpenStreetMap place points
# (Voronoi cells clipped to each sector; Bucharest neighbourhoods have no official boundaries), and the 40 towns
# and communes of Ilfov County (official). Residents: Eurostat/INS Census 2021 1 km grid and GEOSTAT 2011 grid,
# shared out over buildings (Overture Maps footprints), scaled to census totals by sector / commune.
import json,math,re,numpy as np,pandas as pd,geopandas as gpd
from shapely import wkb
from shapely.geometry import Point,MultiPoint,box
from shapely.ops import voronoi_diagram,unary_union
W='/tmp/bu/'
A=json.load(open(W+'osm_admin.json'))
IL=[wkb.loads(g,hex=True) for t,g in A if t.get('admin_level')=='4' and t['name']=='Ilfov'][0]
BU=[wkb.loads(g,hex=True) for t,g in A if t.get('admin_level')=='4' and t['name']=='București'][0]
SEC=[(t['name'],wkb.loads(g,hex=True).intersection(BU)) for t,g in A if t.get('admin_level')=='9']
UAT=[(t['name'],wkb.loads(g,hex=True).intersection(IL)) for t,g in A if t.get('admin_level')=='8' and IL.buffer(0.001).contains(wkb.loads(g,hex=True).representative_point())]
# ---- neighbourhood seeds
P=json.load(open(W+'raw/places.json'))['elements']
DROP={'Greenfield Residence Băneasa','Centrul Istoric','Lipscani','Cartierul Latin','Carol','Principatele Unite','Uranus','Cartierul Evreiesc','Mitropoliei','Popești','Leordeni'}
ALIAS={'Giuleşti Sârbi':'Giulești Sârbi','Grozăveşti':'Grozăvești','Tei Toboc':'Tei - Toboc','Titan - Balta Albă':'Balta Albă - Titan','Dudeşti':'Dudești'}
seeds={}
for e in P:
    t=e['tags']
    if t.get('place')!='suburb': continue
    n=ALIAS.get(t.get('name',''),t.get('name',''))
    if not n or n in DROP: continue
    la=e.get('lat') or e['center']['lat'];lo=e.get('lon') or e['center']['lon']
    pri=0 if e['type']=='node' else 1  # prefer the labelled node, then the polygon centre
    if n not in seeds or pri<seeds[n][2]: seeds[n]=(la,lo,pri)
seeds={n:v for n,v in seeds.items() if BU.contains(Point(v[1],v[0]))}
print('seeds',len(seeds))
rec=[]
for sn,sg in SEC:
    sd=[(n,Point(v[1],v[0])) for n,v in seeds.items() if sg.contains(Point(v[1],v[0]))]
    vd=voronoi_diagram(MultiPoint([p for _,p in sd]),envelope=sg.envelope.buffer(0.05))
    for cell in vd.geoms:
        g=cell.intersection(sg)
        if g.is_empty: continue
        n=[n for n,p in sd if cell.contains(p)][0]
        rec.append(dict(n=n,dz=sn,kind='b',geometry=g))
for n,g in UAT: rec.append(dict(n=n,dz='Ilfov',kind='i',geometry=g))
U=gpd.GeoDataFrame(rec,crs=4326)
# ---- buildings -> residents
import duckdb
B=duckdb.connect().execute("select lo,la,ar,num_floors,height,subtype,class from '/tmp/bu/raw/ov_bld.parquet'").df()
NONRES={'industrial','commercial','education','religious','agricultural','outbuilding','civic','service','medical','entertainment','transportation','military'}
NONC={'industrial','commercial','retail','warehouse','office','school','roof','greenhouse','church','garage','garages','shed','hangar','kindergarten','university','hospital','hotel','public','service','train_station','chapel','cathedral','construction','barn','farm_auxiliary','stable','sports_hall','supermarket'}
B=B[~B.subtype.isin(NONRES)&~B['class'].isin(NONC)&(B.ar>=30)].copy()
lv=B.num_floors.astype(float)
lv=lv.where(lv>0,B.height.astype(float)/3)
low=B['class'].isin(['house','detached','semidetached_house','terrace','bungalow'])
guess=np.where(B['class'].isin(['apartments','residential','dormitory']),8,np.where(low,1.5,np.where(B.ar<150,1.5,np.where(B.ar<600,3,7))))
B['lv']=np.where(lv>0,lv,guess).clip(1,30)
B['w']=B.ar*B.lv
from pyproj import Transformer
T3=Transformer.from_crs(4326,3035,always_xy=True)
x,y=T3.transform(B.lo.values,B.la.values);B['E']=(np.floor(x/1000)*1000).astype(int);B['N']=(np.floor(y/1000)*1000).astype(int)
G=pd.read_pickle(W+'raw/grid21_bu.pkl')[['E','N','T','Y_LT15','Y_GE65','CHG_IN','CHG_OUT']]
G11=pd.read_pickle(W+'raw/grid11_bu.pkl').rename(columns={'TOT_P':'T11'})
G=G.merge(G11,on=['E','N'],how='outer').fillna(0)
G=G[(G['T']>0)|(G.T11>0)]
B=B.merge(G[['E','N']],on=['E','N'],how='inner')
ws=B.groupby(['E','N']).w.transform('sum')
GI=G.set_index(['E','N'])
key=list(zip(B.E,B.N))
for c,o in (('T','r21'),('T11','r11'),('Y_LT15','y'),('Y_GE65','o'),('CHG_IN','mi'),('CHG_OUT','mo')): B[o]=B.w*GI.loc[key,c].values/ws
cov=set(zip(B.E,B.N));TI=Transformer.from_crs(3035,4326,always_xy=True)
extra=[]
for (e,n),r in GI.iterrows():
    if (e,n) in cov: continue
    lo,la=TI.transform(e+500,n+500)
    extra.append(dict(lo=lo,la=la,r21=r['T'],r11=r.T11,y=r.Y_LT15,o=r.Y_GE65,mi=r.CHG_IN,mo=r.CHG_OUT))
pts=pd.concat([B[['lo','la','r21','r11','y','o','mi','mo']],pd.DataFrame(extra)],ignore_index=True)
gp=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.lo,pts.la),crs=4326)
gp=gpd.sjoin(gp,U[['geometry']].reset_index().rename(columns={'index':'uid'}),predicate='within',how='inner').drop(columns='index_right')
print('grid residents inside area 2021',round(gp.r21.sum()),'2011',round(gp.r11.sum()),'cells without buildings',len(extra))
# ---- scale to census totals (sector / commune), INS
C=json.load(open(W+'raw/census_units.json'))
gp['dz']=gp.uid.map(U.dz);gp['un']=gp.uid.map(U.n)
gp['tot']=np.where(gp.dz=='Ilfov',gp.un,gp.dz)
for col,yr in (('r21','2021'),('r11','2011')):
    s=gp.groupby('tot')[col].transform('sum');gp[col+'s']=gp[col]*gp.tot.map(lambda k:C[k][yr])/s
f25={'Ilfov':C['_Ilfov']['2025']/C['_Ilfov']['2021'],'B':C['_București']['2025']/C['_București']['2021']}
gp['r25']=gp.r21s*np.where(gp.dz=='Ilfov',f25['Ilfov'],f25['B'])
gp['k']=gp.r21s/gp.r21.where(gp.r21>0,1)
for c in ('y','o','mi','mo'): gp[c+'s']=gp[c]*gp.k
gp.to_pickle(W+'pts.pkl')
agg=gp.groupby('uid')[['r21s','r11s','r25','ys','os','mis','mos']].sum()
U=U.join(agg).fillna(0)
print('pop 2025',round(U.r25.sum()),'2021',round(U.r21s.sum()),'2011',round(U.r11s.sum()))
print(U[U.kind=='b'].sort_values('r21s')[['n','dz','r21s']].head(15).to_string())
U.to_pickle(W+'units_raw.pkl')
