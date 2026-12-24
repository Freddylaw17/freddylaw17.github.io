# Geocode register addresses with G-NAF (Geoscape, open licence): number + street + suburb -> point.
import pandas as pd,json,pickle,re,numpy as np
W='/tmp/syd/work/';G=W+'gnaf/NSW_%s_psv.psv'
SAL=pickle.load(open(W+'sal_gsyd.pkl','rb'))
loc=pd.read_csv(G%'LOCALITY',sep='|',usecols=['LOCALITY_PID','LOCALITY_NAME'],dtype=str)
loc=loc[loc.LOCALITY_NAME.isin(SAL)]
st=pd.read_csv(G%'STREET_LOCALITY',sep='|',usecols=['STREET_LOCALITY_PID','STREET_NAME','STREET_TYPE_CODE','LOCALITY_PID'],dtype=str)
st=st[st.LOCALITY_PID.isin(loc.LOCALITY_PID)]
ad=pd.read_csv(G%'ADDRESS_DETAIL',sep='|',usecols=['ADDRESS_DETAIL_PID','DATE_RETIRED','BUILDING_NAME','FLAT_NUMBER','NUMBER_FIRST','NUMBER_LAST','STREET_LOCALITY_PID','LOCALITY_PID','POSTCODE','ALIAS_PRINCIPAL'],dtype=str)
ad=ad[ad.LOCALITY_PID.isin(loc.LOCALITY_PID)&ad.DATE_RETIRED.isna()]
gc=pd.read_csv(G%'ADDRESS_DEFAULT_GEOCODE',sep='|',usecols=['ADDRESS_DETAIL_PID','LATITUDE','LONGITUDE'],dtype={'ADDRESS_DETAIL_PID':str})
ad=ad.merge(gc,on='ADDRESS_DETAIL_PID').merge(st,on=['STREET_LOCALITY_PID','LOCALITY_PID']).merge(loc,on='LOCALITY_PID')
print('addresses',len(ad))
TY={'ROAD':'rd','STREET':'st','AVENUE':'ave','PARADE':'pde','CLOSE':'cl','PLACE':'pl','HIGHWAY':'hwy','DRIVE':'dr','CRESCENT':'cres','BOULEVARD':'bvd','BOULEVARDE':'bvd','CIRCUIT':'cct','TERRACE':'tce','LANE':'la','COURT':'ct','GROVE':'gr','SQUARE':'sq','WAY':'way','PARKWAY':'pwy','ESPLANADE':'esp','CIRCLE':'cir','MALL':'mall','WALK':'wk','RISE':'rise','ROW':'row','GLEN':'gln','GARDENS':'gdns','CHASE':'ch','VIEW':'vw','APPROACH':'app','CONCOURSE':'con','PROMENADE':'prom','LOOP':'loop','STRIP':'strp','GATE':'gte','RIDGE':'rdge','BROADWAY':'bdwy','PATHWAY':'pway','POCKET':'pkt','QUAYS':'qys','RAMBLE':'rmbl','CROSS':'crss','BRAE':'brae','KNOLL':'knol','RETREAT':'rtt','HILL':'hill','MEWS':'mews','OUTLOOK':'otlk','FREEWAY':'fwy','MOTORWAY':'mwy','TRACK':'trk','TRAIL':'trl','VISTA':'vsta','CORSO':'cso','AVENUE NORTH':'ave'}
ad['k']=ad.STREET_NAME.str.lower().str.replace("'","")+' '+ad.STREET_TYPE_CODE.map(TY).fillna(ad.STREET_TYPE_CODE.fillna('').str.lower())
idx={}
for n,n2,k,l,la,lo,b,f,pc in zip(ad.NUMBER_FIRST,ad.NUMBER_LAST,ad.k,ad.LOCALITY_NAME,ad.LATITUDE,ad.LONGITUDE,ad.BUILDING_NAME,ad.FLAT_NUMBER,ad.POSTCODE):
    key=(str(n),k.strip(),l)
    if key not in idx or (isinstance(f,float)): idx[key]=(la,lo,b if isinstance(b,str) else '',pc)
pickle.dump(idx,open(W+'gnaf_idx.pkl','wb'))
print('keys',len(idx))
