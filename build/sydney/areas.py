# Greater Sydney SA2 areas: boundaries, council (LGA), 2021 Census measures, SEIFA, ERP 2021-2025.
import geopandas as gpd,pandas as pd,openpyxl,json,numpy as np
W='/tmp/syd/work/';G=W+'gcp/2021Census_%s_NSW_SA2.csv'
sa2=gpd.read_file(W+'sa2/SA2_2021_AUST_GDA2020.shp',where="GCC_CODE21='1GSYD'").to_crs(3308)
lga=gpd.read_file(W+'lga/LGA_2021_AUST_GDA2020.shp',where="STE_CODE21='1'").to_crs(3308)
ov=gpd.overlay(sa2[['SA2_CODE21','geometry']],lga[['LGA_NAME21','geometry']],how='intersection',keep_geom_type=True)
ov['a']=ov.area; best=ov.sort_values('a').groupby('SA2_CODE21').tail(1).set_index('SA2_CODE21')['LGA_NAME21']
sa2['lga']=sa2.SA2_CODE21.map(best).str.replace(r'\s*\(.*\)$','',regex=True)
def T(t): d=pd.read_csv(G%t); d['SA2_CODE_2021']=d.SA2_CODE_2021.astype(str); return d.set_index('SA2_CODE_2021')
g01,g02,g14,g37=T('G01'),T('G02'),T('G14'),T('G37')
g13=pd.concat([T('G13'+x) for x in 'ABCDE'],axis=1); g13=g13.loc[:,~g13.columns.duplicated()]
# SEIFA
ws=openpyxl.load_workbook('/tmp/syd/raw/seifa.xlsx',read_only=True)['Table 1']
seifa={str(r[0]):(r[2],r[3]) for r in ws.iter_rows(values_only=True) if isinstance(r[0],int) and isinstance(r[2],(int,float))}
ws=openpyxl.load_workbook('/tmp/syd/raw/erp_ts.xlsx',read_only=True)['Table 1']
erp={str(r[8]):(r[30],r[34]) for r in ws.iter_rows(values_only=True) if isinstance(r[8],int)}
F={}
for code in sa2.SA2_CODE21:
    a=g01.loc[code];P=a.Tot_P_P;m={}
    e21,e25=erp.get(code,(None,None))
    pc=lambda v,d: round(100*v/d,2) if d else None
    m['pop']=e25; m['pop21']=P
    m['chg']=round(100*(e25-e21)/e21,2) if e21 and e21>=1000 else None
    m['u15']=pc(a.Age_0_4_yr_P+a.Age_5_14_yr_P,P); m['o65']=pc(a.Age_65_74_yr_P+a.Age_75_84_yr_P+a.Age_85ov_P,P)
    m['os']=pc(a.Birthplace_Elsewhere_P,P); m['indg']=pc(a.Indigenous_P_Tot_P,P); m['olang']=pc(a.Lang_used_home_Oth_Lang_P,P)
    r=g14.loc[code];RP=r.Tot_P
    m['chr']=pc(r.Christianity_Tot_P,RP); m['cath']=pc(r.Christianity_Catholic_P,RP); m['ang']=pc(r.Christianity_Anglican_P,RP)
    m['orth']=pc(r.Christianity_Eastrn_Orthdox_P+r.Christianity_Orintal_Orthdx_P+r.Christianity_Asyrin_Apstlic_P,RP)
    m['prot']=pc(r.Christianity_Tot_P-r.Christianity_Catholic_P-r.Christianity_Anglican_P-r.Christianity_Eastrn_Orthdox_P-r.Christianity_Orintal_Orthdx_P-r.Christianity_Asyrin_Apstlic_P-r.Christinty_Jehvahs_Witnses_P-r.Christianity_Lattr_day_Snts_P,RP)
    m['pent']=pc(r.Christianity_Pentecostal_P,RP)
    m['norel']=pc(r.SB_OSB_NRA_Tot_P,RP); m['nst']=pc(r.Religious_affiliation_ns_P,RP)
    m['bud']=pc(r.Buddhism_P,RP); m['isl']=pc(r.Islam_P,RP); m['hin']=pc(r.Hinduism_P,RP); m['jud']=pc(r.Judaism_P,RP); m['sik']=pc(r.Othr_Rel_Sikhism_P,RP)
    l=g13.loc[code];LP=l.P_Tot_Tot
    for k,c in [('man','POL_CL_Mandarin_Tot'),('can','POL_CL_Canton_Tot'),('ara','POL_Arabic_Tot'),('vie','POL_Vietnamese_Tot'),('kor','POL_Korean_Tot'),('hnd','POL_IAL_Hindi_Tot'),('nep','POL_IAL_Nepali_Tot'),('pun','POL_IAL_Punjabi_Tot'),('gre','POL_Greek_Tot'),('ita','POL_Italian_Tot'),('spa','POL_Spanish_Tot'),('per','POL_Persian_ED_Tot'),('tam','POL_Tamil_Tot'),('sam','POL_Samoan_Tot')]:
        m[k]=pc(l[c],LP)
    m['fil']=pc(l.POL_SAL_Filipin_Tot+l.POL_SAL_Tagalog_Tot,LP)
    t=g37.loc[code];TD=t.Total_Total if 'Total_Total' in t else None
    TD=t[[c for c in g37.columns if c.endswith('_Total') and c.startswith(('O_OR','O_MTG','R_Tot','Oth_ten','Ten_type_NS'))]].sum()
    m['soc']=pc(t.R_ST_h_auth_Total+t.R_Com_Hp_Total,TD)
    m['rent']=pc(t.R_Tot_Total,TD)
    flats=sum(t[c] for c in g37.columns if 'Flat_apart' in c or 'Flt_apt' in c)
    m['flat']=pc(flats,TD)
    b=g02.loc[code]; m['inc']=float(b.Median_tot_hhd_inc_weekly) if b.Median_tot_hhd_inc_weekly>0 and P>=200 else None
    s=seifa.get(code); m['irsd']=s[0] if s else None; m['irsdd']=s[1] if s else None
    F[code]={k:(None if v is None or (isinstance(v,float) and np.isnan(v)) else (round(float(v),2))) for k,v in m.items()}
sa2['res']=[ (F[c]['pop'] or 0)>=1000 for c in sa2.SA2_CODE21]
geo=sa2.to_crs(4326); geo['geometry']=geo.geometry.simplify(0.0003,preserve_topology=True)
out=[]
for _,r in geo.iterrows():
    out.append({'type':'Feature','properties':{'id':r.SA2_CODE21,'n':r.SA2_NAME21,'b':r.lga,'r':r.SA4_NAME21.replace('Sydney - ',''),'res':bool(r.res),'m0':F[r.SA2_CODE21]},
     'geometry':json.loads(gpd.GeoSeries([r.geometry]).to_json())['features'][0]['geometry']})
json.dump({'type':'FeatureCollection','features':out},open(W+'areas.json','w'))
L=lga[lga.LGA_NAME21.str.replace(r'\s*\(.*\)$','',regex=True).isin(set(sa2.lga))].to_crs(4326)
L=gpd.clip(L,sa2.to_crs(4326).dissolve())
L['geometry']=L.geometry.simplify(0.0006,preserve_topology=True)
bo=[{'type':'Feature','properties':{'n':n.replace(' (NSW)','').replace(' (C)','').replace(' (A)',''),'c':[round(g.representative_point().y,4),round(g.representative_point().x,4)]},'geometry':json.loads(gpd.GeoSeries([g]).to_json())['features'][0]['geometry']} for n,g in zip(L.LGA_NAME21,L.geometry)]
json.dump(bo,open(W+'boro.json','w'))
print(len(out),sum(sa2.res),'lgas',len(bo),sorted(set(sa2.lga)))
tot=sum(F[c]['pop'] or 0 for c in F); print('ERP 2025',tot,'census',sum(F[c]['pop21'] for c in F))
