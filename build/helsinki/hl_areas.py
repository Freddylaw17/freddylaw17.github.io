# Helsinki: 148 osa-alueet (sub-districts, City of Helsinki land boundaries 2026) in 8 suurpiirit (major districts);
# City statistics (stat.hel.fi Aluesarjat): residents 31 Dec 2025 and 2015, age, mother tongue, lowest income quintile 2024, unemployment 2024, projection 2035;
# residents placed on OSM buildings by sub-district
import json,math,collections,numpy as np,pandas as pd,geopandas as gpd
W='/tmp/hl/';R=W+'raw/'
O=gpd.read_file(R+'Maavesi_osa_alueet.json').to_crs(4326);S=gpd.read_file(R+'Maavesi_suurpiirit.json').to_crs(4326)
EN={'1':'Southern','2':'Western','3':'Central','4':'Northern','5':'North-Eastern','6':'South-Eastern','7':'Eastern','8':'Östersundom'}
FI={'1':'Eteläinen','2':'Läntinen','3':'Keskinen','4':'Pohjoinen','5':'Koillinen','6':'Kaakkoinen','7':'Itäinen','8':'Östersundom'}
def js(f):
    d=json.load(open(R+f));v=np.array([x if x is not None else np.nan for x in d['value']],float).reshape(d['size'])
    idx={k:list(d['dimension'][k]['category']['index']) for k in d['id']};return d,v,idx
d,v,ix=js('pop_age.json');A=ix['Osa-alue']
def g(code,age,yr): return v[A.index(code),ix['Ikä'].index(age),ix['Vuosi'].index(yr),0]
dl,vl,il=js('lang.json');AL=il['Alue']
dq,vq,iq=js('quint.json');AQ=iq['Alue']
du,vu,iu=js('unemp.json');AU=iu['Alue']
dp,vp,ip=js('proj.json');AP=ip['Alue']
codes={int(k[-3:]):k for k in A if k.startswith('091') and len(k)==10 and not k.endswith('000') and k[3:6] not in ('999','998','997')}
rows=[]
P=O.to_crs(3067);SP=S.to_crs(3067)
O=O[O.tunnus.astype(int)!=533].reset_index(drop=True)
P=O.to_crs(3067)
for i,f in O.iterrows():
    c=codes[int(f.tunnus)]
    pop=g(c,'ALL','2025');p15=g(c,'ALL','2015');pop=0 if np.isnan(pop) else pop;p15=0 if np.isnan(p15) else p15
    kid=sum(g(c,a,'2025') for a in ('0-6','7-12','13-15'));old=g(c,'65-','2025')
    j=AL.index(c);lt=vl[j].ravel();fl=100*lt[3]/lt[0] if lt[0] else np.nan;sv=100*lt[2]/lt[0] if lt[0] else np.nan
    q=vq[AQ.index(c)].ravel() if c in AQ else [np.nan]*4   # dims Tuloluokka(ALL,1) x Tiedot(lkm,osuus)
    low=q[3] if pop>=100 else np.nan
    un=vu[AU.index(c)].ravel()[1] if c in AU else np.nan
    pr=vp[0,0,AP.index(c),0,:,0] if c in AP else [np.nan]*3
    chg=100*(pop/p15-1) if p15>=500 else np.nan
    prj=100*(pr[2]/pr[0]-1) if pr[0] and pr[0]>=500 else np.nan
    sp=SP.geometry;ov=[(P.geometry[i].intersection(s).area,t) for s,t in zip(sp,S.tunnus)];sd=max(ov)[1]
    rows.append(dict(code=c,tun=f.tunnus,n=f.nimi_fi,nsv=f.nimi_se,dz=EN[str(sd)],dzf=FI[str(sd)],pop=pop,p15=p15,kid=100*kid/pop if pop else np.nan,old=100*old/pop if pop else np.nan,
        fl=fl,sv=sv,low=low,un=un,chg=chg,prj=prj,p35=pr[2],geometry=f.geometry))
U=gpd.GeoDataFrame(rows,crs=4326);U['km2']=U.to_crs(3067).area/1e6;U['dens']=U['pop']/U.km2
print('areas',len(U),'residents',U['pop'].sum(),'2015',U.p15.sum(),'nan chg',U.chg.isna().sum(),'low',U.low.isna().sum(),'un',U.un.isna().sum(),'prj',U.prj.isna().sum())
print(U.groupby('dz')['pop'].agg(['sum','count']))
print(U.sort_values('low',ascending=False)[['n','dz','pop','low','un','fl','chg','prj']].head(12).to_string())
U.to_pickle(W+'units.pkl')
B=pd.DataFrame(json.load(open(W+'osm_bld.json')),columns=['la','lo','ar','lv','b'])
low={'house','detached','semidetached_house','terrace','bungalow'}
B['lv']=np.where(B.lv>0,B.lv,np.where(B.b.isin(low),2,np.where(B.b=='yes',3,5)))
B=B[~((B.b=='yes')&(B.ar>4000))];B['w']=B.ar*B.lv*np.where(B.b=='yes',0.5,1)
gg=gpd.GeoDataFrame(B,geometry=gpd.points_from_xy(B.lo,B.la),crs=4326)
j=gpd.sjoin(gg,U[['code','pop','geometry']],predicate='within',how='inner')
j['res']=j.w*j['pop']/j.groupby('code').w.transform('sum')
KX=math.cos(math.radians(60.19));j['gx']=(j.lo*111320*KX//50).astype(int);j['gy']=(j.la*111200//50).astype(int)
c=j.groupby(['code','gx','gy']).agg(la=('la','mean'),lo=('lo','mean'),res=('res','sum')).reset_index().rename(columns={'code':'id'})
miss=U[~U.code.isin(j.code)&(U['pop']>0)]
for _,d_ in miss.iterrows():
    p=d_.geometry.representative_point();c.loc[len(c)]=[d_.code,0,0,p.y,p.x,d_['pop']]
print('squares',len(c),'pop',round(c.res.sum()),'areas without buildings',len(miss),list(miss.n))
c.to_pickle(W+'cells.pkl')
