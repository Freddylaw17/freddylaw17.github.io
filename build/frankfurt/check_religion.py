# test: church membership shares from the 100 m grid vs the official municipality table (Zensus 2022)
import openpyxl,pandas as pd,geopandas as gpd,numpy as np,json
wb=openpyxl.load_workbook('/tmp/fr/z/rel_gem.xlsx',read_only=True);R={}
for r in wb['Religion'].iter_rows(values_only=True):
    if r[0] and r[2]=='Gemeinde' and isinstance(r[3],int): R[r[0]]=(r[1],r[3],r[4],r[6],r[8])
v=gpd.read_file('/tmp/fr/vg250/vg250_ebenen_0101/DE_VG250.gpkg',layer='vg250_gem',ignore_geometry=True)
ars=dict(zip(v.AGS,v.ARS))
j=pd.read_pickle('/tmp/fr/cells.pkl');j['ags']=j.id.str[:8]
S=j.groupby('ags')[['Einwohner','Roemisch_katholisch','Evangelisch','Sonstige_keine_ohneAngabe']].sum()
rows=[]
for ags,s in S.iterrows():
    a=ars.get(ags)
    if ags=='06415000': a=[k for k,x in R.items() if x[0].startswith('Hanau')][0]
    if a not in R: print('no official',ags);continue
    n,t,c,e,o=R[a];tot=s[['Roemisch_katholisch','Evangelisch','Sonstige_keine_ohneAngabe']].sum()
    rows.append(dict(ags=ags,name=n,pop_off=t,pop_grid=s.Einwohner,chr_off=100*(c+e)/t,chr_grid=100*(s.Roemisch_katholisch+s.Evangelisch)/tot,cath_off=100*c/t,cath_grid=100*s.Roemisch_katholisch/tot))
D=pd.DataFrame(rows);D['d']=D.chr_grid-D.chr_off;D['dc']=D.cath_grid-D.cath_off
print(len(D),'municipalities; residents official',D.pop_off.sum(),'grid',D.pop_grid.sum())
print('Christian share, grid minus official, points: median %.2f, mean abs %.2f, 95th pct abs %.2f, max abs %.2f'%(D.d.median(),D.d.abs().mean(),D.d.abs().quantile(.95),D.d.abs().max()))
print('weighted by residents: %.2f'%((D.d*D.pop_off).sum()/D.pop_off.sum()))
print('correlation',np.corrcoef(D.chr_off,D.chr_grid)[0,1])
print(D.sort_values('d').iloc[[0,1,2,-3,-2,-1]][['name','pop_off','chr_off','chr_grid']])
D.to_csv('/tmp/fr/check_religion.csv',index=False)
