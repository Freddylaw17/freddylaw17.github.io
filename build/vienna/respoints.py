# residents placed on OSM buildings (footprint x levels), scaled to each Zählbezirk's 2026 population, pooled to 50 m squares
import json,numpy as np,pandas as pd,geopandas as gpd,math
W='/tmp/vi/'
U=gpd.read_file(W+'units.gpkg');A=pd.read_pickle(W+'area_stats.pkl')
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
B=B[(B.la>48.11)&(B.la<48.33)&(B.lo>16.18)&(B.lo<16.58)]
low={'house','detached','semidetached_house','terrace'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),2,np.where(B.b=='yes',3,4)))
B=B[~((B.b=='yes')&(B.ar>4000))]   # very large untagged halls are mostly not homes
B['w']=B.ar*B.lv
g=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(g,U[['id','geometry']],predicate='within',how='inner')
j['pop']=j.w*j.id.map(A['pop'])/j.groupby('id').w.transform('sum')
KX=math.cos(math.radians(48.2));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['id','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),Einwohner=('pop','sum')).reset_index()
miss=set(A.index[A['pop']>0])-set(c.id)
for i in miss:
    p=U[U.id==i].geometry.iloc[0].representative_point();c.loc[len(c)]=[i,0,0,p.y,p.x,A.loc[i,'pop']]
print('squares',len(c),'pop',round(c.Einwohner.sum()),'areas without buildings',len(miss))
c.to_pickle(W+'cells.pkl')
