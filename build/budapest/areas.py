# Budapest: the 203 official neighbourhoods (városrészek, OSM admin_level 10) in 23 districts (kerületek, admin_level 9).
# Residents: Eurostat Census 2021 round 1 km grid (Hungary: census of 1 October 2022) and GEOSTAT 2011 grid, shared out
# over buildings (Overture Maps footprints x floors), then scaled to the Budapest total (Eurostat/KSH 1 January 2025).
import json,math,re,numpy as np,pandas as pd,geopandas as gpd
from shapely import wkb
from shapely.geometry import Point
W='/tmp/bp/'
A=json.load(open(W+'osm_admin.json'))
BP=[wkb.loads(g,hex=True) for t,g in A if t['admin_level']=='6'][0]
D=[(t['name'],wkb.loads(g,hex=True)) for t,g in A if t['admin_level']=='9']
rec=[]
for t,g in A:
    if t['admin_level']!='10': continue
    g=wkb.loads(g,hex=True).intersection(BP);p=g.representative_point()
    dz=max(D,key=lambda d:d[1].intersection(g).area)[0]
    rec.append(dict(n=t['name'],dz=dz,wd=t.get('wikidata',''),geometry=g))
U=gpd.GeoDataFrame(rec,crs=4326)
import duckdb
B=duckdb.connect().execute(f"select lo,la,ar,num_floors,height,subtype,class from '{W}raw/ov_bld.parquet'").df()
NONRES={'industrial','commercial','education','religious','agricultural','outbuilding','civic','service','medical','entertainment','transportation','military'}
NONC={'industrial','commercial','retail','warehouse','office','school','roof','greenhouse','church','garage','garages','shed','hangar','kindergarten','university','hospital','hotel','public','service','train_station','chapel','cathedral','construction','barn','farm_auxiliary','stable','sports_hall','supermarket'}
B=B[~B.subtype.isin(NONRES)&~B['class'].isin(NONC)&(B.ar>=30)].copy()
lv=B.num_floors.astype(float);lv=lv.where(lv>0,B.height.astype(float)/3)
low=B['class'].isin(['house','detached','semidetached_house','terrace','bungalow'])
guess=np.where(B['class'].isin(['apartments','residential','dormitory']),5,np.where(low,1.5,np.where(B.ar<150,1.5,np.where(B.ar<600,3,5))))
B['lv']=np.where(lv>0,lv,guess).clip(1,30);B['w']=B.ar*B.lv
from pyproj import Transformer
T3=Transformer.from_crs(4326,3035,always_xy=True)
x,y=T3.transform(B.lo.values,B.la.values);B['E']=(np.floor(x/1000)*1000).astype(int);B['N']=(np.floor(y/1000)*1000).astype(int)
G=pd.read_pickle(W+'raw/grid21_bp.pkl')[['E','N','T','Y_LT15','Y_GE65','CHG_IN','CHG_OUT']].fillna(0)
G11=pd.read_pickle(W+'raw/grid11_bp.pkl').rename(columns={'TOT_P':'T11'})
G=G.merge(G11,on=['E','N'],how='outer').fillna(0);G=G[(G['T']>0)|(G.T11>0)]
B=B.merge(G[['E','N']],on=['E','N'],how='inner')
ws=B.groupby(['E','N']).w.transform('sum');GI=G.set_index(['E','N']);key=list(zip(B.E,B.N))
for c,o in (('T','r21'),('T11','r11'),('Y_LT15','y'),('Y_GE65','o'),('CHG_IN','mi'),('CHG_OUT','mo')): B[o]=B.w*GI.loc[key,c].values/ws
cov=set(zip(B.E,B.N));TI=Transformer.from_crs(3035,4326,always_xy=True);extra=[]
for (e,n),r in GI.iterrows():
    if (e,n) in cov: continue
    lo,la=TI.transform(e+500,n+500);extra.append(dict(lo=lo,la=la,r21=r['T'],r11=r.T11,y=r.Y_LT15,o=r.Y_GE65,mi=r.CHG_IN,mo=r.CHG_OUT))
pts=pd.concat([B[['lo','la','r21','r11','y','o','mi','mo']],pd.DataFrame(extra)],ignore_index=True)
gp=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.lo,pts.la),crs=4326)
gp=gpd.sjoin(gp,U[['geometry']].reset_index().rename(columns={'index':'uid'}),predicate='within',how='inner').drop(columns='index_right')
print('grid residents inside Budapest 2021-round',round(gp.r21.sum()),'2011',round(gp.r11.sum()),'cells without buildings',len(extra))
# district totals (KSH): census 1 October 2022 and 1 January 2026 estimate, as recorded on Wikidata (sum 1,685,342 = KSH census total);
# 2011: census city total 1,729,040 (KSH), shared out by the 2011 grid
P=json.load(open(W+'raw/wd_district_pop.json'))
T11=1729040
gp['dz']=gp.uid.map(U.dz)
s22=gp.groupby('dz').r21.transform('sum')
gp['r21s']=gp.r21*gp.dz.map(lambda d:P[d]['2022-10-01'][0])/s22
gp['r11s']=gp.r11*T11/gp.r11.sum()
gp['r25']=gp.r21s*gp.dz.map(lambda d:P[d]['2026-01-01'][0]/P[d]['2022-10-01'][0])
gp['k']=gp.r21s/gp.r21.where(gp.r21>0,1)
for c in ('y','o','mi','mo'): gp[c+'s']=gp[c]*gp.k
gp.to_pickle(W+'pts.pkl')
agg=gp.groupby('uid')[['r21s','r11s','r25','ys','os','mis','mos']].sum()
U=U.join(agg).fillna(0)
print('pop 2025',round(U.r25.sum()))
print(U.groupby('dz').r25.sum().round().sort_values().to_string())
print(U.sort_values('r25')[['n','dz','r25']].tail(8).to_string());print((U.r25>=1000).sum(),'areas >=1000')
U.to_pickle(W+'units0.pkl')
KX=math.cos(math.radians(47.5));gp['gx']=(gp.lo*111320*KX//50).astype(int);gp['gy']=(gp.la*111200//50).astype(int)
c=gp.groupby(['uid','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('r25','sum')).reset_index().rename(columns={'uid':'id'})
c=c[c.res>0];c.to_pickle(W+'cells.pkl');print('squares',len(c),round(c.res.sum()))
