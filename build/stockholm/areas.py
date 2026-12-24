# Warsaw: 18 districts (OSM admin_level 9) and 144 MSI areas (Miejski System Informacji, admin_level 10), clipped to the city.
# Residents: GUS census 2021 residents and census 2011 population in the 1 km grid, shared out over OSM residential buildings
# (floor-area weight) inside each grid cell, summed by MSI area; scaled to GUS BDL district totals (31 Dec 2021 / 31 Dec 2025).
import json,math,numpy as np,pandas as pd,geopandas as gpd
from shapely import wkb
from shapely.geometry import box
W='/tmp/wa/'
A=json.load(open(W+'osm_admin.json'))
CITY=[wkb.loads(g,hex=True) for t,g in A if t.get('admin_level')=='6' and t.get('name')=='Warszawa'][0]
d9=[(t,wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='9']
d9=[(t,g) for t,g in d9 if CITY.buffer(0.001).contains(g.representative_point()) and CITY.intersection(g).area/g.area>0.9]
D=gpd.GeoDataFrame([dict(dz=t['name'],geometry=g.intersection(CITY)) for t,g in d9],crs=4326)
m10=[(t,wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='10']
rec=[]
for t,g in m10:
    rp=g.representative_point()
    hit=D[D.contains(rp)]
    if not len(hit): continue
    dz=hit.dz.iloc[0];gg=g.intersection(D.geometry[hit.index[0]])
    if gg.area<1e-7: continue
    rec.append(dict(n=t['name'],dz=dz,wd=t.get('wikidata',''),geometry=gg))
U=gpd.GeoDataFrame(rec,crs=4326)
# make areas non-overlapping: earlier areas win
P=U.to_crs(2180);keep=[]
acc=None
for i,g in enumerate(P.geometry):
    g2=g if acc is None else g.difference(acc)
    keep.append(g2);acc=g if acc is None else acc.union(g)
P['geometry']=keep;P=P[P.area>10000].reset_index(drop=True);U=P.to_crs(4326)
print('MSI areas',len(U),'districts',len(D),'area km2',round(P.area.sum()/1e6,1),'city',round(gpd.GeoSeries([CITY],crs=4326).to_crs(2180).area[0]/1e6,1))
print(U.groupby('dz').size().to_dict())
# grids
bb=gpd.GeoSeries([CITY],crs=4326).to_crs(2180).total_bounds
G21=gpd.read_file(W+'raw/grid/GRID_NSP2021_RES.shp',bbox=tuple(bb))
crs=G21.crs
G11=gpd.read_file(W+'raw/grid11/PD_STAT_GRID_CELL_2011.shp',bbox=tuple(bb));G11=G11.set_crs(crs,allow_override=True)
G=G21[['CODE','RES','RES_0_14','RES_65_','geometry']].merge(G11[['CODE','TOT']],on='CODE',how='outer')
for c in ('RES','RES_0_14','RES_65_','TOT'): G[c]=G[c].fillna(0)
G=gpd.GeoDataFrame(G,geometry='geometry',crs=crs).to_crs(4326)
G['gid']=range(len(G))
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.5,np.where(B.b=='yes',2,5)))
B=B[~((B.b=='yes')&(B.ar>3000))&~((B.b=='yes')&(B.lv<=1)&(B.ar<60))]
B['w']=B.ar*np.minimum(B.lv,40)*np.where(B.b.isin(['apartments','residential','dormitory']),1.0,np.where(B.b.isin(low),0.9,0.4))
gb=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
gb=gpd.sjoin(gb,G[['gid','geometry']],predicate='within',how='inner').drop(columns='index_right')
gb=gpd.sjoin(gb,U[['geometry']].reset_index().rename(columns={'index':'uid'}),predicate='within',how='inner').drop(columns='index_right')
GI=G.set_index('gid')
ws=gb.groupby('gid').w.transform('sum')
for c,o in (('RES','r21'),('TOT','r11'),('RES_0_14','y21'),('RES_65_','o21')): gb[o]=gb.w*gb.gid.map(GI[c])/ws
# grid cells with residents but no mapped building: put them at the cell centre (clipped to the city)
cov=set(gb.gid)
extra=[]
for gid,r in GI.iterrows():
    if gid in cov or (r.RES+r.TOT)<=0: continue
    gg=r.geometry.intersection(CITY)
    if gg.is_empty: continue
    p=gg.representative_point();hit=U[U.contains(p)]
    if not len(hit): continue
    extra.append(dict(la=p.y,lo=p.x,gid=gid,uid=hit.index[0],r21=r.RES,r11=r.TOT,y21=r.RES_0_14,o21=r.RES_65_))
pts=pd.concat([gb[['la','lo','gid','uid','r21','r11','y21','o21']],pd.DataFrame(extra)],ignore_index=True)
print('grid residents inside city 2021',round(pts.r21.sum()),'2011',round(pts.r11.sum()),'cells w/o buildings',len(extra))
# scale to BDL district totals
BD=json.load(open(W+'raw/bdl_districts.json'))
pts['dz']=pts.uid.map(U.dz)
for col,y in (('r21','2021'),('r11','2011')):
    s=pts.groupby('dz')[col].transform('sum');pts[col]=pts[col]*pts.dz.map(lambda d:BD[d][y])/s
pts['r25']=pts.r21*pts.dz.map(lambda d:BD[d]['2025']/BD[d]['2021'])
agg=pts.groupby('uid')[['r21','r11','y21','o21','r25']].sum()
for c in ('p21','p11','p25','y','o'): U[c]=0.0
U.loc[agg.index,'p21']=agg.r21;U.loc[agg.index,'p11']=agg.r11;U.loc[agg.index,'p25']=agg.r25
U.loc[agg.index,'y']=100*agg.y21/agg.r21.where(agg.r21>0);U.loc[agg.index,'o']=100*agg.o21/agg.r21.where(agg.r21>0)
# raw grid shares (age) are from unscaled 2021 grid: recompute share with unscaled grid values
pts_raw_y=pts.groupby('uid').y21.sum();pts_raw_r=gb.groupby('uid').w.sum()
print('pop 2025',round(U.p25.sum()),'2021',round(U.p21.sum()),'2011',round(U.p11.sum()))
U.to_pickle(W+'units0.pkl');D.to_pickle(W+'districts.pkl')
KX=math.cos(math.radians(52.23));pts['gx']=(pts.lo*111320*KX//50).astype(int);pts['gy']=(pts.la*111200//50).astype(int)
c=pts.groupby(['uid','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('r25','sum')).reset_index().rename(columns={'uid':'id'})
c.to_pickle(W+'cells.pkl');print('squares',len(c))
print(U[['n','dz','p11','p21','p25','y','o']].sort_values('p25').head(12).to_string())
