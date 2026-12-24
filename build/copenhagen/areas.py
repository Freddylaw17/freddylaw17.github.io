# Copenhagen: 128 parishes (sogne) of the 17 municipalities of Byen København + Københavns omegn.
# Boundaries: DAGI 2021 via CRAN package dagirlite; Islands Brygges (7080) split along Vejlands Allé into
# Islands Brygge (9345) and Ørestad (9352), as decided by the parish council (protocol 8 Feb 2024).
# Residents: Statistics Denmark KM1 (1 Oct 2026, 2026Q4) by parish, shared out over OSM residential buildings (floor-area weight).
import json,math,numpy as np,pandas as pd,geopandas as gpd
from shapely.geometry import LineString,Polygon
from shapely.ops import split,unary_union
W='/tmp/cp/';R=W+'raw/'
P={p['kode']:p for p in json.load(open(R+'parishes.json'))}
S=gpd.GeoDataFrame(pd.read_pickle(W+'sogne21.pkl'),crs=4326);S['kode']=S.kode.astype(str)
S=S[S.kode.isin(P)].copy()
g=S.loc[S.kode=='7080','geometry'].iloc[0]
line=[(12.40,55.6413),(12.5514,55.6414),(12.576,55.6410),(12.5915,55.6425),(12.62,55.6438),(12.80,55.6440)]
north=Polygon(line+[(12.80,55.75),(12.40,55.75)]);
gn=g.intersection(north);gs=g.difference(north)
S=S[S.kode!='7080']
S=pd.concat([S,gpd.GeoDataFrame([dict(kode='9345',geometry=gn),dict(kode='9352',geometry=gs)],crs=4326)],ignore_index=True)
S['navn']=S.kode.map(lambda k:P[k]['navn']);S['kom']=S.kode.map(lambda k:P[k]['kom'])
# KM1: residents 2026Q4 (members/non-members), 2016Q1, 2021Q1
K=pd.read_csv(R+'KM1.csv');K['kode']=K.SOGN.str[:4]
pv=K.pivot_table(index=['kode','TID'],columns='FKMED',values='INDHOLD',aggfunc='sum').fillna(0)
def v(k,t,c=None):
    try: r=pv.loc[(k,t)]
    except KeyError: return 0
    return float(r.sum() if c is None else r[c])
S['p26']=[v(k,'2026Q4') for k in S.kode];S['mem']=[v(k,'2026Q4','Member of National Church') for k in S.kode]
S['p16']=[v(k,'2016Q1') for k in S.kode];S['p21']=[v(k,'2021Q1') for k in S.kode]
# the two new parishes have no 2016/2021 figures: share the old 7080 total by their 2026 sizes
for t in ('p16','p21'):
    old=v('7080',{'p16':'2016Q1','p21':'2021Q1'}[t]);tot=S.loc[S.kode.isin(['9345','9352']),'p26'].sum()
    for k in ('9345','9352'): S.loc[S.kode==k,t]=old*S.loc[S.kode==k,'p26'].values[0]/tot
S=S.reset_index(drop=True)
print('parishes',len(S),'residents 2026',S.p26.sum(),'2016',S.p16.sum(),'members %',round(100*S.mem.sum()/S.p26.sum(),1))
# buildings -> residents
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.3,np.where(B.b=='yes',2,4)))
B=B[~((B.b=='yes')&(B.ar>3000))&~((B.b=='yes')&(B.ar<40))]
B['w']=B.ar*np.minimum(B.lv,30)*np.where(B.b.isin(['apartments','residential','dormitory']),1.0,np.where(B.b.isin(low),0.9,0.35))
gb=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
gb=gpd.sjoin(gb,S[['geometry']].reset_index().rename(columns={'index':'uid'}),predicate='within',how='inner')
gb['res']=gb.w*gb.uid.map(S.p26)/gb.groupby('uid').w.transform('sum')
miss=[i for i in S.index if i not in set(gb.uid) and S.p26[i]>0];print('parishes without buildings',miss)
KX=math.cos(math.radians(55.68));gb['gx']=(gb.lo*111320*KX//50).astype(int);gb['gy']=(gb.la*111200//50).astype(int)
c=gb.groupby(['uid','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index().rename(columns={'uid':'id'})
c.to_pickle(W+'cells.pkl');S.to_pickle(W+'units0.pkl')
print('squares',len(c),'residents placed',round(c.res.sum()))
print(S[S.kode.isin(['9345','9352'])][['kode','navn','p26','p16']])
print(S.groupby('kom').p26.sum().sort_values().to_string())
