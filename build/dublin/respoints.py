# Residents placed on OSM residential buildings (footprint x levels), scaled to each Census 2022 small area's population, pooled to 50 m squares.
import json,csv,numpy as np,pandas as pd,geopandas as gpd,math
W='/tmp/dub/';R='/tmp/dub/raw/'
SA=gpd.read_file(R+'sa.geojson')
P={x['GEOGID']:float(x['T1_1AGETT']) for x in csv.DictReader(open(R+'SAPS_2022_Small_Area_UR_171024.csv',encoding='latin-1'))}
SA['pop']=SA.SA_PUB2022.map(P)
print('SA pop',SA['pop'].sum(),'missing',SA['pop'].isna().sum())
SA['pop']=SA['pop'].fillna(0)
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),2,np.where(B.b=='yes',2,4)))
B=B[~((B.b=='yes')&(B.ar>3000))]
B['w']=B.ar*B.lv
g=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(g,SA[['SA_PUB2022','ED_GUID','pop','geometry']],predicate='within',how='inner')
j['p']=j.w*j['pop']/j.groupby('SA_PUB2022').w.transform('sum')
KX=math.cos(math.radians(53.35));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['ED_GUID','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('p','sum')).reset_index()
have=set(j.SA_PUB2022);rows=[]
for _,s in SA[~SA.SA_PUB2022.isin(have)&(SA['pop']>0)].iterrows():
    pt=s.geometry.representative_point();rows.append([s.ED_GUID,0,0,pt.y,pt.x,s['pop']])
if rows: c=pd.concat([c,pd.DataFrame(rows,columns=c.columns)],ignore_index=True)
print('squares',len(c),'pop',round(c.res.sum()),'SAs with no building',len(rows))
c.to_pickle(W+'work/cells.pkl')
