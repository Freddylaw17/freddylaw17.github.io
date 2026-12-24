# City of Johannesburg: 135 wards (2016 Municipal Demarcation Board boundaries) with Census 2011 figures re-aggregated by
# Stats SA to those wards (ArcGIS layers Wards_Demographic / Wards_SocioEconomic / Wards_Dwellings), 2022 residents
# estimated by sharing the Census 2022 city total (4,803,262) out over the Kontur population grid (H3 400 m, Nov 2023),
# ward names from the two largest Census 2011 sub-places, and nine city parts grouped from Census 2011 main places.
import json,collections,re,numpy as np,geopandas as gpd,pandas as pd,h3
from shapely.geometry import shape,Point
D='/tmp/jhb/dl/';W='/tmp/jhb/work/'
DEM=gpd.read_file(D+'Wards_Demographic.geojson')
SOC={f['properties']['WardID']:f['properties'] for f in json.load(open(D+'Wards_SocioEconomic.geojson'))['features']}
DW={f['properties']['WardID']:f['properties'] for f in json.load(open(D+'Wards_Dwellings.geojson'))['features']}
POP22=4803262
# ---- Kontur grid -> wards and Census 2011 sub-places, shared by area (hexes cut by boundaries)
K=gpd.read_file(D+'kontur23.gpkg',bbox=(3070000,-3075000,3150000,-2975000)).to_crs(32735)
K=K[K.population>0];K['ha']=K.area
SP=gpd.read_file(D+'sp2011.geojson').to_crs(32735)
DEMm=DEM.to_crs(32735)
x=gpd.overlay(gpd.overlay(K[['h3','population','ha','geometry']],DEMm[['WardID','geometry']]),SP[['SP_NAME','MP_NAME','geometry']],how='identity')
x['pop']=x.population*x.area/x.ha
k22=x.groupby('WardID')['pop'].sum();scale=POP22/k22.sum()
print('kontur in CoJ',round(k22.sum()),'scale',round(scale,4),'wards',len(k22))
x['p22']=x['pop']*scale
x['lo']=x.geometry.representative_point().to_crs(4326).x;x['la']=x.geometry.representative_point().to_crs(4326).y
x[['h3','WardID','p22','la','lo']].to_pickle(W+'hex.pkl')
# ---- area groups: Census 2011 main places (Stats SA), grouped into nine parts of the city
GRP={'Soweto':'Soweto','Johannesburg':'Johannesburg (inner city and suburbs)','Randburg':'Randburg','Roodepoort':'Roodepoort','Tshepisong':'Roodepoort','Kagiso':'Roodepoort','Randfontein':'Roodepoort',
 'Sandton':'Sandton','Alexandra':'Alexandra','Midrand':'Midrand and Ivory Park','Ivory Park':'Midrand and Ivory Park','Rabie Ridge':'Midrand and Ivory Park','Kaalfontein':'Midrand and Ivory Park','Ebony Park':'Midrand and Ivory Park','Mayibuye':'Midrand and Ivory Park',
 'Diepsloot':'Diepsloot and the far north','Lanseria':'Diepsloot and the far north','Zevenfontein':'Diepsloot and the far north','Malatjie':'Diepsloot and the far north','Millgate Farm':'Diepsloot and the far north','Chartwell':'Diepsloot and the far north','Dainfern':'Diepsloot and the far north','Farmall':'Diepsloot and the far north',
 'Orange Farm':'Deep South','Stretford':'Deep South','Drie Ziek':'Deep South','Lakeside':'Deep South','Lenasia':'Deep South','Lenasia South':'Deep South','Ennerdale':'Deep South','Lawley':'Deep South','Kanana Park':'Deep South','Vlakfontein':'Deep South','Lehae':'Deep South','Poortjie':'Deep South','Zakariyya Park':'Deep South','Itsoseng':'Deep South','Lucky 7':'Deep South'}
reg={};NM={}
for wid,g in x.groupby('WardID'):
    t=g[g.MP_NAME.notna()&(g.MP_NAME!='City of Johannesburg NU')].groupby('MP_NAME').p22.sum().sort_values(ascending=False)
    if not len(t): t=g.groupby('MP_NAME').p22.sum().sort_values(ascending=False)
    reg[wid]=GRP.get(t.index[0],t.index[0])
    t=g[g.SP_NAME.notna()].groupby('SP_NAME').p22.sum().sort_values(ascending=False)
    t=t[[not re.search(r' SP$|^SP | NU$|Non-Urban',x_) for x_ in t.index]]
    names=[re.sub(r'\s+(Ext|Extension)\s*\d+.*$','',n).strip() for n in t.index]
    seen=[];[seen.append(n) for n in names if n not in seen]
    NM[wid]=seen[:2]
for w in DEM.WardID:
    if w not in reg:
        c=DEMm[DEMm.WardID==w].geometry.iloc[0].representative_point();sp=SP[SP.contains(c)]
        reg[w]=GRP.get(sp.MP_NAME.iloc[0],sp.MP_NAME.iloc[0]) if len(sp) else 'Johannesburg (inner city and suburbs)';NM[w]=list(sp.SP_NAME.iloc[:1])
print(collections.Counter(reg.values()))
def P(a,b): return round(100*a/b,2) if b else None
feats=[]
for i,w in DEM.iterrows():
    p=w;s=SOC[p.WardID];d=DW[p.WardID];pop=p.POPTotal
    lab=['Afrikaans','English','IsiNdebele','IsiXhosa','IsiZulu','Sepedi','Sesotho','Setswana','SignLangua','SiSwati','Tshivenda','Xitsonga','Lang_Other']
    ltot=sum(p[x] for x in lab)
    lf={'zul':'IsiZulu','eng':'English','afr':'Afrikaans','sot':'Sesotho','tsw':'Setswana','nso':'Sepedi','xho':'IsiXhosa','tso':'Xitsonga','ven':'Tshivenda','nbl':'IsiNdebele','ssw':'SiSwati','lot':'Lang_Other'}
    emp,une,dis=s['Employed'],s['Unemployed'],s['Discourage']
    ed_known=sum(s[x] for x in ['NoSchoolin','SomePrimar','CompletedP','SomeSecond','Grade12_St','Edu_Higher','Edu_Other'])
    inc_known=sum(s[x] for x in ['NoIncome','R1_4800','R4801_9600','R9601_1920','R19201_384','R38401_768','R76801_153','R153601_30','R307201_61','R614401_12','R1228801_2','R2457601mo'])
    dw_known=sum(d[x] for x in ['HouseBrick','Traditio_1','FlatApartm','ClusterinC','TownHouse_','Semidetach','HouseFlatR','InformalDw','Informal_1','RoomFlatle','CaravanTen','Dwell_Othe'])
    p22=float(k22.get(p.WardID,0)*scale)
    m=dict(pop=round(p22),p11=round(pop),grow=round(100*(p22-pop)/pop,2) if pop else None,
      u16=P(p.Age0_16,pop),o65=P(p.Age65Plus,pop),y1732=P(p.Age17_32,pop),
      blk=P(p.BlackAfric,pop),col=P(p.Coloured,pop),ind=P(p.Indian_Asi,pop),wht=P(p.White,pop),
      **{k:P(p[v],ltot) for k,v in lf.items()},
      unemp=P(une+dis,emp+une+dis),unemp_n=P(une,emp+une),
      nomat=P(s['NoSchoolin']+s['SomePrimar']+s['CompletedP']+s['SomeSecond'],ed_known),
      noschool=P(s['NoSchoolin'],ed_known),higher=P(s['Edu_Higher'],ed_known),
      noinc=P(s['NoIncome'],inc_known),
      inf=P(d['InformalDw']+d['Informal_1'],dw_known),bky=P(d['InformalDw'],dw_known),
      flat=P(d['FlatApartm']+d['RoomFlatle'],dw_known),hostel=P(d['Collective'],pop))
    nm=NM.get(p.WardID) or []
    feats.append(dict(type='Feature',properties=dict(id=p.WardID,no=int(p.WardNo),n='Ward %d'%p.WardNo+(' ('+', '.join(nm)+')' if nm else ''),pl=nm,b=reg[p.WardID],res=p22>=1000,m0=m),geometry=shape(json.loads(gpd.GeoSeries([w.geometry]).to_json())['features'][0]['geometry']).__geo_interface__))
feats.sort(key=lambda f:f['properties']['no'])
print(len(feats),'pop22',round(sum(f['properties']['m0']['pop'] for f in feats)),'pop11',round(sum(f['properties']['m0']['p11'] for f in feats)))
for f in feats[:5]+feats[-3:]: print(f['properties']['n'],f['properties']['b'],f['properties']['m0']['pop'],f['properties']['m0']['grow'],f['properties']['m0']['inf'],f['properties']['m0']['unemp'])
json.dump(dict(type='FeatureCollection',features=feats),open(W+'areas.json','w'),ensure_ascii=False)
