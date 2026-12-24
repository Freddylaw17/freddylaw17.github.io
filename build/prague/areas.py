# Prague: 57 city districts (městské části, RÚIAN) grouped in 22 administrative districts (správní obvody, OSM), split by the 112 cadastral
# areas (katastrální území, RÚIAN) into neighbourhood areas. Residents: Eurostat/ČSÚ census 2021 1 km grid and GEOSTAT 2011 grid, shared out
# over OSM residential buildings (floor-area weight) in each cell, summed by area, scaled to ČSÚ district totals (census 2021, 31 Dec 2011, 31 Dec 2024).
import json,math,csv,numpy as np,pandas as pd,geopandas as gpd
from shapely import wkb
from shapely.geometry import shape,box
W='/tmp/pr/';R=W+'raw/'
V=json.load(open(R+'vfr_units.json'))
MC=gpd.GeoDataFrame([dict(mk=m['kod'],mc=m['n'],geometry=shape(m['geom'])) for m in V['Momc']],crs=4326)
KU=gpd.GeoDataFrame([dict(kk=m['kod'],ku=m['n'],geometry=shape(m['geom'])) for m in V['KatastralniUzemi']],crs=4326)
A=json.load(open(W+'osm_admin.json'))
SO=gpd.GeoDataFrame([dict(so=t['name'].replace('SO ',''),geometry=wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='6' and t.get('name','').startswith('SO Praha')],crs=4326)
print('MC',len(MC),'KU',len(KU),'SO',len(SO))
rp=MC.copy();rp['geometry']=MC.representative_point()
MC['so']=gpd.sjoin(rp,SO,predicate='within',how='left').so.values
# SO Praha 11 is missing from the OSM extract: Praha 11, Křeslice, Šeberov and Újezd form it
MC['so']=MC.so.fillna('Praha 11')
SO=MC.dissolve('so').reset_index()[['so','geometry']]
print(MC.so.isna().sum(),'MC without SO')
CITY=MC.union_all()
P=gpd.overlay(MC.to_crs(5514),KU.to_crs(5514),how='intersection',keep_geom_type=True)
P=P[P.area>2000].reset_index(drop=True)
# merge slivers (<0.25 km2) into the neighbouring piece of the same city district with the longest shared border
while True:
    sm=P[P.area<250000]
    if not len(sm): break
    i=sm.area.idxmin();g=P.geometry[i]
    nb=P[(P.index!=i)&(P.mk==P.mk[i])&P.touches(g)|((P.index!=i)&(P.mk==P.mk[i])&P.intersects(g.buffer(1)))]
    if not len(nb):
        nb=P[(P.index!=i)&P.intersects(g.buffer(1))]
    j=max(nb.index,key=lambda j:P.geometry[j].intersection(g.buffer(1)).area)
    P.loc[j,'geometry']=P.geometry[j].union(g);P=P.drop(index=i).reset_index(drop=True)
cnt=P.groupby('kk').size()
P['n']=[r.ku if cnt[r.kk]==1 else '%s (%s)'%(r.ku,r.mc) for r in P.itertuples()]
U=P.to_crs(4326);U['dz']=U.so
print('areas',len(U),'km2',round(P.area.sum()/1e6,1))
# grids
from pyproj import Transformer
G21=pd.read_pickle(R+'g21.pkl');G11=pd.read_pickle(R+'g11.pkl')
G=G21[['N','E','T','Y_LT15','Y_GE65','EU_OTH','OTH']].merge(G11[['N','E','TOT_P']],on=['N','E'],how='outer').fillna(0)
G=gpd.GeoDataFrame(G,geometry=[box(e,n,e+1000,n+1000) for e,n in zip(G.E,G.N)],crs=3035).to_crs(4326);G['gid']=range(len(G))
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.5,np.where(B.b=='yes',2,5)))
B=B[~((B.b=='yes')&(B.ar>3000))&~((B.b=='yes')&(B.lv<=1)&(B.ar<60))]
B['w']=B.ar*np.minimum(B.lv,40)*np.where(B.b.isin(['apartments','residential','dormitory']),1.0,np.where(B.b.isin(low),0.9,0.4))
gb=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
gb=gpd.sjoin(gb,G[['gid','geometry']],predicate='within',how='inner').drop(columns='index_right')
gb=gpd.sjoin(gb,U[['geometry']].reset_index().rename(columns={'index':'uid'}),predicate='within',how='inner').drop(columns='index_right')
GI=G.set_index('gid');ws=gb.groupby('gid').w.transform('sum')
for c,o in (('T','r21'),('TOT_P','r11'),('Y_LT15','y21'),('Y_GE65','o21'),('EU_OTH','e21'),('OTH','f21')): gb[o]=gb.w*gb.gid.map(GI[c])/ws
cov=set(gb.gid);extra=[]
for gid,r in GI.iterrows():
    if gid in cov or (r['T']+r.TOT_P)<=0: continue
    gg=r.geometry.intersection(CITY)
    if gg.is_empty: continue
    p=gg.representative_point();hit=U[U.contains(p)]
    if not len(hit): continue
    f=gg.area/r.geometry.area
    extra.append(dict(la=p.y,lo=p.x,gid=gid,uid=hit.index[0],r21=r['T']*f,r11=r.TOT_P*f,y21=r.Y_LT15*f,o21=r.Y_GE65*f,e21=r.EU_OTH*f,f21=r.OTH*f))
pts=pd.concat([gb[['la','lo','gid','uid','r21','r11','y21','o21','e21','f21']],pd.DataFrame(extra)],ignore_index=True)
print('grid residents in city 2021',round(pts.r21.sum()),'2011',round(pts.r11.sum()),'cells w/o buildings',len(extra))
# ČSÚ district totals
K=set(MC.mk)
def oby(lbl,yr):
    return {r[7]:float(r[8]) for r in csv.reader(open(R+'csu_OBY02A.csv',encoding='utf-8',errors='replace')) if len(r)==9 and r[7] in K and r[2]=='Celkem' and r[0].startswith(lbl) and r[4]==yr}
D11=oby('Počet obyvatel k 31. 12.','2011');D21=oby('Počet obyvatel k 31. 12.','2021');D24=oby('Počet obyvatel k 31. 12.','2024')
SL=[r for r in csv.reader(open(R+'csu_SLDOBO22A.csv',encoding='utf-8',errors='replace')) if len(r)>20 and r[19] in K and r[6]=='Celkem']
C21={r[19]:float(r[20]) for r in SL if r[3]=='0'}
CHR={'9','41','20','43','10','6','42','5'}
rel={}
for k in K:
    tot=C21[k];nu=sum(float(r[20]) for r in SL if r[19]==k and r[3]=='99');ch=sum(float(r[20]) for r in SL if r[19]==k and r[5] in CHR)
    rel[k]=dict(tot=tot,nu=nu,ch=ch,nonchr=100*(1-ch/(tot-nu)),chr=100*ch/(tot-nu),nr=100*sum(float(r[20]) for r in SL if r[19]==k and r[3]=='1')/(tot-nu))
print('city check: 2011',sum(D11.values()),'census21',sum(C21.values()),'2024',sum(D24.values()))
json.dump(dict(D11=D11,D21=D21,D24=D24,C21=C21,rel=rel,mcname=dict(zip(MC.mk,MC.mc)),mcso=dict(zip(MC.mk,MC.so))),open(R+'csu_districts.json','w'),ensure_ascii=False)
pts['mk']=pts.uid.map(U.mk)
for col,T in (('r21',C21),('r11',D11)):
    s=pts.groupby('mk')[col].transform('sum');pts[col]=pts[col]*pts.mk.map(T)/s
pts['r24']=pts.r21*pts.mk.map(lambda d:D24[d]/C21[d])
agg=pts.groupby('uid')[['r21','r11','r24','y21','o21','e21','f21']].sum()
for c in ('p21','p11','p24','y','o','fb'): U[c]=0.0
U.loc[agg.index,'p21']=agg.r21;U.loc[agg.index,'p11']=agg.r11;U.loc[agg.index,'p24']=agg.r24
rawT=pts.groupby('uid').apply(lambda d:(d.y21+0).sum())
# shares from the unscaled grid values placed on buildings
gr=gb.groupby('uid')[['r21','y21','o21','e21','f21']].sum().add(pd.DataFrame(extra).groupby('uid')[['r21','y21','o21','e21','f21']].sum() if extra else 0,fill_value=0)
U.loc[gr.index,'y']=100*gr.y21/gr.r21.where(gr.r21>0);U.loc[gr.index,'o']=100*gr.o21/gr.r21.where(gr.r21>0);U.loc[gr.index,'fb']=100*(gr.e21+gr.f21)/gr.r21.where(gr.r21>0)
print('pop 2024',round(U.p24.sum()),'2021',round(U.p21.sum()),'2011',round(U.p11.sum()))
U.to_pickle(W+'units0.pkl');MC.to_pickle(W+'mc.pkl');SO.to_pickle(W+'districts.pkl')
KX=math.cos(math.radians(50.08));pts['gx']=(pts.lo*111320*KX//50).astype(int);pts['gy']=(pts.la*111200//50).astype(int)
c=pts.groupby(['uid','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('r24','sum')).reset_index().rename(columns={'uid':'id'})
c.to_pickle(W+'cells.pkl');print('squares',len(c))
print(U[['n','dz','p11','p21','p24','y','o','fb']].sort_values('p24').head(8).to_string())
print(U[['n','dz','p24']].sort_values('p24').tail(5).to_string())
