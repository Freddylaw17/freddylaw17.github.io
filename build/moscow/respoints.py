# residents placed on OSM buildings (footprint x levels), scaled to each district's 1 Jan 2025 population, pooled to 50 m squares
import json,numpy as np,pandas as pd,geopandas as gpd,math
W='/tmp/mo/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.5,np.where(B.b=='yes',3,9)))
B=B[~((B.b=='yes')&(B.ar>3000))&~((B.b=='yes')&(B.lv<=1)&(B.ar<80))]   # large untagged halls and small sheds/garages are mostly not homes
B['w']=B.ar*np.minimum(B.lv,40)*np.where(B.b.isin(['apartments','residential','dormitory']),1.0,np.where(B.b.isin(low),0.8,0.5))
g=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(g,U[['id','geometry']],predicate='within',how='inner')
pop=U.set_index('id').p25
j['pop']=j.w*j.id.map(pop)/j.groupby('id').w.transform('sum')
KX=math.cos(math.radians(55.75));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['id','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('pop','sum')).reset_index()
miss=set(U.id[U.p25>0])-set(c.id)
for i in miss:
    p=U.geometry[i].representative_point();c.loc[len(c)]=[i,0,0,p.y,p.x,pop[i]]
print('squares',len(c),'pop',round(c.res.sum()),'areas without buildings',len(miss))
c.to_pickle(W+'cells.pkl')
