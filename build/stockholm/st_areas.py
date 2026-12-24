# Stockholm: 127 RegSO neighbourhoods (SCB 2025) in 11 district areas (stadsdelsområden, OSM admin_level 9);
# SCB residents by DeSO/RegSO 31 Dec 2025, 2015 by RegSO 2020 code, low economic standard 2024; residents placed on OSM buildings by DeSO
import json,math,collections,numpy as np,pandas as pd,geopandas as gpd
from shapely import wkb
W='/tmp/st/';R=W+'raw/'
RG=gpd.read_file(R+'regso25.json').to_crs(4326);DS=gpd.read_file(R+'deso25.json').to_crs(4326)
A=json.load(open(W+'osm_admin.json'))
sdo=[(t['name'],wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='9' and 'stadsdelsområde' in t.get('name','')]
SD=gpd.GeoDataFrame([dict(dz=n.replace(' stadsdelsområde','').replace('s stadsdelsområde',''),geometry=g) for n,g in sdo],crs=4326)
SD['dz']=[n.replace(' stadsdelsområde','') for n,_ in sdo]
SD['dz']=SD.dz.str.replace(r'(Kungsholmen|Skärholmen|Södermalm|Skarpnäck|Enskede-Årsta-Vantör|Norra innerstaden)s$',r'\1',regex=True)
print(sorted(SD.dz))
P=RG.to_crs(3006);SP=SD.to_crs(3006)
def bestdz(g):
    ov=[(g.intersection(s).area,n) for s,n in zip(SP.geometry,SD.dz)];return max(ov)[1]
RG['dz']=[bestdz(g) for g in P.geometry]
print(RG.groupby('dz').size().to_dict())
# SCB figures
pa=json.load(open(R+'pop_age.json'));V=collections.defaultdict(dict)
for d in pa['data']:
    r,a,k,t=d['key'];V[r][(a,t)]=int(d['values'][0])
bg=json.load(open(R+'pop_bg.json'))
for d in bg['data']:
    r,b,k,t=d['key'];V[r][('bg'+b,t)]=int(d['values'][0])
li=json.load(open(R+'lowinc.json'));LOW={d['key'][0]:d['values'] for d in li['data']}
p20=json.load(open(R+'pop_regso2020.json'));P20=collections.defaultdict(dict)
for d in p20['data']: P20[d['key'][0]][d['key'][3]]=int(d['values'][0])
rows=[]
for _,f in RG.iterrows():
    c=f.regsokod;k=c+'_RegSO2025';v=V[k]
    pop=v[('totalt','2025')];kid=sum(v[(a,'2025')] for a in ('-4','5-9','10-14'));old=sum(v[(a,'2025')] for a in ('65-69','70-74','75-79','80-'))
    fb=v.get(('bg1','2025'));lo=LOW.get(k,['..'])[0]
    p15=P20[c].get('2015');p23=P20[c].get('2023')
    chg=100*(pop/p15-1) if p15 and p15>=500 and p23 and 0.85<pop/p23<1.25 else np.nan   # boundary unchanged since RegSO 2020 if 2023 and 2025 agree
    rows.append(dict(code=c,n=f.regsonamn,dz=f.dz,pop=pop,kid=100*kid/pop if pop else np.nan,old=100*old/pop if pop else np.nan,fb=100*fb/pop if pop and fb is not None else np.nan,
        low=float(lo) if lo not in ('..','.','-') else np.nan,p15=p15,chg=chg,geometry=f.geometry))
U=gpd.GeoDataFrame(rows,crs=4326);U['km2']=U.to_crs(3006).area/1e6;U['dens']=U['pop']/U.km2
print('residents',U['pop'].sum(),'chg nan',U.chg.isna().sum(),'low nan',U.low.isna().sum(),'growth city %.1f'%(100*(U['pop'].sum()/sum(P20[c]['2015'] for c in U.code)-1)))
U.to_pickle(W+'units.pkl');SD.to_pickle(W+'districts.pkl')
# residents on buildings by DeSO
DS['pop']=[V[c+'_DeSO2025'][('totalt','2025')] for c in DS.desokod]
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),2,np.where(B.b=='yes',3,5)))
B=B[~((B.b=='yes')&(B.ar>4000))];B['w']=B.ar*B.lv
g=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(g,DS[['desokod','regsokod','geometry']],predicate='within',how='inner')
j['res']=j.w*j.desokod.map(DS.set_index('desokod')['pop'])/j.groupby('desokod').w.transform('sum')
KX=math.cos(math.radians(59.33));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['regsokod','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index().rename(columns={'regsokod':'id'})
miss=DS[~DS.desokod.isin(j.desokod)&(DS['pop']>0)]
for _,d in miss.iterrows():
    p=d.geometry.representative_point();c.loc[len(c)]=[d.regsokod,0,0,p.y,p.x,d['pop']]
print('squares',len(c),'pop',round(c.res.sum()),'deso without buildings',len(miss))
c.to_pickle(W+'cells.pkl')
