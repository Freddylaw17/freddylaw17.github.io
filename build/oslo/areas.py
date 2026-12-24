# Oslo: 97 delbydeler (Oslo kommune, 2017 division) + Sentrum + Marka, built from Kartverket grunnkretser; 15 bydeler + Sentrum + Marka.
# Residents: SSB grunnkrets population (1 Jan 2016, 2026) placed on OSM residential buildings; totals by delbydel from Oslo kommune BEF002.
import json,math,numpy as np,pandas as pd,geopandas as gpd
W='/tmp/os/'
G=gpd.GeoDataFrame(pd.read_pickle(W+'gk.pkl'),crs=4326)
P=json.load(open(W+'raw/gk_pop.json'))
G['p26']=G.gk.map(lambda k:(P.get(k) or {}).get('2026') or 0);G['p16']=G.gk.map(lambda k:(P.get(k) or {}).get('2016') or 0)
print('grunnkrets pop matched 2026',G.p26.sum(),'of',sum((v['2026'] or 0) for v in P.values()))
BYD={1:'Gamle Oslo',2:'Grünerløkka',3:'Sagene',4:'St. Hanshaugen',5:'Frogner',6:'Ullern',7:'Vestre Aker',8:'Nordre Aker',9:'Bjerke',10:'Grorud',11:'Stovner',12:'Alna',13:'Østensjø',14:'Nordstrand',15:'Søndre Nordstrand',16:'Sentrum',17:'Marka'}
G['bnr']=G.dbd.map(lambda c:int(c[:-2]))
U=G.dissolve(by='dbd',aggfunc={'dbn':'first','bnr':'first','p26':'sum','p16':'sum'}).reset_index()
U['bydel']=U.bnr.map(BYD)
# official delbydel totals (Oslo kommune BEF002, 1 January)
d=json.load(open(W+'raw/bef002.json'))
ids=d['id'];sz=d['size'];cat={k:list(d['dimension'][k]['category']['index']) for k in ids}
v=np.array([x if x is not None else 0 for x in d['value']]).reshape(sz)
ax={k:i for i,k in enumerate(ids)}
tot=v.sum(axis=(ax['aldersgruppe'],ax['kjønn'],ax['statistikkvariabel']))  # bosted x år
age=v.sum(axis=(ax['kjønn'],ax['statistikkvariabel']))  # bosted x alder x år
bos=cat['bosted'];yrs=cat['år'];al=cat['aldersgruppe']
i26=yrs.index('2026');i16=yrs.index('2016')
OK={b:dict(p26=tot[i,i26],p16=tot[i,i16],kid=age[i,[al.index(a) for a in ('1','2','3','4')],i26].sum(),old=age[i,[al.index(a) for a in ('11','12','13')],i26].sum()) for i,b in enumerate(bos)}
U['pop']=U.dbd.map(lambda c:OK[c]['p26']);U['pop16']=U.dbd.map(lambda c:OK[c]['p16'])
U['kid']=100*U.dbd.map(lambda c:OK[c]['kid'])/U['pop'].where(U['pop']>0);U['old']=100*U.dbd.map(lambda c:OK[c]['old'])/U['pop'].where(U['pop']>0)
print('delbydel total 2026',U['pop'].sum(),'2016',U.pop16.sum(),'(+ no address',OK.get('9999',{}).get('p26'),')')
# projection 2036 (Oslo kommune BEF038, middle alternative)
d=json.load(open(W+'raw/bef038.json'));ids=d['id'];sz=d['size'];cat={k:list(d['dimension'][k]['category']['index']) for k in ids}
v=np.array([x or 0 for x in d['value']]).reshape(sz);ax={k:i for i,k in enumerate(ids)}
pr=v.sum(axis=(ax['kjønn'],ax['alder'],ax['statistikkvariabel']))
geo=cat['geografi'];yy=cat['år']
PR={g:(pr[i,yy.index('2026')],pr[i,yy.index('2036')]) for i,g in enumerate(geo)}
U['proj']=U.dbd.map(lambda c:100*(PR[c][1]/PR[c][0]-1) if PR.get(c) and PR[c][0]>0 else np.nan)
# low income (Oslo kommune INN007, 2024, share of households, EU60 persistent? = 'Andel husholdninger med lavinntekt')
d=json.load(open(W+'raw/inn007.json'));ids=d['id'];sz=d['size'];cat={k:list(d['dimension'][k]['category']['index']) for k in ids}
v=np.array([x if x is not None else np.nan for x in d['value']],dtype=float).reshape(sz);ax={k:i for i,k in enumerate(ids)}
geo=cat['Geografi'];sv=cat['Statistikkvariabel'];k=sv.index('Andelhusholdningermedlavinntekt')
LI={g:v[0,i,0,k] for i,g in enumerate(geo)}
U['low']=U.dbd.map(lambda c:LI.get(c,np.nan))
print('low income matched',U.low.notna().sum(),'of',len(U))
U['km2']=U.to_crs(25833).area/1e6
U=U.reset_index(drop=True)
U.to_pickle(W+'units0.pkl')
D=U.dissolve(by='bydel').reset_index()[['bydel','geometry']];D.to_pickle(W+'districts.pkl')
# residents on buildings: grunnkrets population spread over OSM residential buildings (floor-area weight)
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),1.5,np.where(B.b=='yes',2,4)))
B=B[~((B.b=='yes')&(B.ar>3000))&~((B.b=='yes')&(B.lv<=1)&(B.ar<60))]
B['w']=B.ar*np.minimum(B.lv,30)*np.where(B.b.isin(['apartments','residential','dormitory']),1.0,np.where(B.b.isin(low),0.9,0.4))
gb=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
gb=gpd.sjoin(gb,G[['gk','dbd','geometry']],predicate='within',how='inner').drop(columns='index_right')
ws=gb.groupby('gk').w.transform('sum');gb['res']=gb.w*gb.gk.map(G.set_index('gk').p26)/ws
cov=set(gb.gk);extra=[]
for _,r in G.iterrows():
    if r.gk in cov or r.p26<=0: continue
    p=r.geometry.representative_point();extra.append(dict(la=p.y,lo=p.x,gk=r.gk,dbd=r.dbd,res=r.p26))
pts=pd.concat([gb[['la','lo','gk','dbd','res']],pd.DataFrame(extra)],ignore_index=True)
s=pts.groupby('dbd').res.transform('sum');pts['res']=pts.res*pts.dbd.map(U.set_index('dbd')['pop'])/s
id_of=dict(zip(U.dbd,U.index));pts['id']=pts.dbd.map(id_of)
KX=math.cos(math.radians(59.92));pts['gx']=(pts.lo*111320*KX//50).astype(int);pts['gy']=(pts.la*111200//50).astype(int)
c=pts.groupby(['id','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index()
c.to_pickle(W+'cells.pkl');print('squares',len(c),'residents placed',round(c.res.sum()),'grunnkrets without buildings',len(extra))
print(U[['dbn','bydel','pop','pop16','kid','old','proj','low','km2']].sort_values('pop').to_string())
