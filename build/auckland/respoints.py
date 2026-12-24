# Residents placed on OSM residential buildings (footprint x levels), scaled to each 2023 SA1's census usually resident
# population (from the NZDep2023 SA1 file), pooled to 50 m squares; SA1s with no mapped building go to their middle.
import json,numpy as np,pandas as pd,geopandas as gpd,math
W='/tmp/akl/';R='/tmp/akl/raw/'
SA=gpd.read_file(R+'sa1.geojson')
D={r['SA12023_code']:r for r in json.load(open(R+'nzdep_sa1.json'))}
SA=SA[SA.SA12023_V1_00.isin(D)].copy()
SA['pop']=SA.SA12023_V1_00.map(lambda c:float(D[c]['URPopnSA1_2023'] or 0)).clip(lower=0)
SA['sa2']=SA.SA12023_V1_00.map(lambda c:D[c]['SA22023_code'])
print('SA1',len(SA),'pop',SA['pop'].sum())
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.5,np.where(B.b=='yes',1.5,4)))
B=B[~((B.b=='yes')&(B.ar>2500))]
B['w']=B.ar*B.lv
g=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(g,SA[['SA12023_V1_00','sa2','pop','geometry']],predicate='within',how='inner')
j['p']=j.w*j['pop']/j.groupby('SA12023_V1_00').w.transform('sum')
KX=math.cos(math.radians(36.85));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['sa2','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('p','sum')).reset_index()
have=set(j.SA12023_V1_00);rows=[]
for _,s in SA[~SA.SA12023_V1_00.isin(have)&(SA['pop']>0)].iterrows():
    pt=s.geometry.representative_point();rows.append([s.sa2,0,0,pt.y,pt.x,s['pop']])
if rows: c=pd.concat([c,pd.DataFrame(rows,columns=c.columns)],ignore_index=True)
print('squares',len(c),'pop',round(c.res.sum()),'SA1s with no building',len(rows),'their residents',round(sum(r[5] for r in rows)))
c.to_pickle(W+'work/cells.pkl')
