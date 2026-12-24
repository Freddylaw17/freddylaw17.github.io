# assign 100 m Zensus cells to area units and sum them up
import pandas as pd,geopandas as gpd,numpy as np,json
d=pd.read_pickle('/tmp/fr/grid.pkl')
d=d[(d.Einwohner.fillna(0)>0)|(d.pop2011.fillna(0)>0)|(d.Insgesamt_Gebaeude.fillna(0)>0)].copy()
u=gpd.read_file('/tmp/fr/units.gpkg').to_crs(3035)
pts=gpd.GeoDataFrame(d,geometry=gpd.points_from_xy(d.x,d.y),crs=3035)
j=gpd.sjoin(pts,u[['id','geometry']],how='left',predicate='within')
j=j[~j.index.duplicated()]
# cells in city-district gaps: nearest unit of the same city (only if within the region)
miss=j.id.isna()
reg=u.union_all()
inreg=j[miss].geometry.within(reg.buffer(60))
near=gpd.sjoin_nearest(j[miss][inreg][['geometry']],u[['id','geometry']],how='left')
near=near[~near.index.duplicated()]
j.loc[near.index,'id']=near.id
j=j[j.id.notna()].drop(columns=['geometry','index_right'])
print('cells',len(j),'pop2022',j.Einwohner.sum(),'pop2011',j.pop2011.sum(),'gap-filled',len(near))
j.to_pickle('/tmp/fr/cells.pkl')
P=j.Einwohner.fillna(0)
def wavg(col,w):
    m=j[col].notna()&(w>0)
    return (j[col][m]*w[m]).groupby(j.id[m]).sum()/w[m].groupby(j.id[m]).sum()
S=j.groupby('id').sum(numeric_only=True)
A=pd.DataFrame(index=u.id)
A['pop']=S.Einwohner;A['pop2011']=S.pop2011
rel=S[['Roemisch_katholisch','Evangelisch','Sonstige_keine_ohneAngabe']];rt=rel.sum(axis=1)
A['cath']=100*rel.Roemisch_katholisch/rt;A['prot']=100*rel.Evangelisch/rt;A['chr']=A.cath+A.prot;A['other']=100-A.chr
ag=S[['Unter18','a18bis29','a30bis49','a50bis64','a65undaelter']];at=ag.sum(axis=1)
A['u18']=100*S.Unter18/at;A['o65']=100*S.a65undaelter/at
A['for']=100*S.Ausland_Sonstige/S.Zensus_Insgesamt_Bevoelkerung;A['noneu']=100*(S.Sonstiges_Europa+S.Sonstige_Welt)/S.Zensus_Insgesamt_Bevoelkerung
A['rent']=wavg('durchschnMieteQM',P);A['vac']=wavg('Leerstandsquote',P);A['own']=wavg('Eigentuemerquote',P);A['space']=wavg('durchschnFlaechejeBew',P)
A['single']=100*S.EinpersHH_SingleHH/S.Typ_de_Insgesamt_Haushalte;A['lone']=100*S.Alleinerziehende/S.Typ_de_Insgesamt_Haushalte;A['kids']=100*S.Paare_mitKind/S.Typ_de_Insgesamt_Haushalte
A['senhh']=100*S.HH_nurSenioren/S.Senior_Insgesamt_Haushalte
A['newb']=100*(S.a2011bis2019+S.a2020undspaeter)/S.Insgesamt_Gebaeude;A['new20']=S.a2020undspaeter
A['chg']=100*(A['pop']/A['pop2011']-1);A.loc[A.pop2011<1000,'chg']=np.nan
A.to_pickle('/tmp/fr/unit_stats.pkl')
print(A.describe().T[['count','mean','min','max']].round(1))
