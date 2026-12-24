# residents: Eurostat Census 2021 1 km grid (ELSTAT) and GEOSTAT 2011 grid shared out over Overture building floor area,
# summed by area and scaled to ELSTAT 2021 census totals by municipal unit (Athens and Piraeus communities share their city total)
import json,math,re,numpy as np,pandas as pd,geopandas as gpd,duckdb,openpyxl
from pyproj import Transformer
W='/tmp/at/'
U=gpd.GeoDataFrame(pd.read_pickle(W+'units0.pkl'),crs=4326).reset_index(drop=True);U['id']=U.index
B=duckdb.connect().execute("select lo,la,ar,num_floors,height,subtype,class from '/tmp/at/raw/ov_bld.parquet'").df()
NONRES={'industrial','commercial','education','religious','agricultural','outbuilding','civic','service','medical','entertainment','transportation','military'}
NONC={'industrial','commercial','retail','warehouse','office','school','roof','greenhouse','church','garage','garages','shed','hangar','kindergarten','university','hospital','hotel','public','service','train_station','chapel','cathedral','construction','barn','farm_auxiliary','stable','sports_hall','supermarket'}
B=B[~B.subtype.isin(NONRES)&~B['class'].isin(NONC)&(B.ar>=25)].copy()
lv=B.num_floors.astype(float);lv=lv.where(lv>0,B.height.astype(float)/3)
low=B['class'].isin(['house','detached','semidetached_house','terrace','bungalow'])
guess=np.where(B['class'].isin(['apartments','residential','dormitory']),5,np.where(low,1.5,np.where(B.ar<150,2,np.where(B.ar<600,4,5))))
B['lv']=np.where(lv>0,lv,guess).clip(1,20);B['w']=B.ar*B.lv
T3=Transformer.from_crs(4326,3035,always_xy=True)
x,y=T3.transform(B.lo.values,B.la.values);B['E']=(np.floor(x/1000)*1000).astype(int);B['N']=(np.floor(y/1000)*1000).astype(int)
G=pd.read_pickle(W+'raw/grid21.pkl')[['E','N','T','Y_LT15','Y_1564','Y_GE65','EMP','EU_OTH','OTH','CHG_IN']]
G11=pd.read_pickle(W+'raw/grid11.pkl').rename(columns={'TOT_P':'T11'})
G=G.merge(G11,on=['E','N'],how='outer').fillna(0);G=G[(G['T']>0)|(G.T11>0)]
B=B.merge(G[['E','N']],on=['E','N'],how='inner')
ws=B.groupby(['E','N']).w.transform('sum');GI=G.set_index(['E','N']);key=list(zip(B.E,B.N))
COLS=(('T','r21'),('T11','r11'),('Y_LT15','y'),('Y_1564','a'),('Y_GE65','o'),('EMP','emp'),('EU_OTH','fe'),('OTH','fo'),('CHG_IN','mi'))
for c,o in COLS: B[o]=B.w*GI.loc[key,c].values/ws
cov=set(zip(B.E,B.N));TI=Transformer.from_crs(3035,4326,always_xy=True);extra=[]
for (e,n),r in GI.iterrows():
    if (e,n) in cov: continue
    lo,la=TI.transform(e+500,n+500);d=dict(lo=lo,la=la)
    for c,o in COLS: d[o]=r[c]
    extra.append(d)
O=[o for _,o in COLS]
pts=pd.concat([B[['lo','la']+O],pd.DataFrame(extra)],ignore_index=True)
gp=gpd.GeoDataFrame(pts,geometry=gpd.points_from_xy(pts.lo,pts.la),crs=4326)
gp=gpd.sjoin(gp,U[['geometry','id']],predicate='within',how='inner').drop(columns='index_right').rename(columns={'id':'uid'})
print('grid residents inside 2021',round(gp.r21.sum()),'2011',round(gp.r11.sum()),'extra cells',len(extra))
# ELSTAT census by municipal unit (DE)
def rows(f): return list(openpyxl.load_workbook(W+'raw/el/'+f,read_only=True).worksheets[0].iter_rows(values_only=True))
C={}
for r in rows('d568502.xlsx'):
    if r[0]==6: C[str(r[1])]=dict(pop=r[3],nongr=r[5])
for r in rows('d568504.xlsx'):
    if r[0]==6 and str(r[1]) in C: C[str(r[1])].update(deg=r[4],low=(r[8] or 0)+(r[9] or 0),cls=r[3]-(r[10] or 0))
for r in rows('d568503.xlsx'):
    if r[0]==6 and str(r[1]) in C: C[str(r[1])].update(abroad=r[9])
for r in rows('d568507.xlsx'):
    if r[0]==6 and str(r[1]) in C: C[str(r[1])].update(kid=sum(r[4:7]),old=sum(r[17:20]))
def cs(codes,k): return sum(C[c][k] for c in codes.split('|'))
U['cpop']=[cs(d,'pop') for d in U.de]
# scale: group = DE code set (Athens communities share one)
gp['grp']=gp.uid.map(U.de)
s=gp.groupby('grp').r21.transform('sum');tot=gp.grp.map(lambda d:cs(d,'pop'))
gp['k']=tot/s
for o in O: gp[o+'s']=gp[o]*gp.k
gp['r11s']=gp.r11*gp.grp.map(gp.groupby('grp').r21.sum()/gp.groupby('grp').r11.sum().where(lambda v:v>0,1))*0+gp.r11  # raw 2011 grid (change uses raw ratio)
gp.to_pickle(W+'pts.pkl')
agg=gp.groupby('uid')[[o+'s' for o in O]+['r21','r11']].sum()
U=U.join(agg,on='id').fillna(0)
for k in ('nongr','deg','low','cls','abroad','kid','old'): U['c_'+k]=[cs(d,k) for d in U.de]
print('pop',round(U.r21s.sum()),'census sum of units',U.drop_duplicates('de').cpop.sum())
U.to_pickle(W+'units_raw.pkl')
print(U.sort_values('r21s')[['n','r21s','cpop']].head(8).to_string());print(U[U.kind=='c'][['n','r21s']].to_string())
