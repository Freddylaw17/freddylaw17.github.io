# cut the Zensus 2022 100 m grid tables (and 2011 residents) to the region box and merge on cell id
import pandas as pd,zipfile,re,sys
X0,X1,Y0,Y1=4153000,4328000,2920000,3082000
Z='/tmp/fr/z/'
T={'Zensus2022_Bevoelkerungszahl':['Einwohner'],'Religion':['Roemisch_katholisch','Evangelisch','Sonstige_keine_ohneAngabe'],
 'Alter_in_5_Altersklassen':['Unter18','a18bis29','a30bis49','a50bis64','a65undaelter'],'Auslaenderanteil_in_Gitterzellen':['AnteilAuslaender'],
 'Zensus2022_Staatsangehoerigkeit_Gruppen_in_Gitterzellen':['Insgesamt_Bevoelkerung','Deutschland','Ausland_Sonstige','EU27_Land','Sonstiges_Europa','Sonstige_Welt'],
 'Zensus2022_Durchschn_Nettokaltmiete':['durchschnMieteQM'],'Leerstandsquote_in_Gitterzellen':['Leerstandsquote'],'Eigentuemerquote_in_Gitterzellen':['Eigentuemerquote'],
 'Durchschnittliche_Wohnflaeche_je_Bewohner_in_Gitterzellen':['durchschnFlaechejeBew'],'Seniorenstatus_eines_privaten_Haushalts':['Insgesamt_Haushalte','HH_nurSenioren'],
 'Typ_des_privaten_Haushalts_Familien':['EinpersHH_SingleHH','Paare_mitKind','Alleinerziehende','Insgesamt_Haushalte'],
 'Gebaeude_nach_Baujahr_in_Mikrozensus_Klassen':['Insgesamt_Gebaeude','a2011bis2019','a2020undspaeter']}
out=None
def num(s): return pd.to_numeric(s.astype(str).str.replace('–','0').str.replace('.','',regex=False).str.replace(',','.'),errors='coerce')
for f,cols in T.items():
    zf=zipfile.ZipFile(Z+f+'.zip');n=[x for x in zf.namelist() if '100m' in x and x.endswith('.csv')][0]
    parts=[]
    for ch in pd.read_csv(zf.open(n),sep=';',chunksize=2_000_000,dtype=str,encoding='utf-8'):
        x=ch.x_mp_100m.astype(int);y=ch.y_mp_100m.astype(int)
        ch=ch[(x>=X0)&(x<X1)&(y>=Y0)&(y<Y1)]
        parts.append(ch)
    d=pd.concat(parts);d['x']=d.x_mp_100m.astype(int);d['y']=d.y_mp_100m.astype(int)
    pre=f[:6]+'_' if 'Insgesamt_Haushalte' in cols or 'Insgesamt_Bevoelkerung' in cols else ''
    d=d[['x','y']+cols].copy()
    for c in cols: d[c]=num(d[c])
    d=d.rename(columns={c:(pre+c if c.startswith('Insgesamt') else c) for c in cols})
    out=d if out is None else out.merge(d,on=['x','y'],how='outer')
    print(f,len(d),flush=True)
# 2011 residents (cell ids in a different form, same 3035 centres)
zf=zipfile.ZipFile(Z+'pop2011.zip');parts=[]
for ch in pd.read_csv(zf.open('Zensus2011_Einwohnerzahl_100m_Gitter.csv'),sep=';',chunksize=5_000_000):
    ch=ch[(ch.x_mp_100m>=X0)&(ch.x_mp_100m<X1)&(ch.y_mp_100m>=Y0)&(ch.y_mp_100m<Y1)];parts.append(ch)
d=pd.concat(parts).rename(columns={'x_mp_100m':'x','y_mp_100m':'y','Einwohner':'pop2011'})[['x','y','pop2011']]
d.loc[d.pop2011<0,'pop2011']=0  # -1 = secret (1-2 persons); treated as 0 like 2022 suppressed cells? no: 2011 -1 means 1 or 2
out=out.merge(d,on=['x','y'],how='outer')
out.to_pickle('/tmp/fr/grid.pkl');print(len(out),out.Einwohner.sum(),out.pop2011.sum())
