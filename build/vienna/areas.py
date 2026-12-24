# 250 Zählbezirke of Vienna with their measures (Stadt Wien open data)
import pandas as pd,geopandas as gpd,numpy as np,json
R='/tmp/vi/raw/';W='/tmp/vi/'
Z=gpd.read_file(R+'ZAEHLBEZIRKOGD.json').to_crs(4326);Z['id']=Z.ZBEZ.astype(int)
NM=pd.read_csv(R+'l9ogdnamenzbez.csv',sep=';',encoding='utf-8-sig');NM['id']=NM.SUB_DISTRICT_CODE_VIE-90000
Z=Z.merge(NM[['id','NAME_VIE']],on='id',how='left').rename(columns={'NAME_VIE':'n'})
BEZ=['Innere Stadt','Leopoldstadt','Landstraße','Wieden','Margareten','Mariahilf','Neubau','Josefstadt','Alsergrund','Favoriten','Simmering','Meidling','Hietzing','Penzing','Rudolfsheim-Fünfhaus','Ottakring','Hernals','Währing','Döbling','Brigittenau','Floridsdorf','Donaustadt','Liesing']
Z['bez']=Z.BEZNR.astype(int);Z['b']=[f'{b}. {BEZ[b-1]}' for b in Z.bez]
A=Z.set_index('id')
def rd(f):return pd.read_csv(R+f,sep=';',skiprows=1)
nat=rd('l9ogdviezbzpopsexagr3stknatgeo22008f.csv');nat['id']=nat.SUB_DISTRICT_CODE-90000;nat['t']=nat.AUT+nat.FOR
cob=rd('l9ogdviezbzpopsexagr3stkcobgeo22008f.csv');cob['id']=cob.SUB_DISTRICT_CODE-90000
n26=nat[nat.REF_YEAR==2026];n16=nat[nat.REF_YEAR==2016]
A['pop']=n26.groupby('id').t.sum();A['pop16']=n16.groupby('id').t.sum()
A['chg']=100*(A['pop']/A.pop16-1);A.loc[A.pop16<1000,'chg']=np.nan
A['u15']=100*n26[n26.AGR3==1].groupby('id').t.sum()/A['pop'];A['o65']=100*n26[n26.AGR3==3].groupby('id').t.sum()/A['pop']
A['for']=100*n26.groupby('id').FOR.sum()/A['pop']
c26=cob[cob.REF_YEAR==2026];A['abroad']=100*c26.groupby('id').FOR.sum()/(c26.groupby('id').AUT.sum()+c26.groupby('id').FOR.sum())
# register census 2023
P=rd('l9ogdvie4052023.csv');P['id']=P.SUB_DISTRICT_CODE-90000;P=P.set_index('id')
H=rd('l9ogdvie4042023.csv');H['id']=H.SUB_DISTRICT_CODE-90000;H=H.set_index('id')
tp=P.WHG_POP_TOTAL;dfs=P[[f'WHG_DFS_{i}' for i in range(1,9)]].sum(axis=1)
A['crowd']=100*(P.WHG_DFS_1+P.WHG_DFS_2+P.WHG_DFS_3)/dfs           # under 20 m2 per person
mid=np.array([7.5,12.5,17.5,25,35,50,70,90]);A['space']=(P[[f'WHG_DFS_{i}' for i in range(1,9)]].values*mid).sum(axis=1)/dfs
lab=P.ERW_STATUS_1+P.ERW_STATUS_2;A['unemp']=100*P.ERW_STATUS_2/lab
ed=P[[f'EDU_HAB_NAT_{i}' for i in range(1,5)]].sum(axis=1);A['loweduc']=100*P.EDU_HAB_NAT_1/ed;A['uni']=100*P.EDU_HAB_NAT_4/ed
A['noneu']=100*(P.DEM_GEBSTAAT_4+P.DEM_GEBSTAAT_5+P.DEM_GEBSTAAT_6)/P[[f'DEM_GEBSTAAT_{i}' for i in range(1,7)]].sum(axis=1)
hh=P[[f'WHG_NOC_{i}' for i in range(1,5)]].sum(axis=1);A['single']=100*P.WHG_NOC_1/hh
rv=P[[f'WHG_RECHTSVERH_{i}' for i in range(1,5)]].sum(axis=1);A['own']=100*(P.WHG_RECHTSVERH_1+P.WHG_RECHTSVERH_2)/rv;A['rent']=100*P.WHG_RECHTSVERH_3/rv
bp=P[[f'OBJ_BAUP_{i}' for i in range(1,11)]].sum(axis=1);A['newb']=100*P.OBJ_BAUP_10/bp;A['old']=100*P.OBJ_BAUP_1/bp
# projection 2026-2036 by forecast region
PR=rd('l9ogdviebezzbezprggeo2023.csv');PR['id']=PR.SUB_DISTRICT_CODE-90000
pj=pd.read_csv(R+'vie-prg-proj-pop-sex-agep-2026.csv',sep=';',skiprows=1,decimal=',')
g=pj.groupby(['PRG_CODE','REF_YEAR']).POP.sum().unstack();pg=100*(g[2036]/g[2026]-1)
A['proj']=PR.set_index('id').PRG_CODE.map(pg)
# district-level net income
inc=pd.read_csv(R+'l9ogdviebezbizecnincsex2002f.csv',sep=';',skiprows=1,usecols=range(8),thousands='.',decimal=',')
inc=inc[inc.REF_YEAR==inc.REF_YEAR.max()];inc['bez']=(inc.DISTRICT_CODE-90000)//100
A['inc']=A.bez.map(inc.set_index('bez').INC_TOT_VALUE.astype(float))
print('income year',inc.REF_YEAR.max(),A.inc.describe()[['min','max']].tolist())
print('pop',A['pop'].sum(),'areas',len(A),'pop<1000',(A['pop']<1000).sum())
print(A[['pop','chg','u15','o65','for','abroad','crowd','space','unemp','loweduc','uni','noneu','single','own','rent','newb','proj','inc']].describe().T[['mean','min','max']].round(1))
A.drop(columns='geometry').to_pickle(W+'area_stats.pkl');gpd.GeoDataFrame(A[['n','b','bez','geometry']].reset_index(),crs=4326).to_file(W+'units.gpkg')
